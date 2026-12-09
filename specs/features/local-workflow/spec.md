# Local workflow, cache and UI

Retrospective feature local-workflow, parent M3. Implemented behavior awaiting workflow and final owner review.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[pipeline.py](../../../src/resume_assistant/pipeline.py) · [ui.py](../../../src/resume_assistant/ui.py) · [cli.py](../../../src/resume_assistant/cli.py) · [job_text.py](../../../src/resume_assistant/job_text.py) · [filenames.py](../../../src/resume_assistant/filenames.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Phase 5/5.1, follow-ups R,T, Phase 6 UI.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Pipeline defaults can retain historical policy unless compact intent is explicit. Actual user flow, filenames, error clarity and repeat use need acceptance.
See the [feature index](../README.md) for current navigation and dependencies.
