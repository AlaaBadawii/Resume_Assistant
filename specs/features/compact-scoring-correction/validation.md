# Compact scoring correction validation

Status AWAITING SPECIFICATION APPROVAL. Implementation checks NOT RUN.
This specification session inspected source/tests and historical records only.

| Criterion | Planned checks |
|---|---|
| CSC-AC01 | Independent tuple oracle over ranks 0–3; Finding 01 corrected Project 1 vs historical Project 2; overlap, repeated terms, ties and secondary groups. |
| CSC-AC02 | Zero/full caps, removed project sections, fixed-section contributions, whole-group provenance/qualifiers and complete accounting; reject tampering/mismatched sources. |
| CSC-AC03 | Frozen 2.0.0/2.1.0 replay, corrected serialization/restore, policy substitution and unknown identity rejection; source bindings validated. |
| CSC-AC04 | Equal-budget cross-policy cache miss, same-policy reuse, noncompact preservation and CLI/resume/letter handoffs. |
| CSC-AC05 | Exact independent oracle, forced bounded seed floor and limits, repeat/hash-seed stability; report objective gaps/runtime separately. |

Proposed focused command (project .venv, synthetic inputs, no provider):

```sh
.venv/bin/python -m pytest tests/test_compact_coverage.py tests/test_section_planner.py tests/test_planner_cli.py tests/test_planning_acceptance.py tests/test_planning_pipeline.py tests/test_pipeline_and_ui.py tests/test_cover_letter.py
.venv/bin/python -m pip check
```

Broad gate: use the exact isolated runner, network guard, loopback boundary and
seven private exclusions in [baseline verification](../baseline-and-master-validation/verification.md).
Do not run the entire suite without those exclusions. Historical 1,619 passing
cases are baseline evidence only. Local five-scenario comparisons require
confirmed data scope, isolated outputs and preservation of canonical selectors.
No private-source or provider run is performed during specification preparation.

Record branch, baseline, exact tested-source fingerprint, commands, counts,
exclusions, warnings, failures and evidence per AC after approved implementation.
Distinguish planning coverage from human factual/quality review. Stop at local
review with unstaged/uncommitted scope, separate final digest, full tracked/new
file diffs and owner inventory. Explicit publication, independent review, final
acceptance and separate integration follow. Finding 01 stays open until evidence
establishes the approved correction; current-baseline acceptance does not close it.
