# Resume Assistant specification entry point

**[Current mission handoff](engineering/phase-b-handoff.md)** · Phase A integrated, B1 accepted.

Read AGENTS.md, then the [vision](constitution/vision.md), [mission](constitution/mission.md),
[principles](constitution/principles.md), [stack](constitution/tech-stack.md),
[architecture](constitution/architecture.md), [roadmap](roadmap.md) and
[feature index](features/README.md). Read only the selected feature's three primary
documents and the source/tests they cite. Consult the historical ledger only for
the cited decision or contradiction.

The roadmap owns milestone order. The feature index owns current lifecycle and
dependency navigation. Feature requirements own behavior, spec.md owns approach
and task progress, validation.md owns planned checks and actual evidence.
The [lifecycle](engineering/lifecycle.md) defines authorization gates.
Historical decisions remain in docs/PROJECT_STATUS.md and linked mission records.
Subsystem guides explain existing mechanics but cannot grant approval.
Conflicts require citing the relevant requirement and owner decision.

## Fresh conversation

For this mission, start with the linked handoff and outstanding proposals.
The following general discovery procedure applies when selecting new work.

Use this reusable prompt.

> Read AGENTS.md and specs/README.md. Use $feature-spec to identify the next
> dependency-ready feature, inspect its implementation, reconcile any unfinished
> review gate, and present requirements, spec and validation for approval.
> Stop before implementation.

For a named feature, add its stable identifier and the requested stage.
An owner-selected sequence override permits investigation and specification.
Resolve unmet dependencies before implementing dependent work.

Implementation agents leave feature work unstaged and uncommitted, including specifications and corrections. Preserve and inventory unrelated owner changes. See [AGENTS.md](../AGENTS.md) for the review handoff.

## Dispatch

| Repository evidence | Next action |
|---|---|
| No specification or milestone too broad | Decompose and prepare specification package |
| Approved package, explicit implementation assignment | Implement approved scope on its branch |
| Review finding | Reproduce, propose correction and obtain approval for material changes |
| Missing validation | Complete authorized checks and record results |
| Awaiting local review | Present branch, baseline, tested-state evidence, reviewed-scope digest, inventory and diff commands for tracked and new files |
| READY FOR PUBLICATION | Owner invokes `$push` for reviewed unstaged changes, or `$push <sha>` for a reviewed existing checkpoint |
| Published | Independent GitHub review, then final owner decision |
| Accepted | Await separate merge authorization and verify integration |
| Integrated and dependencies satisfied | Propose next feature, without implementing it |

## December 16 · historical mission position

The owner confirmed compact 2.1.1 accepted and integrated via PR #4 at
82b27c1d2a9f227d64e86b892347c8490ce40214. Preserve 2.1.0 historical replay.
Charter v1 continuation covers local engineering through [A10](features/phase-a-readiness-review/validation.md)
and Phase B preparation only. B1 needs separate authority. Earlier pending
decisions, next steps and narrower grants below are historical where superseded.

## Historical authority · December 16 Phase A continuation

Compact scoring 2.1.1 was accepted and integrated via PR #4. The owner
authorized charter v1 through A10, F01–07, sequential local checkpoints,
bounded independent review and synthetic Phase B preparation. No private
execution, live services, publication or final acceptance. Earlier narrower
authorizations and stopping points below are historical. F03/F04 passed
independent review. AC5e corrects the F05 deletion gap. Stage one review
completed. A0 and A1 are locally technically verified. A2 is next.

## Earlier navigation before full-scope acceptance

The next application action is the scoring/policy decision in
[evidence-selection-remediation](features/evidence-selection-remediation/spec.md).
The governance foundation, feature-spec and controlled publication skills, and review-before-commit workflow are ACCEPTED as published at a3c1d9a on 2026-12-10; separate merge authorization and verified integration remain pending. See the [exact acceptance scope](../docs/PROJECT_STATUS.md#governance-acceptance-2026-12-10). Synthetic Git exercises do not constitute complete Codex runtime skill integration testing. Application remediation remains CHANGES REQUESTED, with scoring and policy decisions pending.

## Earlier owner decision

Full implementation/governance scope at 52f361c is accepted and integrated via
PR #2 at 279a0aa. Earlier pending-acceptance descriptions are historical for that
exact scope. The correction of Finding 01 is published with an owner-reported independent recommendation. The current package is
[compact-scoring-correction](features/compact-scoring-correction/spec.md),
AWAITING FINAL ACCEPTANCE at [af30936](https://github.com/AlaaBadawii/Resume_Assistant/commit/af30936f7d78781ee4a0fa640cdfa4fc621e6a0f). The owner reports independent APPROVE WITH NON-BLOCKING OBSERVATIONS. The earlier Accepted response covered the handoff while review was pending. Explicit final feature acceptance is unconfirmed. Separate merge authorization and verified integration remain pending. Review observation details and a pinned review link are outstanding evidence.

The [December 12 audit](../docs/audits/2026-12-12-project-audit.md) records new engineering findings and the proposed dependency sequence through personal-use readiness. The [final execution charter](engineering/autonomous-execution-charter.md) awaits mission approval. Its proposed local checkpoint exceptions permit consecutive features after approval. The earlier [proposal](engineering/autonomous-execution-proposal.md) remains historical preparation.
