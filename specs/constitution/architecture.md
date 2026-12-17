**[Current mission handoff](../engineering/phase-b-handoff.md)** · Phase A integrated, B1 accepted.

## December 16 · historical mission position

The owner confirmed compact 2.1.1 accepted and integrated via PR #4 at
82b27c1d2a9f227d64e86b892347c8490ce40214. Preserve 2.1.0 historical replay.
Charter v1 continuation covers local engineering through [A10](../features/phase-a-readiness-review/validation.md)
and Phase B preparation only. B1 needs separate authority. Earlier pending
decisions, next steps and narrower grants below are historical where superseded.

# System architecture and contracts

This is a description of the existing local architecture, not a redesign.

| Boundary | Existing implementation and contract |
|---|---|
| Source capture | private_input captures immutable regular DOCX bytes and digest. extractor parses those bytes, section_detector finds boundaries, evidence classifies records with source coordinates. |
| Evidence publication | publication_store/private_output publish immutable snapshot/catalog envelopes via a manifest. publication_reader validates checksums, versions and pair identity. |
| Job interpretation | job_text normalizes pasted text. job_analyzer and llm_client produce quotation-checked schema-2 analysis. Provider interpretation stays unverified. |
| Matching | matching uses local lexical rules and explicit component support statuses. |
| Planning | section_planner groups source entries and applies caps. section_plan validates schema-2 contracts. Published compact policy 2.1.0 has an unresolved scoring conformance finding. |
| Drafting | resume_generator and cover_letter_generator project scoped evidence, validate aliases and claims, and retain mandatory human review. |
| Export | docx_renderer builds documents and isolates each optional LibreOffice conversion. filenames creates local export stems. |
| Workflow | cli exposes stages, pipeline orchestrates/cache-selects private runs, ui offers loopback Gradio. Filesystem persistence remains the current architecture. |

All modules above are under src/resume_assistant. The feature index maps each
boundary to requirements and executable regression modules.

## Compatibility

Extraction payload 3.0.0 and publication envelope/manifest 1.0.0 remain current.
Analysis, match and trusted plan use 2.0.0. Resume/letter artifacts use 1.0.0.
Plan policy identity is independent of schema and budgets. Historical schema-1
plans permit inspection and validated-source replanning. Unknown versions fail
closed. Preserve source-aware replay and requested-policy cache separation.
A corrected planner version is a proposal awaiting approval.

## Trust and operations

Private inputs, output paths, artifact versions and provider replies cross trust
boundaries. Reuse pinned reads, confined private writes, alias protection and
source validation. Resume identity/contact assembly is local. Provider request
scope differs between JD, resume and letter operations. The precise approved
boundaries remain in [principles](principles.md).

The runtime is Python 3.12 in .venv with CLI and Gradio entry points. Failures
retain sanitized diagnostics and bounded retries. JSON and export files publish
individually, so conversion failure can leave partial outputs. Budgeted selection
and compact rendering do not guarantee readability or a single page.
