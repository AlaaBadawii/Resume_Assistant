# Controlled commit and publication verification

Current status ACCEPTED at published a3c1d9a, 2026-12-10; see the dated acceptance evidence below.

Original implementation checkpoint: IMPLEMENTED — AWAITING LOCAL REVIEW, 2026-12-09. Branch `governance/review-before-commit`, baseline `431f5e51f1d69b29dbcd636e7bfc7175e69ba6b1`. The initial index and working tree were clean. All paths below belong to this governance update.

## Evidence

Ran `.venv/bin/python specs/features/review-before-commit/exercise.py`. Both forward exercises passed in fresh disposable repositories with local bare remotes. One exercised a successful first publication and one exercised a rejected first push and explicit existing-SHA retry. The fixture drives real Git commands and the delivered fingerprint helper according to the skill. Invocation and privacy decisions are modeled by the harness; this is not a Codex client or GitHub integration test.

| Requirement | Observed result |
|---|---|
| R1 | Modified tracked, added and deleted paths remained unstaged at baseline through handoff. An unrelated owner edit remained on disk through publication. |
| R2 | Unexpected path, changed reviewed new-file bytes, executable mode drift, stale tested fingerprint and a synthetic sensitive marker each blocked pre-commit checks. |
| R3 | SHA-256 snapshots of all working repository and remote files matched before/after successful preflight. Literal scoped staging matched the exact path set and review digest, then the committed digest matched. Remote feature tip matched the commit and protected main matched the baseline. A subsequently deleted synthetic sensitive marker was detected in outgoing intermediate history. |
| R4 | A rejecting receive hook left the verified local commit intact and the remote feature absent. Existing-SHA retry succeeded after the fixture removed its synthetic rejection. Repeated invocation found the same SHA with one feature commit. |

Both skills passed the installed skill-creator `scripts/quick_validate.py` using project Python. Parsed push UI YAML and checked the standard prompt and explicit-only policy. Tracked whitespace check passed. Application code, dependencies and tests were outside the changed scope. No application suite, live provider, project publication or GitHub artifact check was run. The synthetic marker tests the audit boundary, not real secret-detection coverage.

## Complete inventory

Modified tracked files:

- `.agents/skills/feature-spec/SKILL.md`
- `.agents/skills/push/SKILL.md`
- `.agents/skills/push/agents/openai.yaml`
- `AGENTS.md`
- `docs/PROJECT_STATUS.md`
- `specs/README.md`
- `specs/engineering/lifecycle.md`
- `specs/features/README.md`
- `specs/roadmap.md`
- `specs/templates/spec.md`
- `specs/templates/validation.md`

New files:

- `.agents/skills/push/scripts/scope.py`
- `specs/features/review-before-commit/exercise.py`
- `specs/features/review-before-commit/requirements.md`
- `specs/features/review-before-commit/spec.md`
- `specs/features/review-before-commit/validation.md`

## Review and reproduce

The tested-state digest is `41869357f984eb071098021a610714c861d43efc9fcbfa6d35a2803aa2f6066e`. It covers all inventory paths except this evidence record, written after testing. The full review fingerprint including this file is in the owner handoff. From the repository root, compare the actual inventory to the list above, inspect tracked diffs and read each untracked addition in full:

```bash
git status --short --branch --untracked-files=all
git diff --cached --exit-code
git diff HEAD
while IFS= read -r -d '' file; do
  git diff --no-index -- /dev/null "$file" || [ "$?" -eq 1 ] || break
done < <(git ls-files --others --exclude-standard -z)
git ls-files -mo --exclude-standard -z -- . ':(exclude)specs/features/review-before-commit/validation.md' |
  xargs -0 .venv/bin/python .agents/skills/push/scripts/scope.py worktree HEAD
git ls-files -mo --exclude-standard -z |
  xargs -0 .venv/bin/python .agents/skills/push/scripts/scope.py worktree HEAD
```

Review also covers the intended outgoing ancestry before publication. Historical checkpoints, privacy decisions and outstanding application reviews retain their own scope. Owner invocation examples are `$push --preflight`, `$push`, and `$push <reviewed-commit-sha>` for a historical checkpoint or retry.

<a id="publication-review-and-owner-acceptance-2026-12-10"></a>

## Publication, review and owner acceptance — 2026-12-10

Current status: ACCEPTED for this governance deliverable as published at
[`a3c1d9a7a698e82fbadb8b8b125361ed51ecc454`](https://github.com/AlaaBadawii/Resume_Assistant/commit/a3c1d9a7a698e82fbadb8b8b125361ed51ecc454). The owner's explicit acceptance covers the vision-driven SDD
foundation, feature-spec skill, controlled publication skill and review-before-commit
workflow in their published state. It excludes inherited evidence-selection
remediation, its pending scoring correction, and other pending application work.
The [central acceptance record](../../../docs/PROJECT_STATUS.md#governance-acceptance-2026-12-10)
defines scope and evidence attribution. Separate merge authorization and verified
integration remain pending.

The owner reports the independent GitHub review result as **APPROVE WITH
NON-BLOCKING OBSERVATIONS**. No review permalink was supplied. Read-only GitHub
queries confirmed the commit is accessible and the remote governance branch tip
matches it. Remote main remains `213416eade621e9dbef2f9954c2a1974514a9a6d`;
local ancestry inspection confirms this governance commit is not integrated there.
The commit-comment endpoint returned no comments and a PR search by SHA returned
no matches; the review outcome is attributed to the owner, not independently
retrieved review text. Direct shell `git ls-remote` failed DNS resolution; the
connected GitHub tools supplied the remote evidence without changing local refs.

**Retained non-blocking observation:** synthetic Git exercises do not constitute
complete Codex runtime skill integration testing. The historical exercises used
real Git with disposable repositories and modeled invocation/privacy decisions.
They do not establish complete runtime discovery, invocation-policy enforcement,
agent execution or GitHub publication integration. Acceptance does not upgrade
those checks into runtime evidence or claim the observation is resolved.

Historical validation retains its original checkpoint, commands,
counts and limitations. No application regression, private-source read or live
provider request was performed for this documentation reconciliation. No project
staging, commit, push or merge was performed. These acceptance-record edits remain
unstaged and uncommitted for local owner review.
