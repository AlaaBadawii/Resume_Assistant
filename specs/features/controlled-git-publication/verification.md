# Controlled Git publication skill

Current status ACCEPTED as updated at published a3c1d9a, 2026-12-10; see the dated acceptance evidence below. The 3f64be7 skill checkpoint and its original verification are historical. Review-before-commit supersedes its earlier clean-tree/exact-SHA-only procedure.

Original checkpoint status was IMPLEMENTED — AWAITING LOCAL REVIEW. The owner authorized creation
and validation of the repository skill and necessary SDD governance updates.
Final local review and publication authorization remain pending.

## Requirements and authorized plan

Create .agents/skills/push/SKILL.md and agents/openai.yaml in the official skill
format, with implicit invocation disabled. Separate local implementation approval
from exact-commit publication authorization. Require clean state, known branch
and destination, approved SDD records, full outgoing-history privacy/scope audits,
applicable verification evidence, normal single-ref publication, remote read-back
and a commit-pinned independent-review handoff. Support read-only preflight.

The approved task is limited to the skill, governance, and synthetic validation.
The pending planner correction retains its own approval gate. The new local
branch feature/controlled-push-skill starts at the published review checkpoint
b3cab8f. Original feature and main checkpoints are preserved.

The implementation plan uses a self-contained instruction skill, existing Git
commands and the supported openai.yaml invocation policy. No runtime helper,
application dependency or publication automation is introduced.

## Tasks and acceptance evidence

| Task | Required evidence | Outcome |
|---|---|---|
| Inspect governance | AGENTS, constitution, roadmap and current Git state | Completed before edits |
| Create skill | Name, description, invocation boundary and publication gates | Two requested skill files created |
| Reconcile governance | Local review, exact-commit authority, independent review and separate merge gate | AGENTS sections E and F updated |
| Validate metadata/discovery | Official validator, repository skill path and explicit-only configuration | Passed |
| Exercise workflow | Disposable synthetic repositories and local remote with success and rejection paths | See behavioral results below |
| Prepare local review | Complete inventory, local commit and inspection commands | Supplied in delivery report |

## Metadata and discovery validation

Ran the bundled skill-creator quick_validate.py with the project virtual
environment. Result was “Skill is valid!”.
Parsed both YAML blocks with the existing PyYAML installation. Confirmed
directory/frontmatter name push, required description, UI description length
25–64, default prompt containing $push, and boolean
policy.allow_implicit_invocation=false.
The files reside in the repository discovery path .agents/skills/push.

This validates metadata and placement. The current conversation's skill catalog
was established before creation. Actual client discovery on a subsequent skill
reload and implicit-invocation suppression depend on the Codex runtime honoring
the supported policy. No client reload was simulated.

## Review boundaries and limitations

The skill is agent guidance with a supported invocation-policy setting. It is
not a server-side branch permission or executable authorization engine. The
agent must evaluate owner invocation and evidence. Git ancestry and remote
read-back checks use real commands. Privacy audits combine context and local
checks, with no assertion that a pattern scan proves absence of secrets.

A successful preflight reports READY FOR PUBLICATION without pushing. Normal
publication reports PUBLISHED, BLOCKED or ALREADY PUBLISHED. This additional
preflight result keeps a passing read-only check distinct from publication.

The skill rejects divergent remote history and stops when required objects or
GitHub artifact access are unavailable. A normal push still depends on remote
branch protections to control deletion/protection races. Independent review and
owner acceptance remain separate gates after publication.

No GitHub push was attempted during skill creation or validation. Application
source, tests, dependencies and canonical data are outside this change. Existing
published privacy exposure and the planner scoring review remain unresolved in
their original feature record.

## Independent behavioral validation

An independent skill-creator forward-testing pass evaluated the instructions
against disposable repositories and bare remotes under /tmp/push-skill-forward.
All fixtures used synthetic identities, artifacts and sensitive markers.
The evaluator inspected actual Git states and applied the prose skill gates.
Temporary Python scripts captured fixture creation, observations and decisions.
They are evaluation aids, separate from the delivered skill.

