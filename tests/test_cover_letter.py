'''Offline tests for evidence-bound cover-letter generation and UI wiring.'''

from __future__ import annotations

import asyncio
import json
import re
import shutil
import stat
from pathlib import Path
from unittest.mock import patch

import pytest
from docx import Document

from resume_assistant import cli as cli_module
from resume_assistant import docx_renderer, pipeline as pipeline_module
from resume_assistant import ui as ui_module
from resume_assistant.cover_letter_generator import (
    CoverLetterGenerationError,
    CoverLetterGenerator,
    validate_cover_letter,
)
from resume_assistant.cover_letter_models import CoverLetterParagraph, CoverLetterPayload
from resume_assistant.filenames import build_cover_letter_stem
from resume_assistant.llm_client import AgentRouterClient, LLMConfig
from resume_assistant.prompts import (
    COVER_LETTER_GENERATION_INSTRUCTIONS,
    RESUME_GENERATION_INSTRUCTIONS,
)
from resume_assistant.resume_generator import hydrate_plan_evidence
from tests.fixtures.jobs import SYNTHETIC_JOB_TEXT as JOB_TEXT, grounded_job_payload
from tests.test_pipeline_and_ui import (
    _fake_pdf_writer,
    _grounded_generation_json_from_input,
)
from tests.test_resume_generation import (
    CONTACT_EMAIL,
    EXCLUDED_MARKER,
    NAME,
    OfflineResponsesTransport,
    _candidate_document,
    _loaded,
)

_WORD_PATTERN = re.compile(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*")


def _words(text: str) -> int:
    return len(_WORD_PATTERN.findall(text))


def _cover_letter_json_from_input(llm_input_text: str) -> str:
    bundle = json.loads(llm_input_text.split('\n\nAPPLICATION_REPAIR_FEEDBACK', 1)[0])
    job = bundle['target_job_context']
    company = job.get('company_name')
    role = job.get('role_title') or 'the role'
    salutation = (
        f'Dear {company} Hiring Team,' if company else 'Dear Hiring Team,'
    )

    evidence: list[tuple[str, str]] = []
    seen: set[str] = set()
    for section in bundle['ordered_sections']:
        candidates = list(section.get('evidence', []))
        for entry in section.get('entries', []):
            candidates.extend(entry.get('evidence', []))
        for item in candidates:
            identifier = item['evidence_id']
            if identifier not in seen:
                seen.add(identifier)
                evidence.append((identifier, item['original_content']))
    if not evidence:
        raise AssertionError('Synthetic bundle did not contain selected evidence.')

    first_id, first_text = evidence[0]
    second_id, second_text = evidence[min(1, len(evidence) - 1)]
    third_id, third_text = evidence[min(2, len(evidence) - 1)]
    body_ids = list(dict.fromkeys([second_id, third_id]))

    opening = (
        f'I am writing to apply for the {role} role at '
        f'{company or "your organization"}. My background includes {first_text}'
    )
    body = f'{second_text} I also bring {third_text}'
    closing = (
        "I would welcome the opportunity to discuss how my experience can "
        "support the team's goals."
    )
    filler = [
        'I am confident that my collaborative approach and delivery focus would be valuable to the team.',
        'I would welcome the chance to discuss how my background aligns with the role.',
        'Thank you for considering my application.',
    ]
    index = 0
    while _words(opening) + _words(body) + _words(closing) < 230:
        body += ' ' + filler[index % len(filler)]
        index += 1

    return json.dumps({
        'salutation': salutation,
        'opening_paragraph': {
            'text': opening,
            'source_evidence_ids': [first_id],
        },
        'body_paragraphs': [{
            'text': body,
            'source_evidence_ids': body_ids,
        }],
        'closing_paragraph': {
            'text': closing,
            'source_evidence_ids': [first_id],
        },
        'sign_off': 'Sincerely,',
    })


class CoverLetterTransport:
    '''Serve JD analysis, resume, and cover-letter responses from one wire.'''

    def __init__(self) -> None:
        self.calls: list[dict] = []

    def __call__(self, url, headers, payload, timeout):
        self.calls.append({'url': url, 'payload': payload, 'timeout': timeout})
        instructions = payload.get('instructions', '')
        if instructions == COVER_LETTER_GENERATION_INSTRUCTIONS:
            body_text = _cover_letter_json_from_input(payload['input'])
        elif instructions == RESUME_GENERATION_INSTRUCTIONS:
            body_text = _grounded_generation_json_from_input(payload['input'])
        else:
            body_text = json.dumps(grounded_job_payload())
        envelope = {
            'status': 'completed',
            'error': None,
            'incomplete_details': None,
            'output': [{
                'type': 'message',
                'role': 'assistant',
                'status': 'completed',
                'content': [{'type': 'output_text', 'text': body_text}],
            }],
        }
        return 200, json.dumps(envelope).encode('utf-8')


@pytest.fixture
def offline_project(tmp_path, monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'responses')
    monkeypatch.setenv('AGENTROUTER_API_KEY', 'sk-synthetic-offline')
    monkeypatch.setenv('AGENTROUTER_BASE_URL', 'https://provider.example.invalid/v1')
    monkeypatch.setenv('AGENTROUTER_MODEL', 'synthetic-generation-model')
    master = tmp_path / 'data' / 'private' / 'Master_Resume.docx'
    master.parent.mkdir(parents=True, exist_ok=True)
    _candidate_document().save(master)
    transport = CoverLetterTransport()
    real_client = AgentRouterClient
    monkeypatch.setattr(
        cli_module,
        'AgentRouterClient',
        lambda config: real_client(config, http_post=transport),
    )
    return transport


@pytest.fixture
def prepared_bundle(tmp_path, monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'responses')
    monkeypatch.setenv('AGENTROUTER_API_KEY', 'sk-synthetic-offline')
    monkeypatch.setenv('AGENTROUTER_BASE_URL', 'https://provider.example.invalid/v1')
    monkeypatch.setenv('AGENTROUTER_MODEL', 'synthetic-generation-model')
    monkeypatch.setattr(cli_module, 'PROJECT_ROOT', tmp_path)
    processed = tmp_path / 'data' / 'private' / 'processed'
    master = tmp_path / 'data' / 'private' / 'Master_Resume.docx'
    master.parent.mkdir(parents=True, exist_ok=True)
    document = _candidate_document()
    document.tables[0].add_row().cells[0].text = 'Location: Copper Valley'
    document.add_paragraph('Completed the assessment in Copper Valley.')
    document.save(master)

    cli_module.run_extract_master(
        master_path=master,
        evidence_output_path=processed / 'candidate_evidence.json',
        snapshot_output_path=processed / 'document_snapshot.json',
    )
    jd_path = tmp_path / 'job.txt'
    jd_path.write_text(JOB_TEXT, encoding='utf-8')
    transport = OfflineResponsesTransport()
    real_client = AgentRouterClient
    monkeypatch.setattr(
        cli_module,
        'AgentRouterClient',
        lambda config: real_client(config, http_post=transport),
    )
    cli_module.run_analyze_job(
        input_path=jd_path, output_path=processed / 'job_analysis.json'
    )
    cli_module.run_match_job(
        analysis_path=processed / 'job_analysis.json',
        candidate_evidence_path=processed / 'candidate_evidence.json',
        output_path=processed / 'job_match.json',
    )
    cli_module.run_plan_sections(
        analysis_path=processed / 'job_analysis.json',
        match_path=processed / 'job_match.json',
        candidate_evidence_path=processed / 'candidate_evidence.json',
        output_path=processed / 'section_plan.json',
    )
    return _loaded(
        processed / 'section_plan.json', processed / 'candidate_evidence.json'
    )


def test_cover_letter_reuses_resume_prepared_run_and_exports_private_artifacts(
    tmp_path, monkeypatch, offline_project
):
    monkeypatch.setenv('GRADIO_ANALYTICS_ENABLED', 'False')
    with patch.object(docx_renderer, 'render_resume_pdf', side_effect=_fake_pdf_writer(1)), \
            patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        resume = pipeline_module.run_resume_pipeline(
            JOB_TEXT,
            preset='compact-1page',
            page_size='A4',
            sleep_fn=lambda _seconds: None,
            project_root=tmp_path,
        )
        calls_after_resume = len(offline_project.calls)
        cover = pipeline_module.run_cover_letter_pipeline(
            JOB_TEXT,
            preset='compact-1page',
            page_size='A4',
            sleep_fn=lambda _seconds: None,
            project_root=tmp_path,
        )

    assert calls_after_resume == 2
    assert len(offline_project.calls) == 3
    assert cover.prepared_cache_reused is True
    assert cover.cache_hit is True
    assert cover.run_dir == resume.run_dir
    assert cover.traceability_verified is True
    assert cover.pdf_page_count == 1
    assert 220 <= cover.word_count <= 320
    assert cover.cover_letter_docx_path.name.endswith('_Cover_Letter.docx')
    assert cover.cover_letter_pdf_path.name.endswith('_Cover_Letter.pdf')
    assert cover.cover_letter_pdf_path.read_bytes().startswith(b'%PDF')
    assert len(Document(cover.cover_letter_docx_path).tables) == 0

    for artifact in (
        cover.cover_letter_json_path,
        cover.cover_letter_docx_path,
        cover.cover_letter_pdf_path,
    ):
        assert artifact.is_file()
        assert stat.S_IMODE(artifact.stat().st_mode) == 0o600
    assert stat.S_IMODE(cover.run_dir.stat().st_mode) == 0o700

    payload = json.dumps([call['payload'] for call in offline_project.calls])
    assert NAME not in payload
    assert CONTACT_EMAIL not in payload
    assert EXCLUDED_MARKER not in cover.cover_letter_json_path.read_text(encoding='utf-8')
    assert EXCLUDED_MARKER not in cover.cover_letter_text
    assert 'Dear ' in cover.cover_letter_text
    assert 'Sincerely,' in cover.cover_letter_text
    assert NAME in cover.cover_letter_text
    assert CONTACT_EMAIL in cover.cover_letter_text
    artifact = json.loads(cover.cover_letter_json_path.read_text())
    selected = set(json.loads(cover.section_plan_path.read_text())['selected_evidence_ids'])
    for paragraph in (artifact['content']['opening_paragraph'], *artifact['content']['body_paragraphs'],
                      artifact['content']['closing_paragraph']):
        assert set(paragraph['source_evidence_ids']) <= selected


def test_standalone_cover_letter_reuses_prepared_analysis_on_second_run(
    tmp_path, offline_project
):
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        first = pipeline_module.run_cover_letter_pipeline(
            JOB_TEXT,
            preset='compact-1page',
            page_size='A4',
            sleep_fn=lambda _seconds: None,
            project_root=tmp_path,
        )
        calls_after_first = len(offline_project.calls)
        second = pipeline_module.run_cover_letter_pipeline(
            JOB_TEXT,
            preset='compact-1page',
            page_size='A4',
            sleep_fn=lambda _seconds: None,
            project_root=tmp_path,
        )

    assert calls_after_first == 2
    assert len(offline_project.calls) == 3
    assert first.prepared_cache_reused is False
    assert second.prepared_cache_reused is True
    assert second.cache_hit is True
    assert second.run_dir == first.run_dir


@pytest.mark.parametrize('change', ['force_extract', 'budget', 'mismatched_plan', 'explicit_policy'])
def test_cover_letter_rebuilds_stale_preparation(tmp_path, offline_project, change):
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        first = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
        options = {}
        if change == 'force_extract':
            options['force_extract'] = True
        elif change == 'explicit_policy':
            options['preset'] = 'compact-1page'
        elif change == 'budget':
            options['max_projects'] = 2
        else:
            cached = json.loads(first.section_plan_path.read_text())
            cached['target_job_context']['company_name'] = 'Different Company'
            first.section_plan_path.write_text(json.dumps(cached))

        second = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path, **options)

    assert not second.prepared_cache_reused and second.run_dir != first.run_dir
    assert len(offline_project.calls) == 4
    assert second.cover_letter_text.startswith(NAME) and 'Dear Acme Corp Hiring Team,' in second.cover_letter_text
    if change == 'budget':
        assert json.loads(second.section_plan_path.read_text())['budgets']['max_projects'] == 2


