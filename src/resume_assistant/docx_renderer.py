'''ATS-safe single-column DOCX rendering for a tailored resume artifact.

Styling mirrors ``src/build_template.py``: Calibri, named paragraph styles,
``#1F3B57`` section headings with a bottom rule, no tables, no images, and no
Word header/footer content. Rendering returns bytes; the CLI writes them
through the pinned private-output boundary with mode 0600.
'''

import functools
import io
import os
import re
import zlib
import secrets
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Tuple

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Length, Mm, Pt, RGBColor

from resume_assistant.cover_letter_models import CoverLetterArtifact
from resume_assistant.generation_models import GeneratedEntry, TailoredResumeArtifact

TailoredResume = TailoredResumeArtifact

TEMPLATE_EXECUTIVE = 'executive'
TEMPLATE_CLASSIC = 'classic'
DEFAULT_TEMPLATE = TEMPLATE_EXECUTIVE
SUPPORTED_TEMPLATES = (TEMPLATE_EXECUTIVE, TEMPLATE_CLASSIC)

FONT = 'Calibri'
_CLASSIC_FONT_PREFERRED = 'Lato'
_FALLBACK_FONT_CANDIDATES = ('Calibri', 'Lato', 'Liberation Sans', 'Carlito', 'Arial')
_CLASSIC_FONT_CANDIDATES = ('Lato', 'Calibri', 'Liberation Sans', 'Carlito', 'Arial')
_SAFE_LINK_SCHEMES = ('https://', 'http://', 'mailto:')
_EMAIL_CONTACT_PATTERN = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
BODY_SIZE = Pt(9)
HEADING_COLOR = RGBColor(0x1F, 0x3B, 0x57)

_CLASSIC_INK = RGBColor(0x11, 0x18, 0x27)
_CLASSIC_BODY = RGBColor(0x3E, 0x3E, 0x3E)
_CLASSIC_MUTED = RGBColor(0x65, 0x69, 0x6D)
_CLASSIC_ACCENT = RGBColor(0x15, 0x70, 0xD8)
_CLASSIC_ACCENT_HEX = '1570D8'
_CLASSIC_BODY_HEX = '3E3E3E'
_CLASSIC_RULE_HEX = 'B0B7BF'

_CLASSIC_TIERS: dict[int, dict[str, float]] = {
    0: {
        'top_margin_in': 0.38,
        'bottom_margin_in': 0.38,
        'side_margin_in': 0.44,
        'body_pt': 8.8,
        'heading_pt': 9.5,
        'name_pt': 17.5,
        'title_pt': 9.8,
        'contact_pt': 8.4,
        'entry_pt': 9.1,
        'meta_pt': 8.3,
        'line_spacing': 1.10,
        'tight_line_spacing': 1.07,
        'section_before_pt': 6.0,
        'section_after_pt': 2.5,
        'entry_before_pt': 3.5,
        'entry_after_pt': 1.0,
        'body_after_pt': 1.5,
        'skill_cat_before_pt': 2.0,
        'skill_after_pt': 2.0,
        'compact_before_pt': 2.0,
        'compact_after_pt': 1.0,
        'bullet_after_pt': 1.0,
        'stacked_skills': 1.0,
    },
    1: {
        'top_margin_in': 0.34,
        'bottom_margin_in': 0.34,
        'side_margin_in': 0.41,
        'body_pt': 8.5,
        'heading_pt': 9.2,
        'name_pt': 16.5,
        'title_pt': 9.4,
        'contact_pt': 8.2,
        'entry_pt': 8.9,
        'meta_pt': 8.1,
        'line_spacing': 1.06,
        'tight_line_spacing': 1.04,
        'section_before_pt': 4.5,
        'section_after_pt': 1.8,
        'entry_before_pt': 2.5,
        'entry_after_pt': 0.6,
        'body_after_pt': 1.0,
        'skill_cat_before_pt': 1.0,
        'skill_after_pt': 1.0,
        'compact_before_pt': 1.4,
        'compact_after_pt': 0.6,
        'bullet_after_pt': 0.5,
        'stacked_skills': 0.0,
    },
    2: {
        'top_margin_in': 0.31,
        'bottom_margin_in': 0.31,
        'side_margin_in': 0.38,
        'body_pt': 8.3,
        'heading_pt': 9.0,
        'name_pt': 15.5,
        'title_pt': 9.1,
        'contact_pt': 8.0,
        'entry_pt': 8.6,
        'meta_pt': 7.9,
        'line_spacing': 1.03,
        'tight_line_spacing': 1.02,
        'section_before_pt': 3.5,
        'section_after_pt': 1.2,
        'entry_before_pt': 1.8,
        'entry_after_pt': 0.4,
        'body_after_pt': 0.7,
        'skill_cat_before_pt': 0.5,
        'skill_after_pt': 0.6,
        'compact_before_pt': 1.0,
        'compact_after_pt': 0.4,
        'bullet_after_pt': 0.2,
        'stacked_skills': 0.0,
    },
}


def resolve_template(template: str) -> str:
    key = str(template).strip().casefold()
    if key not in SUPPORTED_TEMPLATES:
        supported = ', '.join(SUPPORTED_TEMPLATES)
        raise DocxRenderError(f'Unsupported template. Supported values: {supported}.')
    return key


