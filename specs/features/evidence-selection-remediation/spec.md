# Compact project selection

Current status: INTEGRATED at 279a0aa following full owner acceptance of 52f361c on 2026-12-10, with Finding 01 explicitly unresolved. Correction is a separate [proposed package](../compact-scoring-correction/spec.md), awaiting approval. Earlier status/acceptance wording below is historical and superseded only within the accepted published scope.

**CHANGES REQUESTED. Original requirements and implementation authorization remain approved. Independent review identified a scoring conformance difference. Final acceptance awaits the owner correction/version decision and subsequent review.**

## Problem and value

The verified compact multimodal plan used all three project slots yet omitted evidence for both supported skills. Two intact eligible projects would cover both. In two other scenarios the matcher's first citation was unmapped, although suitable evidence survived elsewhere. The owner needs a coherent plan and a local explanation of what the final selection actually represents. The investigation and Master validation records remain the comparison baseline.

## Requirements

1. Apply the new preference only when compact planning is explicitly requested. Preserve noncompact behavior. Identify historical and new policies independently of resolved budgets so saved plans can be validated under their originating policy.
2. Compare project combinations by overall representation, in this order: complete distinct supported required skills, supported components of partially supported required skills, distinct supported preferred skills, existing relevance treatment for other categories, primary source tier, then original source order. Preserve partial and complete statuses. Repeated mentions and filler add no credit.
3. Use eligible alternatives only for already supported components under the approved lexical and co-location rules. Keep the original match and its citations intact. Preserve group membership, factual qualifiers, output order, source identity, caps, exclusion accounting, deterministic execution, and source-aware validation.
4. Derive a reproducible local review from validated inputs and final selections. Distinguish catalog support, eligible evidence, selected evidence, and omissions. Preserve privacy and mandatory human review. New persisted skill claims, changes to matching or extraction, live generation, and canonical regeneration are outside scope.

## Acceptance criteria

| ID | Required evidence |
|---|---|
| AC-01 | Both demonstrated multimodal skills have eligible final evidence at the existing three-project cap. |
| AC-02 | Compare combinations across varied synthetic pools with an independent oracle. Cover complementary groups, later secondary groups, split compounds, overlap, priority conflicts, repeated terms and filler. State optimality and limits. |
| AC-03 | Show the original unmapped citation and a separately attributed eligible selected alternative. Reject contact, administrative, heading-only and false token matches. |
| AC-04 | Unsupported components gain no credit. Preserve partial status, language-level co-location and low-overlap behavior. |
| AC-05 | All effective caps hold, including zero. Explain the omission when two disjoint required groups compete for one slot. |
| AC-06 | Preserve whole groups, order, qualifiers, provenance and exactly one outcome per record. Reject tampered selections and mismatched sources. |
| AC-07 | Identical inputs, policy and settings give equivalent decisions and review output across runs and hash seeds, including ties. |
| AC-08 | Historical and noncompact plans replay correctly. Equal budgets cannot cause cross-policy cache reuse. Existing consumers and approved workflows retain regression coverage. |
| AC-09 | Compare all five private scenarios against the recorded baseline for status, eligible/selected support, omissions, groups, utilization and validation. Explain gains and regressions. |
| AC-10 | Report planning coverage separately from claim accuracy, readability and submission readiness. |


## Current entry package and proposed correction

Parent milestone M1. This document retains the original approved specification.
[requirements.md](requirements.md) is the current consolidated behavior entry,
and [validation.md](validation.md) maps the retained historical evidence and
future correction checks. The [approved plan](plan.md) and [tasks](tasks.md)
remain the detailed implementation history.

Current stage is CHANGES REQUESTED. Finding 01 in verification.md establishes a
material mismatch. Proposed technical change is to compare the ascending sorted
existing entry priorities after the first three coverage tiers, with primary
tier and source order following. For the maximization score negate that vector.
Evaluate retained entries after the final cap. Preserve 2.1.0 replay with a
distinct corrected policy discriminator, provisionally 2.1.1. This contract
change requires owner approval.

Proposed next tasks, all NOT STARTED and unauthorized for implementation here.

1. Obtain owner interpretation and version decision.
2. Add counterexample and independent tuple-oracle regressions.
3. Implement corrected score and historical policy dispatch without altering
   lexical rules, schema 2.0.0, grouping, budgets or source bindings.
4. Verify requested-policy cache separation, review output and historical replay.
5. Execute focused/full synthetic gates and authorized isolated private comparisons.
6. Present local checkpoint for review, then follow controlled publication.

Affected interfaces remain section_planner, section_plan, compact_selection,
CLI and pipeline. Risks include replay drift, old reader rejection and final-cap
mis-scoring. Validation must independently compare the approved objective.
