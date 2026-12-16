# Project engineering audit and development preparation

Audit date 2026-12-12. Audit findings/direction accepted in principle. The
[final charter](../../specs/engineering/autonomous-execution-charter.md) supersedes
the provisional execution order below for the pending mission decision. Application source is
unchanged. This mission authorizes investigation and preparation only.

## Decision and evidence summary

The local product has implemented the full extraction-to-resume/letter workflow.
The accepted baseline is integrated through 52f361c / PR #2 and the specification
merge at remote main 532023a228c0dd1622455c5f3c7b52547f2f63ec. The published
compact correction af30936f7d78781ee4a0fa640cdfa4fc621e6a0f is one commit ahead.
The owner reports independent APPROVE WITH NON-BLOCKING OBSERVATIONS. The
earlier Accepted response covered its handoff while review was pending. This
audit initially inferred final acceptance by combining those events. Charter
preparation corrected that inference. Explicit final feature acceptance and
separate merge authorization remain pending. The review URL and individual observations were not
provided, so their exact contents have not been independently inspected here.

Personal-use readiness remains unestablished. Current-source canonical processed
inputs are stale according to the accepted historical source-validation evidence.
New synthetic audit probes expose publication confinement and integrity defects,
plus run isolation and concurrency defects. Human evaluation of generated claims,
readable exports and repeated real use remains necessary.

The [branch report](2026-12-12-branch-reconciliation.md) covers every local branch,
remote head, worktree, stash and unpublished line. The
[autonomous proposal](../../specs/engineering/autonomous-execution-proposal.md)
defines delegated execution boundaries and authorization choices.

## Scope, method and limits

Read AGENTS.md, specs entry point, all constitution documents, roadmap, feature
index, engineering records and applicable retrospective and correction packages.
Three independent agents investigated Git history, extraction/publication/planning,
and generation/export/workflow. The lead inspected implicated source and callers,
reran the synthetic defect probes and independently checked source-tree equivalence.
Each sub-investigation supplied limitations. This is a broad engineering review,
with deeper failure-path inspection at trust boundaries. It provides no formal
proof of all source paths or complete historical-secret clearance.

Started on feature/compact-scoring-correction at af30936 with seven pre-existing
unstaged documentation edits, an empty index and no untracked files. These edits
came from the preceding reconciliation in this session and are preserved. Their
paths are inventoried in the branch report. New audit records and current-status
reconciliation extend that scope. No application, test or canonical artifact edits
are part of this mission.

## Architecture and implemented contracts

| Boundary | Implemented capability and assessment | Remaining evidence or correction |
|---|---|---|
| Source capture and extraction | Immutable DOCX bytes are hashed and parsed together. Paragraph/list/table/nested structure and unsupported content diagnostics are retained. | Heading/classification heuristics and incomplete coverage limit negative conclusions. CLI resolves symlinks before helper validation. |
| Evidence publication | Immutable schema-3 pairs use version-1 envelopes and a manifest commit point, checksums, pair validation and legacy catalog reads. General private writer has pinned no-follow, exclusive temporary files and atomic replacement. | Generation storage does not preserve those protections throughout. Version and coordinate validation have gaps below. |
| JD interpretation and matching | Quotation-grounded schema-2 analysis, deterministic lexical matching, component support and coverage-aware negative statuses. | Lexical support does not establish competency or entailment. Live-provider behavior and actual output quality need authorized evaluation. |
| Planning | Whole-entry grouping, caps, outcome accounting, source/policy replay and cache-policy separation. Corrected compact 2.1.1 retains 2.0.0/2.1.0 replay under schema 2. | Correction awaits integration. Bounded search has no optimum guarantee. Historical 85-project benchmark records a one-skill gap. |
| Resume and letters | Scoped aliases, content/source bindings, local identity assembly, bounded repair and safe feedback. Resume supplemental SK aliases are documented. Unsupported letter metrics fail. | Mandatory human factual review. Resume metric mismatches can warn. Private provider/data authority remains separate. |
| Rendering/export | Structured single-column DOCX, optional Writer PDF with isolated profile and timeout, compact fitting and filenames. | Readability/page fitting require visual review. PDF page counting is heuristic. Files publish individually and failures can leave partial outputs. |
| CLI and Gradio | Stage commands and local orchestration, prepared-run caching, loopback-only UI, share disabled, shared document-generation concurrency group. | Cross-process/API concurrency gaps, UI review disclosure and full cold/cached user acceptance. |

