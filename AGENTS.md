# AGENTS.md — Resume_Assistant Engineering Instructions

This is the permanent instruction document for every coding agent working on
this repository (OpenCode, Google Antigravity, and any other agent or
framework). Read it before starting any mission. Keep it updated only through
explicit, reviewed changes.

---

## A. Mandatory Project Onboarding

Before starting any mission, every agent must:

1. Read `AGENTS.md` (this file).
2. Read `docs/PROJECT_STATUS.md`.
3. Inspect the actual project structure.
4. Inspect the current Git status.
5. Inspect the existing implementation relevant to the assigned task.
6. Understand completed work, unresolved issues, and the current stopping
   point.

Never assume that a previous agent's report accurately describes the current
implementation. Engineering reports are claims, not facts — verify against
source code. The progress file (`docs/PROJECT_STATUS.md`) is a navigation
aid, not a substitute for inspecting source code.

Read the [roadmap](specs/constitution/roadmap.md) for the current stopping
point and the applicable feature specification before starting feature work.

### Document authority and conflicting evidence

The product owner decides scope, architecture, technology, changes to contracts,
and acceptance. Agents inspect, propose, implement authorized work, and report
evidence and deviations. Apply each source to the question it answers:

- This file governs repository work. The constitution records the
  [mission](specs/constitution/mission.md), [engineering principles](specs/constitution/principles.md),
  [technology choices](specs/constitution/tech-stack.md), and roadmap.
- An owner-approved feature specification defines the work authorized for that
  feature. A roadmap entry expresses direction. Existing subsystem guides
  retain their contracts until deliberately migrated into approved specs.
- [PROJECT_STATUS.md](docs/PROJECT_STATUS.md) is the historical decision and
  approval ledger. Use the dated decision for the exact deliverable in question.
  Source and tests establish implemented behavior. A test run establishes only
  what was exercised. The README describes operator workflows.

When sources disagree, identify the affected requirement, cite both sources,
and distinguish current behavior from the last explicit owner decision.
Preserve the historical record. Refer unresolved scope, contract, or approval
conflicts to the owner before proceeding with the affected work.

---

## B. Development Environment

- **Python 3.12** (`requires-python = ">=3.12"`; verified with 3.12.14).
- **Always use the project `.venv`.** Never install project dependencies into
  system Python.
- Run tests through `.venv/bin/python -m pytest`.
- Run dependency checks through `.venv/bin/python -m pip check`.
- Respect `pyproject.toml` for dependencies and tool configuration.
- Do not introduce unnecessary dependencies.

---

## C. Privacy and Security

The following must **never** be committed:

- `data/private/` (Master Resume, processed candidate evidence JSON, any
  private application records).
- `.env` and other environment files containing secrets.
- `.venv/`, `venv/`, and other virtual environments.
- Generated personal resumes and generated candidate evidence JSON.
- Credentials and API keys.

Never print or expose secret values (including `.env` contents or API keys).

Do not send personal resume information to external services unless
explicitly authorized for the assigned mission.
For private live-provider use, that authorization must cover the endpoint
and permitted data scope. Check the document-specific outbound boundaries in
the [principles](specs/constitution/principles.md) before any such run.

---

## D. Engineering Standards

- Prefer deterministic Python implementations over unnecessary LLM calls.
- Use Pydantic for structured application data where appropriate.
- Write meaningful tests.
- Test failure paths, not just successful execution.
- Preserve source provenance when processing candidate information
  (source filename, SHA-256, and source location on every evidence record).
- Avoid unnecessary agent frameworks, RAG, vector databases, and
  abstractions.
- Keep modules focused and maintainable.
- Preserve existing behavior unless a change is explicitly required.

---

## E. Mission Management

Every coding task must have a defined scope and acceptance criteria.

Agents must:

- Work only within the assigned scope.
- Avoid implementing unrelated future features.
- Preserve existing work (never reset, clean, overwrite, or discard existing
  modifications).
- Run relevant regression tests.
- Document known limitations.
- Update `docs/PROJECT_STATUS.md` after completing assigned work within the
  authorized file scope. If the owner restricts edits to other files, report
  the handoff and stopping point in the authorized deliverable.

Never mark a mission as human-approved merely because implementation and
tests passed.

Use these statuses:

- `NOT STARTED`
- `IN PROGRESS`
- `IMPLEMENTED — AWAITING REVIEW`
- `APPROVED`
- `BLOCKED`

Only an explicit human approval can change a mission to `APPROVED`.

### Feature specifications and acceptance

Use `specs/features/<feature-id>/` for feature work. Retain an existing mission
or phase identifier where applicable. A single short Markdown file may hold
requirements, criteria, plan, tasks, and evidence. Split it only when the
feature needs it. Keep trivial changes proportionate.

1. Inspect the existing implementation, callers, tests, and inherited contracts.
2. Define requirements, scope, and exclusions.
3. Set measurable acceptance criteria, including relevant failure paths.
4. Propose the implementation plan.
5. Break the plan into verifiable tasks.
6. Obtain one explicit owner approval covering requirements, scope, plan, and tasks.
7. Implement the approved scope. Routine tasks within it use that approval.
8. Run relevant verification within the authorized data and network boundaries.
9. Present evidence against each criterion, with commands, results, limitations,
   and deviations. Distinguish software checks from judgments of output quality.
10. Record `IMPLEMENTED — AWAITING REVIEW`, publish the verified feature branch,
    and obtain independent review of the published changes before final owner
    acceptance. Provide commit-pinned GitHub links to the reviewed changes and
    verification record. Obtain explicit owner acceptance before changing the
    feature to `APPROVED`.
11. Obtain explicit owner authorization before merging into main.

Seek renewed approval before a material change to scope, architecture,
dependencies, schemas or migrations, security or privacy boundaries, or an
existing engineering contract. Identify the change and its impact so the
owner can decide it without reopening routine tasks.

---

## F. Git Discipline

- Inspect changes before committing (`git status`, `git diff --cached`,
  `git diff --cached --name-only`).
- Merging into main, force-pushing, rewriting history, and deleting branches each require explicit owner authorization. Obtain owner acceptance before merging.
- Never commit `.env`, private data, or generated candidate documents.
- Never run destructive Git commands without explicit authorization.
- For every feature, use a dedicated branch and retain the specification, plan, tasks, and verification record under specs/features/. Checkpoint existing authorized documentation separately from implementation.
- Make meaningful commits and push the authorized feature branch to origin. Branch creation, commits, and feature-branch pushes are routine within approved scope. Stop for owner review before integration.


### Publication and independent review

Before every push, audit the complete outgoing history for privacy, secrets and
scope. Inspect every newly outgoing commit, its metadata, file paths and full
new blob contents, including intermediate revisions. Compare against the verified
remote baseline and preserve the audit evidence. Resolve findings before pushing.
A final working-tree scan alone does not establish safe publication.

Publish the verified feature branch and verify its remote commit ID. Provide
GitHub links pinned to that exact commit for the implementation, changed files
and verification evidence. Independent review must examine the published changes
before final owner acceptance. Record review findings and pending decisions
explicitly. A successful test run or push does not confer final acceptance.
Merging requires explicit owner authorization after the review and acceptance
gates. Preserve local checkpoints when preparing alternate publication ancestry.
