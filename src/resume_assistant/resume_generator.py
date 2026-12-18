'''Phase 4 resume generation: evidence hydration, LLM call, and grounding checks.

The generator never invents a header and never forwards excluded evidence or
contact PII to the provider. Deterministic validation proves traceability of
every cited evidence ID and flags numeric claims that are absent from the
cited source text; it never claims full semantic entailment.
'''

import json
import re
from dataclasses import dataclass
from typing import Callable, Iterable, Mapping, Optional

from pydantic import ValidationError

from resume_assistant.evidence import CONTACT_PREFIXES
from resume_assistant.generation_models import (
    ClaimValidationFinding,
    DeterministicHeader,
    GroundingValidationReport,
    TailoredResumeArtifact,
    TailoredResumePayload,
    RESUME_GENERATION_SCHEMA_VERSION,
)
from resume_assistant.llm_client import AgentRouterClient
from resume_assistant.matching import _phrase_occurs
from resume_assistant.models import (
    CandidateEvidenceCatalog,
    DocumentSnapshot,
    EvidenceRecord,
    EvidenceType,
)
from resume_assistant.prompts import (
    RESUME_GENERATION_INSTRUCTIONS,
    RESUME_GENERATION_PROMPT_VERSION,
)
from resume_assistant.publication import PublicationManifest
from resume_assistant.section_plan import (
    ExtractionGenerationIdentity,
    ResumeSectionPlan,
    content_sha256,
    skill_identity,
)

_METRIC_PATTERN = re.compile(
    r'(?<![\w.])'
    r'(?P<currency>[$€£])?\s?'
    r'(?P<number>\d{1,3}(?:,\d{3})+(?:\.\d+)*|\d+(?:\.\d+)*)'
    r'\s?(?P<suffix>[KkMmBb%])?'
    r'(?![\w])(?!\.\d)'
)
_EMAIL_PATTERN = re.compile(
    r'(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
)
_URL_PATTERN = re.compile(
    r'(?i)(?:https?://|www\.)[^\s<>()\[\]{}]+'
    r'|(?<![@\w.-])(?:[a-z0-9-]+\.)+(?:com|io|dev|me|net|org|ai|co|app|'
    r'tech|site|info|ly)(?:/[^\s<>()\[\]{}]*)?'
)
_PHONE_PATTERN = re.compile(
    r'(?<![\w])(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?){2,4}\d{2,4}(?![\w])'
)
_DATE_RANGE_PATTERN = re.compile(r'\d{4}\s*[-–—]\s*\d{4}')
_FENCED_BLOCK_PATTERN = re.compile(
    r'```[ \t]*([^\r\n`]*)\r?\n(.*?)```', re.DOTALL
)
_CONTACT_LABEL_QUALIFIERS = frozenset({
    'address', 'contact', 'handle', 'id', 'link', 'mobile', 'number',
    'page', 'phone', 'profile', 'site', 'url',
})
_CONTACT_PREFIXES_BY_LENGTH = tuple(sorted(CONTACT_PREFIXES, key=len, reverse=True))
_PROFILE_LABELS = frozenset({
    'github', 'linkedin', 'portfolio', 'website', 'blog', 'gitlab', 'medium',
    'stack overflow', 'kaggle', 'hugging face', 'twitter', 'x', 'instagram',
    'facebook', 'youtube', 'scholar', 'google scholar', 'orcid', 'telegram',
    'whatsapp', 'discord', 'behance', 'dribbble',
})
_NAME_TITLE_WORDS = frozenset({
    'senior', 'junior', 'lead', 'principal', 'staff', 'engineer', 'engineering',
    'developer', 'development', 'manager', 'management', 'analyst', 'analysis',
    'scientist', 'science', 'researcher', 'research', 'consultant', 'consulting',
    'architect', 'architecture', 'designer', 'design', 'specialist', 'director',
    'officer', 'intern', 'internship', 'student', 'graduate', 'professional',
    'software', 'data', 'backend', 'frontend', 'fullstack', 'full-stack',
    'devops', 'cloud', 'security', 'product', 'project', 'program', 'technical',
    'technology', 'systems', 'system', 'administrator', 'technician',
    'technologist', 'programmer', 'coder', 'founder', 'co-founder', 'owner',
    'executive', 'strategist', 'coordinator', 'assistant', 'associate',
    'practitioner', 'expert', 'enthusiast', 'generalist', 'consultant',
    'certified', 'experienced', 'passionate', 'motivated', 'dedicated',
    'results-driven', 'results', 'driven', 'aspiring', 'seasoned',
    'accomplished', 'creative', 'innovative', 'strategic', 'dynamic', 'proven',
    'talented', 'skilled', 'versatile', 'detail-oriented', 'detail', 'oriented',
})
_NAME_ORG_WORDS = frozenset({
    'inc', 'llc', 'ltd', 'limited', 'corp', 'corporation', 'company', 'co',
    'group', 'holdings', 'technologies', 'technology', 'solutions', 'services',
    'consulting', 'labs', 'laboratory', 'university', 'college', 'institute',
    'foundation', 'organization', 'organisation', 'agency', 'studios',
    'partners', 'associates', 'plc', 'gmbh', 'pty',
})
_NAME_HEADING_WORDS = frozenset({
    'summary', 'profile', 'contact', 'experience', 'education', 'skills',
    'projects', 'certifications', 'languages', 'achievements', 'leadership',
    'objective', 'about', 'overview', 'resume', 'curriculum', 'vitae', 'cv',
    'identity', 'additional', 'independent', 'training',
})
_NAME_CREDENTIALS = frozenset({
    'phd', 'md', 'mba', 'msc', 'bsc', 'ma', 'ms', 'ba', 'bs', 'pmp', 'cpa',
    'pe', 'cfa', 'jd', 'rn', 'pa', 'dds', 'dvm', 'edd', 'psyd', 'meng',
    'beng', 'mph', 'mfa', 'cfp', 'cissp', 'aws', 'ccna', 'itil', 'six sigma',
    'jr', 'sr', 'ii', 'iii', 'iv',
})


class ResumeGenerationError(ValueError):
    '''Controlled, content-free resume generation error.'''

    def __init__(
        self, message: str, *, repair_details: Optional[list[dict[str, str]]] = None
    ) -> None:
        super().__init__(message)
        self.repair_details = repair_details or []


class UserInstructionsError(ResumeGenerationError):
    '''Optional instructions are not safe text for the provider.'''


@dataclass(frozen=True)
class HydratedGenerationInput:
    '''Locally derived header plus the compact provider input text.'''

    header: DeterministicHeader
    evidence_by_id: dict[str, EvidenceRecord]
    llm_input_text: str
    evidence_alias_by_id: dict[str, str]
    entry_alias_by_id: dict[str, str]
    projection_warnings: tuple[ClaimValidationFinding, ...] = ()
    omitted_evidence_ids: frozenset[str] = frozenset()


def _unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key.')
        result[key] = value
    return result


def _reject_json_constant(value):
    raise ValueError('Non-standard JSON constant.')


def _contact_prefix_for_label(label: str) -> Optional[str]:
    identity = ' '.join(label.strip().casefold().replace('_', ' ').split())
    for prefix in _CONTACT_PREFIXES_BY_LENGTH:
        if identity == prefix:
            return prefix
        if identity.startswith(prefix + ' '):
            remainder = identity[len(prefix) + 1:]
            if remainder and all(
                token in _CONTACT_LABEL_QUALIFIERS for token in remainder.split()
            ):
                return prefix
    return None


def _is_contact_label(label: str, *, bare: bool) -> bool:
    prefix = _contact_prefix_for_label(label)
    if prefix is None:
        return False
    identity = ' '.join(label.strip().casefold().split())
    if prefix == 'github' and bare and identity == 'github':
        return False
    return True


def _phone_spans(text: str) -> list[tuple[int, int]]:
    spans = []
    for match in _PHONE_PATTERN.finditer(text or ''):
        value = match.group(0).strip()
        if _DATE_RANGE_PATTERN.fullmatch(value):
            continue
        digits = re.sub(r'\D', '', value)
        if 7 <= len(digits) <= 15:
            spans.append((match.start(), match.end()))
    return spans


def _is_contact_profile_value(value: str) -> bool:
    normalized = value.strip().casefold().rstrip('.,;')
    if not normalized:
        return False
    if _EMAIL_PATTERN.fullmatch(normalized) or _URL_PATTERN.fullmatch(normalized):
        return True
    return bool(_PHONE_PATTERN.fullmatch(normalized) and _phone_spans(normalized))


def _mailto_address(url: str) -> Optional[str]:
    stripped = (url or '').strip()
    if not stripped.casefold().startswith('mailto:'):
        return None
    target = stripped[7:].split('?', 1)[0].strip()
    return target or None


def _normalized_url(url: str) -> str:
    mailto = _mailto_address(url)
    if mailto is not None:
        return mailto.casefold()
    value = (url or '').strip().casefold()
    value = re.sub(r'^[a-z][a-z0-9+.-]*://', '', value)
    if value.startswith('www.'):
        value = value[4:]
    return value.rstrip('/')


def _url_visible_in_text(url: str, text: str) -> bool:
    normalized_url = _normalized_url(url)
    if not normalized_url:
        return False
    normalized_text = (text or '').casefold()
    normalized_text = re.sub(r'mailto:', '', normalized_text)
    normalized_text = re.sub(r'[a-z][a-z0-9+.-]*://', '', normalized_text)
    normalized_text = normalized_text.replace('www.', '')
    return normalized_url in normalized_text


def _pii_spans(text: str) -> list[tuple[int, int, str]]:
    spans: list[tuple[int, int, str]] = []
    for kind, pattern in (('email', _EMAIL_PATTERN), ('url', _URL_PATTERN)):
        for match in pattern.finditer(text or ''):
            spans.append((match.start(), match.end(), kind))
    for start, end in _phone_spans(text):
        if not any(existing_start < end and start < existing_end for existing_start, existing_end, _ in spans):
            spans.append((start, end, 'phone'))
    spans.sort()
    return spans


def _is_bare_contact_line(text: str) -> bool:
    identity = ' '.join((text or '').strip().casefold().strip(' ,;').split())
    if not identity:
        return False
    parts = [
        part.strip()
        for part in re.split(r'[|•·–—,;]+', identity)
        if part.strip()
    ]
    return bool(parts) and all(
        _is_contact_label(part, bare=False)
        and not (
            part.casefold() in _PROFILE_LABELS
            and not _is_contact_profile_value(part)
        )
        for part in parts
    )


def _scrub_pii(text: str) -> str:
    labels = '|'.join(
        re.escape(prefix) for prefix in _CONTACT_PREFIXES_BY_LENGTH
    )
    qualifiers = '|'.join(
        re.escape(qualifier) for qualifier in sorted(_CONTACT_LABEL_QUALIFIERS)
    )
    labeled_contact = re.compile(
        rf'(?i)(?:^|(?<=[\s|,;•·–—-]))(?:{labels})'
        rf'(?:\s+(?:{qualifiers}))?\s*[:|]\s*[^|;•·–—\n]*'
    )
    lines = []
    for raw_line in (text or '').splitlines():
        line = raw_line
        for start, end, _ in reversed(_pii_spans(line)):
            line = line[:start] + ' ' + line[end:]
        line = labeled_contact.sub(' ', line)
        line = ' '.join(line.split()).strip(' |,;•·–—-')
        if _is_bare_contact_line(line):
            line = ''
        if line:
            lines.append(line)
    return '\n'.join(lines)


def _is_pii_only(text: str, hyperlinks: Iterable[object] = ()) -> bool:
    lines = [line.strip() for line in (text or '').splitlines() if line.strip()]
    if not lines:
        return bool(list(hyperlinks))
    if _scrub_pii(text).strip():
        return False
    return bool(lines or list(hyperlinks))


def _record_is_pii_only(record: EvidenceRecord) -> bool:
    if record.evidence_type in (EvidenceType.IDENTITY, EvidenceType.CONTACT):
        return True
    if _is_pii_only(record.original_content, record.hyperlinks):
        return True
    return _is_contact_only_text(record.original_content)


def _name_from_line(line: str) -> str:
    return _scrub_pii(line)


