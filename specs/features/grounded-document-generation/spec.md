# Evidence-bound resume and letter drafting

Retrospective feature grounded-document-generation, parent M4. Phase 4 core approved November 26. Role alignment, repair hardening and letters await final review.
Purpose is to make the existing boundary usable and reviewable by a new agent.
Dependencies are the existing runtime/private I/O and upstream artifact stages
described in [architecture](../../constitution/architecture.md).

## Existing implementation and approach

[resume_generator.py](../../../src/resume_assistant/resume_generator.py) · [generation_models.py](../../../src/resume_assistant/generation_models.py) · [cover_letter_generator.py](../../../src/resume_assistant/cover_letter_generator.py) · [cover_letter_models.py](../../../src/resume_assistant/cover_letter_models.py) · [prompts.py](../../../src/resume_assistant/prompts.py)

These modules provide the existing approach. Inspect the relevant entry point
and its callers before changes. [Requirements](requirements.md) own expected
behavior. Preserve schema, source identity and consumer compatibility.
No historical implementation plan is being reconstructed.

## Task state and decisions

1. Existing functionality is implemented, with historical scopes and their recorded approval boundaries under Phase 4 core, follow-ups S,V,W and Phase 6.
2. Retrospective traceability is recorded in this documentation mission.
3. Verify pending scopes through their own owner-approved assignments.
4. Preserve a working application state and attach evidence to each requirement.

Material changes need owner approval. Model wording, seniority, claim meaning and quality need human evaluation. No provider endpoint/private data authorization is inferred from historical runs.
See the [feature index](../README.md) for current navigation and dependencies.