@functools.lru_cache(maxsize=1)
def _installed_font_families() -> frozenset[str]:
    fc_list = shutil.which('fc-list')
    if not fc_list:
        return frozenset()
    try:
        completed = subprocess.run(
            [fc_list, ':', 'family'],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return frozenset()
    if completed.returncode != 0:
        return frozenset()
    families: set[str] = set()
    for line in completed.stdout.splitlines():
        for part in line.split(','):
            cleaned = part.strip().casefold()
            if cleaned:
                families.add(cleaned)
    return frozenset(families)


def resolve_render_font(
    preferred: str = FONT,
    fallbacks: tuple[str, ...] = _FALLBACK_FONT_CANDIDATES,
) -> str:
    '''Pick an installed font to avoid wide fallback substitution (e.g. DejaVu Sans).'''
    installed = _installed_font_families()
    if not installed:
        return preferred
    for candidate in (preferred, *fallbacks):
        if candidate.casefold() in installed:
            return candidate
    return preferred

_COMPACT_TIERS: dict[int, dict[str, float]] = {
    0: {
        'top_margin_in': 0.38,
        'bottom_margin_in': 0.38,
        'body_pt': 9.0,
        'heading_pt': 9.5,
        'name_pt': 15.5,
        'title_pt': 10.5,
        'contact_pt': 8.5,
        'meta_pt': 8.5,
        'line_spacing': 1.06,
        'tight_line_spacing': 1.05,
        'section_before_pt': 4.0,
        'section_after_pt': 1.5,
        'entry_before_pt': 2.0,
        'entry_after_pt': 0.5,
        'body_after_pt': 1.0,
        'skill_after_pt': 0.5,
        'compact_before_pt': 1.0,
        'compact_after_pt': 0.5,
        'bullet_after_pt': 0.5,
    },
    1: {
        'top_margin_in': 0.34,
        'bottom_margin_in': 0.34,
        'body_pt': 8.75,
        'heading_pt': 9.25,
        'name_pt': 15.0,
        'title_pt': 10.0,
        'contact_pt': 8.25,
        'meta_pt': 8.25,
        'line_spacing': 1.04,
        'tight_line_spacing': 1.04,
        'section_before_pt': 3.5,
        'section_after_pt': 1.0,
        'entry_before_pt': 1.5,
        'entry_after_pt': 0.5,
        'body_after_pt': 0.75,
        'skill_after_pt': 0.35,
        'compact_before_pt': 0.75,
        'compact_after_pt': 0.35,
        'bullet_after_pt': 0.25,
    },
    2: {
        'top_margin_in': 0.31,
        'bottom_margin_in': 0.31,
        'body_pt': 8.5,
        'heading_pt': 9.0,
        'name_pt': 14.5,
        'title_pt': 9.75,
        'contact_pt': 8.0,
        'meta_pt': 8.0,
        'line_spacing': 1.02,
        'tight_line_spacing': 1.02,
        'section_before_pt': 3.0,
        'section_after_pt': 0.75,
        'entry_before_pt': 1.25,
        'entry_after_pt': 0.25,
        'body_after_pt': 0.5,
        'skill_after_pt': 0.25,
        'compact_before_pt': 0.5,
        'compact_after_pt': 0.25,
        'bullet_after_pt': 0.0,
    },
}

PAGE_SIZES: dict[str, Tuple[Length, Length]] = {
    'A4': (Mm(210), Mm(297)),
    'Letter': (Inches(8.5), Inches(11)),
}
DEFAULT_PAGE_SIZE = 'A4'
PDF_CONVERSION_TIMEOUT_SECONDS = 60

_ENTRY_STYLE = {
    'professional-experience': 'Resume Job Title',
    'projects': 'Resume Project Title',
    'education': 'Resume Subheading',
    'certifications': 'Resume Subheading',
}
_COMPACT_SECTIONS = frozenset({'education', 'certifications'})
_NON_SECTION_OUTPUTS = frozenset({'professional-summary', 'technical-skills'})
_LINK_CONTACT_PATTERN = re.compile(
    r'(?i)(?:^https?://|^www\.|(?:[a-z0-9-]+\.)+(?:com|io|dev|me|net|org|ai|co|app|tech|site|info|ly)(?:/|$))'
)
_MONTH_ABBREVIATIONS = {
    'january': 'Jan',
    'february': 'Feb',
    'march': 'Mar',
    'april': 'Apr',
    'may': 'May',
    'june': 'Jun',
    'july': 'Jul',
    'august': 'Aug',
    'september': 'Sep',
    'october': 'Oct',
    'november': 'Nov',
    'december': 'Dec',
}
_FULL_MONTH_PATTERN = re.compile(
    r'\b(' + '|'.join(_MONTH_ABBREVIATIONS) + r')\b',
    re.IGNORECASE,
)
_MONTH_RANGE_DASH_PATTERN = re.compile(
    r'(\b(?:' + '|'.join(_MONTH_ABBREVIATIONS) + r')\b(?:\s+\d{4})?)'
    r'\s*[-–—]\s*'
    r'(\b(?:' + '|'.join(_MONTH_ABBREVIATIONS) + r')\b(?:\s+\d{4})?)',
    re.IGNORECASE,
)
_PUNCT_ONLY_PATTERN = re.compile(r'^[\s|:;,\-–—·./\\]+$')


class DocxRenderError(ValueError):
    '''Controlled, content-free DOCX rendering error.'''


class PdfRenderError(DocxRenderError, RuntimeError):
    '''Controlled, content-free PDF conversion error.'''


def find_pdf_converter(converter_bin: Optional[str] = None) -> str:
    binary = converter_bin or shutil.which('soffice') or shutil.which('libreoffice')
    if not binary:
        raise PdfRenderError(
            'LibreOffice (libreoffice-writer) is required for --output-pdf.'
        )
    return binary


def resolve_compact_tier(compact_tier: int) -> dict[str, float]:
    if (
        isinstance(compact_tier, bool)
        or not isinstance(compact_tier, int)
        or compact_tier not in _COMPACT_TIERS
    ):
        raise DocxRenderError('Unsupported compact tier. Supported values: 0, 1, 2.')
    return _COMPACT_TIERS[compact_tier]


def resolve_page_size(page_size: str) -> Tuple[Length, Length]:
    key = str(page_size).strip().capitalize()
    if key not in PAGE_SIZES:
        supported = ', '.join(PAGE_SIZES)
        raise DocxRenderError(f'Unsupported page size. Supported values: {supported}.')
    return PAGE_SIZES[key]


def _style(doc, name, size, bold=False, italic=False, base='Normal', *, font_name: Optional[str] = None):
    try:
        style = doc.styles[name]
    except KeyError:
        style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = doc.styles[base]
    style.font.name = font_name or resolve_render_font(FONT)
    style.font.size = size
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    return style


def _ensure_hyperlink_style(
    doc,
    *,
    font_name: Optional[str] = None,
    color_rgb: RGBColor = HEADING_COLOR,
) -> None:
    '''Ensure the Word/Writer Hyperlink character style exists so PDF exports keep /URI links.'''
    try:
        style = doc.styles['Hyperlink']
    except KeyError:
        style = doc.styles.add_style('Hyperlink', WD_STYLE_TYPE.CHARACTER)
    style.font.name = font_name or resolve_render_font(FONT)
    style.font.color.rgb = color_rgb
    style.font.underline = True


def _bottom_border(style, color='1F3B57', sz='8'):
    pPr = style.element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), sz)
    bottom.set(qn('w:space'), '2')
    bottom.set(qn('w:color'), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def build_styles(doc, *, compact_tier: int = 0, font_name: Optional[str] = None) -> None:
    spec = resolve_compact_tier(compact_tier)
    active_font = font_name or resolve_render_font(FONT)
    body_size = Pt(spec['body_pt'])
    normal = doc.styles['Normal']
    normal.font.name = active_font
    normal.font.size = body_size
    normal.paragraph_format.line_spacing = spec['line_spacing']
    normal.paragraph_format.widow_control = True

    _ensure_hyperlink_style(doc, font_name=active_font, color_rgb=HEADING_COLOR)

    def paragraph_format(style):
        return style.paragraph_format

    name = _style(doc, 'Resume Name', Pt(spec['name_pt']), bold=True, font_name=active_font)
    paragraph_format(name).alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph_format(name).space_after = Pt(0)
    paragraph_format(name).keep_with_next = True
    paragraph_format(name).keep_together = True

    title = _style(doc, 'Resume Title', Pt(spec['title_pt']), bold=True, font_name=active_font)
    paragraph_format(title).alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph_format(title).space_before = Pt(0)
    paragraph_format(title).space_after = Pt(0.5)
    paragraph_format(title).keep_with_next = True
    paragraph_format(title).keep_together = True

    tagline = _style(doc, 'Resume Tagline', body_size, italic=True, font_name=active_font)
    paragraph_format(tagline).alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph_format(tagline).space_after = Pt(0.5)
    paragraph_format(tagline).keep_together = True

    contact = _style(doc, 'Resume Contact', Pt(spec['contact_pt']), font_name=active_font)
    paragraph_format(contact).alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph_format(contact).space_after = Pt(1)
    paragraph_format(contact).line_spacing = spec['tight_line_spacing']
    paragraph_format(contact).keep_together = True

    heading = _style(doc, 'Resume Section Heading', Pt(spec['heading_pt']), bold=True, base='Heading 1', font_name=active_font)
    heading.font.color.rgb = HEADING_COLOR
    paragraph_format(heading).space_before = Pt(spec['section_before_pt'])
    paragraph_format(heading).space_after = Pt(spec['section_after_pt'])
    paragraph_format(heading).keep_with_next = True
    paragraph_format(heading).keep_together = True
    paragraph_format(heading).widow_control = True
    _bottom_border(heading, sz='6')

    sub = _style(doc, 'Resume Subheading', body_size, bold=True, font_name=active_font)
    paragraph_format(sub).space_before = Pt(spec['entry_before_pt'])
    paragraph_format(sub).space_after = Pt(spec['entry_after_pt'])
    paragraph_format(sub).line_spacing = spec['tight_line_spacing']
    paragraph_format(sub).keep_with_next = True
    paragraph_format(sub).keep_together = True
    paragraph_format(sub).widow_control = True

    project = _style(doc, 'Resume Project Title', body_size, bold=True, font_name=active_font)
    paragraph_format(project).space_before = Pt(spec['entry_before_pt'])
    paragraph_format(project).space_after = Pt(spec['entry_after_pt'])
    paragraph_format(project).line_spacing = spec['tight_line_spacing']
    paragraph_format(project).keep_with_next = True
    paragraph_format(project).keep_together = True
    paragraph_format(project).widow_control = True

    job = _style(doc, 'Resume Job Title', body_size, bold=True, font_name=active_font)
    paragraph_format(job).space_before = Pt(spec['entry_before_pt'])
    paragraph_format(job).space_after = Pt(spec['entry_after_pt'])
    paragraph_format(job).line_spacing = spec['tight_line_spacing']
    paragraph_format(job).keep_with_next = True
    paragraph_format(job).keep_together = True
    paragraph_format(job).widow_control = True

    meta = _style(doc, 'Resume Entry Meta', Pt(spec['meta_pt']), italic=True, font_name=active_font)
    paragraph_format(meta).space_after = Pt(spec['entry_after_pt'])
    paragraph_format(meta).line_spacing = spec['tight_line_spacing']
    paragraph_format(meta).keep_with_next = True
    paragraph_format(meta).keep_together = True
    paragraph_format(meta).widow_control = True

    body = _style(doc, 'Resume Body', body_size, font_name=active_font)
    paragraph_format(body).space_after = Pt(spec['body_after_pt'])
    paragraph_format(body).line_spacing = spec['line_spacing']
    paragraph_format(body).widow_control = True

    bullet = doc.styles['List Bullet']
    bullet.font.name = active_font
    bullet.font.size = body_size
    paragraph_format(bullet).space_before = Pt(0)
    paragraph_format(bullet).space_after = Pt(spec['bullet_after_pt'])
    paragraph_format(bullet).line_spacing = spec['tight_line_spacing']
    paragraph_format(bullet).widow_control = True


def _add(doc, text: str, style: str):
    return doc.add_paragraph(text, style=style)


def _is_link_contact(item: str) -> bool:
    stripped = item.strip()
    if '@' in stripped and not stripped.casefold().startswith(('http://', 'https://')):
        return False
    return bool(_LINK_CONTACT_PATTERN.search(stripped))


def _compact_url_display(url: str) -> str:
    cleaned = url.strip()
    cleaned = re.sub(r'^https?://(?:www\.)?', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'^www\.', '', cleaned, flags=re.IGNORECASE)
    return cleaned.rstrip('/')


def _hyperlink_target(item: str) -> Optional[str]:
    stripped = item.strip()
    if not stripped or not _is_link_contact(stripped):
        return None
    if stripped.casefold().startswith(('http://', 'https://')):
        return stripped
    return f'https://{stripped.lstrip("/")}'


def add_hyperlink(
    paragraph,
    url: str,
    text: str,
    *,
    font_name: Optional[str] = None,
    color_hex: str = '1F3B57',
    font_size_pt: float = 9.0,
    underline: bool = True,
) -> None:
    '''Append an external hyperlink run with Hyperlink rStyle so DOCX and PDF links stay active.'''
    raw_url = url or ''
    if any(ch in '\r\n\t' or ord(ch) < 32 for ch in raw_url):
        raise DocxRenderError('Unsupported hyperlink URL scheme.')
    cleaned_url = raw_url.strip()
    lowered_url = cleaned_url.casefold()
    if (
        not lowered_url.startswith(_SAFE_LINK_SCHEMES)
        or any(ch.isspace() for ch in cleaned_url)
    ):
        raise DocxRenderError('Unsupported hyperlink URL scheme.')
    if lowered_url.startswith('mailto:'):
        if '@' not in cleaned_url[7:].strip():
            raise DocxRenderError('Unsupported hyperlink URL scheme.')
    else:
        after_scheme = cleaned_url.split('://', 1)[1] if '://' in cleaned_url else ''
        if not after_scheme.strip('/'):
            raise DocxRenderError('Unsupported hyperlink URL scheme.')
    active_font = font_name or resolve_render_font(FONT)
    doc_part = getattr(paragraph.part, 'document', None)
    if doc_part is not None and 'Hyperlink' not in doc_part.styles:
        _ensure_hyperlink_style(doc_part, font_name=active_font)

    rel_id = paragraph.part.relate_to(
        cleaned_url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True
    )
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), rel_id)
    hyperlink.set(qn('w:history'), '1')

    run = OxmlElement('w:r')
    r_pr = OxmlElement('w:rPr')
    r_style = OxmlElement('w:rStyle')
    r_style.set(qn('w:val'), 'Hyperlink')
    r_pr.append(r_style)

    r_fonts = OxmlElement('w:rFonts')
    r_fonts.set(qn('w:ascii'), active_font)
    r_fonts.set(qn('w:hAnsi'), active_font)
    r_pr.append(r_fonts)

    color = OxmlElement('w:color')
    color.set(qn('w:val'), color_hex)
    r_pr.append(color)

    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), str(int(round(font_size_pt * 2))))
    r_pr.append(sz)

    if underline:
        ul = OxmlElement('w:u')
        ul.set(qn('w:val'), 'single')
        r_pr.append(ul)
    else:
        ul = OxmlElement('w:u')
        ul.set(qn('w:val'), 'none')
        r_pr.append(ul)

    run.append(r_pr)
    text_el = OxmlElement('w:t')
    text_el.text = text
    run.append(text_el)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def _render_contact_header(doc, contact_lines: list[str]) -> None:
    items = [
        cleaned
        for line in contact_lines
        if (cleaned := _clean_fragment(line))
    ]
    if not items:
        return
    primary = [item for item in items if not _is_link_contact(item)]
    links = [item for item in items if _is_link_contact(item)]
    if primary and links:
        groups = [primary, links]
    elif len(items) <= 3:
        groups = [items]
    else:
        midpoint = (len(items) + 1) // 2
        groups = [items[:midpoint], items[midpoint:]]
    for index, group in enumerate(groups):
        paragraph = doc.add_paragraph(style='Resume Contact')
        if index < len(groups) - 1:
            paragraph.paragraph_format.space_after = Pt(0)
        for item_index, item in enumerate(group):
            if item_index > 0:
                paragraph.add_run('  |  ')
            target_url = _hyperlink_target(item)
            if target_url is not None:
                add_hyperlink(paragraph, target_url, _compact_url_display(item))
            else:
                paragraph.add_run(item)


