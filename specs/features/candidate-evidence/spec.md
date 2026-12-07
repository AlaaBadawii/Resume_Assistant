# Candidate extraction and evidence

Retrospective feature candidate-evidence, parent M1. Aggregate Phase 2 approved on November 20. Preserve individually recorded child review decisions.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[extractor.py](../../../src/resume_assistant/extractor.py) · [section_detector.py](../../../src/resume_assistant/section_detector.py) · [evidence.py](../../../src/resume_assistant/evidence.py) · [models.py](../../../src/resume_assistant/models.py) · [document_coverage.py](../../../src/resume_assistant/document_coverage.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Mission 2 aggregate, 2.1.2, 2.2.4.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Heuristic headings, unsupported structures and private source expectations require human interpretation. Updated source acceptance remains partial.
See the [feature index](../README.md) for current navigation and dependencies.
