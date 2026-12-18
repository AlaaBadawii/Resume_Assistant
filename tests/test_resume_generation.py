'''Phase 4 offline tests: generation, grounding validation, DOCX, and CLI.'''

import hashlib
import json
import re
import stat
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from tests.fixtures.builders import writer_pdf
from docx import Document
from docx.shared import Inches

from resume_assistant import cli, docx_renderer
from resume_assistant.generation_models import (
    DeterministicHeader,
    GroundingValidationReport,
    TailoredResumeArtifact,
    TailoredResumePayload,
)
from resume_assistant.llm_client import AgentRouterClient, LLMConfig
from resume_assistant.models import (
    DocumentBlock,
    EvidenceRecord,
    EvidenceType,
    HyperlinkBlock,
    ParagraphBlock,
)
from resume_assistant.publication_reader import (
    load_candidate_evidence_input,
    load_committed_pair,
)
from resume_assistant.resume_generator import (
    ResumeGenerationError,
    ResumeGenerator,
    build_deterministic_header,
    _build_llm_input,
    _numeric_tokens,
    _sanitize_repair_details,
    _validation_repair_details,
    hydrate_plan_evidence,
    parse_tailored_resume_payload,
    validate_tailored_resume,
)
from resume_assistant.prompts import RESUME_GENERATION_INSTRUCTIONS, RESUME_GENERATION_PROMPT_VERSION
from resume_assistant.section_plan import ResumeSectionPlan, content_sha256
from tests.fixtures import builders
from tests.fixtures.jobs import SYNTHETIC_JOB_TEXT, grounded_job_payload

NAME = 'Synthetic Candidate'
CONTACT_EMAIL = 'synthetic-contact@example.invalid'
EXCLUDED_MARKER = 'SYNTHETIC_EXCLUDED_GENERATION_MARKER'
SUMMARY_MARKER = 'SYNTHETIC_GENERATION_SUMMARY_MARKER'


def _candidate_document():
    document = Document()
    # Preamble table: unclassified CONTACT and UNCLASSIFIED evidence. Both are
    # excluded from planning; the contact row feeds only the local header.
    preamble = document.add_table(rows=2, cols=1)
    preamble.cell(0, 0).text = f'Email: {CONTACT_EMAIL}'
    preamble.cell(1, 0).text = EXCLUDED_MARKER

    document.add_heading('1. Professional Identity', level=1)
    document.add_paragraph(NAME)
    document.add_paragraph(
        'Software engineer building local synthetic systems. ' + SUMMARY_MARKER
    )
    document.add_heading('2. Technical Profile', level=1)
    for skill in ('Python', 'SQL', 'Kubernetes'):
        document.add_paragraph(skill)

    document.add_heading('3. Professional Experience And Engineering Training', level=1)
    role = document.add_table(rows=2, cols=2)
    role.cell(0, 0).text = 'Original synthetic engineer at Example Organization'
    role.cell(0, 1).text = 'Original synthetic dates: 2021-2024'
    role.cell(1, 1).text = 'Design and maintain Python services.'
    role.cell(0, 0).merge(role.cell(1, 0))

    for number, heading, title, detail in (
        (4, 'Independent Software And AI Projects', 'Original synthetic service project',
         'Python service with SQL storage.'),
        (5, 'Education', 'Bachelor degree in Computer Science.',
         'Original synthetic course details.'),
        (6, 'Certifications And Professional Development', 'AWS Certified Developer',
         'Original synthetic qualification details.'),
    ):
        document.add_heading(f'{number}. {heading}', level=1)
        paragraph = document.add_paragraph(f'{number}.1. {title}')
        paragraph.runs[0].bold = True
        document.add_paragraph(detail)
    return document


class OfflineResponsesTransport:
    '''Real client/protocol parsing with deterministic synthetic wire responses.'''

    def __init__(self):
        self.calls = []
        self.response = grounded_job_payload()
        self.responses = []
        self.status = 'completed'

    def __call__(self, url, headers, payload, timeout):
        self.calls.append({'url': url, 'payload': payload, 'timeout': timeout})
        response = self.responses.pop(0) if self.responses else self.response
        response_text = response if isinstance(response, str) else json.dumps(response)
        envelope = {
            'status': self.status,
            'error': None,
            'incomplete_details': None,
            'output': [{
                'type': 'message',
                'role': 'assistant',
                'status': 'completed',
                'content': [{'type': 'output_text', 'text': response_text}],
            }],
        }
        return 200, json.dumps(envelope).encode('utf-8')


def _valid_payload(plan, catalog):
    records = {record.evidence_id: record for record in catalog.evidence_records}
    selected = set(plan.selected_evidence_ids)

    summary = []
    for statement in plan.professional_summary_blueprint.identity_statements:
        text = statement.statement_text.strip()
        if not text or text == NAME:
            continue
        summary.append({'text': text, 'evidence_ids': list(statement.evidence_ids)})
    if not summary:
        for section in plan.ordered_sections:
            if section.section_id == 'professional-summary' and section.selected_evidence_ids:
                identifier = section.selected_evidence_ids[0]
                summary.append({
                    'text': records[identifier].original_content.strip(),
                    'evidence_ids': [identifier],
                })
                break

    tier_names = {
        'required': 'Required Skills',
        'preferred': 'Preferred Skills',
        'other': 'Additional Skills',
    }
    grouped = {}
    for skill in plan.prioritized_skills:
        identifiers = [item for item in skill.matched_evidence_ids if item in selected]
        if not identifiers:
            continue
        grouped.setdefault(tier_names[skill.priority_tier], []).append({
            'skill_text': skill.skill_text,
            'evidence_ids': identifiers,
        })
    skill_groups = [
        {'group_name': group_name, 'skills': skills}
        for group_name, skills in grouped.items()
    ]

    sections = []
    for section in plan.ordered_sections:
        if not section.entries:
            continue
        entries = []
        for entry in section.entries:
            identifiers = list(entry.selected_evidence_ids)
            identity = entry.identity_evidence_id or identifiers[0]
            lines = [
                line.strip()
                for line in records[identity].original_content.splitlines()
                if line.strip()
            ]
            title = lines[0] if lines else records[identifiers[0]].original_content.strip()
            entries.append({
                'entry_id': entry.entry_id,
                'title': title,
                'meta': None,
                'bullets': [
                    {'text': records[identifier].original_content.strip(),
                     'evidence_ids': [identifier]}
                    for identifier in identifiers
                ],
            })
        sections.append({
            'section_id': section.section_id,
            'heading_text': section.heading_text,
            'entries': entries,
        })

    headline = plan.target_job_context.role_title or 'Backend Engineer'
    return {
        'headline_title': headline,
        'tagline': None,
        'summary_sentences': summary,
        'skill_groups': skill_groups,
        'sections': sections,
    }


def _alias_payload(data, plan, evidence_map=None, entry_map=None):
    evidence_map = evidence_map or {
        identifier: f'E{index}'
        for index, identifier in enumerate(plan.selected_evidence_ids, start=1)
    }
    entry_map = entry_map or {
        entry.entry_id: f'ENT{index}'
        for index, entry in enumerate(
            (entry for section in plan.ordered_sections for entry in section.entries),
            start=1,
        )
    }
    aliased = json.loads(json.dumps(data))
    for sentence in aliased['summary_sentences']:
        sentence['evidence_ids'] = [
            evidence_map.get(identifier, identifier)
            for identifier in sentence['evidence_ids']
        ]
    for group in aliased['skill_groups']:
        for item in group['skills']:
            item['evidence_ids'] = [
                evidence_map.get(identifier, identifier)
                for identifier in item['evidence_ids']
            ]
    for section in aliased['sections']:
        for entry in section['entries']:
            entry['entry_id'] = entry_map.get(entry['entry_id'], entry['entry_id'])
            for bullet in entry['bullets']:
                bullet['evidence_ids'] = [
                    evidence_map.get(identifier, identifier)
                    for identifier in bullet['evidence_ids']
                ]
    return aliased


def _artifact_document(
    entries,
    *,
    contact_lines=None,
    skill_groups=None,
    summary=True,
):
    payload = TailoredResumePayload.model_validate({
        'headline_title': 'Synthetic Engineer',
        'tagline': None,
        'summary_sentences': (
            [{'text': 'Synthetic grounded summary.', 'evidence_ids': ['synthetic-evidence']}]
            if summary else []
        ),
        'skill_groups': skill_groups or [],
        'sections': [{
            'section_id': 'professional-experience',
            'heading_text': 'Professional Experience',
            'entries': entries,
        }],
    })
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-generation-model',
        header=DeterministicHeader(
            full_name=NAME,
            contact_lines=contact_lines or [],
        ),
        content=payload,
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )
    return docx_renderer.build_document(artifact, page_size='A4')


@pytest.fixture
def pipeline(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, 'PROJECT_ROOT', tmp_path)
    processed = tmp_path / 'data/private/processed'
    processed.mkdir(parents=True)
    source = builders.save(_candidate_document(), tmp_path / 'synthetic-master.docx')
    job_text = processed / 'synthetic-job.txt'
    job_text.write_text(SYNTHETIC_JOB_TEXT, encoding='utf-8')

    paths = {
        'source': source,
        'job_text': job_text,
        'candidate': processed / 'candidate.json',
        'analysis': processed / 'analysis.json',
        'match': processed / 'match.json',
        'plan': processed / 'plan.json',
        'resume_json': processed / 'tailored_resume.json',
        'resume_docx': processed / 'tailored_resume.docx',
    }
    transport = OfflineResponsesTransport()
    real_client = AgentRouterClient
    monkeypatch.setenv('AGENTROUTER_API_KEY', 'synthetic-test-key-not-real')
    monkeypatch.setenv('AGENTROUTER_BASE_URL', 'https://provider.example.invalid/v1')
    monkeypatch.setenv('AGENTROUTER_MODEL', 'synthetic-generation-model')
    monkeypatch.setenv('AGENTROUTER_TIMEOUT_SECONDS', '3')
    monkeypatch.setattr(
        cli, 'AgentRouterClient',
        lambda config: real_client(config, http_post=transport),
    )

    commands = {
        'extract': [
            'extract-master', '--master', str(source),
            '--output', str(paths['candidate']),
            '--snapshot-output', str(processed / 'snapshot-selector.json'),
        ],
        'analysis': [
            'analyze-job', '--input', str(job_text), '--output', str(paths['analysis']),
        ],
        'match': [
            'match-job', '--analysis', str(paths['analysis']),
            '--candidate-evidence', str(paths['candidate']),
            '--output', str(paths['match']),
        ],
        'plan': [
            'plan-sections', '--analysis', str(paths['analysis']),
            '--match', str(paths['match']),
            '--candidate-evidence', str(paths['candidate']),
            '--output', str(paths['plan']),
        ],
        'generate': [
            'generate-resume', '--plan', str(paths['plan']),
            '--candidate-evidence', str(paths['candidate']),
            '--output-json', str(paths['resume_json']),
            '--output-docx', str(paths['resume_docx']),
        ],
    }

    assert cli.main(commands['extract']) == 0
    assert cli.main(commands['analysis']) == 0
    assert cli.main(commands['match']) == 0
    assert cli.main(commands['plan']) == 0

    plan = ResumeSectionPlan.model_validate_json(paths['plan'].read_bytes())
    catalog, snapshot, manifest = load_candidate_evidence_input(
        cli.PROJECT_ROOT, paths['candidate']
    )
    transport.response = _valid_payload(plan, catalog)
    capsys.readouterr()
    return paths, commands, transport, plan, catalog, snapshot, manifest


def _loaded(plan_path, candidate_path):
    plan = ResumeSectionPlan.model_validate_json(plan_path.read_bytes())
    catalog, snapshot, manifest = load_candidate_evidence_input(
        cli.PROJECT_ROOT, candidate_path
    )
    return plan, catalog, snapshot, manifest


def _evidence_record(
    content,
    *,
    section='professional-identity',
    evidence_type=EvidenceType.PROFESSIONAL_SUMMARY,
    hyperlinks=None,
):
    return EvidenceRecord(
        evidence_id=hashlib.sha256(content.encode('utf-8')).hexdigest(),
        evidence_type=evidence_type,
        original_content=content,
        section_reference=section,
        hyperlinks=hyperlinks or [],
    )


def _replace_record_content(plan, catalog, identifier, content):
    records = [
        record.model_copy(update={'original_content': content})
        if record.evidence_id == identifier else record
        for record in catalog.evidence_records
    ]
    updated_catalog = catalog.model_copy(update={'evidence_records': records})
    provenance = [
        reference.model_copy(update={'content_sha256': content_sha256(content)})
        if reference.evidence_id == identifier else reference
        for reference in plan.evidence_provenance
    ]
    updated_plan = plan.model_copy(update={'evidence_provenance': provenance})
    return updated_plan, updated_catalog


