# DOCX, PDF and export usability requirements

Retrospective reconstruction from source and the historical decision ledger.
Parent milestone M3. Historical mapping Template missions 1–1.2, Phase 4 core, Phase 4.4 and follow-up R. Core DOCX/PDF accepted within Phase 4. Compact fitting, cold export and naming follow-ups await review.
These records were authored after implementation and confer no new approval.

## Contracts

- DOCUMENT-EXPORT-R01. Render evidence-bound single-column DOCX with local header, coherent entry ordering and supported page sizes.
- DOCUMENT-EXPORT-R02. Use isolated LibreOffice profiles for optional PDF conversion and verify expected PDF output before publication.
- DOCUMENT-EXPORT-R03. Existing compact fitting and candidate/role/company filename behavior are observed follow-ups awaiting their scoped usability review.

Inputs and outputs follow the versions and trust boundaries in the
[architecture](../../constitution/architecture.md) and [principles](../../constitution/principles.md).
Edge/failure behavior follows this boundary. Missing converter, timeout, profile contention and denied output paths must surface safe errors. Empty metadata and missing role/name need documented fallback.
Scope excludes new product behavior, architecture changes and reimplementation.

## Acceptance boundaries

Each R identifier requires a positive path, a rejection/boundary path and preservation
of source/privacy contracts in the linked tests. Historical approvals apply only
to their cited scope. Pending follow-ups require explicit output/workflow review.
Individual artifact publication can leave partial outputs. Compact tiers can overflow. Visual Word/PDF review remains necessary. Runtime template filling is future work.