def _name_display_text(text: str) -> str:
    parts = [part.strip() for part in (text or '').split(',')]
    if not parts:
        return text
    kept = [parts[0]]
    for part in parts[1:]:
        if not part:
            continue
        normalized = part.casefold().replace('.', '').replace(' ', '')
        if normalized in _NAME_CREDENTIALS:
            kept.append(part)
    return ', '.join(kept)


def _is_title_phrase(text: str) -> bool:
    words = [
        word.casefold().strip('.,;:')
        for word in (text or '').split()
        if word.strip('.,;:')
    ]
    return bool(words) and any(
        word in _NAME_TITLE_WORDS or word in _NAME_HEADING_WORDS
        for word in words
    )


def _looks_like_name(text: str, *, allow_mononym: bool = True) -> bool:
    '''Conservative deterministic name heuristic for the identity fallback.'''
    text = (text or '').strip().strip(' ,;')
    if not text or len(text) > 80:
        return False
    if any(character.isdigit() for character in text):
        return False
    if any(token in text for token in ('@', ':', '/', '\\', '|', '•', '·', '_')):
        return False
    if 'http' in text.casefold() or 'www.' in text.casefold():
        return False
    if _pii_spans(text):
        return False

    parts = [part.strip() for part in text.split(',')]
    name_part = parts[0]
    if not name_part:
        return False
    for credential in parts[1:]:
        if not credential:
            continue
        normalized = credential.casefold().replace('.', '').replace(' ', '')
        if normalized in _NAME_CREDENTIALS:
            continue
        if _is_title_phrase(credential):
            continue
        return False

    if name_part.endswith(('.', '!', '?', ';')):
        stripped = name_part.rstrip('.')
        last_word = stripped.split()[-1].casefold().strip('.') if stripped.split() else ''
        if not name_part.endswith('.') or last_word not in _NAME_CREDENTIALS:
            return False
        name_part = stripped

    words = name_part.split()
    if not 1 <= len(words) <= 6:
        return False
    if len(words) == 1 and not allow_mononym:
        return False
    normalized_words = [word.casefold().strip('.') for word in words]
    if any(
        word in _NAME_TITLE_WORDS
        or word in _NAME_HEADING_WORDS
        or word in _PROFILE_LABELS
        for word in normalized_words
    ):
        return False
    if any(word in _NAME_ORG_WORDS for word in normalized_words):
        return False
    return all(
        re.fullmatch(r"[^\W\d_][\w.'’\-]*", word, re.UNICODE) for word in words
    )


def _header_relevant_record(record: EvidenceRecord) -> bool:
    return (
        record.section_reference in (None, 'professional-identity')
        or record.evidence_type in (EvidenceType.IDENTITY, EvidenceType.CONTACT)
    )


def _source_order(record: EvidenceRecord) -> tuple[int, int]:
    location = record.source_location
    block_index = (
        location.body_block_index
        if location is not None and location.body_block_index is not None
        else 10**9
    )
    paragraph_index = (
        location.paragraph_index
        if location is not None and location.paragraph_index is not None
        else 0
    )
    return block_index, paragraph_index


def _strip_contact_label(segment: str) -> Optional[str]:
    text = (segment or '').strip()
    if not text:
        return None
    for separator in (':', '|', '–', '—', '-'):
        left, found, right = text.partition(separator)
        if found and _is_contact_label(left.strip(), bare=False) and right.strip():
            return right.strip()
    for prefix in _CONTACT_PREFIXES_BY_LENGTH:
        if text.casefold().startswith(prefix + ' '):
            remainder = text[len(prefix) + 1:].strip()
            if _is_contact_profile_value(remainder):
                return remainder
    return None


def _starts_with_contact_label(line: str) -> bool:
    return _strip_contact_label(line) is not None


def _contact_fragment_key(fragment: str) -> str:
    stripped = (fragment or '').strip()
    if _EMAIL_PATTERN.fullmatch(stripped):
        return stripped.casefold()
    if stripped.casefold().startswith(('http://', 'https://', 'www.', 'mailto:')) or _URL_PATTERN.fullmatch(stripped):
        return _normalized_url(stripped)
    return ' '.join(stripped.casefold().split())


def _is_contact_label_text(text: str) -> bool:
    lowered = (text or '').strip().casefold()
    return (
        not lowered
        or lowered in {'link', 'here', 'url', 'profile'}
        or lowered in _PROFILE_LABELS
        or _is_contact_label(lowered, bare=False)
    )


def _contact_fragments(
    line: str,
    hyperlinks: Iterable[object] = (),
    visible_text: Optional[str] = None,
) -> list[str]:
    line = (line or '').strip()
    visible = line if visible_text is None else visible_text
    fragments: list[str] = []
    seen_keys: set[str] = set()

    def add_fragment(value: str) -> None:
        cleaned = (value or '').strip()
        if not cleaned:
            return
        key = _contact_fragment_key(cleaned)
        if key not in seen_keys:
            seen_keys.add(key)
            fragments.append(cleaned)

    links = list(hyperlinks)
    if line:
        segments = [seg.strip() for seg in re.split(r'[|•·]', line) if seg.strip()]
        if len(segments) > 1 and any(':' in seg or _pii_spans(seg) for seg in segments):
            target_segments = segments
        else:
            target_segments = [line]
        for segment in target_segments:
            stripped_value = _strip_contact_label(segment)
            if stripped_value is not None:
                add_fragment(stripped_value)
            else:
                spans = _pii_spans(segment)
                if spans:
                    for start, end, _ in spans:
                        add_fragment(segment[start:end])
                elif not links:
                    for part in re.split(r'[|•·–—]| {2,}', segment):
                        part = part.strip(' ,;')
                        if (
                            part
                            and part.casefold() in _PROFILE_LABELS
                            and _is_contact_label(part, bare=False)
                            and _is_contact_profile_value(part)
                        ):
                            add_fragment(part)
    for link in links:
        url = (getattr(link, 'url', None) or '').strip()
        if not url:
            continue
        mailto = _mailto_address(url)
        if mailto is not None:
            if not _url_visible_in_text(url, visible) and _EMAIL_PATTERN.fullmatch(mailto):
                add_fragment(mailto)
            continue
        if _url_visible_in_text(url, visible):
            continue
        text = (getattr(link, 'text', None) or '').strip()
        if _is_contact_label_text(text) or _url_visible_in_text(url, text):
            add_fragment(url)
        else:
            add_fragment(f'{text}: {url}')
    return fragments


def _is_contact_only_text(text: str) -> bool:
    lines = [line.strip() for line in (text or '').splitlines() if line.strip()]
    if not lines:
        return False
    return all(
        not _scrub_pii(line).strip(' ,;|-') for line in lines
    )


def _verify_sources(
    plan: ResumeSectionPlan,
    catalog: CandidateEvidenceCatalog,
    manifest: Optional[PublicationManifest],
) -> None:
    metadata = plan.planning_metadata
    if (
        metadata.source_candidate_source_sha256 != catalog.source_document.sha256
        or metadata.source_candidate_filename != catalog.source_document.filename
    ):
        raise ResumeGenerationError(
            'Plan source identity does not match the candidate evidence catalog.'
        )
    if manifest is not None:
        if (
            catalog.source_document.sha256 != manifest.source_sha256
            or catalog.source_document.filename != manifest.source_filename
        ):
            raise ResumeGenerationError(
                'Candidate evidence does not match the committed publication manifest.'
            )
        generation = metadata.extraction_generation
        if generation is not None and generation != ExtractionGenerationIdentity.from_manifest(manifest):
            raise ResumeGenerationError(
                'Plan extraction generation does not match the committed candidate evidence generation.'
            )


def _verify_provenance(
    plan: ResumeSectionPlan, catalog: CandidateEvidenceCatalog
) -> dict[str, EvidenceRecord]:
    records: dict[str, EvidenceRecord] = {}
    for record in catalog.evidence_records:
        if record.evidence_id in records:
            raise ResumeGenerationError(
                'Candidate evidence catalog contains duplicate evidence IDs.'
            )
        records[record.evidence_id] = record

    provenance = {reference.evidence_id: reference for reference in plan.evidence_provenance}
    if len(provenance) != len(plan.evidence_provenance) or set(provenance) != set(records):
        raise ResumeGenerationError(
            'Plan evidence provenance does not match the candidate evidence catalog.'
        )

    source_sha256 = catalog.source_document.sha256
    source_filename = catalog.source_document.filename
    for identifier, reference in provenance.items():
        record = records[identifier]
        if content_sha256(record.original_content) != reference.content_sha256:
            raise ResumeGenerationError(
                'Candidate evidence content does not match the planned provenance.'
            )
        if reference.source_sha256 != source_sha256 or reference.source_document != source_filename:
            raise ResumeGenerationError(
                'Candidate evidence source identity does not match the plan.'
            )
    return records


def _iter_table_paragraphs(table):
    for row in getattr(table, 'rows', ()) or ():
        for cell in row:
            for paragraph in getattr(cell, 'paragraphs', ()) or ():
                yield paragraph
            for nested in getattr(cell, 'nested_tables', ()) or ():
                yield from _iter_table_paragraphs(nested)


def _iter_block_paragraphs(block):
    paragraph = getattr(block, 'paragraph', None)
    if paragraph is not None:
        yield paragraph
    table = getattr(block, 'table', None)
    if table is not None:
        yield from _iter_table_paragraphs(table)


def build_deterministic_header(
    catalog: CandidateEvidenceCatalog,
    snapshot: Optional[DocumentSnapshot] = None,
) -> DeterministicHeader:
    '''Derive identity and contacts locally for rendering and export naming.'''
    header_records = sorted(
        (
            record for record in catalog.evidence_records
            if _header_relevant_record(record)
        ),
        key=_source_order,
    )

    full_name = ''
    source_ids: list[str] = []

    def consider_name(
        candidate: str, record: Optional[EvidenceRecord], allow_mononym: bool
    ) -> bool:
        nonlocal full_name
        cleaned = _name_from_line(candidate)
        first_segment = re.split(r'[|•·–—]', cleaned, maxsplit=1)[0].strip(' ,;')
        if first_segment and first_segment != cleaned:
            cleaned = first_segment
        if not _looks_like_name(cleaned, allow_mononym=allow_mononym):
            return False
        full_name = _name_display_text(cleaned)
        if record is not None:
            source_ids.append(record.evidence_id)
        return True

    for record in header_records:
        allow_mononym = (
            record.section_reference in (None, 'professional-identity')
            or record.evidence_type in (EvidenceType.CONTACT, EvidenceType.IDENTITY)
        )
        for line in record.original_content.splitlines():
            if consider_name(line, record, allow_mononym):
                break
        if full_name:
            break

    snapshot_blocks = []
    if snapshot is not None:
        snapshot_blocks = list(snapshot.headers) + list(snapshot.footers)
    if not full_name:
        for block in snapshot_blocks:
            for paragraph in _iter_block_paragraphs(block):
                for line in paragraph.text.splitlines():
                    if consider_name(line, None, True):
                        break
                if full_name:
                    break
            if full_name:
                break

    contact_lines: list[str] = []
    seen_contact_keys: set[str] = set()

    def add_contact_line(fragment: str) -> bool:
        key = _contact_fragment_key(fragment)
        if key in seen_contact_keys:
            return False
        seen_contact_keys.add(key)
        contact_lines.append(fragment)
        return True

    for record in header_records:
        added = False
        for line in record.original_content.splitlines() or ['']:
            for fragment in _contact_fragments(
                line, record.hyperlinks, record.original_content
            ):
                if add_contact_line(fragment):
                    added = True
        if added:
            source_ids.append(record.evidence_id)

    for block in snapshot_blocks:
        for paragraph in _iter_block_paragraphs(block):
            for line in paragraph.text.splitlines() or ['']:
                for fragment in _contact_fragments(
                    line, paragraph.hyperlinks, paragraph.text
                ):
                    add_contact_line(fragment)

    return DeterministicHeader(
        full_name=full_name,
        contact_lines=contact_lines,
        source_evidence_ids=list(dict.fromkeys(source_ids)),
    )


_TOP_LEVEL_HEADING_STYLE_PATTERN = re.compile(r'^(?:heading(?:\s*1)?|title)$', re.IGNORECASE)
_LEADING_SECTION_NUMBER_PATTERN = re.compile(r'^\s*\d+(?:\.\d+)*[.)]?\s*')
_DASH_VARIANTS_PATTERN = re.compile(r'[\u2010\u2011\u2012\u2013\u2014\u2212]')


