# DOCX, PDF and export usability

Retrospective feature document-export, parent M3. Core DOCX/PDF accepted within Phase 4. Compact fitting, cold export and naming follow-ups await review.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[docx_renderer.py](../../../src/resume_assistant/docx_renderer.py) · [filenames.py](../../../src/resume_assistant/filenames.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Template missions 1–1.2, Phase 4 core, Phase 4.4 and follow-up R.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Individual artifact publication can leave partial outputs. Compact tiers can overflow. Visual Word/PDF review remains necessary. Runtime template filling is future work.
See the [feature index](../README.md) for current navigation and dependencies.

The blank template builder is [src/build_template.py](../../../src/build_template.py).