def test_cover_letter_validation_rejects_privacy_and_grounding_failures(
    prepared_bundle,
):
    plan, catalog, snapshot, manifest = prepared_bundle
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)
    selected = plan.selected_evidence_ids
    company = plan.target_job_context.company_name
    salutation = (
        f'Dear {company} Hiring Team,' if company else 'Dear Hiring Team,'
    )
    payload = CoverLetterPayload(
        salutation=salutation,
        opening_paragraph=CoverLetterParagraph(
            text=f'Contact {CONTACT_EMAIL} or {NAME} about 999 units.',
            source_evidence_ids=[selected[0]],
        ),
        body_paragraphs=[CoverLetterParagraph(
            text='A grounded paragraph with no unsupported numeric claim.',
            source_evidence_ids=[selected[1]],
        )],
        closing_paragraph=CoverLetterParagraph(
            text='I would welcome the opportunity to discuss the role.',
            source_evidence_ids=[selected[0]],
        ),
        sign_off='Sincerely',
    )

    report = validate_cover_letter(
        payload, plan, catalog, hydrated.header, raise_on_error=False
    )
    codes = {finding.code for finding in report.findings}
    assert {
        'contact_pii',
        'candidate_name',
        'ungrounded_metric',
        'sign_off_format',
    } <= codes
    assert report.traceability_verified is False
    assert 'evidence_not_selected' not in codes

    with pytest.raises(CoverLetterGenerationError):
        validate_cover_letter(payload, plan, catalog, hydrated.header)


