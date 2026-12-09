# Compact scoring correction

Status AWAITING SPECIFICATION APPROVAL. Parent M1, follow-up to accepted and
integrated evidence-selection-remediation. See [requirements](requirements.md)
and [validation](validation.md). No sequence override is required: governance and
the inherited implementation are now accepted and integrated; Finding 01 remains.

Branch `feature/compact-scoring-correction-spec`; baseline `279a0aae8215bad1468bcd52b7618fc70961ad3d`,
verified remote main after [PR #2](https://github.com/AlaaBadawii/Resume_Assistant/pull/2).
The baseline tree equals accepted 52f361c. Unsafe local main c26b020 and original
feature 8671b71 are excluded from its ancestry. All inherited application changes
are accepted within the owner's exact 52f361c scope, with recorded limitations.

## Observed implementation and gap

`section_planner._compact_projects` currently maximizes other-hit group count
at tier four. It computes existing entry ranks and final-cap outcomes already.
`section_plan.PlanningMetadata` permits only 2.0.0/2.1.0; build/restore dispatch
and pipeline cache checks bind policy separately from budgets. `compact_selection`
uses exact enumeration up to 10,000 combinations and at most 10,000 swap
candidates in bounded search. Tests in `test_compact_coverage.py` cover coverage,
search limits, policy substitution and determinism, but the historical oracle
failed to establish the full rank-0–3 priority objective. Finding 01 documents
the reproducible one-slot counterexample. No correction is implemented.

## Proposed approach

Keep the historical evaluator for 2.1.0. Add explicit policy dispatch so fresh
compact builds use proposed 2.1.1 and restored plans use their recorded evaluator.
In the corrected evaluator replace tier four with the negated ascending sorted
retained-entry rank tuple, or empty tuple if projects are removed by the final
cap. Preserve other score tiers, lexical witnesses, budgets and grouping.
Keep historical other-hit bookkeeping where 2.1.0 requires it.

Update supported policy metadata and build/restore dispatch in section_plan and
section_planner. Ensure pipeline requested-policy cache checks and CLI review
remain consistent. Reuse compact_selection search machinery without changing
approved limits. Document old-reader rejection of new policy as a compatibility
limit. A source-only score replacement would break replay and is rejected.
A binary other/background interpretation would require a separate plan amendment.

## Ordered proposed tasks

All implementation tasks are NOT STARTED and unauthorized until owner approval.

1. Resolve scoring/policy decisions and confirm bounded scope (all CSC requirements).
2. Add independent rank-tuple oracle and Finding 01 regression, including final-cap
   and exact/forced-bounded cases (CSC-R01/R02/R05).
3. Implement corrected evaluator and distinct build/restore policy dispatch with
   historical replay fixtures retained (CSC-R01/R02/R03).
4. Verify requested-policy cache separation and downstream source validation
   across CLI/resume/letter consumers (CSC-R03/R04).
5. Run focused and isolated synthetic regression gates, record per-AC results,
   runtime/gaps and limitations; reevaluate five private scenarios only within
   confirmed local data authority (all requirements).
6. Hand off unstaged/uncommitted changes for local review, then explicit $push,
   independent review, final owner acceptance and separate merge authorization.

Risks: historical replay drift, final-cap mis-scoring, old reader rejection,
cache collisions and bounded-search gaps. No acceptance criterion may be replaced
by historical passing counts. Historical plan/tasks/verification remain intact.
