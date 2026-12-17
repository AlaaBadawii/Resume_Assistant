# letter-export-isolation · D01

AWAITING SPECIFICATION APPROVAL. Depends on [A4](../workflow-run-isolation/validation.md)
and [A8](../synthetic-workflow-validation/validation.md). First proposed M3
repair. [Requirements](requirements.md) · [Validation](validation.md)

## Cause and proposed boundary

[pipeline.py](../../../src/resume_assistant/pipeline.py) reuses a validated
run in `_find_prepared_run`. In `run_cover_letter_pipeline` the same stem and
directory identify successive results. [cli.py](../../../src/resume_assistant/cli.py)
writes JSON and DOCX before PDF conversion in `run_generate_cover_letter`.
Atomic file writes and root locking cannot protect the previous set across
sequential attempts. Separate Gradio copies survived the observed overwrite.

Owner decision required on retaining the first export directly under
`run_dir` and reserving private children for later attempts. Prefer this
for compatibility. Keep preparation paths stable and return actual file
paths. Review callers assuming direct siblings. Preserve explicit CLI
overwrite semantics for caller-chosen paths. No multi-file transaction proposed.

## Ordered tasks · all pending

1. D01-R01 / D01-AC1 · Add failing repeat and changed-paper regressions.
   Inventory CLI, pipeline and UI path assumptions and cached plan discovery.
2. D01-R01, D01-R03 / D01-AC1, D01-AC3 · Use existing exclusive directory
   reservation and no-follow checks under the root lock. Treat any previous
   letter component as occupied. Keep attempt files out of preparation scans.
3. D01-R02 / D01-AC2 · Track per-attempt publication. Preserve partial files
   separately and surface a safe category and retry guidance through
   [UI](../../../src/resume_assistant/ui.py) and CLI. Never serve older paths
   on failure. Preserve bounded retries and existing review notices.
4. D01-AC1–D01-AC3 · Run checks, document destination behavior and record
   evidence for unstaged review. Stop before any unapproved API change.
