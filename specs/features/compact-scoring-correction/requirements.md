# Compact scoring correction requirements

Status AWAITING SPECIFICATION APPROVAL. Parent M1; follow-up to
[evidence-selection-remediation](../evidence-selection-remediation/spec.md).
The owner accepted the current implementation at 52f361c, including its known
Finding 01. Acceptance does not resolve that finding or approve this correction.

## Proposed behavior and acceptance

| ID | Proposed requirement | Acceptance criterion |
|---|---|---|
| CSC-R01 | After complete required, partial-required-component and complete preferred coverage tie, compare ascending sorted minimum existing evidence priorities for retained project entries; prefer lower values. Preserve subsequent primary-tier and source-order tie breakers. | CSC-AC01: Finding 01 selects Project 1 under corrected policy; independent tuple oracle covers ranks 0–3, overlapping citations, duplicate contexts and ties. |
| CSC-R02 | Score entries surviving final section caps; fixed retained sections contribute to higher coverage tiers. Preserve grouping, eligibility, provenance, caps and accounting. | CSC-AC02: zero/full project caps, removed projects, fixed sections, final-cap conflicts and corruption cases pass. |
| CSC-R03 | Introduce a distinct corrected policy, proposed 2.1.1. Replay 2.0.0 and published 2.1.0 unchanged; unknown policies fail closed. Keep plan schema 2.0.0. | CSC-AC03: serialized historical plans replay and reject substituted identities; corrected plans validate against original sources. |
| CSC-R04 | Explicit compact requests use the corrected policy after approval; noncompact behavior remains 2.0.0. Requested policy and effective budgets govern cache reuse. | CSC-AC04: equal-budget historical/corrected cache misses; same-policy reuse; CLI, resume and letter handoffs retain validation. |
| CSC-R05 | Exact and bounded search share the approved objective and existing limits. Bounded search retains a result at least as good as its historical seed under that objective. | CSC-AC05: exact oracle equality; forced bounded tests, seed floor, determinism/hash seeds and limit/runtime evidence. No global-optimum claim for bounded search. |

No extraction/matching changes, schema migration, new dependencies, semantic
claims, private provider calls, canonical regeneration, document layout or UI
redesign belong here. Preserve original match citations and all existing privacy
and mandatory human-review contracts. Coverage is not semantic entailment,
readability or submission readiness.

## Owner decisions

1. Approve the full-priority-vector interpretation above (recommended because it
   matches the original approved plan and addresses the counterexample).
2. Approve distinct policy 2.1.1 with preserved 2.0.0/2.1.0 replay (recommended to
   avoid silently changing published deterministic artifacts).
3. Approve the complete requirements, approach and tasks before implementation.
   Private scenario reevaluation needs confirmed local data scope; no current
   authorization for external transmission or canonical regeneration is inferred.
