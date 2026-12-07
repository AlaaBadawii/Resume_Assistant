# Technical plan for owner review

## Evidence and selection

In matching.py, reuse the existing lexical rules to enumerate qualifying records for supported components. Preserve first-hit matcher output. In section_planner.py intersect those records with actual destination eligibility, retaining component identity and all original citations. For a requested language and level, require the existing same-record witness. Keep excluded preamble, identity, contact and structural records out. Use one evidence index for scoring and review.

Keep existing grouping and non-project choices. For each candidate combination of k whole projects, where k is the smaller of the effective cap and eligible group count, evaluate the existing final section-cap rule. Score the union of eligible records surviving across **all retained sections**. Cache per-group coverage masks and fixed non-project contributions. Materialize the full plan only for the winner. Preserve the existing output order and final skill filtering. Representation means eligible selected evidence, including when a label is absent from the skills list.

Compare scores lexicographically. Count a fully supported required skill only when all its supported components are represented. Next count distinct represented supported components of catalog-partial required skills. Next count fully represented supported preferred skills. Use the existing normalized skill identity within each tier so duplicate contexts cannot earn extra credit; retain every original association in review and never combine incompatible contexts. For remaining categories compare the sorted existing other-match/background priorities of the retained project entries, then prefer more primary entries, then the lexicographically earliest source ordinals. Report partial preferred coverage without upgrading it. Preserve the existing background ordering when there is no positive overlap.

## Search guarantee and cost

Propose exact enumeration when C(n,k) ≤ 10,000. The verified pool needs C(23,3) = 1,771 comparisons. Streaming combinations avoids storing every subset. Taking the best complete score guarantees the optimum for this objective with fixed non-project decisions and existing caps. It makes no global claim about changing other sections or the quality of prose.

Above the threshold, seed with the legacy selection and a deterministic greedy selection, keep the better complete score, then evaluate single-group swaps in source order with a fixed budget of 10,000 swap evaluations. Retain the best seen; stop on convergence or exhaustion. This bounds refinement work and cannot score below the legacy seed. Greedy alone can miss complementary groups; unrestricted enumeration can grow combinatorially. A bounded search may miss the optimum. Label its omissions as selection outcomes and reserve claims of impossibility for independently demonstrated constraints. Benchmark both branches before accepting the proposed limit.

## Policy, compatibility and cache

Propose extending the existing planning_metadata.planner_version discriminator in section_plan.py from 2.0.0 to also accept 2.1.0. Keep plan schema 2.0.0 and historical defaults. No budget flag, alternate citation field or new persisted claim is needed. The discriminator must change because identical serialized budgets can arise from different requests and validate_result rebuilds policy decisions. Older readers may reject new plans. Unknown versions fail closed.

In cli.py and pipeline.py carry the explicit compact preset from the CLI, UI request or programmatic call to plan creation. Direct planner calls without explicit compact intent retain legacy behavior. For historical inspection/replay dispatch from the stored version, including old compact plans. For requested-run cache reuse compare requested policy with stored policy **before** replay, alongside existing JD, budget, source SHA and generation checks. A mismatch is a cache miss. Preserve the extraction cache and legacy schema-1 inspection/replanning boundaries.

## Local review surface

Propose a read-only CLI review command accepting the plan, match, job analysis and candidate publication. Validate the artifact set under the stored policy, then display a local row per requirement/component with catalog status, eligible and selected counts, original and selected evidence references, and omission reasons derived from final accounting. Distinguish no eligible record, group budget and final section cap. Use stable local references without printing resume text or contact details. No report is persisted by default; no provider call or UI change is needed. Keep required-skill associations in the plan bound to the matcher's original citations.

## Engineering decisions for approval

Approve or amend the 10,000-combination cutoff and bounded fallback, the proposed 2.1.0 discriminator and older-reader limitation, and the CLI review surface. Confirm that partial preferred components are reviewable without an additional scoring tier and that normalized duplicate skills count once while distinct contexts remain auditable. Main risks are combinatorial cost, double-counted coverage, loss of qualification context, and replay under the wrong policy. The tasks below make each observable before acceptance.

The owner approved this plan, both 10,000 limits, performance and coverage-gap benchmarking, compact policy 2.1.0, local CLI review, normalized duplicate counting with auditable contexts, and partial preferred review without another scoring tier.
