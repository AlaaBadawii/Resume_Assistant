# Compact project selection

**IMPLEMENTED — AWAITING REVIEW. Requirements and implementation authorization remain approved. Independent review confirmed publication. Final owner acceptance is pending resolution of the scoring conformance question.**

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