Filesystem persistence and deterministic services suit the personal local scope.
The main boundary weakness is pipeline dependence on CLI services and private
helpers, including mutable cli.PROJECT_ROOT. Modules are focused by domain but
several are large. resume_generator has 1,862 lines, cli 1,421, section_planner
1,348, renderer 941, UI 800 and pipeline 792. Extracting explicit stage services
can address the proven shared-state issue. A broad framework or storage redesign
has no demonstrated requirement.

## Prioritized findings

Severity combines demonstrated behavior and user impact. High findings threaten
the stated private filesystem boundary. Medium findings undermine integrity,
isolation or repeatable validation. Low findings are bounded robustness or clarity
gaps. No critical exploit was established.

| ID / severity | Evidence and impact | Recommended resolution and acceptance |
|---|---|---|
| A01 High, publication confinement | publication_store.py reserve_generation, lines 131–153, uses Path.mkdir through bundle/generations components after initial secure setup. A pre-existing synthetic bundle symlink created a generation outside the private processed root. cli.py line 206 calls it during extraction. Envelope operations also reopen absolute generation paths. | Use pinned no-follow traversal through reservation, writing and read-back. Full-entry tests must reject bundle/generations symlinks and directory replacement without creating or altering an outside artifact, while preserving failed-publication and prior-generation behavior. Local filesystem manipulation is the demonstrated prerequisite. |
| A02 Medium, version acceptance | publication.py makes manifest/envelope format_version an unrestricted string. publication_reader.load_committed_pair and publication_store.read_generation_artifacts accept manifest and catalog-envelope version 99.0.0. Only the snapshot envelope explicitly rejects it. Lead reran complete synthetic publications. | Fail closed for manifest and both envelopes. Checksum-valid unknown versions must fail through managed read entry points. Preserve supported 1.0.0 and legacy catalog behavior. |
| A03 Medium, provenance consistency | publication_integrity._validate_record_text checks content and some table fields. A paragraph record with paragraph_index=999 and document_part=word/nonexistent.xml passes pair validation against an intact snapshot. | Validate recorded coordinates and source-derived identities against snapshot structures, including relevant table ancestry. Preserve deliberately unknown legacy metadata. This is cross-artifact consistency and extractor-regression detection, with no authentication claim against a writer of the whole pair. |
| A04 Medium, run allocation | pipeline.py lines 188–204 returns an unreserved timestamp/slug path. Two identical allocations return the same path. Separate processes can overwrite each other's JD and downstream artifacts. The same function follows a runs symlink and chmods its target before confined write validation. | Atomically reserve private run directories through confined handles. Test process contention, symlink/replacement rejection and refined-name relocation. No outside permission mutation or mixed run artifacts may occur. |
| A05 Medium for API embedding, shared state | pipeline.py lines 532–533/665 and letter equivalents mutate cli.PROJECT_ROOT. Lead reran overlapping synthetic calls. One observed the other's root and final restoration left a stale root. The normal UI's shared concurrency group mitigates one app instance. | Pass root explicitly through stage services, or use a bounded serialization correction with documented limits. Concurrency and exception tests must preserve each root and restore state. |
| A06 Medium, visible review limitation | UI success paths show traceability Verified and may show zero warnings. ui.py lines 214–248 and 307–345 omit mandatory human factual/layout review and unverified entailment. Models retain the review flags. | Add concise resume/letter success-state guidance. Test both flows preserve visible review status even with zero validator errors. Owner usability review remains required. |
| A07 Medium, historical privacy | Original local main/remediation histories contain report/fixture material replaced in clean history. Five unpublished commits remain on that unsafe line. Clean replacement source trees are identical and integrated. | Preserve and quarantine those refs. Owner scopes containment, retention and any historical cleanup separately. A branch deletion cannot establish erasure of old objects or external copies. No full newly outgoing blob audit was done here. |
| A08 Medium, reproducibility debt | tests/test_publication.py line 72 requires /tmp/opencode. Dependency ranges have no lock/constraints snapshot. Seven real-source tests require deliberate exclusions. Historical verification-baseline.md still calls the older 1,619-pass gate latest. | Portable fixture storage and a versioned isolated runner/environment recipe. Record exact Python/packages/converter, exclusions, source fingerprint and warnings. Decide constraints policy without changing dependencies implicitly. |
| A09 Low, PDF validity/page count | pipeline._count_pdf_pages counts byte patterns. A %PDF- header plus EOF counts zero. Compact completion accepts <=1. Renderer signature checking alone accepts this malformed output. | Reject impossible/unknown page counts and validate expected converter output. Use a justified local mechanism, test malformed/compressed cases and real synthetic conversion. Any new dependency needs approval. |
| A10 Medium, current documentation | Constitution and retrospective requirements still present accepted 52f361c follow-ups as awaiting code review. Entry point repeats superseded scoring/policy decisions. | Current navigation now points to exact accepted scope, audit and sequence. Retrospective wording remains historical with explicit supersession. A dedicated reconciliation slice should align current contract summaries and requirement-level verification without erasing original decisions. |

