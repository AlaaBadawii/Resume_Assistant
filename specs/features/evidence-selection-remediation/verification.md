# Compact evidence selection verification

Implementation checkpoint `c5bf4ea`, based on application baseline `c26b020`. The owner approved implementation, both search limits, the policy discriminator and the review surface. The later owner decision and publication checks are recorded below. The historical baseline and Master validation decisions retain their original scope.

## Acceptance evidence

| Criterion | Observation |
|---|---|
| AC-01 | The private multimodal plan kept groups 1, 13 and 14 in source order and retained evidence for both supported requirements within the original three slots. |
| AC-02 | All 32 seeded seven-project fixtures agreed with an independent set-union oracle on the winning combination, including source ties. Separate fixtures exercise complementary and split groups, repeated terms, filler, later secondary groups, preferred and other-category relevance, and a demonstrated bounded-search gap. See benchmarks below. |
| AC-03 | The RAG and Python first citations stayed unmapped. The review independently attributed 8 and 10 selected lexical alternatives. A controlled CLI case rejected an unmapped preamble, contact metadata, a structural heading and a token fragment, leaving one eligible alternative. |
| AC-04 | Catalog and component statuses replayed against the original matcher for all five private inputs. Tests distinguish partial required support from full required and preferred support, give partial preferred components no extra scoring tier, and require language and level in the same eligible record. The low-overlap control retained zero support. |
| AC-05 | Synthetic zero and full project caps, a one-slot conflict, a binding output-section cap and support in a fixed section passed. Two disjoint groups with one slot retained the earlier tied group. The other component had eligible evidence excluded by the content budget. |
| AC-06 | Whole-group control retained a title, work description and in-progress qualifier together. All 1,043 private records received exactly one final outcome per policy per scenario. Source-aware replay included the original manifest identity. A substituted policy selecting different evidence failed replay. The regression suite covers altered sources, grouping and provenance. |
| AC-07 | Full synthetic plan serialization and review matched under Python hash seeds 11 and 37. Exact ties use source ordinals. Bounded seeds and swaps are evaluated in deterministic order. Forced bounded and automatic bounded runs returned the same coverage on the benchmark pools. |
| AC-08 | All five saved 2.0.0 compact plans and all five new 2.1.0 plans validated with the same schema 2.0.0 reader. Unknown policy was rejected. Equal-budget implicit and explicit compact requests missed the prepared cover-letter cache across policies. The existing same-policy reuse, extraction, legacy replanning, resume and letter consumer tests are in the full gate. |
| AC-09 | The five private comparisons below used the existing isolated managed publication and unchanged controlled analyses/matches. The canonical DOCX digest agreed before and after verification. |
| AC-10 | The CLI validated each original artifact set before printing local ordinals, status and exclusion reasons. Synthetic review preserved file contents and modification times and passed with socket creation forbidden. Coverage measures lexical representation. Claim meaning, strength of experience, prose, layout and submission readiness require separate review. |

## Five private comparisons

All ten plans retained seven output sections and used 3/3 project slots. Catalog statuses and original requirement associations were identical under both policies. Each witness column gives the eligible record count followed by selected counts under the historic and explicit compact policies. Project ordinals are one-based within the eligible source pool.

| Scenario | Catalog statuses | Witnesses for first requirement | Witnesses for second requirement | Projects, historical → explicit compact | Total selected, old → new |
|---|---|---|---|---|---|
| RAG and MCP | supported, supported | 18 eligible, 8 → 8 | 8 eligible, 6 → 6 | 1,2,9 → 1,2,9 | 367 → 367 |
| Python backend | supported, supported | 33 eligible, 10 → 10 | 4 eligible, 1 → 1 | 1,2,3 → 1,2,3 | 391 → 391 |
| Assisted development and SDD | not assessable, supported | 0 eligible, 0 → 0 | 4 eligible, 1 → 1 | 1,2,3 → 1,2,3 | 391 → 391 |
| Multimodal applications | supported, supported | 2 eligible, 0 → 1 | 3 eligible, 0 → 2 | 1,2,3 → 1,13,14 | 391 → 290 |
| Low overlap | both not assessable | 0 eligible, 0 → 0 | 0 eligible, 0 → 0 | 1,2,3 → 1,2,3 | 391 → 391 |

