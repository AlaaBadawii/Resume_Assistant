# D02 · Credential and course-title integrity

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 1) · M3 · [B2 AC2](../compact-document-usability/requirements.md)
· [Approach](spec.md) · [Checks](validation.md) · [Delegation](../../engineering/mission-02-delegation.md)

Users must be able to tell when privacy filtering would change a qualification.

| Requirement | Proposed behavior | Acceptance |
|---|---|---|
| D02-R01 | Protect titles in both document projections. Withhold an unsafe row as a unit and warn locally. | D02-AC1 · No shortened or substituted title reaches either drafting input. Every omission is disclosed without quoting sensitive text. |
| D02-R02 | Keep safe names, issuers, dates, credential associations, status and provenance together. | D02-AC2 · Unaffected source rows retain exact titles and citations. Courses cannot become completed certificates. No orphan identifiers or reassigned claims. |
| D02-R03 | Preserve all outbound restrictions, including retries. | D02-AC3 · No new contact or URL exposure, dangling aliases or expanded citation scope. Fail before transmission when no safe evidence remains. |

Retain [privacy boundaries](../../constitution/principles.md), extraction,
source IDs, stored plans, schemas and provider contracts. Exclude global URL
allowlists, weakened contact checks, inferred qualifications and template changes.
