# Evidence-selection investigation

Historical observations at `c26b020`. The adjacent feature specification owns the proposed requirements.

## Reproduction and decision trace

At c26b020, reopened the isolated committed pair, loaded the five synthetic analyses, matches and saved compact plans, and rebuilt each through SectionPlanner.plan with its original budgets and generation identity. All five rebuilt plans equaled their saved plans. Used the actual grouping, eligibility, source ordering and lexical predicate for the following measurements. No private text or evidence IDs are needed to reproduce the defect synthetically.

1. CandidateJobMatcher scans original record content in catalog order, excluding identity/contact types. For an ordinary component it stops at the first exact normalized technical-token match. Unclassified text can qualify. The match contains one original citation per such component, even when many occurrences exist. Language/level has a separate same-record rule. [Matcher](../../../src/resume_assistant/matching.py)
2. SectionPlanner._build_plan assigns required/preferred/other priority to those cited IDs only. An unmapped preamble is excluded before section selection. The planner partitions eligible content by output destination, sorts by original coordinates and builds indivisible entries from source section instances, heading spans and table/merge ancestry. Ambiguous spans stay unresolved. [Planner](../../../src/resume_assistant/section_planner.py)
3. In _select_section_evidence, an entry takes the **minimum** member priority. Projects sort by (primary or secondary source tier, minimum priority, source entry index). Secondary is identified by tokens in the source section reference. The best single citation can promote an entry within its tier. The number of distinct requirements covered, newly covered components, repeated occurrences and group length do not enter the comparison.
4. In the actual multimodal pool there were **10 primary and 13 secondary groups**. The only original required citations belonged to secondary groups 13 and 14 (one-based source ordinals), containing 9 and 8 records respectively. Their keys start with (1,0). All ten primary keys start with (0,3). The effective compact cap was three whole projects. Primary groups 1, 2 and 3 consumed it with 108, 81 and 37 records; no exact evidence for either requirement survived. Both exclusions occurred at the project cap, before the output-section cap. Source order was restored for rendering. Either one primary plus groups 13 and 14 is a concrete three-slot witness for retaining both original citations. Group sizes describe the outcome; they do not cause it.
5. The matcher’s coverage is copied unchanged into the plan. The section cap and final skill filtering can subsequently remove selected support. Per-record exclusion reasons identify mapping, eligibility, group budget or section cap. They do not by themselves say why a *requirement* lacks representation. Source-aware validation faithfully rebuilt this exact policy. It cannot certify the policy's usefulness.

### Five-scenario comparison baseline

Pairs below are **eligible exact records / selected exact records** for each requested phrase in order, using the production lexical predicate. Selected project ordinals are source order. These counts describe text, not proficiency. All five consumed 3/3 project slots and passed the existing source checks.

| Scenario | Catalog support in request order | Eligible / selected | Selected project groups |
|---|---|---|---|
| RAG and MCP | supported, supported | 18/8, 8/6 | 1, 2, 9 |
| Python backend | supported, supported | 33/10, 4/1 | 1, 2, 3 |
| Assisted development and SDD | not assessable, supported | 0/0, 4/1 | 1, 2, 3 |
| Multimodal applications | supported, supported | 2/0, 3/0 | 1, 2, 3 |
| Low overlap | both not assessable | 0/0, 0/0 | 1, 2, 3 |

RAG and Python illustrate a different failure: exact wording survived but the first citation has no planner destination. A component can have eligible support even when its first citation is unusable. The prior mission recorded repeated exclusions of three newly described project records. Exclusion alone establishes neither a defect nor entitlement to a slot. Evaluate each group against the job and its competing groups. [Prior verification](../baseline-and-master-validation/verification.md)

### Candidate-independent probes actually run

Used in-memory schema-valid catalogs with generic heading-based project groups, literal required terms, the repository's test builders, real matcher, compact budgets and real planner. No application or test files were edited.

| Synthetic arrangement in source order | Observed decision |
|---|---|
| Twenty filler records in primary group A; both required terms in secondary B; one slot | A wins. Both supported requirements are omitted. |
| Same data with B primary | Later, smaller B wins. Source order and size alone do not displace direct support. |
| Primary A covers X; primary B covers X and Y; one slot | A wins. B has the first Y citation but ties on best priority. Both could fit in B alone. |
| Primary A covers X; B covers X and Y; C covers Z; two slots | A and B win. Repeated X consumes capacity across whole groups; B and C would represent all three. |
| X and Y each in a separate primary group; one slot | Only X survives. Full coverage is genuinely impossible. |
| Unclassified first X, then irrelevant primary A, then eligible primary B with X; one slot | Match supported. B receives no citation-based priority; A wins. |
| Absent requirement, two background projects | No evidence found in the synthetic complete catalog; source-first background survives. The actual incomplete catalog conservatively reports not assessable. |
