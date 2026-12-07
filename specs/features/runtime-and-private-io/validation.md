# Runtime and private I/O validation

Retrospective evidence map. The commands below are planned checks for future work,
not new execution results from this documentation mission.

[test_source_capture.py](../../../tests/test_source_capture.py) · [test_private_output.py](../../../tests/test_private_output.py) · [test_urllib_transport.py](../../../tests/test_urllib_transport.py) · [test_llm_client.py](../../../tests/test_llm_client.py)

Run from the repository root with the project environment.

```sh
.venv/bin/python -m pytest tests/test_source_capture.py tests/test_private_output.py tests/test_urllib_transport.py tests/test_llm_client.py
```

Map each R identifier in [requirements](requirements.md) to positive, negative and
compatibility cases in these modules before a future implementation. Preserve
the seven private-source exclusions for a broad synthetic run. Private tests
need explicit data authority. Local transport/converter tests have their recorded
prerequisites in the baseline engineering procedure.

Historical approval and verification are recorded under Missions 1–1.3.2, 2.1.2 and shared hardening in the
[ledger](../../../docs/PROJECT_STATUS.md). Latest reused application baseline is
1,619 passed, seven deselected, eleven warnings at the privacy-clean source
counterpart, as recorded in [publication verification](../evidence-selection-remediation/verification.md).
These are historical claims, not a newly executed application gate.

Current review limits follow the [requirements](requirements.md).
Completion needs applicable automated evidence, privacy inspection, local code
review, explicit publication, independent review and owner acceptance under the
[lifecycle](../../engineering/lifecycle.md). Product quality needs separate human
evaluation when this feature affects generated output.
