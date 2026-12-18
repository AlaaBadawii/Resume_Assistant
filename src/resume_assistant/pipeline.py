'''End-to-end Stages 1 -> 5 pipeline orchestrator with SHA-256 Stage 1 caching.'''

from __future__ import annotations

import fcntl
import hashlib
import os
import re
import stat
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

from resume_assistant import cli as cli_module
from resume_assistant import docx_renderer, publication_reader
from resume_assistant.cover_letter_generator import cover_letter_word_count
from resume_assistant.filenames import (
    build_cover_letter_stem,
    build_resume_stem,
    known_company,
    usable_role,
)
from resume_assistant.compact_selection import CoverageIndex
from resume_assistant.job_text import sanitize_job_description_text
from resume_assistant.llm_client import LLMProviderError
from resume_assistant.matching_models import CandidateJobMatch
from resume_assistant.models import CandidateEvidenceCatalog, DocumentSnapshot
from resume_assistant.private_input import read_artifact_text
from resume_assistant.private_output import PrivateOutput
from resume_assistant.publication import PublicationManifest
from resume_assistant.resume_generator import build_deterministic_header, sanitize_user_instructions
from resume_assistant.section_plan import ExtractionGenerationIdentity, PlanBudgets, ResumeSectionPlan, build_plan_budgets
from resume_assistant.section_planner import COMPACT_PLANNER_VERSION, PLANNER_VERSION, SectionPlanner

_SLUG_TOKEN_PATTERN = re.compile(r'[a-z0-9]+')


class PipelineInputError(ValueError):
    '''Controlled, content-free error for invalid pipeline inputs.'''


class PipelineStageError(RuntimeError):
    '''Identify the failed stage without interpolating exception text or paths.'''

    def __init__(self, stage: int, error: Exception, *, partial_output: bool = False) -> None:
        super().__init__(f'Stage {stage}/5 failed.')
        self.stage = stage
        self.error = error
        # True when the failed letter attempt left files in its own private folder.
        self.partial_output = partial_output


@dataclass(frozen=True)
class PipelineResult:
    '''Run metrics and private artifact paths (document names can identify the candidate).'''

    run_dir: Path
    master_sha256: str
    cache_hit: bool
    candidate_evidence_path: Path
    job_description_path: Path
    job_analysis_path: Path
    job_match_path: Path
    section_plan_path: Path
    resume_json_path: Path
    resume_docx_path: Path
    resume_pdf_path: Path
    pdf_page_count: int
    model: str
    prompt_version: str
    traceability_verified: bool
    findings: tuple[tuple[str, str, str], ...]
    skill_count: int
    supported_count: int
    partial_count: int
    gap_count: int
    not_assessable_count: int
    supported_requirements: tuple[str, ...]
    partial_requirements: tuple[str, ...]
    gap_requirements: tuple[str, ...]
    planned_section_counts: tuple[tuple[str, int], ...]
    compact_tier: int = 0
    overflow_warning: Optional[str] = None
    resume_preview_markdown: str = ''
    retained_components: tuple[int, int] | None = None
    debug_prompt_path: Optional[Path] = None


@dataclass(frozen=True)
class CoverLetterResult:
    '''Run metrics and private artifact paths for a cover letter.'''

    run_dir: Path
    master_sha256: str
    cache_hit: bool
    prepared_cache_reused: bool
    candidate_evidence_path: Path
    job_description_path: Path
    job_analysis_path: Path
    job_match_path: Path
    section_plan_path: Path
    cover_letter_json_path: Path
    cover_letter_docx_path: Path
    cover_letter_pdf_path: Path
    pdf_page_count: int
    word_count: int
    model: str
    prompt_version: str
    traceability_verified: bool
    findings: tuple[tuple[str, str, str], ...]
    cover_letter_text: str
    overflow_warning: Optional[str] = None
    debug_prompt_path: Optional[Path] = None


@dataclass(frozen=True)
class _PreparedPipeline:
    master_sha256: str
    cache_hit: bool
    cached_evidence_path: Path
    candidate_name: str
    run_dir: Path
    jd_txt_path: Path
    job_analysis_path: Path
    job_match_path: Path
    section_plan_path: Path
    match: CandidateJobMatch
    plan: ResumeSectionPlan
    prepared_reused: bool
    retained_components: tuple[int, int]