def _append_unique_part(parts: list[str], value: str, existing: str) -> None:
    cleaned = _clean_fragment(value)
    if not cleaned:
        return
    lowered = cleaned.casefold()
    if lowered in existing.casefold():
        return
    if any(lowered == part.casefold() for part in parts):
        return
    parts.append(cleaned)


def _clean_fragment(value: str) -> str:
    cleaned = (value or '').strip().strip('|').strip()
    if not cleaned or _PUNCT_ONLY_PATTERN.fullmatch(cleaned):
        return ''
    return cleaned


def _clean_skill_text(value: str) -> str:
    return _clean_fragment(value).rstrip('.;,').rstrip()


def _normalize_rendered_dates(dates: str) -> str:
    normalized = _MONTH_RANGE_DASH_PATTERN.sub(
        lambda match: f'{match.group(1)} - {match.group(2)}',
        dates or '',
    )
    return _abbreviate_month_names(normalized)


def _has_entry_content(entry: GeneratedEntry) -> bool:
    fields = (
        entry.title,
        entry.organization or '',
        entry.dates or '',
        entry.location or '',
        entry.meta or '',
    )
    return any(value.strip() for value in fields) or any(
        bullet.text.strip() for bullet in entry.bullets
    )


def _abbreviate_month_names(dates: str) -> str:
    return _FULL_MONTH_PATTERN.sub(
        lambda match: _MONTH_ABBREVIATIONS[match.group(1).casefold()],
        dates,
    )


def _estimate_header_width_pt(
    left_text: str,
    right_dates: str,
    left_pt: float,
    right_pt: float,
) -> float:
    # Conservative advance factors keep single-line headers from wrapping in
    # Calibri or wider Linux fallback fonts (Carlito / Liberation Sans).
    left_width = len(left_text) * left_pt * 0.58
    right_width = len(right_dates) * right_pt * 0.54
    gap = 18.0 if (left_text and right_dates) else 0.0
    return left_width + gap + right_width


def _fit_entry_header_line(
    left_text: str,
    right_dates: str,
    right_tab_pos: Length,
    *,
    base_pt: float = 9.0,
) -> tuple[str, Optional[Pt], Optional[Pt]]:
    if not left_text or not right_dates:
        return right_dates, None, None
    available_pt = (
        right_tab_pos.pt
        if hasattr(right_tab_pos, 'pt')
        else float(right_tab_pos) / float(Pt(1))
    )
    fitted_dates = right_dates
    if _estimate_header_width_pt(left_text, fitted_dates, base_pt, base_pt) <= available_pt * 0.94:
        return fitted_dates, None, None
    fitted_dates = _abbreviate_month_names(fitted_dates)
    if _estimate_header_width_pt(left_text, fitted_dates, base_pt, base_pt) <= available_pt * 0.94:
        return fitted_dates, None, None
    for left_pt, right_pt in ((min(base_pt, 8.5), min(base_pt, 8.5)), (min(base_pt, 8.0), min(base_pt, 8.0))):
        if _estimate_header_width_pt(left_text, fitted_dates, left_pt, right_pt) <= available_pt * 0.94:
            return fitted_dates, Pt(left_pt), Pt(right_pt)
    return fitted_dates, Pt(min(base_pt, 8.0)), Pt(min(base_pt, 8.0))


def _add_entry_header_line(
    doc,
    style: str,
    left_text: str,
    right_dates: str,
    right_tab_pos: Length,
    *,
    keep_with_next: bool = True,
    base_pt: float = 9.0,
):
    fitted_dates, left_size, right_size = _fit_entry_header_line(
        left_text, right_dates, right_tab_pos, base_pt=base_pt
    )
    paragraph = doc.add_paragraph(style=style)
    paragraph.paragraph_format.keep_with_next = keep_with_next
    if left_text:
        left_run = paragraph.add_run(left_text)
        left_run.bold = True
        if left_size is not None:
            left_run.font.size = left_size
    if fitted_dates:
        paragraph.paragraph_format.tab_stops.add_tab_stop(
            right_tab_pos, WD_TAB_ALIGNMENT.RIGHT
        )
        tab_run = paragraph.add_run(f'\t{fitted_dates}' if left_text else fitted_dates)
        tab_run.bold = False
        if right_size is not None:
            tab_run.font.size = right_size
    return paragraph