def test_cover_letter_generator_repairs_once_then_succeeds(prepared_bundle):
    plan, catalog, snapshot, manifest = prepared_bundle
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)
    aliases = [
        alias
        for identifier, alias in hydrated.evidence_alias_by_id.items()
        if identifier in set(plan.selected_evidence_ids)
    ][:2]
    company = plan.target_job_context.company_name
    salutation = (
        f'Dear {company} Hiring Team,' if company else 'Dear Hiring Team,'
    )
    bad = CoverLetterPayload(
        salutation=salutation,
        opening_paragraph=CoverLetterParagraph(
            text=f'Reach me at {CONTACT_EMAIL} with 999 units.',
            source_evidence_ids=[aliases[0]],
        ),
        body_paragraphs=[CoverLetterParagraph(
            text='A grounded paragraph.',
            source_evidence_ids=[aliases[1]],
        )],
        closing_paragraph=CoverLetterParagraph(
            text='I would welcome the opportunity to discuss the role.',
            source_evidence_ids=[aliases[0]],
        ),
        sign_off='Sincerely',
    ).model_dump_json()

    class RepairTransport:
        def __init__(self) -> None:
            self.calls = 0

        def __call__(self, url, headers, payload, timeout):
            self.calls += 1
            body_text = (
                bad
                if self.calls == 1
                else _cover_letter_json_from_input(payload['input'])
            )
            envelope = {
                'status': 'completed',
                'error': None,
                'incomplete_details': None,
                'output': [{
                    'type': 'message',
                    'role': 'assistant',
                    'status': 'completed',
                    'content': [{'type': 'output_text', 'text': body_text}],
                }],
            }
            return 200, json.dumps(envelope).encode('utf-8')

    transport = RepairTransport()
    client = AgentRouterClient(
        LLMConfig('offline-only'), http_post=transport
    )
    artifact = CoverLetterGenerator(client).generate(
        plan, catalog, snapshot, manifest
    )
    assert transport.calls == 2
    assert artifact.validation.traceability_verified is True
    assert artifact.content.sign_off.endswith(',')


@pytest.mark.parametrize(('kind', 'error_code'), [
    ('raw_id', 'unknown_evidence_alias'), ('unknown_alias', 'unknown_evidence_alias'),
    ('skill_alias', 'unknown_evidence_alias'), ('wrong_company', 'salutation_company_mismatch'),
    ('local_address', 'contact_pii'), ('unknown_field', 'extra_forbidden'),
])
def test_repeated_invalid_response_stops_without_echoing_rejected_values(prepared_bundle, kind, error_code):
    plan, catalog, snapshot, manifest = prepared_bundle
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)
    rejected = json.loads(_cover_letter_json_from_input(hydrated.llm_input_text))
    raw_id = plan.selected_evidence_ids[0]
    if kind == 'wrong_company':
        rejected['salutation'] = 'Dear Invented Company Hiring Team,'
    elif kind == 'unknown_field':
        rejected[CONTACT_EMAIL] = NAME
    elif kind == 'local_address':
        rejected['closing_paragraph']['text'] = 'I am based in Copper Valley.'
    else:
        rejected['opening_paragraph']['source_evidence_ids'] = [{
            'raw_id': raw_id, 'unknown_alias': 'E999999', 'skill_alias': 'SK1',
        }[kind]]
    transport = OfflineResponsesTransport()
    transport.response = rejected
    generator = CoverLetterGenerator(AgentRouterClient(LLMConfig('offline-only'), http_post=transport))
    with pytest.raises(CoverLetterGenerationError, match='one repair retry'):
        generator.generate(plan, catalog, snapshot, manifest)

    original, repair = [call['payload']['input'] for call in transport.calls]
    assert repair.startswith(original + '\n\nAPPLICATION_REPAIR_FEEDBACK') and error_code in repair
    for private in (NAME, CONTACT_EMAIL, raw_id, 'Copper Valley', 'Invented Company', 'E999999'):
        assert private not in repair


def test_exhausted_cover_letter_repair_preserves_final_sanitized_details(
    prepared_bundle,
):
    plan, catalog, snapshot, manifest = prepared_bundle
    transport = OfflineResponsesTransport()
    transport.responses = [
        'not valid json',
        {'unexpected_provider_field': 'value'},
    ]
    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)

    with pytest.raises(
        CoverLetterGenerationError, match='one repair retry'
    ) as excinfo:
        CoverLetterGenerator(client).generate(plan, catalog, snapshot, manifest)

    assert len(transport.calls) == 2
    codes = {detail['code'] for detail in excinfo.value.repair_details}
    assert 'extra_forbidden' in codes
    assert 'invalid_json' not in codes


def test_cover_letter_max_repair_attempts_two_recovers_after_distinct_failures(
    prepared_bundle,
):
    plan, catalog, snapshot, manifest = prepared_bundle
    hydrated = hydrate_plan_evidence(plan, catalog, snapshot, manifest)
    valid = _cover_letter_json_from_input(hydrated.llm_input_text)
    transport = OfflineResponsesTransport()
    transport.responses = [
        'not valid json',
        {'unexpected_provider_field': 'value'},
        valid,
    ]
    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)

    artifact = CoverLetterGenerator(
        client, max_repair_attempts=2
    ).generate(plan, catalog, snapshot, manifest)

    assert artifact.validation.traceability_verified is True
    assert len(transport.calls) == 3
    for call in transport.calls[1:]:
        assert 'Make ONLY targeted edits' in call['payload']['input']


def test_letter_withholds_private_job_context_and_greets_generic_team(prepared_bundle):
    plan, catalog, snapshot, manifest = prepared_bundle
    job = plan.target_job_context.model_copy(update={'role_title': CONTACT_EMAIL, 'company_name': NAME})
    transport = CoverLetterTransport()
    letter = CoverLetterGenerator(AgentRouterClient(LLMConfig('offline-only'), http_post=transport)).generate(
        plan.model_copy(update={'target_job_context': job}), catalog, snapshot, manifest,
    )
    call, = transport.calls
    bundle = json.loads(call['payload']['input'])
    assert bundle['target_job_context'] == {'role_title': None, 'company_name': None}
    assert 'technical_skills_evidence' not in bundle
    assert letter.content.salutation == 'Dear Hiring Team,'
    assert letter.header.full_name == NAME


@pytest.mark.skipif(not (shutil.which('soffice') or shutil.which('libreoffice')), reason='LibreOffice not installed')
def test_cover_letter_cli_pdf_only_converts_synthetic_letter(tmp_path, prepared_bundle, monkeypatch, capsys):
    processed = tmp_path / 'data/private/processed'
    transport = CoverLetterTransport()
    monkeypatch.setattr(cli_module, 'AgentRouterClient', lambda cfg: AgentRouterClient(cfg, http_post=transport))
    pdf = processed / 'SyntheticCandidate_Cover_Letter.pdf'
    assert cli_module.main([
        'generate-cover-letter', '--plan', str(processed / 'section_plan.json'),
        '--candidate-evidence', str(processed / 'candidate_evidence.json'),
        '--output-json', str(processed / 'letter.json'), '--output-pdf', str(pdf), '--page-size', 'Letter',
    ]) == 0
    assert len(transport.calls) == 1
    assert pdf.read_bytes().startswith(b'%PDF-') and pipeline_module._count_pdf_pages(pdf) == 1
    broken = bytearray(pdf.read_bytes())
    start = broken.index(b'stream\n') + len(b'stream\n')
    broken[start:start + 2] = b'\0\0'
    with pytest.raises(docx_renderer.PdfRenderError):
        docx_renderer.pdf_page_count(bytes(broken))
    assert stat.S_IMODE(pdf.stat().st_mode) == 0o600
    assert not list(processed.glob('*.docx')) and not list(processed.glob('.*-pdf-*'))
    output = capsys.readouterr().out
    assert 'traceability_verified: true' in output and 'output_pdf: written' in output
    assert all(value not in output for value in (NAME, CONTACT_EMAIL, pdf.stem, str(tmp_path)))


