# Feature lifecycle and authority

| State | Entry condition and next authorized action |
|---|---|
| PLANNED | Agent records an in-scope outcome, parent and dependencies. |
| SPECIFICATION IN PROGRESS | Agent inspects relevant code and decomposes scope. |
| AWAITING SPECIFICATION APPROVAL | Three primary documents have requirements, approach/tasks and planned validation. Owner decides material questions and approval. |
| APPROVED FOR IMPLEMENTATION | Owner explicitly approves requirements, approach and tasks. Implementation assignment may proceed. |
| IN IMPLEMENTATION | Agent executes the approved scope and records progress. |
| IMPLEMENTED — AWAITING LOCAL REVIEW | Required checks completed with evidence. Agent leaves feature changes unstaged and uncommitted. Supply branch, baseline, feature and owner inventories, tested-state evidence, review fingerprint and complete diff commands including new files. |
| CHANGES REQUESTED | Owner or independent review identifies corrections. Routine authorized corrections proceed locally. Material contract changes need owner approval first. |
| READY FOR PUBLICATION | Owner reviewed the identified working-tree contents. Explicit `$push` authorizes scoped staging, commit and publication. Historical reviewed SHAs and retries use `$push <sha>`. |
| PUBLISHED — AWAITING INDEPENDENT REVIEW | Push skill confirms remote and artifact access. Independent reviewer evaluates pinned changes. |
| AWAITING FINAL ACCEPTANCE | Independent results recorded, material findings resolved. Owner decides acceptance. |
| ACCEPTED | Explicit final owner acceptance recorded for exact scope. Separate merge authorization still required. |
| INTEGRATED | Authorized merge and remote integration verified. Next dependency-ready feature can be proposed. |
| BLOCKED | Specific prerequisite or external decision prevents useful authorized progress. Record reason and resumption condition. |

Agents update progress and evidence. Only the owner grants specification/
implementation approval, authority to commit and publish reviewed contents, final acceptance
and merge authorization. Independent review is evidence for the owner decision.

Historical NOT STARTED maps to PLANNED. Historical IN PROGRESS needs stage-specific
interpretation. Historical APPROVED remains an acceptance decision for its cited
scope, without implying integration. Historical IMPLEMENTED — AWAITING REVIEW
requires inspecting whether publication/local review actually occurred. Keep
original language in historical records and use current index states for navigation.

Every new feature has requirements.md, spec.md and validation.md. Legacy files
stay valid within their approved scope and are linked rather than retroactively
rewritten as pre-implementation specifications. Additional files need a purpose.
