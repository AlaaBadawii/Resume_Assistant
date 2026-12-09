# Engineering baseline and canonical Master Resume validation

**Historical engineering record.** The latest remediation state is
[CHANGES REQUESTED](../evidence-selection-remediation/spec.md).
Earlier stopping points below retain their dated evidence and are superseded
for current navigation by the [feature index](../README.md).

**Latest owner review.** Master validation received partial acceptance for source and publication integrity, snapshot/catalog identity, observed body/table fidelity, provenance, stale-artifact detection and lexical matching. Compact selection was declined. Canonical regeneration is unauthorized. The [selection remediation specification](../evidence-selection-remediation/spec.md) awaits scope, plan and task approval.


**Current decision.** Engineering baseline APPROVED with non-blocking observations. The owner manually replaced the canonical DOCX and authorized local verification. The missing staging path is superseded. Actual-source verification is IMPLEMENTED — AWAITING REVIEW. Request targeted selection remediation before canonical artifact regeneration.

## Canonical-source continuation

The baseline approval covers the previously recorded 1,604 collected, 1,597 passed, seven private exclusions, zero failures, 11 warnings, dependency/Git checks and synthetic controls. Baseline NBO-01 calls for pytest-managed temporary storage, NBO-02 for resolving XML truth-testing warnings, and NBO-03 for a reproducible verification procedure covering preparation, exclusions, loopback and external isolation. These are future work. The accepted suite was not repeated.

**Identity and freshness.** Before extraction, compared the pinned SHA-256 capture of the ignored canonical regular DOCX with the prior managed publication. Its manifest and both verified envelopes identify a different digest. All 15 prior match and 15 plan source bindings differed. The new cache selector was absent, the pipeline stream hash agreed with pinned capture, a saved JD and budgets did not reuse a prior prepared run with the new generation, and generation source verification rejected all 15 historical plans. Historical documents derived from those runs need fresh candidate-dependent inputs before reuse. A JD-only analysis is independent of the candidate. No prior file was deleted or republished.

**Extraction.** Used run_extract_master with fresh private selectors, then load_committed_pair. Source filename, SHA, manifest generation, catalog and snapshot identities agreed; the final source digest remained stable. Publication version 1.0.0 contains schema 3.0.0 payloads. All 1,043 records have unique IDs, source filename, digest and location. All 948 direct body paragraphs match in order, including all numeric/date text. All 939 nonblank body paragraphs occur in evidence. There were 65 repeated nonblank paragraph occurrences in the source itself. All 104 rows across nine tables matched cell text in both snapshot and catalog. There were 639 list-marked paragraphs and zero missed explicit numbering markers. Fourteen contiguous detected sections start at numbered headings 1–14. Twelve preamble blocks remain outside those sections. The two unsupported structures are footer PAGE and NUMPAGES fields. Both preservation and classification completeness flags are false, with zero unresolved detail strings. The comparisons establish body fidelity, not perfect rendering or semantic classification.

**New information.** Located MCP project and technical-skill records, SDD project/skill/certification records, the software and learning project records, and capstone project and certification records. The catalog contains 234 technical-skill and 33 leadership-evidence records. The named learning project maps to project evidence, with learning and assistance context nearby. The capstone certification record retains both progress and completed-component language; its selected entry retains those qualifiers. No completed program or employment claim was generated. Body and table equality establish preservation of additional material, but there is no previous DOCX comparison establishing which individual skills were newly added. Correct scope of assisted expertise and planned versus delivered work still requires review of whole entries.

**Five actual-source checks.** Used the same literal synthetic requirements as the control, checked quotations against each synthetic JD, and used run_match_job and run_plan_sections with compact-1page. All five restored plans passed source-aware validation and selection/exclusion accounting. Each contained nine heading-based entries and two unresolved spans. In the RAG/MCP plan the latter were education and languages. No provider was invoked.

| Scenario | Match and classification | Actual compact-plan outcome |
|---|---|---|
| RAG / MCP | Both supported. First RAG citation unclassified; MCP cites a project. | RAG citation excluded for missing destination; eight other selected records contain the term. MCP reaches Projects. |
| Python / SQL | Both supported. First Python citation unclassified; SQL cites experience. | Python citation excluded for missing destination; ten other selected records contain the term. SQL reaches Experience. |
| AI-assisted development / SDD | Exact first phrase not_assessable; SDD supported by project evidence. | SDD reaches Projects. Related assistance language does not establish an exact match for the other phrase. |
| Multimodal LLM / image processing | Both supported by project evidence. | Both citations excluded by content budget. No selected record contained either exact phrase. |
| Marine seismology / subsea navigation | Both not_assessable. | No positive evidence or selected phrase for either. Incomplete extraction coverage limits negative conclusions. |