@pytest.mark.parametrize(('name', 'role', 'company', 'expected'), [
    (
        'Jane Doe',
        'Backend Engineer',
        'Acme Corp',
        'JaneDoe_Backend_Engineer_Acme_Corp_Cover_Letter',
    ),
    (None, None, None, 'Candidate_Cover_Letter'),
    ('   ', '../', None, 'Candidate_Cover_Letter'),
])
def test_cover_letter_filename_stem(name, role, company, expected):
    assert build_cover_letter_stem(name, role, company) == expected


def test_cover_letter_filename_is_capped_and_keeps_suffix():
    stem = build_cover_letter_stem(
        'Jane Doe', 'Senior ' + 'Cloud Platform ' * 50, 'Acme Labs'
    )
    assert len(stem) <= 80
    assert stem.endswith('_Cover_Letter')
    assert stem.startswith('JaneDoe_Senior_')


def test_cover_letter_ui_handler_and_click_preserve_text(tmp_path, monkeypatch):
    monkeypatch.setenv('GRADIO_ANALYTICS_ENABLED', 'False')
    monkeypatch.setenv('GRADIO_TEMP_DIR', str(tmp_path / 'downloads'))
    fake_pdf = tmp_path / 'cover.pdf'
    fake_docx = tmp_path / 'cover.docx'
    fake_pdf.write_bytes(b'%PDF-1.4')
    fake_docx.write_bytes(b'PK')

    def _ok_pipeline(**_kwargs):
        return pipeline_module.CoverLetterResult(
            run_dir=tmp_path / 'run',
            master_sha256='a' * 64,
            cache_hit=True,
            prepared_cache_reused=True,
            candidate_evidence_path=tmp_path / 'cand.json',
            job_description_path=tmp_path / 'jd.txt',
            job_analysis_path=tmp_path / 'ja.json',
            job_match_path=tmp_path / 'jm.json',
            section_plan_path=tmp_path / 'sp.json',
            cover_letter_json_path=tmp_path / 'cover.json',
            cover_letter_docx_path=fake_docx,
            cover_letter_pdf_path=fake_pdf,
            pdf_page_count=1,
            word_count=240,
            model='synthetic-generation-model',
            prompt_version='1.0.0',
            traceability_verified=True,
            findings=(),
            cover_letter_text='Dear Hiring Team,\n\nSincerely,\nSynthetic Candidate\n',
            overflow_warning=None,
        )

    kpi, pdf, docx, audit, text = ui_module.generate_cover_letter_handler(
        JOB_TEXT, pipeline_fn=_ok_pipeline
    )
    assert '1 / 1 (A4)' in kpi
    assert 'Passed' in kpi
    for message in (kpi, audit):
        assert 'Human review required' in message and 'final layout' in message
        assert 'do not verify' in message
    assert '240 words' in kpi
    assert '`True`' in audit
    assert text.startswith('Dear Hiring Team,')
    assert pdf == str(fake_pdf) and docx == str(fake_docx)

    app = ui_module.build_app(
        cover_letter_pipeline_fn=_ok_pipeline, project_root=tmp_path
    )
    click = next(
        fn for fn in app.fns.values()
        if fn.fn and fn.fn.__name__ == '_cover_letter_click'
    )
    data = asyncio.run(
        app.process_api(
            click, [JOB_TEXT, 'compact-1page', 'A4', 3, 6, False]
        )
    )['data']
    assert data[0] == kpi
    assert Path(data[1]['path']).name == fake_pdf.name
    assert Path(data[2]['path']).name == fake_docx.name
    assert Path(data[2]['path']).read_bytes() == fake_docx.read_bytes()
    assert all(stat.S_IMODE(Path(file['path']).stat().st_mode) == 0o600 for file in data[1:3])
    assert str(tmp_path) not in audit
    assert data[4] == text


def test_published_compact_preparation_is_not_reused_by_corrected_policy(tmp_path, offline_project):
    from resume_assistant import section_planner
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        with patch.object(section_planner, 'COMPACT_PLANNER_VERSION', '2.1.0'), \
             patch.object(pipeline_module, 'COMPACT_PLANNER_VERSION', '2.1.0'):
            first = pipeline_module.run_cover_letter_pipeline(
                JOB_TEXT, project_root=tmp_path, preset='compact-1page')
        second = pipeline_module.run_cover_letter_pipeline(
            JOB_TEXT, project_root=tmp_path, preset='compact-1page')
        third = pipeline_module.run_cover_letter_pipeline(
            JOB_TEXT, project_root=tmp_path, preset='compact-1page')
    old = json.loads(first.section_plan_path.read_text())
    new = json.loads(second.section_plan_path.read_text())
    assert old['planning_metadata']['planner_version'] == '2.1.0'
    assert new['planning_metadata']['planner_version'] == '2.1.1'
    assert old['budgets'] == new['budgets']
    assert not second.prepared_cache_reused and second.run_dir != first.run_dir
    assert third.prepared_cache_reused and third.run_dir == second.run_dir
    assert len(offline_project.calls) == 5  # New analysis for corrected policy, then same-policy reuse.


def test_real_writer_workflow_and_corrupt_preparation(tmp_path, offline_project):
    resume = ui_module.generate_resume_handler(JOB_TEXT, project_root=tmp_path)
    assert len(offline_project.calls) == 2
    letter = ui_module.generate_cover_letter_handler(JOB_TEXT, project_root=tmp_path)
    assert len(offline_project.calls) == 3
    paths = {}
    for status, pdf_name, docx_name, audit, preview in (resume, letter):
        assert 'Human review required' in status and 'Human review required' in audit
        assert preview and pdf_name and docx_name
        pdf, docx = Path(pdf_name), Path(docx_name)
        assert pdf.stem == docx.stem and pdf.parent == docx.parent
        assert pipeline_module._count_pdf_pages(pdf) > 0
        assert Document(docx).paragraphs
        for path in (pdf, docx):
            assert path.is_relative_to(tmp_path / 'data/private/processed/runs')
            assert stat.S_IMODE(path.stat().st_mode) == 0o600
            paths[path] = path.read_bytes()
    run = Path(resume[1]).parent
    assert Path(letter[1]).parent == run and Path(letter[1]).stem.endswith('_Cover_Letter')
    assert len(paths) == 4
    (run / 'section_plan.json').write_text('{invalid')
    rebuilt = ui_module.generate_cover_letter_handler(JOB_TEXT, project_root=tmp_path)
    assert len(offline_project.calls) == 5
    assert rebuilt[1] and Path(rebuilt[1]).parent != run
    assert all(path.read_bytes() == data for path, data in paths.items())
    for handler in (ui_module.generate_resume_handler, ui_module.generate_cover_letter_handler):
        status, pdf, docx, audit, _ = handler(' ', project_root=tmp_path)
        assert 'Blocked' in status and pdf is None and docx is None
        assert str(tmp_path) not in audit
    assert len(offline_project.calls) == 5


