'''Offline regressions for headless Writer startup and private PDF publication.'''

import stat
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
from tests.fixtures.builders import writer_pdf

from resume_assistant import docx_renderer


def test_first_export_owns_its_writer_profile(tmp_path, monkeypatch):
    # Model two Writer processes racing to start on the default profile: the
    # contender exits 1 without converting. A second click would mask the bug.
    source = tmp_path / 'with spaces' / 'JaneDoe_AI_Engineer.docx'
    source.parent.mkdir()
    source.write_bytes(b'synthetic DOCX')
    profiles = []

    def cold_writer(command, **kwargs):
        option = next((arg for arg in command if arg.startswith('-env:UserInstallation=')), None)
        if option is None:
            return subprocess.CompletedProcess(command, 1)
        uri = urlsplit(option.split('=', 1)[1])
        profile = Path(unquote(uri.path))
        assert uri.scheme == 'file' and not uri.netloc and ' ' not in option
        assert profile.parent.parent == source.parent
        assert stat.S_IMODE(profile.parent.stat().st_mode) == 0o700
        profiles.append(profile)
        outdir = Path(command[command.index('--outdir') + 1])
        (outdir / source.with_suffix('.pdf').name).write_bytes(writer_pdf())
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, 'run', cold_writer)
    for _ in range(2):  # sequential exports, e.g. a compact-tier re-render
        pdf = docx_renderer.render_resume_pdf(None, source.with_suffix('.pdf'), docx_path=source,
                                              converter_bin='offline-writer')
        assert stat.S_IMODE(pdf.stat().st_mode) == 0o600
    assert len(profiles) == len(set(profiles)) == 2
    assert all(not path.parent.exists() for path in profiles)


@pytest.mark.parametrize('failure', ['timeout', 'exit', 'missing', 'invalid-pdf'])
def test_pdf_failure_preserves_previous_output_without_replaying(tmp_path, monkeypatch, failure):
    source = tmp_path / 'source.docx'
    source.write_bytes(b'synthetic DOCX')
    target = tmp_path / 'resume.pdf'
    target.write_bytes(b'previous')
    calls = []

    def broken_writer(command, **kwargs):
        calls.append(command)
        if failure == 'timeout':
            raise subprocess.TimeoutExpired(command, timeout=60, stderr=b'synthetic-private-marker')
        if failure == 'invalid-pdf':
            outdir = Path(command[command.index('--outdir') + 1])
            (outdir / 'source.pdf').write_bytes(b'synthetic-private-marker')
        return subprocess.CompletedProcess(command, int(failure == 'exit'), stderr=b'synthetic-private-marker')

    monkeypatch.setattr(subprocess, 'run', broken_writer)
    with pytest.raises(docx_renderer.PdfRenderError, match='LibreOffice') as caught:
        docx_renderer.render_resume_pdf(None, target, docx_path=source, converter_bin='offline-writer')
    assert 'synthetic-private-marker' not in str(caught.value)
    assert len(calls) == 1
    assert target.read_bytes() == b'previous'
    assert not list(tmp_path.glob('.resume-pdf-*'))


def test_pdf_structure_and_indeterminate_counts(tmp_path):
    from resume_assistant.pipeline import _count_pdf_pages

    good = writer_pdf(2)
    path = tmp_path / 'test.pdf'
    path.write_bytes(good)
    assert _count_pdf_pages(path) == 2
    for bad in [b'', b'%PDF-1.6\n/Type/Page\n%%EOF', writer_pdf(0), good[:-8],
                good.replace(b'/Count 2', b'/Count 1'), good.replace(b'/Parent 2', b'/Parent 3'),
                good.replace(b'/Length 4', b'/Length 9'), good.replace(b'/Page/', b'/Fake/'), good.replace(b'5 0 R', b'4 0 R')]:
        path.write_bytes(bad)
        with pytest.raises(docx_renderer.PdfRenderError):
            _count_pdf_pages(path)