def _retained_components(plan, match, catalog):
    eligible = {row.evidence_id for row in plan.evidence_provenance if row.content_eligible}
    index = CoverageIndex(match, (r for r in catalog.evidence_records if r.evidence_id in eligible))
    retained = index.mask(plan.selected_evidence_ids).bit_count()
    supported = sum(component.status == 'supported' for _, _, component, _ in index.rows)
    return retained, supported


def _compute_file_sha256(path: Path) -> str:
    '''Stream-hash a regular non-symlink Master Resume DOCX cleanly.'''
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    try:
        info = path.stat(follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode):
            raise PipelineInputError('Master Resume must be a regular file.')
        fd = os.open(path, flags)
    except FileNotFoundError:
        raise PipelineInputError(
            'Master Resume could not be found at data/private/Master_Resume.docx.'
        ) from None
    except OSError:
        raise PipelineInputError('Master Resume file could not be read.') from None

    digest = hashlib.sha256()
    try:
        handle = os.fdopen(fd, 'rb')
    except BaseException:
        os.close(fd)
        raise
    with handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _slug_from_text(text: str, *, max_tokens: int = 6, max_len: int = 44) -> str:
    tokens = _SLUG_TOKEN_PATTERN.findall(text.lower())
    return '-'.join(tokens[:max_tokens])[:max_len].strip('-')


def _job_slug(job_description_text: str) -> str:
    for raw_line in job_description_text.splitlines():
        cleaned = re.sub(r'^[#*\-\s]+', '', raw_line).rstrip(':').strip()
        if not usable_role(cleaned):
            continue
        slug = _slug_from_text(cleaned)
        if slug:
            return slug
    return 'job'


def _job_slug_from_analysis(analysis) -> Optional[str]:
    parts: list[str] = []
    company = getattr(getattr(analysis, 'company_name', None), 'value', None)
    role = getattr(getattr(analysis, 'role_title', None), 'value', None)
    if known_company(company):
        parts.append(company.strip())
    if usable_role(role):
        parts.append(role.strip())
    if not parts:
        return None
    slug = _slug_from_text(' '.join(parts), max_tokens=7, max_len=48)
    return slug or None


def _allocate_run_dir(
    processed_dir: Path,
    slug: str,
    *,
    stamp: Optional[str] = None,
    previous: Path | None = None,
) -> Path:
    runs_dir = processed_dir / 'runs'
    used_stamp = stamp or datetime.now().strftime('%Y%m%d_%H%M%S')
    with PrivateOutput(processed_dir.parents[2], runs_dir / '.reservation') as target:
        return target.allocate_run(f'{used_stamp}_{slug or "job"}', previous.name if previous else None)


_LETTER_ATTEMPTS_DIR = 'cover-letter-attempts'
_LETTER_JSON = 'cover_letter.json'
_LETTER_SUFFIXES = ('_Cover_Letter.docx', '_Cover_Letter.pdf')


def _has_letter_components(root: Path, folder: Path) -> bool:
    '''List folder through pinned no-follow handles; any letter output marks it occupied.'''
    with PrivateOutput(root, folder / _LETTER_JSON, create_parents=False) as target:
        names = target.list_names()
    return any(
        name in (_LETTER_JSON, _LETTER_ATTEMPTS_DIR) or name.endswith(_LETTER_SUFFIXES)
        for name in names
    )


def _allocate_letter_dir(root: Path, run_dir: Path) -> Path:
    '''Use run_dir for the first letter export, else reserve a fresh private attempt folder.

    Callers hold the project-root lock, so the occupancy check and the exclusive
    reservation cannot interleave with another application-managed attempt.
    '''
    if not _has_letter_components(root, run_dir):
        return run_dir
    with PrivateOutput(root, run_dir / _LETTER_ATTEMPTS_DIR / '.reservation') as target:
        return target.allocate_run('attempt')


