# Feature index · autonomous-personal-readiness-1

## Current sequence · 2026-12-17

[A10](phase-a-readiness-review/validation.md) and Phase A are INTEGRATED via PR #5.
See the [owner ledger](../../docs/PROJECT_STATUS.md), [handoff](../engineering/phase-b-handoff.md)
and [Phase B authorization sheet](phase-a-readiness-review/phase-b.md).

| M2–M3 package | Status and dependencies |
|---|---|
| B1 [current-source-regeneration](current-source-regeneration/validation.md) | ACCEPTED following A10, A2/A3 and explicit canonical authority. |
| B2 [compact-document-usability](compact-document-usability/validation.md) | BLOCKED after evaluation on accepted B1 and A7/A9. Resolve D02, review findings and obtain owner layout acceptance. |
| B3 [workflow-cache-acceptance](workflow-cache-acceptance/validation.md) | BLOCKED. Independent checks used A4/A8. Formal evaluation requires accepted B2, D01 correction and owner workflow review. |
| D01 [letter-export-isolation](letter-export-isolation/spec.md) | INTEGRATED via PR #7 (`958b14c506ddc3aeba683f53c85882a6d9b80001`, commit `d2f3fa2`). M3, B3 AC2, A4/A8. |
| D02 [course-title-integrity](course-title-integrity/spec.md) | LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 1) under [Mission 02 delegation](../engineering/mission-02-delegation.md). M3, B2 AC2, B1 and A5. |
| D03–D05 [evidence-presentation-integrity](evidence-presentation-integrity/spec.md) | LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 2) under [Mission 02 delegation](../engineering/mission-02-delegation.md). M3, B2 findings D03–D05. |
| D08 [role-specific-selection](role-specific-selection/spec.md) | LOCAL TECHNICALLY VERIFIED (projection/prompt improvements); Planner Policy `2.2.0` PROPOSED — AWAITING OWNER APPROVAL. M3, B2 finding D08. |
| D06/D07/D09 [document-reliability](document-reliability/spec.md) | LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 4) under [Mission 02 delegation](../engineering/mission-02-delegation.md). M3, B2 findings D06, D07, D09. |
| D10 [professional-resume-template](professional-resume-template/spec.md) | LOCAL TECHNICALLY VERIFIED (Mission 02 Stage 5) under [Mission 02 delegation](../engineering/mission-02-delegation.md); `executive` retained as default fallback. M3, B2 finding D10. |

Owner requested both proposals before B2/B3 acceptance to address the
[blocking findings](../engineering/phase-b-findings.md). Neither requires
acceptance of the affected evaluation to propose a fix. Complete each
feature's review and integration gates before starting the next one.

### B4–B6 · PLANNED, unexecuted and blocked by prerequisites

- B4a [resume-quality-evaluation](resume-quality-evaluation/spec.md) · B1–B3 accepted and A5 grounding and repair checks
- B4b [letter-quality-evaluation](letter-quality-evaluation/spec.md) · B1–B3 accepted and A5 letter projection and validation checks, independent of B4a
- B5 [personal-use-pilot](personal-use-pilot/spec.md) · B4a and B4b accepted, B3 workflow checks and owner confirmation of targets
- B6 [personal-readiness-closeout](personal-readiness-closeout/spec.md) · B5 completed, B1–B5 records available and A10 evidence current

## Historical status entries in reverse order

### a10 · phase-a-readiness-review · LOCAL TECHNICALLY VERIFIED

The December 16 [A10 assessment](phase-a-readiness-review/validation.md)
preceded owner review, integration and the restricted B1 decision.

## a9 · synthetic-document-usability · LOCAL TECHNICALLY VERIFIED

See specs/features/synthetic-document-usability/validation.md. Next A10.

## a8 · synthetic-workflow-validation · LOCAL TECHNICALLY VERIFIED

See specs/features/synthetic-workflow-validation/validation.md. Next A9.

## a7 · export-validity-validation · LOCAL TECHNICALLY VERIFIED

See specs/features/export-validity-validation/validation.md. Next A8.

## a6 · review-status-disclosure · LOCAL TECHNICALLY VERIFIED

See specs/features/review-status-disclosure/validation.md. Next A7.

## a5 · generation-reliability-review · LOCAL TECHNICALLY VERIFIED

See specs/features/generation-reliability-review/validation.md. Next A6.

## a4 · workflow-run-isolation · LOCAL TECHNICALLY VERIFIED

See specs/features/workflow-run-isolation/validation.md. Next A5.

