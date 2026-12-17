# Continue autonomous-personal-readiness-1

Start with [AGENTS.md](../../AGENTS.md) and [targeted onboarding](../README.md).
The [vision](../constitution/vision.md) is credible, relevant applications
grounded in the owner's record. The owner checks facts and layout and alone
decides submission. [Architecture](../constitution/architecture.md) and
[stack](../constitution/tech-stack.md) describe Python 3.12, Pydantic,
python-docx, local Writer, private filesystem storage, CLI and Gradio.
Follow source capture → managed snapshot/catalog → job analysis → matching →
section plan → cited resume or letter → DOCX/PDF. Verify code and tests
before relying on prior reports.

## Resume here

The [ledger](../../docs/PROJECT_STATUS.md) records Phase A integration
and B1 acceptance. [B2 and B3](../features/README.md) remain blocked.
See [D01–D10](phase-b-findings.md) and [open decisions](open-decisions.md).
The [roadmap](../roadmap.md) owns order. Requirements own behavior, specs
own tasks, validation owns evidence and the [lifecycle](lifecycle.md) owns gates.

1. Finish owner review and controlled integration of this documentation.
   Inspect the current tree, branch, full HEAD, index, new paths and owner
   changes. Recheck the relevant callers and tests against the integrated tree.
2. Next proposed engineering assignment is [D01](../features/letter-export-isolation/spec.md).
   Obtain explicit owner approval of requirements, path behavior, approach
   and tasks. On a dedicated branch reproduce repeated and failed conversions
   synthetically, isolate attempts, verify unchanged prior exports and disclose
   partial outcomes. Stop for renewed approval on material contract changes.
3. After D01 review and integration, seek separate [D02](../features/course-title-integrity/spec.md)
   approval. Resolve safe omission versus local restoration. Complete its
   verification and review gates. Seek new authority for affected private
   retests. Record B2 layout decisions before formal B3 workflow acceptance.
4. B4a and B4b require accepted B1–B3, A5 and separate document grants.
   Check every material claim, role fit, omissions, citations, language and
   final layout. B5 requires both accepted tracks and confirmed pilot targets
   for three applications over at least two sessions. B6 requires current
   evidence, no blockers and a dated owner decision. Use the linked packages
   in the feature index. No later phase is authorized here.

## Verification and stop conditions

From the repository root, inspect first. For approved engineering work use
the [verification baseline](verification-baseline.md) with reviewed synthetic
inputs and private temporary storage. Package validation files give focused tests.

```sh
git status --short --branch
git rev-parse HEAD
.venv/bin/python -m pip check
.venv/bin/python -I -B tools/synthetic.py --focused
.venv/bin/python -I -B tools/synthetic.py
git diff --check
```

Use the [operator guide](../../README.md) for CLI and UI commands only
within an approved data and network scope.

Stop dependent work on failed criteria, unapproved changes or missing
permissions. Keep real sources, jobs, identifiers, generated files, private
hashes, logs and secrets outside Git. No provider use or private rerun follows
from prior grants. Follow [outbound boundaries](../constitution/principles.md)
and the [authorization sheet](../features/phase-a-readiness-review/phase-b.md).

Leave implementation unstaged at IMPLEMENTED — AWAITING LOCAL REVIEW.
Report the baseline, exact paths and modes, prior owner changes, tested inputs,
results, deviations, full tracked and new-file diffs and an external review
digest. Only the owner's explicit [push skill](../../.agents/skills/push/SKILL.md)
invocation can authorize staging, committing and publishing reviewed bytes.
An agent without that capability must hand off here. Publication requires
outgoing-history privacy checks, remote read-back and commit-pinned independent
review. Final owner acceptance and merge authorization are separate decisions.
