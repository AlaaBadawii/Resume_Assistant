# Immutable evidence publication requirements

Retrospective reconstruction from source and the historical decision ledger.
Parent milestone M1. Historical mapping Mission 2 publication and Mission 3.3 Stage E integration. Managed publication contracts accepted within approved extraction/planning scopes.
These records were authored after implementation and confer no new approval.

## Contracts

- EVIDENCE-PUBLICATION-R01. Publish immutable snapshot/catalog generation pairs through a manifest with source identity, checksums and supported versions.
- EVIDENCE-PUBLICATION-R02. Validate envelope 1.0.0, payload 3.0.0, lengths, hashes and pair integrity on read.
- EVIDENCE-PUBLICATION-R03. Preserve prior generations and reject corrupt, aliased or mismatched artifacts before downstream use.

Inputs and outputs follow the versions and trust boundaries in the
[architecture](../../constitution/architecture.md) and [principles](../../constitution/principles.md).
Edge/failure behavior follows this boundary. Interrupted publication and failed checks cannot produce a trusted mismatched pair. Standalone legacy catalogs require sufficient provenance.
Scope excludes new product behavior, architecture changes and reimplementation.

## Acceptance boundaries

Each R identifier requires a positive path, a rejection/boundary path and preservation
of source/privacy contracts in the linked tests. Historical approvals apply only
to their cited scope. Pending follow-ups require explicit output/workflow review.
Generation timestamps and IDs vary. Canonical regeneration needs separate owner authority.