# --- D01 · letter-export-isolation regressions (synthetic only) ---------------

_ATTEMPTS = 'cover-letter-attempts'


def _letter_paths(result):
    return (result.cover_letter_json_path, result.cover_letter_docx_path, result.cover_letter_pdf_path)


def _fingerprint(paths):
    '''Record inode and bytes; os.replace or rewriting changes at least one.'''
    return {path: (path.stat().st_ino, path.read_bytes()) for path in paths}


def _assert_unchanged(recorded):
    for path, (inode, data) in recorded.items():
        assert path.is_file() and not path.is_symlink()
        assert (path.stat().st_ino, path.read_bytes()) == (inode, data)


def _page_width(docx_path):
    return round(Document(docx_path).sections[0].page_width.mm)


def _expected_width(size):
    return round(docx_renderer.PAGE_SIZES[size][0].mm)


def _failing_pdf(*_args, **_kwargs):
    raise docx_renderer.PdfRenderError('synthetic converter failure /private/marker')


def test_d01_repeat_and_paper_change_isolate_each_letter_attempt(tmp_path, offline_project):
    '''D01-R01 / D01-AC1: repeated and paper-size-changed letters keep earlier exports.'''
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        first = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, page_size='A4', project_root=tmp_path)
        recorded = _fingerprint(_letter_paths(first))
        repeat = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, page_size='A4', project_root=tmp_path)
        letter = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, page_size='Letter', project_root=tmp_path)

    # One analysis, three drafts; preparation reused for identical inputs.
    assert len(offline_project.calls) == 4
    assert not first.prepared_cache_reused and repeat.prepared_cache_reused and letter.prepared_cache_reused
    assert first.run_dir == repeat.run_dir == letter.run_dir
    # First export stays directly under run_dir for compatibility.
    assert all(path.parent == first.run_dir for path in _letter_paths(first))
    sets = [_letter_paths(result) for result in (first, repeat, letter)]
    assert len({path for paths in sets for path in paths}) == 9
    for result in (repeat, letter):
        folder = result.cover_letter_json_path.parent
        assert folder.parent == first.run_dir / _ATTEMPTS
        assert all(path.parent == folder for path in _letter_paths(result))
        assert stat.S_IMODE(folder.stat().st_mode) == 0o700
        assert stat.S_IMODE(folder.parent.stat().st_mode) == 0o700
    for paths in sets:
        for path in paths:
            assert stat.S_IMODE(path.stat().st_mode) == 0o600
    _assert_unchanged(recorded)
    assert _page_width(first.cover_letter_docx_path) == _expected_width('A4')
    assert _page_width(letter.cover_letter_docx_path) == _expected_width('Letter')
    assert first.cover_letter_docx_path.name == letter.cover_letter_docx_path.name  # recruiter stem retained


def test_d01_late_conversion_failure_preserves_prior_set_and_discloses_partial(tmp_path, offline_project):
    '''D01-R02 / D01-AC2: a late failure neither mixes files nor serves stale paths.'''
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        first = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, page_size='A4', project_root=tmp_path)
    recorded = _fingerprint(_letter_paths(first))
    run_listing = sorted(path.name for path in first.run_dir.iterdir())

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_failing_pdf):
        with pytest.raises(pipeline_module.PipelineStageError) as caught:
            pipeline_module.run_cover_letter_pipeline(JOB_TEXT, page_size='Letter', project_root=tmp_path)
    assert caught.value.stage == 5 and caught.value.partial_output is True
    _assert_unchanged(recorded)
    # Only the reserved attempt folder is new in run_dir; no Letter DOCX beside the A4 PDF.
    assert sorted(path.name for path in first.run_dir.iterdir()) == sorted([*run_listing, _ATTEMPTS])
    (failed,) = list((first.run_dir / _ATTEMPTS).iterdir())
    partial = sorted(path.name for path in failed.iterdir())
    assert 'cover_letter.json' in partial and any(name.endswith('_Cover_Letter.docx') for name in partial)
    assert not any(name.endswith('.pdf') for name in partial)
    partial_recorded = _fingerprint(list(failed.iterdir()))

    def raising_pipeline(**_kwargs):
        raise caught.value

    status, pdf, docx, audit, text = ui_module.generate_cover_letter_handler(
        JOB_TEXT, pipeline_fn=raising_pipeline)
    assert pdf is None and docx is None and text == ''
    for message in (status, audit):
        assert 'PDF Export Failed' in message
        assert 'Partial files from this attempt' in message and 'not offered for download' in message
        assert str(tmp_path) not in message and '/private/marker' not in message

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        retry = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, page_size='Letter', project_root=tmp_path)
    folder = retry.cover_letter_json_path.parent
    assert folder.parent == first.run_dir / _ATTEMPTS and folder != failed
    assert all(path.parent == folder and path.is_file() for path in _letter_paths(retry))
    assert _page_width(retry.cover_letter_docx_path) == _expected_width('Letter')
    assert retry.cover_letter_pdf_path.read_bytes().startswith(b'%PDF')
    _assert_unchanged(recorded)
    _assert_unchanged(partial_recorded)


def test_d01_partial_first_export_then_retry_uses_new_attempt(tmp_path, offline_project):
    '''D01-R02 / D01-AC2: a partial first export is preserved and the retry is coherent.'''
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_failing_pdf):
        with pytest.raises(pipeline_module.PipelineStageError) as caught:
            pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
    assert caught.value.partial_output is True
    (run_dir,) = list((tmp_path / 'data/private/processed/runs').iterdir())
    partial = [path for path in run_dir.iterdir()
               if path.name == 'cover_letter.json' or path.name.endswith('_Cover_Letter.docx')]
    assert len(partial) == 2
    partial_recorded = _fingerprint(partial)

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        retry = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
    assert retry.prepared_cache_reused and retry.run_dir == run_dir
    assert len(offline_project.calls) == 3
    folder = retry.cover_letter_json_path.parent
    assert folder.parent == run_dir / _ATTEMPTS
    assert {path.parent for path in _letter_paths(retry)} == {folder}
    assert not set(_letter_paths(retry)) & set(partial)
    _assert_unchanged(partial_recorded)


@pytest.mark.parametrize('earlier', [False, True])
def test_d01_failure_before_writing_makes_no_partial_claim(tmp_path, offline_project, monkeypatch, earlier):
    '''D01-R02 / D01-AC2: failure before any letter write is not reported as partial.'''
    recorded = {}
    if earlier:
        with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
            first = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
        recorded = _fingerprint(_letter_paths(first))

    def fail_draft(**_kwargs):
        raise CoverLetterGenerationError(f'synthetic draft failure {CONTACT_EMAIL}')

    monkeypatch.setattr(cli_module, 'run_generate_cover_letter', fail_draft)
    with pytest.raises(pipeline_module.PipelineStageError) as caught:
        pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path, sleep_fn=lambda _s: None)
    assert caught.value.stage == 5 and caught.value.partial_output is False
    _assert_unchanged(recorded)

    def raising_pipeline(**_kwargs):
        raise caught.value

    status, pdf, docx, audit, _ = ui_module.generate_cover_letter_handler(JOB_TEXT, pipeline_fn=raising_pipeline)
    assert pdf is None and docx is None
    assert 'Partial files' not in audit and CONTACT_EMAIL not in audit and CONTACT_EMAIL not in status


