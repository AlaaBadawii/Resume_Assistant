'''Focused offline tests for unstarted-placement date/status validation and repair.'''

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from docx import Document

from resume_assistant import cli as cli_module, docx_renderer, pipeline as pipeline_module
from resume_assistant.llm_client import AgentRouterClient, LLMConfig
from resume_assistant.prompts import RESUME_GENERATION_INSTRUCTIONS
from resume_assistant.resume_generator import validate_tailored_resume
from tests.fixtures.builders import writer_pdf
from tests.fixtures.jobs import SYNTHETIC_JOB_TEXT as JOB_TEXT, grounded_job_payload
from tests.test_pipeline_and_ui import _candidate_document, _grounded_generation_json_from_input


def _build_master(path: Path, entry_lines: list[str]) -> None:
    doc = _candidate_document()
    target = next(p for p in doc.paragraphs if p.text.startswith('4. Independent Software'))
    for line in entry_lines:
        target.insert_paragraph_before(line)
    doc.save(path)


def _fake_pdf(resume, output_path: Path, *, page_size: str = 'LETTER', docx_path=None, converter_bin=None, template=None):
    docx_renderer._write_atomic_private_bytes(Path(output_path), writer_pdf(1))
    return Path(output_path)


def _find_intern_entry(provider_payload: dict):
    for sec in provider_payload.get('ordered_sections', []):
        for entry in sec.get('entries', []):
            blob = json.dumps(entry).lower()
            if 'northstar' in blob or 'dec 1' in blob or 'intern' in blob:
                return sec['section_id'], entry
    return None, None


def _make_sequence_transport(draft_specs: list[tuple[str | None, str]]):
    '''Return a fake offline transport serving successive (dates, bullet_text) specs for the internship entry.'''
    state = {'resume_calls': 0, 'resume_inputs': []}

    def _transport(url, headers, payload, timeout):
        instructions = payload.get('instructions', '')
        if instructions == RESUME_GENERATION_INSTRUCTIONS:
            state['resume_inputs'].append(payload['input'])
            idx = min(state['resume_calls'], len(draft_specs) - 1)
            state['resume_calls'] += 1
            intern_dates, intern_bullet = draft_specs[idx]

            base_input = payload['input'].split('\n\nAPPLICATION_REPAIR_FEEDBACK', 1)[0]
            provider_payload = json.loads(base_input)
            sec_id, intern_plan_entry = _find_intern_entry(provider_payload)
            assert intern_plan_entry is not None
            intern_entry_id = intern_plan_entry['entry_id']
            intern_ev_ids = intern_plan_entry['selected_evidence_ids']

            base_draft = json.loads(_grounded_generation_json_from_input(payload['input']))
            for sec in base_draft['sections']:
                if sec['section_id'] == sec_id:
                    for entry in sec['entries']:
                        if entry.get('entry_id') == intern_entry_id:
                            entry['title'] = 'AI Engineering Intern'
                            entry['organization'] = 'Northstar AI Labs'
                            entry['dates'] = intern_dates
                            entry['bullets'] = [
                                {
                                    'text': intern_bullet,
                                    'evidence_ids': intern_ev_ids,
                                }
                            ]
                            break
            body_text = json.dumps(base_draft)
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

    return _transport, state


def _run_offline_pipeline(tmp_path: Path, entry_lines: list[str], draft_specs: list[tuple[str | None, str]]):
    (tmp_path / 'data' / 'private' / 'processed').mkdir(parents=True, exist_ok=True)
    master = tmp_path / 'data' / 'private' / 'Master_Resume.docx'
    _build_master(master, entry_lines)
    cfg = LLMConfig(api_key='test-key', base_url='https://example.invalid/v1', model='gpt-test')
    transport, state = _make_sequence_transport(draft_specs)
    client = AgentRouterClient(cfg, http_post=transport)
    with patch.object(cli_module.LLMConfig, 'from_env', return_value=cfg), \
         patch.object(cli_module, 'AgentRouterClient', return_value=client), \
         patch.object(docx_renderer, 'render_resume_pdf', side_effect=_fake_pdf):
        result = pipeline_module.run_resume_pipeline(
            JOB_TEXT,
            master_path=master,
            project_root=tmp_path,
            debug_prompt=True,
        )
    return result, state


SCHEDULED_EVIDENCE_LINES = [
    '3.1. AI Engineering Intern — Northstar AI Labs',
    'Status: Accepted on Dec 1, 2025; scheduled to start Jan 2, 2026 (not yet started).',
    'Accepted on Dec 1, 2025 for the AI Engineering Internship at Northstar AI Labs, '
    'scheduled to start Jan 2, 2026 (not yet started), focusing on Python backend services and SQL pipelines.',
]

