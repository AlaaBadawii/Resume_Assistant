# B1 procedure

1. Verify [requirements](requirements.md), dependencies and [authorization](../phase-a-readiness-review/phase-b.md). Stop on missing scope.
2. Capture current bytes once. Record source and previous selector hashes privately. Confirm old generation readability. Run README extract-master on approved paths. Reopen through managed reader and reconcile every record with snapshot and source. Generate new match and plan in a fresh location and replay against that generation. On failure retain generations and follow only the approved rollback procedure.
3. Complete [validation](validation.md). Preserve prior outputs and record failures before any repeat.
