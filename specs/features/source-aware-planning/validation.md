# Source-aware section planning validation

Retrospective evidence map. The commands below are planned checks for future work,
not new execution results from this documentation mission.

[test_planning_acceptance.py](../../../tests/test_planning_acceptance.py) · [test_section_planner_stage_c.py](../../../tests/test_section_planner_stage_c.py) · [test_section_planner_stage_d.py](../../../tests/test_section_planner_stage_d.py) · [test_compact_coverage.py](../../../tests/test_compact_coverage.py) · [test_planner_cli.py](../../../tests/test_planner_cli.py)

Run from the repository root with the project environment.

```sh
.venv/bin/python -m pytest tests/test_planning_acceptance.py tests/test_section_planner_stage_c.py tests/test_section_planner_stage_d.py tests/test_compact_coverage.py tests/test_planner_cli.py
```

Map each R identifier in [requirements](requirements.md) to positive, negative and
compatibility cases in these modules before a future implementation. Preserve
the seven private-source exclusions for a broad synthetic run. Private tests
need explicit data authority. Local transport/converter tests have their recorded
prerequisites in the baseline engineering procedure.

Historical approval and verification are recorded under Mission 3.3 Stages A–E, Phase 4.4 and evidence-selection-remediation in the
[ledger](../../../docs/PROJECT_STATUS.md). Latest reused application baseline is
1,619 passed, seven deselected, eleven warnings at the privacy-clean source
counterpart, as recorded in [publication verification](../evidence-selection-remediation/verification.md).
These are historical claims, not a newly executed application gate.

Current review limits follow the [requirements](requirements.md).
Completion needs applicable automated evidence, privacy inspection, local code
review, explicit publication, independent review and owner acceptance under the
[lifecycle](../../engineering/lifecycle.md). Product quality needs separate human
evaluation when this feature affects generated output.
