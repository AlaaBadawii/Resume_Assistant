# Roadmap and approval index

**Controlled Git publication — IMPLEMENTED — AWAITING LOCAL REVIEW.** Local implementation and commits stop for owner code review. Only explicit invocation of the repository push skill authorizes exact-commit publication. [Skill verification](../features/controlled-git-publication/verification.md).

**Compact evidence selection — IMPLEMENTED — AWAITING REVIEW.** Publication at `dd7d247` was independently confirmed. Final owner acceptance is pending. Review Finding 01 identified a material scoring conformance question. A correction and historical-policy decision await owner approval. The clean branch remains `feature/evidence-selection-remediation-clean`. [Feature verification](../features/evidence-selection-remediation/verification.md).

**Previous Master validation review.** Master validation received partial acceptance for source and publication integrity, snapshot/catalog identity, observed body/table fidelity, provenance, stale-artifact detection and lexical matching. Compact selection was declined. Canonical regeneration is unauthorized. The [selection remediation specification](../features/evidence-selection-remediation/spec.md) subsequently received implementation authorization.


**Current owner decision — canonical-source continuation.** Engineering baseline APPROVED with non-blocking observations on temporary storage, XML warnings and reproducible isolation. The owner replaced the canonical DOCX. Local extraction and five actual-source scenarios are IMPLEMENTED — AWAITING REVIEW. Earlier staging and promotion gates are historical. Targeted planner review is recommended before canonical artifact regeneration. See the [mission findings](../features/baseline-and-master-validation/verification.md#canonical-source-continuation).


**December 6, 2026.** The owner accepted the five-file SDD foundation (`APPROVED` with non-blocking observations) and authorized the [engineering baseline and staged Master validation](../features/baseline-and-master-validation/verification.md). Fresh synthetic verification passed all 1,597 selected cases. Master validation and promotion are blocked on the missing staged DOCX. The application reviews below retain their own decision gates.

## Engineering baseline

The local workflow captures a Master DOCX, publishes an evidence snapshot/catalog pair, analyzes a supplied JD, matches qualifications, and plans a resume. Document generators use scoped evidence and persist a validated JSON artifact. Local renderers produce DOCX and PDF. The UI adds orchestration, caching, audit displays, and downloads. Use the [operator guide](../../README.md), [principles](../constitution/principles.md), and [technology record](../constitution/tech-stack.md) for the relevant contracts and constraints.

**Historical verification, November 28, 2026.** At commit `c26b02053e66422c2a25d287158f520374280e95`, the handoff reports **1,604 collected, 1,597 passed, 7 deselected, 0 failed, 11 existing warnings**. The seven exclusions cover real-Master cases. These are historical results. The December 6 run is recorded separately in the current mission record. [Historical result, §E](../../docs/PROJECT_STATUS.md#e-current-stopping-point)

## Delivery history

Runtime stages 1–5 mean extraction, JD analysis, matching, planning, and generation. Mission/phase numbers identify delivery and owner decisions. For example, Stage 5 repair work changes generation, while Phase 5/5.1 delivered orchestration and the UI. Mission 3.3 Stages A–E are its own planner review sequence.

| Historical identifier | Deliverable and owner status |
|---|---|
| Missions 1–1.3.2 | Foundation, environment, template, and handoff work have historical `IMPLEMENTED — AWAITING REVIEW` entries. See individual records for reviewed work and specific Git authorizations. |
| Mission 2 | Aggregate extraction deliverable `APPROVED` on November 20. Mission 2.1.2 also has explicit approval. Preserve child records as recorded, including the 2.2.4 independent review verdict. |
| Missions 3.1/3.1.1 and 3.2/3.2.1 | JD analysis and local matching, including their respective remediations, `APPROVED`. |
| Mission 3.3, Stages A–E | Deterministic section planning, including source-aware validation and managed integration, `APPROVED` at owner closeout on November 25. Parent Mission 3 remains `IN PROGRESS` in the ledger. |
| Phase 4 core | Evidence-bound resume JSON, structured DOCX, and optional Writer PDF export `APPROVED` on November 26. Runtime template filling remains future work. |
| Phase 4.4 (§P), Phase 5/5.1 (§Q) | Compact budgets/ranking and one-page layout, then cached orchestration, local Gradio UI, and auto-fit are `IMPLEMENTED — AWAITING REVIEW`. |
| Follow-ups §§R–T | First-click export and recruiter filenames, grounded role alignment, and pasted-JD hardening are `IMPLEMENTED — AWAITING REVIEW`. |
| Phase 6 (§U), follow-ups §§V–W | Grounded cover letters, repair reliability/diagnostics, and subsequent repair scoping, low-overlap selection and DOCX hardening are `IMPLEMENTED — AWAITING REVIEW`. The ledger indexes V/W under §E. |

Approval provenance and earlier review findings remain in the [mission ledger, §B](../../docs/PROJECT_STATUS.md#b-mission-history), [current handoff, §E](../../docs/PROJECT_STATUS.md#e-current-stopping-point), and [Phase 4 closeout, §O](../../docs/PROJECT_STATUS.md#o-phase-4--core-resume-generation-approved).

### Reading older guidance

The [planning guide](../../docs/planning.md) retains an earlier Phase 4 review state, describes PDF as future work, and describes a selected-only provider input. Use the dated §O decision for core approval and the [resume input builder](../../src/resume_assistant/resume_generator.py) and [supplemental skill regression](../../tests/test_resume_generation.py) for the scoped skill exception. The [JD guide](../../docs/job_analysis.md) documents the original Responses integration. Current provider and dotenv behavior varies by entry point. Earlier single-repair descriptions predate the pipeline settings recorded in §E. The [blank-template guide](../../docs/template_design.md) describes its preview environment. These documents retain their historical context until the relevant requirements are deliberately migrated.

## Release 1 milestones and gates

| Milestone | Depends on | Evidence for owner acceptance |
|---|---|---|
| 1. Establish this foundation | Approved discovery report | The five authorized documents agree on authority, contracts, status, and gates. Owner accepted the five files with NBO-01–03 on December 6. |
| 2. Establish the verified engineering baseline and validate the updated Master Resume | Foundation acceptance, approved milestone scope, and owner-supplied local DOCX | Complete the synthetic and private extraction gates below. Owner decides canonical replacement separately. |
| 3. Complete pending implementation reviews | Verified baseline and accepted source for private trials | Review compact fit and overflow, cold/cached runs, first-click exports, filenames, UI failure reporting, JD handling, and Stage 5 repairs. Assess letters separately, including citations, privacy, and stale-cache behavior. Record the owner decision for each pending scope. |
| 4. Evaluate real generated documents | Accepted workflow under evaluation and explicit authorization for the endpoint and private data scope | Review claim meaning against source, relevance and omissions against the JD, and final DOCX/PDF readability. Record corrections and whether the owner would submit each document. |
| 5. Improve and pilot the personal workflow | Evidence of problems in reviewed documents or actual applications | Specify only changes justified by observed problems. Record preparation time, corrections, submitted version, and repeat use during manual applications. Owner decides whether interactive correction or minimal tracking merits a feature spec. |

### Engineering baseline and staged validation gates

1. Run an approved synthetic subset with an injected transport. State the exact commit, commands, exclusions, network boundary, and results. Reconcile suite scope and discrepancies with the historical baseline before comparing totals.
2. Stage the updated regular DOCX privately, separate from the canonical Master and prior outputs. Run extraction only against separate private output selectors. Read the committed manifest and pair. Verify that the staged bytes, manifest, snapshot, and catalog agree on source identity and digest.
3. Review completeness flags, unsupported structures, unresolved details, and unclassified blocks. Trace representative roles, projects, education, skills, dates, and table entries from source location through evidence type and heading to the intended planner destination. Evaluate the new document on its own structure.
4. Present private review results without exposing candidate contents. Obtain explicit owner approval before canonical replacement. Any extraction, classification, or schema remediation needs an observed failure and a separately approved scope.

## Open decisions and Release 2

- Decide canonical replacement only after reviewing staged extraction and downstream evidence.
- Choose permitted provider endpoints and outbound data for private trials, including supplemental skill evidence. Decide how to retain generations, run directories, submitted versions, and download copies.
- Decide acceptable factuality, metric handling, and compact-layout trade-offs on the owner's actual documents. Accept pending implementations individually and decide when letters enter the personal pilot.
- Use pilot evidence to decide whether interactive correction or local tracking is worth building. Storage selection, including SQLite, belongs to an approved tracking decision.

Release 2 remains a long-term direction. Consider discovery, richer profiles and matching, follow-ups, interview preparation, analytics, integrations, or public release only after personal usage demonstrates value and the owner selects a scope. See the [product mission](../constitution/mission.md) for the full Release 2 direction and current exclusions.