def test_generate_resume_end_to_end_produces_validated_json_and_docx(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline

    assert cli.main(commands['generate']) == 0

    artifact = TailoredResumeArtifact.model_validate_json(paths['resume_json'].read_bytes())
    assert artifact.schema_version == '1.0.0'
    assert artifact.plan_schema_version == '2.0.0'
    assert artifact.model == 'synthetic-generation-model'
    assert artifact.header.full_name == NAME
    assert any(CONTACT_EMAIL in line for line in artifact.header.contact_lines)
    assert artifact.header.source_evidence_ids
    assert artifact.validation.traceability_verified is True
    assert artifact.validation.semantic_entailment_verified is False
    assert artifact.validation.human_review_required is True

    assert stat.S_IMODE(paths['resume_json'].stat().st_mode) == 0o600
    assert stat.S_IMODE(paths['resume_docx'].stat().st_mode) == 0o600

    generation_request = transport.calls[1]['payload']
    request_text = json.dumps(generation_request)
    assert NAME not in request_text
    assert CONTACT_EMAIL not in request_text
    assert EXCLUDED_MARKER not in request_text
    assert 'Email:' not in generation_request['input']
    assert 'Python' in generation_request['input']
    assert EXCLUDED_MARKER not in paths['resume_json'].read_text()

    document = Document(paths['resume_docx'])
    assert len(document.tables) == 0
    assert '<w:drawing' not in document.element.xml
    style_names = {paragraph.style.name for paragraph in document.paragraphs}
    assert {
        'Resume Name', 'Resume Title', 'Resume Contact', 'Resume Section Heading',
        'Resume Subheading', 'Resume Job Title', 'Resume Project Title',
        'Resume Body', 'List Bullet',
    } <= style_names

    texts = [paragraph.text for paragraph in document.paragraphs]
    assert NAME in texts
    assert any(CONTACT_EMAIL in text for text in texts)

    headings = [
        paragraph.text for paragraph in document.paragraphs
        if paragraph.style.name == 'Resume Section Heading'
    ]
    expected_headings = ['SUMMARY', 'TECHNICAL SKILLS'] + [
        section.heading_text.upper() for section in plan.ordered_sections if section.entries
    ]
    assert headings == expected_headings

    records = {record.evidence_id: record for record in catalog.evidence_records}
    experience = next(
        section for section in plan.ordered_sections
        if section.section_id == 'professional-experience'
    )
    expected_titles = []
    for entry in experience.entries:
        identity = entry.identity_evidence_id or entry.selected_evidence_ids[0]
        expected_titles.append(records[identity].original_content.splitlines()[0].strip())
    job_titles = [
        paragraph.text for paragraph in document.paragraphs
        if paragraph.style.name == 'Resume Job Title'
    ]
    assert job_titles == expected_titles


def test_generate_resume_rejects_plan_provenance_hash_mismatch(pipeline):
    paths, commands, transport, *_ = pipeline
    data = json.loads(paths['plan'].read_text())
    target = data['selected_evidence_ids'][0]
    for reference in data['evidence_provenance']:
        if reference['evidence_id'] == target:
            reference['content_sha256'] = hashlib.sha256(
                b'not the original evidence content'
            ).hexdigest()
            break
    paths['plan'].write_text(json.dumps(data), encoding='utf-8')

    calls = len(transport.calls)
    with patch.object(cli.PrivateOutput, 'write_json') as writer:
        assert cli.main(commands['generate']) == 2
    writer.assert_not_called()
    assert len(transport.calls) == calls
    assert not paths['resume_json'].exists()
    assert not paths['resume_docx'].exists()


def test_grounding_rejects_fabricated_evidence_id(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    data = _valid_payload(plan, catalog)
    data['summary_sentences'][0]['evidence_ids'] = ['f' * 64]
    payload = TailoredResumePayload.model_validate(data)

    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is False
    assert any(finding.code == 'evidence_not_selected' for finding in report.findings)
    with pytest.raises(ResumeGenerationError):
        validate_tailored_resume(payload, plan, catalog)


def test_grounding_rejects_entry_scope_violation(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    data = _valid_payload(plan, catalog)

    section = next(section for section in plan.ordered_sections if section.entries)
    entry = section.entries[0]
    outside = [
        identifier for identifier in plan.selected_evidence_ids
        if identifier not in set(entry.selected_evidence_ids)
    ]
    assert outside
    data['sections'][0]['entries'][0]['bullets'][0]['evidence_ids'] = [outside[0]]
    payload = TailoredResumePayload.model_validate(data)

    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is False
    assert any(finding.code == 'entry_evidence_out_of_scope' for finding in report.findings)


def test_grounding_rejects_unplanned_skill_and_skill_scope(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])

    fabricated = _valid_payload(plan, catalog)
    fabricated['skill_groups'][0]['skills'][0]['skill_text'] = 'Fabricated Skill'
    payload = TailoredResumePayload.model_validate(fabricated)
    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is False
    assert any(finding.code == 'skill_not_planned' for finding in report.findings)

    scoped = _valid_payload(plan, catalog)
    planned = plan.prioritized_skills[0]
    outside = [
        identifier for identifier in plan.selected_evidence_ids
        if identifier not in set(planned.matched_evidence_ids)
    ]
    assert outside
    scoped['skill_groups'][0]['skills'][0]['evidence_ids'] = [outside[0]]
    payload = TailoredResumePayload.model_validate(scoped)
    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is False
    assert any(finding.code == 'skill_evidence_out_of_scope' for finding in report.findings)


def test_ungrounded_metrics_warn_and_strict_mode_fails(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    data = _valid_payload(plan, catalog)
    data['summary_sentences'][0]['text'] = 'Delivered 42% improvements in 2020.'
    payload = TailoredResumePayload.model_validate(data)

    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is True
    assert report.semantic_entailment_verified is False
    assert report.human_review_required is True
    metric_findings = [f for f in report.findings if f.code == 'ungrounded_metric']
    assert metric_findings and metric_findings[0].severity == 'warning'

    with pytest.raises(ResumeGenerationError):
        validate_tailored_resume(payload, plan, catalog, strict_metrics=True)


def test_cli_strict_metrics_fails_without_artifacts(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline
    data = _valid_payload(plan, catalog)
    data['summary_sentences'][0]['text'] = 'Delivered 42% improvements in 2020.'
    transport.response = data

    assert cli.main(commands['generate'] + ['--strict-metrics']) == 2
    assert not paths['resume_json'].exists()
    assert not paths['resume_docx'].exists()

    assert cli.main(commands['generate']) == 0
    artifact = TailoredResumeArtifact.model_validate_json(paths['resume_json'].read_bytes())
    assert artifact.validation.traceability_verified is True
    assert any(
        finding.code == 'ungrounded_metric' and finding.severity == 'warning'
        for finding in artifact.validation.findings
    )


def test_cli_alias_protection_and_exit_codes(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, manifest = pipeline
    base = [
        'generate-resume', '--plan', str(paths['plan']),
        '--candidate-evidence', str(paths['candidate']),
    ]
    generation_dir = cli.publication_store.generation_dir_path(
        cli.PROJECT_ROOT, manifest.bundle_key, manifest.generation_id
    )

    assert cli.main(base + [
        '--output-json', str(paths['plan']),
        '--output-docx', str(paths['resume_docx']),
    ]) == 2
    assert cli.main(base + [
        '--output-json', str(paths['resume_json']),
        '--output-docx', str(paths['resume_json']),
    ]) == 2
    assert cli.main(base + [
        '--output-json', str(paths['candidate']),
        '--output-docx', str(paths['resume_docx']),
    ]) == 2
    assert cli.main(base + [
        '--output-json', str(generation_dir / 'catalog.json'),
        '--output-docx', str(paths['resume_docx']),
    ]) == 2
    assert not paths['resume_json'].exists()
    assert not paths['resume_docx'].exists()

    with patch.object(cli.PrivateOutput, 'write_bytes', side_effect=OSError('synthetic')):
        assert cli.main(commands['generate']) == 3

    transport.status = 'incomplete'
    paths['resume_json'].unlink(missing_ok=True)
    paths['resume_docx'].unlink(missing_ok=True)
    assert cli.main(commands['generate']) == 2
    assert not paths['resume_docx'].exists()


def test_parse_payload_fence_and_ambiguous_json():
    valid = {
        'headline_title': 'Engineer',
        'tagline': None,
        'summary_sentences': [],
        'skill_groups': [],
        'sections': [],
    }
    fenced = '```json\n' + json.dumps(valid) + '\n```'
    assert parse_tailored_resume_payload(fenced).headline_title == 'Engineer'

    with pytest.raises(ResumeGenerationError):
        parse_tailored_resume_payload('{"headline_title": "A", "headline_title": "B"}')
    with pytest.raises(ResumeGenerationError):
        parse_tailored_resume_payload('{"headline_title": NaN}')
    with pytest.raises(ResumeGenerationError):
        parse_tailored_resume_payload('["not", "an", "object"]')


def test_header_uses_snapshot_headers_footers_and_hyperlinks():
    header = ParagraphBlock(
        index=0,
        text='Header Name\nEmail: header@example.invalid',
        hyperlinks=[HyperlinkBlock(
            text='Portfolio',
            url='https://candidate.example.invalid/portfolio',
        )],
    )
    footer = ParagraphBlock(index=0, text='Phone: +1 (555) 010-9999')
    snapshot = SimpleNamespace(
        headers=[DocumentBlock(type='paragraph', index=0, paragraph=header)],
        footers=[DocumentBlock(type='paragraph', index=0, paragraph=footer)],
    )
    result = build_deterministic_header(SimpleNamespace(evidence_records=[]), snapshot)
    assert result.full_name == 'Header Name'
    assert any('header@example.invalid' in line for line in result.contact_lines)
    assert any('candidate.example.invalid' in line for line in result.contact_lines)
    assert any('555' in line for line in result.contact_lines)


def test_header_extracts_professional_identity_contacts_and_hyperlinks():
    name_record = _evidence_record('Ada Lovelace')
    contact_record = _evidence_record(
        'Email: ada@example.invalid\n'
        'Phone: +1 (555) 010-9999\n'
        'LinkedIn\n'
        'https://github.com/ada\n'
        'ada.github.io',
        hyperlinks=[HyperlinkBlock(
            text='LinkedIn', url='https://www.linkedin.com/in/ada',
        )],
    )
    title_record = _evidence_record('Senior Software Engineer with Python experience')
    header = build_deterministic_header(SimpleNamespace(
        evidence_records=[title_record, contact_record, name_record],
    ))

    assert header.full_name == 'Ada Lovelace'
    assert any('ada@example.invalid' in line for line in header.contact_lines)
    assert any('555' in line for line in header.contact_lines)
    assert any('linkedin.com/in/ada' in line for line in header.contact_lines)
    assert any('github.com/ada' in line for line in header.contact_lines)
    assert any('ada.github.io' in line for line in header.contact_lines)
    assert sum(
        'linkedin.com/in/ada' in line for line in header.contact_lines
    ) == 1


def test_header_does_not_duplicate_already_visible_hyperlink_targets():
    record = _evidence_record(
        'LinkedIn: linkedin.com/in/ada\nPortfolio: ada.dev/me',
        hyperlinks=[
            HyperlinkBlock(text='LinkedIn', url='https://www.linkedin.com/in/ada/'),
            HyperlinkBlock(text='Portfolio', url='https://ada.dev/me/'),
        ],
    )
    header = build_deterministic_header(SimpleNamespace(evidence_records=[record]))

    assert header.contact_lines == [
        'linkedin.com/in/ada',
        'ada.dev/me',
    ]


def test_header_deduplicates_mailto_and_strips_verbose_labels():
    record = _evidence_record(
        'Location: Aster, Lumen\n'
        'Phone: +1 (555) 010-9999\n'
        'Email: ada@example.invalid\n'
        'LinkedIn: linkedin.com/in/ada\n'
        'GitHub: github.com/ada\n'
        'Portfolio: ada.dev/me',
        hyperlinks=[
            HyperlinkBlock(text='ada@example.invalid', url='mailto:ada@example.invalid'),
            HyperlinkBlock(text='LinkedIn', url='https://www.linkedin.com/in/ada'),
        ],
    )
    mailto_only = _evidence_record(
        'Email',
        hyperlinks=[HyperlinkBlock(text='Email', url='mailto:ada2@example.invalid')],
    )
    header = build_deterministic_header(SimpleNamespace(evidence_records=[record, mailto_only]))

    assert header.contact_lines == [
        'Aster, Lumen',
        '+1 (555) 010-9999',
        'ada@example.invalid',
        'linkedin.com/in/ada',
        'github.com/ada',
        'ada.dev/me',
        'ada2@example.invalid',
    ]
    assert not any('mailto:' in line.lower() for line in header.contact_lines)
    assert not any(
        line.startswith(('Location:', 'Phone:', 'Email:', 'LinkedIn:', 'GitHub:', 'Portfolio:'))
        for line in header.contact_lines
    )


def test_header_excludes_non_header_section_hyperlinks_and_keeps_identity_links():
    name_record = _evidence_record('Ada Lovelace')
    identity_link_record = _evidence_record(
        'GitHub',
        section='professional-identity',
        evidence_type=EvidenceType.PROFESSIONAL_SUMMARY,
        hyperlinks=[HyperlinkBlock(
            text='GitHub', url='https://github.com/ada',
        )],
    )
    preamble_contact_record = _evidence_record(
        'Portfolio',
        section=None,
        evidence_type=EvidenceType.CONTACT,
        hyperlinks=[HyperlinkBlock(
            text='Portfolio', url='https://ada.example.invalid/portfolio',
        )],
    )
    project_record = _evidence_record(
        'Built analytics dashboard (GitHub Repo, Live Demo)',
        section='projects',
        evidence_type=EvidenceType.PROJECT,
        hyperlinks=[
            HyperlinkBlock(
                text='GitHub Repo', url='https://github.com/ada/analytics-dashboard',
            ),
            HyperlinkBlock(
                text='Live Demo', url='https://demo.example.invalid/dashboard',
            ),
        ],
    )
    experience_record = _evidence_record(
        'Led platform migration (Case Study: https://case.example.invalid/migration)',
        section='professional-experience',
        evidence_type=EvidenceType.EXPERIENCE,
        hyperlinks=[
            HyperlinkBlock(
                text='Case Study', url='https://case.example.invalid/migration',
            ),
        ],
    )
    header = build_deterministic_header(SimpleNamespace(evidence_records=[
        name_record,
        identity_link_record,
        preamble_contact_record,
        project_record,
        experience_record,
    ]))

    assert header.full_name == 'Ada Lovelace'
    assert any('github.com/ada' in line for line in header.contact_lines)
    assert any('ada.example.invalid/portfolio' in line for line in header.contact_lines)
    assert not any('analytics-dashboard' in line for line in header.contact_lines)
    assert not any('demo.example.invalid' in line for line in header.contact_lines)
    assert not any('case.example.invalid' in line for line in header.contact_lines)
    assert project_record.evidence_id not in header.source_evidence_ids
    assert experience_record.evidence_id not in header.source_evidence_ids


@pytest.mark.parametrize('line, expected', [
    ('José Núñez', 'José Núñez'),
    ('Jean-Luc Picard', 'Jean-Luc Picard'),
    ('Ada Lovelace, PhD', 'Ada Lovelace, PhD'),
    ('Ada Lovelace, Software Engineer', 'Ada Lovelace'),
])
def test_header_name_detection_handles_unicode_hyphens_and_credentials(line, expected):
    header = build_deterministic_header(SimpleNamespace(evidence_records=[
        _evidence_record(line, section=None, evidence_type=EvidenceType.UNCLASSIFIED),
        _evidence_record('Senior Software Engineer'),
    ]))
    assert header.full_name == expected


def test_header_allows_preamble_mononym_and_rejects_organization_lines():
    header = build_deterministic_header(SimpleNamespace(evidence_records=[
        _evidence_record(
            'Acme Corp', section=None, evidence_type=EvidenceType.UNCLASSIFIED,
        ),
        _evidence_record(
            'GitHub', section=None, evidence_type=EvidenceType.UNCLASSIFIED,
        ),
        _evidence_record(
            'Madonna', section=None, evidence_type=EvidenceType.UNCLASSIFIED,
        ),
        _evidence_record('Senior Software Engineer'),
    ]))
    assert header.full_name == 'Madonna'


def test_llm_input_scrubs_inline_pii_and_excludes_pii_only_records(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    records = {record.evidence_id: record for record in catalog.evidence_records}
    identifier = next(
        item for item in plan.selected_evidence_ids
        if records[item].evidence_type == EvidenceType.PROFESSIONAL_SUMMARY
    )

    records[identifier].original_content = (
        'Engineer building local systems. Email: leak@example.invalid'
    )
    text, aliases, _entry_aliases = _build_llm_input(plan, records)
    assert 'leak@example.invalid' not in text
    assert 'Engineer building local systems.' in text
    assert identifier in aliases

    records[identifier].original_content = (
        'Portfolio: https://candidate.example.invalid/private'
    )
    text, aliases, _entry_aliases = _build_llm_input(plan, records)
    assert 'candidate.example.invalid' not in text
    assert identifier not in aliases

    records[identifier].original_content = (
        'Portfolio: https://candidate.example.invalid/private\n'
        'Phone: +1 (555) 010-9999'
    )
    text, aliases, _entry_aliases = _build_llm_input(plan, records)
    assert 'candidate.example.invalid' not in text
    assert '555' not in text
    assert identifier not in aliases

    records[identifier].original_content = 'Location: Berlin'
    text, aliases, _entry_aliases = _build_llm_input(plan, records)
    assert 'Berlin' not in text
    assert identifier not in aliases

    records[identifier].original_content = (
        'Engineer building local systems. Phone: +1 (555) 010-9999'
    )
    text, aliases, _entry_aliases = _build_llm_input(plan, records)
    assert '555' not in text
    assert 'Engineer building local systems.' in text
    assert identifier in aliases


def test_technical_skill_named_github_is_not_treated_as_contact_pii(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    records = {record.evidence_id: record for record in catalog.evidence_records}
    identifier = next(
        item for item in plan.selected_evidence_ids
        if records[item].evidence_type == EvidenceType.TECHNICAL_SKILL
    )
    records[identifier].original_content = 'GitHub'

    text, aliases, _entry_aliases = _build_llm_input(plan, records)
    assert 'GitHub' in text
    assert identifier in aliases


def test_validation_flags_generated_contact_pii(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    data = _valid_payload(plan, catalog)
    data['summary_sentences'][0]['text'] = 'Reach me at leak@example.invalid.'
    payload = TailoredResumePayload.model_validate(data)

    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is False
    assert any(finding.code == 'contact_pii' for finding in report.findings)


def test_validation_flags_generated_pii_in_all_text_fields(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    data = _valid_payload(plan, catalog)
    data['headline_title'] = 'Contact ada@example.invalid'
    data['tagline'] = 'Call +1 (555) 010-9999'
    data['skill_groups'][0]['group_name'] = 'Portfolio: https://ada.example.invalid'
    section = data['sections'][0]
    section['entries'][0]['title'] = 'Phone +1 (555) 010-9999'
    section['entries'][0]['meta'] = 'https://ada.example.invalid'
    section['entries'][0]['bullets'][0]['text'] = 'Email ada@example.invalid'
    payload = TailoredResumePayload.model_validate(data)

    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    pii_locations = {
        finding.location
        for finding in report.findings
        if finding.code == 'contact_pii'
    }
    assert {
        'headline_title',
        'tagline',
        'skill_groups[0].group_name',
        'sections[0].entries[0].title',
        'sections[0].entries[0].meta',
        'sections[0].entries[0].bullets[0]',
    } <= pii_locations


def test_metric_tokenizer_preserves_decimals_abbreviations_and_versions():
    assert _numeric_tokens('$1.2M') == {'$1.2m'}
    assert _numeric_tokens('$1.3M') == {'$1.3m'}
    assert _numeric_tokens('3.5K') == {'3.5k'}
    assert _numeric_tokens('3.6K') == {'3.6k'}
    assert _numeric_tokens('version 3.12.14') == {'3.12.14'}
    assert _numeric_tokens('version 3.12.15') == {'3.12.15'}
    assert _numeric_tokens('2021-2024') == {'2021', '2024'}
    assert _numeric_tokens('V2') == set()
    assert _numeric_tokens('Python 3') == {'3'}


def test_abbreviated_and_decimal_metric_mismatch_is_ungrounded(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    records = {record.evidence_id: record for record in catalog.evidence_records}
    identifier = next(
        item for item in plan.selected_evidence_ids
        if records[item].evidence_type == EvidenceType.PROFESSIONAL_SUMMARY
    )
    updated_plan, updated_catalog = _replace_record_content(
        plan,
        catalog,
        identifier,
        'Delivered $1.2M revenue to 3.5K users at 99.9% uptime on version 3.12.14.',
    )
    data = _valid_payload(updated_plan, updated_catalog)
    data['summary_sentences'] = [{
        'text': (
            'Delivered $1.3M revenue to 3.6K users at 99.5% uptime '
            'on version 3.12.15.'
        ),
        'evidence_ids': [identifier],
    }]
    payload = TailoredResumePayload.model_validate(data)

    report = validate_tailored_resume(
        payload, updated_plan, updated_catalog, raise_on_error=False
    )
    assert report.traceability_verified is True
    metric_findings = [
        finding for finding in report.findings
        if finding.code == 'ungrounded_metric'
    ]
    assert metric_findings and metric_findings[0].severity == 'warning'
    with pytest.raises(ResumeGenerationError):
        validate_tailored_resume(
            payload, updated_plan, updated_catalog, strict_metrics=True
        )


def test_generation_sends_aliases_and_resolves_real_ids(pipeline):
    paths, commands, transport, plan, catalog, snapshot, manifest = pipeline
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)
    transport.response = _alias_payload(
        _valid_payload(plan, catalog),
        plan,
        hydrated.evidence_alias_by_id,
        hydrated.entry_alias_by_id,
    )

    assert cli.main(commands['generate']) == 0

    generation_input = transport.calls[1]['payload']['input']
    assert 'E1' in generation_input
    assert 'ENT1' in generation_input
    assert re.search(r'[0-9a-f]{64}', generation_input) is None

    artifact = TailoredResumeArtifact.model_validate_json(paths['resume_json'].read_bytes())
    cited = [
        identifier
        for sentence in artifact.content.summary_sentences
        for identifier in sentence.evidence_ids
    ]
    assert cited
    assert all(len(identifier) == 64 for identifier in cited)


def test_generation_repairs_once_after_schema_failure(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline
    transport.responses = [
        {'headline_title': '', NAME: 'unexpected'},
        _valid_payload(plan, catalog),
    ]

    assert cli.main(commands['generate']) == 0
    assert len(transport.calls) == 3

    repair_input = transport.calls[2]['payload']['input']
    assert 'APPLICATION_REPAIR_FEEDBACK' in repair_input
    assert NAME not in repair_input
    assert CONTACT_EMAIL not in repair_input
    assert EXCLUDED_MARKER not in repair_input
    assert paths['resume_json'].exists()
    assert paths['resume_docx'].exists()


def test_generation_repair_failure_returns_controlled_error(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline
    transport.responses = [
        {'headline_title': ''},
        {'headline_title': ''},
    ]

    assert cli.main(commands['generate']) == 2
    assert len(transport.calls) == 3
    assert not paths['resume_json'].exists()
    assert not paths['resume_docx'].exists()


@pytest.mark.parametrize('failure', ['invalid_json', 'unknown_alias'])
def test_generation_repairs_once_after_parse_or_alias_failure(pipeline, failure):
    paths, commands, transport, plan, catalog, snapshot, manifest = pipeline
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)
    valid = _alias_payload(
        _valid_payload(plan, catalog),
        plan,
        hydrated.evidence_alias_by_id,
        hydrated.entry_alias_by_id,
    )
    if failure == 'invalid_json':
        first = '{"headline_title": "Broken", '
    else:
        first = json.loads(json.dumps(valid))
        if first['summary_sentences']:
            first['summary_sentences'][0]['evidence_ids'] = ['E999']
        elif first['skill_groups']:
            first['skill_groups'][0]['skills'][0]['evidence_ids'] = ['E999']
        else:
            first['sections'][0]['entries'][0]['bullets'][0]['evidence_ids'] = ['E999']

    transport.responses = [first, valid]
    assert cli.main(commands['generate']) == 0
    assert len(transport.calls) == 3

    repair_input = transport.calls[2]['payload']['input']
    assert 'APPLICATION_REPAIR_FEEDBACK' in repair_input
    assert CONTACT_EMAIL not in repair_input
    assert EXCLUDED_MARKER not in repair_input
    assert re.search(r'[0-9a-f]{64}', repair_input) is None

    artifact = TailoredResumeArtifact.model_validate_json(paths['resume_json'].read_bytes())
    cited = [
        identifier
        for sentence in artifact.content.summary_sentences
        for identifier in sentence.evidence_ids
    ]
    assert cited
    assert all(len(identifier) == 64 for identifier in cited)
    assert all(identifier != 'E999' for identifier in cited)


def test_repair_feedback_redacts_pii_and_evidence_hashes():
    payload = 'a' * 64
    sanitized = _sanitize_repair_details([{
        'code': 'invalid',
        'location': f'evidence.{payload}.original_content',
        'message': f'Contact leak@example.invalid for {payload}',
    }])

    assert payload not in json.dumps(sanitized)
    assert 'leak@example.invalid' not in json.dumps(sanitized)
    assert sanitized[0]['location'].endswith('original_content')


def test_entry_scope_repair_details_include_exact_allowed_aliases(pipeline):
    paths, *_ = pipeline
    plan, catalog, snapshot, manifest = _loaded(paths['plan'], paths['candidate'])
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)

    provider_payload = json.loads(hydrated.llm_input_text)
    entry_payloads = {
        entry['entry_id']: entry
        for section in provider_payload['ordered_sections']
        for entry in section['entries']
    }
    for entry_payload in entry_payloads.values():
        assert entry_payload['allowed_evidence_ids'] == entry_payload['selected_evidence_ids']

    target = next(
        entry
        for section in plan.ordered_sections
        for entry in section.entries
        if entry.selected_evidence_ids
    )
    target_scope = set(target.selected_evidence_ids)
    other_id = next(
        identifier
        for identifier in plan.selected_evidence_ids
        if identifier not in target_scope
    )

    data = _valid_payload(plan, catalog)
    for section in data['sections']:
        for entry in section['entries']:
            if entry['entry_id'] == target.entry_id:
                entry['bullets'][0]['evidence_ids'] = [other_id]
    payload = TailoredResumePayload.model_validate(data)
    report = validate_tailored_resume(
        payload, plan, catalog, raise_on_error=False
    )
    details = _validation_repair_details(
        report, payload=payload, plan=plan, hydrated=hydrated
    )
    detail = next(
        item for item in details
        if item['code'] == 'entry_evidence_out_of_scope'
    )
    entry_alias = hydrated.entry_alias_by_id[target.entry_id]
    allowed_aliases = [
        hydrated.evidence_alias_by_id[identifier]
        for identifier in target.selected_evidence_ids
        if identifier in hydrated.evidence_alias_by_id
    ]

    assert f'Cite ONLY aliases from {entry_alias}: [' in detail['message']
    for alias in allowed_aliases:
        assert alias in detail['message']
    assert re.search(r'[0-9a-f]{64}', detail['message']) is None
    for identifier in target.selected_evidence_ids:
        assert identifier not in detail['message']


def test_generation_repair_failure_after_invalid_json_returns_controlled_error(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline
    transport.responses = ['not valid json', 'still not valid json']

    assert cli.main(commands['generate']) == 2
    assert len(transport.calls) == 3
    assert not paths['resume_json'].exists()
    assert not paths['resume_docx'].exists()


def test_sanitize_repair_details_deduplicates_identical_entries():
    detail = {
        'code': 'entry_evidence_out_of_scope',
        'location': 'sections[0].entries[1].bullets[1]',
        'message': 'Cite ONLY aliases from ENT2 selected_evidence_ids.',
    }
    sanitized = _sanitize_repair_details([
        detail,
        dict(detail),
        dict(detail),
        {**detail, 'location': 'sections[0].entries[1].bullets[2]'},
    ])

    assert len(sanitized) == 2
    assert sanitized[0] == detail
    assert sanitized[1]['location'].endswith('bullets[2]')


def test_exhausted_resume_repair_preserves_final_sanitized_details(pipeline):
    _paths, _commands, transport, plan, catalog, snapshot, manifest = pipeline
    transport.calls.clear()
    transport.responses = [
        'not valid json',
        {'headline_title': '', 'unexpected_provider_field': 'value'},
    ]
    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)

    with pytest.raises(ResumeGenerationError, match='one repair retry') as excinfo:
        ResumeGenerator(client).generate(plan, catalog, snapshot, manifest)

    assert len(transport.calls) == 2
    codes = {detail['code'] for detail in excinfo.value.repair_details}
    assert 'extra_forbidden' in codes
    assert 'invalid_json' not in codes
    for detail in excinfo.value.repair_details:
        assert set(detail) <= {'code', 'location', 'message'}


def test_max_repair_attempts_two_recovers_after_distinct_failures(pipeline):
    _paths, _commands, transport, plan, catalog, snapshot, manifest = pipeline
    transport.calls.clear()
    transport.responses = [
        'not valid json',
        {'headline_title': '', 'unexpected_provider_field': 'value'},
        _valid_payload(plan, catalog),
    ]
    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)

    artifact = ResumeGenerator(
        client, max_repair_attempts=2
    ).generate(plan, catalog, snapshot, manifest)

    assert artifact.validation.traceability_verified is True
    assert len(transport.calls) == 3
    for call in transport.calls[1:]:
        assert 'Make ONLY targeted edits' in call['payload']['input']


def test_default_repair_attempts_stops_after_one_retry(pipeline):
    _paths, _commands, transport, plan, catalog, snapshot, manifest = pipeline
    transport.calls.clear()
    transport.responses = [
        'not valid json',
        {'headline_title': '', 'unexpected_provider_field': 'value'},
    ]
    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)

    with pytest.raises(ResumeGenerationError, match='one repair retry'):
        ResumeGenerator(client).generate(plan, catalog, snapshot, manifest)

    assert len(transport.calls) == 2


def test_pii_tainted_resume_draft_is_never_echoed_in_repair_input(pipeline):
    _paths, _commands, transport, plan, catalog, snapshot, manifest = pipeline
    transport.calls.clear()
    draft_only_marker = 'DRAFT_ONLY_MARKER_XYZ'
    tainted = _valid_payload(plan, catalog)
    tainted['headline_title'] = f'{draft_only_marker} {CONTACT_EMAIL}'
    transport.responses = [tainted, _valid_payload(plan, catalog)]
    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)

    artifact = ResumeGenerator(client).generate(plan, catalog, snapshot, manifest)

    assert artifact.validation.traceability_verified is True
    repair_input = transport.calls[1]['payload']['input']
    assert 'APPLICATION_REPAIR_FEEDBACK' in repair_input
    assert CONTACT_EMAIL not in repair_input
    assert draft_only_marker not in repair_input


def test_docx_skips_non_section_outputs_and_rejects_invalid_page_size(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline
    assert cli.main(commands['generate']) == 0
    artifact = TailoredResumeArtifact.model_validate_json(paths['resume_json'].read_bytes())

    evidence_id = artifact.content.summary_sentences[0].evidence_ids[0]
    skill_evidence_id = artifact.content.skill_groups[0].skills[0].evidence_ids[0]
    data = artifact.content.model_dump(mode='python')
    data['summary_sentences'] = [
        {'text': 'Summary text', 'evidence_ids': [evidence_id]}
    ]
    data['skill_groups'] = [{
        'group_name': 'Languages',
        'skills': [{'skill_text': 'Python', 'evidence_ids': [skill_evidence_id]}],
    }]
    data['sections'] = [
        {
            'section_id': 'professional-summary',
            'heading_text': 'SUMMARY',
            'entries': [{
                'entry_id': 'summary-entry',
                'title': 'Summary entry',
                'meta': None,
                'bullets': [{'text': 'Summary bullet', 'evidence_ids': [evidence_id]}],
            }],
        },
        {
            'section_id': 'technical-skills',
            'heading_text': 'TECHNICAL SKILLS',
            'entries': [{
                'entry_id': 'skills-entry',
                'title': 'Skills entry',
                'meta': None,
                'bullets': [{'text': 'Skills bullet', 'evidence_ids': [skill_evidence_id]}],
            }],
        },
    ]
    duplicate = artifact.model_copy(
        update={'content': TailoredResumePayload.model_validate(data)}
    )
    document = docx_renderer.build_document(duplicate)
    headings = [
        paragraph.text for paragraph in document.paragraphs
        if paragraph.style.name == 'Resume Section Heading'
    ]
    assert headings == ['SUMMARY', 'TECHNICAL SKILLS']

    with pytest.raises(docx_renderer.DocxRenderError):
        docx_renderer.resolve_page_size('Tabloid')


def test_invalid_page_size_returns_controlled_exit(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline
    with patch.object(
        docx_renderer,
        'render_docx_bytes',
        side_effect=docx_renderer.DocxRenderError('unsupported page size'),
    ):
        assert cli.main(commands['generate']) == 2
    assert not paths['resume_json'].exists()
    assert not paths['resume_docx'].exists()


def test_generation_supports_letter_page_size(pipeline):
    paths, commands, transport, plan, catalog, _snapshot, _manifest = pipeline
    assert cli.main(commands['generate'] + ['--page-size', 'Letter']) == 0
    document = Document(paths['resume_docx'])
    section = document.sections[0]
    assert section.page_width == Inches(8.5)
    assert section.page_height == Inches(11)


def test_generation_hydrates_catalog_without_manifest(pipeline):
    paths, *_ = pipeline
    plan, catalog, snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, None)
    assert hydrated.llm_input_text
    assert hydrated.header.full_name == NAME


def test_llm_input_handles_unresolved_source_span(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    records = {record.evidence_id: record for record in catalog.evidence_records}
    section = next(section for section in plan.ordered_sections if section.entries)
    entry = section.entries[0]
    unresolved = entry.model_copy(update={
        'identity_evidence_id': None,
        'grouping_basis': 'unresolved_source_span',
        'entry_id': entry.selected_evidence_ids[0],
    })
    updated_section = section.model_copy(update={
        'entries': [unresolved],
        'entry_grouping_complete': False,
    })
    updated_plan = plan.model_copy(update={
        'ordered_sections': [
            updated_section if item.section_id == section.section_id else item
            for item in plan.ordered_sections
        ],
    })

    text, _aliases, entry_aliases = _build_llm_input(updated_plan, records)
    assert unresolved.entry_id in entry_aliases
    assert 'identity_evidence_id' in text


def test_unresolved_entry_with_legacy_catalog_hydrates_and_renders_letter(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    standalone = paths['candidate'].parent / 'standalone_candidate.json'
    standalone.write_text(catalog.model_dump_json(indent=2), encoding='utf-8')
    loaded_catalog, loaded_snapshot, loaded_manifest = load_candidate_evidence_input(
        cli.PROJECT_ROOT, standalone
    )
    assert loaded_snapshot is None
    assert loaded_manifest is None

    section = next(section for section in plan.ordered_sections if section.entries)
    entry = section.entries[0]
    unresolved = entry.model_copy(update={
        'identity_evidence_id': None,
        'grouping_basis': 'unresolved_source_span',
        'entry_id': entry.selected_evidence_ids[0],
    })
    updated_section = section.model_copy(update={
        'entries': [unresolved],
        'entry_grouping_complete': False,
    })
    updated_plan = plan.model_copy(update={
        'ordered_sections': [
            updated_section if item.section_id == section.section_id else item
            for item in plan.ordered_sections
        ],
    })

    hydrated = hydrate_plan_evidence(
        updated_plan, loaded_catalog, loaded_snapshot, loaded_manifest
    )
    assert hydrated.header.full_name == NAME
    assert unresolved.entry_id in hydrated.entry_alias_by_id

    payload = TailoredResumePayload.model_validate(
        _valid_payload(updated_plan, loaded_catalog)
    )
    report = validate_tailored_resume(payload, updated_plan, loaded_catalog)
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version=updated_plan.schema_version,
        model='synthetic-generation-model',
        header=hydrated.header,
        content=payload,
        validation=report,
    )
    document = docx_renderer.build_document(artifact, page_size='Letter')
    page = document.sections[0]
    assert page.page_width == Inches(8.5)
    assert page.page_height == Inches(11)


def test_docx_renders_two_line_contact_uppercase_headings_entry_metadata_and_compact_edu(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    records = {record.evidence_id: record for record in catalog.evidence_records}

    exp_section = next(s for s in plan.ordered_sections if s.section_id == 'professional-experience')
    proj_section = next(s for s in plan.ordered_sections if s.section_id == 'projects')
    edu_section = next(s for s in plan.ordered_sections if s.section_id == 'education')
    cert_section = next(s for s in plan.ordered_sections if s.section_id == 'certifications')

    exp_entry = exp_section.entries[0]
    proj_entry = proj_section.entries[0]
    edu_entry = edu_section.entries[0]
    cert_entry = cert_section.entries[0]
    exp_bullets = [
        {'text': records[eid].original_content.strip(), 'evidence_ids': [eid]}
        for eid in exp_entry.selected_evidence_ids
        if not records[eid].original_content.strip().startswith('Original synthetic')
    ] or [{'text': records[exp_entry.selected_evidence_ids[0]].original_content.strip(),
           'evidence_ids': [exp_entry.selected_evidence_ids[0]]}]

    base_payload = _valid_payload(plan, catalog)
    payload = TailoredResumePayload.model_validate({
        'headline_title': 'AI & Backend Engineer',
        'tagline': None,
        'summary_sentences': base_payload['summary_sentences'],
        'skill_groups': base_payload['skill_groups'],
        'sections': [
            {
                'section_id': 'professional-experience',
                'heading_text': exp_section.heading_text,
                'entries': [{
                    'entry_id': exp_entry.entry_id,
                    'title': 'Software Engineer',
                    'organization': 'Example Organization',
                    'dates': '2021-2024',
                    'location': 'Remote',
                    'tech_stack': None,
                    'meta': None,
                    'bullets': exp_bullets,
                }],
            },
            {
                'section_id': 'projects',
                'heading_text': proj_section.heading_text,
                'entries': [{
                    'entry_id': proj_entry.entry_id,
                    'title': 'Synthetic Service',
                    'organization': None,
                    'dates': '2024',
                    'location': None,
                    'tech_stack': 'Python, SQL',
                    'meta': None,
                    'bullets': [{
                        'text': records[proj_entry.selected_evidence_ids[-1]].original_content.strip(),
                        'evidence_ids': [proj_entry.selected_evidence_ids[-1]],
                    }],
                }],
            },
            {
                'section_id': 'education',
                'heading_text': edu_section.heading_text,
                'entries': [{
                    'entry_id': edu_entry.entry_id,
                    'title': 'Bachelor degree in Computer Science',
                    'organization': 'Example University',
                    'dates': '2017-2021',
                    'location': None,
                    'tech_stack': None,
                    'meta': None,
                    'bullets': [],
                }],
            },
            {
                'section_id': 'certifications',
                'heading_text': cert_section.heading_text,
                'entries': [{
                    'entry_id': cert_entry.entry_id,
                    'title': 'AWS Certified Developer',
                    'organization': 'Amazon Web Services',
                    'dates': None,
                    'location': None,
                    'tech_stack': None,
                    'meta': None,
                    'bullets': [],
                }],
            },
        ],
    })
    header = DeterministicHeader(
        full_name=NAME,
        contact_lines=[
            'Aster, Lumen',
            '+1 (555) 010-9999',
            CONTACT_EMAIL,
            'https://linkedin.com/in/candidate',
            'https://github.com/candidate',
        ],
    )
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version=plan.schema_version,
        model='synthetic-generation-model',
        header=header,
        content=payload,
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )

    document = docx_renderer.build_document(artifact)
    contact_paragraphs = [
        p.text for p in document.paragraphs if p.style.name == 'Resume Contact'
    ]
    assert contact_paragraphs == [
        f'Aster, Lumen  |  +1 (555) 010-9999  |  {CONTACT_EMAIL}',
        'linkedin.com/in/candidate  |  github.com/candidate',
    ]

    headings = [
        p.text for p in document.paragraphs if p.style.name == 'Resume Section Heading'
    ]
    assert headings == [
        'SUMMARY',
        'TECHNICAL SKILLS',
        exp_section.heading_text.upper(),
        proj_section.heading_text.upper(),
        edu_section.heading_text.upper(),
        cert_section.heading_text.upper(),
    ]

    texts = [p.text for p in document.paragraphs]
    assert 'Software Engineer — Example Organization\t2021-2024' in texts
    assert 'Remote' in texts
    assert 'Synthetic Service\t2024' in texts
    assert 'Synthetic Service | Python, SQL' not in texts
    assert 'Bachelor degree in Computer Science — Example University\t2017-2021' in texts
    assert 'AWS Certified Developer — Amazon Web Services' in texts
    bullet_count = sum(1 for p in document.paragraphs if p.style.name == 'List Bullet')
    assert bullet_count == len(exp_bullets) + 1


def test_docx_dates_use_one_consistent_month_and_dash_style():
    document = _artifact_document([
        {
            'entry_id': 'role-1',
            'title': 'Synthetic Role One',
            'organization': None,
            'dates': 'August-September 2024',
            'location': None,
            'tech_stack': None,
            'meta': None,
            'bullets': [],
        },
        {
            'entry_id': 'role-2',
            'title': 'Synthetic Role Two',
            'organization': None,
            'dates': 'October 2024 - February 2026',
            'location': None,
            'tech_stack': None,
            'meta': None,
            'bullets': [],
        },
        {
            'entry_id': 'role-3',
            'title': 'Synthetic Role Three',
            'organization': None,
            'dates': 'Expected September 2026',
            'location': None,
            'tech_stack': None,
            'meta': None,
            'bullets': [],
        },
        {
            'entry_id': 'role-4',
            'title': 'Synthetic Role Four',
            'organization': None,
            'dates': 'Present',
            'location': None,
            'tech_stack': None,
            'meta': None,
            'bullets': [],
        },
    ])
    texts = [p.text for p in document.paragraphs]
    assert 'Synthetic Role One\tAug - Sep 2024' in texts
    assert 'Synthetic Role Two\tOct 2024 - Feb 2026' in texts
    assert 'Synthetic Role Three\tExpected Sep 2026' in texts
    assert 'Synthetic Role Four\tPresent' in texts
    assert not any(
        month in text
        for text in texts
        for month in ('August', 'September', 'October', 'February')
    )


def test_docx_rendering_omits_stray_separators_and_normalizes_skill_items():
    document = _artifact_document(
        [{
            'entry_id': 'metadata-only',
            'title': 'Synthetic Title',
            'organization': '',
            'dates': None,
            'location': '|',
            'tech_stack': None,
            'meta': ':',
            'bullets': [],
        }],
        contact_lines=['|', CONTACT_EMAIL],
        skill_groups=[{
            'group_name': 'Synthetic Skills',
            'skills': [
                {'skill_text': 'Python.', 'evidence_ids': ['synthetic-evidence']},
                {'skill_text': 'SQL', 'evidence_ids': ['synthetic-evidence']},
            ],
        }],
    )
    texts = [p.text for p in document.paragraphs]
    contact = [p.text for p in document.paragraphs if p.style.name == 'Resume Contact']
    assert contact == [CONTACT_EMAIL]
    assert 'Synthetic Skills: Python · SQL' in texts
    assert not any(text.strip() in {':', '|', '·'} for text in texts)
    assert not any(' | ' in text and text.strip().endswith('|') for text in texts)
    assert not any(text.strip().startswith('|') for text in texts)


def test_docx_body_order_and_entry_title_date_share_one_paragraph():
    document = _artifact_document(
        [{
            'entry_id': 'role-with-date',
            'title': 'Synthetic Role',
            'organization': None,
            'dates': 'August-September 2024',
            'location': None,
            'tech_stack': None,
            'meta': None,
            'bullets': [],
        }],
        contact_lines=[CONTACT_EMAIL],
    )
    texts = [p.text for p in document.paragraphs]
    name_index = texts.index(NAME)
    contact_index = next(
        index for index, text in enumerate(texts) if CONTACT_EMAIL in text
    )
    summary_index = texts.index('SUMMARY')
    assert name_index < contact_index < summary_index
    assert len(document.tables) == 0
    section = document.sections[0]
    assert ''.join(p.text for p in section.header.paragraphs).strip() == ''
    assert ''.join(p.text for p in section.footer.paragraphs).strip() == ''
    entry_paragraphs = [
        p for p in document.paragraphs
        if 'Synthetic Role' in p.text and 'Aug - Sep 2024' in p.text
    ]
    assert len(entry_paragraphs) == 1
    assert '\t' in entry_paragraphs[0].text
    assert len(entry_paragraphs[0].paragraph_format.tab_stops) > 0


def test_supporting_skill_grounded_in_selected_evidence_passes_validation(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    records = {record.evidence_id: record for record in catalog.evidence_records}
    k8s_id = next(
        identifier for identifier in plan.selected_evidence_ids
        if 'Kubernetes' in records[identifier].original_content
    )
    data = _valid_payload(plan, catalog)
    data['skill_groups'].append({
        'group_name': 'Databases & DevOps',
        'skills': [{'skill_text': 'Kubernetes', 'evidence_ids': [k8s_id]}],
    })
    payload = TailoredResumePayload.model_validate(data)
    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is True
    assert not any(f.code == 'skill_not_planned' for f in report.findings)


def test_unselected_technical_skills_catalog_records_enter_provider_input_and_skill_validation(pipeline):
    paths, *_ = pipeline
    plan, catalog, snapshot, manifest = _loaded(paths['plan'], paths['candidate'])

    # Add an extra TECHNICAL_SKILL record to the catalog that is NOT in plan.selected_evidence_ids,
    # and register it as excluded in plan.evidence_provenance (simulating planner budget omission).
    extra_text = 'FastAPI, Redis, pytest, Docker Compose Email: hidden@example.invalid'
    extra_id = hashlib.sha256(b'extra-tech-skill-record').hexdigest()
    extra_record = EvidenceRecord(
        evidence_id=extra_id,
        evidence_type=EvidenceType.TECHNICAL_SKILL,
        original_content=extra_text,
        section_reference='technical-skills-database',
    )
    heading_id = hashlib.sha256(b'heading-tech-skill-record').hexdigest()
    heading_record = EvidenceRecord(
        evidence_id=heading_id,
        evidence_type=EvidenceType.TECHNICAL_SKILL,
        original_content='2. Technical Profile',
        section_reference='technical-profile',
        formatting={'style': 'Heading 1'},
    )
    updated_catalog = catalog.model_copy(update={
        'evidence_records': [*catalog.evidence_records, extra_record, heading_record],
    })
    template_prov = plan.evidence_provenance[0]
    updated_plan = plan.model_copy(update={
        'evidence_provenance': [
            *plan.evidence_provenance,
            template_prov.model_copy(update={
                'evidence_id': extra_id,
                'content_sha256': content_sha256(extra_text),
            }),
            template_prov.model_copy(update={
                'evidence_id': heading_id,
                'content_sha256': content_sha256('2. Technical Profile'),
            }),
        ],
    })

    hydrated = hydrate_plan_evidence(updated_plan, updated_catalog, snapshot, manifest)
    provider_payload = json.loads(hydrated.llm_input_text)
    tech_evidence = provider_payload['technical_skills_evidence']
    tech_contents = [item['original_content'] for item in tech_evidence]

    assert extra_id in hydrated.evidence_alias_by_id
    assert heading_id not in hydrated.evidence_alias_by_id
    assert any('FastAPI, Redis, pytest, Docker Compose' in item for item in tech_contents)
    assert 'hidden@example.invalid' not in hydrated.llm_input_text

    # Valid discrete skills grounded in that unselected TECHNICAL_SKILL catalog record pass validation.
    valid_data = _valid_payload(updated_plan, updated_catalog)
    valid_data['skill_groups'].append({
        'group_name': 'Databases & Caching',
        'skills': [
            {'skill_text': 'FastAPI', 'evidence_ids': [extra_id]},
            {'skill_text': 'Redis', 'evidence_ids': [extra_id]},
            {'skill_text': 'pytest', 'evidence_ids': [extra_id]},
        ],
    })
    report = validate_tailored_resume(
        TailoredResumePayload.model_validate(valid_data),
        updated_plan,
        updated_catalog,
        raise_on_error=False,
    )
    assert report.traceability_verified is True
    assert not report.findings


    # Citing an unselected TECHNICAL_SKILL record in summary_sentences remains forbidden.
    bad_summary = _valid_payload(updated_plan, updated_catalog)
    bad_summary['summary_sentences'][0]['evidence_ids'] = [extra_id]
    summary_report = validate_tailored_resume(
        TailoredResumePayload.model_validate(bad_summary),
        updated_plan,
        updated_catalog,
        raise_on_error=False,
    )
    assert summary_report.traceability_verified is False
    assert any(f.code == 'evidence_not_selected' for f in summary_report.findings)


def test_generate_resume_pdf_only_writes_0600_pdf_without_leftover_docx(pipeline, monkeypatch):
    from pathlib import Path
    import shutil
    import subprocess

    paths, _commands, _transport, *_ = pipeline
    pdf_path = paths['resume_json'].parent / 'tailored_resume.pdf'
    recorded = {}

    def fake_which(name):
        return '/usr/bin/soffice' if name == 'soffice' else None

    def fake_run(command, **kwargs):
        recorded['command'] = list(command)
        recorded['timeout'] = kwargs.get('timeout')
        outdir = Path(command[command.index('--outdir') + 1])
        source_docx = Path(command[-1])
        assert source_docx.is_file()
        (outdir / f'{source_docx.stem}.pdf').write_bytes(writer_pdf())
        return SimpleNamespace(returncode=0, stdout='', stderr='')

    monkeypatch.setattr(shutil, 'which', fake_which)
    monkeypatch.setattr(subprocess, 'run', fake_run)

    exit_code = cli.main([
        'generate-resume',
        '--plan', str(paths['plan']),
        '--candidate-evidence', str(paths['candidate']),
        '--output-json', str(paths['resume_json']),
        '--output-pdf', str(pdf_path),
    ])

    assert exit_code == 0
    assert paths['resume_json'].is_file()
    assert pdf_path.is_file()
    assert pdf_path.read_bytes().startswith(b'%PDF-')
    assert stat.S_IMODE(pdf_path.stat().st_mode) == 0o600
    assert not paths['resume_docx'].exists()
    assert list(paths['resume_json'].parent.glob('*.docx')) == []
    assert list(paths['resume_json'].parent.glob('.resume-pdf-*')) == []
    command = recorded['command']
    assert command[0] == '/usr/bin/soffice'
    assert {'--headless', '--nologo', '--nofirststartwizard'} <= set(command)
    assert command[command.index('--convert-to') + 1] == 'pdf'
    assert recorded['timeout'] == 60


def test_generate_resume_with_docx_and_pdf_writes_both_with_0600(pipeline, monkeypatch):
    from pathlib import Path
    import shutil
    import subprocess

    paths, _commands, _transport, *_ = pipeline
    pdf_path = paths['resume_json'].parent / 'tailored_resume.pdf'
    recorded = {}

    monkeypatch.setattr(shutil, 'which', lambda name: '/usr/bin/libreoffice' if name == 'libreoffice' else None)

    def fake_run(command, **kwargs):
        recorded['source_docx'] = Path(command[-1])
        outdir = Path(command[command.index('--outdir') + 1])
        (outdir / f'{recorded["source_docx"].stem}.pdf').write_bytes(writer_pdf())
        return SimpleNamespace(returncode=0, stdout='', stderr='')

    monkeypatch.setattr(subprocess, 'run', fake_run)

    exit_code = cli.main([
        'generate-resume',
        '--plan', str(paths['plan']),
        '--candidate-evidence', str(paths['candidate']),
        '--output-json', str(paths['resume_json']),
        '--output-docx', str(paths['resume_docx']),
        '--output-pdf', str(pdf_path),
    ])

    assert exit_code == 0
    assert paths['resume_docx'].is_file()
    assert pdf_path.is_file()
    assert recorded['source_docx'] == paths['resume_docx']
    assert stat.S_IMODE(paths['resume_docx'].stat().st_mode) == 0o600
    assert stat.S_IMODE(pdf_path.stat().st_mode) == 0o600


def test_generate_resume_requires_docx_or_pdf_and_confines_pdf_path(pipeline, capsys):
    paths, _commands, transport, *_ = pipeline
    calls = len(transport.calls)

    # Neither --output-docx nor --output-pdf -> exit code 2, no provider call
    assert cli.main([
        'generate-resume',
        '--plan', str(paths['plan']),
        '--candidate-evidence', str(paths['candidate']),
        '--output-json', str(paths['resume_json']),
    ]) == 2
    assert 'At least one of --output-docx or --output-pdf' in capsys.readouterr().out
    assert len(transport.calls) == calls

    # --output-pdf outside data/private/processed/ -> exit code 2
    outside_pdf = paths['source'].parent / 'escaped.pdf'
    assert cli.main([
        'generate-resume',
        '--plan', str(paths['plan']),
        '--candidate-evidence', str(paths['candidate']),
        '--output-json', str(paths['resume_json']),
        '--output-pdf', str(outside_pdf),
    ]) == 2
    assert not outside_pdf.exists()
    assert len(transport.calls) == calls

    # --output-pdf aliasing --output-json or --output-docx -> exit code 2
    assert cli.main([
        'generate-resume',
        '--plan', str(paths['plan']),
        '--candidate-evidence', str(paths['candidate']),
        '--output-json', str(paths['resume_json']),
        '--output-docx', str(paths['resume_docx']),
        '--output-pdf', str(paths['resume_docx']),
    ]) == 2
    assert len(transport.calls) == calls


def test_render_resume_pdf_and_cli_fail_clearly_without_libreoffice(pipeline, monkeypatch, capsys):
    import shutil

    paths, _commands, transport, plan, catalog, snapshot, manifest = pipeline
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)
    payload = TailoredResumePayload.model_validate(_valid_payload(plan, catalog))
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version=plan.schema_version,
        model='synthetic-generation-model',
        header=hydrated.header,
        content=payload,
        validation=validate_tailored_resume(payload, plan, catalog),
    )

    monkeypatch.setattr(shutil, 'which', lambda _name: None)
    pdf_path = paths['resume_json'].parent / 'missing_lo.pdf'

    with pytest.raises(RuntimeError, match='libreoffice-writer'):
        docx_renderer.render_resume_pdf(artifact, pdf_path)
    assert not pdf_path.exists()

    calls = len(transport.calls)
    exit_code = cli.main([
        'generate-resume',
        '--plan', str(paths['plan']),
        '--candidate-evidence', str(paths['candidate']),
        '--output-json', str(paths['resume_json']),
        '--output-pdf', str(pdf_path),
    ])
    assert exit_code == 2
    assert 'libreoffice-writer' in capsys.readouterr().out
    assert len(transport.calls) == calls
    assert not paths['resume_json'].exists()
    assert not pdf_path.exists()


def test_docx_contact_header_compacts_url_display_and_preserves_https_hyperlinks():
    header = DeterministicHeader(
        full_name='Ada Lovelace',
        contact_lines=[
            'Aster, Lumen',
            'ada@example.invalid',
            'https://www.linkedin.com/in/ada/',
            'http://www.github.com/ada/',
            'https://ada.dev/me/',
        ],
    )
    payload = TailoredResumePayload.model_validate({
        'headline_title': 'Backend & AI Engineer',
        'tagline': None,
        'summary_sentences': [],
        'skill_groups': [],
        'sections': [],
    })
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-generation-model',
        header=header,
        content=payload,
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )

    document = docx_renderer.build_document(artifact)
    contact_paragraphs = [
        p for p in document.paragraphs if p.style.name == 'Resume Contact'
    ]
    assert [p.text for p in contact_paragraphs] == [
        'Aster, Lumen  |  ada@example.invalid',
        'linkedin.com/in/ada  |  github.com/ada  |  ada.dev/me',
    ]
    assert [(h.text, h.url) for h in contact_paragraphs[1].hyperlinks] == [
        ('linkedin.com/in/ada', 'https://www.linkedin.com/in/ada/'),
        ('github.com/ada', 'http://www.github.com/ada/'),
        ('ada.dev/me', 'https://ada.dev/me/'),
    ]


def test_docx_executive_layout_inline_skills_right_tab_dates_and_no_tech_stack_dump(pipeline):
    from docx.enum.text import WD_TAB_ALIGNMENT

    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    records = {record.evidence_id: record for record in catalog.evidence_records}

    exp_section = next(s for s in plan.ordered_sections if s.section_id == 'professional-experience')
    proj_section = next(s for s in plan.ordered_sections if s.section_id == 'projects')
    exp_entry = exp_section.entries[0]
    proj_entry = proj_section.entries[0]

    skill_ids = [s.matched_evidence_ids[0] for s in plan.prioritized_skills]
    payload = TailoredResumePayload.model_validate({
        'headline_title': 'AI Engineer',
        'tagline': None,
        'summary_sentences': _valid_payload(plan, catalog)['summary_sentences'],
        'skill_groups': [
            {
                'group_name': 'Languages & Backend',
                'skills': [
                    {'skill_text': 'Python', 'evidence_ids': [skill_ids[0]]},
                    {'skill_text': 'SQL', 'evidence_ids': [skill_ids[-1]]},
                ],
            },
        ],
        'sections': [
            {
                'section_id': 'professional-experience',
                'heading_text': exp_section.heading_text,
                'entries': [{
                    'entry_id': exp_entry.entry_id,
                    'title': 'Backend Engineer',
                    'organization': 'Example Corp',
                    'dates': '2022-2024',
                    'location': None,
                    'tech_stack': 'Python, Docker, Redis',
                    'meta': None,
                    'bullets': [{
                        'text': records[exp_entry.selected_evidence_ids[-1]].original_content.strip(),
                        'evidence_ids': [exp_entry.selected_evidence_ids[-1]],
                    }],
                }],
            },
            {
                'section_id': 'projects',
                'heading_text': proj_section.heading_text,
                'entries': [{
                    'entry_id': proj_entry.entry_id,
                    'title': 'RAG Pipeline',
                    'organization': 'Independent',
                    'dates': '2025',
                    'location': None,
                    'tech_stack': 'Python, BM25, Pydantic, Chroma, FastAPI',
                    'meta': None,
                    'bullets': [{
                        'text': records[proj_entry.selected_evidence_ids[-1]].original_content.strip(),
                        'evidence_ids': [proj_entry.selected_evidence_ids[-1]],
                    }],
                }],
            },
        ],
    })
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version=plan.schema_version,
        model='synthetic-generation-model',
        header=DeterministicHeader(full_name='Ada Lovelace', contact_lines=[]),
        content=payload,
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )

    document = docx_renderer.build_document(artifact)
    assert len(document.tables) == 0
    sec = document.sections[0]
    assert abs(sec.top_margin - Inches(0.38)) <= 635
    assert abs(sec.bottom_margin - Inches(0.38)) <= 635
    assert sec.left_margin == Inches(0.5)
    assert sec.right_margin == Inches(0.5)

    inline_skill_paragraphs = [
        p for p in document.paragraphs
        if p.style.name == 'Resume Body' and p.text.startswith('Languages & Backend: ')
    ]
    assert len(inline_skill_paragraphs) == 1
    skill_p = inline_skill_paragraphs[0]
    assert skill_p.text == 'Languages & Backend: Python · SQL'
    assert skill_p.runs[0].bold is True
    assert skill_p.runs[1].bold is not True

    all_text = '\n'.join(p.text for p in document.paragraphs)
    assert 'BM25, Pydantic, Chroma' not in all_text
    assert 'Docker, Redis' not in all_text

    job_p = next(p for p in document.paragraphs if p.style.name == 'Resume Job Title')
    assert job_p.text == 'Backend Engineer — Example Corp\t2022-2024'
    assert any(ts.alignment == WD_TAB_ALIGNMENT.RIGHT for ts in job_p.paragraph_format.tab_stops)

    proj_p = next(p for p in document.paragraphs if p.style.name == 'Resume Project Title')
    assert proj_p.text == 'RAG Pipeline — Independent\t2025'
    assert any(ts.alignment == WD_TAB_ALIGNMENT.RIGHT for ts in proj_p.paragraph_format.tab_stops)


def test_generation_prompt_specifies_adaptive_capabilities_metrics_and_overlap_rules():
    assert RESUME_GENERATION_PROMPT_VERSION == '1.6.2'
    assert '38 to 52' in RESUME_GENERATION_INSTRUCTIONS
    assert '4 to 5 JD-adaptive' in RESUME_GENERATION_INSTRUCTIONS
    assert 'grounded engineering capabilities' in RESUME_GENERATION_INSTRUCTIONS
    assert 'architecture patterns' in RESUME_GENERATION_INSTRUCTIONS
    assert 'evaluation methods' in RESUME_GENERATION_INSTRUCTIONS
    assert 'Signal Over Padding' in RESUME_GENERATION_INSTRUCTIONS
    assert '1 to 4 words each' in RESUME_GENERATION_INSTRUCTIONS
    assert 'Mandatory Quantified Metric Preservation' in RESUME_GENERATION_INSTRUCTIONS
    assert 'Cross-Section Overlap Condensation' in RESUME_GENERATION_INSTRUCTIONS
    for tier in ('Mid-Level', 'Senior', 'Staff', 'Lead', 'Principal', 'Architect'):
        assert tier in RESUME_GENERATION_INSTRUCTIONS
    assert 'selected_evidence_ids' in RESUME_GENERATION_INSTRUCTIONS
    assert '"languages"' in RESUME_GENERATION_INSTRUCTIONS
    assert 'metadata-only professional-experience timeline entries' in RESUME_GENERATION_INSTRUCTIONS


def test_generation_prompt_aligns_headline_and_summary_opening_to_one_grounded_role():
    instructions = ' '.join(RESUME_GENERATION_INSTRUCTIONS.split())
    generation, repair = instructions.split('If APPLICATION_REPAIR_FEEDBACK is present,')
    assert "target_job_context.role_title overlaps the candidate's selected evidence" in generation
    assert 'unsupported, or too senior, choose the closest truthful, evidence-backed role' in generation
    fields = 'headline_title and the opening clause of summary_sentences[0].text'
    assert f'Use that same role in {fields}' in generation
    assert f'If a correction changes the grounded role, update {fields} together' in repair


def test_languages_section_renders_as_single_compact_inline_line_and_strips_bullets():
    from resume_assistant.generation_models import (
        DeterministicHeader,
        GroundingValidationReport,
        TailoredResumeArtifact,
        TailoredResumePayload,
    )
    from resume_assistant.resume_generator import _normalize_language_sections

    payload = TailoredResumePayload.model_validate({
        'headline_title': 'Software Engineer',
        'tagline': None,
        'summary_sentences': [],
        'skill_groups': [],
        'sections': [
            {
                'section_id': 'languages',
                'heading_text': 'Languages',
                'entries': [
                    {
                        'entry_id': 'lang-1',
                        'title': 'Languages',
                        'organization': None,
                        'dates': None,
                        'location': None,
                        'tech_stack': None,
                        'meta': None,
                        'bullets': [
                            {'text': 'Arabic (Native)', 'evidence_ids': ['e1']},
                            {'text': 'English (Professional Working Proficiency)', 'evidence_ids': ['e2']},
                        ],
                    },
                ],
            },
        ],
    })
    normalized = _normalize_language_sections(payload)
    assert normalized.sections[0].entries[0].bullets == []
    assert normalized.sections[0].entries[0].title == 'Arabic (Native) · English (Professional Working Proficiency)'

    multi_entry_payload = TailoredResumePayload.model_validate({
        'headline_title': 'Software Engineer',
        'tagline': None,
        'summary_sentences': [],
        'skill_groups': [],
        'sections': [
            {
                'section_id': 'languages',
                'heading_text': 'Languages',
                'entries': [
                    {
                        'entry_id': 'lang-1',
                        'title': 'Arabic',
                        'organization': None,
                        'dates': None,
                        'location': None,
                        'tech_stack': None,
                        'meta': 'Native',
                        'bullets': [],
                    },
                    {
                        'entry_id': 'lang-2',
                        'title': 'English (Professional Working Proficiency)',
                        'organization': None,
                        'dates': None,
                        'location': None,
                        'tech_stack': None,
                        'meta': None,
                        'bullets': [],
                    },
                ],
            },
        ],
    })
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-generation-model',
        header=DeterministicHeader(full_name='Ada Lovelace', contact_lines=[]),
        content=multi_entry_payload,
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )
    document = docx_renderer.build_document(artifact)
    lang_heading_idx = next(
        idx for idx, p in enumerate(document.paragraphs) if p.text == 'LANGUAGES'
    )
    body_paragraphs = document.paragraphs[lang_heading_idx + 1:]
    assert len(body_paragraphs) == 1
    assert body_paragraphs[0].style.name == 'Resume Body'
    assert body_paragraphs[0].text == 'Arabic (Native) · English (Professional Working Proficiency)'


def test_education_long_header_abbreviates_months_and_tightens_font_to_avoid_date_wrapping():
    from docx.shared import Pt
    from resume_assistant.generation_models import (
        DeterministicHeader,
        GroundingValidationReport,
        TailoredResumeArtifact,
        TailoredResumePayload,
    )

    payload = TailoredResumePayload.model_validate({
        'headline_title': 'Software Engineer',
        'tagline': None,
        'summary_sentences': [],
        'skill_groups': [],
        'sections': [
            {
                'section_id': 'education',
                'heading_text': 'Education',
                'entries': [
                    {
                        'entry_id': 'edu-long',
                        'title': 'Bachelor of Engineering in Synthetic Systems Research',
                        'organization': 'Example School',
                        'dates': 'October 2007 – July 2011',
                        'location': None,
                        'tech_stack': None,
                        'meta': None,
                        'bullets': [],
                    },
                    {
                        'entry_id': 'edu-extra-long',
                        'title': 'Bachelor of Engineering in Synthetic Systems Research',
                        'organization': 'Example School',
                        'dates': 'October 2007 – July 2011',
                        'location': 'Aster, Lumen',
                        'tech_stack': None,
                        'meta': None,
                        'bullets': [],
                    },
                    {
                        'entry_id': 'edu-short',
                        'title': 'MSc Computer Science',
                        'organization': 'State University',
                        'dates': 'January 2024 – May 2025',
                        'location': None,
                        'tech_stack': None,
                        'meta': None,
                        'bullets': [],
                    },
                ],
            },
        ],
    })
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-generation-model',
        header=DeterministicHeader(full_name='Ada Lovelace', contact_lines=[]),
        content=payload,
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )
    document = docx_renderer.build_document(artifact, page_size='A4')
    edu_paragraphs = [
        p for p in document.paragraphs if p.style.name == 'Resume Subheading'
    ]
    assert len(edu_paragraphs) == 3
    assert edu_paragraphs[0].text == (
        'Bachelor of Engineering in Synthetic Systems Research — Example School\tOct 2007 - Jul 2011'
    )
    assert edu_paragraphs[1].text == (
        'Bachelor of Engineering in Synthetic Systems Research — Example School | Aster, Lumen\tOct 2007 - Jul 2011'
    )
    assert edu_paragraphs[1].runs[0].font.size in (Pt(8.5), Pt(8))
    assert edu_paragraphs[1].runs[1].font.size in (Pt(8.5), Pt(8))
    assert edu_paragraphs[2].text == 'MSc Computer Science — State University\tJan 2024 - May 2025'
    assert edu_paragraphs[2].runs[0].font.size is None
    assert edu_paragraphs[2].runs[1].font.size is None


def test_prioritized_skill_catalog_fallback_grounding_and_alias_repair_hints(pipeline):
    from resume_assistant.resume_generator import _validation_repair_details
    from resume_assistant.section_plan import ExcludedEvidence, content_sha256

    paths, *_ = pipeline
    plan, catalog, snapshot, manifest = _loaded(paths['plan'], paths['candidate'])
    planned = plan.prioritized_skills[0]

    extra_matching = catalog.evidence_records[0].model_copy(update={
        'evidence_id': 'e' * 64,
        'evidence_type': EvidenceType.TECHNICAL_SKILL,
        'section_reference': 'technical-skills-database',
        'original_content': f'{planned.skill_text}, FastAPI, Redis',
        'formatting': {'style': 'Normal'},
    })
    extra_duplicate = catalog.evidence_records[0].model_copy(update={
        'evidence_id': 'd' * 64,
        'evidence_type': EvidenceType.TECHNICAL_SKILL,
        'section_reference': 'technical-skills-database',
        'original_content': f'  {planned.skill_text}, FastAPI, Redis ',
        'formatting': {'style': 'Normal'},
    })
    extra_unrelated = catalog.evidence_records[0].model_copy(update={
        'evidence_id': 'f' * 64,
        'evidence_type': EvidenceType.TECHNICAL_SKILL,
        'section_reference': 'technical-skills-database',
        'original_content': 'Terraform, Kubernetes',
        'formatting': {'style': 'Normal'},
    })
    updated_catalog = catalog.model_copy(update={
        'evidence_records': [
            *catalog.evidence_records,
            extra_matching,
            extra_duplicate,
            extra_unrelated,
        ],
    })
    template_prov = plan.evidence_provenance[0]
    updated_plan = plan.model_copy(update={
        'excluded_evidence': [
            *plan.excluded_evidence,
            ExcludedEvidence(evidence_id=extra_matching.evidence_id, reason='output_section_budget_exhausted'),
            ExcludedEvidence(evidence_id=extra_duplicate.evidence_id, reason='output_section_budget_exhausted'),
            ExcludedEvidence(evidence_id=extra_unrelated.evidence_id, reason='output_section_budget_exhausted'),
        ],
        'evidence_provenance': [
            *plan.evidence_provenance,
            template_prov.model_copy(update={
                'evidence_id': extra_matching.evidence_id,
                'evidence_type': EvidenceType.TECHNICAL_SKILL,
                'source_section_reference': 'technical-skills-database',
                'output_section_id': None,
                'resume_entry_id': None,
                'content_eligible': True,
                'atomic_skill_text': None,
                'content_sha256': content_sha256(extra_matching.original_content),
            }),
            template_prov.model_copy(update={
                'evidence_id': extra_duplicate.evidence_id,
                'evidence_type': EvidenceType.TECHNICAL_SKILL,
                'source_section_reference': 'technical-skills-database',
                'output_section_id': None,
                'resume_entry_id': None,
                'content_eligible': True,
                'atomic_skill_text': None,
                'content_sha256': content_sha256(extra_duplicate.original_content),
            }),
            template_prov.model_copy(update={
                'evidence_id': extra_unrelated.evidence_id,
                'evidence_type': EvidenceType.TECHNICAL_SKILL,
                'source_section_reference': 'technical-skills-database',
                'output_section_id': None,
                'resume_entry_id': None,
                'content_eligible': True,
                'atomic_skill_text': None,
                'content_sha256': content_sha256(extra_unrelated.original_content),
            }),
        ],
    })

    hydrated = hydrate_plan_evidence(updated_plan, updated_catalog, snapshot, manifest)
    assert extra_matching.evidence_id in hydrated.evidence_alias_by_id
    assert extra_duplicate.evidence_id not in hydrated.evidence_alias_by_id

    grounded_sk = _valid_payload(updated_plan, updated_catalog)
    grounded_sk['skill_groups'][0]['skills'][0]['evidence_ids'] = [extra_matching.evidence_id]
    ok_report = validate_tailored_resume(
        TailoredResumePayload.model_validate(grounded_sk),
        updated_plan,
        updated_catalog,
        raise_on_error=False,
    )
    assert ok_report.traceability_verified is True

    ungrounded_sk = _valid_payload(updated_plan, updated_catalog)
    ungrounded_sk['skill_groups'][0]['skills'][0]['evidence_ids'] = [extra_unrelated.evidence_id]
    bad_payload = TailoredResumePayload.model_validate(ungrounded_sk)
    bad_report = validate_tailored_resume(
        bad_payload,
        updated_plan,
        updated_catalog,
        raise_on_error=False,
    )
    assert bad_report.traceability_verified is False
    assert any(f.code == 'skill_evidence_out_of_scope' for f in bad_report.findings)

    details = _validation_repair_details(
        bad_report, payload=bad_payload, plan=updated_plan, hydrated=hydrated
    )
    skill_detail = next(d for d in details if d['code'] == 'skill_evidence_out_of_scope')
    assert 'Use matched_evidence_ids:' in skill_detail['message']
    for eid in planned.matched_evidence_ids:
        assert hydrated.evidence_alias_by_id[eid] in skill_detail['message']
        assert eid not in skill_detail['message']


def test_metadata_only_experience_entry_allows_empty_bullets_and_renders_cleanly(pipeline):
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    data = _valid_payload(plan, catalog)
    exp_section = next(s for s in data['sections'] if s['section_id'] == 'professional-experience')
    exp_section['entries'][0]['organization'] = 'National Service'
    exp_section['entries'][0]['dates'] = '2023 – 2024'
    exp_section['entries'][0]['location'] = 'Aster, Lumen'
    exp_section['entries'][0]['bullets'] = []

    payload = TailoredResumePayload.model_validate(data)
    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    assert report.traceability_verified is True
    assert not any(f.severity == 'error' for f in report.findings)

    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version=plan.schema_version,
        model='synthetic-generation-model',
        header=DeterministicHeader(full_name='Ada Lovelace', contact_lines=[]),
        content=payload,
        validation=report,
    )
    document = docx_renderer.build_document(artifact, page_size='A4')
    job_heading_idx = next(
        idx for idx, p in enumerate(document.paragraphs) if p.style.name == 'Resume Job Title'
    )
    assert 'National Service' in document.paragraphs[job_heading_idx].text
    assert document.paragraphs[job_heading_idx + 1].style.name == 'Resume Entry Meta'
    assert document.paragraphs[job_heading_idx + 1].text == 'Aster, Lumen'
    assert not any(
        p.style.name == 'List Bullet' and not p.text.strip()
        for p in document.paragraphs
    )


def test_compact_tier_layout_parameters_and_validation(pipeline):
    from docx.shared import Pt

    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    payload = TailoredResumePayload.model_validate(_valid_payload(plan, catalog))
    report = validate_tailored_resume(payload, plan, catalog, raise_on_error=False)
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version=plan.schema_version,
        model='synthetic-generation-model',
        header=DeterministicHeader(full_name=NAME, contact_lines=[f'Email: {CONTACT_EMAIL}']),
        content=payload,
        validation=report,
    )

    for tier, expected_margin_in, expected_pt, expected_spacing in (
        (0, 0.38, 9.0, 1.06),
        (1, 0.34, 8.75, 1.04),
        (2, 0.31, 8.5, 1.02),
    ):
        document = docx_renderer.build_document(artifact, page_size='A4', compact_tier=tier)
        assert len(document.tables) == 0
        sec = document.sections[0]
        assert abs(sec.top_margin - Inches(expected_margin_in)) <= 635
        assert abs(sec.bottom_margin - Inches(expected_margin_in)) <= 635
        # OOXML stores font sizes in integer half-points (0.5pt quantization).
        assert abs(document.styles['Resume Body'].font.size - Pt(expected_pt)) <= Pt(0.25)
        assert abs(document.styles['List Bullet'].font.size - Pt(expected_pt)) <= Pt(0.25)
        # OOXML stores multiple line spacing in integer 240ths of a line.
        assert document.styles['Resume Body'].paragraph_format.line_spacing == pytest.approx(
            expected_spacing, abs=0.005
        )

    for invalid_tier in (-1, 3, True):
        with pytest.raises(docx_renderer.DocxRenderError):
            docx_renderer.build_document(artifact, page_size='A4', compact_tier=invalid_tier)


def test_technical_skill_capabilities_subsection_headers_and_punctuation_grounding(pipeline):
    paths, *_ = pipeline
    plan, catalog, snapshot, manifest = _loaded(paths['plan'], paths['candidate'])

    cap_text = (
        'Human\u2013in\u2013the\u2013Loop, Precision@K, LLM-as-a-Judge, '
        'Role-Based Access Control (RBAC), Keyword Search (BM25)'
    )
    cap_id = hashlib.sha256(b'capability-terms-record').hexdigest()
    subhead_text = 'Evaluation & Retrieval Capabilities'
    subhead_id = hashlib.sha256(b'subhead-tech-skill-record').hexdigest()
    tophead_text = '2. Technical Profile'
    tophead_id = hashlib.sha256(b'tophead-tech-skill-record').hexdigest()

    updated_catalog = catalog.model_copy(update={
        'evidence_records': [
            *catalog.evidence_records,
            EvidenceRecord(
                evidence_id=tophead_id,
                evidence_type=EvidenceType.TECHNICAL_SKILL,
                original_content=tophead_text,
                section_reference='technical-profile',
                formatting={'style': 'Heading 1'},
            ),
            EvidenceRecord(
                evidence_id=subhead_id,
                evidence_type=EvidenceType.TECHNICAL_SKILL,
                original_content=subhead_text,
                section_reference='technical-profile',
                formatting={'style': 'Heading 2'},
            ),
            EvidenceRecord(
                evidence_id=cap_id,
                evidence_type=EvidenceType.TECHNICAL_SKILL,
                original_content=cap_text,
                section_reference='technical-skills-database',
            ),
        ],
    })
    template_prov = plan.evidence_provenance[0]
    updated_plan = plan.model_copy(update={
        'evidence_provenance': [
            *plan.evidence_provenance,
            template_prov.model_copy(update={
                'evidence_id': tophead_id,
                'content_sha256': content_sha256(tophead_text),
            }),
            template_prov.model_copy(update={
                'evidence_id': subhead_id,
                'content_sha256': content_sha256(subhead_text),
            }),
            template_prov.model_copy(update={
                'evidence_id': cap_id,
                'content_sha256': content_sha256(cap_text),
            }),
        ],
    })

    hydrated = hydrate_plan_evidence(updated_plan, updated_catalog, snapshot, manifest)
    provider_payload = json.loads(hydrated.llm_input_text)
    tech_contents = [item['original_content'] for item in provider_payload['technical_skills_evidence']]

    assert tophead_id not in hydrated.evidence_alias_by_id
    assert subhead_id in hydrated.evidence_alias_by_id
    assert cap_id in hydrated.evidence_alias_by_id
    assert subhead_text in tech_contents
    assert cap_text in tech_contents

    valid_data = _valid_payload(updated_plan, updated_catalog)
    valid_data['skill_groups'].append({
        'group_name': 'Retrieval & Evaluation Capabilities',
        'skills': [
            {'skill_text': 'Human-in-the-Loop', 'evidence_ids': [cap_id]},
            {'skill_text': 'Precision@K', 'evidence_ids': [cap_id]},
            {'skill_text': 'LLM-as-a-Judge', 'evidence_ids': [cap_id]},
            {'skill_text': 'Role-Based Access Control (RBAC)', 'evidence_ids': [cap_id]},
            {'skill_text': 'Keyword Search (BM25)', 'evidence_ids': [cap_id]},
        ],
    })
    report = validate_tailored_resume(
        TailoredResumePayload.model_validate(valid_data),
        updated_plan,
        updated_catalog,
        raise_on_error=False,
    )
    assert report.traceability_verified is True
    assert not report.findings


def _append_cert_records(plan, catalog, new_records, new_entries):
    template_prov = plan.evidence_provenance[0]
    updated_catalog = catalog.model_copy(update={
        'evidence_records': [*catalog.evidence_records, *new_records],
    })
    added_ids = [rec.evidence_id for rec in new_records]
    cert_section = next(s for s in plan.ordered_sections if s.section_id == 'certifications')
    updated_cert = cert_section.model_copy(update={
        'selected_evidence_ids': [*cert_section.selected_evidence_ids, *added_ids],
        'entries': [*cert_section.entries, *new_entries],
    })
    updated_plan = plan.model_copy(update={
        'selected_evidence_ids': [*plan.selected_evidence_ids, *added_ids],
        'ordered_sections': [
            updated_cert if s.section_id == 'certifications' else s
            for s in plan.ordered_sections
        ],
        'evidence_provenance': [
            *plan.evidence_provenance,
            *[
                template_prov.model_copy(update={
                    'evidence_id': rec.evidence_id,
                    'content_sha256': content_sha256(rec.original_content),
                })
                for rec in new_records
            ],
        ],
    })
    return updated_plan, updated_catalog


def test_d02_withholds_domain_shaped_course_titles_and_preserves_safe_siblings(pipeline):
    '''D02-R01/R02: Domain-shaped course titles are withheld whole with local warning while safe siblings stay exact.'''
    from resume_assistant.models import TableEvidenceContext
    from resume_assistant.section_plan import PlannedResumeEntry

    paths, *_ = pipeline
    plan, catalog, snapshot, manifest = _loaded(paths['plan'], paths['candidate'])
    template = next(
        rec for rec in catalog.evidence_records
        if rec.evidence_type == EvidenceType.CERTIFICATION
    )

    # Unsafe paragraph title, unsafe table row, unsafe multiline cell,
    # safe sibling row with explicit verify URL cell, safe plain & compound titles,
    # and safe parent certification with one unsafe child course and one safe sibling course.
    unsafe_para = template.model_copy(update={
        'evidence_id': 'd02-unsafe-para',
        'original_content': 'Example.ai Fundamentals',
        'table_context': None,
    })
    unsafe_row = template.model_copy(update={
        'evidence_id': 'd02-unsafe-row',
        'original_content': 'IBM watsonx.ai Lab\nCoursera\nIn Progress',
        'table_context': TableEvidenceContext(
            table_index=9, row_index=1, column_count=3,
            cell_texts=['IBM watsonx.ai Lab', 'Coursera', 'In Progress'],
        ),
    })
    unsafe_multiline = template.model_copy(update={
        'evidence_id': 'd02-unsafe-multi',
        'original_content': 'Applied RAG Track\nCourse 2: Fast.ai Deep Learning\nCompleted 2026',
        'table_context': TableEvidenceContext(
            table_index=9, row_index=2, column_count=2,
            cell_texts=['Applied RAG Track\nCourse 2: Fast.ai Deep Learning', 'Completed 2026'],
        ),
    })
    safe_verify_row = template.model_copy(update={
        'evidence_id': 'd02-safe-verify',
        'original_content': 'Node.js & Python Systems\nCoursera\nhttps://coursera.example.invalid/verify/123',
        'table_context': TableEvidenceContext(
            table_index=9, row_index=3, column_count=3,
            cell_texts=['Node.js & Python Systems', 'Coursera', 'https://coursera.example.invalid/verify/123'],
        ),
    })
    parent_in_progress = template.model_copy(update={
        'evidence_id': 'd02-parent-cert',
        'original_content': 'AI Engineering Certificate (In Progress — 4 of 5 courses completed)',
        'table_context': None,
    })
    child_unsafe = template.model_copy(update={
        'evidence_id': 'd02-child-unsafe',
        'original_content': 'Course 3: DeepLearning.AI Agent Workflows',
        'table_context': None,
    })
    child_safe = template.model_copy(update={
        'evidence_id': 'd02-child-safe',
        'original_content': 'Course 4: Production Evaluation Systems (Completed)',
        'table_context': None,
    })
    # Entry whose identity itself is unsafe, with a child detail record that must not orphan.
    orphan_head = template.model_copy(update={
        'evidence_id': 'd02-orphan-head',
        'original_content': 'Example.ai Specialist Track',
        'table_context': None,
    })
    orphan_detail = template.model_copy(update={
        'evidence_id': 'd02-orphan-detail',
        'original_content': 'Status: Completed 2026',
        'table_context': None,
    })

    new_records = [
        unsafe_para, unsafe_row, unsafe_multiline, safe_verify_row,
        parent_in_progress, child_unsafe, child_safe, orphan_head, orphan_detail,
    ]
    new_entries = [
        PlannedResumeEntry(
            entry_id='d02-unsafe-para', source_section_reference='certifications-and-professional-development',
            identity_evidence_id='d02-unsafe-para', grouping_basis='source_heading',
            selected_evidence_ids=['d02-unsafe-para'],
        ),
        PlannedResumeEntry(
            entry_id='d02-unsafe-row', source_section_reference='certifications-and-professional-development',
            identity_evidence_id='d02-unsafe-row', grouping_basis='table_row',
            selected_evidence_ids=['d02-unsafe-row'],
        ),
        PlannedResumeEntry(
            entry_id='d02-unsafe-multi', source_section_reference='certifications-and-professional-development',
            identity_evidence_id='d02-unsafe-multi', grouping_basis='table_row',
            selected_evidence_ids=['d02-unsafe-multi'],
        ),
        PlannedResumeEntry(
            entry_id='d02-safe-verify', source_section_reference='certifications-and-professional-development',
            identity_evidence_id='d02-safe-verify', grouping_basis='table_row',
            selected_evidence_ids=['d02-safe-verify'],
        ),
        PlannedResumeEntry(
            entry_id='d02-parent-cert', source_section_reference='certifications-and-professional-development',
            identity_evidence_id='d02-parent-cert', grouping_basis='source_heading',
            selected_evidence_ids=['d02-parent-cert', 'd02-child-unsafe', 'd02-child-safe'],
        ),
        PlannedResumeEntry(
            entry_id='d02-orphan-head', source_section_reference='certifications-and-professional-development',
            identity_evidence_id='d02-orphan-head', grouping_basis='source_heading',
            selected_evidence_ids=['d02-orphan-head', 'd02-orphan-detail'],
        ),
    ]
    updated_plan, updated_catalog = _append_cert_records(plan, catalog, new_records, new_entries)

    hydrated = hydrate_plan_evidence(updated_plan, updated_catalog, snapshot, manifest)
    text = hydrated.llm_input_text

    # No shortened or leaked titles reach provider input.
    for forbidden in (
        'Example.ai', 'Fundamentals', 'watsonx.ai', 'Fast.ai', 'DeepLearning.AI',
        'Agent Workflows', 'coursera.example.invalid', 'Status: Completed 2026',
    ):
        assert forbidden not in text

    # Omitted records have no aliases (including cascaded orphan detail).
    for omitted in (
        'd02-unsafe-para', 'd02-unsafe-row', 'd02-unsafe-multi',
        'd02-child-unsafe', 'd02-orphan-head', 'd02-orphan-detail',
    ):
        assert omitted not in hydrated.evidence_alias_by_id
        assert omitted in hydrated.omitted_evidence_ids

    # Safe siblings, parent grouping, and completion vs in-progress status survive intact.
    assert 'd02-safe-verify' in hydrated.evidence_alias_by_id
    assert 'Node.js & Python Systems' in text
    assert 'd02-parent-cert' in hydrated.evidence_alias_by_id
    assert 'AI Engineering Certificate (In Progress — 4 of 5 courses completed)' in text
    assert 'd02-child-safe' in hydrated.evidence_alias_by_id
    assert 'Course 4: Production Evaluation Systems (Completed)' in text
    assert 'AWS Certified Developer' in text

    # Privacy-safe local warning emitted without quoting sensitive titles.
    assert len(hydrated.projection_warnings) == 1
    warning = hydrated.projection_warnings[0]
    assert warning.severity == 'warning'
    assert warning.code == 'credential_title_omitted'
    assert warning.location == 'sections.certifications'
    assert 'Example.ai' not in warning.message
    assert 'watsonx.ai' not in warning.message
    assert set(warning.evidence_ids) == {
        'd02-unsafe-para', 'd02-unsafe-row', 'd02-unsafe-multi',
        'd02-child-unsafe', 'd02-orphan-head',
    }


def test_d02_resume_repair_preserves_projection_and_surfaces_warning(pipeline):
    '''D02-R03: Initial and repair resume requests exclude omitted credentials and warnings.'''
    from resume_assistant.section_plan import PlannedResumeEntry

    paths, *_ = pipeline
    plan, catalog, snapshot, manifest = _loaded(paths['plan'], paths['candidate'])
    template = next(
        rec for rec in catalog.evidence_records
        if rec.evidence_type == EvidenceType.CERTIFICATION
    )
    unsafe = template.model_copy(update={
        'evidence_id': 'd02-repair-unsafe',
        'original_content': 'Example.ai Fundamentals (verify@example.invalid)',
        'table_context': None,
    })
    updated_plan, updated_catalog = _append_cert_records(
        plan, catalog, [unsafe], [
            PlannedResumeEntry(
                entry_id='d02-repair-unsafe', source_section_reference='certifications-and-professional-development',
                identity_evidence_id='d02-repair-unsafe', grouping_basis='source_heading',
                selected_evidence_ids=['d02-repair-unsafe'],
            ),
        ],
    )
    hydrated = hydrate_plan_evidence(updated_plan, updated_catalog, snapshot, manifest)
    valid_raw = _valid_payload(plan, catalog)
    aliased_valid = _alias_payload(
        valid_raw,
        updated_plan,
        evidence_map=hydrated.evidence_alias_by_id,
        entry_map=hydrated.entry_alias_by_id,
    )
    bad_first = json.loads(json.dumps(aliased_valid))
    bad_first['summary_sentences'][0]['evidence_ids'] = ['E999999']

    seen_inputs: list[str] = []

    def transport(url, headers, payload, timeout):
        seen_inputs.append(payload['input'])
        body = bad_first if len(seen_inputs) == 1 else aliased_valid
        envelope = {
            'status': 'completed',
            'error': None,
            'incomplete_details': None,
            'output': [{
                'type': 'message',
                'role': 'assistant',
                'status': 'completed',
                'content': [{'type': 'output_text', 'text': json.dumps(body)}],
            }],
        }
        return 200, json.dumps(envelope).encode('utf-8')

    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)
    artifact = ResumeGenerator(client, max_repair_attempts=1).generate(
        updated_plan, updated_catalog, snapshot, manifest,
    )

    assert len(seen_inputs) == 2
    for sent in seen_inputs:
        assert 'Example.ai' not in sent
        assert 'Fundamentals' not in sent
        assert 'verify@example.invalid' not in sent
        assert 'credential_title_omitted' not in sent
    assert artifact.validation.traceability_verified is True
    assert any(
        f.severity == 'warning' and f.code == 'credential_title_omitted'
        for f in artifact.validation.findings
    )