def _sample_artifact(*, long_bullets: int = 2, extra_entries: int = 0):
    from resume_assistant.generation_models import (
        DeterministicHeader,
        GroundingValidationReport,
        TailoredResumeArtifact,
        TailoredResumePayload,
    )
    from resume_assistant.prompts import RESUME_GENERATION_PROMPT_VERSION

    header = DeterministicHeader(
        full_name='Ada Lovelace',
        contact_lines=[
            'Cairo, Egypt',
            'ada@example.invalid',
            'https://github.com/example-ada',
            'https://linkedin.com/in/example-ada',
            'https://ada.example.invalid/portfolio',
        ],
    )
    proj_bullets = [
        {
            'text': f'Built deterministic retrieval stage {idx} with measurable precision gains and automated validation checks across test suites.',
            'evidence_ids': ['ev1'],
        }
        for idx in range(1, long_bullets + 1)
    ]
    project_entries = [
        {
            'entry_id': 'p1',
            'title': 'Clinical RAG Q&A System',
            'organization': 'Open Research',
            'dates': 'Aug 2026',
            'location': None,
            'tech_stack': None,
            'meta': None,
            'bullets': proj_bullets,
        },
        *[
            {
                'entry_id': f'p{idx}',
                'title': f'Distributed Pipeline Service {idx}',
                'organization': 'Synth Lab',
                'dates': 'Jan 2026 - Jun 2026',
                'location': 'Remote',
                'tech_stack': None,
                'meta': None,
                'bullets': [
                    {
                        'text': f'Engineered modular backend service {idx} with transactional integrity, caching, and automated regression checks.',
                        'evidence_ids': ['ev1'],
                    },
                    {
                        'text': f'Reduced tail latency by 40% across benchmark suites for component {idx}.',
                        'evidence_ids': ['ev1'],
                    },
                ],
            }
            for idx in range(2, 2 + extra_entries)
        ],
    ]
    payload = TailoredResumePayload.model_validate({
        'headline_title': 'Software & AI Engineer',
        'tagline': 'Generative AI, RAG & Python Backend',
        'summary_sentences': [
            {
                'text': 'Software and AI Engineer specializing in Python APIs, retrieval pipelines, and reliable automation.',
                'evidence_ids': ['ev1'],
            },
        ],
        'skill_groups': [
            {
                'group_name': 'Backend & AI',
                'skills': [
                    {'skill_text': 'Python', 'evidence_ids': ['ev1']},
                    {'skill_text': 'FastAPI', 'evidence_ids': ['ev1']},
                    {'skill_text': 'RAG', 'evidence_ids': ['ev1']},
                ],
            },
        ],
        'sections': [
            {
                'section_id': 'projects',
                'heading_text': 'Projects',
                'entries': project_entries,
            },
            {
                'section_id': 'education',
                'heading_text': 'Education',
                'entries': [
                    {
                        'entry_id': 'edu1',
                        'title': 'B.S. in Computer Science',
                        'organization': 'Example University',
                        'dates': 'Oct 2019 - Jul 2023',
                        'location': None,
                        'tech_stack': None,
                        'meta': None,
                        'bullets': [
                            {'text': 'Focused on software engineering and information systems.', 'evidence_ids': ['ev1']},
                        ],
                    },
                ],
            },
        ],
    })
    return TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-model',
        header=header,
        content=payload,
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )


def test_d07_docx_and_pdf_preserve_clickable_hyperlinks_across_a4_and_letter(tmp_path):
    '''D07: Both DOCX and LibreOffice-exported PDF retain active clickable link annotations.'''
    artifact = _sample_artifact()
    expected_urls = [
        'https://github.com/example-ada',
        'https://linkedin.com/in/example-ada',
        'https://ada.example.invalid/portfolio',
    ]
    for page_size in ('A4', 'Letter'):
        doc = docx_renderer.build_document(artifact, page_size=page_size)
        contact_links = [
            h.url
            for p in doc.paragraphs
            if p.style.name == 'Resume Contact'
            for h in p.hyperlinks
        ]
        assert contact_links == expected_urls
        pdf_path = tmp_path / f'resume_{page_size}.pdf'
        docx_renderer.render_resume_pdf(artifact, pdf_path, page_size=page_size)
        raw = pdf_path.read_bytes()
        assert docx_renderer.pdf_page_count(raw) == 1
        pdf_uris = docx_renderer.extract_pdf_link_uris(raw)
        assert set(pdf_uris) == set(expected_urls) and len(pdf_uris) == len(expected_urls)
        ratios = docx_renderer.pdf_page_fill_ratios(raw)
        assert len(ratios) == 1 and 0.15 < ratios[0] <= 1.0


def test_d07_rejects_unsafe_hyperlink_schemes():
    '''D07: URL safety rejects javascript:, file:, and data: links.'''
    from docx import Document

    doc = Document()
    para = doc.add_paragraph()
    for bad_url in ('javascript:alert(1)', 'file:///etc/passwd', 'data:text/html,hi'):
        with pytest.raises(docx_renderer.DocxRenderError, match='URL scheme'):
            docx_renderer.add_hyperlink(para, bad_url, 'click')