The named the software and learning project records and the capstone project record were budget-excluded across all five plans. The capstone certification record survived all five. These results distinguish preservation in the catalog from availability in a compact output.

**Findings and acceptance gates.**

| Severity and layer | Evidence and impact | Smallest proposed action, acceptance and risk |
|---|---|---|
| High for multimodal tailoring, planner ranking/budgets | Two supported requirements lost all matching selected text. Project selection exhausted the compact budget. | Evaluate ranking within the existing cap using this case. Require an eligible directly relevant project to survive when it fits, with its source group intact. Preserve hard caps, ordering, provenance and low-overlap behavior. |
| Medium, match-to-plan handoff | First lexical hits for RAG and Python have no output mapping despite eligible alternative evidence. This disconnects formal match citations from selected supporting text. | Specify a deterministic way to carry eligible equivalent citations through planning. Require selected scoped support where available without promoting preamble/contact text or broadening lexical semantics. |
| Low for content fidelity, coverage | Footer page fields and preamble prevent complete flags and constrain negative matching. No body or cell loss observed. | Retain honest coverage diagnostics. If changing handling, isolate presentation-only fields with fixtures and ensure genuinely lost content still prevents a definitive negative. |
| Operational, stale derived data | Old publication, matches and plans reference another SHA. | Keep historical runs distinguishable. After separate authorization, regenerate candidate-dependent outputs and verify current digest/generation at each handoff. Avoid replacing prior evidence during review. |

Relevant implementations and regression suites are the [matcher](../../../src/resume_assistant/matching.py), [planner](../../../src/resume_assistant/section_planner.py), [planner acceptance tests](../../../tests/test_planning_acceptance.py), [matching regressions](../../../tests/test_matching_remediation.py), and [structural tests](../../../tests/test_structural_fidelity.py). The observations justify a targeted selection review. No schema redesign is supported by the evidence.

**Seven private tests, inspected only.** The evidence ID determinism test checks repeatability plus nonempty input. Catalog round-trip checks digest, counts and detected-section count. The extractor and template source-untouched tests check genuine byte/hash invariants, with one additionally expecting the canonical basename. The numbering test checks format resolution but assumes definitions exist and a fixed ID is unused. The heading-count test assumes the observed 14 and distinct identifiers. The preamble test assumes at least one section and a leading contiguous unclassified span. Use synthetic fixtures for general invariants and version-specific private expectations for known document structure. A matching count alone cannot establish correct boundaries.

**Scope.** Only the existing mission record, roadmap and decision ledger were updated for this continuation. The scripts and synthetic JDs, matches, plans, manifest and generation are private verification outputs. The application, tests, canonical DOCX and previous artifacts were preserved. Owner decisions remain on remediation and subsequent canonical processed-artifact regeneration.

## Historical staged-source attempt

The following dated scope, task states and missing-input finding describe the earlier attempt. The continuation above supersedes its source location and stopping point.

## Scope and acceptance

On December 6, 2026 the owner authorized this plan and its tasks. Establish a reproducible synthetic engineering baseline and determine whether the staged DOCX can supply faithful evidence to the existing deterministic matcher and planner. Preserve source identity, committed-pair validation, schema compatibility, lexical matching semantics, planner accounting, and mandatory human review. Apply the [engineering principles](../../constitution/principles.md).

Use only the designated private staging location and new, ignored private output selectors. Preserve canonical inputs and accepted outputs. Live providers, document generation on private inputs, dependency changes, application/test edits, remediation, and promotion are outside scope. Only aggregate findings belong in this record.

