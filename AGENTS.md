# AGENTS.md — Resume_Assistant Engineering Instructions

This is the permanent instruction document for every coding agent working on
this repository (OpenCode, Google Antigravity, and any other agent or
framework). Read it before starting any mission. Keep it updated only through
explicit, reviewed changes.

---

## A. Mandatory Project Onboarding

Before starting any mission, every agent must:

1. Read `AGENTS.md` (this file).
2. Read [specs/README.md](specs/README.md) and follow its targeted onboarding.
   Read the cited decision-ledger sections when approval evidence is needed.
3. Inspect the actual project structure.
4. Inspect the current Git status.
5. Inspect the existing implementation relevant to the assigned task.
6. Understand completed work, unresolved issues, and the current stopping
   point.

Never assume that a previous agent's report accurately describes the current
implementation. Engineering reports are claims, not facts — verify against
source code. The progress file (`docs/PROJECT_STATUS.md`) is a navigation
aid, not a substitute for inspecting source code.

Read the [roadmap](specs/roadmap.md) for the current stopping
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

Use the [feature lifecycle](specs/engineering/lifecycle.md) for current states
and transition authority. Preserve original status words in historical records.
Only the owner grants implementation approval, authority to commit and publish reviewed changes,
final acceptance and merge authorization.

Only an explicit human approval can change a mission to `APPROVED`.

### Feature specifications and acceptance

Use stable IDs under `specs/features/<feature-id>/`. Every new feature has
requirements.md for behavior, spec.md for approach and ordered tasks, and
validation.md for planned checks and actual evidence. Use [templates](specs/templates/).
Keep legacy records and approval scope intact. Link detailed historical files.

Before selecting work, read the constitution, roadmap and feature index. Inspect
the next incomplete dependency-ready milestone and its relevant implementation.
Decompose oversized work into independently testable, reviewable features. Record
their parent, dependencies, order and status in the feature index. Select one
actionable feature and prepare its complete package. Resolve material ambiguities
and stop for owner approval. A roadmap entry or feature proposal grants no
implementation authority. Finish applicable review/integration gates before
starting another feature. For an owner-named feature, check dependencies and
document the sequence override.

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
10. Stop at `IMPLEMENTED — AWAITING LOCAL REVIEW` with all feature changes
    unstaged and uncommitted. Supply branch, full baseline HEAD, changed paths
    (including new/deleted files), pre-existing owner changes, tested inputs,
    validation evidence and a final review fingerprint for the exact feature scope.
    Record the final digest outside the files it covers (e.g. in the handoff).
    Review tracked changes with `git diff HEAD`, inspect the index with
    `git diff --cached`, and list new paths with
    `git ls-files --others --exclude-standard`. Inspect each new text file with
    `git diff --no-index -- /dev/null <file>` (exit 1 means differences);
    inspect new binary contents locally with an appropriate viewer.
11. Address owner-requested corrections, validate the revised source state and
    return the updated unstaged diff and fingerprint for renewed review.
12. Only the owner explicitly invoking the [push skill](.agents/skills/push/SKILL.md)
    authorizes staging, committing and publishing the reviewed delta. Standard
    invocation is `$push`. The skill also supports read-only preflight and
    explicit publication of an already-reviewed existing SHA.
13. Published features enter `PUBLISHED — AWAITING INDEPENDENT REVIEW`. Obtain independent
    GitHub review of the published changes, supply commit-pinned review links,
    and obtain explicit final owner acceptance before marking `APPROVED`.
14. Obtain separate explicit owner authorization before merging into main.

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
- Implementation agents may create dedicated feature branches, prepare specifications,
  implement approved requirements, validate, update records and address corrections.
  Keep the specification, tasks and verification under specs/features/. Inventory
  owner changes before work. Preserve them and disclose any overlap.
- Implementation agents must never stage, commit, push, automatically invoke the
  push skill or merge. Only the explicitly invoked push skill stages and commits
  reviewed feature files. Preserve existing checkpoints and earlier approvals.

### Publication and independent review

The [push skill](.agents/skills/push/SKILL.md) governs publication. Its read-only
preflight does not authorize a push. Require complete outgoing-history privacy,
secret, scope and verification audits before every push. Inspect intermediate
commits, metadata, filenames and full newly outgoing blob contents against the
verified remote baseline. Resolve material findings before publication. Reuse
valid verification evidence bound to the reviewed commit or an explicitly
verified equivalent source tree.

After verifying the staged and committed contents match the reviewed working-tree scope, publish only the verified feature commit to its authorized branch. Verify remote
read-back and supply commit-pinned GitHub links for review. Independent review
precedes final owner acceptance. Merge authorization is separate. Preserve local
checkpoints and historical approvals. Current workflow rules supersede earlier
routine push permissions while leaving historical publication records intact.