def test_d06_entry_continuity_keeps_short_entries_atomic_and_allows_long_entries_to_flow():
    '''D06: Short logical entries stay kept together; long entries keep heading + first two bullets and then flow.'''
    short_doc = docx_renderer.build_document(_sample_artifact(long_bullets=2), page_size='A4')
    short_bullets = [p for p in short_doc.paragraphs if p.style.name == 'List Bullet']
    # First 2 bullets belong to short project entry: bullet[0] keeps with bullet[1], bullet[1] releases.
    assert short_bullets[0].paragraph_format.keep_with_next is True
    assert short_bullets[1].paragraph_format.keep_with_next is False
    assert short_bullets[0].paragraph_format.widow_control is True
    assert short_doc.styles['Resume Section Heading'].paragraph_format.keep_with_next is True
    assert short_doc.styles['Resume Section Heading'].paragraph_format.keep_together is True

    long_doc = docx_renderer.build_document(_sample_artifact(long_bullets=6), page_size='A4')
    long_bullets = [p for p in long_doc.paragraphs if p.style.name == 'List Bullet'][:6]
    # Long entry (6 bullets): keeps header + bullet[0] + bullet[1] together, then allows flow.
    assert long_bullets[0].paragraph_format.keep_with_next is True
    assert long_bullets[1].paragraph_format.keep_with_next is False
    assert long_bullets[2].paragraph_format.keep_with_next is False


def test_d09_native_font_resolution_avoids_dejavu_substitution(tmp_path):
    '''D09: Renderer resolves an installed humanist sans-serif font rather than falling back to wide DejaVu Sans.'''
    resolved = docx_renderer.resolve_render_font()
    assert resolved.casefold() in {'calibri', 'lato', 'liberation sans', 'carlito', 'arial'}
    artifact = _sample_artifact(long_bullets=2, extra_entries=6)
    pdf_path = tmp_path / 'multipage.pdf'
    docx_renderer.render_resume_pdf(artifact, pdf_path, page_size='A4')
    raw = pdf_path.read_bytes()
    pages = docx_renderer.pdf_page_count(raw)
    ratios = docx_renderer.pdf_page_fill_ratios(raw)
    assert pages >= 1 and len(ratios) == pages
    assert b'DejaVuSans' not in raw


def test_d10_classic_template_renders_left_aligned_layout_and_preserves_executive_fallback(tmp_path):
    '''D10: Classic template produces Enhancv-Classic-inspired layout with active PDF links across A4/Letter.'''
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from resume_assistant.cover_letter_models import CoverLetterArtifact, CoverLetterPayload
    from resume_assistant.generation_models import (
        DeterministicHeader,
        GroundingValidationReport,
        TailoredResumeArtifact,
        TailoredResumePayload,
    )
    from resume_assistant.prompts import COVER_LETTER_PROMPT_VERSION, RESUME_GENERATION_PROMPT_VERSION

    base = _sample_artifact(long_bullets=2)
    payload_data = base.content.model_dump(mode='python')
    payload_data['sections'].insert(0, {
        'section_id': 'professional-experience',
        'heading_text': 'Experience',
        'entries': [{
            'entry_id': 'exp1',
            'title': 'Software Engineering Trainee — Backend Specialization',
            'organization': 'Synth Academy',
            'dates': 'Aug 2023 - Sep 2024',
            'location': 'Remote',
            'tech_stack': None,
            'meta': None,
            'bullets': [{
                'text': 'Developed Python backend APIs with SQLAlchemy, caching, and automated test suites.',
                'evidence_ids': ['ev1'],
            }],
        }],
    })
    payload_data['sections'].extend([
        {
            'section_id': 'certifications',
            'heading_text': 'Certifications & Training',
            'entries': [{
                'entry_id': 'cert1',
                'title': 'RAG and Agentic AI Professional Certificate (In Progress)',
                'organization': 'Synth Institute',
                'dates': '9 of 10 courses completed',
                'location': None,
                'tech_stack': None,
                'meta': None,
                'bullets': [],
            }],
        },
        {
            'section_id': 'languages',
            'heading_text': 'Languages',
            'entries': [
                {'entry_id': 'l1', 'title': 'Arabic (Native)', 'organization': None, 'dates': None, 'location': None, 'tech_stack': None, 'meta': None, 'bullets': []},
                {'entry_id': 'l2', 'title': 'English (Intermediate B1+)', 'organization': None, 'dates': None, 'location': None, 'tech_stack': None, 'meta': None, 'bullets': []},
            ],
        },
    ])
    artifact = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-model',
        header=base.header,
        content=TailoredResumePayload.model_validate(payload_data),
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )

    # Classic template checks
    doc = docx_renderer.build_document(artifact, page_size='A4', template='classic')
    assert len(doc.tables) == 0
    assert doc.styles['Resume Name'].paragraph_format.alignment == WD_ALIGN_PARAGRAPH.LEFT
    assert doc.styles['Resume Contact'].paragraph_format.alignment == WD_ALIGN_PARAGRAPH.LEFT
    assert doc.styles['Resume Name'].font.name.casefold() in {'lato', 'calibri', 'liberation sans', 'carlito', 'arial'}

    for page_size in ('A4', 'Letter'):
        pdf_path = tmp_path / f'classic_{page_size}.pdf'
        docx_renderer.render_resume_pdf(artifact, pdf_path, page_size=page_size, template='classic')
        raw = pdf_path.read_bytes()
        assert docx_renderer.pdf_page_count(raw) == 1
        assert b'DejaVuSans' not in raw
        uris = set(docx_renderer.extract_pdf_link_uris(raw))
        assert {
            'https://github.com/example-ada',
            'https://linkedin.com/in/example-ada',
            'https://ada.example.invalid/portfolio',
            'mailto:ada@example.invalid',
        } <= uris

    # Compact tiers 1 & 2 switch skills to inline mode cleanly without error.
    for tier in (1, 2):
        doc_t = docx_renderer.build_document(artifact, page_size='A4', compact_tier=tier, template='classic')
        assert any(p.text.startswith('Backend & AI: ') for p in doc_t.paragraphs)

    # Executive fallback stays centered and untouched.
    exec_doc = docx_renderer.build_document(artifact, page_size='A4', template='executive')
    assert exec_doc.styles['Resume Name'].paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER

    # Invalid template fails closed.
    with pytest.raises(docx_renderer.DocxRenderError, match='Unsupported template'):
        docx_renderer.build_document(artifact, template='unknown-style')

    # Classic cover letter renders matching left-aligned branding and active PDF links.
    letter = CoverLetterArtifact(
        prompt_version=COVER_LETTER_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-model',
        header=base.header,
        content=CoverLetterPayload.model_validate({
            'salutation': 'Dear SynthCo Hiring Team,',
            'opening_paragraph': {'text': 'I am applying for the Software and AI Engineer role.', 'source_evidence_ids': ['ev1']},
            'body_paragraphs': [{'text': 'I built modular Python APIs and deterministic retrieval systems.', 'source_evidence_ids': ['ev1']}],
            'closing_paragraph': {'text': 'Thank you for your consideration.', 'source_evidence_ids': ['ev1']},
            'sign_off': 'Sincerely,',
        }),
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )
    cl_pdf = tmp_path / 'classic_letter.pdf'
    docx_renderer.render_cover_letter_pdf(letter, cl_pdf, page_size='A4', template='classic')
    cl_raw = cl_pdf.read_bytes()
    assert docx_renderer.pdf_page_count(cl_raw) == 1
    assert b'DejaVuSans' not in cl_raw
    assert 'https://github.com/example-ada' in docx_renderer.extract_pdf_link_uris(cl_raw)