| Task | Evidence required for acceptance | Progress |
|---|---|---|
| A. Confirm starting state and foundation decision | Exact revision, changes, authority, versions and owner decision | Five foundation files inspected. Start at `c26b02053e66422c2a25d287158f520374280e95` on main, one ahead of local origin/main. Only AGENTS.md modified and four untracked constitution files. Index empty. Foundation accepted with NBO-01–03. |
| B. Run focused then broad synthetic checks | Commands, execution boundaries, counts, warnings, failure attribution and comparison with November 28 | Complete. Focused: 193 passed. Final full run: 1,604 collected, 1,597 passed, 7 deselected, 0 failed or skipped, 11 warnings. |
| C. Locate the staged update | Regular owner-provided DOCX and Git ignore verification | BLOCKED. The designated staging directory and file were absent. Private source and proposed output paths match the Git ignore rule. No canonical substitute was used. |
| D. Validate extraction | Reopen isolated committed pair, compare source/manifest/catalog/snapshot digests, schemas, location and contents against source paragraphs, headings, lists, dates, numbers and tables | Depends on C. Assess omissions, truncation, duplication and classification. Distinguish training, employment, ongoing study, assisted delivery and plans. |
| E. Check deterministic use | Five synthetic quoted JD analyses through matching and source-validated planning. Check discoveries, exclusions, entry grouping and unsupported requirements | Depends on D. Scenarios cover RAG/MCP, Python backend, AI-assisted development/SDD, multimodal LLM applications and a low-overlap role. |
| F. Report and decide | Severity, cause, user impact, remediation criteria, regression risks and explicit promotion gate | Block promotion pending staged-source verification. The owner retains both acceptance and promotion decisions. |

The owner will decide whether to supply any missing input, authorize observed remediation, accept the verification, and separately authorize canonical promotion.

## Environment and synthetic verification

Linux x86_64, WSL2 kernel 6.18.33.2-microsoft-standard-WSL2, project CPython 3.12.14, pip 25.0.1, pytest 9.2.0, Pydantic 2.14.3, python-docx 1.2.0, lxml 6.1.3, Gradio 6.32.0, WeasyPrint 70.0, Ubuntu libreoffice-writer 1:7.3.7-0ubuntu0.22.04.13. Setuptools is declared as a build requirement and has no installed distribution metadata in this venv. No build was required. `.venv/bin/python -B -m pip check` returned “No broken requirements found.” Pip disabled an unwritable user cache. `git diff --check` passed at entry.

All pytest runs used the project venv against a mode-0700 temporary export of `git archive HEAD`, with the working foundation documents copied in. This gives fixture paths a repository root containing no real private data or environment file. The test runner clears inherited environment variables, disables analytics, external pytest plugins, hub access, bytecode and pytest cache, and places temporary files and XDG caches in the run directory. A temporary Python audit hook blocks external DNS/socket destinations and opens of the original private files and root .env. The test modules use injected provider transports. The actual HTTP/TLS cases bind to 127.0.0.1 and generate a temporary certificate with OpenSSL. Local Writer conversion and the optional WeasyPrint preview have separate prerequisites. No paid or external-provider test was identified.

Exact test invocations from the repository root, with the run-specific wrapper and seven README exclusions:

```bash
audit_dir=/tmp/ra-baseline.V6ftkRrJ
"$audit_dir/run" tests/test_job_text.py tests/test_job_grounding.py tests/test_planning_pipeline.py tests/test_resume_generation.py::test_generation_sends_aliases_and_resolves_real_ids tests/test_resume_generation.py::test_pii_tainted_resume_draft_is_never_echoed_in_repair_input > "$audit_dir/focused.log" 2>&1
"$audit_dir/run" tests \
  --deselect=tests/test_evidence.py::test_evidence_ids_are_deterministic \
  --deselect=tests/test_evidence.py::test_catalog_pydantic_round_trip \
  --deselect=tests/test_extractor.py::test_extraction_does_not_modify_source \
  --deselect=tests/test_extractor.py::test_numbering_resolution_from_numbering_xml \
  --deselect=tests/test_section_detector.py::test_master_resume_top_level_section_count \
  --deselect=tests/test_section_detector.py::test_unclassified_blocks_for_preamble \
  --deselect=tests/test_template.py::test_master_resume_untouched > "$audit_dir/broad.log" 2>&1
```

The wrapper changes into `$audit_dir/tree` and executes the following command, with `project_dir` set to the original repository root:

```bash
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 TMPDIR="$audit_dir/tmp" \
  XDG_CACHE_HOME="$audit_dir/cache" XDG_CONFIG_HOME="$audit_dir/config" \
  RA_ORIGINAL_ROOT="$project_dir" PYTHONPATH="$audit_dir/guard:$audit_dir/tree/src:$audit_dir/tree" \
  GRADIO_ANALYTICS_ENABLED=False HF_HUB_OFFLINE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  PYTHONDONTWRITEBYTECODE=1 LLM_PROVIDER=responses \
  "$project_dir/.venv/bin/python" -B -m pytest -p no:cacheprovider "$@"
```