def format_resume_preview_markdown(artifact) -> str:
    '''Render a clean Markdown preview of the generated TailoredResumeArtifact.'''
    content = artifact.content
    lines: list[str] = []
    if content.headline_title.strip():
        lines.append(f'### {content.headline_title.strip()}')
    if content.tagline and content.tagline.strip():
        lines.append(f'*{content.tagline.strip()}*')

    summary = [s.text.strip() for s in content.summary_sentences if s.text.strip()]
    if summary:
        lines.extend(['', '#### Summary', ' '.join(summary)])

    groups = [
        (g.group_name.strip(), [item.skill_text.strip() for item in g.skills if item.skill_text.strip()])
        for g in content.skill_groups
    ]
    groups = [(name, items) for name, items in groups if items]
    if groups:
        lines.extend(['', '#### Technical Skills'])
        for group_name, items in groups:
            lines.append(f'- **{group_name}:** {" · ".join(items)}')

    for section in content.sections:
        if section.section_id in ('professional-summary', 'technical-skills'):
            continue
        if not section.entries:
            continue
        lines.extend(['', f'#### {section.heading_text.strip()}'])
        if section.section_id == 'languages':
            lang_items: list[str] = []
            for entry in section.entries:
                title = entry.title.strip()
                details = [
                    (v or '').strip()
                    for v in (entry.meta, entry.organization, entry.dates, entry.location)
                    if (v or '').strip() and (v or '').strip().casefold() not in title.casefold()
                ]
                if title and details:
                    lang_items.append(f'{title} ({", ".join(details)})')
                elif title:
                    lang_items.append(title)
            if lang_items:
                lines.append(' · '.join(dict.fromkeys(lang_items)))
            continue
        for entry in section.entries:
            title = entry.title.strip()
            org = (entry.organization or '').strip()
            head = f'{title} — {org}' if org and org.casefold() not in title.casefold() else title
            meta_pieces = [
                p.strip() for p in (entry.dates, entry.location, entry.meta)
                if p and p.strip()
            ]
            suffix = f' *({" | ".join(meta_pieces)})*' if meta_pieces else ''
            lines.append(f'**{head}**{suffix}')
            for bullet in entry.bullets:
                text = bullet.text.strip()
                if text:
                    lines.append(f'- {text}')
    return '\n'.join(lines) if lines else '_No preview content available._'


def _retry_on_503(
    fn: Callable[[], object],
    *,
    max_attempts: int = 3,
    delay_seconds: float = 10.0,
    sleep_fn: Callable[[float], None] = time.sleep,
):
    for attempt in range(1, max_attempts + 1):
        try:
            return fn()
        except LLMProviderError as error:
            if error.status_code == 503 and attempt < max_attempts:
                sleep_fn(delay_seconds)
                continue
            raise


def _count_pdf_pages(pdf_path: Path) -> int:
    return docx_renderer.pdf_page_count(pdf_path.read_bytes())


def _find_prepared_run(
    runs_dir: Path, canonical_jd: str, budgets: PlanBudgets,
    catalog: CandidateEvidenceCatalog, snapshot: DocumentSnapshot | None,
    manifest: PublicationManifest | None, *, policy=PLANNER_VERSION,
) -> tuple[Path, CandidateJobMatch, ResumeSectionPlan] | None:
    '''Reuse the newest source-valid plan for these inputs and effective budgets.'''
    try:
        if runs_dir.is_symlink() or not runs_dir.is_dir():
            return None
        with os.scandir(runs_dir) as children:
            entries = sorted(
                (child.stat(follow_symlinks=False).st_mtime_ns, Path(child.path))
                for child in children if child.is_dir(follow_symlinks=False)
            )
    except OSError:
        return None

    generation = ExtractionGenerationIdentity.from_manifest(manifest) if manifest else None
    for _, run_dir in reversed(entries):
        try:
            if read_artifact_text(run_dir / 'job_description.txt', artifact='job_description') != canonical_jd:
                continue
            plan = cli_module._load_section_plan_artifact(run_dir / 'section_plan.json')
            metadata = plan.planning_metadata
            if (metadata.planner_version != policy or plan.budgets != budgets or metadata.extraction_generation != generation
                    or metadata.source_candidate_source_sha256 != catalog.source_document.sha256):
                continue
            analysis = cli_module._load_job_analysis_artifact(run_dir / 'job_analysis.json')
            if any(quote not in canonical_jd for _, quote in analysis.quoted_items()):
                continue
            match = cli_module._load_job_match_artifact(run_dir / 'job_match.json')
            SectionPlanner(budgets).validate_result(
                plan, analysis, match, catalog, snapshot,
                manifest_available=manifest is not None, extraction_generation=generation,
            )
        except (ValueError, OSError):
            # Partial, superseded, or corrupt runs are cache misses.
            continue
        return run_dir, match, plan
    return None


