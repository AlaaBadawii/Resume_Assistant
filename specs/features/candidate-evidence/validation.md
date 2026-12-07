# Candidate extraction and evidence validation

Retrospective evidence map. The commands below are planned checks for future work,
not new execution results from this documentation mission.

[test_extractor.py](../../../tests/test_extractor.py) · [test_evidence.py](../../../tests/test_evidence.py) · [test_structural_fidelity.py](../../../tests/test_structural_fidelity.py) · [test_completeness.py](../../../tests/test_completeness.py) · [test_header_footer_integrity.py](../../../tests/test_header_footer_integrity.py) · [test_extraction_privacy.py](../../../tests/test_extraction_privacy.py)

Run from the repository root with the project environment.

```sh
.venv/bin/python -m pytest tests/test_extractor.py tests/test_evidence.py tests/test_structural_fidelity.py tests/test_completeness.py tests/test_header_footer_integrity.py tests/test_extraction_privacy.py
```

Map each R identifier in [requirements](requirements.md) to positive, negative and
compatibility cases in these modules before a future implementation. Preserve
the seven private-source exclusions for a broad synthetic run. Private tests
need explicit data authority. Local transport/converter tests have their recorded
prerequisites in the baseline engineering procedure.

Historical approval and verification are recorded under Mission 2 aggregate, 2.1.2, 2.2.4 in the
[ledger](../../../docs/PROJECT_STATUS.md). Latest reused application baseline is
1,619 passed, seven deselected, eleven warnings at the privacy-clean source
counterpart, as recorded in [publication verification](../evidence-selection-remediation/verification.md).
These are historical claims, not a newly executed application gate.

Current review limits follow the [requirements](requirements.md).
Completion needs applicable automated evidence, privacy inspection, local code
review, explicit publication, independent review and owner acceptance under the
[lifecycle](../../engineering/lifecycle.md). Product quality needs separate human
evaluation when this feature affects generated output.
