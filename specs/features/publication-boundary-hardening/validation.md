Exercise AC1–3 in publication tests then isolated focused and full gates.

AC1–2 introduced linked bundle and replacement tests. Both passed. The first
full gate exposed two planner mocks that still intercepted Path.read_bytes.
Updated them to simulate a missing input on descriptor-relative open and
preserved the CLI diagnostic. The revised gate passed 1,628 application cases.
Independent review then found a late relocation window during temporary manifest
writing. Added a final pre-replacement callback and a regression demonstrating
the previous generation remains readable. Independent renewed review resolved
that finding on the final focused input. AC3 rejects source aliases through
the same private reader. The trusted project root and stable storage assumptions
remain. No claim of atomicity across arbitrary hostile filesystem changes.
### Local evidence · a2
Ran the verification baseline commands with --focused and then full.
161 focused and 1629 full passes from 1636 collected.
Seven named private exclusions, no skips, failures or warnings. Both exit 0.
Shared inputs.json SHA-256 1d2279795f5f5ec64a795ec93553ce5d4a35b3f730165fa8a5fb9b20028cea1c.
Private execution records and verified recovery identities are in the mission handoff.
Synthetic technical evidence only. No private evaluation or owner acceptance.