Additional review items remain bounded. cli.run_extract_master at line 154 and
run_analyze_job at line 252 call resolve before no-follow reads. Source inspection
establishes alias following but a normal-entry regression was not completed here.
Resolve the intended contract and test it with A01. Resume target-job context is
projected directly, while letter role/company fields use public-text filtering.
Current principles allow target context and warn that JD personal information can
travel, so this is an authorization-scope clarification. UI low-match wording
describes selected evidence while counts derive from the whole match. Correct the
wording or expose retained coverage during workflow acceptance. Individual JSON,
DOCX and PDF publication can leave partial results by accepted design. A new
all-or-nothing export contract would require an owner decision.

## Verification evidence

Tested application HEAD is af30936f7d78781ee4a0fa640cdfa4fc621e6a0f.
Exported git archive HEAD into $AUDIT_ROOT/tree, with no real private
data or .env. Used the baseline's Python audit hook, clean environment, disabled
third-party pytest plugins/analytics/hub access, separate temporary caches and
the project .venv. The hook blocks Python external network and original private
paths, with loopback permitted. Native converter subprocesses are local tools
outside the Python hook's socket enforcement. No external endpoint or private
provider operation was invoked by this audit.

The first restricted broad run was interrupted after a failure indicator and
converter-related delay. Its incomplete log establishes no pass count. A retry
with local sockets/conversion permitted uses the same exported source and seven
exclusions. The existing /tmp/opencode fixture prerequisite was created locally.
The completed permitted run returned exit 0 with **1,632 collected, 1,625
passed, seven deselected, zero failed/skipped and 11 existing XML truth-testing
warnings in 133.24 seconds**. Focused diagnostics overlap this application gate.
The exact invocation was

```sh
$AUDIT_ROOT/run tests -q -o faulthandler_timeout=60 \
  --deselect=tests/test_evidence.py::test_evidence_ids_are_deterministic \
  --deselect=tests/test_evidence.py::test_catalog_pydantic_round_trip \
  --deselect=tests/test_extractor.py::test_extraction_does_not_modify_source \
  --deselect=tests/test_extractor.py::test_numbering_resolution_from_numbering_xml \
  --deselect=tests/test_section_detector.py::test_master_resume_top_level_section_count \
  --deselect=tests/test_section_detector.py::test_unclassified_blocks_for_preamble \
  --deselect=tests/test_template.py::test_master_resume_untouched
```