def _render_entry(
    doc,
    section_id: str,
    entry: GeneratedEntry,
    right_tab_pos: Length,
    *,
    spec: Optional[dict[str, float]] = None,
) -> None:
    active_spec = spec or _COMPACT_TIERS[0]
    base_pt = active_spec['body_pt']
    title = _clean_fragment(entry.title)
    organization = _clean_fragment(entry.organization or '')
    dates = _normalize_rendered_dates((entry.dates or '').strip())
    location = _clean_fragment(entry.location or '')
    meta = _clean_fragment(entry.meta or '')
    bullets = [
        cleaned
        for bullet in entry.bullets
        if (cleaned := _clean_fragment(bullet.text))
    ]

    head = title
    if organization and organization.casefold() not in head.casefold():
        head = f'{head} — {organization}' if head else organization

    right_dates = dates if dates and dates.casefold() not in head.casefold() else ''
    meta_parts: list[str] = []
    for value in (location, meta):
        _append_unique_part(meta_parts, value, f'{head} {right_dates}')

    if section_id in _COMPACT_SECTIONS and not bullets:
        if head or right_dates or meta_parts:
            left_text = head
            if meta_parts:
                suffix = ' | '.join(meta_parts)
                left_text = f'{left_text} | {suffix}' if left_text else suffix
            paragraph = _add_entry_header_line(
                doc,
                'Resume Subheading',
                left_text,
                right_dates,
                right_tab_pos,
                keep_with_next=False,
                base_pt=base_pt,
            )
            paragraph.paragraph_format.space_before = Pt(active_spec['compact_before_pt'])
            paragraph.paragraph_format.space_after = Pt(active_spec['compact_after_pt'])
            paragraph.paragraph_format.keep_together = True
        return

    entry_style = _ENTRY_STYLE.get(section_id, 'Resume Subheading')
    if head or right_dates:
        _add_entry_header_line(
            doc,
            entry_style,
            head,
            right_dates,
            right_tab_pos,
            keep_with_next=bool(meta_parts or bullets),
            base_pt=base_pt,
        )
    if meta_parts:
        meta_paragraph = _add(doc, ' | '.join(meta_parts), 'Resume Entry Meta')
        meta_paragraph.paragraph_format.keep_together = True
        meta_paragraph.paragraph_format.keep_with_next = bool(bullets)
    is_short_entry = (
        section_id in _COMPACT_SECTIONS
        or (len(bullets) <= 3 and sum(len(item) for item in bullets) <= 420)
    )
    for bullet_index, bullet in enumerate(bullets):
        bullet_paragraph = _add(doc, bullet, 'List Bullet')
        bullet_paragraph.paragraph_format.widow_control = True
        if len(bullet) <= 260:
            bullet_paragraph.paragraph_format.keep_together = True
        if is_short_entry:
            bullet_paragraph.paragraph_format.keep_with_next = bullet_index < len(bullets) - 1
        else:
            # Genuinely long entries stay attached to their first two bullets, then flow safely.
            bullet_paragraph.paragraph_format.keep_with_next = (
                bullet_index == 0 and len(bullets) >= 2
            )


def _format_language_entry(entry: GeneratedEntry) -> str:
    title = _clean_fragment(entry.title)
    detail_parts: list[str] = []
    for value in (
        entry.meta,
        entry.organization,
        _normalize_rendered_dates(entry.dates or ''),
        entry.location,
    ):
        cleaned = _clean_fragment(value or '')
        if cleaned and cleaned.casefold() not in title.casefold():
            detail_parts.append(cleaned)
    bullets = [
        cleaned
        for bullet in entry.bullets
        if (cleaned := _clean_fragment(bullet.text))
    ]
    if title.casefold() in ('languages', 'language', 'spoken languages') and bullets:
        return ' · '.join(dict.fromkeys(bullets))
    for bullet in bullets:
        if bullet.casefold() not in title.casefold():
            detail_parts.append(bullet)
    if not title:
        return ' · '.join(dict.fromkeys(detail_parts))
    if detail_parts:
        return f"{title} ({', '.join(dict.fromkeys(detail_parts))})"
    return title


def _build_classic_styles(doc, *, compact_tier: int = 0) -> tuple[dict[str, float], str]:
    resolve_compact_tier(compact_tier)
    spec = _CLASSIC_TIERS[compact_tier]
    active_font = resolve_render_font(_CLASSIC_FONT_PREFERRED, _CLASSIC_FONT_CANDIDATES)
    body_size = Pt(spec['body_pt'])

    normal = doc.styles['Normal']
    normal.font.name = active_font
    normal.font.size = body_size
    normal.font.color.rgb = _CLASSIC_BODY
    normal.paragraph_format.line_spacing = spec['line_spacing']
    normal.paragraph_format.widow_control = True

    _ensure_hyperlink_style(doc, font_name=active_font, color_rgb=_CLASSIC_ACCENT)

    def pf(style):
        return style.paragraph_format

    name = _style(doc, 'Resume Name', Pt(spec['name_pt']), bold=True, font_name=active_font)
    name.font.color.rgb = _CLASSIC_INK
    pf(name).alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf(name).space_before = Pt(0)
    pf(name).space_after = Pt(1.0)
    pf(name).keep_with_next = True
    pf(name).keep_together = True

    title = _style(doc, 'Resume Title', Pt(spec['title_pt']), bold=False, font_name=active_font)
    title.font.color.rgb = _CLASSIC_BODY
    pf(title).alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf(title).space_before = Pt(0)
    pf(title).space_after = Pt(2.0)
    pf(title).keep_with_next = True
    pf(title).keep_together = True

    tagline = _style(doc, 'Resume Tagline', Pt(spec['meta_pt']), italic=False, font_name=active_font)
    tagline.font.color.rgb = _CLASSIC_MUTED
    pf(tagline).alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf(tagline).space_after = Pt(1.5)
    pf(tagline).keep_together = True

    contact = _style(doc, 'Resume Contact', Pt(spec['contact_pt']), font_name=active_font)
    contact.font.color.rgb = _CLASSIC_BODY
    pf(contact).alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf(contact).space_after = Pt(2.5)
    pf(contact).line_spacing = spec['tight_line_spacing']
    pf(contact).keep_together = True

    heading = _style(
        doc, 'Resume Section Heading', Pt(spec['heading_pt']),
        bold=True, base='Heading 1', font_name=active_font,
    )
    heading.font.color.rgb = _CLASSIC_MUTED
    pf(heading).alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf(heading).space_before = Pt(spec['section_before_pt'])
    pf(heading).space_after = Pt(spec['section_after_pt'])
    pf(heading).keep_with_next = True
    pf(heading).keep_together = True
    pf(heading).widow_control = True
    _bottom_border(heading, color=_CLASSIC_RULE_HEX, sz='6')

    for style_name in ('Resume Subheading', 'Resume Project Title', 'Resume Job Title'):
        st = _style(doc, style_name, Pt(spec['entry_pt']), bold=True, font_name=active_font)
        st.font.color.rgb = _CLASSIC_INK
        pf(st).space_before = Pt(spec['entry_before_pt'])
        pf(st).space_after = Pt(spec['entry_after_pt'])
        pf(st).line_spacing = spec['tight_line_spacing']
        pf(st).keep_with_next = True
        pf(st).keep_together = True
        pf(st).widow_control = True

    meta = _style(doc, 'Resume Entry Meta', Pt(spec['meta_pt']), italic=False, font_name=active_font)
    meta.font.color.rgb = _CLASSIC_MUTED
    pf(meta).space_after = Pt(spec['entry_after_pt'])
    pf(meta).line_spacing = spec['tight_line_spacing']
    pf(meta).keep_with_next = True
    pf(meta).keep_together = True
    pf(meta).widow_control = True

    body = _style(doc, 'Resume Body', body_size, font_name=active_font)
    body.font.color.rgb = _CLASSIC_BODY
    pf(body).space_after = Pt(spec['body_after_pt'])
    pf(body).line_spacing = spec['line_spacing']
    pf(body).widow_control = True

    bullet = _style(doc, 'Resume Classic Bullet', body_size, font_name=active_font)
    bullet.font.color.rgb = _CLASSIC_BODY
    pf(bullet).left_indent = Inches(0.16)
    pf(bullet).first_line_indent = Inches(-0.10)
    pf(bullet).space_before = Pt(0)
    pf(bullet).space_after = Pt(spec['bullet_after_pt'])
    pf(bullet).line_spacing = spec['tight_line_spacing']
    pf(bullet).widow_control = True

    return spec, active_font


def _render_classic_contact_header(
    doc,
    contact_lines: list[str],
    *,
    font_name: str,
    contact_pt: float,
    bottom_rule: bool = False,
) -> None:
    items = [
        cleaned
        for line in contact_lines
        if (cleaned := _clean_fragment(line))
    ]
    if not items:
        return
    paragraph = doc.add_paragraph(style='Resume Contact')
    for idx, item in enumerate(items):
        if idx > 0:
            sep_run = paragraph.add_run('   ')
            sep_run.font.size = Pt(contact_pt)
            sep_run.font.color.rgb = _CLASSIC_MUTED
        target_url = _hyperlink_target(item)
        if target_url is not None:
            add_hyperlink(
                paragraph,
                target_url,
                _compact_url_display(item),
                font_name=font_name,
                color_hex=_CLASSIC_ACCENT_HEX,
                font_size_pt=contact_pt,
                underline=False,
            )
        elif _EMAIL_CONTACT_PATTERN.fullmatch(item):
            add_hyperlink(
                paragraph,
                f'mailto:{item}',
                item,
                font_name=font_name,
                color_hex=_CLASSIC_BODY_HEX,
                font_size_pt=contact_pt,
                underline=False,
            )
        else:
            run = paragraph.add_run(item)
            run.font.size = Pt(contact_pt)
            run.font.color.rgb = _CLASSIC_BODY
    if bottom_rule:
        pPr = paragraph._p.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:space'), '4')
        bottom.set(qn('w:color'), _CLASSIC_RULE_HEX)
        pBdr.append(bottom)
        pPr.append(pBdr)


