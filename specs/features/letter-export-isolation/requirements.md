# D01 · Cover-letter export isolation and failure integrity

IMPLEMENTED — AWAITING LOCAL REVIEW · M3 · [B3 AC2](../workflow-cache-acceptance/requirements.md)
· [Approach](spec.md) · [Checks](validation.md)

A user must be able to request another letter without losing a successful export.

| Requirement | Proposed behavior | Acceptance |
|---|---|---|
| D01-R01 | Reuse only validated preparation. Allocate distinct letter output locations on repeat, retry or overlap. | D01-AC1 · Two identical submissions use one analysis and two drafts. Original JSON, DOCX, PDF and download hashes remain unchanged across paper-size changes and failures. |
| D01-R02 | Return only files from one completed attempt. Identify partial output and recovery steps on failure. | D01-AC2 · A late conversion failure yields no download or mixed success. A retry yields a coherent set with correct paper size. No private details in errors. |
| D01-R03 | Preserve private storage, filenames, reviewer notices and existing isolation. | D01-AC3 · Confined mode-0600 files, unique concurrent destinations, correct result paths and matching download bytes. Redirected or aliased targets fail safely. |

Preserve source validation, schemas, explicit CLI destinations, resume behavior,
provider budgets and [privacy rules](../../constitution/principles.md).
Exclude historical cleanup, renderer redesign and unrelated cache changes.