def _prepare_pipeline(
    sanitized_job_description: str,
    *,
    root: Path,
    processed_dir: Path,
    resolved_master: Path,
    resolved_preset: Optional[str],
    explicit_preset: bool,
    max_projects: Optional[int],
    max_certifications: Optional[int],
    projects_first: bool,
    include_languages: bool,
    force_extract: bool,
    reuse_prepared: bool,
    notify: Callable[[float, str], None],
    sleep_fn: Callable[[float], None],
) -> _PreparedPipeline:
    '''Run Stages 1 -> 4, optionally reusing a matching prepared run.'''
    canonical_jd = sanitized_job_description.strip() + '\n'

    stage = 1
    try:
        notify(0.05, 'Stage 1/5: Checking Master Resume evidence cache...')
        master_sha256 = _compute_file_sha256(resolved_master)
        sha12 = master_sha256[:12]
        cache_dir = processed_dir / 'cache'
        cached_evidence_path = cache_dir / f'candidate_evidence_{sha12}.json'
        cached_snapshot_path = cache_dir / f'document_snapshot_{sha12}.json'
        cache_hit = False
        if not force_extract and cached_evidence_path.is_file() and not cached_evidence_path.is_symlink():
            try:
                snapshot, catalog, manifest, _ = publication_reader.load_committed_pair(
                    root, cached_evidence_path
                )
                if catalog.source_document.sha256 == master_sha256:
                    cache_hit = True
            except Exception:  # noqa: BLE001
                cache_hit = False

        if not cache_hit:
            notify(0.10, 'Stage 1/5: Extracting Master Resume evidence...')
            catalog, snapshot, *_ = cli_module.run_extract_master(
                project_root=root,
                master_path=resolved_master,
                evidence_output_path=cached_evidence_path,
                snapshot_output_path=cached_snapshot_path,
            )
        candidate_name = build_deterministic_header(catalog, snapshot).full_name
    except Exception as error:  # noqa: BLE001
        raise PipelineStageError(stage, error) from None

    stage = 2
    try:
        if reuse_prepared and cache_hit:
            budgets = build_plan_budgets(
                preset=resolved_preset, max_projects=max_projects, max_certifications=max_certifications,
                projects_first=projects_first, include_languages=include_languages,
            )
            reusable = _find_prepared_run(
                processed_dir / 'runs', canonical_jd, budgets, catalog, snapshot, manifest,
                policy=COMPACT_PLANNER_VERSION if explicit_preset and resolved_preset == 'compact-1page' else PLANNER_VERSION,
            )
            if reusable is not None:
                run_dir, match, plan = reusable
                notify(0.60, 'Stages 2–4/5: Reusing validated job analysis, match and plan...')
                return _PreparedPipeline(
                    master_sha256, cache_hit, cached_evidence_path, candidate_name,
                    run_dir, run_dir / 'job_description.txt', run_dir / 'job_analysis.json',
                    run_dir / 'job_match.json', run_dir / 'section_plan.json', match, plan,
                    prepared_reused=True, retained_components=_retained_components(plan, match, catalog),
                )

        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        initial_slug = _job_slug(sanitized_job_description)
        run_dir = _allocate_run_dir(processed_dir, initial_slug, stamp=stamp)
        jd_txt_path = run_dir / 'job_description.txt'
        job_analysis_path = run_dir / 'job_analysis.json'

        with PrivateOutput(root, jd_txt_path) as jd_target:
            jd_target.write_bytes(canonical_jd.encode('utf-8'))

        notify(0.25, 'Stage 2/5: Analyzing target job description...')
        _in_p, _out_p, _model_name, analysis = _retry_on_503(
            lambda: cli_module.run_analyze_job(
                project_root=root,
                input_path=jd_txt_path,
                output_path=job_analysis_path,
                max_repair_attempts=1,
            ),
            sleep_fn=sleep_fn,
        )

        refined_slug = _job_slug_from_analysis(analysis)
        if refined_slug and refined_slug != initial_slug:
            run_dir = _allocate_run_dir(processed_dir, refined_slug, stamp=stamp, previous=run_dir)
            jd_txt_path = run_dir / 'job_description.txt'
            job_analysis_path = run_dir / 'job_analysis.json'

        job_match_path = run_dir / 'job_match.json'
        section_plan_path = run_dir / 'section_plan.json'

        stage = 3
        notify(0.45, 'Stage 3/5: Matching candidate evidence against job requirements...')
        match = cli_module.run_match_job(
            project_root=root,
            analysis_path=job_analysis_path,
            candidate_evidence_path=cached_evidence_path,
            output_path=job_match_path,
        )

        stage = 4
        notify(0.60, 'Stage 4/5: Planning sections and evidence budgets...')
        _plan_path, plan = cli_module.run_plan_sections(
            project_root=root,
            analysis_path=job_analysis_path,
            match_path=job_match_path,
            candidate_evidence_path=cached_evidence_path,
            output_path=section_plan_path,
            max_projects=max_projects,
            max_certifications=max_certifications,
            projects_first=projects_first,
            include_languages=include_languages,
            preset=resolved_preset, explicit_preset=explicit_preset,
        )

        return _PreparedPipeline(
            master_sha256=master_sha256,
            cache_hit=cache_hit,
            cached_evidence_path=cached_evidence_path,
            candidate_name=candidate_name,
            run_dir=run_dir,
            jd_txt_path=jd_txt_path,
            job_analysis_path=job_analysis_path,
            job_match_path=job_match_path,
            section_plan_path=section_plan_path,
            match=match,
            plan=plan,
            prepared_reused=False, retained_components=_retained_components(plan, match, catalog),
        )
    except Exception as error:  # noqa: BLE001
        raise PipelineStageError(stage, error) from None