def _add_classic_bullet(doc, text: str, *, keep_with_next: bool, keep_together: bool) -> None:
    para = doc.add_paragraph(style='Resume Classic Bullet')
    para.paragraph_format.widow_control = True
    para.paragraph_format.keep_together = keep_together
    para.paragraph_format.keep_with_next = keep_with_next
    marker = para.add_run('• ')
    marker.font.color.rgb = _CLASSIC_MUTED
    body_run = para.add_run(text)
    body_run.font.color.rgb = _CLASSIC_BODY


def _add_classic_two_col_line(
    doc,
    style: str,
    left_text: str,
    right_text: str,
    right_tab_pos: Length,
    *,
    left_bold: bool = True,
    left_color: RGBColor = _CLASSIC_INK,
    right_color: RGBColor = _CLASSIC_MUTED,
    left_pt: float = 9.1,
    right_pt: float = 8.3,
    keep_with_next: bool = True,
):
    fitted_right, adj_left, adj_right = _fit_entry_header_line(
        left_text, right_text, right_tab_pos, base_pt=left_pt,
    )
    para = doc.add_paragraph(style=style)
    para.paragraph_format.keep_with_next = keep_with_next
    para.paragraph_format.keep_together = True
    para.paragraph_format.widow_control = True
    if left_text:
        lrun = para.add_run(left_text)
        lrun.bold = left_bold
        lrun.font.color.rgb = left_color
        lrun.font.size = adj_left or Pt(left_pt)
    if fitted_right:
        para.paragraph_format.tab_stops.add_tab_stop(right_tab_pos, WD_TAB_ALIGNMENT.RIGHT)
        rrun = para.add_run(f'\t{fitted_right}' if left_text else fitted_right)
        rrun.bold = False
        rrun.font.color.rgb = right_color
        rrun.font.size = adj_right or Pt(right_pt)
    return para


def _render_classic_entry(
    doc,
    section_id: str,
    entry: GeneratedEntry,
    right_tab_pos: Length,
    *,
    spec: dict[str, float],
) -> None:
    title = _clean_fragment(entry.title)
    organization = _clean_fragment(entry.organization or '')
    dates = _normalize_rendered_dates((entry.dates or '').strip())
    location = _clean_fragment(entry.location or '')
    meta = _clean_fragment(entry.meta or '')
    bullets = [
        cleaned
        for bullet in entry.bullets
        if (cleaned := _clean_fragment(bullet.text))
    ]
    entry_pt = spec['entry_pt']
    meta_pt = spec['meta_pt']

    if section_id == 'certifications':
        # Enhancv-Classic-inspired accent-blue credential title + muted issuer/status subtitle.
        sub_parts: list[str] = []
        for val in (organization, dates, location, meta):
            _append_unique_part(sub_parts, val, title)
        has_sub = bool(sub_parts)
        p_head = _add_classic_two_col_line(
            doc,
            'Resume Subheading',
            title or organization,
            '' if has_sub else dates,
            right_tab_pos,
            left_bold=True,
            left_color=_CLASSIC_ACCENT,
            left_pt=entry_pt,
            right_pt=meta_pt,
            keep_with_next=bool(has_sub or bullets),
        )
        p_head.paragraph_format.space_before = Pt(spec['compact_before_pt'])
        p_head.paragraph_format.space_after = Pt(0.4 if has_sub else spec['compact_after_pt'])
        if has_sub:
            sub_para = _add(doc, '  ·  '.join(sub_parts), 'Resume Entry Meta')
            sub_para.paragraph_format.space_after = Pt(spec['compact_after_pt'])
            sub_para.paragraph_format.keep_together = True
            sub_para.paragraph_format.keep_with_next = bool(bullets)
        for idx, bullet in enumerate(bullets):
            _add_classic_bullet(
                doc, bullet,
                keep_with_next=idx < len(bullets) - 1,
                keep_together=len(bullet) <= 260,
            )
        return

    if section_id == 'education' and not bullets:
        left = title
        if organization and organization.casefold() not in left.casefold():
            left = f'{left}  |  {organization}' if left else organization
        right_dates = dates if dates and dates.casefold() not in left.casefold() else ''
        meta_parts: list[str] = []
        for val in (location, meta):
            _append_unique_part(meta_parts, val, f'{left} {right_dates}')
        if meta_parts:
            suffix = ' · '.join(meta_parts)
            left = f'{left}  |  {suffix}' if left else suffix
        if left or right_dates:
            p_edu = _add_classic_two_col_line(
                doc, 'Resume Subheading', left, right_dates, right_tab_pos,
                left_bold=True, left_color=_CLASSIC_INK, left_pt=entry_pt, right_pt=meta_pt,
                keep_with_next=False,
            )
            p_edu.paragraph_format.space_before = Pt(spec['compact_before_pt'])
            p_edu.paragraph_format.space_after = Pt(spec['compact_after_pt'])
        return

    if section_id == 'professional-experience':
        # Distinct 2-line experience header: Role + Location, then Accent-Blue Org + Dates.
        has_org = bool(organization and organization.casefold() not in title.casefold())
        line1_right = location if has_org else (dates or location)
        extra_meta: list[str] = []
        if not has_org and dates and location:
            _append_unique_part(extra_meta, location, f'{title} {organization} {dates}')
        _append_unique_part(extra_meta, meta, f'{title} {organization} {dates} {location}')
        if title or organization or line1_right:
            p1 = _add_classic_two_col_line(
                doc, 'Resume Job Title', title or organization, line1_right, right_tab_pos,
                left_bold=True, left_color=_CLASSIC_INK, left_pt=entry_pt, right_pt=meta_pt,
                keep_with_next=bool(has_org or extra_meta or bullets),
            )
            if has_org:
                p1.paragraph_format.space_after = Pt(0.4)
                p2 = _add_classic_two_col_line(
                    doc, 'Resume Entry Meta', organization, dates, right_tab_pos,
                    left_bold=True, left_color=_CLASSIC_ACCENT, left_pt=meta_pt + 0.3, right_pt=meta_pt,
                    keep_with_next=bool(extra_meta or bullets),
                )
                p2.paragraph_format.space_before = Pt(0)
                p2.paragraph_format.space_after = Pt(spec['entry_after_pt'])
        if extra_meta:
            mp = _add(doc, ' · '.join(extra_meta), 'Resume Entry Meta')
            mp.paragraph_format.keep_together = True
            mp.paragraph_format.keep_with_next = bool(bullets)
    else:
        # Projects & other structured sections: Bold title (| org if distinct) + right-aligned dates.
        left = title
        if organization and organization.casefold() not in left.casefold():
            left = f'{left}  |  {organization}' if left else organization
        right_dates = dates if dates and dates.casefold() not in left.casefold() else ''
        meta_parts = []
        for val in (location, meta):
            _append_unique_part(meta_parts, val, f'{left} {right_dates}')
        if left or right_dates:
            _add_classic_two_col_line(
                doc,
                _ENTRY_STYLE.get(section_id, 'Resume Subheading'),
                left,
                right_dates,
                right_tab_pos,
                left_bold=True,
                left_color=_CLASSIC_INK,
                left_pt=entry_pt,
                right_pt=meta_pt,
                keep_with_next=bool(meta_parts or bullets),
            )
        if meta_parts:
            mp = _add(doc, ' · '.join(meta_parts), 'Resume Entry Meta')
            mp.paragraph_format.keep_together = True
            mp.paragraph_format.keep_with_next = bool(bullets)

    is_short_entry = (
        section_id in _COMPACT_SECTIONS
        or (len(bullets) <= 3 and sum(len(item) for item in bullets) <= 420)
    )
    for bullet_index, bullet in enumerate(bullets):
        if is_short_entry:
            keep_next = bullet_index < len(bullets) - 1
        else:
            keep_next = bullet_index == 0 and len(bullets) >= 2
        _add_classic_bullet(
            doc, bullet, keep_with_next=keep_next, keep_together=len(bullet) <= 260,
        )


