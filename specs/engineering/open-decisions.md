# Material owner decisions

[PRs #4 and #5 and B1](../../docs/PROJECT_STATUS.md) supersede earlier
scoring, integration and initial regeneration questions. The owner approved
the full-vector correction and distinct 2.1.1 policy on 2026-12-10.
[Scoring history](../features/compact-scoring-correction/spec.md) remains
applicable to 2.0.0 and 2.1.0 replay. B1 supersedes partial acceptance
of the earlier source validation.

- [D01](../features/letter-export-isolation/spec.md) · **Integrated via PR #7 (`958b14c506ddc3aeba683f53c85882a6d9b80001`):**
  Owner approved retaining the first export under `run_dir`, reserving
  exclusive private child directories (`cover-letter-attempts/attempt*`) for
  subsequent attempts, preserving preparation reuse and prior/partial exports,
  and surfacing safe partial-output notices. Revalidate in Mission 02 Stage 6.
- [D02](../features/course-title-integrity/spec.md) · **Decided & Implemented (2026-12-17, Mission 02):**
  Owner selected safe whole-record omission with an explicit local warning when
  privacy projection cannot preserve a legitimate credential title without
  violating the existing outbound privacy boundary. Future local title
  restoration remains documented only as an unimplemented option awaiting separate authorization if desired.
- [D08 Planner Policy `2.2.0`](../features/role-specific-selection/spec.md) · **Proposed (2026-12-17, Mission 02):**
  Decide whether to authorize implementing versioned Planner Policy `2.2.0`
  (entry-own skill coverage scoring independent of `technical-skills` saturation)
  while preserving `2.0.0`/`2.1.0`/`2.1.1` historical replay.
- [D10 Default Template Selection](../features/professional-resume-template/spec.md) · **Awaiting Owner Visual Review (2026-12-17, Mission 02):**
  Review the Stage 6 private comparison gallery (`executive` vs `classic`) and
  decide whether to keep `executive` as default with opt-in `classic` or promote
  `classic` to default with a CLI/UI template selector.
- [D03–D10](phase-b-findings.md) · Adjudicate Stage 6 gallery and B2/B3 retest
  evidence to record B2 visual acceptance and formal B3 workflow acceptance before B4.
- Decide whether to authorize a separate permissions review of historical
  processed files. No permission changes are included here.
- Keep earlier history containment separate from this documentation handoff.

| Decision | Evidence and recommended next action |
|---|---|
| Historical privacy | Prior published fixture/marker exposure remains unresolved. Scope containment and any historical cleanup separately. No remote rewrite is authorized. |
| Private quality trials | Owner chooses endpoint and outbound scope separately for resume/letter trials. Include supplemental resume skill evidence in that decision. |
| Readiness measures | Owner defines acceptable correction burden, usability and repeat-use targets for M5. |
| Expansion | Interactive correction, tracking storage, target audience, career-copilot ordering and public release criteria need later decisions. |

This record owns unresolved cross-cutting decisions. The corresponding feature
documents retain their requirement-specific decision history.