def test_d02_fails_closed_with_zero_provider_calls_when_no_safe_evidence_remains(pipeline):
    '''D02-R03 / D02-AC3: All-unsafe plan fails before any provider call.'''
    paths, *_ = pipeline
    plan, catalog, snapshot, manifest = _loaded(paths['plan'], paths['candidate'])
    cert_section = next(s for s in plan.ordered_sections if s.section_id == 'certifications')
    cert_id = cert_section.selected_evidence_ids[0]
    unsafe_text = 'Example.ai Fundamentals'
    updated_records = [
        rec.model_copy(update={'original_content': unsafe_text, 'table_context': None})
        if rec.evidence_id == cert_id else rec
        for rec in catalog.evidence_records
    ]
    updated_catalog = catalog.model_copy(update={'evidence_records': updated_records})
    cert_only_section = cert_section.model_copy(update={
        'selected_evidence_ids': [cert_id],
        'entries': [cert_section.entries[0].model_copy(update={
            'identity_evidence_id': cert_id,
            'selected_evidence_ids': [cert_id],
        })],
    })
    updated_plan = plan.model_copy(update={
        'selected_evidence_ids': [cert_id],
        'ordered_sections': [cert_only_section],
        'prioritized_skills': [],
        'evidence_provenance': [
            prov.model_copy(update={'content_sha256': content_sha256(unsafe_text)})
            if prov.evidence_id == cert_id else prov
            for prov in plan.evidence_provenance
        ],
    })
    calls = []

    def transport(url, headers, payload, timeout):
        calls.append(payload)
        return 200, b'{}'

    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)
    with pytest.raises(ResumeGenerationError, match='no shareable selected evidence'):
        ResumeGenerator(client).generate(updated_plan, updated_catalog, snapshot, manifest)
    assert calls == []


