# course-title-integrity · D02

AWAITING SPECIFICATION APPROVAL. Depends on [B1](../current-source-regeneration/validation.md)
and [A5](../generation-reliability-review/validation.md). Proposed second
for M3, independently testable. [Requirements](requirements.md) · [Validation](validation.md)

## Cause and proposed boundary

In [resume_generator.py](../../../src/resume_assistant/resume_generator.py),
`_URL_PATTERN` recognizes bare domains. `_pii_spans` and `_scrub_pii` remove
matching text before `provider_text` supplies evidence. A valid citation
can therefore accompany a shortened title. The
[letter projection](../../../src/resume_assistant/cover_letter_generator.py)
uses the same hydrated input. The four observed failures were resumes.

Owner decision required on omission with a local warning versus separately
designed local reattachment. Prefer omission when exact safe transmission
cannot be established. This loses some coverage but avoids guessing or
expanding outbound scope. Stop if disclosure needs a schema or API change.

## Ordered tasks · all pending

1. D02-R01 / D02-AC1 · Reproduce the collision with synthetic table rows
   and paragraphs. Compare source, selected evidence and both projections.
2. D02-R01, D02-R02 / D02-AC1, D02-AC2 · Detect title loss at projection
   using original record and cell boundaries. If fields are ambiguous,
   withhold the affected record. Keep unrelated siblings and status intact.
   Surface a categorical local review warning through existing reporting.
3. D02-R03 / D02-AC3 · Reconcile allowed aliases, entry identity, selected
   evidence and derived references before initial and repair requests.
   Fail closed on empty safe input. Preserve letter exclusion of supplemental skills.
4. D02-AC1–D02-AC3 · Run focused and synthetic gates and document any
   coverage loss. Request separate permission for personal retests.