NO_SCHEDULED_DATE_EVIDENCE_LINES = [
    '3.1. AI Engineering Intern — Northstar AI Labs',
    'Status: Accepted on Dec 1, 2025. Placement has not yet started.',
    'Accepted on Dec 1, 2025 for the AI Engineering Internship at Northstar AI Labs; '
    'placement has not yet started. Expected to focus on Python backend services and SQL pipelines.',
]

AMBIGUOUS_EVIDENCE_LINES = [
    '3.1. AI Engineering Intern — Northstar AI Labs',
    'Timeline: Jan 2026 - Present',
    'Developing Python backend services and SQL pipelines at Northstar AI Labs.',
]


def test_faithful_draft_with_scheduled_date_and_omitted_date_pass(tmp_path):
    res1, state1 = _run_offline_pipeline(
        tmp_path / 'scheduled',
        SCHEDULED_EVIDENCE_LINES,
        [(
            'Scheduled to start Jan 2, 2026 (Not yet started)',
            'Accepted on Dec 1, 2025 for the AI Engineering Internship at Northstar AI Labs; '
            'scheduled to start Jan 2, 2026 (not yet started), focusing on Python backend services and SQL pipelines.',
        )],
    )
    assert res1.traceability_verified is True
    assert state1['resume_calls'] == 1
    assert res1.resume_pdf_path.is_file()

    res2, state2 = _run_offline_pipeline(
        tmp_path / 'omitted',
        SCHEDULED_EVIDENCE_LINES,
        [(
            None,
            'Incoming AI Engineering Intern at Northstar AI Labs (not yet started), '
            'focusing on Python backend services and SQL pipelines.',
        )],
    )
    assert res2.traceability_verified is True
    assert state2['resume_calls'] == 1
    assert res2.resume_pdf_path.is_file()


@pytest.mark.parametrize(
    ('bad_dates', 'bad_bullet', 'expected_codes'),
    [
        (
            'Starting Dec 1, 2025',
            'AI Engineering Intern starting Dec 1, 2025 at Northstar AI Labs, '
            'focusing on Python backend services and SQL pipelines.',
            {'unstarted_placement_acceptance_as_start'},
        ),
        (
            'Dec 1, 2025 - Present',
            'Starting Dec 1, 2025, developing Python backend services and SQL pipelines at Northstar AI Labs.',
            {'unstarted_placement_acceptance_as_start', 'unstarted_placement_active_or_completed'},
        ),
    ],
)
def test_reproduced_bad_drafts_rejected_and_no_resume_exported_when_repair_fails(
    tmp_path, bad_dates, bad_bullet, expected_codes
):
    with pytest.raises(pipeline_module.PipelineStageError):
        _run_offline_pipeline(
            tmp_path,
            SCHEDULED_EVIDENCE_LINES,
            [(bad_dates, bad_bullet), (bad_dates, bad_bullet)],
        )

    debug_files = list(tmp_path.rglob('*_llm_debug.json'))
    assert len(debug_files) == 1
    debug_data = json.loads(debug_files[0].read_text(encoding='utf-8'))
    assert debug_data['attempt_count'] == 3
    attempt0_findings = debug_data['attempts'][0].get('validation_findings') or []
    attempt0_codes = {f['code'] for f in attempt0_findings}
    attempt0_locations = {f['location'] for f in attempt0_findings}
    assert expected_codes.issubset(attempt0_codes)
    assert any(loc.endswith('.dates') for loc in attempt0_locations)
    assert any('.bullets[' in loc for loc in attempt0_locations)
    assert 'APPLICATION_REPAIR_FEEDBACK' in debug_data['attempts'][1]['input_text']

    # Verify NO final resume artifact (JSON, DOCX, or PDF) was exported on failed repair.
    run_dir = debug_files[0].parent
    assert not (run_dir / 'tailored_resume.json').exists()
    assert list(run_dir.glob('*.docx')) == []
    assert list(run_dir.glob('*.pdf')) == []