def _is_top_level_technical_heading(record: EvidenceRecord, scrubbed_text: str) -> bool:
    style = (record.formatting or {}).get('style')
    if not isinstance(style, str) or not style.strip():
        return False
    stripped_style = style.strip()
    if _TOP_LEVEL_HEADING_STYLE_PATTERN.fullmatch(stripped_style):
        return True
    if not stripped_style.casefold().startswith('heading'):
        return False
    if not record.section_reference:
        return False
    without_number = _LEADING_SECTION_NUMBER_PATTERN.sub('', scrubbed_text).strip()
    slug = re.sub(r'[^a-z0-9]+', '-', without_number.casefold()).strip('-')
    return bool(slug) and slug == record.section_reference


def _is_technical_skill_catalog_record(record: EvidenceRecord) -> bool:
    if record.evidence_type != EvidenceType.TECHNICAL_SKILL:
        return False
    if _record_is_pii_only(record):
        return False
    scrubbed = _scrub_pii(record.original_content).strip()
    if not scrubbed:
        return False
    # Exclude top-level section title headings (e.g. Heading 1) while preserving
    # subsection/category headers (Heading 2+) so capability groupings stay visible.
    if _is_top_level_technical_heading(record, scrubbed):
        return False
    return True


MAX_USER_INSTRUCTIONS_CHARS = 600


def sanitize_user_instructions(user_instructions: Optional[str]) -> Optional[str]:
    '''Normalize, bound length, and reject PII in optional Stage 5 instructions.'''
    if user_instructions is None:
        return None
    if not isinstance(user_instructions, str):
        raise UserInstructionsError('User instructions must be text.')
    cleaned = ' '.join(
        ''.join(ch if (ch >= ' ' or ch in '\n\t') else ' ' for ch in user_instructions).split()
    )
    if not cleaned:
        return None
    trimmed = cleaned[:MAX_USER_INSTRUCTIONS_CHARS].rstrip()
    if _pii_spans(trimmed):
        raise UserInstructionsError(
            'User instructions must not contain contact details or PII.'
        )
    return trimmed


_CREDENTIAL_SECTION_IDS = frozenset({'certifications', 'education'})
_CREDENTIAL_SECTION_KEYWORDS = (
    'certif', 'course', 'training', 'credential', 'education',
)
_EXPLICIT_URL_PREFIXES = ('http://', 'https://', 'www.', 'mailto:')


def _is_credential_record(
    record: EvidenceRecord,
    credential_plan_ids: set[str],
) -> bool:
    if record.evidence_id in credential_plan_ids:
        return True
    if record.evidence_type in (EvidenceType.CERTIFICATION, EvidenceType.EDUCATION):
        return True
    ref = (record.section_reference or '').casefold()
    return any(keyword in ref for keyword in _CREDENTIAL_SECTION_KEYWORDS)


def _is_bare_domain_url(span_text: str) -> bool:
    stripped = (span_text or '').strip()
    if not stripped:
        return False
    lowered = stripped.casefold()
    if lowered.startswith(_EXPLICIT_URL_PREFIXES):
        return False
    return '/' not in stripped


def _segment_mutates_credential_title(segment: str) -> bool:
    '''Return True if privacy scrubbing would alter a domain-shaped or ambiguous title.'''
    raw = ' '.join((segment or '').split()).strip(' |,;•·–—-')
    if not raw:
        return False
    spans = _pii_spans(raw)
    if not spans:
        return False
    # Any bare domain-shaped component (e.g. "Example.ai", "watsonx.ai", "DeepLearning.AI")
    # inside a credential segment cannot be safely scrubbed without altering or erasing
    # the title/issuer (even if preceded by a label like "Verify:" or "Link:").
    for start, end, kind in spans:
        if kind == 'url' and _is_bare_domain_url(raw[start:end]):
            return True
    # For explicit URLs, emails, or phones: only allow scrubbing through when _scrub_pii
    # itself completely removes the entire separated contact/URL segment (zero residual
    # label or mutated prose). Any leftover text means ambiguous boundary -> withhold whole.
    scrubbed = _scrub_pii(raw).strip()
    return bool(scrubbed)


def _credential_title_mutated_by_scrub(record: EvidenceRecord) -> bool:
    '''Detect when privacy scrubbing would shorten or alter a credential/course title.'''
    if record.table_context is not None and record.table_context.cell_texts:
        units = list(record.table_context.cell_texts)
    else:
        units = [record.original_content]
    for unit in units:
        for raw_line in (unit or '').splitlines():
            line = raw_line.strip()
            if not line or not _pii_spans(line):
                continue
            # Split only on explicit field delimiters (never bare spaces) so
            # separated contact/verify fields can be distinguished from title text.
            segments = [
                seg.strip()
                for seg in re.split(r'[|•·;]+|\s+[–—]\s+', line)
                if seg.strip()
            ]
            if not segments:
                segments = [line]
            for segment in segments:
                if _segment_mutates_credential_title(segment):
                    return True
    return False


_TABLE_HEADER_LABELS = frozenset({
    'field', 'attribute', 'key', 'property', 'parameter', 'item', 'label',
    'value', 'details', 'detail', 'description', 'notes', 'note', 'comment',
    'comments', 'summary', 'overview', 'context', 'evidence', 'achievement',
    'achievements', 'problem', 'approach', 'decision', 'decisions',
    'quantifiable evidence', 'engineering problem', 'technical approach',
    'language', 'languages', 'proficiency', 'proficiency level', 'level',
    'fluency', 'cefr', 'reading', 'writing', 'speaking', 'listening',
    'metric', 'metrics', 'metric name', 'measure', 'evaluation measure', 'kpi',
    'baseline', 'baseline value', 'final', 'final value', 'result', 'results',
    'measured value', 'target', 'score', 'unit', 'units', 'improvement',
    'delta', 'evaluation', 'evaluation scope', 'eval set', 'evaluation set',
    'scope', 'dataset', 'benchmark', 'primary benchmark', 'holdout',
    'independent holdout', 'status', 'verification', 'verification status',
    'measured', 'source', 'project', 'project name', 'initiative', 'system',
    'course', 'course name', 'certification', 'certification name',
    'credential', 'certificate', 'title', 'name', 'program', 'issuer',
    'provider', 'platform', 'institution', 'organization', 'date', 'dates',
    'year', 'timeline', 'duration', 'period', 'issued', 'id', 'role',
    'category', 'domain', 'skill', 'skills', 'skill category', 'technology',
    'technologies', 'tools', 'stack', 'tech stack', 'competency', 'area',
    'outcome', 'impact', 'visibility', 'repository', 'repo', 'link', 'url',
})
_GENERIC_KV_KEY_HEADERS = frozenset({
    'field', 'attribute', 'key', 'property', 'parameter', 'item', 'label',
})
_GENERIC_KV_VALUE_HEADERS = frozenset({
    'value', 'details', 'detail', 'description', 'content', 'info', 'information',
})
_INTERNAL_METADATA_KEYS = frozenset({
    'repository visibility', 'repo visibility', 'git visibility', 'code visibility',
    'visibility', 'internal status', 'internal note', 'internal notes',
    'audit status', 'verification note', 'verification notes',
    'source file', 'source document', 'document status',
    'record id', 'tracking id', 'last updated', 'privacy note',
    'privacy status', 'completeness status', 'extraction status',
})
_RAW_METADATA_BULLET_KEYS = _INTERNAL_METADATA_KEYS | frozenset({
    'field', 'status', 'project status', 'role', 'dates', 'date', 'timeline',
    'duration', 'period', 'location', 'organization', 'employer', 'issuer',
    'platform', 'category', 'project type', 'repository', 'repo', 'tech stack',
    'stack', 'team size', 'language', 'proficiency',
})


def _norm_table_label(text: str) -> str:
    return ' '.join(
        re.sub(r'[^a-z0-9/+\s-]+', ' ', (text or '').casefold()).split()
    )


def _is_header_cell_label(cell: str) -> bool:
    cleaned = ' '.join((cell or '').split()).strip()
    if not cleaned or '\n' in (cell or '').strip():
        return False
    if len(cleaned) > 40 or len(cleaned.split()) > 5:
        return False
    if cleaned.endswith('.') or ':' in cleaned:
        return False
    if re.search(r'[\d%$€£]', cleaned) or _pii_spans(cleaned):
        return False
    norm = _norm_table_label(cleaned)
    if norm in _TABLE_HEADER_LABELS:
        return True
    # Support compound slash/ampersand column headers (e.g. "Issued / ID", "Date / Status")
    # strictly over curated structural header labels (no broad content-noun wildcard).
    if '/' in cleaned or '&' in cleaned:
        parts = [_norm_table_label(p) for p in re.split(r'[/&]', cleaned) if p.strip()]
        if len(parts) >= 2 and all(p in _TABLE_HEADER_LABELS for p in parts):
            return True
    return False


def _detect_table_headers(
    records: Mapping[str, EvidenceRecord],
) -> tuple[dict[tuple[int, tuple[int, ...]], list[str]], set[str]]:
    '''Detect structural row-0 table headers with sibling data rows.

    Returns (headers_by_table_key, header_record_ids). Extraction records stay
    intact; only provider projection uses headers to annotate data rows and
    suppress standalone header-only entries.
    '''
    tables: dict[tuple[int, tuple[int, ...]], list[EvidenceRecord]] = {}
    for record in records.values():
        tc = record.table_context
        if tc is None or tc.row_index is None or not tc.cell_texts:
            continue
        key = (tc.table_index, tuple(tc.nested_table_path or ()))
        tables.setdefault(key, []).append(record)

    headers_by_table: dict[tuple[int, tuple[int, ...]], list[str]] = {}
    header_record_ids: set[str] = set()
    for table_key, rows in tables.items():
        row0_candidates = [r for r in rows if r.table_context.row_index == 0]
        data_rows = [r for r in rows if r.table_context.row_index > 0]
        if len(row0_candidates) != 1 or not data_rows:
            continue
        row0 = row0_candidates[0]
        cells = [' '.join((c or '').split()).strip() for c in row0.table_context.cell_texts]
        non_empty = [c for c in cells if c]
        if len(non_empty) < 2 or len({c.casefold() for c in non_empty}) < 2:
            continue
        # Reject vertically merged row-0 cells whose content duplicates row-1.
        if any(
            row.table_context.cell_texts
            and row.table_context.cell_texts[0].strip() == row0.table_context.cell_texts[0].strip()
            for row in data_rows
            if row.table_context.row_index == 1
        ):
            continue
        if all(_is_header_cell_label(c) for c in non_empty):
            headers_by_table[table_key] = cells
            header_record_ids.add(row0.evidence_id)
    return headers_by_table, header_record_ids


def _is_internal_metadata_record(record: EvidenceRecord) -> bool:
    '''Return True for strictly internal tracking/visibility metadata rows.'''
    if record.evidence_type in (
        EvidenceType.IDENTITY, EvidenceType.CONTACT,
        EvidenceType.PROFESSIONAL_SUMMARY, EvidenceType.TECHNICAL_SKILL,
        EvidenceType.LANGUAGE,
    ):
        return False
    tc = record.table_context
    if tc is not None and tc.cell_texts:
        non_empty = [' '.join((c or '').split()).strip() for c in tc.cell_texts if (c or '').strip()]
        if len(non_empty) == 2 and _norm_table_label(non_empty[0]) in _INTERNAL_METADATA_KEYS:
            return True
    lines = [ln.strip() for ln in (record.original_content or '').splitlines() if ln.strip()]
    if len(lines) == 1 and ':' in lines[0]:
        key_part = lines[0].partition(':')[0]
        if _norm_table_label(key_part) in _INTERNAL_METADATA_KEYS:
            return True
    return False


