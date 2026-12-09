"""Independent rank objectives and frozen pre-correction replay controls."""
import json
from functools import partial
from itertools import combinations, product
from pathlib import Path
from types import SimpleNamespace

import pytest

from resume_assistant import section_planner
from resume_assistant.compact_selection import best_combination
from resume_assistant.job_models import JobDescriptionAnalysis
from resume_assistant.matching_models import CandidateJobMatch
from resume_assistant.models import CandidateEvidenceCatalog
from resume_assistant.section_plan import ResumeSectionPlan, build_plan_budgets
from resume_assistant.section_planner import SectionPlanner, SectionPlannerError

FIXTURE = Path(__file__).parent / 'fixtures/planning/historical_priority_plans.json'


def historical_bundle():
    data = json.loads(FIXTURE.read_text())
    return (CandidateEvidenceCatalog.model_validate(data['catalog']),
            JobDescriptionAnalysis.model_validate(data['analysis']),
            CandidateJobMatch.model_validate_json(json.dumps(data['match'])),
            [ResumeSectionPlan.model_validate_json(json.dumps(p)) for p in data['plans']])


def test_frozen_historical_replay_and_finding_01():
    evidence, job, match, saved = historical_bundle()
    planner = SectionPlanner(saved[0].budgets)
    for plan in saved:
        assert planner.validate_result(plan, job, match, evidence) == plan
    assert [p.planning_metadata.planner_version for p in saved] == ['2.0.0', '2.1.0']
    corrected = planner.plan(job, match, evidence, compact=True)
    assert corrected.planning_metadata.planner_version == '2.1.1'
    assert corrected.selected_evidence_ids == [evidence.evidence_records[0].evidence_id]
    assert saved[1].selected_evidence_ids == [evidence.evidence_records[1].evidence_id]
    assert corrected.schema_version == '2.0.0'
    assert planner.validate_result(corrected, job, match, evidence) == corrected
    for source, target in [(saved[1], corrected), (corrected, saved[1])]:
        tampered = source.model_copy(update={'planning_metadata': target.planning_metadata})
        with pytest.raises(SectionPlannerError):
            planner.validate_result(tampered, job, match, evidence)


@pytest.mark.parametrize('bounded', [False, True])
def test_full_rank_tuple_oracle_for_all_four_entry_rank_vectors(monkeypatch, bounded):
    """Cover every rank-0..3 vector and cap, with independent set-based coverage."""
    if bounded:
        monkeypatch.setattr(section_planner, 'best_combination', partial(best_combination, exact_limit=0))
    groups = [{'Amber'}, {'Amber', 'Blue'}, {'Copper'}, {'Blue'}]
    primary = [True, False, True, False]
    entries = [SimpleNamespace(selected_evidence_ids=[str(i)], source_section_reference=(
        'independent-software-and-ai-projects' if primary[i] else 'additional-ai-and-multimodal-applications'))
        for i in range(4)]
    class Coverage:
        def mask(self, ids):
            return sum(1 << i for i in map(int, ids))
        def score(self, mask):
            terms = set().union(*(groups[i] for i in range(4) if mask & (1 << i)))
            return len(terms & {'Amber', 'Blue'}), 0, int('Copper' in terms)
    for ranks in product(range(4), repeat=4):
        for k in range(1, 5):
            def oracle(subset):
                terms = set().union(*(groups[i] for i in subset))
                return (len(terms & {'Amber', 'Blue'}), 0, int('Copper' in terms),
                        tuple(-r for r in sorted(ranks[i] for i in subset)),
                        sum(primary[i] for i in subset), tuple(-i for i in subset))
            pools = list(combinations(range(4), k))
            seed = tuple(range(k))
            chosen = section_planner._compact_projects(
                entries, seed, Coverage(), set(), lambda i: ranks[int(i)], [],
                build_plan_budgets(max_projects=k), version='2.1.1')
            if not bounded:
                assert oracle(chosen) == max(map(oracle, pools))
            assert oracle(chosen) >= oracle(seed)


@pytest.mark.parametrize('historical_policy', ['2.0.0', '2.1.0'])
def test_equal_budget_cache_separation_and_same_policy_reuse(tmp_path, historical_policy):
    from resume_assistant.pipeline import _find_prepared_run
    evidence, job, match, plans = historical_bundle()
    planner = SectionPlanner(plans[0].budgets)
    run = tmp_path / 'runs' / 'synthetic'
    run.mkdir(parents=True)
    jd = '\n'.join(quote for _, quote in job.quoted_items()) + '\n'
    (run / 'job_description.txt').write_text(jd)
    (run / 'job_analysis.json').write_text(job.model_dump_json())
    (run / 'job_match.json').write_text(match.model_dump_json())
    old = next(p for p in plans if p.planning_metadata.planner_version == historical_policy)
    (run / 'section_plan.json').write_text(old.model_dump_json())
    args = (run.parent, jd, old.budgets, evidence, None, None)
    assert _find_prepared_run(*args, policy=historical_policy) is not None
    assert _find_prepared_run(*args, policy='2.1.1') is None
    corrected = planner.plan(job, match, evidence, compact=True)
    (run / 'section_plan.json').write_text(corrected.model_dump_json())
    assert _find_prepared_run(*args, policy='2.1.1') is not None
    assert _find_prepared_run(*args, policy=historical_policy) is None