def _render_classic_languages(doc, entries: list[GeneratedEntry], *, spec: dict[str, float]) -> None:
    items = [
        item for item in (_format_language_entry(entry) for entry in entries)
        if item
    ]
    if not items:
        return
    para = doc.add_paragraph(style='Resume Body')
    para.paragraph_format.space_after = Pt(spec['body_after_pt'])
    para.paragraph_format.keep_together = True
    unique_items = list(dict.fromkeys(items))
    for idx, item in enumerate(unique_items):
        if idx > 0:
            para.add_run('        ')
        match = re.fullmatch(r'([^(]+?)\s*\(([^)]+)\)', item.strip())
        if match:
            lang_run = para.add_run(match.group(1).strip())
            lang_run.bold = True
            lang_run.font.color.rgb = _CLASSIC_INK
            prof_run = para.add_run(f'  ({match.group(2).strip()})')
            prof_run.font.color.rgb = _CLASSIC_MUTED
        else:
            run = para.add_run(item)
            run.bold = True
            run.font.color.rgb = _CLASSIC_INK


def _build_classic_document(
    artifact: TailoredResumeArtifact,
    page_size: str,
    *,
    compact_tier: int = 0,
) -> Document:
    width, height = resolve_page_size(page_size)
    doc = Document()
    spec, active_font = _build_classic_styles(doc, compact_tier=compact_tier)

    section = doc.sections[0]
    section.page_width = width
    section.page_height = height
    section.top_margin = Inches(spec['top_margin_in'])
    section.bottom_margin = Inches(spec['bottom_margin_in'])
    section.left_margin = Inches(spec['side_margin_in'])
    section.right_margin = Inches(spec['side_margin_in'])
    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)
    right_tab_pos = section.page_width - section.left_margin - section.right_margin

    header = artifact.header
    content = artifact.content
    if header.full_name.strip():
        _add(doc, header.full_name.strip(), 'Resume Name')
    headline = content.headline_title.strip()
    tagline = (content.tagline or '').strip()
    if headline and tagline and tagline.casefold() not in headline.casefold():
        _add(doc, f'{headline}  |  {tagline}', 'Resume Title')
    elif headline:
        _add(doc, headline, 'Resume Title')
    elif tagline:
        _add(doc, tagline, 'Resume Tagline')
    _render_classic_contact_header(
        doc, header.contact_lines, font_name=active_font, contact_pt=spec['contact_pt'],
    )

    summary = [sentence.text.strip() for sentence in content.summary_sentences if sentence.text.strip()]
    if summary:
        summary_text = ' '.join(summary)
        _add(doc, 'SUMMARY', 'Resume Section Heading')
        summary_para = _add(doc, summary_text, 'Resume Body')
        if len(summary_text) <= 450:
            summary_para.paragraph_format.keep_together = True

    groups = []
    for group in content.skill_groups:
        group_name = _clean_fragment(group.group_name)
        skills = [
            cleaned
            for item in group.skills
            if (cleaned := _clean_skill_text(item.skill_text))
        ]
        if group_name and skills:
            groups.append((group_name, skills))
    if groups:
        _add(doc, 'TECHNICAL SKILLS', 'Resume Section Heading')
        stacked = bool(spec.get('stacked_skills'))
        for idx, (group_name, skills) in enumerate(groups):
            skill_line = ' · '.join(dict.fromkeys(skills))
            if stacked:
                cat_para = doc.add_paragraph(style='Resume Body')
                cat_para.paragraph_format.space_before = Pt(0.0 if idx == 0 else spec['skill_cat_before_pt'])
                cat_para.paragraph_format.space_after = Pt(0.4)
                cat_para.paragraph_format.line_spacing = spec['tight_line_spacing']
                cat_para.paragraph_format.keep_with_next = True
                cat_para.paragraph_format.keep_together = True
                cat_run = cat_para.add_run(group_name)
                cat_run.bold = True
                cat_run.font.color.rgb = _CLASSIC_INK

                val_para = doc.add_paragraph(style='Resume Body')
                val_para.paragraph_format.space_before = Pt(0)
                val_para.paragraph_format.space_after = Pt(spec['skill_after_pt'])
                val_para.paragraph_format.line_spacing = spec['tight_line_spacing']
                val_para.paragraph_format.keep_together = True
                val_run = val_para.add_run(skill_line)
                val_run.font.color.rgb = _CLASSIC_BODY
            else:
                para = doc.add_paragraph(style='Resume Body')
                para.paragraph_format.space_after = Pt(spec['skill_after_pt'])
                para.paragraph_format.line_spacing = spec['tight_line_spacing']
                para.paragraph_format.keep_together = True
                lrun = para.add_run(f'{group_name}: ')
                lrun.bold = True
                lrun.font.color.rgb = _CLASSIC_INK
                vrun = para.add_run(skill_line)
                vrun.font.color.rgb = _CLASSIC_BODY

    for generated in content.sections:
        if generated.section_id in _NON_SECTION_OUTPUTS:
            continue
        entries = [entry for entry in generated.entries if _has_entry_content(entry)]
        if not entries:
            continue
        _add(doc, generated.heading_text.strip().upper(), 'Resume Section Heading')
        if generated.section_id == 'languages':
            _render_classic_languages(doc, entries, spec=spec)
            continue
        for entry in entries:
            _render_classic_entry(doc, generated.section_id, entry, right_tab_pos, spec=spec)

    props = doc.core_properties
    props.title = 'Tailored Resume'
    props.author = 'Resume_Assistant'
    props.comments = 'Evidence-bound tailored resume (classic layout). Human review required.'
    return doc


def build_document(
    artifact: TailoredResumeArtifact,
    page_size: str = DEFAULT_PAGE_SIZE,
    *,
    compact_tier: int = 0,
    template: str = DEFAULT_TEMPLATE,
) -> Document:
    resolved_template = resolve_template(template)
    if resolved_template == TEMPLATE_CLASSIC:
        return _build_classic_document(artifact, page_size, compact_tier=compact_tier)
    width, height = resolve_page_size(page_size)
    spec = resolve_compact_tier(compact_tier)

    doc = Document()
    section = doc.sections[0]
    section.page_width = width
    section.page_height = height
    section.top_margin = Inches(spec['top_margin_in'])
    section.bottom_margin = Inches(spec['bottom_margin_in'])
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)
    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)
    right_tab_pos = section.page_width - section.left_margin - section.right_margin

    build_styles(doc, compact_tier=compact_tier)

    header = artifact.header
    content = artifact.content

    if header.full_name.strip():
        _add(doc, header.full_name.strip(), 'Resume Name')
    if content.headline_title.strip():
        _add(doc, content.headline_title.strip(), 'Resume Title')
    if content.tagline is not None and content.tagline.strip():
        _add(doc, content.tagline.strip(), 'Resume Tagline')
    _render_contact_header(doc, header.contact_lines)

    summary = [sentence.text.strip() for sentence in content.summary_sentences if sentence.text.strip()]
    if summary:
        summary_text = ' '.join(summary)
        _add(doc, 'SUMMARY', 'Resume Section Heading')
        summary_para = _add(doc, summary_text, 'Resume Body')
        if len(summary_text) <= 450:
            summary_para.paragraph_format.keep_together = True

    groups = []
    for group in content.skill_groups:
        group_name = _clean_fragment(group.group_name)
        skills = [
            cleaned
            for item in group.skills
            if (cleaned := _clean_skill_text(item.skill_text))
        ]
        if group_name and skills:
            groups.append((group_name, skills))
    if groups:
        _add(doc, 'TECHNICAL SKILLS', 'Resume Section Heading')
        for group_name, skills in groups:
            paragraph = doc.add_paragraph(style='Resume Body')
            paragraph.paragraph_format.space_after = Pt(spec['skill_after_pt'])
            paragraph.paragraph_format.line_spacing = spec['tight_line_spacing']
            paragraph.paragraph_format.keep_together = True
            label_run = paragraph.add_run(f'{group_name}: ')
            label_run.bold = True
            paragraph.add_run(' · '.join(dict.fromkeys(skills)))

    for generated in content.sections:
        if generated.section_id in _NON_SECTION_OUTPUTS:
            continue
        entries = [entry for entry in generated.entries if _has_entry_content(entry)]
        if not entries:
            continue
        _add(doc, generated.heading_text.strip().upper(), 'Resume Section Heading')
        if generated.section_id == 'languages':
            items = [
                item for item in (_format_language_entry(entry) for entry in entries)
                if item
            ]
            if items:
                paragraph = _add(doc, ' · '.join(dict.fromkeys(items)), 'Resume Body')
                paragraph.paragraph_format.space_after = Pt(spec['body_after_pt'])
                paragraph.paragraph_format.keep_together = True
            continue
        for entry in entries:
            _render_entry(doc, generated.section_id, entry, right_tab_pos, spec=spec)

    props = doc.core_properties
    props.title = 'Tailored Resume'
    props.author = 'Resume_Assistant'
    props.comments = 'Evidence-bound tailored resume. Human review required.'
    return doc


