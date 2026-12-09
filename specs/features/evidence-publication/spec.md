# Immutable evidence publication

Retrospective feature evidence-publication, parent M1. Managed publication contracts accepted within approved extraction/planning scopes.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[publication.py](../../../src/resume_assistant/publication.py) · [publication_store.py](../../../src/resume_assistant/publication_store.py) · [publication_reader.py](../../../src/resume_assistant/publication_reader.py) · [publication_integrity.py](../../../src/resume_assistant/publication_integrity.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Mission 2 publication and Mission 3.3 Stage E integration.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Generation timestamps and IDs vary. Canonical regeneration needs separate owner authority.
See the [feature index](../README.md) for current navigation and dependencies.
