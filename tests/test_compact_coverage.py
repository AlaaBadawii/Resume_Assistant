"""Independent selection controls using generic source groups and job requirements."""
import pytest

from resume_assistant.section_plan import build_plan_budgets
from resume_assistant.section_planner import SectionPlanner
from tests.test_planning_acceptance import PROJECTS, EvidenceType, analysis, catalog, match_for, record


def project_catalog(texts, extra=()):
    records = list(extra)
    for index, text in enumerate(texts, 1):
        item = record(str(index), f'1.{index} Project {index}: {text}', EvidenceType.PROJECT, PROJECTS, index)
        item.formatting = {'style': 'Heading 2'}
        records.append(item)
    return catalog(records)


def selections(texts, required, limit, *, compact=True, preferred=(), extra=(), sections=10):
    evidence = project_catalog(texts, extra)
    job = analysis(required=required, preferred=preferred)
    match = match_for(job, evidence)
    budgets = build_plan_budgets(preset='compact-1page', max_projects=limit)
    budgets.max_output_sections = sections
    plan = SectionPlanner(budgets).plan(job, match, evidence, compact=compact)
    section = next((s for s in plan.ordered_sections if s.section_id == 'projects'), None)
    selected = set(section.selected_evidence_ids if section else ())
    return [i for i, r in enumerate(evidence.evidence_records[len(extra):]) if r.evidence_id in selected], plan


@pytest.mark.parametrize('texts,required,limit,winner', [
    (['Alpha', 'Alpha Beta', 'Gamma'], ['Alpha', 'Beta', 'Gamma'], 2, [1, 2]),
    (['Alpha', 'Beta'], ['Alpha', 'Beta'], 1, [0]),
    (['Alpha', 'Beta'], ['Alpha and Beta'], 2, [0, 1]),
    (['Alpha', 'Beta'], ['Alpha', 'Beta'], 0, []),
])
def test_project_combinations(texts, required, limit, winner):
    assert selections(texts, required, limit)[0] == winner