The multimodal plan exchanged two larger background groups for two smaller directly relevant groups. Its 101-record reduction followed from selecting whole entries. All ten source-aware CLI reviews succeeded. Incomplete catalog coverage still limits negative conclusions. New plan generation, serialization, replay and isolated publication took 0.58–0.85 seconds per private scenario in one local run. Historical generations, plans and canonical processed selectors were preserved.

## Performance and coverage gaps

Python 3.12.14, three slots, twelve synthetic required skills. Timings include fixture construction, matching and in-memory planning. Each reference optimum exhaustively evaluates combinations with independent Python sets. These are single-run measurements during local regression, with no latency threshold specified by the owner.

| Projects | Combinations | Automatic policy | Legacy / achieved / optimum distinct skills | Automatic seconds | Forced bounded seconds |
|---:|---:|---|---|---:|---:|
| 10 | 120 | exact | 6 / 9 / 9 | 0.0146 | 0.0110 |
| 40 | 9,880 | exact | 9 / 12 / 12 | 0.1446 | 0.0503 |
| 41 | 10,660 | bounded | 8 / 11 / 11 | 0.0356 | 0.0353 |
| 85 | 98,770 | bounded | 5 / 12 / 12 | 0.0388 | 0.0324 |

The private pool used exact enumeration of 1,771 combinations. Exact search optimizes the specified score with fixed non-project selections and the final section cap. Above 10,000 combinations, the planner keeps the better legacy or greedy seed and accepts improving whole-group swaps. A 520-group synthetic control counted exactly 10,000 swap evaluations, in addition to seed scoring. Greedy seed cost grows with group count and cap. The refinement limit bounds swaps only.

On a deliberately complementary three-component compound, exact search represented one complete required skill. Forced bounded search represented zero. The three replacements together improve the score, while no single replacement improves the seeded combination. The bounded result cannot score below its legacy seed but has no global optimality guarantee. A budget exclusion in review describes the selected outcome and does not prove infeasibility.

## Reproduction and privacy