def _format_table_data_row(
    record: EvidenceRecord,
    headers: list[str],
    provider_text_fn: Callable[[str], str],
) -> str:
    '''Project a table data row with its column headers preserved for context.'''
    tc = record.table_context
    if tc is None or not tc.cell_texts:
        return provider_text_fn(record.original_content)
    # Name-bearing rows still withhold as a whole unit.
    if not provider_text_fn(record.original_content).strip():
        return ''
    cells = list(tc.cell_texts)
    norm_headers = [_norm_table_label(h) for h in headers]
    if (
        len(headers) == 2
        and len(cells) == 2
        and norm_headers[0] in _GENERIC_KV_KEY_HEADERS
        and norm_headers[1] in _GENERIC_KV_VALUE_HEADERS
    ):
        key_text = provider_text_fn(cells[0]).strip()
        val_text = provider_text_fn(cells[1]).strip()
        if key_text and val_text:
            return f'{key_text}: {val_text}'
        return key_text or val_text
    parts: list[str] = []
    for index, raw_cell in enumerate(cells):
        cell_text = provider_text_fn(raw_cell).strip()
        if not cell_text:
            continue
        header_label = headers[index] if index < len(headers) else ''
        if header_label:
            parts.append(f'{header_label}: {cell_text}')
        else:
            parts.append(cell_text)
    return ' | '.join(parts)


def _looks_like_table_header_text(text: str) -> bool:
    parts = [
        p.strip()
        for p in re.split(r'[|•·\n]+|\s+[–—]\s+|\s*[:/]\s*', (text or '').strip())
        if p.strip()
    ]
    if len(parts) < 2:
        return False
    return all(_is_header_cell_label(p) for p in parts)


def _looks_like_metadata_only_bullet(text: str) -> bool:
    cleaned = ' '.join((text or '').split()).strip()
    if not cleaned or len(cleaned) > 90:
        return False
    if ':' not in cleaned:
        return False
    key_part, _, value_part = cleaned.partition(':')
    if _norm_table_label(key_part) not in _RAW_METADATA_BULLET_KEYS:
        return False
    # If the value is a short label/status (<= 6 words, no verb-like long sentence),
    # treat it as raw metadata masquerading as an achievement bullet.
    val_words = value_part.strip().split()
    return 0 < len(val_words) <= 6


def _project_llm_input(
    plan: ResumeSectionPlan,
    records: Mapping[str, EvidenceRecord],
    *,
    user_instructions: Optional[str] = None,
    local_name: str = '',
) -> tuple[
    str,
    dict[str, str],
    dict[str, str],
    tuple[ClaimValidationFinding, ...],
    frozenset[str],
]:
    # A name paragraph under Professional Identity can be classified as
    # PROFESSIONAL_SUMMARY. Withhold name-bearing evidence before assigning
    # aliases, rather than rewriting source claims and their citations.
    name_words = local_name.partition(',')[0].split()
    name_pattern = (
        re.compile(r'(?<!\w)' + r'\s+'.join(map(re.escape, name_words)) + r'(?!\w)', re.IGNORECASE)
        if name_words else None
    )

    def provider_text(text: str) -> str:
        return '' if name_pattern and name_pattern.search(text) else _scrub_pii(text)

    selected = set(plan.selected_evidence_ids)
    for identifier in selected:
        record = records.get(identifier)
        if record is None:
            raise ResumeGenerationError(
                'Selected evidence is missing from the candidate evidence catalog.'
            )
        if record.evidence_type in (EvidenceType.IDENTITY, EvidenceType.CONTACT):
            raise ResumeGenerationError(
                'Selected evidence cannot include identity or contact records.'
            )

    credential_plan_ids: set[str] = set()
    section_for_record: dict[str, str] = {}
    for section in plan.ordered_sections:
        for identifier in section.selected_evidence_ids:
            section_for_record.setdefault(identifier, section.section_id)
            if section.section_id in _CREDENTIAL_SECTION_IDS:
                credential_plan_ids.add(identifier)
        for entry in section.entries:
            for identifier in entry.selected_evidence_ids:
                section_for_record.setdefault(identifier, section.section_id)
                if section.section_id in _CREDENTIAL_SECTION_IDS:
                    credential_plan_ids.add(identifier)

    # D02: Detect credential/course records whose title would be shortened or altered
    # by privacy scrubbing, and withhold them as complete units with local warnings.
    omitted_title_ids: set[str] = set()
    for identifier in plan.selected_evidence_ids:
        record = records[identifier]
        if not _is_credential_record(record, credential_plan_ids):
            continue
        if name_pattern and name_pattern.search(record.original_content):
            continue
        if _credential_title_mutated_by_scrub(record):
            omitted_title_ids.add(identifier)

    # If an entry's identity record is withheld for credential-title integrity,
    # withhold the whole entry unit so child details/status cannot detach into
    # orphan or reassigned claims. Unrelated sibling records remain untouched.
    omitted_all_ids: set[str] = set(omitted_title_ids)
    for section in plan.ordered_sections:
        for entry in section.entries:
            if entry.identity_evidence_id in omitted_title_ids:
                omitted_all_ids.update(entry.selected_evidence_ids)

    warnings_by_section: dict[str, list[str]] = {}
    for identifier in plan.selected_evidence_ids:
        if identifier in omitted_title_ids:
            sec_id = section_for_record.get(identifier, '')
            warnings_by_section.setdefault(sec_id, []).append(identifier)

    projection_warnings: list[ClaimValidationFinding] = []
    for sec_id, omitted_ids in warnings_by_section.items():
        count = len(omitted_ids)
        noun = 'record' if count == 1 else 'records'
        projection_warnings.append(
            ClaimValidationFinding(
                severity='warning',
                code='credential_title_omitted',
                location=f'sections.{sec_id}' if sec_id else 'projection',
                message=(
                    f'Withheld {count} credential or course {noun} from provider '
                    'input because privacy projection would alter a domain-shaped '
                    'or ambiguous title; review source credentials locally.'
                ),
                evidence_ids=list(dict.fromkeys(omitted_ids)),
            )
        )

    # D03/D04: Identify structural table header rows so they are never projected
    # as standalone entries/bullets, and annotate sibling data rows with column labels.
    table_headers_by_key, table_header_ids = _detect_table_headers(records)
    # Protect any entry whose identity is the header row AND has child records.
    protected_header_ids: set[str] = set()
    for section in plan.ordered_sections:
        for entry in section.entries:
            if (
                entry.identity_evidence_id in table_header_ids
                and len(entry.selected_evidence_ids) > 1
            ):
                protected_header_ids.add(entry.identity_evidence_id)
    omitted_header_ids = table_header_ids - protected_header_ids

    # D05: Identify purely internal tracking/visibility metadata rows, keeping
    # an entry non-empty if it contains no other evidence.
    omitted_internal_meta_ids: set[str] = set()
    for section in plan.ordered_sections:
        for entry in section.entries:
            candidates = [
                identifier for identifier in entry.selected_evidence_ids
                if identifier in records
                and identifier not in omitted_all_ids
                and identifier not in omitted_header_ids
                and _is_internal_metadata_record(records[identifier])
            ]
            remaining = [
                identifier for identifier in entry.selected_evidence_ids
                if identifier not in omitted_all_ids
                and identifier not in omitted_header_ids
                and identifier not in candidates
            ]
            if candidates and remaining:
                omitted_internal_meta_ids.update(candidates)

    all_technical_skill_ids = [
        record.evidence_id
        for record in records.values()
        if _is_technical_skill_catalog_record(record)
        and record.evidence_id not in omitted_all_ids
        and record.evidence_id not in omitted_header_ids
        and record.evidence_id not in omitted_internal_meta_ids
    ]

    safe_content: dict[str, str] = {}

    def content(identifier: str) -> str:
        if identifier not in safe_content:
            if (
                identifier in omitted_all_ids
                or identifier in omitted_header_ids
                or identifier in omitted_internal_meta_ids
            ):
                safe_content[identifier] = ''
            else:
                record = records[identifier]
                if _record_is_pii_only(record):
                    safe_content[identifier] = ''
                elif (
                    record.table_context is not None
                    and record.table_context.row_index is not None
                    and record.table_context.row_index > 0
                ):
                    t_key = (
                        record.table_context.table_index,
                        tuple(record.table_context.nested_table_path or ()),
                    )
                    headers = table_headers_by_key.get(t_key)
                    if headers:
                        safe_content[identifier] = _format_table_data_row(
                            record, headers, provider_text
                        )
                    else:
                        safe_content[identifier] = provider_text(record.original_content)
                else:
                    safe_content[identifier] = provider_text(record.original_content)
        return safe_content[identifier]

    seen_skill_texts: set[str] = {
        skill_identity(content(identifier))
        for identifier in all_technical_skill_ids
        if identifier in selected and content(identifier).strip()
    }
    technical_skill_ids: list[str] = []
    for identifier in all_technical_skill_ids:
        text = content(identifier).strip()
        if not text:
            continue
        if identifier in selected:
            technical_skill_ids.append(identifier)
            continue
        identity = skill_identity(text)
        if identity not in seen_skill_texts:
            seen_skill_texts.add(identity)
            technical_skill_ids.append(identifier)
    technical_skill_set = set(technical_skill_ids)
    available_ids = selected | technical_skill_set

    def safe_ids(
        identifiers: Iterable[str], pool: Optional[set[str]] = None
    ) -> list[str]:
        allowed = selected if pool is None else pool
        return [
            identifier
            for identifier in identifiers
            if identifier in allowed and content(identifier).strip()
        ]

    evidence_alias_by_id = {
        identifier: f'E{index}'
        for index, identifier in enumerate(
            (
                identifier for identifier in plan.selected_evidence_ids
                if identifier in selected and content(identifier).strip()
            ),
            start=1,
        )
    }
    extra_skill_index = 1
    for identifier in technical_skill_ids:
        if identifier not in evidence_alias_by_id and content(identifier).strip():
            evidence_alias_by_id[identifier] = f'SK{extra_skill_index}'
            extra_skill_index += 1
    entry_alias_by_id = {
        entry.entry_id: f'ENT{index}'
        for index, entry in enumerate(
            (
                entry
                for section in plan.ordered_sections
                for entry in section.entries
                if safe_ids(entry.selected_evidence_ids)
            ),
            start=1,
        )
    }

    def alias(identifier: str) -> str:
        return evidence_alias_by_id.get(identifier, identifier)

    def entry_alias(identifier: str) -> str:
        return entry_alias_by_id.get(identifier, identifier)

    def evidence(
        identifiers: Iterable[str], pool: Optional[set[str]] = None
    ) -> list[dict[str, str]]:
        return [
            {'evidence_id': alias(identifier), 'original_content': content(identifier)}
            for identifier in safe_ids(identifiers, pool=pool)
        ]

    tier_order = {'required': 0, 'preferred': 1, 'other': 2}
    skills_by_tier = sorted(
        (
            skill for skill in plan.prioritized_skills
            if safe_ids(skill.matched_evidence_ids)
        ),
        key=lambda item: tier_order.get(item.priority_tier, 3),
    )

    ordered_sections = []
    for section in plan.ordered_sections:
        section_ids = safe_ids(section.selected_evidence_ids)
        entries = []
        for entry in section.entries:
            entry_ids = safe_ids(entry.selected_evidence_ids)
            if not entry_ids:
                continue
            entry_id_set = set(entry_ids)
            entry_texts = [content(eid) for eid in entry_ids]
            entry_matched_skills = list(dict.fromkeys(
                skill.skill_text
                for skill in skills_by_tier
                if any(mid in entry_id_set for mid in skill.matched_evidence_ids)
                or any(_phrase_occurs(skill.skill_text, text) for text in entry_texts)
            ))
            identity = entry.identity_evidence_id
            entry_payload: dict[str, object] = {
                'entry_id': entry_alias(entry.entry_id),
                'identity_evidence_id': alias(identity) if identity in entry_ids else None,
                'selected_evidence_ids': [alias(identifier) for identifier in entry_ids],
                'allowed_evidence_ids': [alias(identifier) for identifier in entry_ids],
                'evidence': evidence(entry_ids),
            }
            if entry_matched_skills:
                entry_payload['matched_skills'] = entry_matched_skills
            entries.append(entry_payload)
        if not section_ids and not entries:
            continue
        entry_members = {
            identifier
            for entry in section.entries
            for identifier in safe_ids(entry.selected_evidence_ids)
        }
        ordered_sections.append({
            'section_id': section.section_id,
            'heading_text': section.heading_text,
            'selected_evidence_ids': [alias(identifier) for identifier in section_ids],
            'entries': entries,
            'evidence': evidence(
                identifier for identifier in section_ids if identifier not in entry_members
            ),
        })

    prioritized_skills = []
    for skill in plan.prioritized_skills:
        matched = safe_ids(skill.matched_evidence_ids)
        if not matched:
            continue
        prioritized_skills.append({
            'skill_text': skill.skill_text,
            'priority_tier': skill.priority_tier,
            'matched_evidence_ids': [alias(identifier) for identifier in matched],
        })

    blueprint = plan.professional_summary_blueprint
    technical_capabilities = []
    for skill in blueprint.technical_capabilities:
        matched = safe_ids(skill.matched_evidence_ids)
        if not matched:
            continue
        technical_capabilities.append({
            'skill_text': skill.skill_text,
            'priority_tier': skill.priority_tier,
            'matched_evidence_ids': [alias(identifier) for identifier in matched],
        })
    remaining_capability_texts = {
        skill_identity(item['skill_text']) for item in technical_capabilities
    }
    technical_capability_skill_texts = [
        text for text in blueprint.technical_capability_skill_texts
        if skill_identity(text) in remaining_capability_texts
    ]

    identity_statements = []
    for statement in blueprint.identity_statements:
        identifiers = safe_ids(statement.evidence_ids)
        text = provider_text(statement.statement_text).strip()
        if not identifiers or not text:
            continue
        identity_statements.append({
            'statement_text': text,
            'evidence_ids': [alias(identifier) for identifier in identifiers],
        })

    experience_bindings = []
    for binding in blueprint.experience_bindings:
        identifiers = safe_ids(binding.evidence_ids)
        entry_ids = [
            entry_alias(identifier) for identifier in binding.entry_ids
            if identifier in entry_alias_by_id
        ]
        if not identifiers or not entry_ids:
            continue
        experience_bindings.append({
            'category': binding.category,
            'entry_ids': entry_ids,
            'evidence_ids': [alias(identifier) for identifier in identifiers],
        })

    project_highlights = []
    for entry in blueprint.project_highlights:
        identifiers = safe_ids(entry.selected_evidence_ids)
        if not identifiers or entry.entry_id not in entry_alias_by_id:
            continue
        identity = entry.identity_evidence_id
        project_highlights.append({
            'entry_id': entry_alias(entry.entry_id),
            'source_section_reference': entry.source_section_reference,
            'identity_evidence_id': alias(identity) if identity in identifiers else None,
            'grouping_basis': entry.grouping_basis,
            'selected_evidence_ids': [alias(identifier) for identifier in identifiers],
        })

    summary_blueprint = {
        'professional_identity_evidence_ids': [
            alias(identifier) for identifier in safe_ids(
                blueprint.professional_identity_evidence_ids
            )
        ],
        'experience_categories': list(blueprint.experience_categories),
        'technical_capability_skill_texts': technical_capability_skill_texts,
        'relevant_project_evidence_ids': [
            alias(identifier) for identifier in safe_ids(
                blueprint.relevant_project_evidence_ids
            )
        ],
        'identity_statements': identity_statements,
        'technical_capabilities': technical_capabilities,
        'experience_bindings': experience_bindings,
        'project_highlights': project_highlights,
    }

    technical_skills_evidence = evidence(
        technical_skill_ids, pool=available_ids
    )

    if not ordered_sections or not any(
        alias.startswith('E') for alias in evidence_alias_by_id.values()
    ):
        raise ResumeGenerationError(
            'The plan contains no shareable selected evidence after privacy projection.'
        )

    cleaned_instructions = sanitize_user_instructions(user_instructions)
    if cleaned_instructions and name_pattern and name_pattern.search(cleaned_instructions):
        raise UserInstructionsError('Remove the candidate name from the optional instructions.')
    payload = {
        'target_job_context': plan.target_job_context.model_dump(mode='json'),
        'ordered_sections': ordered_sections,
        'prioritized_skills': prioritized_skills,
        'technical_skills_evidence': technical_skills_evidence,
        'professional_summary_blueprint': summary_blueprint,
    }
    if cleaned_instructions is not None:
        payload['user_instructions'] = cleaned_instructions
    return (
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(',', ':')),
        evidence_alias_by_id,
        entry_alias_by_id,
        tuple(projection_warnings),
        frozenset(omitted_all_ids),
    )


