# D06, D07, D09 · Document Reliability (Pagination, PDF Links, Font/Page-Fill)

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 4) · M3 · [Mission 02 Delegation](../../engineering/mission-02-delegation.md)
· [Approach](spec.md) · [Validation](validation.md)

| Requirement | Behavior | Acceptance |
|---|---|---|
| D06-R01 | Prevent detached headings and keep short logical entries (education, certifications, 1–3 bullet entries) atomic while allowing genuinely long entries to flow cleanly after header + first two bullets. | D06-AC1 · `keep_together` and `widow_control` set across heading/entry/bullet styles; short entries chain `keep_with_next` through their last bullet; long entries release after bullet 2. |
| D07-R01 | Preserve active clickable hyperlinks across both DOCX and LibreOffice-exported PDF for safe `http://`, `https://`, and `mailto:` targets. | D07-AC1 · Synthetic LinkedIn/GitHub/Portfolio URLs produce active `/Subtype /Link` `/URI (...)` PDF annotations across both A4 and Letter; unsafe schemes (`javascript:`, `file:`, `data:`) are rejected. |
| D09-R01 | Eliminate wide `DejaVu Sans` substitution via installed font resolution and provide deterministic final-page occupancy measurement and non-truncating sparse-page disclosure. | D09-AC1 · Native `Lato` (or installed fallback) embeds in LibreOffice PDFs without `DejaVuSans`; `pdf_page_fill_ratios` measures page occupancy and enriches overflow/sparse-page warnings without truncating content. |
