# Phase B findings · 2026-12-17

Source records are [B2](../features/compact-document-usability/validation.md)
and [B3](../features/workflow-cache-acceptance/validation.md). Only D01 and
D02 are confirmed application defects. Both are high severity, unresolved
and block B4. The owner supplied D03–D10 for investigation. Observed output
symptoms alone do not locate their cause. Live-model behavior is untested.

| ID | Finding and evidence | Next investigation or decision |
|---|---|---|
| D01 | Repeated letters overwrite successful exports. Late failure leaves mixed files without adequate disclosure. | [Isolate letter attempts](../features/letter-export-isolation/spec.md) — INTEGRATED via PR #7 (`958b14c506ddc3aeba683f53c85882a6d9b80001`); revalidate in Stage 6 B3 retest. |
| D02 | Privacy projection removed a domain-shaped course-title component in four resumes. | [Protect title integrity](../features/course-title-integrity/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 1; whole-record omission + `credential_title_omitted` warning; revalidated in Stage 6). |
| D03 | Table headers without corresponding values | [Evidence presentation integrity](../features/evidence-presentation-integrity/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 2; structural row-0 header suppression + column-label pairing + warnings). |
| D04 | Numerical evidence loses contextual meaning | [Evidence presentation integrity](../features/evidence-presentation-integrity/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 2; structured metric column labels including Benchmark/Holdout/Verification preserved at projection + prompt rules). |
| D05 | Raw metadata appears as achievement bullets | [Evidence presentation integrity](../features/evidence-presentation-integrity/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 2; internal tracking/visibility metadata filtered at projection + prompt hygiene + `metadata_only_bullet` warning). |
| D06 | Education and experience entries split across pages | [Document reliability](../features/document-reliability/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 4; `keep_together`/`widow_control` + atomic short entries + safe long-entry flow). |
| D07 | Inactive PDF links despite DOCX targets | [Document reliability](../features/document-reliability/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 4; defined `Hyperlink` character style + `<w:rStyle w:val="Hyperlink"/>` restores active PDF `/URI` links across 32/32 A4/Letter PDFs). |
| D08 | Insufficient role-specific selection | [Role-specific selection](../features/role-specific-selection/spec.md) — Projection `matched_skills` & prompt rules IMPLEMENTED — AWAITING LOCAL REVIEW; versioned **Planner Policy `2.2.0`** PROPOSED — AWAITING OWNER APPROVAL (`2.0.0`/`2.1.0`/`2.1.1` preserved). |
| D09 | Sparse or unnecessary second pages | [Document reliability](../features/document-reliability/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 4; native `Lato` font eliminates `DejaVu Sans` bloat + `pdf_page_fill_ratios` non-truncating sparse-page disclosure). |
| D10 | Typography and professional presentation | [Professional resume template](../features/professional-resume-template/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW (Mission 02 Stage 5; Enhancv-Classic-inspired `classic` resume & cover-letter template with `executive` retained as default fallback; controlled Stage 6 gallery prepared for owner decision). |

For each observation retain a private example, expected result, first divergent
stage and owner disposition. Prefer synthetic reproduction. Propose further
work only after attribution and scope review. Keep private examples outside Git.