def test_d03_d04_d05_table_headers_metrics_and_metadata_projection(tmp_path):
    '''D03-D05: Table headers are suppressed, data rows retain column labels, and internal metadata is filtered.'''
    from resume_assistant.evidence import build_evidence_catalog
    from resume_assistant.extractor import MasterResumeExtractor
    from resume_assistant.job_models import (
        CitedValue,
        JOB_ANALYSIS_PROMPT_VERSION,
        JobDescriptionAnalysis,
        SkillItem,
    )
    from resume_assistant.matching import CandidateJobMatcher
    from resume_assistant.section_plan import build_plan_budgets
    from resume_assistant.section_planner import SectionPlanner

    doc = Document()
    doc.add_heading('1. Professional Identity', level=1)
    doc.add_paragraph(NAME)
    doc.add_paragraph(f'Email: {CONTACT_EMAIL}')
    doc.add_paragraph('AI & Python Backend Engineer building RAG systems.')

    doc.add_heading('2. Independent Software and AI Projects', level=1)
    p_head = doc.add_paragraph()
    p_head.add_run('2.1 Clinical Q&A System').bold = True
    doc.add_paragraph('Built hybrid RAG pipeline in Python using BM25 and RRF.')
    meta_table = doc.add_table(rows=4, cols=2)
    for row_idx, (k, v) in enumerate([
        ('Field', 'Value'),
        ('Status', 'In Progress'),
        ('Repository Visibility', 'Private — Internal Staging'),
        ('Key Contribution', 'Implemented cross-encoder reranking over 130 clinical queries.'),
    ]):
        meta_table.rows[row_idx].cells[0].text = k
        meta_table.rows[row_idx].cells[1].text = v

    metrics_table = doc.add_table(rows=3, cols=5)
    for row_idx, vals in enumerate([
        ('Metric', 'Baseline', 'Primary Benchmark', 'Independent Holdout', 'Verification'),
        ('Precision@1', '35%', '85%', '82%', 'Measured'),
        ('Throughput', '10 req/s', '40 req/s', '38 req/s', 'Estimated'),
    ]):
        for col_idx, val in enumerate(vals):
            metrics_table.rows[row_idx].cells[col_idx].text = val

    doc.add_heading('3. Certifications and Professional Development', level=1)
    cert_table = doc.add_table(rows=2, cols=3)
    for row_idx, vals in enumerate([
        ('Credential', 'Organization', 'Issued / ID'),
        ('Python Systems Certificate', 'Example Academy', 'Mar 2026'),
    ]):
        for col_idx, val in enumerate(vals):
            cert_table.rows[row_idx].cells[col_idx].text = val

    doc.add_heading('4. Languages', level=1)
    lang_table = doc.add_table(rows=3, cols=2)
    for row_idx, (k, v) in enumerate([
        ('Language', 'Proficiency'),
        ('Arabic', 'Native'),
        ('English', 'Intermediate B1+'),
    ]):
        lang_table.rows[row_idx].cells[0].text = k
        lang_table.rows[row_idx].cells[1].text = v

    master = tmp_path / 'synth_d03_d05.docx'
    doc.save(master)
    snapshot = MasterResumeExtractor(master).extract()
    catalog = build_evidence_catalog(snapshot)
    analysis = JobDescriptionAnalysis(
        prompt_version=JOB_ANALYSIS_PROMPT_VERSION,
        role_title=CitedValue(value='AI Engineer', quotation='AI Engineer'),
        company_name=CitedValue(value='Acme', quotation='Acme'),
        seniority_level=None, employment_type=None, work_arrangement=None,
        responsibilities=[], preferred_skills=[], uncertain_skills=[],
        education_requirements=[], experience_requirements=[],
        languages=[], certifications=[], ambiguities=[],
        missing_information=['seniority_level', 'employment_type', 'work_arrangement'],
        required_skills=[
            SkillItem(name='Python', quotation='Python', classification_context='Required: Python'),
            SkillItem(name='RAG', quotation='RAG', classification_context='Required: RAG'),
            SkillItem(name='BM25', quotation='BM25', classification_context='Required: BM25'),
        ],
    )
    match = CandidateJobMatcher(catalog).assess(analysis)
    plan = SectionPlanner(build_plan_budgets(include_languages=True)).plan(
        analysis, match, catalog, snapshot,
    )
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot)
    bundle = json.loads(hydrated.llm_input_text)

    sections_by_id = {sec['section_id']: sec for sec in bundle['ordered_sections']}
    # D03: Language header row omitted; data rows preserve Language + Proficiency binding.
    lang_entries = sections_by_id['languages']['entries']
    assert len(lang_entries) == 2
    lang_texts = [ev['original_content'] for ent in lang_entries for ev in ent['evidence']]
    assert lang_texts == [
        'Language: Arabic | Proficiency: Native',
        'Language: English | Proficiency: Intermediate B1+',
    ]

    # D03/D04/D05: Project entry omits table headers & internal repo visibility,
    # retains Status qualifier, and preserves column labels on measured vs estimated metrics.
    proj_evs = [
        ev['original_content']
        for ent in sections_by_id['projects']['entries']
        for ev in ent['evidence']
    ]
    assert 'Field\nValue' not in proj_evs
    assert not any('Repository Visibility' in text for text in proj_evs)
    assert 'Status: In Progress' in proj_evs
    assert 'Key Contribution: Implemented cross-encoder reranking over 130 clinical queries.' in proj_evs
    assert (
        'Metric: Precision@1 | Baseline: 35% | Primary Benchmark: 85% | '
        'Independent Holdout: 82% | Verification: Measured'
    ) in proj_evs
    assert (
        'Metric: Throughput | Baseline: 10 req/s | Primary Benchmark: 40 req/s | '
        'Independent Holdout: 38 req/s | Verification: Estimated'
    ) in proj_evs
    cert_evs = [
        ev['original_content']
        for ent in sections_by_id['certifications']['entries']
        for ev in ent['evidence']
    ]
    assert cert_evs == [
        'Credential: Python Systems Certificate | Organization: Example Academy | Issued / ID: Mar 2026'
    ]


