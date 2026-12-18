# D10 · Professional Resume & Cover-Letter Template (`classic`)

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 5) · M3 · [Mission 02 Delegation](../../engineering/mission-02-delegation.md)
· [Design Spec & Approach](spec.md) · [Validation](validation.md)

| Requirement | Behavior | Acceptance |
|---|---|---|
| D10-R01 | Provide an original Enhancv-Classic-inspired single-column professional template (`classic`) for resumes and cover letters with zero layout tables and machine-readable reading order. | D10-AC1 · Left-aligned name/headline/contact bar, clickable DOCX & PDF links (`https://` + `mailto:`), slate section headings with rules, categorized skills, differentiated Experience/Projects/Education/Certifications/Languages, and matching cover-letter branding across A4 and Letter. |
| D10-R02 | Preserve the existing `executive` template as default and compatible fallback without breaking existing rendering APIs or tests. | D10-AC2 · `template='executive'` remains `DEFAULT_TEMPLATE`; invalid template names raise `DocxRenderError`; all existing renderer and compact-tier tests pass unmodified. |
| D10-R03 | Use predictable installed humanist sans-serif typography (`Lato` → `Calibri` → `Liberation Sans` → `Arial`) and avoid candidate-specific hardcoding. | D10-AC3 · Rendered PDFs embed `Lato` cleanly without `DejaVuSans` substitution; zero candidate-specific fixtures or personal content in source/tests/docs. |
