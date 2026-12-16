# Local checkpoint recovery

Use the project Python 3.12 virtual environment on Linux with Git, procfs
and libc renameat2 support. Use a complete Git checkout with the original
baseline commit and its blobs, a private temporary directory outside the
checkout, and a quiescent private store with one writer. Keep the ledger,
allowlist, snapshots and restore destinations outside repositories.

From the checkout root, run the standalone synthetic suite with
`.venv/bin/python -B -m pytest -p no:cacheprovider -q tools/recovery/test_checkpoint.py`.
It needs no earlier mission files. The following Bash example starts a new
lineage using only the committed README and its current working copy.

```bash
umask 077
store=$(mktemp -d)
base=$(git rev-parse HEAD)
printf '%s\n' '["README.md"]' > "$store/allow.json"
tool=(.venv/bin/python -I -B tools/recovery/checkpoint.py
      --workspace "$PWD" --storage "$store" --allow "$store/allow.json"
      --mission example --base "$base")
"${tool[@]}" baseline --output first.json
```

Review the snapshot and patches. Record each printed SHA-256 separately
from storage. Set FIRST to the approved baseline digest before continuing.

```bash
"${tool[@]}" capture --ledger first.json --tip "$FIRST" --name update --output second.json
```

After reviewing the update, set SECOND to its independently retained digest.

```bash
"${tool[@]}" verify --ledger second.json --tip "$SECOND"
"${tool[@]}" restore --ledger second.json --tip "$SECOND" --destination "$store/restored"
```

Use persistent private storage (mode 0700) for real work. The external
JSON array lists exact reviewed, repository-relative files. Baseline uses
Git blobs. Extend the list for reviewed
additions and retain earlier paths for chain verification. For every previously
captured file intentionally absent, pass e.g. `--deleted src/old.py` on each
capture until reintroduced. Unexplained absence and false declarations fail.
Restore into an empty location. When completing the projection from Git, skip
all paths in the latest manifest’s cumulative_deleted list. Review
contents manually for secrets and personal material before capture. The
path restrictions alone cannot establish privacy.

Each generation under checkpoints/ retains a tree, manifest, incremental
patch against its predecessor and cumulative patch against the baseline.
Verify recomputes patches and checks the pinned snapshots, not working
copy equivalence. Restore produces only the selected files. Obtain remaining
files from the original Git tree. Existing destinations are rejected.

To recover an existing lineage retain its original mission ID, full baseline
SHA, original Git objects, all predecessor directories, compatible allowlist,
ledger relative to storage and separate trusted tip. A fresh checkout alone
cannot recover uncommitted files or establish trust in a discovered ledger.
Use the same Git diff settings. Preserve interrupted entries. Restart from
the last trusted ledger with a fresh output name. Occupied snapshot names
are skipped. Never promote an unverified ledger. See the A0 specification
for interruption handling and same-user and power-loss limitations.