def test_d03_d05_validation_warns_on_table_headers_and_raw_metadata_bullets(pipeline):
    '''D03/D05: Validator warns on standalone table headers and raw metadata bullets.'''
    paths, *_ = pipeline
    plan, catalog, _snapshot, _manifest = _loaded(paths['plan'], paths['candidate'])
    data = _valid_payload(plan, catalog)
    proj_section = next(s for s in data['sections'] if s['section_id'] == 'projects')
    ev_id = proj_section['entries'][0]['bullets'][0]['evidence_ids'][0]
    proj_section['entries'][0]['bullets'].extend([
        {'text': 'Field: Value', 'evidence_ids': [ev_id]},
        {'text': 'Status: In Progress', 'evidence_ids': [ev_id]},
    ])
    report = validate_tailored_resume(
        TailoredResumePayload.model_validate(data),
        plan,
        catalog,
        raise_on_error=False,
    )
    assert report.traceability_verified is True
    codes = {(f.severity, f.code) for f in report.findings}
    assert ('warning', 'table_header_content') in codes
    assert ('warning', 'metadata_only_bullet') in codes


def test_d08_role_specific_projection_annotates_matched_skills_across_four_roles(tmp_path):
    '''D08: Provider projection exposes distinct role-matched skills per entry while preserving planner policy 2.1.1.'''
    from resume_assistant.evidence import build_evidence_catalog
    from resume_assistant.extractor import MasterResumeExtractor
    from resume_assistant.job_models import (
        CitedValue,
        JOB_ANALYSIS_PROMPT_VERSION,
        JobDescriptionAnalysis,
        SkillItem,
    )
    from resume_assistant.matching import CandidateJobMatcher
    from resume_assistant.section_plan import (
        COMPACT_PLANNER_VERSION,
        PLANNER_VERSION,
        build_plan_budgets,
    )
    from resume_assistant.section_planner import SectionPlanner

    doc = Document()
    doc.add_heading('1. Professional Identity', level=1)
    doc.add_paragraph(NAME)
    doc.add_paragraph(f'Email: {CONTACT_EMAIL}')
    doc.add_paragraph('Software and AI Engineer building Python APIs, RAG systems, and workflow automation.')
    doc.add_heading('2. Technical Profile', level=1)
    doc.add_paragraph('Python, FastAPI, Flask, SQLAlchemy, Redis, RAG, BM25, LangGraph, MCP, Workflow Automation, API Integration')
    doc.add_heading('3. Independent Software and AI Projects', level=1)
    for title, desc in [
        ('3.1 Clinical RAG System', 'Built RAG retrieval with BM25, LangGraph, FastAPI, and Python.'),
        ('3.2 Assessment Backend API', 'Engineered Flask, SQLAlchemy, Redis, and Python backend services.'),
        ('3.3 AI Automation Agent', 'Built Workflow Automation and API Integration pipelines with LangGraph, MCP, and Python.'),
    ]:
        p = doc.add_paragraph()
        p.add_run(title).bold = True
        doc.add_paragraph(desc)

    master = tmp_path / 'synth_d08.docx'
    doc.save(master)
    snapshot = MasterResumeExtractor(master).extract()
    catalog = build_evidence_catalog(snapshot)

    role_specs = [
        ('AI Engineer — RAG and AI Agents', ['Python', 'RAG', 'BM25', 'LangGraph', 'MCP']),
        ('Python Backend Engineer', ['Python', 'Flask', 'FastAPI', 'SQLAlchemy', 'Redis']),
        ('Software and AI Engineer', ['Python', 'FastAPI', 'RAG', 'Redis']),
        ('Digital Transformation and AI Automation', ['Python', 'Workflow Automation', 'API Integration', 'LangGraph', 'MCP']),
    ]
    per_role_entry_matches = {}
    for role_title, skills in role_specs:
        analysis = JobDescriptionAnalysis(
            prompt_version=JOB_ANALYSIS_PROMPT_VERSION,
            role_title=CitedValue(value=role_title, quotation=role_title),
            company_name=CitedValue(value='SynthCo', quotation='SynthCo'),
            seniority_level=None, employment_type=None, work_arrangement=None,
            responsibilities=[], preferred_skills=[], uncertain_skills=[],
            education_requirements=[], experience_requirements=[],
            languages=[], certifications=[], ambiguities=[],
            missing_information=['seniority_level', 'employment_type', 'work_arrangement'],
            required_skills=[
                SkillItem(name=s, quotation=s, classification_context=f'Required: {s}')
                for s in skills
            ],
        )
        match = CandidateJobMatcher(catalog).assess(analysis)
        plan = SectionPlanner(
            build_plan_budgets(preset='compact-1page', max_projects=3)
        ).plan(analysis, match, catalog, snapshot)
        assert plan.planning_metadata.planner_version == PLANNER_VERSION
        compact_plan = SectionPlanner(
            build_plan_budgets(preset='compact-1page', max_projects=2)
        ).plan(analysis, match, catalog, snapshot, compact=True)
        assert compact_plan.planning_metadata.planner_version == COMPACT_PLANNER_VERSION
        hydrated = hydrate_plan_evidence(plan, catalog, snapshot)
        bundle = json.loads(hydrated.llm_input_text)
        proj_sec = next(s for s in bundle['ordered_sections'] if s['section_id'] == 'projects')
        per_role_entry_matches[role_title] = {
            e['evidence'][0]['original_content']: set(e.get('matched_skills', ()))
            for e in proj_sec['entries']
        }

    # Verify each role surfaces distinct role-relevant skill bindings on the owning projects.
    assert {'RAG', 'BM25', 'LangGraph'} <= per_role_entry_matches['AI Engineer — RAG and AI Agents']['3.1 Clinical RAG System']
    assert {'Flask', 'SQLAlchemy', 'Redis'} <= per_role_entry_matches['Python Backend Engineer']['3.2 Assessment Backend API']
    assert {'Workflow Automation', 'API Integration', 'MCP'} <= per_role_entry_matches['Digital Transformation and AI Automation']['3.3 AI Automation Agent']
    assert 'Workflow Automation' not in per_role_entry_matches['Python Backend Engineer']['3.2 Assessment Backend API']