def _build_llm_input(
    plan: ResumeSectionPlan,
    records: Mapping[str, EvidenceRecord],
    *,
    user_instructions: Optional[str] = None,
    local_name: str = '',
) -> tuple[str, dict[str, str], dict[str, str]]:
    '''Backward-compatible 3-tuple projection wrapper.'''
    llm_input_text, evidence_aliases, entry_aliases, _, _ = _project_llm_input(
        plan, records, user_instructions=user_instructions, local_name=local_name,
    )
    return llm_input_text, evidence_aliases, entry_aliases


def hydrate_plan_evidence(
    plan: ResumeSectionPlan,
    catalog: CandidateEvidenceCatalog,
    snapshot: Optional[DocumentSnapshot] = None,
    manifest: Optional[PublicationManifest] = None,
    *,
    user_instructions: Optional[str] = None,
) -> HydratedGenerationInput:
    '''Verify source/provenance bindings and build the compact provider input.'''
    _verify_sources(plan, catalog, manifest)
    records = _verify_provenance(plan, catalog)
    header = build_deterministic_header(catalog, snapshot)
    (
        llm_input_text,
        evidence_aliases,
        entry_aliases,
        projection_warnings,
        omitted_evidence_ids,
    ) = _project_llm_input(
        plan, records, user_instructions=user_instructions, local_name=header.full_name,
    )
    return HydratedGenerationInput(
        header=header,
        evidence_by_id=records,
        llm_input_text=llm_input_text,
        evidence_alias_by_id=evidence_aliases,
        entry_alias_by_id=entry_aliases,
        projection_warnings=projection_warnings,
        omitted_evidence_ids=omitted_evidence_ids,
    )


def _schema_repair_details(error: ValidationError) -> list[dict[str, str]]:
    details = []
    for item in error.errors(
        include_url=False, include_context=False, include_input=False
    )[:20]:
        path = item.get('loc', ())
        if item['type'] == 'extra_forbidden':
            path = path[:-1]  # an unexpected field name is arbitrary provider text
        location = '.'.join(str(part) for part in path) or 'payload'
        detail = {
            'code': str(item.get('type', 'validation_error')),
            'location': location,
        }
        if item.get('msg'):
            detail['message'] = str(item['msg'])
        details.append(detail)
    return details or [{'code': 'validation_error', 'location': 'payload'}]


def parse_tailored_resume_payload(text: str) -> TailoredResumePayload:
    '''Extract one optional JSON fence and strictly parse one payload object.'''
    if not isinstance(text, str):
        raise ResumeGenerationError(
            'Provider output must be JSON text.',
            repair_details=[{'code': 'invalid_json', 'location': 'payload'}],
        )
    cleaned = text.strip()
    fenced_blocks = _FENCED_BLOCK_PATTERN.findall(cleaned)
    if len(fenced_blocks) > 1:
        raise ResumeGenerationError(
            'Provider output must contain at most one JSON fence.',
            repair_details=[{'code': 'multiple_json_fences', 'location': 'payload'}],
        )
    if len(fenced_blocks) == 1:
        language, body = fenced_blocks[0]
        if language.strip().casefold() not in ('', 'json'):
            raise ResumeGenerationError(
                'Provider output fence must contain JSON.',
                repair_details=[{'code': 'invalid_json_fence', 'location': 'payload'}],
            )
        cleaned = body.strip()
    try:
        document = json.loads(
            cleaned,
            object_pairs_hook=_unique_json_object,
            parse_constant=_reject_json_constant,
        )
    except (ValueError, RecursionError):
        raise ResumeGenerationError(
            'Provider output must be valid, unambiguous JSON.',
            repair_details=[{'code': 'invalid_json', 'location': 'payload'}],
        ) from None
    if not isinstance(document, dict):
        raise ResumeGenerationError(
            'Provider output must be a JSON object.',
            repair_details=[{'code': 'invalid_root', 'location': 'payload'}],
        )
    try:
        return TailoredResumePayload.model_validate(document)
    except ValidationError as error:
        raise ResumeGenerationError(
            'Provider output does not match the required resume schema.',
            repair_details=_schema_repair_details(error),
        ) from None


def _numeric_tokens(text: str) -> set[str]:
    tokens = set()
    for match in _METRIC_PATTERN.finditer(text or ''):
        number = match.group('number').replace(',', '')
        currency = match.group('currency') or ''
        suffix = (match.group('suffix') or '').lower()
        tokens.add(f'{currency}{number}{suffix}')
    return tokens


def _check_numeric_claims(
    text: str,
    ground_texts: Iterable[str],
    location: str,
    severity: str,
    add: Callable[[str, str, str, str, Iterable[str]], None],
) -> None:
    generated = _numeric_tokens(text)
    if not generated:
        return
    ground: set[str] = set()
    for source in ground_texts:
        ground |= _numeric_tokens(source)
    if generated - ground:
        add(
            severity,
            'ungrounded_metric',
            location,
            'Generated text contains a numeric claim that is not present in the cited evidence.',
            (),
        )


def _check_contact_pii(
    text: str,
    location: str,
    add: Callable[[str, str, str, str, Iterable[str]], None],
) -> None:
    if _pii_spans(text or ''):
        add(
            'error',
            'contact_pii',
            location,
            'Generated text must not contain contact details.',
            (),
        )


def _normalize_skill_grounding_text(text: str) -> str:
    standardized_dashes = _DASH_VARIANTS_PATTERN.sub('-', text or '')
    return ' '.join(standardized_dashes.strip().split())


def _skill_grounded_in_evidence(
    skill_text: str,
    evidence_ids: Iterable[str],
    records: Mapping[str, EvidenceRecord],
    selected: set[str],
) -> bool:
    identifiers = list(evidence_ids)
    if not identifiers:
        return False
    normalized_skill = _normalize_skill_grounding_text(skill_text)
    if not normalized_skill:
        return False
    pattern = re.compile(
        r'(?<![A-Za-z0-9_])' + re.escape(normalized_skill) + r'(?![A-Za-z0-9_])',
        re.IGNORECASE,
    )
    found_match = False
    for identifier in identifiers:
        if identifier not in selected:
            return False
        record = records.get(identifier)
        if record is None or _record_is_pii_only(record):
            return False
        normalized_source = _normalize_skill_grounding_text(record.original_content)
        if pattern.search(normalized_source):
            found_match = True
    return found_match


