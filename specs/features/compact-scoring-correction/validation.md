# Compact scoring correction validation

Current stage is **AWAITING FINAL ACCEPTANCE** at [af30936](https://github.com/AlaaBadawii/Resume_Assistant/commit/af30936f7d78781ee4a0fa640cdfa4fc621e6a0f).

The owner reports independent APPROVE WITH NON-BLOCKING OBSERVATIONS for this exact commit. Earlier handoff acceptance was recorded while independent review was pending. It does not establish explicit final feature acceptance after that recommendation. The audit inference of ACCEPTED is superseded. Final acceptance and separate merge authorization are pending. The pinned review link and individual observations were not supplied. The December 12 audit independently reran the synthetic suite with 1,625 passed, seven deselected and 11 warnings. See [audit evidence](../../../docs/audits/2026-12-12-project-audit.md).

The December 10 local-review record follows. The owner approved
the complete package, full priority-vector scorer, policy 2.1.1 and the five
isolated local-only private reevaluations. The plan below is retained; executed
evidence follows. No final acceptance or publication is claimed.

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

## Executed evidence — 2026-12-10

Branch `feature/compact-scoring-correction`, baseline
`532023a228c0dd1622455c5f3c7b52547f2f63ec`, independently verified against remote
main before branching. No pre-existing owner changes. No dependencies, extraction,
matching, schema version, search limits or canonical selectors changed.

Tested scope: src/resume_assistant/section_plan.py,
src/resume_assistant/section_planner.py, tests/test_compact_coverage.py,
tests/test_cover_letter.py, tests/test_compact_scoring_correction.py and
tests/fixtures/planning/historical_priority_plans.json.
Tested-state SHA-256 (scope.py, baseline plus literal paths/modes/content):
`b65093ee59a4d8c2839172325ce2d76c59a7ede30c5901f43f1fe872bbea3a52`.
All six files were byte-compared with the isolated test snapshot. Documentation
was updated afterward; the final review digest is outside covered files in the
conversation handoff.

| Criterion | Actual evidence |
|---|---|
| CSC-AC01 | Frozen synthetic inputs and 2.0.0/2.1.0 plans produced by unmodified baseline before code edits. Source-aware replay succeeds; Finding 01 corrected policy picks Project 1 while frozen 2.1.0 picks Project 2. Independent complete rank-vector oracle covers all 256 four-entry rank assignments and four nonzero caps, with required/preferred coverage, secondary sources and ties. Updated 32 seeded production-pool oracle includes first-citation ranks; existing duplicate/partial/other-category cases pass. |
| CSC-AC02 | Focused/full suites retain zero/full project caps, fixed-section coverage, final section-cap exclusion, whole-group/qualifier accounting, corruption and source mismatch rejection. All 15 private plans account for every one of 1,043 records exactly once and validate against their original source publication. |
| CSC-AC03 | Frozen baseline JSON replays both historical policies. Corrected JSON round-trip/source validation passes, policy substitution with differing selection is rejected in both directions, existing unknown-policy rejection passes. Plan schema remains 2.0.0. |
| CSC-AC04 | Equal-budget 2.0.0/2.1.0/2.1.1 prepared-run controls reject cross-policy reuse and permit same-policy reuse. New offline end-to-end letter test first prepares 2.1.0, rebuilds under 2.1.1, then reuses 2.1.1; budgets are identical and provider-call counts confirm the cache behavior. Existing CLI/resume/letter consumer cases pass. |
| CSC-AC05 | Independent exact oracle and forced-bounded rank sweeps pass; bounded results score at least their seed. Existing hash-seed stability, 10,000 swap-limit counter and complementary-group bounded gap remain passing. Runtime/coverage measurements below retain the nonoptimality limitation. |

### Commands and isolation

Created `/tmp/csc-synthetic-cjrb0s4h` with a clean `git archive HEAD`, overlaid
working src/tests, then used the baseline mission's audit hook and clean-env
wrapper. The wrapper sets the temporary cache/config paths, disables analytics,
hub access, third-party pytest plugins and bytecode/cache writes, blocks original
private files and .env, and permits only loopback network endpoints. Existing
`/tmp/opencode` fixture prerequisite was present/prepared. Loopback/converter
checks ran with sandbox permission under this external-network guard.

```sh
/tmp/csc-synthetic-cjrb0s4h/run tests/test_compact_scoring_correction.py tests/test_compact_coverage.py tests/test_section_planner.py tests/test_planner_cli.py tests/test_planning_acceptance.py tests/test_planning_pipeline.py tests/test_pipeline_and_ui.py tests/test_cover_letter.py -q
```

Result: **434 passed in 30.80s** (`focused.log`).

```sh
/tmp/csc-synthetic-cjrb0s4h/run tests -q \
 --deselect=tests/test_evidence.py::test_evidence_ids_are_deterministic \
 --deselect=tests/test_evidence.py::test_catalog_pydantic_round_trip \
 --deselect=tests/test_extractor.py::test_extraction_does_not_modify_source \
 --deselect=tests/test_extractor.py::test_numbering_resolution_from_numbering_xml \
 --deselect=tests/test_section_detector.py::test_master_resume_top_level_section_count \
 --deselect=tests/test_section_detector.py::test_unclassified_blocks_for_preamble \
 --deselect=tests/test_template.py::test_master_resume_untouched
```

Result: **1,632 collected; 1,625 passed, 7 deselected, 11 existing python-docx
XML warnings, zero failed/skipped, 81.73s** (`full.log`). Focused counts overlap.
`.venv/bin/python -m pip check`: No broken requirements found (pip cache warning).
`git diff --check`: passed. Temporary runner/logs are local evidence aids; the
[baseline procedure](../baseline-and-master-validation/verification.md) supplies
portable isolation setup. Initial exploratory runs found two stale scorer-test
expectations and a strict enum fixture-reader error; controls were corrected.
An unisolated sandbox cover-letter run was interrupted without a final summary;
only the completed isolated runs above establish regression results.

### Bounded search measurements

Ran `/tmp/csc-synthetic-cjrb0s4h/run tests/test_compact_coverage.py::test_search_benchmark_against_independent_oracle -q -s`.
Four cases passed in 1.60s. These are single-run, environment-dependent timings
including fixture/matcher/planner work, not latency acceptance targets.

| Projects | Production seconds | Forced bounded seconds | Legacy / achieved / optimum skills |
|---|---:|---:|---|
| 10 | 0.0128 | 0.0090 | 6 / 9 / 9 |
| 40 | 0.4861 | 0.0684 | 9 / 12 / 12 |
| 41 | 0.0360 | 0.0439 | 8 / 11 / 11 |
| 85 | 0.0440 | 0.0412 | 5 / 11 / 12 |

Production uses exact search through 10,000 combinations, bounded search above
that threshold. The 85-project corrected objective changes the bounded search
trajectory: one-skill gap versus the previous recorded zero-gap run. This remains
within the approved seed floor and explicit nonoptimality contract. Do not claim
global optimality or monotonic improvement over 2.1.0 for bounded search.

### Five authorized private scenario reevaluations

`.venv/bin/python /tmp/reevaluate_csc.py` reused the original isolated managed
publication and five saved analyses/matches. All socket audit events were blocked.
Outputs were written to a fresh mode-0700 local temporary directory, with plan
files mode 0600. No provider, extraction or canonical regeneration was called.
A complete before/after SHA-256 inventory of all existing private files matched;
canonical DOCX identity also matched the loaded pair. No hashes, raw evidence,
claims, IDs or candidate strings are recorded here. Local aggregate evidence is
`/tmp/csc-private-summary.log`; the private output locator is local-only.

Each scenario validated historical 2.0.0, published 2.1.0 and corrected 2.1.1
plans against the original inputs/publication, for 15 successful validations.
Every plan retained seven sections and 3/3 project slots. Catalog/component
statuses are inherited from the same validated match; eligible/selected counts
are unchanged between 2.1.0 and 2.1.1.

| Scenario | Total selected 2.0.0 / 2.1.0 / 2.1.1 | Eligible → selected under 2.1.1, requirement 1 / 2 |
|---|---|---|
| RAG and MCP | 367 / 367 / 367 | 18 → 8 / 8 → 6 (both supported) |
| Python backend | 391 / 391 / 391 | 33 → 10 / 4 → 1 (both supported) |
| Assisted development and SDD | 391 / 391 / 391 | 0 → 0 (not assessable) / 4 → 1 (supported) |
| Multimodal applications | 391 / 290 / 290 | 2 → 1 / 3 → 2 (both supported) |
| Low overlap | 391 / 391 / 391 | 0 → 0 / 0 → 0 (both not assessable) |

All five corrected selections equal their 2.1.0 selections: no scenario-level
coverage gains/regressions from this correction. Multimodal support improvement
over 2.0.0 is preserved. Incomplete source classification still limits negative
conclusions. Coverage does not establish semantic entailment, output quality,
layout or submission readiness. Historical privacy exposure, runtime skill
integration observation and other baseline NBOs remain unresolved.

### Local review and remaining gates

Finding 01 has an implemented, tested correction in this working tree; its
historical record is preserved. Closure/acceptance awaits local owner review,
explicit publication, independent review and final owner acceptance. Older
readers may reject 2.1.1. All feature changes remain unstaged and uncommitted.
Inspect `git diff HEAD`, `git diff --cached`, and
`git ls-files --others --exclude-standard`. Inspect each new text file using
`git diff --no-index -- /dev/null <file>` (exit 1 means differences).

Complete feature inventory (13 modified, two new; no deletions or owner exclusions):

```text
docs/PROJECT_STATUS.md
docs/planning.md
specs/README.md
specs/engineering/open-decisions.md
specs/features/README.md
specs/features/compact-scoring-correction/requirements.md
specs/features/compact-scoring-correction/spec.md
specs/features/compact-scoring-correction/validation.md
specs/roadmap.md
src/resume_assistant/section_plan.py
src/resume_assistant/section_planner.py
tests/fixtures/planning/historical_priority_plans.json
tests/test_compact_coverage.py
tests/test_compact_scoring_correction.py
tests/test_cover_letter.py
```

New files are the frozen synthetic JSON and test_compact_scoring_correction.py.
Final static review checked 52 local links, all reviewed text and new-file diffs,
synthetic fixture literals, credential signatures, empty index and unchanged
tested source bytes. No private artifacts belong to this inventory.
