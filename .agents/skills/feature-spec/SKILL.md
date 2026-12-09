---
name: feature-spec
description: Prepare or reconcile a Resume Assistant feature specification from the roadmap and feature index when the owner requests feature planning or invokes $feature-spec.
---

# Roadmap-driven feature specification

Read AGENTS.md and specs/README.md, then the linked constitution, roadmap,
feature index and lifecycle. Load only the candidate feature and cited decisions,
source modules and tests. Use the full historical ledger only for a specific
approval or conflict. Follow this targeted workflow in a fresh conversation.

1. Inspect current branch, local changes and relevant refs without discarding work.
   Identify the active feature, unfinished local/publication/independent review
   gates and unresolved material findings. Continue that package before proposing
   incompatible new work. Never treat a roadmap item as implementation approval.
2. For an owner-named feature, inspect its dependencies and document the sequence
   override. Otherwise select the next incomplete dependency-ready milestone.
   If blocked, record the blocker and required owner decision. If no approved
   direction remains, ask the owner rather than inventing a capability.
3. Inspect the relevant implementation, callers, tests and recorded evidence.
   Separate accepted contracts, observed unaccepted behavior, missing functionality
   and missing verification. Cite approval scope and source facts.
4. Decide whether one coherent feature can satisfy the milestone. Split large
   milestones into independently demonstrable and testable outcomes. Record
   stable IDs, parent milestone, prerequisites, order, status and acceptance
   boundary in specs/features/README.md. Preserve historical IDs.
5. Select one actionable feature. Use a dedicated local branch from a verified
   appropriate baseline. Preserve existing work. If the current branch is already
   the correct feature branch, continue it. If branch switching would conflict
   with unfinished work, stop and report the dependency. Exclude unsafe historical
   ancestry from proposed publication and disclose unaccepted baseline dependencies.
6. Use specs/templates to prepare requirements.md, spec.md and validation.md in
   specs/features/<stable-id>/. Requirements own behavior and stable requirement/AC
   IDs. The spec owns technical approach, modules, trade-offs and ordered task
   progress. Validation owns traceability, commands, prerequisites and evidence.
   Additional files need a purpose. Keep historical plan/tasks/verification intact.
7. Derive supported details from repository evidence and label proposals clearly.
   Ask only material unresolved questions, offer justified recommendations and
   continue independent documentation work. Do not silently approve schema,
   architecture, product or privacy changes.
8. Present the complete three-document package and material owner decisions.
   Record AWAITING SPECIFICATION APPROVAL. Stop before application implementation.
   Documentation-only reconciliation does not authorize the proposed functionality.

Leave documentation, implementation and corrections unstaged and uncommitted.
Never stage, commit, push, invoke $push automatically or merge. For a completed
implementation, hand off the branch, baseline, feature/owner inventories,
tested-state evidence, exact review digest and complete diff instructions
(including new files) under IMPLEMENTED — AWAITING LOCAL REVIEW. Only explicit
owner invocation of $push authorizes staging, committing and publishing reviewed
contents. Historical reviewed commits retain the explicit SHA mode.
