# Product mission

“Empower job seekers to discover suitable opportunities, communicate their genuine professional value, and continuously improve their employment outcomes through evidence-driven AI.”

Resume Assistant will grow from an evidence-driven resume generator into a personal job application assistant. The product owner is the first user. Their real application workflow determines priorities. Technology professionals, junior engineers, and career changers are possible later audiences. The owner retains authority over scope, architecture, technology, and acceptance.

## Local-first delivery

1. Establish the SDD foundation.
2. Verify the existing engineering baseline.
3. Integrate and validate the updated Master Resume.
4. Complete review and acceptance of pending implementations.
5. Evaluate real generated application documents.
6. Improve the personal workflow where observed problems justify a change.
7. Validate usefulness through repeated, real personal applications.
8. Consider public release once there is sufficient evidence of value.

## Release 1 — Personal Resume Assistant

| Part of the owner's workflow | Product boundary and current standing |
|---|---|
| Prepare the source and choose a job | The owner maintains the local Master Resume and supplies a JD manually. Core extraction, validation, and file-based JD analysis are approved. UI paste and normalization changes await review. |
| Assess fit and prepare a resume | Explainable matching, deterministic evidence selection and planning, grounded resume generation, and core DOCX/PDF export are approved. Compact layout, workflow automation, the local interface, and later hardening have separate pending reviews. |
| Prepare a cover letter | Evidence-grounded letters reuse the prepared evidence and have their own review gate. Phase 6 is implemented and awaiting review. |
| Review, correct, and submit | Human review is mandatory. The owner can inspect the preview and correct an exported DOCX externally. An external edit needs a fresh factual and final-document review. Interactive correction requires a separately approved feature specification. The owner submits applications manually. |
| Find past work | Local files preserve generated runs. Minimal application history and tracking may follow when actual usage justifies them. Application tracking requires a separately approved feature specification. |

Release 1 uses the existing local interface and CLI. The [roadmap](../roadmap.md) identifies the approval record for each delivery milestone.

## Release 2 — AI Career Copilot

Long-term possibilities include a persistent, editable professional knowledge base, intelligent job discovery, hybrid semantic matching, advanced tracking, follow-up management, skill gap intelligence, personalized interview preparation, application outcome analytics, email integration, and public release. Each requires a later owner decision and approved scope.

## Exclusions

Multi-user accounts, commercial SaaS architecture, payments or subscriptions, cloud infrastructure, microservices, autonomous mass job applications, unnecessary agent orchestration, premature frontend replacement, and premature database migration are outside current scope. Reconsider an exclusion only through an explicit owner-approved decision.

## How the owner will judge success

For real applications, record whether the owner used the document, which claims or omissions needed correction, and whether the final wording and layout communicated the relevant evidence. Compare preparation time with the owner's existing process, including time spent checking and editing. Check the submitted version for factual integrity. Repeated voluntary use and the owner's reasons for using or abandoning the workflow are evidence of value. These criteria guide the pilot. Results and numerical targets have yet to be established.
