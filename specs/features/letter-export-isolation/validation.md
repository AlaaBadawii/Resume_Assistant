# D01 validation · IMPLEMENTED — AWAITING LOCAL REVIEW

Baseline [B3 evidence](../workflow-cache-acceptance/validation.md) confirmed
failure. Owner approved [requirements](requirements.md), [tasks](spec.md), and
the backward-compatible directory strategy at baseline
`45ae160095c9ddec81de7226af820afe66d23016` on branch
`fix/letter-export-isolation`.

## Baseline reproduction (against `45ae160095c9ddec81de7226af820afe66d23016`)

Executed new D01 synthetic regressions against an unmodified `HEAD` source copy:
`10 failed, 1 passed` (only `test_d01_explicit_cli_destinations_keep_overwrite_semantics`
passed on baseline, confirming explicit CLI compatibility). Confirmed baseline
overwrote repeat/paper-size exports (3 paths instead of 9), lacked
`PipelineStageError.partial_output` disclosure, collided concurrent attempts
(1 folder instead of 3), and ignored symlinked `cover-letter-attempts`.

## Requirement-to-test traceability (synthetic only)

| Trace | Synthetic regression tests | Result |
|---|---|---|
| D01-R01 / D01-AC1 | `test_d01_repeat_and_paper_change_isolate_each_letter_attempt`, `test_d01_changed_job_or_source_rebuilds_without_touching_prior_letter[job\|source]`, `test_cover_letter_rebuilds_stale_preparation`, `test_real_writer_workflow_and_corrupt_preparation` | PASS |
| D01-R02 / D01-AC2 | `test_d01_late_conversion_failure_preserves_prior_set_and_discloses_partial`, `test_d01_partial_first_export_then_retry_uses_new_attempt`, `test_d01_failure_before_writing_makes_no_partial_claim[False\|True]`, `test_d01_cli_late_pdf_failure_discloses_partial_output_safely`, `test_d01_cli_partial_output_tracks_actual_invocation_writes[json_then_docx_fail\|pdf_only_then_json_fail\|json_docx_then_pdf_oserror\|preexisting_prewrite_fail]`, `test_d01_ui_downloads_match_each_attempt_and_survive_later_attempts` | PASS |
| D01-R03 / D01-AC3 | `test_d01_concurrent_letter_attempts_receive_unique_destinations`, `test_d01_concurrent_distinct_roots_isolate_cover_letters`, `test_d01_redirected_letter_destinations_fail_safely[cover-letter-attempts\|letter_component]`, `test_d01_explicit_cli_destinations_keep_overwrite_semantics`, `test_d01_ui_downloads_match_each_attempt_and_survive_later_attempts`, `test_list_names_uses_pinned_no_follow_parent` | PASS |

## Executed verification commands and results (2026-12-17)

- `.venv/bin/python -m pip check` → `No broken requirements found.`
- `.venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_cover_letter.py tests/test_pipeline_and_ui.py tests/test_private_output.py tests/test_docx_renderer.py` → `110 passed` (0 failed, 0 skipped, 0 warnings).
- `.venv/bin/python -I -B tools/synthetic.py --focused` (evidence `ra-synthetic-5kxhd1z7`, LibreOffice `7.3.7.2 30(Build:2)`) → `exit=0`, `complete=True`, `1665 collected`, `317 selected / 317 passed`, `7 private exclusions`, `0 warnings`, `0 drifted inputs`.
- `.venv/bin/python -I -B tools/synthetic.py` (evidence `ra-synthetic-hm7p46pc`, LibreOffice `7.3.7.2 30(Build:2)`) → `exit=0`, `complete=True`, `1665 collected`, `1658 selected / 1658 passed`, `7 private exclusions`, `0 warnings`, `0 drifted inputs`.
- `git diff --check` → clean (exit 0).

## Review status and limitations

- Independent local technical review returned `APPROVE WITH NON-BLOCKING OBSERVATIONS`;
  the direct-CLI partial-output disclosure observation (JSON→DOCX failure,
  PDF-only→JSON failure, and post-write `OSError`) was subsequently resolved via
  per-invocation write tracking in `cli.py` and re-verified above. Independent
  GitHub review after `$push` remains pending.
- **Separate environmental observation (outside D01):**
  `tools/recovery/test_checkpoint.py::test_replacement[empty]` fails under
  shell `umask 0000` because `checkpoint.py` enforces non-group/world-writable
  parent checks before `write_tree`; all `25/25` recovery tests pass under
  `umask 022`. Recovery tooling was not modified.
- Verified exclusively with synthetic inputs and injected transports; no
  private resume, real job description, or live provider was used.
- `B3` formal owner acceptance, `D02`–`D10`, and `B4`–`B6` remain separate
  pending gates. Keep all edits unstaged and uncommitted pending local review.