def test_d01_concurrent_letter_attempts_receive_unique_destinations(tmp_path, offline_project):
    '''D01-R03 / D01-AC3: overlapping submissions on one root never share files.'''
    from concurrent.futures import ThreadPoolExecutor

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        first = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
        recorded = _fingerprint(_letter_paths(first))
        with ThreadPoolExecutor(3) as pool:
            results = list(pool.map(
                lambda size: pipeline_module.run_cover_letter_pipeline(
                    JOB_TEXT, page_size=size, project_root=tmp_path),
                ['A4', 'Letter', 'Letter']))
    assert len(offline_project.calls) == 5
    folders = {result.cover_letter_json_path.parent for result in results}
    assert len(folders) == 3 and all(folder.parent == first.run_dir / _ATTEMPTS for folder in folders)
    for result, size in zip(results, ['A4', 'Letter', 'Letter']):
        assert {path.parent for path in _letter_paths(result)} == {result.cover_letter_json_path.parent}
        assert _page_width(result.cover_letter_docx_path) == _expected_width(size)
        assert all(stat.S_IMODE(path.stat().st_mode) == 0o600 for path in _letter_paths(result))
        assert json.loads(result.cover_letter_json_path.read_text())['content']['sign_off'] == 'Sincerely,'
    _assert_unchanged(recorded)


@pytest.mark.parametrize('target', [_ATTEMPTS, 'letter_component'])
def test_d01_redirected_letter_destinations_fail_safely(tmp_path, offline_project, target):
    '''D01-R03 / D01-AC3: symlinked attempt folders or components are never followed.'''
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        first = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
    outside = tmp_path / 'outside'
    outside.mkdir()
    outside.chmod(0o750)
    if target == _ATTEMPTS:
        (first.run_dir / _ATTEMPTS).symlink_to(outside, target_is_directory=True)
    else:
        # Replace the earlier export with a redirect; it must count as occupied, not be overwritten.
        moved = outside / 'previous.docx'
        first.cover_letter_docx_path.rename(moved)
        first.cover_letter_docx_path.symlink_to(moved)
        first.cover_letter_json_path.unlink()
        first.cover_letter_pdf_path.unlink()
    before = moved.read_bytes() if target != _ATTEMPTS else None

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        if target == _ATTEMPTS:
            with pytest.raises(pipeline_module.PipelineStageError) as caught:
                pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
            assert caught.value.stage == 5 and caught.value.partial_output is False
            assert list(outside.iterdir()) == []
        else:
            retry = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
            assert retry.cover_letter_docx_path.parent.parent == first.run_dir / _ATTEMPTS
            assert moved.read_bytes() == before and first.cover_letter_docx_path.is_symlink()
            assert sorted(path.name for path in outside.iterdir()) == ['previous.docx']
    assert stat.S_IMODE(outside.stat().st_mode) == 0o750


def test_d01_explicit_cli_destinations_keep_overwrite_semantics(tmp_path, prepared_bundle):
    '''Owner-chosen CLI paths are still replaced in place; no attempt folders are created.'''
    processed = tmp_path / 'data' / 'private' / 'processed'
    transport = CoverLetterTransport()
    real_client = AgentRouterClient
    outputs = dict(output_json_path=processed / 'out' / 'letter.json',
                   output_docx_path=processed / 'out' / 'letter.docx')
    with patch.object(cli_module, 'AgentRouterClient', lambda config: real_client(config, http_post=transport)):
        for size in ('A4', 'Letter'):
            cli_module.run_generate_cover_letter(
                plan_path=processed / 'section_plan.json',
                candidate_evidence_path=processed / 'candidate_evidence.json',
                page_size=size, **outputs)
    assert sorted(path.name for path in (processed / 'out').iterdir()) == ['letter.docx', 'letter.json']
    assert _page_width(outputs['output_docx_path']) == _expected_width('Letter')
    assert not (processed / _ATTEMPTS).exists()


def test_d01_ui_downloads_match_each_attempt_and_survive_later_attempts(tmp_path, offline_project, monkeypatch):
    '''D01-AC1 / D01-AC2 / D01-AC3: UI downloads isolate attempts and clear links on failure.'''
    monkeypatch.setenv('GRADIO_ANALYTICS_ENABLED', 'False')
    monkeypatch.setenv('GRADIO_TEMP_DIR', str(tmp_path / 'downloads'))
    app = ui_module.build_app(project_root=tmp_path)
    click = next(fn for fn in app.fns.values() if fn.fn and fn.fn.__name__ == '_cover_letter_click')
    downloads = []
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        data_a4 = asyncio.run(app.process_api(click, [JOB_TEXT, 'compact-1page', 'A4', 3, 6, False]))['data']
        assert 'Human review required' in data_a4[0]
        downloads.append((Path(data_a4[1]['path']), Path(data_a4[2]['path'])))
    first_dl_bytes = (downloads[0][0].read_bytes(), downloads[0][1].read_bytes())

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_failing_pdf):
        failed = asyncio.run(app.process_api(click, [JOB_TEXT, 'compact-1page', 'Letter', 3, 6, False]))['data']
    assert failed[1] is None and failed[2] is None and failed[4] == ''
    assert 'Partial files from this attempt' in failed[0] and 'Partial files from this attempt' in failed[3]
    assert str(tmp_path) not in failed[3] and '/private/marker' not in failed[3]
    assert (downloads[0][0].read_bytes(), downloads[0][1].read_bytes()) == first_dl_bytes

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        data_letter = asyncio.run(app.process_api(click, [JOB_TEXT, 'compact-1page', 'Letter', 3, 6, False]))['data']
        assert 'Human review required' in data_letter[0]
        downloads.append((Path(data_letter[1]['path']), Path(data_letter[2]['path'])))

    runs = list((tmp_path / 'data/private/processed/runs').iterdir())
    assert len(runs) == 1
    attempts = sorted((runs[0] / _ATTEMPTS).iterdir())
    assert len(attempts) == 2  # failed partial attempt + successful retry attempt
    for (pdf, docx), folder in zip(downloads, (runs[0], attempts[1])):
        assert stat.S_IMODE(pdf.stat().st_mode) == 0o600 and stat.S_IMODE(docx.stat().st_mode) == 0o600
        assert docx.read_bytes() == (folder / docx.name).read_bytes()
        assert pdf.read_bytes() == (folder / pdf.name).read_bytes()
    assert _page_width(downloads[0][1]) == _expected_width('A4')
    assert _page_width(downloads[1][1]) == _expected_width('Letter')


