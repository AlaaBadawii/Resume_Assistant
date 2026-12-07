# Runtime and private I/O

Retrospective feature runtime-and-private-io, parent M0. Core I/O contracts have approved subsystem use. Foundation missions retain their recorded pending reviews.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[private_input.py](../../../src/resume_assistant/private_input.py) · [private_output.py](../../../src/resume_assistant/private_output.py) · [llm_client.py](../../../src/resume_assistant/llm_client.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Missions 1–1.3.2, 2.1.2 and shared hardening.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Source capture and filesystem protections depend on supported OS facilities. Foundation acceptance is narrower than all historical infrastructure work.
See the [feature index](../README.md) for current navigation and dependencies.
