# letter-export-isolation · D01

IMPLEMENTED — AWAITING LOCAL REVIEW. Depends on [A4](../workflow-run-isolation/validation.md)
and [A8](../synthetic-workflow-validation/validation.md). First M3
repair. [Requirements](requirements.md) · [Validation](validation.md)

## Cause and approved boundary

[pipeline.py](../../../src/resume_assistant/pipeline.py) reuses a validated
run in `_find_prepared_run`. Previously, `run_cover_letter_pipeline` wrote
every attempt to the same stem directly inside `run_dir`, and
[cli.py](../../../src/resume_assistant/cli.py) wrote JSON and DOCX before PDF
conversion in `run_generate_cover_letter`, overwriting prior exports and
leaving mixed files on late PDF failure.

**Owner decision (approved at baseline `45ae160095c9ddec81de7226af820afe66d23016`):**
Retain the first cover-letter export directly under `run_dir` for compatibility,
and reserve exclusive mode-0700 child directories under
`run_dir/cover-letter-attempts/attempt*` for subsequent attempts whenever any
previous letter component (`cover_letter.json`, `cover-letter-attempts`,
`*_Cover_Letter.docx`, or `*_Cover_Letter.pdf`) exists. Preserve validated
preparation reuse, preserve prior successful and partial exports, return each
attempt's actual file paths, and preserve explicit CLI overwrite semantics for
owner-selected paths. No multi-file transaction introduced.

## Ordered tasks · all completed (awaiting local review)

1. `[done]` D01-R01 / D01-AC1 · Added failing repeat, changed-paper, late-failure,
   partial-first-export, concurrency, redirect, and UI download regressions;
   confirmed baseline failures against `45ae160095c9ddec81de7226af820afe66d23016`.
2. `[done]` D01-R01, D01-R03 / D01-AC1, D01-AC3 · Added pinned no-follow
   `PrivateOutput.list_names()`, `_has_letter_components()`, and
   `_allocate_letter_dir()` under the existing project-root lock. Attempt
   subdirectories remain outside `_find_prepared_run` scans.
3. `[done]` D01-R02 / D01-AC2 · Tracked per-attempt partial publication via
   `PipelineStageError.partial_output`, surfaced safe partial-output and retry
   guidance in [ui.py](../../../src/resume_assistant/ui.py) and
   [cli.py](../../../src/resume_assistant/cli.py), never served stale paths on
   failure, and preserved bounded retries and review notices.
4. `[done]` D01-AC1–D01-AC3 · Ran focused modules, focused and full isolated
   synthetic gates, `pip check`, `git diff --check`, and technical self-review;
   updated SDD records and left all edits unstaged for local review.
