# A1 verification plan
AC1 Exercise publication including replacement failures without /tmp/opencode.
AC2 Probe forbidden network and paths, exclusion drift, origin and clean environment.
AC3 Run builder consumers with default warnings and inspect the complete gate.
AC4 Check counts, package inventory, converter, prior pins, patches and recovery.
Historical execution follows. Set P to the absolute project venv Python path.

## December 16 results · linked worktree at branch and HEAD in spec.md
With loopback and local Writer permission, run from the checkout.

```sh
"$P" -I -B tools/synthetic.py --focused
"$P" -I -B tools/synthetic.py
```

First startup failed before collection on missing editable metadata names.
Inventory now scans venv installed packages only. No warning filters added.

- AC1 /tmp/opencode absent. Focused 157 passed, 1475 deselected including
  seven private and 1468 out-of-focus cases in 15.99 s.
- AC2 Both runs checked export origin, simulated forbidden open, DNS and
  connect events, missing and duplicate exclusion identities. See environment.json
  for seven reasons and 70 package versions, converter.txt for Writer.
  Native subprocesses are outside Python audit enforcement.
- AC3 OxmlElement argument two is attributes. Removed 29 misplaced parent
  arguments while preserving explicit append operations and real attributes.
  Eleven historical warnings reduced to zero reported in both completed runs.
- AC4 One broad run exited 0 in 111.51 s. As on December 12, 1632 collected,
  1625 passed, seven excluded, zero failed/skipped. No added tests. Identical
  85 input records in both runs. inputs.json SHA-256
  5d18ce395f4088e8bb33577a5c13b2770ddbc95bd8874847bf87ed7b97d5ea1e.
  External a1-review.json binds review and recovery to final manifest.

## Phase A continuation · AC5–8
The verified 85 historical inputs produced 1,632 distinct collected identities
including the seven reviewed exclusions. The reviewed inventory adds one input
to each subsequent run. No application case changes in this correction.
The first guard wrapper lost os.supports_dir_fd membership, causing 147 focused
failures. Preserved the underlying capability and reran both documented commands.
157 focused passes in 14.20s, then 1,625 full passes in 88.15s with seven private
exclusions and zero warnings, failures or skips. Both returned zero.
The separate harness command in the baseline passed 27 cases including incomplete,
extra and duplicate collection, wrong selection, guard events and real directory
descriptor and alias attempts in a synthetic fixture. Full inputs.json SHA-256
0a2881572b3c3ea3739f048156ac533c1313f493cbc3648d3f1e78083c5b6005.
Independent stage review confirmed inputs, results and publication exclusions.
Documented pre-audit DNS parsing and startup evidence limits. Use trusted
tests only. Originals remain privately checkpointed. Exclude this directory's
inputs.json, environment.json and converter.txt from publication.
