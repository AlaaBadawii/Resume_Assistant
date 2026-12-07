# Runtime and private I/O requirements

Retrospective reconstruction from source and the historical decision ledger.
Parent milestone M0. Historical mapping Missions 1–1.3.2, 2.1.2 and shared hardening. Core I/O contracts have approved subsystem use. Foundation missions retain their recorded pending reviews.
These records were authored after implementation and confer no new approval.

## Contracts

- RUNTIME-AND-PRIVATE-IO-R01. Use Python >=3.12 and the project virtual environment. Preserve configured provider transport boundaries and bounded timeout/retry behavior.
- RUNTIME-AND-PRIVATE-IO-R02. Read regular inputs through existing pinned no-follow mechanisms. Hash and parse the same DOCX bytes.
- RUNTIME-AND-PRIVATE-IO-R03. Confine private outputs, reject consumed-input aliases, publish individual files atomically with restricted permissions and content-safe failures.

Inputs and outputs follow the versions and trust boundaries in the
[architecture](../../constitution/architecture.md) and [principles](../../constitution/principles.md).
Edge/failure behavior follows this boundary. Missing files, symlinks, changed source identity, invalid URLs and credential-bearing redirects must fail safely.
Scope excludes new product behavior, architecture changes and reimplementation.

## Acceptance boundaries

Each R identifier requires a positive path, a rejection/boundary path and preservation
of source/privacy contracts in the linked tests. Historical approvals apply only
to their cited scope. Pending follow-ups require explicit output/workflow review.
Source capture and filesystem protections depend on supported OS facilities. Foundation acceptance is narrower than all historical infrastructure work.