## a3 · publication-integrity-validation · LOCAL TECHNICALLY VERIFIED

See specs/features/publication-integrity-validation/validation.md. Next A4.

## a2 · publication-boundary-hardening · LOCAL TECHNICALLY VERIFIED

See specs/features/publication-boundary-hardening/validation.md. Next A3.

## Historical authority · December 16 Phase A continuation

Compact scoring 2.1.1 was accepted and integrated via PR #4. The owner
authorized charter v1 through A10, F01–07, sequential local checkpoints,
bounded independent review and synthetic Phase B preparation. No private
execution, live services, publication or final acceptance. Earlier narrower
authorizations and stopping points below are historical. F03/F04 passed
independent review. AC5e corrects the F05 deletion gap. Stage one review
completed. A0 and A1 are locally technically verified. A2 is next.

## F05 · A0 portability correction

[Portable recovery](mission-checkpoint-setup/spec.md) is IMPLEMENTED — AWAITING LOCAL REVIEW.
The owner selected F05 after recovery v2. Independent F03–F05 review remains pending.

## Post-merge A0 recovery correction · 2026-12-16

PR #4 integrated the accepted correction. [A0 F03 and F04](mission-checkpoint-setup/validation.md)
are IMPLEMENTED — AWAITING LOCAL REVIEW on the equivalent original baseline.
The owner selected this correction after A1. Prior entries below retain their
historical scope. A1 inputs are unchanged. No further execution authorized.

A1 implemented for local review. See [results](verification-reproducibility/validation.md). A2 requires owner authorization.

## December 16 A1 owner decision
M0/M1 A1 [verification-reproducibility](verification-reproducibility/spec.md) — A0 accepted locally. A1 only authorized with package and local dependency exceptions. Independent review deferred. A2 onward excluded.

## 2026-12-16 mission exception
M0 A0 [mission-checkpoint-setup](mission-checkpoint-setup/spec.md) uses af30936
as a local prerequisite only. Implemented for local review. A1–A10 excluded.

## Historical feature inventory before PRs #4 and #5

This index owns current feature navigation and stage/blocker information.
Detailed approvals and evidence are linked, with historical decisions preserved.
Application code exists for all retrospective rows. Documentation reconstruction
does not grant implementation or acceptance approval.

## Existing capability inventory and mission mapping

| Stable feature | Parent | Historical scope | Lifecycle / acceptance boundary | Dependencies |
|---|---|---|---|---|
| [runtime-and-private-io](runtime-and-private-io/spec.md) | M0 | Missions 1–1.3.2, 2.1.2 and shared hardening | ACCEPTED core I/O contracts within subsystem scope. IMPLEMENTED — AWAITING REVIEW (legacy stage) for separately pending foundation missions. | Existing runtime and preceding artifact stages |
| [candidate-evidence](candidate-evidence/spec.md) | M1 | Mission 2 aggregate, 2.1.2, 2.2.4 | ACCEPTED aggregate Phase 2 on November 20. Child decisions retain their recorded scope. | Existing runtime and preceding artifact stages |
| [evidence-publication](evidence-publication/spec.md) | M1 | Mission 2 publication and Mission 3.3 Stage E integration | ACCEPTED within approved extraction/planning scopes. | Existing runtime and preceding artifact stages |
| [job-analysis-and-matching](job-analysis-and-matching/spec.md) | M1 | Missions 3.1/3.1.1, 3.2/3.2.1 and follow-up T | ACCEPTED core. IMPLEMENTED — AWAITING REVIEW (legacy stage) for pasted normalization/repair follow-up. | Existing runtime and preceding artifact stages |
| [source-aware-planning](source-aware-planning/spec.md) | M1 | Mission 3.3 Stages A–E, Phase 4.4 and evidence-selection-remediation | ACCEPTED core. CHANGES REQUESTED for compact scoring. Other compact follow-ups await review. | Existing runtime and preceding artifact stages |
| [grounded-document-generation](grounded-document-generation/spec.md) | M4 | Phase 4 core, follow-ups S,V,W and Phase 6 | ACCEPTED core. IMPLEMENTED — AWAITING REVIEW (legacy stage) for role alignment, repair hardening and letters. | Existing runtime and preceding artifact stages |
| [document-export](document-export/spec.md) | M3 | Template missions 1–1.2, Phase 4 core, Phase 4.4 and follow-up R | ACCEPTED core. IMPLEMENTED — AWAITING REVIEW (legacy stage) for compact fitting, cold export and naming. | Existing runtime and preceding artifact stages |
| [local-workflow](local-workflow/spec.md) | M3 | Phase 5/5.1, follow-ups R,T, Phase 6 UI | IMPLEMENTED — AWAITING REVIEW (legacy stage). Workflow and independent review scope still need confirmation from their cited records. | Existing runtime and preceding artifact stages |

