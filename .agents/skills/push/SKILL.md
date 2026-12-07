---
name: push
description: Publish an exact owner-reviewed feature commit only on explicit owner invocation, or run a read-only publication preflight.
---

# Controlled publication

Use `$push <reviewed-commit-sha>` to publish, or
`$push --preflight <reviewed-commit-sha>` to check without pushing.
An unambiguous previously recorded owner review checkpoint may supply the SHA.
Resolve it to a full commit ID. If missing or ambiguous, stop and ask the owner.

Only direct owner invocation authorizes publication of that exact commit.
Skill creation, quoted examples, specifications, roadmaps, implementation approval
and agent reports confer no publication authority. Preflight is read-only.
Use GIT_OPTIONAL_LOCKS=0 for preflight Git reads to avoid optional index writes.
Report preflight as BLOCKED or READY FOR PUBLICATION and state that no push
was attempted. Every subsequent commit needs renewed review and invocation.

Read AGENTS.md and applicable SDD records. Perform the following gates in order.
Never switch, merge, reset, stash, rebase, sanitize, amend, repair code/tests,
rewrite history or edit SDD records during publication. Stop on a failed gate or
unresolved material risk. Report safe paths and commit references without
printing sensitive values.

## 1. Bind authorization and destination

Record repository root, current feature branch, full local HEAD, reviewed SHA,
intended remote repository and destination branch, protected target, verified
baseline, and tree/index state. Use `git rev-parse --show-toplevel`,
`git symbolic-ref --quiet --short HEAD`, `git rev-parse --verify '<review>^{commit}'`
and `git status --porcelain=v1 --untracked-files=all`.
Require HEAD equal to the reviewed SHA, with clean tracked, index and untracked
state. Ignored private local data stays excluded from publication.

Reject detached HEAD and protected branches, including main, master and any
repository-specific protected branch. Bind destination to the current feature
branch. Use owner instructions or an unambiguous established upstream/publication
record to establish the remote. For a new branch, use a documented remote and
same-name destination. Ask if that binding cannot be established.
Inspect fetch and all push URLs, URL rewrites, push refspecs, hooks and relevant
configuration without displaying credentials. Reject unexpected destinations,
multiple push destinations and unresolved configuration.

Query the intended remote independently with `git ls-remote` for protected and
feature tips. Resolve the documented feature baseline and prove it belongs to
the verified protected history. Require the protected tip to be an ancestor of
reviewed HEAD, and the existing feature tip to be an ancestor or equal.
Reject divergence, remote history ahead of the reviewed SHA and uncertain
ancestry. Preflight must not fetch or change refs. Missing local objects needed
for proof are a blocker to resolve outside this workflow.

## 2. Check SDD completeness

Require implementation-approved requirements, plan and tasks, recorded task
outcomes, completed required verification, evidence for every acceptance
criterion, and known limitations/deviations. Require local or independent review
pending status. Premature final acceptance and missing records need resolution
outside publication. Preserve historical approvals within their recorded scope.

## 3. Inspect scope and complete outgoing history

Use the verified protected tip as feature comparison base. Inspect
`git log --reverse --format=fuller <base>..<review>`,
`git diff --name-status <base> <review>`, and every commit's changes.
Include feature ancestors and identify unrelated, previously held and unreviewed
commits. Separately identify the commits this push adds beyond an existing
remote feature tip.

Enumerate `git rev-list --objects <review> --not <base>`. Audit commit metadata,
messages, filenames and full newly outgoing blob contents, including intermediate
versions and subsequently deleted files. Inspect changed paths reusing existing
blobs too. Read binary contents/metadata locally or block if safe inspection is
unavailable. A final-tree scan alone is insufficient.

Check secrets, credentials, environment files, private candidate information,
real personal fixture data, private documents/generated artifacts, unauthorized
configuration and project-specific restrictions. Use existing scanners, Git tools
and contextual review with permitted local comparisons. Never transmit candidate
data to external scanners or print detected values. Automated scans provide
limited evidence and cannot prove complete absence. Block unresolved material
privacy risks. Keep earlier upstream exposure separately unresolved and stop if
publication causes unauthorized additional disclosure. Do not automatically
sanitize or replace ancestry.

## 4. Bind verification evidence

Require commands, results, exclusions, scope and limitations applicable to the
reviewed commit or an explicitly verified equivalent source tree. Compare source,
tests, dependencies and configuration when establishing equivalence. Reuse valid
evidence. Additional checks need a governance requirement or demonstrated gap.
Failed or incomplete required verification blocks publication. Repairs return to
local implementation and renewed owner review.

## 5. Push exactly the reviewed commit

Preflight stops here with its gate report. For publication, reconfirm clean state,
branch, reviewed HEAD, destination identity and both remote tips immediately before
pushing. Stop if a remote tip moved since initial verification.
If the feature tip already equals the reviewed commit, complete remote verification
and report ALREADY PUBLISHED without pushing.

Use a validated full SHA and explicit single-branch refspec, for example
`git -c push.followTags=false push --no-follow-tags <remote> <full-reviewed-sha>:refs/heads/<feature>`.
Use a normal non-forced push. Never mirror, publish unrelated branches/tags, bypass
hooks/security checks or merge. Stop on rejection or remote movement. Do not
automatically rebase, merge, force or select another destination.
Normal pushes have a residual remote deletion/protection race requiring
server controls.

## 6. Verify the remote and hand off

Independently query the remote after publication. Require feature HEAD equal
to the reviewed SHA and protected target unchanged from the pre-push tip.
If read-back fails or the protected target changes, report the push result and
verification blocker. Do not claim success.
For GitHub, confirm the commit and required feature review artifacts are accessible
through authenticated GitHub access. Do not create a PR or comment.
Inaccessible artifacts block a fully verified publication claim.

Return PUBLISHED, BLOCKED or ALREADY PUBLISHED, repository/branch, reviewed and
remote SHA, baseline, outgoing commit inventory, changed-file inventory,
verification evidence, privacy/scope results, limitations and working-tree state.
Preflight uses its separate gate result above.
Provide full-SHA GitHub links for the commit, comparison against the baseline,
specification, plan, tasks, verification and relevant changed source files.
Published features await independent GitHub review and final owner acceptance.
Merging requires separate explicit owner authorization.
