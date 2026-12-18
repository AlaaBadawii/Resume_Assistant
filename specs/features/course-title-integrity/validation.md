# D02 validation · LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 1)

[B2 evidence](../compact-document-usability/validation.md) recorded four
failures against the original title. Owner approved whole-record omission with
local warnings in Mission 02 ([spec](spec.md)).

## Baseline reproduction (against `958b14c506ddc3aeba683f53c85882a6d9b80001`)

Verified baseline `_scrub_pii` silently shortened domain-shaped titles:
- `'Example.ai Fundamentals'` → `'Fundamentals'`
- `'IBM watsonx.ai Lab | Coursera | Completed'` → `'IBM Lab | Coursera | Completed'`
- `'DeepLearning.AI RAG Systems'` → `'RAG Systems'`

## Requirement-to-test traceability (synthetic only)

| Trace | Synthetic regression tests | Result |
|---|---|---|
| D02-R01 / D02-AC1 | `test_d02_withholds_domain_shaped_course_titles_and_preserves_safe_siblings`, `test_d02_resume_repair_preserves_projection_and_surfaces_warning`, `test_d02_cover_letter_withholds_domain_shaped_title_in_initial_and_repair` | PASS |
| D02-R02 / D02-AC2 | `test_d02_withholds_domain_shaped_course_titles_and_preserves_safe_siblings` (plain titles, compound tech names `Node.js`, verify-URL cell, multiline cell, parent In-Progress cert + safe/unsafe child courses, entry-identity cascade preventing orphan status) | PASS |
| D02-R03 / D02-AC3 | `test_d02_resume_repair_preserves_projection_and_surfaces_warning`, `test_d02_cover_letter_withholds_domain_shaped_title_in_initial_and_repair`, `test_d02_fails_closed_with_zero_provider_calls_when_no_safe_evidence_remains`, `test_d02_cover_letter_fails_closed_with_zero_provider_calls_when_empty` | PASS |

Executed: `.venv/bin/python -B -m pytest -p no:cacheprovider -q -k "test_d02_ or test_llm_input_scrubs_inline_pii or test_technical_skill_named_github or test_llm_input_handles_unresolved_source_span" tests/test_resume_generation.py tests/test_cover_letter.py` → `8 passed` (`0 failed`, `0 warnings`).
Cumulative isolated synthetic gate and authorized Stage 6 private B2 reevaluation
results are recorded in Mission 02 Stages 6–7.