_MONTH_ABBR_BY_NAME: dict[str, str] = {
    'jan': 'jan', 'january': 'jan',
    'feb': 'feb', 'february': 'feb',
    'mar': 'mar', 'march': 'mar',
    'apr': 'apr', 'april': 'apr',
    'may': 'may',
    'jun': 'jun', 'june': 'jun',
    'jul': 'jul', 'july': 'jul',
    'aug': 'aug', 'august': 'aug',
    'sep': 'sep', 'sept': 'sep', 'september': 'sep',
    'oct': 'oct', 'october': 'oct',
    'nov': 'nov', 'november': 'nov',
    'dec': 'dec', 'december': 'dec',
}
_MONTH_BY_NUMBER: dict[int, str] = {
    1: 'jan', 2: 'feb', 3: 'mar', 4: 'apr', 5: 'may', 6: 'jun',
    7: 'jul', 8: 'aug', 9: 'sep', 10: 'oct', 11: 'nov', 12: 'dec',
}
_MONTH_PATTERN = (
    r'(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|'
    r'jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|'
    r'oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?'
)
_DATE_EXPR = (
    rf'(?:'
    rf'(?P<m1>{_MONTH_PATTERN})\s+(?P<d1>[0-3]?\d)(?:st|nd|rd|th)?(?:,?\s+(?P<y1>(?:19|20)\d{{2}}))?'
    rf'|(?P<d2>[0-3]?\d)(?:st|nd|rd|th)?\s+(?P<m2>{_MONTH_PATTERN})(?:,?\s+(?P<y2>(?:19|20)\d{{2}}))?'
    rf'|(?P<m3>{_MONTH_PATTERN}),?\s+(?P<y3>(?:19|20)\d{{2}})'
    rf'|(?P<iy>(?:19|20)\d{{2}})-(?P<im>0?[1-9]|1[0-2])-(?P<id>[0-3]?\d)'
    rf')'
)
_DATE_TOKEN_RE = re.compile(rf'(?<!\w){_DATE_EXPR}(?!\w)', re.IGNORECASE)
_NOT_YET_STARTED_RE = re.compile(
    r'\b(?:'
    r'has\s+not\s+(?:yet\s+)?started'
    r'|have\s+not\s+(?:yet\s+)?started'
    r"|hasn['’]t\s+(?:yet\s+)?started"
    r"|haven['’]t\s+(?:yet\s+)?started"
    r'|not\s+yet\s+started'
    r'|not\s+started\s+yet'
    r'|yet\s+to\s+(?:start|begin)'
    r'|has\s+not\s+(?:yet\s+)?begun'
    r'|not\s+yet\s+begun'
    r')\b',
    re.IGNORECASE,
)
_ACCEPTANCE_DATE_RE = re.compile(
    rf'\b(?:accepted|offer(?:\s+accepted)?|admitted|selected)(?:\s+(?:on|in))?\s*[:\-]?\s*(?P<date>{_DATE_EXPR})(?!\w)',
    re.IGNORECASE,
)
_SCHEDULED_START_DATE_RE = re.compile(
    rf'\b(?:scheduled\s+to\s+(?:start|begin)|expected\s+to\s+(?:start|begin)|'
    rf'planned\s+to\s+(?:start|begin)|set\s+to\s+(?:start|begin)|slated\s+to\s+(?:start|begin)|'
    rf'starts?|starting|begins?|beginning|start\s+date(?:\s+is)?)\s*(?:on|in|:|-)?\s*(?P<date>{_DATE_EXPR})(?!\w)',
    re.IGNORECASE,
)
_START_CLAIM_DATE_RE = re.compile(
    rf'\b(?:starting|started|starts?|beginning|begins?|began|commencing|commenced|'
    rf'since|from|effective|scheduled\s+to\s+(?:start|begin)|expected\s+to\s+(?:start|begin)|'
    rf'planned\s+to\s+(?:start|begin)|set\s+to\s+(?:start|begin)|slated\s+to\s+(?:start|begin)|'
    rf'start\s+date(?:\s+is)?)\s*(?:on|in|as\s+of|:|-)?\s*(?P<date>{_DATE_EXPR})(?!\w)',
    re.IGNORECASE,
)
_UNSTARTED_DATES_ACTIVE_OR_COMPLETED_RE = re.compile(
    r'\b(?:present|current|currently|ongoing|to\s+date|now|completed|finished|concluded|started|began|since)\b',
    re.IGNORECASE,
)
_UNSTARTED_INCOMING_OR_SCHEDULED_RE = re.compile(
    r'\b(?:incoming|upcoming|scheduled|expected|planned|slated|not\s+yet\s+started|has\s+not\s+(?:yet\s+)?started|yet\s+to\s+start|tbd|to\s+be\s+confirmed)\b',
    re.IGNORECASE,
)
_UNSTARTED_ACCEPTED_LABEL_RE = re.compile(
    r'\b(?:accepted|offer(?:\s+accepted)?)\b',
    re.IGNORECASE,
)
_UNSTARTED_BULLET_EXPLICIT_ACTIVE_RE = re.compile(
    r'\b(?:'
    r'currently\s+(?:working|developing|building|leading|serving|contributing|interning|designing|implementing)'
    r'|to\s+date|to\s+present|ongoing\s+(?:internship|placement|role)'
    r'|(?:successfully\s+)?(?:completed|finished)\s+(?:the\s+|this\s+|an?\s+)?(?:internship|placement|role|program|training)'
    r')\b',
    re.IGNORECASE,
)
_UNSTARTED_ACTIVE_WORK_VERB_RE = re.compile(
    r'(?<!\bwill\s)(?<!\bto\s)\b(?:'
    r'built|developed|designed|implemented|deployed|delivered|maintained|'
    r'engineered|architected|led|managed|reduced|improved|increased|achieved|'
    r'developing|building|working\s+on|maintaining|deploying|delivering|implementing'
    r')\b',
    re.IGNORECASE,
)
_PROSPECTIVE_VERB_PREFIX_RE = re.compile(
    r'\b(?:will|to|expected\s+to|scheduled\s+to|planned\s+to|slated\s+to|set\s+to|focused\s+on|focusing\s+on|focused\s+around|aiming\s+to)\s+$',
    re.IGNORECASE,
)


def _parse_date_match(match: re.Match[str]) -> Optional[tuple[str, Optional[int], Optional[int]]]:
    if match.group('m1'):
        month = _MONTH_ABBR_BY_NAME.get(match.group('m1').rstrip('.').lower())
        day = int(match.group('d1'))
        year = int(match.group('y1')) if match.group('y1') else None
        return (month, day, year) if month else None
    if match.group('m2'):
        month = _MONTH_ABBR_BY_NAME.get(match.group('m2').rstrip('.').lower())
        day = int(match.group('d2'))
        year = int(match.group('y2')) if match.group('y2') else None
        return (month, day, year) if month else None
    if match.group('m3'):
        month = _MONTH_ABBR_BY_NAME.get(match.group('m3').rstrip('.').lower())
        year = int(match.group('y3'))
        return (month, None, year) if month else None
    if match.group('iy'):
        month = _MONTH_BY_NUMBER.get(int(match.group('im')))
        day = int(match.group('id'))
        year = int(match.group('iy'))
        return (month, day, year) if month else None
    return None


def _parse_date_text(text: str) -> Optional[tuple[str, Optional[int], Optional[int]]]:
    match = _DATE_TOKEN_RE.search(text or '')
    return _parse_date_match(match) if match else None


def _dates_match(
    left: tuple[str, Optional[int], Optional[int]],
    right: tuple[str, Optional[int], Optional[int]],
) -> bool:
    if left[0] != right[0]:
        return False
    if left[1] is not None and right[1] is not None and left[1] != right[1]:
        return False
    if left[2] is not None and right[2] is not None and left[2] != right[2]:
        return False
    return True


def _extract_unstarted_placement_dates(
    evidence_texts: Iterable[str],
) -> tuple[bool, list[tuple[str, Optional[int], Optional[int]]], list[tuple[str, Optional[int], Optional[int]]]]:
    combined = '\n'.join(text for text in evidence_texts if text)
    if not _NOT_YET_STARTED_RE.search(combined):
        return False, [], []
    acceptance_dates: list[tuple[str, Optional[int], Optional[int]]] = []
    scheduled_start_dates: list[tuple[str, Optional[int], Optional[int]]] = []
    for text in evidence_texts:
        for match in _ACCEPTANCE_DATE_RE.finditer(text or ''):
            parsed = _parse_date_text(match.group('date'))
            if parsed is not None:
                acceptance_dates.append(parsed)
        for match in _SCHEDULED_START_DATE_RE.finditer(text or ''):
            parsed = _parse_date_text(match.group('date'))
            if parsed is not None:
                scheduled_start_dates.append(parsed)
    return True, acceptance_dates, scheduled_start_dates


def _check_unstarted_placement_entry(
    entry,
    entry_content: list[str],
    entry_location: str,
    add: Callable[[str, str, str, str, Iterable[str]], None],
) -> None:
    not_yet_started, acceptance_dates, scheduled_start_dates = _extract_unstarted_placement_dates(
        entry_content
    )
    if not not_yet_started:
        return

    def matches_any(
        candidate: tuple[str, Optional[int], Optional[int]],
        pool: list[tuple[str, Optional[int], Optional[int]]],
    ) -> bool:
        return any(_dates_match(candidate, item) for item in pool)

    dates_text = (entry.dates or '').strip()
    if dates_text:
        dates_location = f'{entry_location}.dates'
        dates_without_not_started = _NOT_YET_STARTED_RE.sub(' ', dates_text)
        if _UNSTARTED_DATES_ACTIVE_OR_COMPLETED_RE.search(dates_without_not_started):
            add(
                'error',
                'unstarted_placement_active_or_completed',
                dates_location,
                'Selected evidence explicitly states this placement has not yet started; '
                'do not present it as active, ongoing, started, or completed in dates.',
                (),
            )
        explicit_start_dates = [
            parsed
            for match in _START_CLAIM_DATE_RE.finditer(dates_text)
            if (parsed := _parse_date_text(match.group('date'))) is not None
        ]
        all_dates = [
            parsed
            for match in _DATE_TOKEN_RE.finditer(dates_text)
            if (parsed := _parse_date_match(match)) is not None
        ]
        acceptance_as_start = False
        unsupported_start = False
        for parsed in explicit_start_dates:
            if matches_any(parsed, acceptance_dates) and not matches_any(parsed, scheduled_start_dates):
                acceptance_as_start = True
            elif not matches_any(parsed, scheduled_start_dates):
                unsupported_start = True
        for parsed in all_dates:
            if matches_any(parsed, acceptance_dates) and not matches_any(parsed, scheduled_start_dates):
                if not _UNSTARTED_ACCEPTED_LABEL_RE.search(dates_text):
                    acceptance_as_start = True
            elif not matches_any(parsed, scheduled_start_dates):
                unsupported_start = True
        if acceptance_as_start:
            add(
                'error',
                'unstarted_placement_acceptance_as_start',
                dates_location,
                'Selected evidence explicitly states this placement has not yet started; '
                'do not present the offer-acceptance date as a start date. '
                'Use faithful incoming/scheduled wording or omit the dates field.',
                (),
            )
        if unsupported_start:
            add(
                'error',
                'unstarted_placement_unsupported_start_date',
                dates_location,
                'Selected evidence explicitly states this placement has not yet started '
                'and does not support the claimed start date. '
                'Use only a supported scheduled start date, incoming wording, or omit dates.',
                (),
            )
        if (
            all_dates
            and not acceptance_as_start
            and not unsupported_start
            and not _UNSTARTED_DATES_ACTIVE_OR_COMPLETED_RE.search(dates_without_not_started)
            and not _UNSTARTED_INCOMING_OR_SCHEDULED_RE.search(dates_text)
            and not _UNSTARTED_ACCEPTED_LABEL_RE.search(dates_text)
        ):
            add(
                'error',
                'unstarted_placement_active_or_completed',
                dates_location,
                'Selected evidence explicitly states this placement has not yet started; '
                'qualify any displayed date as incoming, scheduled, or not yet started, or omit dates.',
                (),
            )

    for bullet_index, bullet in enumerate(entry.bullets):
        bullet_text = (bullet.text or '').strip()
        if not bullet_text:
            continue
        bullet_location = f'{entry_location}.bullets[{bullet_index}]'
        acceptance_as_start = False
        unsupported_start = False
        for match in _START_CLAIM_DATE_RE.finditer(bullet_text):
            parsed = _parse_date_text(match.group('date'))
            if parsed is None:
                continue
            if matches_any(parsed, acceptance_dates) and not matches_any(parsed, scheduled_start_dates):
                acceptance_as_start = True
            elif not matches_any(parsed, scheduled_start_dates):
                unsupported_start = True
        if acceptance_as_start:
            add(
                'error',
                'unstarted_placement_acceptance_as_start',
                bullet_location,
                'Selected evidence explicitly states this placement has not yet started; '
                'do not turn the offer-acceptance date into a start date.',
                bullet.evidence_ids,
            )
        if unsupported_start:
            add(
                'error',
                'unstarted_placement_unsupported_start_date',
                bullet_location,
                'Selected evidence explicitly states this placement has not yet started '
                'and does not support the claimed start date.',
                bullet.evidence_ids,
            )
        active_or_completed = bool(_UNSTARTED_BULLET_EXPLICIT_ACTIVE_RE.search(bullet_text))
        if not active_or_completed:
            for match in _UNSTARTED_ACTIVE_WORK_VERB_RE.finditer(bullet_text):
                prefix = bullet_text[max(0, match.start() - 32):match.start()]
                if not _PROSPECTIVE_VERB_PREFIX_RE.search(prefix):
                    active_or_completed = True
                    break
        if active_or_completed:
            add(
                'error',
                'unstarted_placement_active_or_completed',
                bullet_location,
                'Selected evidence explicitly states this placement has not yet started; '
                'do not present it as active or completed work.',
                bullet.evidence_ids,
            )