The restricted broad attempt was interrupted after a failure indicator during the cover-letter module and a stall. It produced no final test summary. The first broad invocation collected 1,604 tests and selected 1,597. A local socket probe reproduced sandbox `PermissionError` (EPERM) on a loopback bind. With local socket access permitted under the same isolation settings, the ten real loopback HTTP/TLS cases and synthetic Writer conversion all passed together (11 collected, 11 passed, zero failures, skips, deselections, or warnings). A fresh full broad run was then started with local sockets available and a separate temporary test directory.

The exact local-tool retry and first completed broad run used the same wrapper:

```bash
"$audit_dir/run" tests/test_urllib_transport.py tests/test_cover_letter.py::test_cover_letter_cli_pdf_only_converts_synthetic_letter > "$audit_dir/local-tools.log" 2>&1
"$audit_dir/run" -o faulthandler_timeout=90 --basetemp="$audit_dir/permitted-tests" tests \
  --deselect=tests/test_evidence.py::test_evidence_ids_are_deterministic \
  --deselect=tests/test_evidence.py::test_catalog_pydantic_round_trip \
  --deselect=tests/test_extractor.py::test_extraction_does_not_modify_source \
  --deselect=tests/test_extractor.py::test_numbering_resolution_from_numbering_xml \
  --deselect=tests/test_section_detector.py::test_master_resume_top_level_section_count \
  --deselect=tests/test_section_detector.py::test_unclassified_blocks_for_preamble \
  --deselect=tests/test_template.py::test_master_resume_untouched > "$audit_dir/permitted.log" 2>&1
```

The first complete broad run had 1,604 collected, 1,572 passed, 25 failed, 0 skipped, 7 deselected and 11 warnings. All 25 failed in `tests/test_publication.py` while its `_make_project` fixture called `tempfile.mkdtemp(dir='/tmp/opencode')` with a missing parent. Each failure had the same ENOENT. Creating that temporary directory and rerunning the unchanged module gave 31 collected and 31 passed, zero failures, skips, deselections or warnings.

```bash
mkdir -m 700 /tmp/opencode
"$audit_dir/run" tests/test_publication.py > "$audit_dir/publication.log" 2>&1
"$audit_dir/run" -o faulthandler_timeout=90 --basetemp="$audit_dir/final-tests" tests \
  --deselect=tests/test_evidence.py::test_evidence_ids_are_deterministic \
  --deselect=tests/test_evidence.py::test_catalog_pydantic_round_trip \
  --deselect=tests/test_extractor.py::test_extraction_does_not_modify_source \
  --deselect=tests/test_extractor.py::test_numbering_resolution_from_numbering_xml \
  --deselect=tests/test_section_detector.py::test_master_resume_top_level_section_count \
  --deselect=tests/test_section_detector.py::test_unclassified_blocks_for_preamble \
  --deselect=tests/test_template.py::test_master_resume_untouched > "$audit_dir/final.log" 2>&1
```

**Fresh final result.** All 1,597 selected tests passed in 72.42 seconds (exit 0), from 1,604 collected with 7 deselected, 0 failed and 0 skipped. The focused run passed 193 of 193 in 8.48 seconds, with 0 failed, skipped, deselected or warnings. The final run's 11 python-docx FutureWarnings came from XML element truth testing in `docx/oxml/parser.py:62` (3 in evidence, 7 in extractor, 1 in nested integrity). Collection, passes, failures, exclusions and warning count agree with the November 28 record at the same application commit. The focused and diagnostic results overlap the full suite and are reported separately.

## Scenario controls

Five valid schema-2 synthetic analyses were built from literal required-skill quotations. Each quotation was checked against the corresponding synthetic JD. The local extraction, match and plan services processed an invented DOCX with a learning-project entry and technical skills. Plans used the compact preset, passed the CLI's source-aware validation, and selected every positive matched record. This separately checks the scenario inputs and deterministic route while the updated source is unavailable.

