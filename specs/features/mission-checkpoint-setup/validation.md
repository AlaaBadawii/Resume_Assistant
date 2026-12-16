# A0 validation — December 16
Use the original project's .venv/bin/python -B (3.12.14), from
$MISSION_ROOT. Local files and Git only.

- AC1 git rev-parse HEAD HEAD^ origin/main origin/feature/compact-scoring-correction
  matched the spec baseline and parent 532023a228c0dd1622455c5f3c7b52547f2f63ec.
  Local tracking refs only. Original owner.json lists twelve documentation hashes.
  Selected Git blobs exclude .git, environment, private and generated files.
- AC2 capture(checkpoints, work, allowed, pins, name) in checkpoint.py saved
  baseline and owner-overlay. First overlay copy lacked docs/audits. Verified
  baseline chain, created missing parent and recopied from checked originals.
  Overlay manifest 86e0f5bc6c9e7b19d916e7ea9a40823aa7d922469eb364153a22e4e1dff3d9f6.
- AC3 run exercise.py with the interpreter above. Passed add/edit/delete,
  executable mode, distinct patches, incomplete directory, duplicate name,
  missing predecessor, bad digest, tampered contents, symlink, unknown file,
  existing destination rejection and fresh restore. Tested checkpoint.py SHA-256
  e1e3c235c98749254231adb637d3844752d9d1ff989ea139d146f60a1741a755.
- AC4 final evidence outside covered files in review.json. Run checkpoint.py
  verify and checkpoint.py restore NEW_DIRECTORY with the same interpreter.
  Compare printed digest with handoff. Review checkpoints/mission-checkpoint-setup/
  incremental.patch (six documentation files) and cumulative.patch (includes owner
  overlay). No independent reviewer per owner. No application suite or private
  evaluation. Prior 1,625 passes apply only to historical application scope.

## Git-linked completion — 2026-12-16
Supersedes the standalone workspace deviation in spec.md. Owner authorized
git worktree add -b mission/autonomous-personal-readiness-1-a0
$MISSION_ROOT/linked af30936f7d78781ee4a0fa640cdfa4fc621e6a0f.
This is the authoritative development path. No other Git writes authorized.

AC1 verified clean checkout, branch, HEAD and nine excluded tracked blobs.
AC2 verified all 157 paths against the prior pin after restoring only 15
Markdown files. Only this validation and docs/PROJECT_STATUS.md then changed.
AC3–4 use linked-pins.json and linked-review.json at the mission root,
with checkpoint.chain and checkpoint.restore on the allowlisted projection.
The original checkpoint.py CLI still targets the standalone evidence.
From the mission root with the project interpreter, run
`python -B linked_verify.py verify` or
`python -B linked_verify.py restore NEW_DIRECTORY`.
Recovery reproduces the allowlisted files only. Git supplies other tracked
files at the authorized baseline. No independent review, no A1 execution.

## Post-merge correction · 2026-12-16 · AC3a, AC3b and AC4b

GitHub reported PR #4 merged at 82b27c1d2a9f227d64e86b892347c8490ce40214
and main at that merge. Comparing af30936f7d78781ee4a0fa640cdfa4fc621e6a0f
to it returned one commit ahead, zero behind, zero changed files and the
original commit as merge base. The merge object was unavailable locally.
Retained the original mission HEAD, branch and baseline tree
17df6de3bbc52307fbe8b64cd3b51b65633b3c0e without fetching or changing refs.

Before edits, independently regenerated all ten historical patches and
verified all five manifests, 12 owner document hashes, 166 A1 files,
nine outside tracked files and 85 tested inputs. The superseding record
extends A1 tip 471d7d71e5513af050378085a0a153a1692bfd5de6a85a5f15da424ad0d9074b.
Original helpers and records remain in place and were copied before editing.
SHA-256 of recovery-v2/original/SHA256SUMS is
8f96f7bbaa5ec9f657f778d0f964e0afb3524d38a12558d388d9c9e110f1cc52.
SHA-256 of recovery-v2/SHA256SUMS is
24353fd3f2f2d86662eebf3a949367c2e64fee62da4f8db7e1e31b45a693f288.
SHA-256 of recovery-v2/tools.tar is
1e5b594b6fdb02a73dccfff126f34c55ea402d6e5b5586f726e2c52823e5ff8a.

From recovery-v2, project Python 3.12 ran
`"$P" -B -m pytest -p no:cacheprovider -q test_checkpoint.py`.
24 passed in 3.38 seconds. Synthetic temporary files only.

- AC3a, 12 cases. Exact binary and executable-mode restore, occupied and
  dangling names, parent and higher symlinks, traversal, parent/stage/leaf
  replacement, empty-directory collision and interrupted restore with retry.
- AC3b, 12 cases. Exceptions before and after each rename, fresh capture
  after interruption, corrupt file/manifest/patch, foreign entries, wrong
  predecessor, ledger collision, ledger rollback and substituted snapshot.
- AC4b. Ran recover.py with the linked A0 and A1 ledgers and separate
  trusted tips. Both new restores passed manifest comparisons for modes,
  sizes and bytes. Recursive diffs against both historical proofs were empty.

Separate implementation self-review identified a moved-stage write window.
Added identity checks before file creation and writing, strengthened the
replacement assertions and reran all cases. The final review and successor
digest are retained outside the covered files in recovery-v2/review.json
and the handoff. No independent agent or application suite was used.
Historical A1 execution evidence remains scoped to its original inputs.

## F05 · focused verification · 2026-12-16

From the linked checkout using the project virtual environment:

```sh
"$P" -B -m pytest -p no:cacheprovider -q tools/recovery/test_checkpoint.py
```

25 passed in 4.12 seconds. The installed checkpoint.py SHA-256 was
bc49daebb4d8748d1c9e26a3ebe7e32ad3c089a636ec8d98c467c60526f20538.
Test module SHA-256 was
c145c093d8b0772978c626ec6cedb25b7d4b4124db2a30b2eedf393c7d7b895b.

- AC5a. A copied script under isolated Python built a synthetic three-step
  chain in unrelated directories with spaces. The two final patches differed.
  A fresh restore contained only the expected third revision.
- AC5b. All 24 prior scenarios passed. CLI verification against read-only
  historical storage accepted six generations and the separately supplied
  v2 digest. No historical helper import was needed.
- AC5c. Negative cases covered unavailable commit, wrong mission or digest,
  absent ledger or manifest, storage or restore inside the checkout, traversal
  and private paths. Unlisted synthetic files were excluded.
- AC5d. See the operator guide and external F05 review record. A fresh
  checkout reproduces synthetic operation. Historic uncommitted content
  requires retained snapshots, ledger, allowlist, baseline and trusted tip.

Separate self-review compared the engine and tests with v2. Corrected
verification to avoid store writes, supported nested historical ledger
paths and restricted output paths. Linux and single-writer limits remain.
No application regression or independent agent review was performed.

## Phase A continuation · AC5e
Independent pre-change review verified all seven generations and both patches
per generation. The new restore and retained proof matched 169 linked files
by hash, size and mode. All 85 A1 hashes matched. F03 and F04 resolved under
the stated process-interruption model. The portable CLI rejected both retention
and omission of a deleted file. No historical generation contained deletions.
Expanded test_standalone with reviewed additions, explicit removal, negative
cases, subsequent absence, both patch bases, recovery and reintroduction.
Same focused command, 25 passed in 4.58s. Independent renewal at stage one.
