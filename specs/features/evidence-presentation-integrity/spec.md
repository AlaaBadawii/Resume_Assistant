# evidence-presentation-integrity · D03–D05

LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 2) under [Mission 02 Delegation](../../engineering/mission-02-delegation.md).
[Requirements](requirements.md) · [Validation](validation.md)

## First Divergent Stage Attribution

| Finding | First Divergent Stage | Root Cause |
|---|---|---|
| D03 (Table headers without values) | Provider projection (`resume_generator.py::_project_llm_input`) & prompt instructions (`prompts.py`) | Extraction intentionally retains row 0 for lossless schema 3.0.0 fidelity; projection emitted row 0 verbatim as standalone entries/evidence and stripped column headers from data rows. |
| D04 (Metrics losing context) | Provider projection (`resume_generator.py::_project_llm_input`) & prompt instructions (`prompts.py`) | Multi-column metric rows were projected as bare newline-joined cell text without their row-0 column labels (`Baseline`, `Final`, `Evaluation Scope`, `Verification`). |
| D05 (Raw metadata as achievements) | Provider projection (`resume_generator.py::_project_llm_input`), prompt instructions (`prompts.py`), and deterministic test substitutes | Strictly internal tracking/visibility rows (`Repository Visibility`, etc.) were projected alongside engineering contributions; prompts lacked explicit hygiene rules against metadata-only bullets. |

## Implementation Approach

1. `[done]` Added `_detect_table_headers`, `_format_table_data_row`, and `_is_internal_metadata_record` in `resume_generator.py` to suppress structural row-0 headers, pair every table data cell with its column header (and format 2-column generic key-value tables as `Key: Value`), and omit strictly internal tracking metadata when sibling entry evidence exists.
2. `[done]` Strengthened `RESUME_GENERATION_INSTRUCTIONS` in `prompts.py` (retaining version `1.6.2` and all existing clauses) with explicit metric-context, estimate-qualifier, table-header, and metadata-hygiene rules.
3. `[done]` Added non-breaking deterministic warnings (`table_header_content`, `metadata_only_bullet`) in `validate_tailored_resume` and header-entry cleanup in `_normalize_language_sections`.
4. `[done]` Added synthetic regression tests in `tests/test_resume_generation.py`.
