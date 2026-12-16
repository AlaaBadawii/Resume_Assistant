# verification-reproducibility · A1 · M0/M1
APPROVED UNDER MISSION CHARTER v1 by the December 16 owner instruction
accepting A0 and authorizing A1 only, including package and local dependency
exceptions. Independent review deferred. A08 and NBO-01 through NBO-03.

- R1 / AC1 Publication tests pass using pytest storage with no fixed parent.
- R2 / AC2 Export reviewed synthetic inputs, run from linked bytes with clean
  environment and loopback-only Python network. Reject private paths, missing
  exclusions and unexpected selections before execution. Record all seven reasons.
- R3 / AC3 Trace XML warnings and fix fixture misuse without filtering warnings.
- R4 / AC4 Focused then complete gate, report counts, versions, input hashes,
  review and recoverable checkpoint. No dependency policy, application behavior,
  private inputs, live providers or A2 changes.

## Phase A remediation
AC5 Require reviewed paths and exact collection/selection in both modes,
including all seven exclusions. Reject extras, omissions and duplicates.
AC6 Exercise Python socket, DNS and original input guards including relative
directory descriptors. Document trusted code and native boundaries.
AC7 Persist structured outcomes, reasons, environment, hashes and exit status.
AC8 Keep workstation paths and raw evidence private. Preserve historical copies.