## Historical acceptance and integration

The owner accepted all implementation present at 52f361c, including inherited
application changes; PR #2 integrated that exact tree at 279a0aa. This supersedes
pending acceptance descriptions below for code present in that tree, while all
findings and limitations remain open. Earlier scope exclusions are historical.
Governance packages and application implementation are INTEGRATED; Finding 01
has a published correction at af30936 awaiting explicit final acceptance. Baseline acceptance did not itself
authorize a correction; the follow-up approval and current stage are below.

Next: [compact-scoring-correction](compact-scoring-correction/spec.md), parent M1,
follow-up to evidence-selection-remediation; AWAITING FINAL ACCEPTANCE at [af30936](https://github.com/AlaaBadawii/Resume_Assistant/commit/af30936f7d78781ee4a0fa640cdfa4fc621e6a0f).
Depends on accepted/integrated current baseline (satisfied). Scoring, policy identity and local-only reevaluations approved on 2026-12-10; the owner reports independent APPROVE WITH NON-BLOCKING OBSERVATIONS. The earlier handoff acceptance has no explicit final feature-acceptance scope after review. Final acceptance and separate merge authorization remain pending. The review link and observation details are outstanding evidence. M2 regeneration requires explicit authority after integration and the publication corrections identified by the audit.

## Historical work and engineering records

| Feature | Parent | Current stage and blocker | Next action |
|---|---|---|---|
| [review-before-commit](review-before-commit/spec.md) | M0 | INTEGRATED at 279a0aa; full-scope acceptance at 52f361c | Preserve runtime-testing observation |
| [vision-driven-sdd](vision-driven-sdd/spec.md) | M0 | INTEGRATED at 279a0aa, including feature-spec skill | Use the specification workflow |
| [controlled-git-publication](controlled-git-publication/verification.md) | M0 | INTEGRATED at 279a0aa; 3f64be7 is historical | Preserve runtime-testing observation |
| [baseline-and-master-validation](baseline-and-master-validation/verification.md) | M1/M2 engineering | Baseline approved W/NBO, current source partially accepted | Preserve evidence, obtain remaining source/planner and regeneration decisions |
| [evidence-selection-remediation](evidence-selection-remediation/spec.md) | M1 | INTEGRATED at 279a0aa with Finding 01 open | Review separate compact-scoring-correction package |
| [historical privacy](../engineering/open-decisions.md) | M1 engineering | BLOCKED on owner cleanup/containment decision | Scope historical exposure treatment separately |

### Earlier acceptance boundary (superseded by full-scope decision)

The [2026-12-10 acceptance](../../docs/PROJECT_STATUS.md#governance-acceptance-2026-12-10) covers only the named governance deliverables at a3c1d9a. Independent review returned APPROVE WITH NON-BLOCKING OBSERVATIONS, as reported by the owner. Synthetic Git exercises do not constitute complete Codex runtime skill integration testing. Inherited application code and remediation/correction acceptance are excluded. M0 integration remains pending.

The next application feature remains the existing remediation; its actionable step is the owner scoring/policy decision, not implementation. Its new three-file
entry package links the original approved plan/tasks and preserves them intact.

## Earlier proposed slices

The [final autonomous execution charter](../engineering/autonomous-execution-charter.md)
now proposes the execution order for autonomous-personal-readiness-1. It awaits
one mission approval. If approved, its security-first Phase A checkpoint chain
supersedes the audit's provisional order for this mission. Technical completion,
final human acceptance and remote integration are tracked separately.

| Additional charter feature | Parent | Proposed order | Acceptance boundary |
|---|---|---|---|
| mission-checkpoint-setup | M0 | A0 | Safe-source baseline, snapshot manifests and verified diff/resumption mechanism |
| synthetic-workflow-validation | M3 | A8 after A7 export validity | Cold/cached and failure-path CLI/UI flow using synthetic sources and injected providers |
| synthetic-document-usability | M3 | A9 after A8 | Inspect final synthetic DOCX/PDF sizes, legibility, clipping and overflow |
| phase-a-readiness-review | M0–M4 engineering | A10 after A1–A9 | Cumulative technical review, full synthetic gate and explicit private-readiness blockers |

These IDs are PLANNED under the proposed charter. Existing IDs are reused for
A1 verification, A2 publication boundaries, A3 publication integrity, A4 workflow
isolation, A5 generation reliability, A6 review disclosure and A7 export validity.
Phase B preserves current-source-regeneration, compact-document-usability,
workflow-cache-acceptance, separate resume/letter quality evaluation,
personal-use-pilot and personal-readiness-closeout. Their restricted operations
remain subject to separate authority. Within approved Phase A, reviewed local
checkpoints can satisfy development dependencies under the explicit proposed
exception, including the disclosed af30936 prerequisite awaiting final acceptance.
The older rows below preserve the audit proposal and default integrated-dependency
rules outside this named mission.

The December 12 audit proposes the following additional engineering slices and
revises dependency order for the existing product evaluations. All rows are
PLANNED, awaiting complete packages and owner authority. Detailed acceptance
boundaries and evidence are in the
[audit sequence](../../docs/audits/2026-12-12-project-audit.md#milestones-and-remaining-sequence).

| Stable ID | Parent | Order | Dependencies | Acceptance boundary |
|---|---|---|---|---|
| verification-reproducibility | M0/M1 | 1 | Integrated compact-scoring-correction | Portable fixtures, isolated runner and environment/evidence capture |
| publication-boundary-hardening | M1 | 2 | verification-reproducibility | A01 full-entry confinement and clarified CLI alias handling |
| publication-integrity-validation | M1 | 3 | publication-boundary-hardening | A02 supported versions and A03 snapshot-consistent provenance |
| workflow-run-isolation | M3 | 4 | verification-reproducibility | A04 atomic private allocation and A05 concurrent root isolation |
| review-status-disclosure | M3 | 5 | verification-reproducibility | A06 visible human review status and accurate support wording |
| export-validity-validation | M3 | 6 | verification-reproducibility | A09 invalid/unknown PDF rejection and converter failure checks |
| personal-readiness-closeout | M5 | 13 | Accepted personal-use-pilot | Repeat audit, residual-risk dispositions and owner readiness decision |

Order 0 is integration of published af30936 after explicit final acceptance and
separate merge authorization. Order 7 is
current-source-regeneration after publication corrections and explicit canonical
authority. Order 8 is compact-document-usability after current source and export
validation. Order 9 is workflow-cache-acceptance after run isolation, review
disclosure and usability. Order 10 is generation-reliability-review after workflow
acceptance and publication integrity checks. Orders 11a/11b are separately
authorized resume/letter quality evaluations after orders 7–10. Order 12 is
personal-use-pilot after both evaluations and agreed measurement targets.
Each dependent stage retains review/acceptance/integration gates. Historical
privacy is a parallel owner-decision track with outgoing-history audits governing
each publication. Existing proposed IDs below are retained.

All rows below are PLANNED proposals within the roadmap, without implementation
authorization. Generate full documents only when selected.

| Stable proposed ID | Parent | Objective and acceptance boundary | Dependencies |
|---|---|---|---|
| current-source-regeneration | M2 | Publish fresh canonical processed evidence, preserve historical generations, demonstrate current-source downstream bindings | Integrated correction, publication-integrity-validation and explicit regeneration approval |
| compact-document-usability | M3 | Review compact content and final DOCX/PDF readability with overflow and failure cases | M2 and export-validity-validation |
| workflow-cache-acceptance | M3 | Accept cold/cached CLI and UI flow, errors, private downloads and export names | M2, compact usability, workflow-run-isolation and review-status-disclosure |
| resume-quality-evaluation | M4 | Owner evaluates representative output claims, omissions and target-role alignment | M3 and explicit provider/data scope |
| letter-quality-evaluation | M4 | Evaluate letter grounding, revisions, export and shared workflow | M3, separate letter authorization |
| generation-reliability-review | M4 | Verify repair isolation, low-overlap handling and bounded failures | M3, synthetic gates first |
| personal-use-pilot | M5 | Repeated owner use with recorded time, corrections and submission decisions | M4 accepted, agreed evaluation criteria |
| workflow-improvement-discovery | M6 | Choose a demonstrated correction or retrieval need and a small slice | M5 evidence |
| career-copilot-discovery | M7 | Decide audience, capability priority and future release boundary | Owner expansion decision after pilot |
| public-release-readiness | M7 | Define distribution, privacy, support and release validation | Demonstrated usefulness and explicit release scope |

If a milestone needs multiple features, record independently reviewable boundaries
here and select one. Unmet dependencies require investigation or an owner decision.
If no direction remains, ask the owner rather than adding a capability.