- Use the isolated export, seven exact pytest deselections, guard and runtime environment from the [accepted baseline procedure](../baseline-and-master-validation/verification.md). Export the implementation checkpoint with `git archive c5bf4ea`. The synthetic tree contains no private source or .env. The Python guard permits loopback and denies external socket destinations. Fresh temporary caches, local Writer, OpenSSL and the existing /tmp/opencode parent support the integration tests.
- Run `tests/test_compact_coverage.py` with pytest `-qs` in that runner for the oracle, benchmark and privacy checks. It passed 21/21 in 3.63 seconds. During fixture development a frozen budget assignment and an invalid synthetic classification context failed validation. Both fixtures were corrected before the final gates.
- For each baseline scenario, use its analysis, match and isolated candidate manifest with `plan-sections --preset compact-1page` and a fresh Git-ignored output. Use `review-coverage` with those inputs and each historical/new plan. Compare statuses, selected and eligible counts, original-citation outcomes and source-order group membership. The [planning guide](../../../docs/planning.md#explicit-compact-selection-and-local-coverage-review) documents local reference indexing.
- The existing version field identifies changed selection semantics independently of serialized budget values. Older readers limited to planner 2.0.0 can reject a new compact plan. No dependency, extraction format, persisted skill claim, or plan-schema migration was needed. No provider generation or canonical regeneration was performed.

## Final gates and publication decision

**IMPLEMENTED — AWAITING REVIEW.** The final isolated suite at `c5bf4ea` collected 1,626 tests. All 1,619 selected tests passed in 102.48 seconds, with seven documented private-source deselections, zero failures, zero skips and the same eleven python-docx XML warnings as the accepted baseline. The earlier four-control intermediate run passed 1,601 selected tests. Counts overlap. The final run adds 21 compact selection cases and one equal-budget cache regression to the baseline. Dependency and Git integrity checks succeeded. Git reported existing dangling objects; they were left in place.

**Feature push held at the privacy gate.** Local main already contained `c26b020` when the feature branch was created. Origin main was still `213416e`. The complete outgoing diff includes an inherited test fixture at `c26b020` containing an exact private educational record alongside the corresponding institution. Related fixture data already exists on origin main. Publishing the current branch would also publish the unpublished parent and its new fixture lines. This overlap was outside the four feature checkpoints and outside the authorized data scope for publication. The remote was inspected read-only. No push, merge, branch deletion or history rewrite was performed. Publication requires an owner decision on preparing privacy-clean ancestry while preserving the original local checkpoints.

## Privacy-clean publication

The owner approved the implementation with four non-blocking observations, subject to successful privacy-clean publication verification.

1. Bounded search can miss the global optimum.
2. Older application versions may reject planner version 2.1.0.
3. Coverage review is available through the local CLI only.
4. Planning coverage measures evidence representation. Generated document quality requires separate evaluation.

The original local main remains at `c26b020`, and the original feature branch remains at `8671b71`. The publication candidate was built on the independently queried origin/main tip `213416e`. Each counterpart records its original commit in its message. The two lines of history share the upstream base. The publication branch is `feature/evidence-selection-remediation-clean`.

| Original local checkpoint | Publication counterpart | Work preserved |
|---|---|---|
| `c26b020` | `f61f6d2` | Stage 5 hardening, layout and regression controls |
| `35c4d34` | `cb9a47d` | Governance, approved documentation and baseline evidence |
| `eca0246` | `8d30843` | Branch workflow and initial compact selection tests |
| `c5bf4ea` | `29d399d` | Selection, replay, CLI review and regression coverage |
| `8671b71` | `af8d55c` | Original verification, roadmap and decision ledger |

**Equivalence.** Compared the complete Git trees at each pair. Every application source tree had the identical Git object ID. The first pair differed only in one test file and the historical project ledger. Each subsequent pair also differed in the baseline verification document. The fixture uses invented education, institution, location and date values, preserving the long-line layout, date abbreviation, header and contact-filter behavior and assertions. Historical documents retain the decisions and aggregate results. Personal attribution, identifying fixture details, a source fingerprint and example achievement values were removed where applicable. All other files, including dependencies, prompts, policies, schemas, and accepted regression tests, were byte-identical at corresponding checkpoints. The final publication record adds documentation only.

**Privacy audit.** Each counterpart was sanitized and checked before its first commit. Enumerated the objects reachable from the candidate and absent from the verified upstream base with `git rev-list --objects 213416e..HEAD`. Examined whole historical blobs, commit metadata, paths, and per-checkpoint changes. Local comparisons covered source hashes, evidence IDs, long resume records, identity/contact records, personal profile addresses, known fixture literals, and normalized nine-word source fragments. Credential checks included signatures, literal assignments and comparison with configured credential values. The only reviewed long-text overlap was a generic source section heading in a structural test. The outgoing history contained no detected candidate-specific content, credentials, private artifacts, or binary outputs. Publication commit metadata uses a role identity. Detection has the limits of the known reference data and patterns.

**Upstream concern — high privacy impact for the candidate.** The already-published baseline contains an education fixture with linked credential, institution, location and dates. An inherited exclusion test also contains plaintext candidate-identifying markers, including name and profile-related information. Related details in historical documentation permit correlation. The audience includes anyone who can read those revisions or has an existing clone; actual access and repository visibility were not established by this check. The publication candidate replaces the affected education fixture. The older exclusion test is an unchanged upstream object. Same-origin branch creation sends verified new objects and introduces no new repository audience; the ordinary diff against the base can still display deleted historical values. Treat prior revisions and comparison views as sensitive. A historical cleanup or change of repository visibility requires separate owner authorization.

**Regression procedure.** Exported `af8d55c` with `git archive` into a fresh private temporary directory and used the project virtual environment against that tree. Reused the accepted runner's synthetic-only inputs, external Python network guard, loopback allowance, disabled analytics and seven documented private-source exclusions. The focused resume-generation fixture and compact-selection modules passed **85/85 in 24.12 seconds**. The private scenarios retain their recorded acceptance evidence. Production sources are identical and canonical artifacts were not regenerated.

**Publication checks passed.** Python 3.12.14 and pytest 9.2.0 collected 1,626 cases. All 1,619 selected tests passed in 125.88 seconds, with seven authorized private-source deselections, zero failures, zero skips and eleven existing XML warnings. The selected count and warning distribution agree with the original implementation gate. The focused tests overlap this count. Dependency consistency, Git object integrity, whitespace checks, preserved ref identities and common ancestry all passed. The owner’s conditional acceptance is recorded as **APPROVED WITH NON-BLOCKING OBSERVATIONS**. The remaining integration gate is explicit owner authorization to merge the reviewed publication branch into main.

## Independent review follow-up at dd7d247

**IMPLEMENTED — AWAITING REVIEW.** The latest owner instruction confirms that final acceptance remains pending. It supersedes the prior final acceptance wording. The independent GitHub review confirmed publication, the six-commit clean ancestry, unchanged remote main, and the principal implementation and regression controls. Prior test results and publication audits remain historical evidence. Finding 01 requires an owner decision before a correction is implemented.

### Finding 01 — material plan conformance difference

The approved plan specifies sorted existing priorities for the retained project entries. Existing evidence priorities are 0 for required first citations, 1 for preferred first citations, 2 for remaining other-category first citations, and 3 for background. An entry takes its minimum member priority. The implementation instead counts entries intersecting the original other-category citation set. That set is captured before removing required/preferred citations. Equal coverage of distinct supported skills does not guarantee equal citation-based entry priorities because eligible alternatives can represent the same skill without carrying its first citation.

A production-planner synthetic probe uses two primary heading-defined projects in source order, one slot, required skill Amber, and responsibility Operate instruments. Project 1 contains Amber. Project 2 contains Amber and Operate instruments. The matcher cites Project 1 for Amber and Project 2 for the responsibility. Both one-project selections represent one complete required skill. No partial required or preferred skills intervene.

| Candidate | Required coverage | Existing priority vector | Other-hit count |
|---|---:|---|---:|
| Project 1 | 1 | [0] | 0 |
| Project 2 | 1 | [2] | 1 |

Current production selection chooses Project 2. Lexicographically minimizing the sorted full existing priorities chooses Project 1. This is a deterministic counterexample under the actual catalog, matcher, grouping, budget and planner contracts.

A narrower binary projection would be equivalent. For fixed k and retained projects with only priorities 2 and 3, sorted vectors favor exactly the combinations with more rank-2 entries. Exhaustive enumeration checked all flag vectors, cardinalities and candidate pairs for pool sizes 1 through 6. However, the implementation's pre-subtraction other-citation set can overlap required or preferred citations, and existing ranks include 0 and 1. The broader contracts do not enforce the binary restriction. Final section caps also require evaluating only retained entries.

**Severity and impact.** Medium functional conformance issue. The fourth scoring tier can choose a different project after the higher coverage tiers tie. Source integrity and factual support remain validated, but the implementation's exact-search guarantee applies to its implemented objective. It does not establish optimality for the approved full-priority-vector objective. Existing AC-02 evidence lacked this priority conflict and therefore did not establish complete plan conformance.

**Smallest proposed correction, pending approval.** Replace the fourth score element with the sorted vector of each retained entry's existing minimum evidence priority, ordered to prefer lower priority values. A maximization score can negate each element of the ascending sorted vector. Use an empty vector when projects do not survive the final cap. Retain the first three coverage tiers, primary-tier preference, source tie-breaker, grouping and budgets. Remove the now-unused other-hit input and bookkeeping if approved. This adopts the approved plan's full existing-priority interpretation. If the owner intended a binary other/background projection instead, explicitly amend the plan and define whether overlapping citations count. No application code or tests were changed in this follow-up.

Changing that score would affect deterministic replay of published 2.1.0 artifacts. The smallest source edit alone is insufficient for historical compatibility. Before implementation, approve preserving the published 2.1.0 evaluator and introducing a distinct corrected policy identity, provisionally 2.1.1, with requested-policy cache separation and source-aware replay. Alternatively, the owner must explicitly approve retiring the published policy contract. A version decision is material under the approved compatibility requirements.

**Regression criteria for the proposed correction.**

- The two-project counterexample selects Project 1 under the corrected policy and Project 2 under the published policy.
- Exhaustive independent tuple comparison covers ranks 0 through 3, overlapping original citations, equal coverage through eligible alternatives, multiple slots and primary/source ties.
- Exact and forced bounded scoring use the same objective. The bounded result remains at least as good as the legacy seed under that objective.
- Final-cap cases score surviving entries only, and fixed non-project evidence contributes to the higher coverage tiers.
- Historical 2.0.0 and published 2.1.0 plans replay unchanged. Equal budgets cause cache misses across the corrected and historical policies.
- Re-run the relevant synthetic gates and full isolated suite after an approved implementation. Reevaluate the five private scenarios locally before claiming corrected-policy acceptance.

### Finding 02 — permanent workflow and current status

AGENTS.md now requires whole outgoing-history privacy, secret and scope audits before each push, publication of the verified feature branch, commit-pinned GitHub review links, independent review before final owner acceptance, and explicit owner authorization to merge. The specification, roadmap, task record and project ledger now record IMPLEMENTED — AWAITING REVIEW. The four previously recorded non-blocking observations remain applicable.

### Proposed integration procedure

After correction approval, implementation, verification, publication, independent review and explicit owner acceptance, obtain a separate merge authorization. Review the exact published tip against a freshly verified origin/main. Create an isolated integration checkout from origin/main with a distinct branch name. Verify the clean branch descends from the reviewed upstream base and that the unsanitized c26b020 and original feature tip 8671b71 are not its ancestors. Compare the complete proposed outgoing object set against the publication audit.

Use an owner-authorized GitHub PR merge targeting remote main from the clean feature branch, after confirming the pinned head has not changed. Avoid using the existing local main as the integration source. Preserve that local branch and the original feature branch at their recorded checkpoints. Retrieve the resulting remote main into a distinct local integration branch for verification. An explicit push refspec, a verified ancestry check and the complete outgoing-history audit are required before any later publication from that checkout. This procedure is a proposal for later authorization.

The upstream privacy exposure remains a separate unresolved issue with high potential candidate privacy impact. Existing revisions and comparison views can reveal education and identifying marker data. This follow-up does not resolve historical access or retention. Any cleanup of remote history requires a separate owner decision.

### Follow-up verification and review references

The local synthetic probe used the repository's project_catalog and analysis builders, added the one quoted responsibility to JobDescriptionAnalysis, then ran CandidateJobMatcher and SectionPlanner with max_projects=1 and compact=True. It asserted selection of the second project. An independent exhaustive binary-vector comparison established the limited equivalence described above. The compact regression module passed **21/21 in 2.21 seconds** with the project virtual environment. Application sources, fixtures, dependencies and canonical data were untouched, so the prior full-suite result remains the application baseline. Git whitespace, whole outgoing-object privacy/credential scans and source-fragment comparison passed before publication.

The independent review input is pinned at dd7d2471ecade40b6fea416cd3f8410bb0d2dd11. The scorer in section_planner.py and approved plan at that commit establish the compared behavior. The follow-up publication report supplies the exact resulting head and commit-pinned GitHub links for independent review. Final owner acceptance and merge authorization remain pending.