class _ImplicitCompact(str):
    """Distinguish the historical pipeline default from an explicitly requested preset."""


_DEFAULT_PRESET = _ImplicitCompact('compact-1page')


def run_resume_pipeline(
    job_description_text: str,
    *,
    master_path: Optional[Path | str] = None,
    user_instructions: Optional[str] = None,
    preset: Optional[str] = _DEFAULT_PRESET,
    max_projects: Optional[int] = None,
    max_certifications: Optional[int] = None,
    projects_first: bool = False,
    include_languages: bool = False,
    page_size: str = docx_renderer.DEFAULT_PAGE_SIZE,
    template: str = docx_renderer.TEMPLATE_CLASSIC,
    strict_metrics: bool = False,
    force_extract: bool = False,
    debug_prompt: bool = False,
    progress_callback: Optional[Callable[[float, str], None]] = None,
    sleep_fn: Callable[[float], None] = time.sleep,
    project_root: Optional[Path] = None,
) -> PipelineResult:
    '''Run Stages 1 -> 5 from raw JD text to validated JSON, DOCX, and PDF.'''

    def notify(fraction: float, message: str) -> None:
        if progress_callback is not None:
            progress_callback(fraction, message)

    if not isinstance(job_description_text, str) or not job_description_text.strip():
        raise PipelineInputError('Please paste a non-empty job description before generating.')
    sanitized_job_description = sanitize_job_description_text(job_description_text)
    if not sanitized_job_description.strip():
        raise PipelineInputError('Please paste a non-empty job description before generating.')
    sanitized_instructions = sanitize_user_instructions(user_instructions)
    docx_renderer.resolve_page_size(page_size)
    resolved_template = docx_renderer.resolve_template(template)
    resolved_preset = None if preset in (None, '', 'default') else preset

    root = Path(os.path.abspath(project_root if project_root is not None else cli_module.PROJECT_ROOT))
    processed_dir = root / 'data' / 'private' / 'processed'
    resolved_master = (
        Path(os.path.abspath(master_path))
        if master_path is not None
        else root / 'data' / 'private' / 'Master_Resume.docx'
    )
    stage = 1
    lock = None
    try:
        lock = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        fcntl.flock(lock, fcntl.LOCK_EX)
        prepared = _prepare_pipeline(
            sanitized_job_description,
            root=root,
            processed_dir=processed_dir,
            resolved_master=resolved_master,
            resolved_preset=resolved_preset, explicit_preset=preset is not _DEFAULT_PRESET,
            max_projects=max_projects,
            max_certifications=max_certifications,
            projects_first=projects_first,
            include_languages=include_languages,
            force_extract=force_extract,
            reuse_prepared=False,
            notify=notify,
            sleep_fn=sleep_fn,
        )

        stage = 5
        notify(0.75, 'Stage 5/5: Generating tailored resume and rendering DOCX/PDF...')
        job = prepared.plan.target_job_context
        stem = build_resume_stem(prepared.candidate_name, job.role_title, job.company_name)
        resume_json_path = prepared.run_dir / 'tailored_resume.json'
        resume_docx_path = prepared.run_dir / f'{stem}.docx'
        resume_pdf_path = prepared.run_dir / f'{stem}.pdf'
        _json_out, _docx_out, artifact = _retry_on_503(
            lambda: cli_module.run_generate_resume(
                project_root=root,
                plan_path=prepared.section_plan_path,
                candidate_evidence_path=prepared.cached_evidence_path,
                output_json_path=resume_json_path,
                output_docx_path=resume_docx_path,
                output_pdf_path=resume_pdf_path,
                page_size=page_size,
                template=resolved_template,
                strict_metrics=strict_metrics,
                user_instructions=sanitized_instructions,
                max_repair_attempts=2,
                debug_prompt=debug_prompt,
            ),
            sleep_fn=sleep_fn,
        )

        compact_tier = 0
        pdf_page_count = _count_pdf_pages(resume_pdf_path)
        if resolved_preset == 'compact-1page' and pdf_page_count > 1:
            for tier in (1, 2):
                notify(0.88, f'Auto-fitting 1-page layout (compact tier {tier}/2)...')
                fitted_docx = docx_renderer.render_docx_bytes(
                    artifact,
                    page_size=page_size,
                    compact_tier=tier,
                    template=resolved_template,
                )
                with PrivateOutput(root, resume_docx_path) as docx_target:
                    docx_target.write_bytes(fitted_docx)
                docx_renderer.render_resume_pdf(
                    artifact,
                    resume_pdf_path,
                    page_size=page_size,
                    docx_path=resume_docx_path,
                )
                compact_tier = tier
                pdf_page_count = _count_pdf_pages(resume_pdf_path)
                if pdf_page_count <= 1:
                    break

        notify(0.95, 'Verifying output artifacts...')
        match = prepared.match
        plan = prepared.plan
        supported_reqs = tuple(
            req.requirement_text for req in match.requirements if req.status == 'supported'
        )
        partial_reqs = tuple(
            req.requirement_text for req in match.requirements if req.status == 'partially_supported'
        )
        gap_reqs = tuple(
            req.requirement_text for req in match.requirements if req.status == 'no_evidence_found'
        )
        not_assessable_count = sum(
            1 for req in match.requirements if req.status == 'not_assessable'
        )
        findings = tuple(
            (f.severity, f.code, f.location) for f in artifact.validation.findings
        )
        skill_count = sum(len(group.skills) for group in artifact.content.skill_groups)
        planned_counts = tuple(
            (section.section_id, len(section.entries) or section.item_count)
            for section in plan.ordered_sections
        )
        fill_ratios = docx_renderer.pdf_page_fill_ratios(resume_pdf_path.read_bytes())
        last_page_pct = (
            int(round(fill_ratios[-1] * 100))
            if fill_ratios and len(fill_ratios) == pdf_page_count
            else None
        )
        if resolved_preset == 'compact-1page' and pdf_page_count > 1:
            detail = f' (final page ~{last_page_pct}% full)' if last_page_pct is not None else ''
            overflow_warning = (
                f'Generated {page_size} PDF spans {pdf_page_count} pages under compact-1page{detail}; '
                'consider lowering max projects or certifications.'
            )
        elif pdf_page_count > 1 and last_page_pct is not None and last_page_pct < 22:
            overflow_warning = (
                f'Generated {page_size} PDF has a sparse final page '
                f'(page {pdf_page_count} ~{last_page_pct}% full); consider concise '
                'content selection or compact-1page to avoid a trailing partial page.'
            )
        else:
            overflow_warning = None

        notify(1.0, 'Done.')
        return PipelineResult(
            run_dir=prepared.run_dir,
            master_sha256=prepared.master_sha256,
            cache_hit=prepared.cache_hit,
            candidate_evidence_path=prepared.cached_evidence_path,
            job_description_path=prepared.jd_txt_path,
            job_analysis_path=prepared.job_analysis_path,
            job_match_path=prepared.job_match_path,
            section_plan_path=prepared.section_plan_path,
            resume_json_path=resume_json_path,
            resume_docx_path=resume_docx_path,
            resume_pdf_path=resume_pdf_path,
            pdf_page_count=pdf_page_count,
            model=artifact.model,
            prompt_version=artifact.prompt_version,
            traceability_verified=artifact.validation.traceability_verified,
            findings=findings,
            skill_count=skill_count,
            supported_count=len(supported_reqs),
            partial_count=len(partial_reqs),
            gap_count=len(gap_reqs),
            not_assessable_count=not_assessable_count,
            supported_requirements=supported_reqs,
            partial_requirements=partial_reqs,
            gap_requirements=gap_reqs,
            planned_section_counts=planned_counts,
            retained_components=prepared.retained_components,
            compact_tier=compact_tier,
            overflow_warning=overflow_warning,
            resume_preview_markdown=format_resume_preview_markdown(artifact),
            debug_prompt_path=(
                resume_pdf_path.with_name(f'{resume_pdf_path.stem}_llm_debug.json')
                if debug_prompt else None
            ),
        )
    except PipelineStageError:
        raise
    except Exception as error:  # noqa: BLE001
        raise PipelineStageError(stage, error) from None
    finally:
        if lock is not None:
            os.close(lock)


