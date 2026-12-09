# Job interpretation and lexical assessment validation

Retrospective evidence map. The commands below are planned checks for future work,
not new execution results from this documentation mission.

[test_job_analyzer.py](../../../tests/test_job_analyzer.py) · [test_job_grounding.py](../../../tests/test_job_grounding.py) · [test_job_text.py](../../../tests/test_job_text.py) · [test_matching_remediation.py](../../../tests/test_matching_remediation.py) · [test_matching_cli.py](../../../tests/test_matching_cli.py)

Run from the repository root with the project environment.

```sh
.venv/bin/python -m pytest tests/test_job_analyzer.py tests/test_job_grounding.py tests/test_job_text.py tests/test_matching_remediation.py tests/test_matching_cli.py
```

Map each R identifier in [requirements](requirements.md) to positive, negative and
compatibility cases in these modules before a future implementation. Preserve
the seven private-source exclusions for a broad synthetic run. Private tests
need explicit data authority. Local transport/converter tests have their recorded
prerequisites in the baseline engineering procedure.

Historical approval and verification are recorded under Missions 3.1/3.1.1, 3.2/3.2.1 and follow-up T in the
[ledger](../../../docs/PROJECT_STATUS.md). Latest reused application baseline is
1,619 passed, seven deselected, eleven warnings at the privacy-clean source
counterpart, as recorded in [publication verification](../evidence-selection-remediation/verification.md).
These are historical claims, not a newly executed application gate.

Current review limits follow the [requirements](requirements.md).
Completion needs applicable automated evidence, privacy inspection, local code
review, explicit publication, independent review and owner acceptance under the
[lifecycle](../../engineering/lifecycle.md). Product quality needs separate human
evaluation when this feature affects generated output.
