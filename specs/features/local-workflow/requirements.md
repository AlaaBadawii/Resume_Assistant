# Local workflow, cache and UI requirements

Retrospective reconstruction from source and the historical decision ledger.
Parent milestone M3. Historical mapping Phase 5/5.1, follow-ups R,T, Phase 6 UI. Implemented behavior awaiting workflow and final owner review.
These records were authored after implementation and confer no new approval.

## Contracts

- LOCAL-WORKFLOW-R01. Orchestrate capture, analysis, match, plan and generation through the existing CLI/local Gradio interface.
- LOCAL-WORKFLOW-R02. Select extraction cache by source SHA and bind prepared analysis/match/plan reuse to canonical JD, generation, budgets and requested planner policy.
- LOCAL-WORKFLOW-R03. Keep Gradio loopback/share boundaries, stage feedback, private run/download modes and separate resume/letter outputs.

Inputs and outputs follow the versions and trust boundaries in the
[architecture](../../constitution/architecture.md) and [principles](../../constitution/principles.md).
Edge/failure behavior follows this boundary. Stale or invalid handoffs cause cache miss/rebuild. Stage failures retain safe status and retry bounds. First-click export needs cold-path verification.
Scope excludes new product behavior, architecture changes and reimplementation.

## Acceptance boundaries

Each R identifier requires a positive path, a rejection/boundary path and preservation
of source/privacy contracts in the linked tests. Historical approvals apply only
to their cited scope. Pending follow-ups require explicit output/workflow review.
Pipeline defaults can retain historical policy unless compact intent is explicit. Actual user flow, filenames, error clarity and repeat use need acceptance.
