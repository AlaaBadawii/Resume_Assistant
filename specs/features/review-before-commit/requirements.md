# Owner decision of 2026-12-09

Parent M0. This update extends controlled-git-publication at the owner's request before planner work.

- R1. Implementation and corrections end with unstaged, uncommitted changes, branch, baseline, scope, owner exclusions, diff instructions and evidence tied to tested source.
- R2. Explicit owner invocation binds reviewed bytes, modes, paths and new files. Reject conflicts, drift, unrelated additions, sensitive contents and mismatched evidence before commitment.
- R3. Only the invoked skill stages the authorized files, inspects the staged diff, commits, audits all outgoing history, pushes the feature ref and verifies remote read-back. Preflight performs only reads.
- R4. Preserve existing-SHA publication, retry without another commit and idempotent read-back. Independent GitHub review, final acceptance and merge remain separate.

Scope covers governance, skills and disposable synthetic verification. Application changes, planner work and real project staging, commits, publication and integration are excluded.
