# Branch reconciliation audit — 2026-12-12

Read-only Git investigation for the comprehensive preparation mission. Remote refs were read from GitHub during this audit. Existing work was preserved. The report proposes integration and cleanup decisions for owner approval.

## Main result

Remote main is `532023a228c0dd1622455c5f3c7b52547f2f63ec`. The published compact correction is `af30936f7d78781ee4a0fa640cdfa4fc621e6a0f`, one commit ahead with 15 changed files. It is the sole application capability found at a branch tip that remains unintegrated. The owner reports APPROVE WITH NON-BLOCKING OBSERVATIONS from independent review and previously replied Accepted to its handoff while review was pending. Explicit final feature acceptance is unconfirmed. Review observations and a commit-pinned review link remain outstanding evidence. Final acceptance and separate integration authorization are pending.

The unique commits on local main and original remediation have clean replacements already integrated. Source-tree equality establishes their implementation equivalence. Their historical report and fixture differences retain privacy concerns.

## Branch inventory

Baseline means the shared merge base with verified remote main. The appendix gives full hashes and direct parents. Counts show commits exclusive to main and branch, respectively.

| Local branch | Tip | Counts | Purpose and delivered capability | Proposed disposition |
|---|---|---|---|---|
| docs/vision-driven-sdd-foundation | 431f5e5 | 5 / 0 | SDD foundation, ancestor of main | Delivered, cleanup candidate |
| feature/compact-scoring-correction | af30936 | 0 / 1 | Policy 2.1.1, priority-vector correction, historical replay and tests | Retain for authorized integration |
| feature/controlled-push-skill | 3f64be7 | 6 / 0 | Explicit reviewed publication skill, ancestor | Delivered, cleanup candidate |
| feature/evidence-selection-remediation | 8671b71 | 14 / 5 | Original compact coverage implementation, clean equivalent integrated | Preserve unsafe historical checkpoint pending containment decision |
| feature/evidence-selection-remediation-clean | b3cab8f | 7 / 0 | Clean remediation lineage, ancestor | Delivered, local and remote cleanup candidate |
| feature/mission-3.3-section-planner | 5e3a6af | 26 / 0 | Accepted source-aware planner, ancestor | Delivered, cleanup candidate |
| feature/phase-4-resume-generation | 04989e9 | 25 / 0 | Grounded resume generation, ancestor | Delivered, local cleanup candidate |
| governance/review-before-commit | 52f361c | 3 / 0 | Accepted full-scope governance record, ancestor through PR #2 | Delivered, local and remote cleanup candidate |
| integration/accepted-52f361c | 279a0aa | 2 / 0 | PR #2 integration checkpoint | Delivered, stale worktree registration |
| integration/compact-scoring-spec | 532023a | 0 / 0 | PR #3 integration checkpoint | Same as main, cleanup candidate |
| main | c26b020 | 14 / 1 | Original hardening checkpoint, clean equivalent integrated | Preserve until authorized local ref reconciliation |

All ancestor branches have their commits and capabilities integrated. Their tip-to-main differences represent later development. Repeated integration has no identified benefit.

## Remote inventory

The live remote advertises four branches. Local tracking refs match the advertised heads for these four.

| Live remote ref | Full SHA |
|---|---|
| refs/heads/main | 532023a228c0dd1622455c5f3c7b52547f2f63ec |
| refs/heads/feature/compact-scoring-correction | af30936f7d78781ee4a0fa640cdfa4fc621e6a0f |
| refs/heads/feature/evidence-selection-remediation-clean | b3cab8f51b58c410a42eed1eecf7b05efaff39ac |
| refs/heads/governance/review-before-commit | 52f361cadcd89404de226e22a7b32b43817ca552 |
| refs/pull/1/head | f9d36dd61da17e26524f9d9f0323d4b02f33ed57 |
| refs/pull/2/head | 52f361cadcd89404de226e22a7b32b43817ca552 |
| refs/pull/3/head | 65a5be85ac70762299b3203ec64e7fc99c123a67 |

The local tracking ref `origin/feature/phase-4-resume-generation` remains at `04989e9972aa388b6dbdca5f17e94906e05a8cbe`. Its remote branch is absent. No pruning occurred. The advertised PR heads point to earlier work. This ref check does not inspect GitHub review comments or prove the absence of commit-level review.

## Equivalent capabilities across different commits

| Original checkpoint | Clean integrated checkpoint | Identical src tree object |
|---|---|---|
| c26b02053e66422c2a25d287158f520374280e95 | f61f6d2f937058e70d82c63585ef2135c381b76a | 41e1cbf668235ea5de18474dd4fb5c4e62c36911 |
| 8671b71083e07d39e40cfa4b0dea213796892152 | af8d55cc0a433bc4387f24518b64c5fd6e85be39 | e1c9553d255eb3e42421c681b46df8bfa781ab07 |