def test_bad_draft_repaired_on_retry_succeeds(tmp_path):
    res, state = _run_offline_pipeline(
        tmp_path,
        SCHEDULED_EVIDENCE_LINES,
        [
            (
                'Starting Dec 1, 2025',
                'AI Engineering Intern starting Dec 1, 2025 at Northstar AI Labs, '
                'focusing on Python backend services and SQL pipelines.',
            ),
            (
                'Scheduled to start Jan 2, 2026 (Not yet started)',
                'Accepted on Dec 1, 2025 for the AI Engineering Internship at Northstar AI Labs; '
                'scheduled to start Jan 2, 2026 (not yet started), focusing on Python backend services and SQL pipelines.',
            ),
        ],
    )
    assert state['resume_calls'] == 2
    assert 'APPLICATION_REPAIR_FEEDBACK' in state['resume_inputs'][1]
    assert 'unstarted_placement_acceptance_as_start' in state['resume_inputs'][1]
    assert res.traceability_verified is True
    assert res.resume_pdf_path.is_file()
    assert res.resume_docx_path.is_file()
    docx_text = '\n'.join(p.text for p in Document(str(res.resume_docx_path)).paragraphs)
    assert 'Scheduled to start Jan 2, 2026' in docx_text
    assert 'Starting Dec 1, 2025' not in docx_text


def test_original_evidence_shape_no_scheduled_date(tmp_path):
    # 1. Faithful incoming wording and omitted dates both pass.
    res_incoming, _ = _run_offline_pipeline(
        tmp_path / 'incoming',
        NO_SCHEDULED_DATE_EVIDENCE_LINES,
        [(
            'Incoming (Not yet started)',
            'Accepted on Dec 1, 2025 for the incoming AI Engineering Internship at Northstar AI Labs '
            '(has not yet started), expected to focus on Python backend services and SQL pipelines.',
        )],
    )
    assert res_incoming.traceability_verified is True

    res_omitted, _ = _run_offline_pipeline(
        tmp_path / 'omitted',
        NO_SCHEDULED_DATE_EVIDENCE_LINES,
        [(
            None,
            'Accepted on Dec 1, 2025 for the incoming AI Engineering Internship at Northstar AI Labs '
            '(has not yet started), expected to focus on Python backend services and SQL pipelines.',
        )],
    )
    assert res_omitted.traceability_verified is True

    # 2. Inventing a start date when none is supported is rejected.
    with pytest.raises(pipeline_module.PipelineStageError):
        _run_offline_pipeline(
            tmp_path / 'invented_start',
            NO_SCHEDULED_DATE_EVIDENCE_LINES,
            [(
                'Scheduled to start Jan 2, 2026',
                'Scheduled to start Jan 2, 2026 at Northstar AI Labs, focusing on Python backend services.',
            )] * 2,
        )
    invented_debug = json.loads(
        next((tmp_path / 'invented_start').rglob('*_llm_debug.json')).read_text(encoding='utf-8')
    )
    invented_codes = {f['code'] for f in (invented_debug['attempts'][0].get('validation_findings') or [])}
    assert 'unstarted_placement_unsupported_start_date' in invented_codes

    # 3. Turning the acceptance date into a start date is rejected.
    with pytest.raises(pipeline_module.PipelineStageError):
        _run_offline_pipeline(
            tmp_path / 'acceptance_as_start',
            NO_SCHEDULED_DATE_EVIDENCE_LINES,
            [(
                'Starting Dec 1, 2025',
                'Starting Dec 1, 2025 at Northstar AI Labs, focusing on Python backend services.',
            )] * 2,
        )
    acc_debug = json.loads(
        next((tmp_path / 'acceptance_as_start').rglob('*_llm_debug.json')).read_text(encoding='utf-8')
    )
    acc_codes = {f['code'] for f in (acc_debug['attempts'][0].get('validation_findings') or [])}
    assert 'unstarted_placement_acceptance_as_start' in acc_codes

    # 4. Active/completed work claim without dates is rejected.
    with pytest.raises(pipeline_module.PipelineStageError):
        _run_offline_pipeline(
            tmp_path / 'active_claim',
            NO_SCHEDULED_DATE_EVIDENCE_LINES,
            [(
                None,
                'Built and deployed Python backend services and SQL pipelines at Northstar AI Labs.',
            )] * 2,
        )
    active_debug = json.loads(
        next((tmp_path / 'active_claim').rglob('*_llm_debug.json')).read_text(encoding='utf-8')
    )
    active_codes = {f['code'] for f in (active_debug['attempts'][0].get('validation_findings') or [])}
    assert 'unstarted_placement_active_or_completed' in active_codes


def test_ambiguous_evidence_does_not_trigger_unstarted_rule(tmp_path):
    res, state = _run_offline_pipeline(
        tmp_path,
        AMBIGUOUS_EVIDENCE_LINES,
        [(
            'Jan 2026 - Present',
            'Developing Python backend services and SQL pipelines at Northstar AI Labs.',
        )],
    )
    assert res.traceability_verified is True
    assert state['resume_calls'] == 1
    assert not any(code.startswith('unstarted_placement_') for _, code, _ in res.findings)