def test_review_regressions_classic_location_without_org_and_escaped_pdf_uris():
    '''Independent review fixes: preserve location without org in classic, handle escaped parens in PDF URIs, reject empty schemes.'''
    from docx import Document
    from resume_assistant.generation_models import (
        GroundingValidationReport,
        TailoredResumeArtifact,
        TailoredResumePayload,
    )
    from resume_assistant.prompts import RESUME_GENERATION_PROMPT_VERSION

    base = _sample_artifact(long_bullets=1)
    data = base.content.model_dump(mode='python')
    data['sections'] = [{
        'section_id': 'professional-experience',
        'heading_text': 'Experience',
        'entries': [{
            'entry_id': 'exp-no-org',
            'title': 'Independent Backend Consultant',
            'organization': None,
            'dates': 'Jan 2025 - Dec 2025',
            'location': 'Cairo, Egypt (Remote)',
            'tech_stack': None,
            'meta': None,
            'bullets': [{'text': 'Delivered reliable Python APIs for analytics workflows.', 'evidence_ids': ['ev1']}],
        }],
    }]
    art = TailoredResumeArtifact(
        prompt_version=RESUME_GENERATION_PROMPT_VERSION,
        plan_schema_version='2.0.0',
        model='synthetic-model',
        header=base.header,
        content=TailoredResumePayload.model_validate(data),
        validation=GroundingValidationReport(traceability_verified=True, findings=[]),
    )
    doc = docx_renderer.build_document(art, page_size='A4', template='classic')
    full_text = '\n'.join(p.text for p in doc.paragraphs)
    assert 'Cairo, Egypt (Remote)' in full_text
    assert 'Jan 2025 - Dec 2025' in full_text

    # Escaped parentheses inside PDF /URI literal strings must not truncate.
    sample_pdf = b'/Type /Annot /Subtype /Link /A << /S /URI /URI (https://example.invalid/wiki/Python_\\(lang\\)) >>'
    assert docx_renderer.extract_pdf_link_uris(sample_pdf) == [
        'https://example.invalid/wiki/Python_(lang)'
    ]

    # Empty scheme targets and whitespace/control characters must be rejected.
    empty_doc = Document()
    para = empty_doc.add_paragraph()
    for bad in ('https://', 'http:///', 'mailto:', 'https://example.invalid/a b', 'https://example.invalid/\n'):
        with pytest.raises(docx_renderer.DocxRenderError, match='URL scheme'):
            docx_renderer.add_hyperlink(para, bad, 'bad')
