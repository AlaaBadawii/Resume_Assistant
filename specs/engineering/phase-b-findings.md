# Phase B findings · 2026-12-17

Source records are [B2](../features/compact-document-usability/validation.md)
and [B3](../features/workflow-cache-acceptance/validation.md). Only D01 and
D02 are confirmed application defects. Both are high severity, unresolved
and block B4. The owner supplied D03–D10 for investigation. Observed output
symptoms alone do not locate their cause. Live-model behavior is untested.

| ID | Finding and evidence | Next investigation or decision |
|---|---|---|
| D01 | Repeated letters overwrite successful exports. Late failure leaves mixed files without adequate disclosure. | [Isolate letter attempts](../features/letter-export-isolation/spec.md) — IMPLEMENTED — AWAITING LOCAL REVIEW on `fix/letter-export-isolation`; remains open until accepted, integrated, and B3 retested. |
| D02 | Privacy projection removed a domain-shaped course-title component in four resumes. | [Protect title integrity](../features/course-title-integrity/spec.md) without relaxing privacy. |
| D03 | Table headers without corresponding values | Trace a synthetic header and data row through extraction, cell coordinates, planning, drafting and rendering. Identify where the value disappears. |
| D04 | Numerical evidence loses contextual meaning | Compare units, baseline, historical date, measured versus estimated status and project membership from source through selected claims. Check drafting omissions separately from rendering. |
| D05 | Raw metadata appears as achievement bullets | Compare extracted labels, planner eligibility and deterministic bullet choices. Check title, date and status placement before judging future model output. |
| D06 | Education and experience entries split across pages | Check entry identity, paragraph grouping and Writer pagination at both sizes. Distinguish an intentional continuation from a detached heading. |
| D07 | Inactive PDF links despite DOCX targets | Synthetic conversion controls reproduced the symptom. Isolate converter configuration and viewer behavior. Owner decides whether active PDF links are required. |
| D08 | Insufficient role-specific selection | Compare lexical match coverage, ranking, budget exclusions and drafted subset on controlled jobs. Hold evidence fixed across roles. |
| D09 | Sparse or unnecessary second pages | Compare complete-entry selection on identical plans before changing fit tiers. Check overflow warnings and final-page use. |
| D10 | Typography and professional presentation | Evaluate font substitution, visual hierarchy and reading comfort across viewers against the [design objective](../roadmap.md). |

For each observation retain a private example, expected result, first divergent
stage and owner disposition. Prefer synthetic reproduction. Propose further
work only after attribution and scope review. Keep private examples outside Git.