def test_review_regressions_headerless_tables_merged_banners_and_verify_labels():
    '''Independent review fixes: no false-positive table headers, merged banners, or Verify: title leaks.'''
    from resume_assistant.models import EvidenceRecord, SourceLocation, TableEvidenceContext
    from resume_assistant.resume_generator import (
        _credential_title_mutated_by_scrub,
        _detect_table_headers,
        _looks_like_table_header_text,
    )

    def _rec(eid, cells, row_index, table_index=1, ev_type=EvidenceType.LANGUAGE):
        return EvidenceRecord(
            evidence_id=eid,
            evidence_type=ev_type,
            original_content='\n'.join(cells),
            section_reference='languages' if ev_type == EvidenceType.LANGUAGE else 'projects',
            source_location=SourceLocation(table_index=table_index, row_index=row_index),
            table_context=TableEvidenceContext(
                table_index=table_index, row_index=row_index,
                column_count=len(cells), cell_texts=list(cells),
            ),
        )

    # Headerless 2-row data tables must NOT have row 0 misclassified as a header.
    headerless = {
        'r0': _rec('r0', ['Arabic Language', 'Native Level'], 0, table_index=10),
        'r1': _rec('r1', ['English Language', 'Fluent Level'], 1, table_index=10),
        'p0': _rec('p0', ['Capstone Project', 'Open Source'], 0, table_index=11, ev_type=EvidenceType.PROJECT),
        'p1': _rec('p1', ['Search Engine', 'Public Repo'], 1, table_index=11, ev_type=EvidenceType.PROJECT),
        # Horizontally merged identical-cell banner row must NOT be treated as a multi-column header.
        'm0': _rec('m0', ['Metric', 'Metric'], 0, table_index=12, ev_type=EvidenceType.PROJECT),
        'm1': _rec('m1', ['Precision@1', '85%'], 1, table_index=12, ev_type=EvidenceType.PROJECT),
    }
    detected, header_ids = _detect_table_headers(headerless)
    assert not detected and not header_ids

    # Normal delimited titles must NOT trigger table_header_content.
    assert _looks_like_table_header_text('AI Engineering Program — Open Source') is False
    assert _looks_like_table_header_text('Deep Learning Course / Online Platform') is False
    assert _looks_like_table_header_text('Field: Value') is True

    # D02: Verify:/Link: labels wrapping domain-shaped titles or dangling Verify: labels must be withheld.
    for text in (
        'Verify: Example.ai Fundamentals',
        'Link: DeepLearning.AI Specialization',
        'Python Certificate | Verify: https://coursera.example.invalid/verify/123',
    ):
        rec = EvidenceRecord(
            evidence_id='d02-label-check',
            evidence_type=EvidenceType.CERTIFICATION,
            original_content=text,
            section_reference='certifications-and-professional-development',
        )
        assert _credential_title_mutated_by_scrub(rec) is True