@pytest.mark.parametrize('change', ['job', 'source'])
def test_d01_changed_job_or_source_rebuilds_without_touching_prior_letter(tmp_path, offline_project, change):
    '''D01-R01 / D01-AC1: changing job text or Master source rebuilds preparation cleanly.'''
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        first = pipeline_module.run_cover_letter_pipeline(JOB_TEXT, project_root=tmp_path)
        recorded = _fingerprint(_letter_paths(first))
        next_job = JOB_TEXT
        if change == 'job':
            next_job = JOB_TEXT + '\nAdditional synthetic note for distinct job input.\n'
        else:
            master = tmp_path / 'data' / 'private' / 'Master_Resume.docx'
            doc = _candidate_document()
            doc.add_paragraph('Synthetic additional project detail for source change check.')
            doc.save(master)
        second = pipeline_module.run_cover_letter_pipeline(next_job, project_root=tmp_path)
    assert not second.prepared_cache_reused and second.run_dir != first.run_dir
    assert len(offline_project.calls) == 4
    _assert_unchanged(recorded)


def test_d01_cli_late_pdf_failure_discloses_partial_output_safely(tmp_path, prepared_bundle, monkeypatch, capsys):
    '''D01-R02 / D01-AC2: CLI reports safe partial-output and retry guidance on late PDF failure.'''
    processed = tmp_path / 'data' / 'private' / 'processed'
    transport = CoverLetterTransport()
    monkeypatch.setattr(cli_module, 'AgentRouterClient', lambda cfg: AgentRouterClient(cfg, http_post=transport))
    out_json = processed / 'cli_partial' / 'letter.json'
    out_docx = processed / 'cli_partial' / 'letter.docx'
    out_pdf = processed / 'cli_partial' / 'letter.pdf'

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_failing_pdf):
        code = cli_module.main([
            'generate-cover-letter',
            '--plan', str(processed / 'section_plan.json'),
            '--candidate-evidence', str(processed / 'candidate_evidence.json'),
            '--output-json', str(out_json),
            '--output-docx', str(out_docx),
            '--output-pdf', str(out_pdf),
        ])
    assert code == 2
    output = capsys.readouterr().out
    assert 'partial cover letter outputs' in output and 'retry' in output.lower()
    assert str(tmp_path) not in output and NAME not in output and CONTACT_EMAIL not in output

    assert out_json.is_file() and out_docx.is_file() and not out_pdf.exists()

    # Pre-write PDF-only failure must not make a false partial claim.
    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_failing_pdf):
        code_pdf_only = cli_module.main([
            'generate-cover-letter',
            '--plan', str(processed / 'section_plan.json'),
            '--candidate-evidence', str(processed / 'candidate_evidence.json'),
            '--output-json', str(processed / 'cli_pdf_only' / 'letter.json'),
            '--output-pdf', str(processed / 'cli_pdf_only' / 'letter.pdf'),
        ])
    assert code_pdf_only == 2
    out_only = capsys.readouterr().out
    assert 'partial cover letter outputs' not in out_only
    assert not (processed / 'cli_pdf_only' / 'letter.json').exists()


def test_d01_concurrent_distinct_roots_isolate_cover_letters(tmp_path, monkeypatch):
    '''D01-R03 / D01-AC3: concurrent cover-letter runs on distinct roots remain confined.'''
    from concurrent.futures import ThreadPoolExecutor

    monkeypatch.setenv('LLM_PROVIDER', 'responses')
    monkeypatch.setenv('AGENTROUTER_API_KEY', 'sk-synthetic-offline')
    monkeypatch.setenv('AGENTROUTER_BASE_URL', 'https://provider.example.invalid/v1')
    monkeypatch.setenv('AGENTROUTER_MODEL', 'synthetic-generation-model')
    transport = CoverLetterTransport()
    real_client = AgentRouterClient
    monkeypatch.setattr(cli_module, 'AgentRouterClient', lambda cfg: real_client(cfg, http_post=transport))

    roots = [tmp_path / 'root_a', tmp_path / 'root_b']
    for root in roots:
        master = root / 'data' / 'private' / 'Master_Resume.docx'
        master.parent.mkdir(parents=True, exist_ok=True)
        _candidate_document().save(master)

    with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(
                lambda pair: pipeline_module.run_cover_letter_pipeline(
                    JOB_TEXT, page_size=pair[1], project_root=pair[0]),
                [(roots[0], 'A4'), (roots[1], 'Letter')]))
    for root, size, result in zip(roots, ('A4', 'Letter'), results):
        for path in _letter_paths(result):
            assert path.is_relative_to(root / 'data' / 'private' / 'processed' / 'runs')
            assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert _page_width(result.cover_letter_docx_path) == _expected_width(size)


@pytest.mark.parametrize('scenario', [
    'json_then_docx_fail',
    'pdf_only_then_json_fail',
    'json_docx_then_pdf_oserror',
    'preexisting_prewrite_fail',
])
def test_d01_cli_partial_output_tracks_actual_invocation_writes(
    tmp_path, prepared_bundle, monkeypatch, capsys, scenario
):
    '''D01-R02 / D01-AC2: CLI discloses partial writes per invocation without false positives.'''
    from resume_assistant.private_output import PrivateOutput, PrivateOutputError

    processed = tmp_path / 'data' / 'private' / 'processed'
    transport = CoverLetterTransport()
    monkeypatch.setattr(cli_module, 'AgentRouterClient', lambda cfg: AgentRouterClient(cfg, http_post=transport))

    out_dir = processed / f'cli_{scenario}'
    out_json = out_dir / 'letter.json'
    out_docx = out_dir / 'letter.docx'
    out_pdf = out_dir / 'letter.pdf'

    argv = [
        'generate-cover-letter',
        '--plan', str(processed / 'section_plan.json'),
        '--candidate-evidence', str(processed / 'candidate_evidence.json'),
        '--output-json', str(out_json),
    ]

    if scenario == 'json_then_docx_fail':
        argv.extend(['--output-docx', str(out_docx), '--output-pdf', str(out_pdf)])
        monkeypatch.setattr(
            PrivateOutput,
            'write_bytes',
            lambda self, _payload: (_ for _ in ()).throw(PrivateOutputError('synthetic docx write error')),
        )
        with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
            code = cli_module.main(argv)
        output = capsys.readouterr().out
        assert code == 2
        assert 'partial cover letter outputs (JSON)' in output and 'retry' in output.lower()
        assert out_json.is_file() and not out_docx.exists() and not out_pdf.exists()

    elif scenario == 'pdf_only_then_json_fail':
        argv.extend(['--output-pdf', str(out_pdf)])
        monkeypatch.setattr(
            PrivateOutput,
            'write_json',
            lambda self, _payload, **_kw: (_ for _ in ()).throw(PrivateOutputError('synthetic json write error')),
        )
        with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
            code = cli_module.main(argv)
        output = capsys.readouterr().out
        assert code == 2
        assert 'partial cover letter outputs (PDF)' in output and 'retry' in output.lower()
        assert out_pdf.is_file() and not out_json.exists()

    elif scenario == 'json_docx_then_pdf_oserror':
        argv.extend(['--output-docx', str(out_docx), '--output-pdf', str(out_pdf)])
        def _oserror_pdf(*_args, **_kwargs):
            raise OSError('synthetic disk full /private/marker')
        with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_oserror_pdf):
            code = cli_module.main(argv)
        output = capsys.readouterr().out
        assert code == 3
        assert 'cover letter generation failed: OSError' in output
        assert 'partial cover letter outputs (JSON/DOCX)' in output and 'retry' in output.lower()
        assert '/private/marker' not in output
        assert out_json.is_file() and out_docx.is_file() and not out_pdf.exists()

    else:
        # Negative control: pre-existing files at destinations must not trigger a partial notice
        # when this invocation fails before writing any artifact.
        out_dir.mkdir(parents=True, exist_ok=True)
        out_json.write_bytes(b'{"prior": true}')
        out_docx.write_bytes(b'PRIOR_DOCX')
        out_pdf.write_bytes(b'%PDF-PRIOR')
        recorded = _fingerprint((out_json, out_docx, out_pdf))
        argv.extend(['--output-docx', str(out_docx), '--output-pdf', str(out_pdf)])
        monkeypatch.setattr(
            cli_module,
            'generate_cover_letter',
            lambda *_a, **_kw: (_ for _ in ()).throw(CoverLetterGenerationError('synthetic pre-write failure')),
        )
        with patch.object(docx_renderer, 'render_cover_letter_pdf', side_effect=_fake_pdf_writer(1)):
            code = cli_module.main(argv)
        output = capsys.readouterr().out
        assert code == 2
        assert 'partial cover letter outputs' not in output
        _assert_unchanged(recorded)

    assert str(tmp_path) not in output and NAME not in output and CONTACT_EMAIL not in output