def run_cover_letter_pipeline(
    job_description_text: str,
    *,
    master_path: Optional[Path | str] = None,
    preset: Optional[str] = _DEFAULT_PRESET,
    max_projects: Optional[int] = None,
    max_certifications: Optional[int] = None,
    projects_first: bool = False,
    include_languages: bool = False,
    page_size: str = docx_renderer.DEFAULT_PAGE_SIZE,
    template: str = docx_renderer.TEMPLATE_CLASSIC,
    force_extract: bool = False,
    debug_prompt: bool = False,
    progress_callback: Optional[Callable[[float, str], None]] = None,
    sleep_fn: Callable[[float], None] = time.sleep,
    project_root: Optional[Path] = None,
) -> CoverLetterResult:
    '''Run Stages 1 -> 5 from raw JD text to validated cover-letter artifacts.'''

    def notify(fraction: float, message: str) -> None:
        if progress_callback is not None:
            progress_callback(fraction, message)

    if not isinstance(job_description_text, str) or not job_description_text.strip():
        raise PipelineInputError('Please paste a non-empty job description before generating.')
    sanitized_job_description = sanitize_job_description_text(job_description_text)
    if not sanitized_job_description.strip():
        raise PipelineInputError('Please paste a non-empty job description before generating.')
    docx_renderer.resolve_page_size(page_size)
    resolved_template = docx_renderer.resolve_template(template)
    resolved_preset = None if preset in (None, '', 'default') else preset

    root = Path(os.path.abspath(project_root if project_root is not None else cli_module.PROJECT_ROOT))
    processed_dir = root / 'data' / 'private' / 'processed'
    resolved_master = (
        Path(os.path.abspath(master_path))
        if master_path is not None
        else root / 'data' / 'private' / 'Master_Resume.docx'
    )
    stage = 1
    lock = None
    letter_dir = None
    try:
        lock = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        fcntl.flock(lock, fcntl.LOCK_EX)
        prepared = _prepare_pipeline(
            sanitized_job_description,
            root=root,
            processed_dir=processed_dir,
            resolved_master=resolved_master,
            resolved_preset=resolved_preset, explicit_preset=preset is not _DEFAULT_PRESET,
            max_projects=max_projects,
            max_certifications=max_certifications,
            projects_first=projects_first,
            include_languages=include_languages,
            force_extract=force_extract,
            reuse_prepared=True,
            notify=notify,
            sleep_fn=sleep_fn,
        )

        stage = 5
        notify(0.75, 'Stage 5/5: Generating evidence-bound cover letter and rendering DOCX/PDF...')
        job = prepared.plan.target_job_context
        stem = build_cover_letter_stem(
            prepared.candidate_name, job.role_title, job.company_name
        )
        letter_dir = _allocate_letter_dir(root, prepared.run_dir)
        cover_letter_json_path = letter_dir / _LETTER_JSON
        cover_letter_docx_path = letter_dir / f'{stem}.docx'
        cover_letter_pdf_path = letter_dir / f'{stem}.pdf'
        _json_out, _docx_out, artifact = _retry_on_503(
            lambda: cli_module.run_generate_cover_letter(
                project_root=root,
                plan_path=prepared.section_plan_path,
                candidate_evidence_path=prepared.cached_evidence_path,
                output_json_path=cover_letter_json_path,
                output_docx_path=cover_letter_docx_path,
                output_pdf_path=cover_letter_pdf_path,
                page_size=page_size,
                template=resolved_template,
                max_repair_attempts=2,
                debug_prompt=debug_prompt,
            ),
            sleep_fn=sleep_fn,
        )
        pdf_page_count = _count_pdf_pages(cover_letter_pdf_path)
        word_count = cover_letter_word_count(artifact)
        findings = tuple(
            (f.severity, f.code, f.location) for f in artifact.validation.findings
        )
        overflow_warning = (
            f'Cover letter PDF spans {pdf_page_count} pages; consider shortening the letter.'
            if pdf_page_count > 1
            else None
        )
        cover_letter_text = docx_renderer.build_cover_letter_plain_text(artifact)

        notify(1.0, 'Done.')
        return CoverLetterResult(
            run_dir=prepared.run_dir,
            master_sha256=prepared.master_sha256,
            cache_hit=prepared.cache_hit,
            prepared_cache_reused=prepared.prepared_reused,
            candidate_evidence_path=prepared.cached_evidence_path,
            job_description_path=prepared.jd_txt_path,
            job_analysis_path=prepared.job_analysis_path,
            job_match_path=prepared.job_match_path,
            section_plan_path=prepared.section_plan_path,
            cover_letter_json_path=cover_letter_json_path,
            cover_letter_docx_path=cover_letter_docx_path,
            cover_letter_pdf_path=cover_letter_pdf_path,
            pdf_page_count=pdf_page_count,
            word_count=word_count,
            model=artifact.model,
            prompt_version=artifact.prompt_version,
            traceability_verified=artifact.validation.traceability_verified,
            findings=findings,
            cover_letter_text=cover_letter_text,
            overflow_warning=overflow_warning,
            debug_prompt_path=(
                cover_letter_pdf_path.with_name(f'{cover_letter_pdf_path.stem}_llm_debug.json')
                if debug_prompt else None
            ),
        )
    except PipelineStageError:
        raise
    except Exception as error:  # noqa: BLE001
        partial = False
        if letter_dir is not None:
            try:
                partial = _has_letter_components(root, letter_dir)
            except (OSError, ValueError):
                partial = True  # Unverifiable: disclose conservatively.
        raise PipelineStageError(stage, error, partial_output=partial) from None
    finally:
        if lock is not None:
            os.close(lock)
