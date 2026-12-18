# course-title-integrity · D02

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 1). Depends on [B1](../current-source-regeneration/validation.md)
and [A5](../generation-reliability-review/validation.md). Approved by owner in Mission 02
under [Mission 02 delegation](../../engineering/mission-02-delegation.md). [Requirements](requirements.md) · [Validation](validation.md)

## Cause and approved boundary

In [resume_generator.py](../../../src/resume_assistant/resume_generator.py),
`_URL_PATTERN` recognizes bare domains. `_pii_spans` and `_scrub_pii` remove
matching text before `provider_text` supplies evidence. A valid citation
could therefore accompany a shortened title. The
[letter projection](../../../src/resume_assistant/cover_letter_generator.py)
uses the same hydrated input.

**Owner decision (Mission 02):** Use safe whole-record omission with an explicit
privacy-safe local warning when privacy projection cannot preserve a legitimate
credential or course title without violating the existing outbound privacy
boundary. Do not silently shorten or transform credential titles.

Implemented in `_project_llm_input` / `hydrate_plan_evidence` (preserving the
3-tuple `_build_llm_input` wrapper for backward compatibility):
- Inspects credential/course/education records across original record and table-cell
  boundaries (`_is_credential_record`, `_credential_title_mutated_by_scrub`).
- Detects bare domain-shaped components (e.g., `Example.ai`, `watsonx.ai`,
  `DeepLearning.AI`) and ambiguous mixed boundaries where scrubbing would mutate
  a title segment, while allowing cleanly separated explicit contact/verify URL
  cells or segments to be scrubbed without mutating safe titles.
- Withholds affected records whole (and cascades entry-unit omission when an
  entry's `identity_evidence_id` itself is omitted so child details cannot orphan),
  preserving unrelated safe siblings, parent-course grouping, and completion vs.
  in-progress status.
- Emits privacy-safe `ClaimValidationFinding(severity='warning', code='credential_title_omitted')`
  into `HydratedGenerationInput.projection_warnings`, merged into both resume and
  cover-letter `GroundingValidationReport.findings` and surfaced via CLI and UI
  without quoting sensitive text or sending warnings in repair feedback.
- Fails closed (`ResumeGenerationError` / `CoverLetterGenerationError`) with zero
  provider calls if no shareable selected evidence remains.

## Documented future option (not implemented)

Local title restoration (substituting an opaque deterministic placeholder token
at projection and restoring the exact local source title after generation, before
rendering and validation) remains a documented future option. It is intentionally
**not implemented** here because it would introduce a placeholder/reattachment
contract across drafting prompts, validator checks, and artifact serialization,
requiring separate owner specification and authorization.

## Ordered tasks · completed (Mission 02 Stage 1)

1. `[done]` D02-R01 / D02-AC1 · Reproduced bare-domain title shortening synthetically
   (`Example.ai Fundamentals` → `Fundamentals`, `IBM watsonx.ai Lab` → `IBM Lab`).
2. `[done]` D02-R01, D02-R02 / D02-AC1, D02-AC2 · Implemented cell/segment-aware
   title-loss detection, whole-record and identity-entry withholding, sibling/status
   preservation, and categorical `credential_title_omitted` local warnings.
3. `[done]` D02-R03 / D02-AC3 · Reconciled aliases, entry identity, selected
   evidence, repair inputs, supplemental `SK` boundaries, and fail-closed empty
   projection across both resume and cover-letter generation paths.
4. `[done]` D02-AC1–D02-AC3 · Verified synthetic D02 regressions; full cumulative
   isolated synthetic gate and authorized private B2 retest run in Stages 6–7.
