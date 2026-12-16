# Compact scoring correction

Status **AWAITING FINAL ACCEPTANCE** at [af30936](https://github.com/AlaaBadawii/Resume_Assistant/commit/af30936f7d78781ee4a0fa640cdfa4fc621e6a0f) (verified 2026-12-12). See executed [validation](validation.md). Parent M1, follow-up to accepted and
integrated evidence-selection-remediation. See [requirements](requirements.md)
and [validation](validation.md). No sequence override is required: governance and
the inherited implementation are accepted and integrated. The owner reports independent APPROVE WITH NON-BLOCKING OBSERVATIONS for af30936. Earlier handoff acceptance was recorded while review was pending. Explicit final feature acceptance is unconfirmed. The earlier audit inferred acceptance from these separate events; this clarification supersedes that inference. Final acceptance, separate merge authorization and verified integration remain pending. The pinned review link and observation details remain outstanding. Earlier checkpoint text below retains its historical scope.

Branch `feature/compact-scoring-correction-spec`; baseline `279a0aae8215bad1468bcd52b7618fc70961ad3d`,
verified remote main after [PR #2](https://github.com/AlaaBadawii/Resume_Assistant/pull/2).
The baseline tree equals accepted 52f361c. Unsafe local main c26b020 and original
feature 8671b71 are excluded from its ancestry. All inherited application changes
are accepted within the owner's exact 52f361c scope, with recorded limitations.

## Implementation checkpoint — 2026-12-10

The owner approved the full package and local-only private reevaluations on
2026-12-10. Implementation branch `feature/compact-scoring-correction` starts at
verified remote main `532023a228c0dd1622455c5f3c7b52547f2f63ec` (PR #3 merge).
Initial index/worktree clean; no pre-existing owner modifications.

The schema-2 metadata now supports 2.1.1. Fresh explicit compact builds use it;
restored 2.1.0 plans dispatch to the unchanged historical scorer. Pipeline/CLI
consume the updated exported constant, so no caller edits were necessary.

Tasks 1–5 completed: approved decisions recorded; rank-tuple oracle and frozen
synthetic baseline fixture added; corrected scorer/version dispatch implemented;
cache/replay/consumer checks run; five private comparisons completed locally.
Task 6 is this unstaged/uncommitted local-review handoff. Publication, independent
review, final acceptance and integration remain pending.

## Original pre-implementation investigation and approved plan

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

The original task list below was approved on 2026-12-10. Completion is recorded above; original investigation wording describes the baseline, not the revised implementation.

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
