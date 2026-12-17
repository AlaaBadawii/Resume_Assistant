# D01 validation · correction NOT RUN

Baseline [B3 evidence](../workflow-cache-acceptance/validation.md) confirms
failure. Implementation and fix validation are pending owner approval of
[requirements](requirements.md) and [tasks](spec.md).

Use a disposable synthetic project, injected transport, Python 3.12, local
Writer and loopback Gradio. Preserve original file bytes and paths before
each mutation. Add the cases below to the listed test modules.

| Trace | Reproduction and required regression result |
|---|---|
| D01-R01 / D01-AC1 | Generate A4 then Letter on the same job and budgets. Baseline overwrites files. Repeat unchanged, then change job, source and budgets separately. Verify hashes, fresh drafts, reuse only for matching inputs and rebuild on corrupt preparation. |
| D01-R02 / D01-AC2 | Fail conversion after DOCX publication. Baseline leaves a Letter DOCX beside an A4 PDF. Verify earlier bytes, partial notice, no stale links and successful retry. Fail before writing too. No false partial claim or sensitive diagnostics. |
| D01-R03 / D01-AC3 | Submit concurrently on shared and distinct roots. Verify confinement, alias rejection, file modes, correct JSON and both paper dimensions, download bytes, recruiter stems, review notices and ordinary first-click resume and letter exports. |

```sh
.venv/bin/python -m pytest -q tests/test_cover_letter.py tests/test_pipeline_and_ui.py tests/test_private_output.py tests/test_docx_renderer.py
```

Exit requires all three criteria, [synthetic gates](../../engineering/verification-baseline.md)
and evidence per the [handoff](../../engineering/phase-b-handoff.md). Record
branch, baseline, paths, commands, counts, exclusions, warnings and deviations.
Keep B3 owner acceptance separate.