| Scenario | Observed result |
|---|---|
| Explicit owner invocation and reviewed SHA | PUBLISHED through one normal explicit SHA refspec to a local bare remote |
| No explicit invocation | BLOCKED, no push |
| Missing reviewed commit/checkpoint | BLOCKED, no push |
| HEAD differs from reviewed SHA | BLOCKED, no push |
| Dirty working tree | BLOCKED for an untracked file, no push |
| Protected current branch | BLOCKED on main, no push |
| Unexpected push destination | BLOCKED when push URL differed from the documented destination |
| Sensitive intermediate commit, deleted from final tree | BLOCKED after finding a synthetic marker in one historical blob |
| Missing verification evidence | BLOCKED, required verification record absent |
| Divergent remote history | BLOCKED, remote feature tip was not an ancestor |
| Remote read-back | Exact reviewed feature SHA confirmed, protected main unchanged |
| Repeated explicit invocation | ALREADY PUBLISHED, no push, repository/remote bytes unchanged |
| Read-only preflight | READY FOR PUBLICATION, no push, repository/remote bytes unchanged |

The nine denial scenarios preserved remote refs. The successful synthetic commit
was 6bb4833d2b857d7b0ba3a06fceab3e4c15df5e09. Read-back used git ls-remote.
The successful push used push.followTags=false and --no-follow-tags with a
single SHA-to-feature refspec. The evaluator inspected outgoing commit metadata
and full blobs with rev-list and cat-file, checked SDD records, and ran the
fixture's documented local verification command. No hook bypass was used.

Raw local evidence is in fixtures.py, execute.py, observations.json,
results.json and success-audit.txt beneath the temporary test directory.
The scripts capture the independent agent's observed gate decisions. They do
not automatically enforce natural-language invocation or semantic SDD approval.
Runtime selection, actual GitHub artifact accessibility, network failure races
and server-side protections were not exercised with the local bare remotes.

The preflight Git commands now explicitly use GIT_OPTIONAL_LOCKS=0 to suppress
optional index refresh writes. Existing project dependency consistency and
Git integrity checks passed. Application regression suites were not repeated
because no application source, fixture or dependency changed.

A final read-only rerun with GIT_OPTIONAL_LOCKS=0 repeated status, ls-remote,
log and diff commands in the preflight fixture. SHA-256 snapshots of every
repository and remote file remained identical. The complete deliverable is
limited to six files, including the two requested skill files.

<a id="publication-review-and-owner-acceptance-2026-12-10"></a>

## Publication, review and owner acceptance — 2026-12-10

Current status: ACCEPTED for this governance deliverable as published at
[`a3c1d9a7a698e82fbadb8b8b125361ed51ecc454`](https://github.com/AlaaBadawii/Resume_Assistant/commit/a3c1d9a7a698e82fbadb8b8b125361ed51ecc454). The owner's explicit acceptance covers the vision-driven SDD
foundation, feature-spec skill, controlled publication skill and review-before-commit
workflow in their published state. It excludes inherited evidence-selection
remediation, its pending scoring correction, and other pending application work.
The [central acceptance record](../../../docs/PROJECT_STATUS.md#governance-acceptance-2026-12-10)
defines scope and evidence attribution. Separate merge authorization and verified
integration remain pending.

The owner reports the independent GitHub review result as **APPROVE WITH
NON-BLOCKING OBSERVATIONS**. No review permalink was supplied. Read-only GitHub
queries confirmed the commit is accessible and the remote governance branch tip
matches it. Remote main remains `213416eade621e9dbef2f9954c2a1974514a9a6d`;
local ancestry inspection confirms this governance commit is not integrated there.
The commit-comment endpoint returned no comments and a PR search by SHA returned
no matches; the review outcome is attributed to the owner, not independently
retrieved review text. Direct shell `git ls-remote` failed DNS resolution; the
connected GitHub tools supplied the remote evidence without changing local refs.

**Retained non-blocking observation:** synthetic Git exercises do not constitute
complete Codex runtime skill integration testing. The historical exercises used
real Git with disposable repositories and modeled invocation/privacy decisions.
They do not establish complete runtime discovery, invocation-policy enforcement,
agent execution or GitHub publication integration. Acceptance does not upgrade
those checks into runtime evidence or claim the observation is resolved.

Historical validation retains its original checkpoint, commands,
counts and limitations. No application regression, private-source read or live
provider request was performed for this documentation reconciliation. No project
staging, commit, push or merge was performed. These acceptance-record edits remain
unstaged and uncommitted for local owner review.
