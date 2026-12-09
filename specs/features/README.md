# Authoritative feature index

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

## Current acceptance and integration

The owner accepted all implementation present at 52f361c, including inherited
application changes; PR #2 integrated that exact tree at 279a0aa. This supersedes
pending acceptance descriptions below for code present in that tree, while all
findings and limitations remain open. Earlier scope exclusions are historical.
Governance packages and application implementation are INTEGRATED; Finding 01
is unresolved pending correction review. Baseline acceptance did not itself
authorize a correction; the follow-up approval and current stage are below.

Next: [compact-scoring-correction](compact-scoring-correction/spec.md), parent M1,
follow-up to evidence-selection-remediation; IMPLEMENTED — AWAITING LOCAL REVIEW.
Depends on accepted/integrated current baseline (satisfied). Scoring, policy identity and local-only reevaluations approved on 2026-12-10; review source and verification evidence before publication. M2 regeneration remains a later separate
decision after scoring review.

## Active work and engineering records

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

## Proposed later slices

All rows below are PLANNED proposals within the roadmap, without implementation
authorization. Generate full documents only when selected.

| Stable proposed ID | Parent | Objective and acceptance boundary | Dependencies |
|---|---|---|---|
| current-source-regeneration | M2 | Publish fresh canonical processed evidence, preserve historical generations, demonstrate current-source downstream bindings | Accepted/integrated planner and explicit regeneration approval |
| compact-document-usability | M3 | Review compact content and final DOCX/PDF readability with overflow and failure cases | M2 and local converter checks |
| workflow-cache-acceptance | M3 | Accept cold/cached CLI and UI flow, errors, private downloads and export names | M2, compact usability |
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