| Scenario | Synthetic requirements | Synthetic control result |
|---|---|---|
| AI engineering | RAG, MCP | 2 supported, matched records selected under projects |
| Python backend | Python, SQL | 2 supported, matched records selected under technical skills |
| AI-assisted development | AI-assisted development, SDD | 2 supported, matched records selected under projects |
| Multimodal applications | multimodal LLM, image processing | 2 supported, matched records selected under projects |
| Low overlap | marine seismology, subsea navigation | 2 no_evidence_found, no matched record selected |

These are controls on invented evidence. The updated source's content, grouping, exclusions, and competency boundaries require a separate run against the actual staged document.

## Findings and disposition

| Finding and severity | Evidence and root cause | Impact and proposed acceptance criterion | Regression risk |
|---|---|---|---|
| Missing staged input — blocks promotion | The staging directory and `data/private/staging/Master_Resume.docx` were absent. Why the file is unavailable is unknown. The [extractor](../../../src/resume_assistant/extractor.py) requires an actual document. | Source identity, structural fidelity, topical preservation, and planning on the updated profile are unverified. Supply the staged DOCX, compare the managed pair to the source, and complete the five scenario checks before deciding promotion. | Substituting the old Master or synthetic evidence could conceal lost content, wrong section assignment, or inflated claims. |
| Publication fixture portability — medium for repeatable verification | [The fixture](../../../tests/test_publication.py) assumes an existing `/tmp/opencode`; all 25 ENOENT failures occurred there. All 31 publication cases passed after creating the directory. | The current suite requires that temporary parent. If test remediation is approved, use per-run pytest temporary storage. Accept when the module passes on a clean host without the fixed directory. | Preserve private modes, artifact paths relative to the fixture root, simulated failures, and previous-generation preservation assertions. |
| Local socket restrictions — environment limitation | A loopback bind returned EPERM in the restricted sandbox. With socket permission, [HTTP/TLS transport](../../../tests/test_urllib_transport.py) and [Writer PDF export](../../../tests/test_cover_letter.py) passed together. | Use a loopback-capable, isolated runner for these cases. Retain external-network blocking and synthetic inputs. No application change indicated. | Omitting these cases would lose coverage of redirects, timeouts and actual PDF conversion. |

No evidence currently justifies a change to the extraction schema, classifier, matcher, or planner. Private-source coverage remains open for the owner-described MCP, Resume Assistant, SDD, AgentClinic learning work, IBM capstone progress, and expanded skills. Check learning versus employment, in-progress versus completed, intended versus implemented, and assisted versus independent contributions in their source context.

## Reproducing the isolation

Allocate a fresh directory using the following shell setup from the checkout. Use its path in place of the run-specific path above. Set the wrapper's `project_dir` to the absolute project root and use the wrapper environment and commands recorded above.

```bash
umask 077
audit_dir=$(mktemp -d /tmp/ra-baseline.XXXXXXXX)
mkdir "$audit_dir/tree" "$audit_dir/guard" "$audit_dir/tmp" "$audit_dir/cache" "$audit_dir/config"
git archive c26b02053e66422c2a25d287158f520374280e95 | tar -x -C "$audit_dir/tree"
cp AGENTS.md "$audit_dir/tree/AGENTS.md"
mkdir -p "$audit_dir/tree/specs"
cp -r specs/constitution "$audit_dir/tree/specs/"
```

Place this test-process audit hook in the temporary `guard/sitecustomize.py`. The synthetic export, clean environment, injected transports and reviewed loopback endpoints provide the other isolation boundaries.

```python
import ipaddress
import os
import sys

def guard(event, args):
    if event in ('socket.getaddrinfo', 'socket.connect', 'socket.sendto'):
        host = args[0] if event == 'socket.getaddrinfo' else args[1]
        if isinstance(host, tuple):
            host = host[0]
        elif event != 'socket.getaddrinfo':
            return  # Unix domain socket
        if host is None or host == 'localhost':
            return
        try:
            if ipaddress.ip_address(host).is_loopback:
                return
        except ValueError:
            pass
        raise PermissionError('Synthetic verification blocks external network')
    if event == 'open' and isinstance(args[0], (str, bytes)):
        p = os.path.abspath(os.fsdecode(args[0]))
        root = os.environ['RA_ORIGINAL_ROOT']
        if p == root + '/.env' or p.startswith(root + '/data/private/'):
            raise PermissionError('Synthetic verification blocks real private input')
sys.addaudithook(guard)
```
