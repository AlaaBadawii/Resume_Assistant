# Compact selection requirements

Parent M1. Original approved behavior and AC-01 through AC-10 remain in
[spec.md](spec.md). The approved plan is retained in [plan.md](plan.md).
This consolidation supplies a new-agent entry without changing approved scoring.

| ID | Behavior and acceptance trace |
|---|---|
| ESR-R01 | Change selection only on explicit compact intent, preserve noncompact and historical replay. AC-08. |
| ESR-R02 | Required complete skill coverage, partial required components, preferred complete coverage, existing remaining-category priorities, primary tier and source order govern selection in that order. AC-01,02,04,07. |
| ESR-R03 | Use only eligible lexical witnesses, preserve original citations, grouping, caps, provenance and accounting. AC-03,04,05,06. |
| ESR-R04 | Derive local coverage review from validated sources and final selection. Preserve uncertainty and human quality review. AC-09,10. |

Input analysis/match/plan schema 2.0.0 and catalog schema 3.0.0 remain inherited.
Unsupported components gain no credit. Missing or inconsistent source bindings,
unknown policies and tampered selections fail closed.
No new persisted skill claims, semantic matching, schema redesign or canonical
regeneration belongs to this feature.

## Pending correction decision

Finding 01 proves ESR-R02 conformance is incomplete. The full existing-priority
vector correction and distinct policy identity are proposals awaiting owner
approval. Requirements approval for the original feature does not approve this
material compatibility change. Existing published policy 2.1.0 must remain
interpretable unless the owner explicitly changes that contract.