The first pair differs only in `docs/PROJECT_STATUS.md` and privacy substitutions in `tests/test_resume_generation.py`. The second pair differs in that ledger, `specs/features/baseline-and-master-validation/verification.md`, and the same test file. Test changes replace candidate-derived examples with synthetic examples while retaining the tested behaviors. No application source is unique to either unsafe tip.

Accepted checkpoint `52f361cadcd89404de226e22a7b32b43817ca552` and PR #2 merge `279a0aae8215bad1468bcd52b7618fc70961ad3d` share full tree object `f5c1053a491fa12fb4f5fed55a27f8b2504882da`.

Five commits are locally exclusive relative to all remote tracking refs. They belong to the original unsafe lineage.

```text
8671b71 docs(planning): record acceptance evidence, search benchmarks and publication hold
c5bf4ea feat(planning): select compact project combinations by represented evidence and replay policy
eca0246 test(planning): establish approved compact selection controls and branch workflow
35c4d34 docs(sdd): checkpoint governance and accepted verification before remediation
c26b020 fix: harden Stage 5 repair scoping, low-overlap tailoring, and DOCX formatting
```

## Existing workspace and retained objects

At investigation start the index was empty, no untracked files existed, and seven documentation paths had pre-existing unstaged edits. These originated in the preceding conversation and are preserved.

```text
docs/PROJECT_STATUS.md
specs/README.md
specs/engineering/open-decisions.md
specs/features/README.md
specs/features/compact-scoring-correction/spec.md
specs/features/compact-scoring-correction/validation.md
specs/roadmap.md
```

No stashes exist. The active worktree is `$OWNER_ROOT` on the correction branch. A second registration points to absent `/tmp/resume-integration-52f361c` on `integration/accepted-52f361c`, marked prunable because its gitdir target is missing. No pruning occurred.

`git fsck --no-reflogs --unreachable` reports 25 unreachable trees and 13 unreachable blobs, with zero unreachable commits. Contents were not inspected. Preserve them until the owner resolves historical retention and privacy treatment. Removing branch refs alone would not remove retained objects or historical public exposure.

## Privacy boundaries and limits

Inspected tips of remote main, the correction, local main and original remediation contain zero tracked paths under `data/private/`, `.venv/` or `venv/`, and zero tracked `.env` files. Filename checks cannot establish absence of sensitive material within arbitrary blobs. The original-versus-clean diffs confirm historical candidate-derived fixtures and report markers, with substitutions in the accepted clean line. The historical privacy issue remains open and requires containment decisions separately from ordinary feature publication.

This investigation provides ancestry, tree equivalence and branch scope evidence. It supplies no complete historical secret clearance or outgoing publication audit. No canonical private files were read or modified by these Git checks. Existing private values are omitted from this report.

## Proposed integration and cleanup

1. Preserve the seven existing modified documents and this audit material as unstaged work. Record exact review evidence for published `af30936` and all remaining non-blocking observations, then obtain explicit final owner acceptance.
2. Obtain separate authorization to integrate that exact correction. Re-read remote heads first. If main advances, evaluate the changed baseline and rerun affected verification before proposing the merge.
3. Integrate through the clean correction lineage and a reviewable PR. Verify remote read-back, reviewed-tree equivalence and tests on the resulting integration state. Record M1 completion while retaining privacy and readiness limitations.
4. Obtain explicit authorization to reconcile local main with verified remote main. Preserve the unsafe checkpoints under the owner's chosen retention policy before changing refs. This mission performs no reset or ref rewrite.
5. Present the ancestor branches as a named cleanup batch after integration. Request explicit local and remote branch deletion authority. Keep the correction branch until acceptance and integration evidence are durable.
6. Treat stale remote tracking refs and the absent worktree registration as a separate proposed maintenance batch. Preserve live worktrees and retained objects. Historical privacy containment and any remote history rewrite require their own scope and authorization.

## Evidence commands

```sh
git status --short --branch
git branch -avv
git worktree list --porcelain
git stash list
git ls-remote origin 'refs/heads/*' 'refs/pull/*/head'
git for-each-ref --format='%(refname:short)' refs/heads refs/remotes
git merge-base origin/main <branch>
git rev-list --left-right --count origin/main...<branch>
git log --format='%h %s' origin/main..<branch>
git rev-parse <revision>:src
git diff --name-status c26b020 f61f6d2
git diff --name-status 8671b71 af8d55c
git log --format='%h %s' --all --not --remotes
git diff --cached --stat
git ls-files --others --exclude-standard
git fsck --no-reflogs --unreachable
```

