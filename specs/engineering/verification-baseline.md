# Reusable verification baseline

## Evidence boundaries · 2026-12-17

[A10](../features/phase-a-readiness-review/validation.md) recorded 1,639
synthetic passes with seven private exclusions. The separately authorized
[B1](../features/current-source-regeneration/validation.md) focused run
passed 415 including those seven. [B2](../features/compact-document-usability/validation.md)
and [B3](../features/workflow-cache-acceptance/validation.md) share one
136-pass regression result. Separate evaluation assertions failed for D01
and D02. These historical counts grant no permission to run private tests.
Keep the synthetic inventory and exclusions below intact.

## Synthetic commands

Use Git, OpenSSL, LibreOffice Writer, the existing Python 3.12 project venv
and installed preview dependencies on a loopback-capable Linux host. Set P to the absolute project venv Python path. From
the linked checkout run the following with --focused first, then without it.

```sh
"$P" -I -B tools/synthetic.py
```

The runner uses working bytes from Git-listed src/tests Python files
(including nonignored new files), the explicit historical JSON fixture,
blank template, .gitignore, main.py, pyproject.toml and runner modules.
Review new inputs as synthetic before running. Explicitly extend the list
for new non-Python fixtures. No original virtual environment is copied.
The private run directory contains inputs.json, environment.json and
converter.txt. Retain these with results. Versions document the run and
do not constrain dependencies. Keep the run directory in private persistent storage via TMPDIR.
results.json records the pytest exit status, selected and collected identities,
outcomes, differential exclusions, warning summaries and input hashes.
Retain stdout separately for diagnostics. Startup failures before pytest may
leave incomplete evidence and cannot establish success.

Review tools/synthetic_inventory.json alongside every input or test change.
Inspect new files before adding exact relative input names. Compare the failed
collection report against the list, explain every delta and edit only reviewed
identities in sorted order. Never accept a generated list blindly. Repeat focused
and full gates. Run the separate harness tests with
`"$P" -B -m pytest -p no:cacheprovider -q tools/test_synthetic.py tools/recovery/test_checkpoint.py`.

The child receives an allowlisted environment with separate HOME, temp,
cache and configuration paths, disabled pytest plugin autoload, analytics
and hub access. Python sitecustomize guards original project paths and
external DNS/socket operations through CPython audit events. Checks cover
ordinary opens, os.open with dir_fd via Linux procfs, path-based directory
listing, connect, bind, sendto, sendmsg and address lookups. Loopback and
local sockets remain available. Assume trusted reviewed tests, ordinary
Python startup and stable files. Address parsing may resolve a hostname before a socket audit event. Never use external hostnames for real connections. Audit-event rejection cannot establish that no DNS traffic occurred. Direct native calls, inherited descriptors,
metadata probes and children bypassing sitecustomize are outside this guard. Native subprocesses including LibreOffice
are outside Python audit enforcement. Use synthetic inputs and injected
transports only. This is a trusted-test harness, not an OS sandbox.

## Seven required exclusions

Full collection must contain each exact node once. Both modes check this
before execution. Renaming or parametrizing a private case requires review.

- `tests/test_evidence.py::test_catalog_pydantic_round_trip` — Real catalog and section counts.
- `tests/test_evidence.py::test_evidence_ids_are_deterministic` — Real source evidence IDs.
- `tests/test_extractor.py::test_extraction_does_not_modify_source` — Canonical source bytes.
- `tests/test_extractor.py::test_numbering_resolution_from_numbering_xml` — Master numbering definitions.
- `tests/test_section_detector.py::test_master_resume_top_level_section_count` — Master heading layout.
- `tests/test_section_detector.py::test_unclassified_blocks_for_preamble` — Master preamble span.
- `tests/test_template.py::test_master_resume_untouched` — Canonical document digest.

See [A1 validation](../features/verification-reproducibility/validation.md)
for current evidence addressing NBO-01–03. Earlier records follow.

The earlier recorded full application gate is 1,626 collected, 1,619 passed,
seven deselected, zero failures/skips and eleven warnings on the clean
publication equivalent tree. Its exact timing and scope live in the
[feature verification](../features/evidence-selection-remediation/verification.md).
This documentation mission does not repeat or strengthen that evidence.

## Historical synthetic gate — 2026-12-12

The [comprehensive audit](../../docs/audits/2026-12-12-project-audit.md#verification-evidence)
ran exported af30936 with 1,632 collected, 1,625 passed, seven private exclusions,
zero failures/skips and 11 existing XML warnings in 133.24 seconds. Its commands,
environment, test-scope digest, isolation boundaries and incomplete first attempt
are recorded there. Audit defect probes expose missing negative-path coverage
within the passing suite. NBO-01–03 were open at that date.

Require numeric loopback addresses for live socket fixtures. CPython may
resolve hostnames while parsing socket addresses before emitting an audit
event. The guard rejects explicit external resolution events and external
connection targets but cannot guarantee zero resolver traffic from such
parsing. Environment file protection targets the exact .env path. Never
point fixtures at other environment files. Use only trusted synthetic code.

From A4 the focused inventory also covers pipeline/UI, resume and letter
generation and DOCX rendering. See FOCUS in tools/synthetic_gate.py. All
application modules still collect before either selection is applied.
