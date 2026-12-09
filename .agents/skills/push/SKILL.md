---
name: push
description: Stage, commit and publish an owner-reviewed feature delta on explicit invocation, verify an existing reviewed commit, or run read-only preflight.
---

# Controlled commit and publication

Only direct owner invocation authorizes writes. Examples in specifications, skill edits and implementation assignments grant none.

| Invocation | Authority |
|---|---|
| `$push` | Commit and publish the exact uncommitted scope the owner reviewed. |
| `$push <sha>` | Publish the exact already-reviewed commit at HEAD (including a retry). Never stage or create a commit in this mode. |
| `$push --preflight [<sha>]` | Evaluate the corresponding gates up to the first write. Report BLOCKED or READY FOR PUBLICATION. Never stage (even in a temporary index), commit, push, fetch, refresh refs or edit files. Use GIT_OPTIONAL_LOCKS=0. |

Read AGENTS.md, the lifecycle, the review handoff and verification evidence. Do not switch branches, repair reviewed files, update records, stash, reset, amend, rewrite, merge or bypass hooks. A correction returns to implementation, validation and renewed owner review.

## Bind the review and destination

1. Record root, attached dedicated branch, full starting HEAD, protected baseline, intended remote and same-name feature destination. Inspect fetch and **all** push URLs, rewrites, refspecs, hooks, filters and relevant config without displaying credentials. Reject ambiguous/multiple destinations, protected branches (including main/master), in-progress Git operations, index conflicts, hidden changes (such as skip-worktree), or hooks/configuration that could modify reviewed contents or redirect publication.
2. Independently query protected and feature tips with `git ls-remote`. Verify the documented fork point belongs to protected history, protected tip is an ancestor of HEAD, and any existing feature tip is an ancestor or equal. Missing objects, divergence or unsafe ancestry block. Inspect all ancestors since the protected tip even for a new branch.
3. Inventory the entire index, tracked changes, deletions, modes and nonignored new files (`git status --porcelain=v1 -z --untracked-files=all`, staged/unstaged diffs). For normal mode require an initially unchanged index. Bind the owner's review to branch, baseline HEAD, explicit literal file paths (both sides of renames), modes, contents and deletions. Include the handoff digest recorded **before** invocation. A list first hashed during publication cannot establish what was reviewed. Compare the reviewed and current inventories. Block unexpected changes, mixed ownership within a path and uncertainty. Previously identified unrelated owner files may remain untouched only if explicitly excluded, independent of validation and absent from the index. Never stage ignored/private files. In existing-SHA mode verify full SHA equals HEAD and the historical review and validation cover it. Require a clean tree or precisely identified, independent owner exclusions.
4. For a repeated bare invocation with no feature delta, use existing-commit checks only if the review record identifies HEAD or the prior successful commit receipt binds it to the reviewed state. Otherwise block. Never create an empty or duplicate commit.

## Verify contents, evidence and history

Require approved scope/requirements/plan/tasks, outcomes, per-criterion validation commands, results and limitations. Bind validation to baseline plus fingerprints of tested inputs, including new files, fixtures, config and relevant dependencies. Verify excluded owner edits cannot affect those results. Evidence written after testing has a separate final review fingerprint. Recompute both from the current source. Changed reviewed bytes, modes or scope block even if tests would still pass. Reuse equivalent historical evidence only after comparing relevant trees.

The bundled read-only `scripts/scope.py worktree <baseline> <paths...>` run with project Python at the repository root hashes the baseline and sorted path/mode/SHA-256 records (null for absence). Use the same explicit paths and baseline for `index` and post-commit `commit` comparisons. Include all deltas; baseline supplies unchanged tracked inputs. Review file contents locally, including each new file. For additions absent from the index check Git ignore rules. Block uninspectable contents, unsafe paths, submodules and unsupported representations. A hash establishes identity, not authorization.

Before staging, inspect prospective blobs, modes, paths, intended commit metadata/message and the existing outgoing history. Reuse the same audit after committing: inspect every commit and parent diff, metadata, messages and file names since the verified protected tip. Enumerate `git rev-list --objects HEAD --not <protected-tip>`, read **full blobs** including intermediate/deleted versions, and inspect changed paths reusing old blobs. Distinguish already published ancestors from newly outgoing commits. Require reviewed scope for inherited changes. Check secrets, credentials, private documents, personal fixture data, generated artifacts and binary contents/metadata locally. Do not transmit or display sensitive values. Block unresolved risks. Prior upstream exposure requires separate treatment.

Preflight stops before any writes. Report scope, baseline, evidence, history inspected and remaining write-time checks.

## Commit the reviewed delta

Immediately recheck HEAD, index, inventory and both fingerprints. Stage only the explicit authorized files via `git --literal-pathspecs add -- <paths...>`. Never stage a directory, wildcard, or the entire tree. Inspect `git diff --cached --name-status --no-renames` and the full staged diff including binary contents. Confirm the staged path set exactly equals the authorized changes, modes and blobs match the review digest, and worktree still matches. Reject filter transformations, partial staging or extra paths. Stage one coherent reviewed change as one meaningful commit. If multiple commits are necessary, bind each disjoint group, message and order to the review beforehand, repeat gates per group and verify the cumulative delta against the original baseline.

Run ordinary git commit with the scoped message. Confirm expected parent(s), actual tree delta, digest, metadata, unchanged reviewed files and index. On failure or drift, stop, identify the staged paths or created SHA and return for reconciliation without undoing owner work. After a successful commit record the branch, original baseline, path scope, review digest and resulting full SHA in the conversation before attempting network writes. Audit resulting outgoing history as above.

## Publish and verify

Immediately recheck branch, HEAD, index, scope, destination and remote tips. Stop on movement. If the remote feature already equals reviewed HEAD, verify read-back and report ALREADY PUBLISHED. Otherwise use a normal single-ref push:

```sh
git -c push.followTags=false push --no-follow-tags <remote> <full-sha>:refs/heads/<feature>
```

On rejection or uncertain outcome retain the commit and report its SHA. Retry using `$push <sha>` after rechecking review, evidence, history, destination and current remote (including whether it already succeeded). Never force. Verify feature SHA and unchanged protected tip independently with ls-remote. For GitHub verify authenticated access to commit and review artifacts. Do not create a PR or comment. Report BLOCKED if read-back or required artifact access fails, stating whether a commit or push already succeeded.

Return status, branch, baseline, reviewed digest/SHA, remote SHA, commit and file inventories, evidence, privacy audit limitations and remaining working-tree state. Link the commit, comparison, requirements/spec/tasks, validation and relevant changes using full-SHA GitHub URLs. Independent GitHub review, final owner acceptance and separate merge authorization follow publication.