def render_docx_bytes(
    artifact: TailoredResumeArtifact,
    page_size: str = DEFAULT_PAGE_SIZE,
    *,
    compact_tier: int = 0,
    template: str = DEFAULT_TEMPLATE,
) -> bytes:
    document = build_document(artifact, page_size, compact_tier=compact_tier, template=template)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _cover_letter_paragraphs(artifact: CoverLetterArtifact) -> list[str]:
    content = artifact.content
    return [
        content.opening_paragraph.text.strip(),
        *(paragraph.text.strip() for paragraph in content.body_paragraphs),
        content.closing_paragraph.text.strip(),
    ]


def build_cover_letter_plain_text(artifact: CoverLetterArtifact) -> str:
    '''Assemble copy-ready plain text with the local header and signature.'''
    header = artifact.header
    content = artifact.content
    lines: list[str] = []
    if header.full_name.strip():
        lines.append(header.full_name.strip())
    contacts = [line.strip() for line in header.contact_lines if line.strip()]
    if contacts:
        lines.append(' | '.join(contacts))
    if lines:
        lines.append('')

    lines.append(content.salutation.strip())
    for paragraph in _cover_letter_paragraphs(artifact):
        if not paragraph:
            continue
        lines.extend(['', paragraph])
    lines.extend(['', content.sign_off.strip()])
    if header.full_name.strip():
        lines.append(header.full_name.strip())
    return '\n'.join(lines).strip() + '\n'


def _add_cover_letter_body(doc, text: str, *, after_pt: float = 6.0):
    paragraph = doc.add_paragraph(text, style='Resume Body')
    paragraph.paragraph_format.space_after = Pt(after_pt)
    return paragraph


def build_cover_letter_document(
    artifact: CoverLetterArtifact,
    page_size: str = DEFAULT_PAGE_SIZE,
    *,
    template: str = DEFAULT_TEMPLATE,
) -> Document:
    resolved_template = resolve_template(template)
    width, height = resolve_page_size(page_size)
    doc = Document()

    if resolved_template == TEMPLATE_CLASSIC:
        _spec, active_font = _build_classic_styles(doc, compact_tier=0)
        section = doc.sections[0]
        section.page_width = width
        section.page_height = height
        section.top_margin = Inches(0.65)
        section.bottom_margin = Inches(0.65)
        section.left_margin = Inches(0.70)
        section.right_margin = Inches(0.70)
        section.header_distance = Inches(0.25)
        section.footer_distance = Inches(0.25)

        doc.styles['Resume Name'].font.size = Pt(16.0)
        body_style = doc.styles['Resume Body']
        body_style.font.size = Pt(10.0)
        body_style.font.color.rgb = _CLASSIC_BODY
        body_style.paragraph_format.line_spacing = 1.18

        header = artifact.header
        content = artifact.content
        if header.full_name.strip():
            _add(doc, header.full_name.strip(), 'Resume Name')
        _render_classic_contact_header(
            doc, header.contact_lines, font_name=active_font, contact_pt=8.8, bottom_rule=True,
        )
        sal = _add_cover_letter_body(doc, content.salutation.strip(), after_pt=10.0)
        sal.paragraph_format.space_before = Pt(12.0)
        for paragraph in _cover_letter_paragraphs(artifact):
            if paragraph:
                _add_cover_letter_body(doc, paragraph, after_pt=8.5)
        sign_off = _add_cover_letter_body(doc, content.sign_off.strip(), after_pt=2.0)
        sign_off.paragraph_format.space_before = Pt(6.0)
        sign_off.paragraph_format.keep_with_next = True
        if header.full_name.strip():
            sig = doc.add_paragraph(style='Resume Body')
            sig_run = sig.add_run(header.full_name.strip())
            sig_run.bold = True
            sig_run.font.color.rgb = _CLASSIC_INK

        props = doc.core_properties
        props.title = 'Cover Letter'
        props.author = 'Resume_Assistant'
        props.comments = 'Evidence-bound cover letter (classic layout). Human review required.'
        return doc

    spec = resolve_compact_tier(0)

    section = doc.sections[0]
    section.page_width = width
    section.page_height = height
    section.top_margin = Inches(spec['top_margin_in'])
    section.bottom_margin = Inches(spec['bottom_margin_in'])
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)
    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)

    build_styles(doc, compact_tier=0)

    header = artifact.header
    content = artifact.content
    if header.full_name.strip():
        _add(doc, header.full_name.strip(), 'Resume Name')
    _render_contact_header(doc, header.contact_lines)
    doc.add_paragraph('', style='Resume Body')
    _add_cover_letter_body(doc, content.salutation.strip(), after_pt=10.0)
    for paragraph in _cover_letter_paragraphs(artifact):
        if paragraph:
            _add_cover_letter_body(doc, paragraph)
    _add_cover_letter_body(doc, content.sign_off.strip(), after_pt=0.0)
    if header.full_name.strip():
        _add(doc, header.full_name.strip(), 'Resume Body')

    props = doc.core_properties
    props.title = 'Cover Letter'
    props.author = 'Resume_Assistant'
    props.comments = 'Evidence-bound cover letter. Human review required.'
    return doc


def render_cover_letter_docx_bytes(
    artifact: CoverLetterArtifact,
    page_size: str = DEFAULT_PAGE_SIZE,
    *,
    template: str = DEFAULT_TEMPLATE,
) -> bytes:
    document = build_cover_letter_document(artifact, page_size, template=template)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _write_atomic_private_bytes(target_path: Path, payload: bytes) -> None:
    tmp_name = None
    fd = None
    parent = target_path.parent
    try:
        for _ in range(32):
            candidate = parent / f'.resume-pdf-{secrets.token_hex(16)}.tmp'
            try:
                fd = os.open(
                    candidate,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, 'O_CLOEXEC', 0),
                    0o600,
                )
            except FileExistsError:
                continue
            tmp_name = candidate
            break
        if fd is None or tmp_name is None:
            raise OSError('Could not create a temporary PDF output file.')
        handle = os.fdopen(fd, 'wb')
        fd = None
        with handle:
            handle.write(payload)
        os.replace(tmp_name, target_path)
        tmp_name = None
    finally:
        if fd is not None:
            os.close(fd)
        if tmp_name is not None:
            try:
                tmp_name.unlink()
            except FileNotFoundError:
                pass


def pdf_page_count(data: bytes) -> int:
    """Check Writer's classic, flat page tree. Reject unknown layouts."""
    def require(condition):
        if not condition:
            raise PdfRenderError('LibreOffice produced an invalid or indeterminate PDF.')

    def number(pattern, source):
        values = re.findall(pattern, source)
        require(len(values) == 1 and len(values[0]) <= 10)
        return int(values[0])

    require(re.match(rb'%PDF-1\.[0-7]\s', data))
    offset = number(rb'startxref\s+(\d+)\s+%%EOF\s*\Z', data)
    table, separator, trailer = data[offset:].partition(b'trailer')
    require(separator and table.startswith(b'xref'))
    rows = table.splitlines()
    size = number(rb'/Size\s+(\d+)\b', trailer)
    require(len(rows) == size + 2 and size >= 4 and rows[1].split() == [b'0', str(size).encode()])
    require(b'/Prev' not in trailer and b'/Encrypt' not in trailer)

    def obj(index):
        require(0 < index < size)
        entry = rows[index + 2]
        require(re.fullmatch(rb'\d{10} 00000 n *', entry))
        start = int(entry[:10])
        prefix = f'{index} 0 obj'.encode()
        require(start < offset and data.startswith(prefix, start))
        stop = data.find(b'endobj', start, offset)
        require(stop > start)
        return data[start + len(prefix):stop].strip()

    catalog = obj(number(rb'/Root\s+(\d+)\s+0\s+R\b', trailer))
    require(re.match(rb'<<\s*/Type\s*/Catalog\b', catalog))
    parent = number(rb'/Pages\s+(\d+)\s+0\s+R\b', catalog)
    tree = obj(parent)
    require(re.match(rb'<<\s*/Type\s*/Pages\b', tree))
    count = number(rb'/Count\s+(\d+)\b', tree)
    kids = re.findall(rb'/Kids\s*\[([^]]*)\]', tree)
    require(count > 0 and len(kids) == 1)
    fields = kids[0].split()
    require(len(fields) == count * 3 and len(set(fields[::3])) == count)
    for i in range(0, len(fields), 3):
        require(fields[i+1:i+3] == [b'0', b'R'] and re.fullmatch(rb'[1-9]\d{0,9}', fields[i]))
        page = obj(int(fields[i]))
        require(re.match(rb'<<\s*/Type\s*/Page\b', page))
        require(number(rb'/Parent\s+(\d+)\s+0\s+R\b', page) == parent)
        stream = obj(number(rb'/Contents\s+(\d+)\s+0\s+R\b', page))
        header, marker, body = stream.partition(b'stream\n')
        require(marker and body.endswith(b'endstream'))
        length = number(rb'/Length\s+(\d+)\b', header)
        if re.search(rb'/Length\s+\d+\s+0\s+R\b', header):
            length = number(rb'^(\d+)$', obj(length))
        require(length > 0 and body[length:] in (b'endstream', b'\nendstream'))
        content = body[:length]
        if b'/Filter' in header:
            require(re.search(rb'/Filter\s*/FlateDecode\b', header))
            decoder = zlib.decompressobj()
            try:
                content = decoder.decompress(content, 16 * 1024 * 1024)
            except zlib.error:
                raise PdfRenderError('LibreOffice produced corrupt PDF page data.') from None
            require(decoder.eof and not decoder.unused_data)
        require(content.strip())
    return count


