# role-specific-selection · D08

LOCAL TECHNICALLY VERIFIED (non-breaking projection/prompt improvements); Planner Policy `2.2.0` **PROPOSED — AWAITING OWNER APPROVAL**.
[Requirements](requirements.md) · [Validation](validation.md)

## Controlled 4-Role Diagnostic Findings

Evaluated four synthetic role families (`AI Engineer — RAG and AI Agents`, `Python Backend Engineer`, `Software and AI Engineer`, `Digital Transformation and AI Automation`) against a fixed multi-project, multi-certification synthetic Master Resume under both `default` (`2.0.0`) and `compact-1page` (`2.1.1`) budgets (`max_projects=2, max_certifications=2`):

1. **Planner tie-breaking collapse (`2.0.0` and `2.1.1`)**:
   - In `2.0.0`, `_entry_rank_key` uses `min(priority_for(ev_id))`, which assigns `relevance=0` to every entry matching ≥1 required skill (e.g., `Python`), ignoring how many role-specific required/preferred skills each entry matches and falling back to document order (`entry_index`).
   - In `2.1.1`, `_compact_projects` initializes `fixed_masks` with `technical-skills`. Because `Technical Profile` / `Technical Skills Database` typically lists all candidate skills, `fixed_masks['technical-skills']` saturates `coverage.score(mask)` before projects are scored, collapsing compact project selection back to `min(priority)` and document order (`3.1`, `3.2` for every role — missing `3.3 Automated Content & Workflow Agent` and `4.3 Digital Workflow Automation` on the Automation role!).
2. **Missing per-entry role relevance at projection**:
   - Previously, `ordered_sections[].entries[]` omitted which `prioritized_skills` matched each entry, forcing the generator to infer entry priority from raw prose alone.

## Implemented Within Existing Contracts (Mission 02 Stage 3)

1. `[done]` Added deterministic per-entry `matched_skills` annotations in `resume_generator.py::_project_llm_input`, derived solely from already-projected `plan.prioritized_skills` and each entry's safe `selected_evidence_ids` (ordered `required` → `preferred` → `other`). Zero schema, planner-version, or privacy changes.
2. `[done]` Strengthened `RESUME_GENERATION_INSTRUCTIONS` (`prompts.py`, version `1.6.2` preserved) to use `matched_skills` for bullet depth, summary focus, and anti-repetition across projects, experience, and certifications.
3. `[done]` Verified with 4-role synthetic regression test in `tests/test_resume_generation.py`.

## Proposed Future Planner Policy `2.2.0` (Awaiting Owner Approval — Not Implemented)

Because adding a new `planner_version` literal (`'2.2.0'`) changes the `PlanningMetadata` schema (`Literal['2.0.0', '2.1.0', '2.1.1']`) and alters deterministic plan selection outputs, it is **NOT** implemented under Mission 02's bounded authority. Proposed design for owner decision:
- Preserve `2.0.0`, `2.1.0`, and `2.1.1` historical replay intact.
- Add `planner_version='2.2.0'` that scores candidate projects and certifications by **entry-own requirement coverage** (distinct required/preferred skills matched within the entry itself, independent of `technical-skills` catalog saturation), breaking ties by weighted tier count and then source order.
- Optionally add bounded per-entry evidence pruning (prioritizing matched/metric/contribution records over redundant background lines) to reduce oversized plans (such as the 449-record B1 plan) while retaining entry identity and provenance.
