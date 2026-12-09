# Evidence-bound resume and letter drafting validation

Retrospective evidence map. The commands below are planned checks for future work,
not new execution results from this documentation mission.

[test_resume_generation.py](../../../tests/test_resume_generation.py) · [test_cover_letter.py](../../../tests/test_cover_letter.py) · [test_job_grounding.py](../../../tests/test_job_grounding.py)

Run from the repository root with the project environment.

```sh
.venv/bin/python -m pytest tests/test_resume_generation.py tests/test_cover_letter.py tests/test_job_grounding.py
```

Map each R identifier in [requirements](requirements.md) to positive, negative and
compatibility cases in these modules before a future implementation. Preserve
the seven private-source exclusions for a broad synthetic run. Private tests
need explicit data authority. Local transport/converter tests have their recorded
prerequisites in the baseline engineering procedure.

Historical approval and verification are recorded under Phase 4 core, follow-ups S,V,W and Phase 6 in the
[ledger](../../../docs/PROJECT_STATUS.md). Latest reused application baseline is
1,619 passed, seven deselected, eleven warnings at the privacy-clean source
counterpart, as recorded in [publication verification](../evidence-selection-remediation/verification.md).
These are historical claims, not a newly executed application gate.

Current review limits follow the [requirements](requirements.md).
Completion needs applicable automated evidence, privacy inspection, local code
review, explicit publication, independent review and owner acceptance under the
[lifecycle](../../engineering/lifecycle.md). Product quality needs separate human
evaluation when this feature affects generated output.