The local log is $AUDIT_ROOT/permitted.log and the environment record
is environment.txt in that directory. The wrapper uses the exact clean-env
settings and sitecustomize audit hook in the
[baseline procedure](../../specs/features/baseline-and-master-validation/verification.md#reproducing-the-isolation),
with archive HEAD replacing the historical archive SHA and this run's temporary
paths. It runs .venv/bin/python -B -m pytest -p no:cacheprovider.

The environment contains pip 25.0.1, pytest 9.2.0, Pydantic 2.14.3, python-docx
1.2.0, lxml 6.1.3, Gradio 6.32.0, WeasyPrint 70.0 and LibreOffice 7.3.7.2
30(Build:2). The exported src/tests SHA-256 is
fc72d0c76613273d1b00789bff317570c16340eece2c9e409efa8afaab1f6f8a.
The digest iterates sorted src Python paths then sorted tests files, concatenating
each relative path, NUL, raw content and NUL. The tested application export comes
from the exact HEAD above. Audit documentation changes are outside this test scope.

The lead reran /tmp/resume_audit_core_reproductions.py. It confirmed the bundle
symlink escape, unsupported manifest version, unsupported catalog envelope version
and inconsistent paragraph coordinates. It uses one disposable synthetic project.
The lead also reran /tmp/workflow_audit_repro.py. It confirmed identical unreserved
allocations, chmod through a runs symlink, zero-page malformed PDF, concurrent
root interference and stale restoration. Its concurrency probe injects a stage
failure, so it demonstrates state isolation independently of provider success.
These are diagnostic scripts outside the repository, with conclusions and source
locations retained here. Future corrections need committed regression cases.

Python is 3.12.14. .venv/bin/python -m pip check passed with an unwritable pip
cache warning. git diff --check is part of final documentation verification.
No private-source tests, canonical regeneration, live provider compatibility,
real document factuality, browser usability or repeated application trial were
performed. Historical private evidence is cited as historical evidence only.

## Milestones and remaining sequence

| Milestone | Current assessment | Completion evidence still needed |
|---|---|---|
| M0 | Governance implemented, accepted and integrated. Runtime skill integration observation remains. | Reproducible verification and reviewed autonomous authority if adopted. |
| M1 | Extraction/matching/planning capability accepted. 2.1.1 correction has an owner-reported independent recommendation; explicit final acceptance and integration are pending. | Correct A01–A03, review findings and integrate authorized corrections. Historical privacy gets its own disposition. |
| M2 | Updated canonical DOCX and prior isolated extraction integrity partly accepted. Canonical processed regeneration pending. | Explicit regeneration authority, preserved historical generations, current source/pair/downstream identity and owner interpretation of completeness/qualifiers. |
| M3 | Compact export, cache, CLI/UI implemented and code accepted within 52f361c. | A04–A06, export validity, visual readability and cold/cached/failure-path owner workflow evaluation. |
| M4 | Grounded drafting and bounded repair implemented. | Authorized endpoint/data scope, representative claims/omissions/language evaluation for resume and letter and accepted reliability evidence. |
| M5 | Direction defined, pilot absent. | Agreed preparation-time/correction/usability targets, repeated voluntary actual applications, owner readiness decision. |

The following stable slices revise the existing roadmap sequence. All new slices
are proposals. Each needs a three-document package and authority before source
implementation. Detailed dependency navigation is in the feature index.

| Order | Feature | Prerequisites and measurable outcome |
|---|---|---|
| 0 | compact-scoring-correction integration | Explicit final owner acceptance, review observations/link attached where available, separate merge authorization, verified exact remote integration. |
| 1 | verification-reproducibility | Integrated correction. Portable fixture/runner, recorded environment, private exclusions and complete repeatable synthetic gate. |
| 2 | publication-boundary-hardening | 1. Correct A01 with full-entry confinement/failure-path checks and resolve CLI alias contract. |
| 3 | publication-integrity-validation | 2. Correct A02/A03 with supported-version and source-coordinate compatibility/rejection tests. |
| 4 | workflow-run-isolation | 1. Correct A04/A05 with atomic private allocation and concurrent root isolation. May proceed independently of 2/3 under explicit parallel authority. |
| 5 | review-status-disclosure | 1. Correct A06 and match-count wording in resume/letter success/failure screens. |
| 6 | export-validity-validation | 1. Correct A09 and verify converter failure/timeout/invalid-output behavior while preserving individual publication. |
| 7 | current-source-regeneration | 0, 2, 3 and explicit local private/canonical authority. Preserve generations, publish/reopen current pair and prove fresh downstream bindings. |
| 8 | compact-document-usability | 6, 7 and local data scope. Inspect final DOCX/PDF across representative sizes, overflow, ordering and legibility, record owner decisions. |
| 9 | workflow-cache-acceptance | 4, 5, 8. Cold/cached CLI/UI, stale/corrupt inputs, first-click downloads, names, permissions and partial-failure reporting pass owner scenarios. |
| 10 | generation-reliability-review | 3, 9. Synthetic repair/503 limits, low overlap, sanitized failures and source/citation rejection evidence traced to ACs. |
| 11a | resume-quality-evaluation | 7–10 and explicit endpoint/resume data/budget scope including supplemental skills. Human claim/omission/role and final-export review. |
| 11b | letter-quality-evaluation | 7–10 and separate letter scope. Human claim/language/signature/citation/export review. Independent of 11a's provider runs. |
| 12 | personal-use-pilot | Accepted 11a/11b, agreed evaluation targets. Repeated voluntary real use, correction/time/submission decisions recorded privately. |
| 13 | personal-readiness-closeout | 12. Repeat comprehensive audit, dispose residual findings and obtain explicit readiness decision against agreed targets. |

Historical privacy containment is a parallel owner-decision track. Every new
publication requires its own outgoing-history audit and resolution of material
publication findings under AGENTS.md. Current-contract documentation reconciliation accompanies each
relevant feature. Neither speculative tracking nor semantic infrastructure is
required by the evidence reviewed. An observed usability or factual defect can
produce a bounded correction package before the dependent evaluation resumes.

## Integration, authority and stopping point

Integrate only the reviewed af30936 line after separate authorization and renewed
remote-head verification. Keep the audit's unstaged records out of that exact
commit. Verify the resulting main contains the reviewed correction and record the
merge identity. The branch report identifies delivered cleanup candidates and
unsafe refs to preserve. Local main reconciliation, worktree pruning and local or
remote deletions require their own explicit authorization.

Owner decisions needed are merge authority for the correction, independent review
observation details/link for the record, audit finding disposition, the bounded
sequence/charter and checkpoint mode, historical privacy treatment, canonical
regeneration scope, private provider endpoint/data/budget scopes and measurable
pilot targets. The autonomous proposal defines objective software checkpoints,
material-change stops and final readiness criteria. Current approval rules remain
in effect. The audit completes with these reviewable documents and evidence,
while implementation of the proposed sequence awaits owner approval.

## Documentation review inventory

Branch feature/compact-scoring-correction, full baseline HEAD
af30936f7d78781ee4a0fa640cdfa4fc621e6a0f. Final scope has eight modified tracked
documents and three new text documents, with no deletions. The first seven paths
below overlap the preserved preceding reconciliation edits.

```text
docs/PROJECT_STATUS.md
specs/README.md
specs/engineering/open-decisions.md
specs/features/README.md
specs/features/compact-scoring-correction/spec.md
specs/features/compact-scoring-correction/validation.md
specs/roadmap.md
specs/engineering/verification-baseline.md
docs/audits/2026-12-12-branch-reconciliation.md (new)
docs/audits/2026-12-12-project-audit.md (new)
specs/engineering/autonomous-execution-proposal.md (new)
```

Review tracked contents using git diff HEAD and inspect the empty index using
git diff --cached. List new paths with git ls-files --others --exclude-standard.
Read each new document using git diff --no-index -- /dev/null followed by its
path. Exit 1 indicates the expected new-file difference. The final complete-scope
SHA-256 is supplied outside these files in the conversation handoff. All scope
is unstaged and uncommitted. Independent agents reviewed the branch facts,
principal integrity findings and autonomous proposal, and their identified
documentation corrections were applied.