def test_d02_cover_letter_withholds_domain_shaped_title_in_initial_and_repair(prepared_bundle):
    '''D02-R01/R03: Cover-letter initial and repair inputs withhold unsafe course titles and emit safe warnings.'''
    from resume_assistant.models import EvidenceType
    from resume_assistant.section_plan import PlannedResumeEntry, content_sha256

    plan, catalog, snapshot, manifest = prepared_bundle
    template = next(
        rec for rec in catalog.evidence_records
        if rec.evidence_type == EvidenceType.CERTIFICATION
    )
    unsafe = template.model_copy(update={
        'evidence_id': 'd02-letter-unsafe',
        'original_content': 'Example.ai Fundamentals',
        'table_context': None,
    })
    safe = template.model_copy(update={
        'evidence_id': 'd02-letter-safe',
        'original_content': 'Production Python Engineering Certificate (Completed)',
        'table_context': None,
    })
    updated_catalog = catalog.model_copy(update={
        'evidence_records': [*catalog.evidence_records, unsafe, safe],
    })
    cert_section = next(s for s in plan.ordered_sections if s.section_id == 'certifications')
    updated_cert = cert_section.model_copy(update={
        'selected_evidence_ids': [*cert_section.selected_evidence_ids, unsafe.evidence_id, safe.evidence_id],
        'entries': [
            *cert_section.entries,
            PlannedResumeEntry(
                entry_id=unsafe.evidence_id,
                source_section_reference='certifications-and-professional-development',
                identity_evidence_id=unsafe.evidence_id,
                grouping_basis='source_heading',
                selected_evidence_ids=[unsafe.evidence_id],
            ),
            PlannedResumeEntry(
                entry_id=safe.evidence_id,
                source_section_reference='certifications-and-professional-development',
                identity_evidence_id=safe.evidence_id,
                grouping_basis='source_heading',
                selected_evidence_ids=[safe.evidence_id],
            ),
        ],
    })
    prov_template = plan.evidence_provenance[0]
    updated_plan = plan.model_copy(update={
        'selected_evidence_ids': [*plan.selected_evidence_ids, unsafe.evidence_id, safe.evidence_id],
        'ordered_sections': [
            updated_cert if s.section_id == 'certifications' else s
            for s in plan.ordered_sections
        ],
        'evidence_provenance': [
            *plan.evidence_provenance,
            prov_template.model_copy(update={
                'evidence_id': unsafe.evidence_id,
                'content_sha256': content_sha256(unsafe.original_content),
            }),
            prov_template.model_copy(update={
                'evidence_id': safe.evidence_id,
                'content_sha256': content_sha256(safe.original_content),
            }),
        ],
    })

    base_transport = CoverLetterTransport()
    seen_inputs: list[str] = []

    def repair_transport(url, headers, payload, timeout):
        seen_inputs.append(payload['input'])
        status, raw = base_transport(url, headers, payload, timeout)
        if len(seen_inputs) == 1:
            envelope = json.loads(raw.decode('utf-8'))
            body = json.loads(envelope['output'][0]['content'][0]['text'])
            body['salutation'] = 'Hi there,'
            envelope['output'][0]['content'][0]['text'] = json.dumps(body)
            return status, json.dumps(envelope).encode('utf-8')
        return status, raw

    client = AgentRouterClient(LLMConfig('offline-only'), http_post=repair_transport)
    artifact = CoverLetterGenerator(client, max_repair_attempts=1).generate(
        updated_plan, updated_catalog, snapshot, manifest,
    )

    assert len(seen_inputs) == 2
    for sent in seen_inputs:
        assert 'Example.ai' not in sent
        assert 'Fundamentals' not in sent
        assert 'Production Python Engineering Certificate (Completed)' in sent
        assert 'SK1' not in sent  # supplemental resume-only skills stay excluded
        assert 'credential_title_omitted' not in sent
    assert artifact.validation.traceability_verified is True
    warnings = [f for f in artifact.validation.findings if f.code == 'credential_title_omitted']
    assert len(warnings) == 1
    assert warnings[0].severity == 'warning'
    assert 'Example.ai' not in warnings[0].message


def test_d02_cover_letter_fails_closed_with_zero_provider_calls_when_empty(prepared_bundle):
    '''D02-R03: Cover-letter generation makes zero provider calls when all selected evidence is withheld.'''
    from resume_assistant.section_plan import content_sha256

    plan, catalog, snapshot, manifest = prepared_bundle
    cert_section = next(s for s in plan.ordered_sections if s.section_id == 'certifications')
    cert_id = cert_section.selected_evidence_ids[0]
    unsafe_text = 'Example.ai Fundamentals'
    updated_catalog = catalog.model_copy(update={
        'evidence_records': [
            rec.model_copy(update={'original_content': unsafe_text, 'table_context': None})
            if rec.evidence_id == cert_id else rec
            for rec in catalog.evidence_records
        ],
    })
    updated_plan = plan.model_copy(update={
        'selected_evidence_ids': [cert_id],
        'ordered_sections': [cert_section.model_copy(update={
            'selected_evidence_ids': [cert_id],
            'entries': [cert_section.entries[0].model_copy(update={
                'identity_evidence_id': cert_id,
                'selected_evidence_ids': [cert_id],
            })],
        })],
        'prioritized_skills': [],
        'evidence_provenance': [
            prov.model_copy(update={'content_sha256': content_sha256(unsafe_text)})
            if prov.evidence_id == cert_id else prov
            for prov in plan.evidence_provenance
        ],
    })
    transport = CoverLetterTransport()
    client = AgentRouterClient(LLMConfig('offline-only'), http_post=transport)
    with pytest.raises(CoverLetterGenerationError, match='no shareable selected evidence'):
        CoverLetterGenerator(client).generate(updated_plan, updated_catalog, snapshot, manifest)
    assert transport.calls == []