def extract_pdf_link_uris(data: bytes) -> list[str]:
    '''Extract active external /URI link annotation destinations from PDF bytes.'''
    uris: list[str] = []
    for match in re.finditer(rb'/URI\s*\(((?:\\.|[^\\)])*)\)', data):
        raw_uri = match.group(1)
        unescaped = re.sub(rb'\\([()\\])', rb'\1', raw_uri).decode('latin1', errors='replace')
        if unescaped and unescaped not in uris:
            uris.append(unescaped)
    return uris


def pdf_page_fill_ratios(data: bytes) -> list[float]:
    '''Estimate vertical page fill ratio [0.0, 1.0] per page from PDF page streams.

    Returns an empty list when a PDF lacks measurable text/drawing coordinates
    (for example minimal synthetic PDF stubs).
    '''
    try:
        offset_match = re.findall(rb'startxref\s+(\d+)\s+%%EOF\s*\Z', data)
        if len(offset_match) != 1:
            return []
        offset = int(offset_match[0])
        table, sep, trailer = data[offset:].partition(b'trailer')
        if not sep or not table.startswith(b'xref'):
            return []
        rows = table.splitlines()
        size_match = re.findall(rb'/Size\s+(\d+)\b', trailer)
        if len(size_match) != 1:
            return []
        size = int(size_match[0])
        if len(rows) != size + 2:
            return []

        def _obj(index: int) -> bytes:
            start = int(rows[index + 2][:10])
            prefix = f'{index} 0 obj'.encode()
            stop = data.find(b'endobj', start, offset)
            return data[start + len(prefix):stop].strip()

        root_m = re.findall(rb'/Root\s+(\d+)\s+0\s+R\b', trailer)
        catalog = _obj(int(root_m[0]))
        pages_m = re.findall(rb'/Pages\s+(\d+)\s+0\s+R\b', catalog)
        tree = _obj(int(pages_m[0]))
        kids = re.findall(rb'/Kids\s*\[([^]]*)\]', tree)[0].split()
        ratios: list[float] = []
        for idx in range(0, len(kids), 3):
            page = _obj(int(kids[idx]))
            mb = re.search(rb'/MediaBox\s*\[\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*\]', page)
            if not mb:
                mb = re.search(rb'/MediaBox\s*\[\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*\]', tree)
            if not mb:
                return []
            page_h = float(mb.group(4)) - float(mb.group(2))
            if page_h <= 0:
                return []
            contents_m = re.findall(rb'/Contents\s+(\d+)\s+0\s+R\b', page)
            if not contents_m:
                return []
            stream = _obj(int(contents_m[0]))
            hdr, marker, body = stream.partition(b'stream\n')
            if not marker:
                return []
            length_m = re.findall(rb'/Length\s+(\d+)\b', hdr)
            length = int(length_m[0])
            if re.search(rb'/Length\s+\d+\s+0\s+R\b', hdr):
                length = int(_obj(length))
            raw_stream = body[:length]
            if b'/FlateDecode' in hdr:
                decoder = zlib.decompressobj()
                raw_stream = decoder.decompress(raw_stream, 16 * 1024 * 1024)
                if not decoder.eof or decoder.unused_data:
                    return []
            text = raw_stream.decode('latin1', errors='ignore')
            # Track vertical text positions inside BT...ET blocks (y=0 bottom, y=page_h top),
            # ignoring full-page clip rectangles.
            ys: list[float] = []
            num_pat = r'[-+]?\d+(?:\.\d+)?'
            for bt_block in re.findall(r'(?:^|\n)BT\b(.*?)(?:^|\n)ET\b', text, re.S):
                cur_y = 0.0
                for token in re.finditer(
                    rf'(?:{num_pat}\s+){{4}}{num_pat}\s+({num_pat})\s+Tm'
                    rf'|{num_pat}\s+({num_pat})\s+T[dD]',
                    bt_block,
                ):
                    if token.group(1) is not None:
                        cur_y = float(token.group(1))
                    else:
                        cur_y += float(token.group(2))
                    if 0.0 < cur_y < page_h:
                        ys.append(cur_y)
            if not ys:
                return []
            top_margin_est = max(page_h - max(ys), 24.0)
            printable_h = max(page_h - 2.0 * top_margin_est, page_h * 0.75)
            used_h = max(0.0, max(ys) - min(ys) + 12.0)
            ratios.append(min(1.0, round(used_h / printable_h, 3)))
        return ratios
    except Exception:
        return []


def render_resume_pdf(
    resume: Optional[TailoredResumeArtifact],
    output_path: Path,
    *,
    page_size: str = 'LETTER',
    docx_path: Optional[Path] = None,
    converter_bin: Optional[str] = None,
    compact_tier: int = 0,
    template: str = DEFAULT_TEMPLATE,
) -> Path:
    '''Convert a tailored resume DOCX (existing or rendered) to PDF via LibreOffice.'''
    if docx_path is None:
        resolve_page_size(page_size)
        resolve_compact_tier(compact_tier)
        resolve_template(template)
    binary = find_pdf_converter(converter_bin)
    target_path = Path(output_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    if docx_path is not None:
        existing_docx = Path(docx_path)
        if not existing_docx.is_file():
            raise PdfRenderError(
                'Source DOCX file for PDF conversion could not be found.'
            )
    elif resume is None:
        raise PdfRenderError(
            'TailoredResumeArtifact is required when docx_path is omitted.'
        )

    temp_root = Path(tempfile.mkdtemp(dir=target_path.parent, prefix='.resume-pdf-'))
    try:
        temp_outdir = temp_root / 'out'
        temp_outdir.mkdir()
        if docx_path is not None:
            source_docx = Path(docx_path)
        else:
            source_docx = temp_root / 'resume.docx'
            _write_atomic_private_bytes(
                source_docx,
                render_docx_bytes(
                    resume, page_size=page_size, compact_tier=compact_tier, template=template,
                ),
            )

        # Writer is single-instance per user profile. Sharing the desktop
        # profile can hand the request to a starting/exiting process instead
        # of completing this export. The private temp tree owns both the
        # profile and the conversion, including on the very first invocation.
        command = [
            binary,
            f'-env:UserInstallation={(temp_root / "profile").as_uri()}',
            '--headless',
            '--nologo',
            '--nofirststartwizard',
            '--convert-to',
            'pdf',
            '--outdir',
            str(temp_outdir),
            str(source_docx),
        ]
        try:
            completed = subprocess.run(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                umask=0o077,
                timeout=PDF_CONVERSION_TIMEOUT_SECONDS,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise PdfRenderError('LibreOffice PDF conversion timed out.') from None
        except OSError:
            raise PdfRenderError('LibreOffice could not start the PDF conversion.') from None
        if completed.returncode != 0:
            raise PdfRenderError(
                f'LibreOffice PDF conversion failed (exit {completed.returncode}).'
            )

        produced_pdf = temp_outdir / f'{source_docx.stem}.pdf'
        if produced_pdf.is_symlink() or not produced_pdf.is_file():
            raise PdfRenderError('LibreOffice finished without producing a PDF.')
        pdf_bytes = produced_pdf.read_bytes()
        pdf_page_count(pdf_bytes)

        _write_atomic_private_bytes(target_path, pdf_bytes)
        return target_path
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)


def render_cover_letter_pdf(
    cover_letter: Optional[CoverLetterArtifact],
    output_path: Path,
    *,
    page_size: str = DEFAULT_PAGE_SIZE,
    docx_path: Optional[Path] = None,
    converter_bin: Optional[str] = None,
    template: str = DEFAULT_TEMPLATE,
) -> Path:
    '''Convert a cover-letter DOCX (existing or rendered) to PDF via LibreOffice.'''
    if docx_path is not None:
        return render_resume_pdf(
            None,
            output_path,
            page_size=page_size,
            docx_path=docx_path,
            converter_bin=converter_bin,
        )
    resolve_template(template)
    if cover_letter is None:
        raise PdfRenderError(
            'CoverLetterArtifact is required when docx_path is omitted.'
        )
    target_path = Path(output_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    temp_root = Path(tempfile.mkdtemp(dir=target_path.parent, prefix='.cover-letter-pdf-'))
    try:
        source_docx = temp_root / 'cover_letter.docx'
        _write_atomic_private_bytes(
            source_docx,
            render_cover_letter_docx_bytes(cover_letter, page_size=page_size, template=template),
        )
        return render_resume_pdf(
            None,
            target_path,
            page_size=page_size,
            docx_path=source_docx,
            converter_bin=converter_bin,
        )
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)