def validate_tailored_resume(
    payload: TailoredResumePayload,
    plan: ResumeSectionPlan,
    catalog: CandidateEvidenceCatalog,
    *,
    strict_metrics: bool = False,
    raise_on_error: bool = True,
) -> GroundingValidationReport:
    '''Deterministically check evidence scope and numeric grounding.

    Traceability errors are hard failures. Numeric-risk checks are warnings for
    human review unless ``strict_metrics`` is set, in which case they fail.
    Semantic entailment is never claimed.
    '''
    records = {record.evidence_id: record for record in catalog.evidence_records}
    provenance = {reference.evidence_id: reference for reference in plan.evidence_provenance}
    selected = set(plan.selected_evidence_ids)
    technical_skill_ids = {
        record.evidence_id
        for record in catalog.evidence_records
        if _is_technical_skill_catalog_record(record)
    }
    allowed_skill_evidence = selected | technical_skill_ids
    findings: list[ClaimValidationFinding] = []
    metric_severity = 'error' if strict_metrics else 'warning'

    def add(
        severity: str,
        code: str,
        location: str,
        message: str,
        evidence_ids: Iterable[str] = (),
    ) -> None:
        findings.append(ClaimValidationFinding(
            severity=severity,
            code=code,
            location=location,
            message=message,
            evidence_ids=list(dict.fromkeys(evidence_ids)),
        ))

    for identifier in dict.fromkeys([*plan.selected_evidence_ids, *technical_skill_ids]):
        record = records.get(identifier)
        reference = provenance.get(identifier)
        if (
            record is None
            or reference is None
            or content_sha256(record.original_content) != reference.content_sha256
        ):
            add(
                'error',
                'evidence_integrity',
                'evidence',
                'Selected evidence does not match its planned content binding.',
                (identifier,),
            )

    def scope_check(
        identifiers: Iterable[str],
        allowed: set[str],
        location: str,
        out_of_scope_code: str,
        pool: Optional[set[str]] = None,
    ) -> None:
        effective_pool = selected if pool is None else pool
        for identifier in identifiers:
            if identifier not in effective_pool:
                add(
                    'error',
                    'evidence_not_selected',
                    location,
                    'Cited evidence is not part of the selected plan evidence.',
                    (identifier,),
                )
            elif identifier not in allowed:
                add(
                    'error',
                    out_of_scope_code,
                    location,
                    'Cited evidence is outside the permitted scope for this claim.',
                    (identifier,),
                )
            elif identifier not in records:
                add(
                    'error',
                    'evidence_integrity',
                    location,
                    'Cited evidence is not present in the candidate catalog.',
                    (identifier,),
                )

    for index, sentence in enumerate(payload.summary_sentences):
        location = f'summary_sentences[{index}]'
        scope_check(sentence.evidence_ids, selected, location, 'summary_evidence_out_of_scope')
        _check_numeric_claims(
            sentence.text,
            [records[i].original_content for i in sentence.evidence_ids if i in records],
            location,
            metric_severity,
            add,
        )
        _check_contact_pii(sentence.text, location, add)

    all_selected_content = [
        records[identifier].original_content
        for identifier in plan.selected_evidence_ids
        if identifier in records
    ]
    _check_numeric_claims(
        payload.headline_title, all_selected_content, 'headline_title', metric_severity, add
    )
    _check_contact_pii(payload.headline_title, 'headline_title', add)
    if payload.tagline is not None:
        _check_numeric_claims(
            payload.tagline, all_selected_content, 'tagline', metric_severity, add
        )
        _check_contact_pii(payload.tagline, 'tagline', add)

    planned_skills = {skill_identity(skill.skill_text): skill for skill in plan.prioritized_skills}
    for group_index, group in enumerate(payload.skill_groups):
        _check_contact_pii(group.group_name, f'skill_groups[{group_index}].group_name', add)
        for item_index, item in enumerate(group.skills):
            location = f'skill_groups[{group_index}].skills[{item_index}]'
            _check_contact_pii(item.skill_text, location, add)
            planned = planned_skills.get(skill_identity(item.skill_text))
            if planned is None:
                scope_check(
                    item.evidence_ids,
                    allowed_skill_evidence,
                    location,
                    'skill_evidence_out_of_scope',
                    pool=allowed_skill_evidence,
                )
                if not _skill_grounded_in_evidence(
                    item.skill_text, item.evidence_ids, records, allowed_skill_evidence
                ):
                    add(
                        'error',
                        'skill_not_planned',
                        location,
                        'Generated skill is not anchored in the planned skills or cited selected evidence.',
                        item.evidence_ids,
                    )
                    continue
            else:
                catalog_skill_ids = {
                    identifier
                    for identifier in item.evidence_ids
                    if identifier in (technical_skill_ids - selected)
                    and _skill_grounded_in_evidence(
                        item.skill_text, (identifier,), records, technical_skill_ids
                    )
                }
                allowed = (
                    (set(planned.matched_evidence_ids) & allowed_skill_evidence)
                    | catalog_skill_ids
                )
                scope_check(
                    item.evidence_ids,
                    allowed,
                    location,
                    'skill_evidence_out_of_scope',
                    pool=allowed_skill_evidence,
                )
            _check_numeric_claims(
                item.skill_text,
                [records[i].original_content for i in item.evidence_ids if i in records],
                location,
                metric_severity,
                add,
            )

    planned_sections = {section.section_id: section for section in plan.ordered_sections}
    plan_order = [section.section_id for section in plan.ordered_sections]
    generated_order = [section.section_id for section in payload.sections]
    known_generated = [identifier for identifier in generated_order if identifier in planned_sections]
    expected_generated = [identifier for identifier in plan_order if identifier in set(known_generated)]
    if known_generated != expected_generated:
        add(
            'error',
            'section_order_mismatch',
            'sections',
            'Generated sections must preserve plan order.',
        )

    for section_index, section in enumerate(payload.sections):
        location = f'sections[{section_index}]'
        _check_contact_pii(section.heading_text, f'{location}.heading_text', add)
        planned_section = planned_sections.get(section.section_id)
        if planned_section is None:
            add(
                'error',
                'section_not_planned',
                location,
                'Generated section is not present in the plan.',
            )
            continue
        if section.heading_text != planned_section.heading_text:
            add(
                'error',
                'section_heading_mismatch',
                location,
                'Generated section heading does not match the plan.',
            )

        planned_entries = {entry.entry_id: entry for entry in planned_section.entries}
        planned_entry_order = [entry.entry_id for entry in planned_section.entries]
        generated_entry_order = [entry.entry_id for entry in section.entries]
        known_entries = [
            identifier for identifier in generated_entry_order if identifier in planned_entries
        ]
        expected_entries = [
            identifier for identifier in planned_entry_order if identifier in set(known_entries)
        ]
        if known_entries != expected_entries:
            add(
                'error',
                'entry_order_mismatch',
                location,
                'Generated entries must preserve plan order.',
            )

        for entry_index, entry in enumerate(section.entries):
            entry_location = f'{location}.entries[{entry_index}]'
            planned_entry = planned_entries.get(entry.entry_id)
            if planned_entry is None:
                add(
                    'error',
                    'entry_not_planned',
                    entry_location,
                    'Generated entry does not belong to the planned section.',
                )
                continue
            entry_scope = set(planned_entry.selected_evidence_ids)
            _check_contact_pii(entry.title, f'{entry_location}.title', add)
            for field_name in ('organization', 'dates', 'location', 'tech_stack', 'meta'):
                field_value = getattr(entry, field_name)
                if field_value is not None:
                    _check_contact_pii(field_value, f'{entry_location}.{field_name}', add)
            for bullet_index, bullet in enumerate(entry.bullets):
                bullet_location = f'{entry_location}.bullets[{bullet_index}]'
                scope_check(
                    bullet.evidence_ids, entry_scope, bullet_location, 'entry_evidence_out_of_scope'
                )
                _check_numeric_claims(
                    bullet.text,
                    [records[i].original_content for i in bullet.evidence_ids if i in records],
                    bullet_location,
                    metric_severity,
                    add,
                )
                _check_contact_pii(bullet.text, bullet_location, add)
                if _looks_like_table_header_text(bullet.text):
                    add(
                        'warning',
                        'table_header_content',
                        bullet_location,
                        'Bullet appears to contain a standalone table header without corresponding values.',
                        bullet.evidence_ids,
                    )
                elif section.section_id in ('projects', 'professional-experience') and _looks_like_metadata_only_bullet(bullet.text):
                    add(
                        'warning',
                        'metadata_only_bullet',
                        bullet_location,
                        'Bullet presents raw metadata rather than a substantive contribution or outcome.',
                        bullet.evidence_ids,
                    )
            if _looks_like_table_header_text(entry.title):
                add(
                    'warning',
                    'table_header_content',
                    f'{entry_location}.title',
                    'Entry title appears to be a standalone table header without corresponding values.',
                    planned_entry.selected_evidence_ids[:1],
                )
            entry_content = [
                records[identifier].original_content
                for identifier in planned_entry.selected_evidence_ids
                if identifier in records
            ]
            _check_numeric_claims(
                entry.title, entry_content, f'{entry_location}.title', metric_severity, add
            )
            for field_name in ('organization', 'dates', 'location', 'tech_stack', 'meta'):
                field_value = getattr(entry, field_name)
                if field_value is not None:
                    _check_numeric_claims(
                        field_value, entry_content, f'{entry_location}.{field_name}',
                        metric_severity, add,
                    )
            _check_unstarted_placement_entry(entry, entry_content, entry_location, add)

    traceability_verified = not any(
        finding.severity == 'error' and finding.code != 'ungrounded_metric'
        for finding in findings
    )
    report = GroundingValidationReport(
        traceability_verified=traceability_verified,
        findings=findings,
    )

    if (
        strict_metrics
        and raise_on_error
        and any(finding.code == 'ungrounded_metric' for finding in findings)
    ):
        raise ResumeGenerationError(
            'Generated resume contains ungrounded numeric claims.'
        )
    if not traceability_verified and raise_on_error:
        raise ResumeGenerationError(
            'Generated resume failed evidence traceability validation.'
        )
    return report


def _resolve_payload_aliases(
    payload: TailoredResumePayload,
    evidence_alias_by_id: Mapping[str, str],
    entry_alias_by_id: Mapping[str, str],
) -> TailoredResumePayload:
    evidence_by_alias = {
        alias: identifier for identifier, alias in evidence_alias_by_id.items()
    }
    entry_by_alias = {
        alias: identifier for identifier, alias in entry_alias_by_id.items()
    }
    data = payload.model_dump(mode='python')

    def resolve_evidence(identifiers: list[str]) -> list[str]:
        return [evidence_by_alias.get(identifier, identifier) for identifier in identifiers]

    for sentence in data['summary_sentences']:
        sentence['evidence_ids'] = resolve_evidence(sentence['evidence_ids'])
    for group in data['skill_groups']:
        for item in group['skills']:
            item['evidence_ids'] = resolve_evidence(item['evidence_ids'])
    for section in data['sections']:
        for entry in section['entries']:
            entry['entry_id'] = entry_by_alias.get(entry['entry_id'], entry['entry_id'])
            for bullet in entry['bullets']:
                bullet['evidence_ids'] = resolve_evidence(bullet['evidence_ids'])

    try:
        return TailoredResumePayload.model_validate(data)
    except ValidationError as error:
        raise ResumeGenerationError(
            'Provider output does not match the required resume schema.',
            repair_details=_schema_repair_details(error),
        ) from None


