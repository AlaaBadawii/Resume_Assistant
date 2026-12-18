# document-reliability · D06, D07, D09

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 4) under [Mission 02 Delegation](../../engineering/mission-02-delegation.md).
[Requirements](requirements.md) · [Validation](validation.md)

## Root-Cause Attribution

- **D07 (Lost PDF hyperlinks):** Isolated via DOCX → ODT → PDF controls on LibreOffice Writer 7.3.7.2. Writer imports `<w:hyperlink>` into ODT `<text:a>` correctly, **but omits PDF `/Subtype /Link` `/Annots` unless the hyperlink run carries `<w:rStyle w:val="Hyperlink"/>` referencing a defined `Hyperlink` character style** in `doc.styles`.
- **D06 (Entry splits):** Paragraph styles lacked `keep_together` and `widow_control`, and `_render_entry` left `keep_with_next=False` on all bullets, allowing 2–3 bullet education/experience/project entries to split mid-entry across pages.
- **D09 (Sparse final pages & font bloat):** Hardcoded `Calibri` is absent on Linux, causing LibreOffice to substitute wide `DejaVu Sans` (~15–20% wider), driving unnecessary line wraps and sparse 12–21% second pages; no PDF page-fill diagnostic existed.

## Implemented Fixes

1. `[done]` D07 · Defined `_ensure_hyperlink_style` (`Hyperlink` character style), attached `<w:rStyle w:val="Hyperlink"/>` + `w:history="1"` + safe URL-scheme enforcement in `add_hyperlink`, and added `extract_pdf_link_uris(data)`.
2. `[done]` D06 · Added `keep_together`, `widow_control`, atomic short-entry `keep_with_next` chaining, and safe long-entry flow (header + meta + first 2 bullets bound, remaining bullets flow cleanly) in `docx_renderer.py`.
3. `[done]` D09 · Added cached `resolve_render_font()` (selecting installed `Lato` on Linux instead of `DejaVu Sans` while keeping `Calibri` where installed), added `pdf_page_fill_ratios(data)`, and enriched `pipeline.py` overflow/sparse-final-page warnings without truncating content.
