# Source-aware section planning

Retrospective feature source-aware-planning, parent M1. Core planner approved November 25. Compact follow-ups and scoring conformance remain under review.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[section_plan.py](../../../src/resume_assistant/section_plan.py) · [section_planner.py](../../../src/resume_assistant/section_planner.py) · [legacy_section_plan.py](../../../src/resume_assistant/legacy_section_plan.py) · [compact_selection.py](../../../src/resume_assistant/compact_selection.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Mission 3.3 Stages A–E, Phase 4.4 and evidence-selection-remediation.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Exact search optimizes the implemented objective. Bounded search can miss the optimum. See the active remediation package for the unapproved correction.
See the [feature index](../README.md) for current navigation and dependencies.
