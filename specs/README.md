# Resume Assistant specification entry point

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

The next application action is the scoring/policy decision in
[evidence-selection-remediation](features/evidence-selection-remediation/spec.md).
The governance foundation, feature-spec and controlled publication skills, and review-before-commit workflow are ACCEPTED as published at a3c1d9a on 2026-12-10; separate merge authorization and verified integration remain pending. See the [exact acceptance scope](../docs/PROJECT_STATUS.md#governance-acceptance-2026-12-10). Synthetic Git exercises do not constitute complete Codex runtime skill integration testing. Application remediation remains CHANGES REQUESTED, with scoring and policy decisions pending.

## Latest owner decision

Full implementation/governance scope at 52f361c is accepted and integrated via
PR #2 at 279a0aa. Earlier pending-acceptance descriptions are historical for that
exact scope. Finding 01 remains open. The next package is
[compact-scoring-correction](features/compact-scoring-correction/spec.md),
IMPLEMENTED — AWAITING LOCAL REVIEW following owner approval of the complete
package and local-only private reevaluations on 2026-12-10. Final acceptance and
integration of the correction remain pending.
