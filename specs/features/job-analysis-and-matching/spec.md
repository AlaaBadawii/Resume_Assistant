# Job interpretation and lexical assessment

Retrospective feature job-analysis-and-matching, parent M1. Core analysis and matching approved. Pasted text normalization/repair follow-up remains pending review.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[job_models.py](../../../src/resume_assistant/job_models.py) · [job_analyzer.py](../../../src/resume_assistant/job_analyzer.py) · [job_text.py](../../../src/resume_assistant/job_text.py) · [matching.py](../../../src/resume_assistant/matching.py) · [matching_models.py](../../../src/resume_assistant/matching_models.py) · [prompts.py](../../../src/resume_assistant/prompts.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Missions 3.1/3.1.1, 3.2/3.2.1 and follow-up T.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Lexical occurrence is limited evidence of competency. Text normalization and repair authorization retain their separate pending scope.
See the [feature index](../README.md) for current navigation and dependencies.