Remote verification used approved network escalation. Other operations were read-only local commands. No staging, commit, push, merge, branch deletion, history rewrite, pruning or canonical regeneration occurred.

## Full branch hashes and baselines

The following table was generated from local Git objects after live remote refs were verified. Parent is the first parent. Baseline is the merge base with remote main.

| Ref | Tip | First parent | Shared baseline |
|---|---|---|---|
| docs/vision-driven-sdd-foundation | 431f5e51f1d69b29dbcd636e7bfc7175e69ba6b1 | 3f64be775949e6c35cb4ebc7a2ca7bc08885fcbf | 431f5e51f1d69b29dbcd636e7bfc7175e69ba6b1 |
| feature/compact-scoring-correction | af30936f7d78781ee4a0fa640cdfa4fc621e6a0f | 532023a228c0dd1622455c5f3c7b52547f2f63ec | 532023a228c0dd1622455c5f3c7b52547f2f63ec |
| feature/controlled-push-skill | 3f64be775949e6c35cb4ebc7a2ca7bc08885fcbf | b3cab8f51b58c410a42eed1eecf7b05efaff39ac | 3f64be775949e6c35cb4ebc7a2ca7bc08885fcbf |
| feature/evidence-selection-remediation | 8671b71083e07d39e40cfa4b0dea213796892152 | c5bf4ea82c8d4bd2d921178ca1a2ac83d5086362 | 213416eade621e9dbef2f9954c2a1974514a9a6d |
| feature/evidence-selection-remediation-clean | b3cab8f51b58c410a42eed1eecf7b05efaff39ac | dd7d2471ecade40b6fea416cd3f8410bb0d2dd11 | b3cab8f51b58c410a42eed1eecf7b05efaff39ac |
| feature/mission-3.3-section-planner | 5e3a6af50aab6c4e8dc7c1c769f35bbf066fc18f | b3bd335b1f4b262a60a2bd833f7df052a81d7bc7 | 5e3a6af50aab6c4e8dc7c1c769f35bbf066fc18f |
| feature/phase-4-resume-generation | 04989e9972aa388b6dbdca5f17e94906e05a8cbe | 5e3a6af50aab6c4e8dc7c1c769f35bbf066fc18f | 04989e9972aa388b6dbdca5f17e94906e05a8cbe |
| governance/review-before-commit | 52f361cadcd89404de226e22a7b32b43817ca552 | a3c1d9a7a698e82fbadb8b8b125361ed51ecc454 | 52f361cadcd89404de226e22a7b32b43817ca552 |
| integration/accepted-52f361c | 279a0aae8215bad1468bcd52b7618fc70961ad3d | 213416eade621e9dbef2f9954c2a1974514a9a6d | 279a0aae8215bad1468bcd52b7618fc70961ad3d |
| integration/compact-scoring-spec | 532023a228c0dd1622455c5f3c7b52547f2f63ec | 279a0aae8215bad1468bcd52b7618fc70961ad3d | 532023a228c0dd1622455c5f3c7b52547f2f63ec |
| main | c26b02053e66422c2a25d287158f520374280e95 | 213416eade621e9dbef2f9954c2a1974514a9a6d | 213416eade621e9dbef2f9954c2a1974514a9a6d |
| origin/feature/compact-scoring-correction | af30936f7d78781ee4a0fa640cdfa4fc621e6a0f | 532023a228c0dd1622455c5f3c7b52547f2f63ec | 532023a228c0dd1622455c5f3c7b52547f2f63ec |
| origin/feature/evidence-selection-remediation-clean | b3cab8f51b58c410a42eed1eecf7b05efaff39ac | dd7d2471ecade40b6fea416cd3f8410bb0d2dd11 | b3cab8f51b58c410a42eed1eecf7b05efaff39ac |
| origin/feature/phase-4-resume-generation | 04989e9972aa388b6dbdca5f17e94906e05a8cbe | 5e3a6af50aab6c4e8dc7c1c769f35bbf066fc18f | 04989e9972aa388b6dbdca5f17e94906e05a8cbe |
| origin/governance/review-before-commit | 52f361cadcd89404de226e22a7b32b43817ca552 | a3c1d9a7a698e82fbadb8b8b125361ed51ecc454 | 52f361cadcd89404de226e22a7b32b43817ca552 |
| origin/main | 532023a228c0dd1622455c5f3c7b52547f2f63ec | 279a0aae8215bad1468bcd52b7618fc70961ad3d | 532023a228c0dd1622455c5f3c7b52547f2f63ec |