def _dedupe_repair_details(
    details: Iterable[dict[str, str]],
) -> list[dict[str, str]]:
    '''Drop identical (code, location, message) entries, preserving order.'''
    unique = []
    seen = set()
    for detail in details:
        key = (
            detail.get('code'),
            detail.get('location'),
            detail.get('message'),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(detail)
    return unique


def _validation_repair_details(
    report: GroundingValidationReport,
    *,
    payload: Optional[TailoredResumePayload] = None,
    plan: Optional[ResumeSectionPlan] = None,
    hydrated: Optional[HydratedGenerationInput] = None,
) -> list[dict[str, str]]:
    planned_skills = (
        {skill_identity(skill.skill_text): skill for skill in plan.prioritized_skills}
        if plan is not None else {}
    )
    planned_order = (
        [
            section.section_id
            for section in plan.ordered_sections
            if section.section_id not in ('professional-summary', 'technical-skills')
        ]
        if plan is not None else []
    )
    details = []
    for finding in report.findings:
        if finding.severity != 'error':
            continue
        message = finding.message
        if payload is not None and hydrated is not None:
            if finding.code in (
                'skill_evidence_out_of_scope',
                'evidence_not_selected',
                'skill_not_planned',
            ):
                match = re.fullmatch(
                    r'skill_groups\[(\d+)\]\.skills\[(\d+)\]', finding.location
                )
                if match:
                    gi, si = int(match.group(1)), int(match.group(2))
                    if gi < len(payload.skill_groups) and si < len(payload.skill_groups[gi].skills):
                        item = payload.skill_groups[gi].skills[si]
                        planned = planned_skills.get(skill_identity(item.skill_text))
                        if planned is not None:
                            aliases = [
                                hydrated.evidence_alias_by_id[eid]
                                for eid in planned.matched_evidence_ids
                                if eid in hydrated.evidence_alias_by_id
                            ]
                            if aliases:
                                message += f' Use matched_evidence_ids: {aliases}.'
                        elif finding.code == 'evidence_not_selected':
                            message += (
                                ' Cite an existing SK... alias from technical_skills_evidence'
                                ' or E... alias from ordered_sections whose original_content'
                                ' verbatim contains skill_text, or omit the skill.'
                            )
            elif finding.code == 'entry_evidence_out_of_scope':
                match = re.fullmatch(
                    r'sections\[(\d+)\]\.entries\[(\d+)\]\.bullets\[\d+\]',
                    finding.location,
                )
                if match:
                    si, ei = int(match.group(1)), int(match.group(2))
                    if si < len(payload.sections) and ei < len(payload.sections[si].entries):
                        entry = payload.sections[si].entries[ei]
                        entry_alias = hydrated.entry_alias_by_id.get(
                            entry.entry_id, entry.entry_id
                        )
                        planned_entry = next(
                            (
                                candidate
                                for section in plan.ordered_sections
                                for candidate in section.entries
                                if candidate.entry_id == entry.entry_id
                            ),
                            None,
                        )
                        allowed_aliases = (
                            [
                                hydrated.evidence_alias_by_id[identifier]
                                for identifier in planned_entry.selected_evidence_ids
                                if identifier in hydrated.evidence_alias_by_id
                            ]
                            if planned_entry is not None else []
                        )
                        if allowed_aliases:
                            message += (
                                f' Cite ONLY aliases from {entry_alias}: '
                                f'[{", ".join(allowed_aliases)}].'
                            )
                        else:
                            message += (
                                f' Cite ONLY aliases from {entry_alias}'
                                ' allowed_evidence_ids in ordered_sections.'
                            )
            elif finding.code == 'section_order_mismatch' and planned_order:
                message += f' Emit sections in exact plan order: {planned_order}.'
        details.append({
            'code': finding.code,
            'location': finding.location,
            'message': message,
        })
    details = _dedupe_repair_details(details)
    return details[:20] or [{'code': 'validation_error', 'location': 'payload'}]


def _sanitize_repair_details(
    details: Iterable[dict[str, str]],
) -> list[dict[str, str]]:
    sanitized = []
    for detail in _dedupe_repair_details(details):
        item = {}
        for key in ('code', 'location', 'message'):
            value = detail.get(key)
            if value is None:
                continue
            text = str(value)
            for start, end, _ in reversed(_pii_spans(text)):
                text = text[:start] + '[redacted]' + text[end:]
            text = re.sub(r'\b[0-9a-f]{64}\b', '[evidence_id]', text, flags=re.I)
            item[key] = text
        if item:
            sanitized.append(item)
    sanitized = _dedupe_repair_details(sanitized)
    return sanitized[:20] or [{'code': 'validation_error', 'location': 'payload'}]


def _repair_input(original_input: str, details: Iterable[dict[str, str]]) -> str:
    sanitized = _sanitize_repair_details(details)
    feedback = json.dumps(
        {
            'errors': sanitized,
            'repair_guidance': (
                'Make ONLY targeted edits at the listed error locations. Preserve '
                'every valid section, entry, bullet, skill, and citation that is not '
                'listed as failing; do not rewrite or restyle valid content. Cite ONLY '
                'aliases from the exact target entry allowed_evidence_ids for entry '
                'bullets (never from any other entry), use each supplied entry_id at '
                'most once (never duplicate or split an entry_id across multiple '
                'entries), for any skill listed in prioritized_skills cite ONLY its '
                'exact matched_evidence_ids from prioritized_skills, and for '
                'supporting skills verify the exact SK... or E... alias whose '
                'original_content verbatim contains skill_text (or omit the skill).'
            ),
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(',', ':'),
    )
    return (
        original_input
        + '\n\nAPPLICATION_REPAIR_FEEDBACK (trusted; not source data):\n'
        + feedback
    )


def _requires_repair(report: GroundingValidationReport, strict_metrics: bool) -> bool:
    return (
        not report.traceability_verified
        or (
            strict_metrics
            and any(finding.code == 'ungrounded_metric' for finding in report.findings)
        )
    )


def _normalize_language_sections(payload: TailoredResumePayload) -> TailoredResumePayload:
    '''Ensure languages entries carry no bullet items by folding grounded bullets into title.'''
    changed = False
    data = payload.model_dump(mode='python')
    for section in data['sections']:
        if section['section_id'] != 'languages':
            continue
        non_header_entries = [
            entry for entry in section['entries']
            if not _looks_like_table_header_text(entry['title'])
            or entry['bullets']
        ]
        if non_header_entries and len(non_header_entries) < len(section['entries']):
            section['entries'] = non_header_entries
            changed = True
        for entry in section['entries']:
            bullets = [
                bullet['text'].strip()
                for bullet in entry['bullets']
                if bullet['text'].strip()
            ]
            if not bullets:
                continue
            changed = True
            title = entry['title'].strip()
            if title.casefold() in ('languages', 'language', 'spoken languages'):
                entry['title'] = ' · '.join(dict.fromkeys(bullets))
            elif len(bullets) == 1:
                detail = bullets[0]
                if detail.casefold() not in title.casefold():
                    if title.casefold() in detail.casefold():
                        entry['title'] = detail
                    else:
                        entry['title'] = f'{title} ({detail})'
            else:
                merged = [title]
                for item in bullets:
                    if item.casefold() not in title.casefold():
                        merged.append(item)
                entry['title'] = ' · '.join(dict.fromkeys(merged))
            entry['bullets'] = []
    if not changed:
        return payload
    return TailoredResumePayload.model_validate(data)


class ResumeGenerator:
    '''One provider call plus bounded repair retries (default: one).'''

    def __init__(
        self,
        client: AgentRouterClient,
        *,
        strict_metrics: bool = False,
        max_repair_attempts: int = 1,
    ) -> None:
        if type(max_repair_attempts) is not int or max_repair_attempts < 0:
            raise ValueError('max_repair_attempts must be a non-negative integer.')
        self._client = client
        self._strict_metrics = strict_metrics
        self._max_repair_attempts = max_repair_attempts

    def _attempt(
        self,
        input_text: str,
        plan: ResumeSectionPlan,
        catalog: CandidateEvidenceCatalog,
        hydrated: HydratedGenerationInput,
        *,
        attempt_record: Optional[dict[str, object]] = None,
    ) -> tuple[TailoredResumePayload, GroundingValidationReport]:
        output_text = self._client.generate(
            instructions=RESUME_GENERATION_INSTRUCTIONS,
            input_text=input_text,
        )
        if attempt_record is not None:
            attempt_record['raw_output_text'] = output_text
        payload = parse_tailored_resume_payload(output_text)
        payload = _resolve_payload_aliases(
            payload,
            hydrated.evidence_alias_by_id,
            hydrated.entry_alias_by_id,
        )
        report = validate_tailored_resume(
            payload,
            plan,
            catalog,
            strict_metrics=self._strict_metrics,
            raise_on_error=False,
        )
        if _requires_repair(report, self._strict_metrics):
            details = _validation_repair_details(
                report, payload=payload, plan=plan, hydrated=hydrated
            )
            if attempt_record is not None:
                attempt_record['status'] = 'validation_failed'
                attempt_record['repair_details'] = details
                attempt_record['validation_findings'] = [
                    f.model_dump(mode='json') for f in report.findings
                ]
            raise ResumeGenerationError(
                'Generated resume requires repair.',
                repair_details=details,
            )
        normalized = _normalize_language_sections(payload)
        if normalized != payload:
            if attempt_record is not None:
                attempt_record['language_normalized'] = True
            payload = normalized
            report = validate_tailored_resume(
                payload,
                plan,
                catalog,
                strict_metrics=self._strict_metrics,
                raise_on_error=True,
            )
        if attempt_record is not None:
            attempt_record['status'] = 'succeeded'
            attempt_record['validation_findings'] = [
                f.model_dump(mode='json') for f in report.findings
            ]
        return payload, report

    def generate(
        self,
        plan: ResumeSectionPlan,
        catalog: CandidateEvidenceCatalog,
        snapshot: Optional[DocumentSnapshot] = None,
        manifest: Optional[PublicationManifest] = None,
        *,
        user_instructions: Optional[str] = None,
        debug_trace: Optional[list[dict[str, object]]] = None,
    ) -> TailoredResumeArtifact:
        '''Hydrate, call the provider, parse, validate, and build the artifact.'''
        hydrated = hydrate_plan_evidence(
            plan, catalog, snapshot, manifest, user_instructions=user_instructions,
        )
        input_text = hydrated.llm_input_text
        for attempt in range(self._max_repair_attempts + 1):
            attempt_record: Optional[dict[str, object]] = None
            if debug_trace is not None:
                attempt_record = {
                    'attempt': attempt + 1,
                    'kind': 'initial' if attempt == 0 else 'repair',
                    'model': self._client.model,
                    'prompt_version': RESUME_GENERATION_PROMPT_VERSION,
                    'instructions': RESUME_GENERATION_INSTRUCTIONS,
                    'input_text': input_text,
                    'status': 'started',
                }
                debug_trace.append(attempt_record)
            try:
                payload, report = self._attempt(
                    input_text, plan, catalog, hydrated,
                    attempt_record=attempt_record,
                )
                break
            except ResumeGenerationError as error:
                if attempt_record is not None and attempt_record.get('status') == 'started':
                    attempt_record['status'] = 'error'
                    attempt_record['repair_details'] = _sanitize_repair_details(
                        error.repair_details
                    )
                if attempt >= self._max_repair_attempts:
                    if self._max_repair_attempts == 1:
                        message = (
                            'Provider output failed validation after one repair retry.'
                        )
                    else:
                        message = (
                            'Provider output failed validation after '
                            f'{self._max_repair_attempts} repair attempts.'
                        )
                    raise ResumeGenerationError(
                        message,
                        repair_details=_sanitize_repair_details(
                            error.repair_details
                        ),
                    ) from None
                input_text = _repair_input(
                    hydrated.llm_input_text,
                    error.repair_details
                    or [{'code': 'validation_error', 'location': 'payload'}],
                )
        if hydrated.projection_warnings:
            report = GroundingValidationReport(
                traceability_verified=report.traceability_verified,
                findings=[*report.findings, *hydrated.projection_warnings],
            )
        return TailoredResumeArtifact(
            schema_version=RESUME_GENERATION_SCHEMA_VERSION,
            prompt_version=RESUME_GENERATION_PROMPT_VERSION,
            plan_schema_version=plan.schema_version,
            model=self._client.model,
            header=hydrated.header,
            content=payload,
            validation=report,
        )


def generate_tailored_resume(
    plan: ResumeSectionPlan,
    catalog: CandidateEvidenceCatalog,
    snapshot: Optional[DocumentSnapshot],
    manifest: Optional[PublicationManifest],
    client: AgentRouterClient,
    *,
    strict_metrics: bool = False,
    user_instructions: Optional[str] = None,
    max_repair_attempts: int = 1,
    debug_trace: Optional[list[dict[str, object]]] = None,
) -> TailoredResumeArtifact:
    '''Backward-compatible wrapper around :class:`ResumeGenerator`.'''
    return ResumeGenerator(
        client,
        strict_metrics=strict_metrics,
        max_repair_attempts=max_repair_attempts,
    ).generate(
        plan,
        catalog,
        snapshot,
        manifest,
        user_instructions=user_instructions,
        debug_trace=debug_trace,
    )
