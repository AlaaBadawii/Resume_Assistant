# mission-checkpoint-setup — approach
Parent M0. See requirements.md, validation.md and
[charter](../../engineering/autonomous-execution-charter.md). The owner's A0-only
authorization permits local use of unaccepted af30936 and package execution.
No change to final acceptance or integration. Origin branch
feature/compact-scoring-correction at af30936f7d78781ee4a0fa640cdfa4fc621e6a0f.

1. AC1 Inventory owner docs and extract selected Git blobs into private work.
   Automatic review denied new branch/worktree registration. Use independent
   files without Git metadata. Existing mission branch stays untouched.
2. AC2 Use external checkpoint.py with an explicit file list. Capture read-only
   copies under unique partial names, verify, then rename. Baseline anchors
   to commit. Later manifests reference baseline and previous manifest hashes.
   Compare incremental and cumulative Git no-index patches. Modes in manifests
   govern restoration. Patch modes reflect read-only snapshot permissions.
3. AC3 Exercise synthetic mutations and fresh-directory recovery. Require
   trusted external pins, a private single-writer directory and quiescent files.
   Read-only permissions deter accidents. They cannot prevent owner tampering.
4. AC4 Record validation and handoff, verify final export in a fresh process.
   See external review record for final disposition. Stop at A0.

## Post-merge AC3 correction plan

1. Compare the live PR #4 merge with af30936, verify predecessor snapshots
   and owner overlay, then preserve the original helpers and local records.
2. F03 uses Linux directory descriptors, no-follow component traversal,
   exclusive file creation and an atomic no-replace rename. Recheck the
   pinned parent identity and staged bytes before publishing.
3. F04 uses a new immutable pin list per generation. Verify a separately
   supplied trusted predecessor, skip every occupied candidate name and
   recapture from reviewed input. Recheck the chain before and after atomic
   pin publication. An existing ledger requires external verification.
4. Inject interruptions and replacements in disposable synthetic storage,
   review the corrected implementation separately, then verify a new
   projection and recovery against A1. Keep external tools outside Git.

### Recovery v2 procedure

Use the project Python 3.12 interpreter (shown as `$P`) from the private
mission root. The original scripts remain historical evidence. Use v2 for
all restores, including earlier pins. Check the tool manifest against the
digest in validation.md before using the tools. The external tools.tar is
a second copy of the four scripts and their SHA256SUMS.

```sh
(cd recovery-v2 && sha256sum -c SHA256SUMS)
"$P" -B recovery-v2/recover.py recovery-v2/pins.json "$TRUSTED_TIP"
"$P" -B recovery-v2/recover.py recovery-v2/pins.json "$TRUSTED_TIP" --restore NEW_DIRECTORY
```

Supply the digest from the separate review handoff, never from the ledger
being checked. For historical A0 or A1 use linked-pins.json or a1-pins.json
with its corresponding trusted digest. Restore produces the allowlisted
projection only. Nine other tracked files require the original Git tree.
Use a private, stable parent. An interrupted restore can leave a private
.restore-* sibling. Preserve it and use a fresh destination if occupied.

For an authorized repeat of this correction, record.py checks the exact
A1 prerequisite and five changed paths before calling checkpoint.publish.
Review the actual diff and tool hashes first. The writer assumes private,
quiescent, single-writer storage. Never use the old standalone capture CLI.

- Before snapshot rename, preserve .partial-* and repeat from the last
  trusted ledger. No partial entry is a candidate for promotion.
- After snapshot rename but before ledger publication, preserve every
  occupied name and .pin-* file. Rerun from reviewed bytes. The writer
  skips occupied entries, choosing the first free -retry-N suffix.
- After ledger rename, verify against an independently retained tip.
  If no trusted tip exists, or verification fails, stop. Preserve the
  ledger and snapshots. Recheck the predecessor and input diff, then use
  checkpoint.publish with a fresh external ledger filename under renewed
  review. Never infer the trusted tip from the interrupted output.
- The writer rechecks the new chain around no-replace ledger publication.
  Keep the returned digest separately and verify recovery before relying
  on the generation. A failed verification never advances the trusted tip.

Linux renameat2, no-follow directory opens and procfs are required. A
competing final name fails without replacement. The protocol addresses
process interruption. It does not promise power-loss durability, protection
from a hostile process with the same user privileges or a frozen filesystem.

## F05 plan after A0 recovery v2

1. Verify the six-generation predecessor and reuse the versioned Linux
   recovery engine as the single repository implementation.
2. Add a CLI with explicit Git baseline, mission, worktree, external store,
   reviewed relative paths and separately supplied trust anchor. Use a
   temporary projection to avoid capturing unrelated working files.
3. Carry forward the replacement/interruption suite and exercise the CLI
   from a disposable workspace. Verify the legacy chain without changing it.
4. Review failure paths and disclosure boundaries, document operation,
   then capture the bounded successor and verify a fresh restore.

### Implemented F05

Use [the operator guide](../../../tools/recovery/README.md) for new work.
The CLI uses a full Git object ID and explicit mission ID. It checks the
baseline blobs against the first snapshot. It reuses the v2 chain, diff,
restore and retry logic for both existing evidence and new generations.
Verification regenerates patches in private temporary directories outside
the store. Historical scripts are preserved as evidence only.

### AC5e
Keep historical paths in the allowlist. Require repeated --deleted PATH for
absent historical files on each capture. Validate absence before projection.
Exercise add, edit, delete, continued absence, restore and reintroduction.
