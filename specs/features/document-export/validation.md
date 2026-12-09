# DOCX, PDF and export usability validation

Retrospective evidence map. The commands below are planned checks for future work,
not new execution results from this documentation mission.

[test_docx_renderer.py](../../../tests/test_docx_renderer.py) · [test_template.py](../../../tests/test_template.py) · [test_build_template.py](../../../tests/test_build_template.py) · [test_render_preview.py](../../../tests/test_render_preview.py) · [test_resume_generation.py](../../../tests/test_resume_generation.py)

Run from the repository root with the project environment.

```sh
.venv/bin/python -m pytest tests/test_docx_renderer.py tests/test_template.py tests/test_build_template.py tests/test_render_preview.py tests/test_resume_generation.py
```

Map each R identifier in [requirements](requirements.md) to positive, negative and
compatibility cases in these modules before a future implementation. Preserve
the seven private-source exclusions for a broad synthetic run. Private tests
need explicit data authority. Local transport/converter tests have their recorded
prerequisites in the baseline engineering procedure.

Historical approval and verification are recorded under Template missions 1–1.2, Phase 4 core, Phase 4.4 and follow-up R in the
[ledger](../../../docs/PROJECT_STATUS.md). Latest reused application baseline is
1,619 passed, seven deselected, eleven warnings at the privacy-clean source
counterpart, as recorded in [publication verification](../evidence-selection-remediation/verification.md).
These are historical claims, not a newly executed application gate.

Current review limits follow the [requirements](requirements.md).
Completion needs applicable automated evidence, privacy inspection, local code
review, explicit publication, independent review and owner acceptance under the
[lifecycle](../../engineering/lifecycle.md). Product quality needs separate human
evaluation when this feature affects generated output.
