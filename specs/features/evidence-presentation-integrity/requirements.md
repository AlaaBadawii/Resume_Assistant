# D03–D05 · Evidence Presentation Integrity

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 2) · M3 · [Mission 02 Delegation](../../engineering/mission-02-delegation.md)
· [Approach](spec.md) · [Validation](validation.md)

| Requirement | Behavior | Acceptance |
|---|---|---|
| D03-R01 | Suppress structural row-0 table headers from standalone provider entries/bullets while pairing data rows with their column headers. | D03-AC1 · Table headers (`Language / Proficiency`, `Field / Value`, `Metric / Baseline / Final`) never appear as standalone entries; language names stay bound to proficiency levels. |
| D04-R01 | Preserve column context (`Baseline`, `Final`, `Evaluation Scope`, `Verification`, project ownership) on structured metric rows and enforce metric/qualifier preservation in drafting rules. | D04-AC1 · Numerical values retain metric labels, benchmark vs. holdout scope, project association, and measured vs. estimated qualifiers without altering extraction or citation validation. |
| D05-R01 | Filter strictly internal tracking/repository-visibility metadata at projection, keep legitimate qualifiers (`Status: In Progress`) intact, and warn deterministically on raw metadata bullets. | D05-AC1 · Internal repository/tracking metadata is omitted from provider evidence; validator emits warnings on standalone table-header or metadata-only bullets without breaking traceability contracts. |

Preserves schema 3.0.0 extraction, planner policy versions `2.1.0`/`2.1.1`, evidence provenance, and `RESUME_GENERATION_PROMPT_VERSION = '1.6.2'`.
