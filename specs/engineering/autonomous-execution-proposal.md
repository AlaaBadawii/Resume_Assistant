# Bounded autonomous development proposal

Historical preparation. The [final execution charter](autonomous-execution-charter.md)
supersedes these checkpoint options for the pending mission decision.

Proposed on 2026-12-12 for owner approval. This document grants no execution or
Git authority. The [audit](../../docs/audits/2026-12-12-project-audit.md) supplies
the proposed feature sequence and observed defects. Existing AGENTS.md, lifecycle
and push-skill rules continue to apply until the owner approves specific changes.

## Mission authorization

Use one owner-approved mission charter to define the allowed stable feature IDs,
their order, measurable acceptance boundaries, allowed modules, dependency and
schema limits, data scope, provider endpoints, spending/time limits, checkpoint
rules and resumption conditions. Approve the complete next feature package with
the charter. Later packages can be prepared automatically. Implementing a later
package without individual approval requires explicit charter authority to derive
requirements and tasks within that feature's approved acceptance boundary.

The charter must state whether such package derivation is delegated. Under the
current lifecycle each complete package still needs owner approval. A broad
instruction to work autonomously would leave this conflict unresolved. Approve a
narrow exception for the named mission and record it in the lifecycle and
AGENTS.md through reviewed changes before using it. The agent may resolve routine
implementation details within approved contracts and must log those decisions.

## Execution and review

1. Verify remote baseline, branch ancestry, local inventory and satisfied feature
   dependencies. Preserve unrelated work and use an isolated branch/worktree
   when needed. Quarantine unsafe historical ancestry.
2. Inspect source, callers and tests. Prepare requirements.md, spec.md and
   validation.md for one feature with stable requirement/AC IDs, failure paths,
   compatibility and privacy boundaries. Check the charter permits each task.
3. Implement that feature and run focused checks followed by the applicable
   isolated regression gate. Use synthetic data and injected transports by default.
4. Give a separate reviewer agent the specification, full baseline and exact
   diff, including new files, tested-state fingerprint and commands. The reviewer
   should inspect normal entry points and failure/retry/concurrency behavior and
   may challenge the implementation with independent synthetic probes.
5. Resolve findings, rerun affected checks, and request renewed independent review
   of changed scope. Record unresolved observations with impact and disposition.
   A reviewer must not approve its own implementation. If no reviewer is
   available, stop at the independent-review checkpoint.
6. Record the complete evidence and review digest. Produce the unstaged local
   checkpoint required by AGENTS.md. A reviewer-agent pass is local evidence.
   Published independent GitHub review remains a separate current requirement.
7. Complete the selected checkpoint mode below. Begin a dependent feature only
   after its required acceptance/integration gates are satisfied. Independent
   discovery and documentation may continue while an external decision is pending.
8. After the authorized sequence, repeat the engineering audit and assess every
   personal-use criterion against actual evidence. Owner evaluation decides
   factual quality, document usability and personal readiness.

## Checkpoint modes for owner selection

Recommended initial mode retains explicit publication and merge authority.
Approve a bounded implementation sequence and batch owner reviews at completed
feature checkpoints. Each checkpoint remains independently reviewable with an
exact digest and its own tests. The agent stops when the next dependent feature
requires an unpublished or unaccepted predecessor under the current lifecycle.
This mode reduces planning interruptions while retaining current Git controls.

For continuous execution across dependent features, approve an additional mission
exception allowing reviewed local checkpoints to satisfy development-only
dependencies and retain separate feature diffs, for example on stacked local
branches. Each later feature discloses its unaccepted prerequisites. None gains
ACCEPTED or INTEGRATED status from a local review. Under this option uncommitted
predecessor changes require a deliberate snapshot/diff mechanism and cannot be
represented as committed baselines. Prefer explicit per-feature $push checkpoints
until that mechanism has its own validated governance package.

Full automatic commits, publication, merges or deletion would require explicit
changes to AGENTS.md, lifecycle and the push skill, with named ref scope and
independent gates. This proposal recommends retaining owner $push invocation and
separate merge/deletion decisions for the first autonomous mission. Neither this
audit nor approval of a development sequence invokes $push.

## Authorization matrix

| Action | Authority needed |
|---|---|
| Inspect repository, prepare packages, synthetic tests, reviewer agents | Allowed inside the approved audit/development mission |
| Implement named features | Complete feature approval or explicit charter delegation within approved acceptance boundaries |
| Change architecture, dependencies, schemas, migration, established contracts or scope | Renewed owner decision before affected implementation |
| Read/process private source for new evaluations | Explicit mission data scope and private output destinations |
| Canonical processed regeneration | Separate explicit approval of source, selectors, preservation and rollback procedure |
| Private provider calls | Endpoint, operation, permitted fields including supplemental resume skills, repair resends, budget and retention approval |
| Stage, commit, push | Explicit owner invocation of the push skill under current rules |
| Merge | Separate explicit authorization for the reviewed ref/commit after acceptance |
| Delete local/remote branches, prune worktrees, reset local main | Explicit cleanup authorization identifying affected refs/registrations and preservation steps |
| Rewrite or remove exposed history | Separate privacy containment/cleanup decision, audit and exact ref scope |
| Human factuality, export usability, real submissions and readiness decisions | Owner evaluates and records the decision |

## Objective stopping and completion criteria

Stop the affected feature for material contract ambiguity, unapproved private data
or endpoint scope, a proposed schema/dependency change, unsatisfied dependency,
blocking review finding, unresolved regression, suspected exposure, lost source
identity, conflicting owner modifications, or an operation outside the charter.
Continue independent authorized checks and documentation. Report the precise
blocker and smallest owner decision needed, without treating elapsed time as approval.

A software checkpoint completes only when every AC has identified positive and
failure-path evidence, relevant regressions pass, an independent review has no
unresolved blocking findings, changes are inventoried and fingerprinted, privacy
limits are recorded and the checkpoint mode's gates are met. Tests with excluded
private inputs cannot establish private-source quality.

The mission completes when all named features meet their charter criteria, the
final audit is delivered, residual risks have an owner disposition and readiness
is either explicitly accepted or blocked by identified unmet criteria. Product
readiness requires current-source bindings, usable reviewed exports, accepted
resume/letter quality and repeated voluntary owner use. Numerical pilot targets
must be agreed before the pilot. No employment-outcome guarantee is proposed.

Proposed pilot minimum for owner approval is three intended applications across
at least two sessions, with preparation/review time, correction count and severity,
final export usability and the owner's submission decision recorded for each.
Require source review of all material final claims and zero known unsupported
claims or unreadable/clipped content at submission. Agree an acceptable time and
correction burden before starting the pilot. Repeated voluntary use and an
explicit owner usefulness/readiness judgment complete the product gate.
