# Compact selection validation entry

Current status: INTEGRATED at 279a0aa following full owner acceptance of 52f361c on 2026-12-10, with Finding 01 explicitly unresolved. Correction is a separate [proposed package](../compact-scoring-correction/spec.md), awaiting approval. Earlier status/acceptance wording below is historical and superseded only within the accepted published scope.

Current stage CHANGES REQUESTED. [verification.md](verification.md) owns actual
historical commands, counts, private scenario aggregates and independent findings.
[Original AC matrix](spec.md) remains unchanged.

| Requirements | Planned correction validation |
|---|---|
| ESR-R01 | 2.0.0/2.1.0 replay, corrected-version dispatch, equal-budget cache miss |
| ESR-R02 | Finding 01 one-slot witness, independent sorted-tuple oracle across priorities 0–3, exact/bounded branches, duplicate contexts and source ties |
| ESR-R03 | Caps including zero, fixed sections, whole groups/qualifiers, corruption rejection and complete outcomes |
| ESR-R04 | Reproducible CLI review and all five authorized isolated candidate scenarios, separate semantic/quality review |

Proposed checks below are NOT RUN for a correction that has not been implemented.

```sh
.venv/bin/python -m pytest tests/test_compact_coverage.py tests/test_planning_acceptance.py tests/test_planning_pipeline.py tests/test_cover_letter.py
```

Use the [baseline isolation procedure](../baseline-and-master-validation/verification.md)
for the complete suite and seven exact private exclusions. Preserve canonical
artifacts and previously accepted results. Confirm both search branches optimize
the approved objective, measure gaps/runtime, and report source checkpoint,
warnings, failures and limitations.

Done requires owner-approved correction/version, per-AC evidence, local code
review, explicit publication, independent review, final owner acceptance and
separate integration. No correction acceptance can be inferred from historical
1,619-pass evidence.
