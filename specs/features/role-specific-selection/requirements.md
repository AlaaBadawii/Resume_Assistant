# D08 · Role-Specific Content Selection

LOCAL TECHNICALLY VERIFIED (within existing 2.0.0/2.1.1 contracts; Policy 2.2.0 PROPOSED) · M3 · [Mission 02 Delegation](../../engineering/mission-02-delegation.md)
· [Approach & Policy 2.2.0 Proposal](spec.md) · [Validation](validation.md)

| Requirement | Behavior | Acceptance |
|---|---|---|
| D08-R01 | Surface deterministic per-entry `matched_skills` signals at provider projection and strengthen role-tailoring instructions without altering historical `2.0.0`/`2.1.0`/`2.1.1` planner policies. | D08-AC1 · Across all four synthetic role families, provider projection carries distinct, accurate `matched_skills` per entry while preserving `planner_version` replay, determinism, cache validity, and provenance. |
| D08-R02 | Document demonstrated planner-level tie-breaking limitations and propose a versioned Planner Policy `2.2.0` for separate owner authorization. | D08-AC2 · Exact root cause (`technical-skills` coverage saturation + `min(priority)` tie collapse) is reproduced synthetically and documented without silently mutating `2.0.0` or `2.1.1`. |
