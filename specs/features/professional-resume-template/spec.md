# professional-resume-template · D10

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 5) under [Mission 02 Delegation](../../engineering/mission-02-delegation.md).
[Requirements](requirements.md) · [Validation](validation.md)

## Publication-Safe Design Specification (Derived from Reference Analysis)

Visual and geometric analysis of the owner-supplied Enhancv Classic reference PDF
(without retaining or publishing any personal content) established the following
design system for Resume Assistant's original `classic` template:

- **Page Geometry:** A4 (`210 × 297 mm`) and US Letter (`8.5 × 11 in`), single-column, zero tables (`len(document.tables) == 0`), balanced margins (`0.44 in` L/R, `0.38 in` T/B at tier 0; tightening smoothly at tiers 1–2).
- **Typography & Fallback:** Clean humanist sans-serif (`Lato` natively installed on Linux, falling back cleanly to `Calibri` → `Liberation Sans` → `Carlito` → `Arial`). Zero `DejaVuSans` substitution.
  - Candidate Name: `17.5 pt` bold `#111827`, left-aligned
  - Headline / Tagline: `9.8 pt` regular `#3E3E3E`, left-aligned
  - Contact Bar: `8.4 pt` left-aligned compact horizontal flow with active clickable links (`#1570D8` for URLs, `#3E3E3E` `mailto:` for email)
  - Section Headings: `9.5 pt` bold ALL-CAPS `#65696D` with subtle full-width bottom rule (`#B0B7BF`, `0.75 pt`), `keep_with_next = True`
  - Body / Bullets: `8.8 pt` `#3E3E3E` (tier 0) with `1.10` line spacing and crisp `0.16 in` / `-0.10 in` hanging bullet indentation
  - Dates / Locations / Subtitles: `8.3 pt` `#65696D`, right-aligned via right tab stop
- **Section Differentiation:**
  - **Technical Skills:** Stacked bold category label (`#111827`, `keep_with_next = True`) over middot-separated skills (`#3E3E3E`) at tier 0; auto-switches to compact inline `Category: skills` at tiers 1–2 before reducing body font sizes aggressively.
  - **Projects:** Bold dark title + right-aligned date + concise achievement bullets (D06 atomic short entries / flowing long entries).
  - **Experience:** 2-line structured header — bold dark role title + right-aligned location on line 1, bold accent-blue (`#1570D8`) organization + right-aligned dates on line 2.
  - **Education:** Compact single-line bold degree ` | ` institution + right-aligned dates (`keep_together = True`).
  - **Certifications & Training:** Bold accent-blue (`#1570D8`) credential title over muted slate (`#65696D`) issuer/status/dates subtitle.
  - **Languages:** Single-line horizontal presentation (`Language` bold `#111827` + `(Proficiency)` muted `#65696D`).
- **Cover Letter Branding (`template='classic'`):** Matching left-aligned header (`16 pt` bold name, compact clickable contact bar, thin divider rule), comfortable `0.70 in` L/R and `0.65 in` T/B margins, `10 pt` Lato `#3E3E3E` body at `1.18` line spacing, bold signature name.

## Compatibility & Interface Separation

- `DEFAULT_TEMPLATE = 'executive'` preserves 100% backward compatibility with all existing API callers, CLI/UI defaults, and regression tests.
- Making `'classic'` the application default or adding CLI/UI template-selector controls is intentionally separated for owner decision after visual review of the Stage 6 gallery.
