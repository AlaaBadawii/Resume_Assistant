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
    budgets = budgets.model_copy(update={'max_output_sections': sections})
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


def test_randomized_project_pools_against_exhaustive_set_oracle():
    from itertools import combinations
    from random import Random

    required = ['Amber', 'Blue', 'Copper', 'Denim']
    preferred = ['Emerald', 'Flax']
    for seed in range(32):
        rng = Random(seed)
        groups = [{name for name in required + preferred if rng.random() < .35} for _ in range(7)]
        k = 1 + seed % 4

        ranks = [3] * len(groups)
        for tier, terms in enumerate((required, preferred)):
            for term in terms:
                first = next((i for i, group in enumerate(groups) if term in group), None)
                if first is not None:
                    ranks[first] = min(ranks[first], tier)

        def oracle(subset):
            represented = set.union(*(groups[i] for i in subset))
            return (len(represented.intersection(required)), len(represented.intersection(preferred)),
                    tuple(-rank for rank in sorted(ranks[i] for i in subset)),
                    tuple(-i for i in subset))
        best = max(combinations(range(len(groups)), k), key=oracle)
        texts = [' '.join(sorted(items)) for items in groups]
        assert selections(texts, required, k, preferred=preferred)[0] == list(best)


def test_other_sections_and_final_cap_change_the_optimum():
    fixed = [record('fixed', 'Alpha', order=0)]
    args = (['Alpha', 'Beta'], ['Alpha', 'Beta'], 1)
    assert selections(*args, extra=fixed)[0] == [1]
    chosen, plan = selections(*args, extra=fixed, sections=1)
    # The fixed skill section owns the original Alpha citation and wins the section tie.
    assert chosen == []
    assert plan.selected_evidence_ids == [fixed[0].evidence_id]
    assert any(r.reason == 'output_section_budget_exhausted' for r in plan.excluded_evidence)


def test_partial_required_priority_and_no_partial_preferred_tier():
    texts = ['Cobalt', 'Amber', 'Flax']
    assert selections(texts, ['Amber and Copper'], 1, preferred=['Cobalt'])[0] == [1]
    assert selections(texts, ['Amber and Copper', 'Flax'], 1, preferred=['Cobalt'])[0] == [2]
    # Partial preferred coverage adds no coverage tier, but its citation has priority 1.
    assert selections(texts, [], 1, preferred=['Amber and Copper'])[0] == [1]


def test_duplicate_contexts_keep_one_vote_and_distinct_review_rows():
    from resume_assistant.compact_selection import review_rows

    evidence = project_catalog(['Blue', 'Amber'])
    job = analysis(required=['Blue', 'Amber'])
    duplicate = job.required_skills[1].model_copy(update={'classification_context': 'Another context: required_skills: Amber.'})
    job.required_skills.append(duplicate)
    match = match_for(job, evidence)
    plan = SectionPlanner(build_plan_budgets(max_projects=1)).plan(job, match, evidence, compact=True)
    rows = review_rows(plan, match, evidence)
    assert [row['selected_count'] for row in rows] == [1, 0, 0]
    assert [row['requirement_index'] for row in rows] == [0, 1, 2]


@pytest.mark.parametrize('compact', [False, True])
def test_review_cli_validates_and_only_emits_local_record_ordinals(tmp_path, monkeypatch, capsys, compact):
    import json
    import socket
    from resume_assistant import cli
    from tests.test_planning_acceptance import write_bundle

    # Neither an unmapped first hit, a heading, a contact field, nor a false token is an alternative.
    records = [record('preamble', 'Amber', section=None, order=0),
               record('heading', 'Amber'), record('contact', 'Email: Amber@example.invalid'),
               record('boundary', 'AmberScript')]
    records[1].formatting = {'style': 'Heading 1'}
    evidence = project_catalog(['Filler', 'Amber'], records)
    job = analysis(required=['Amber', 'Copper'])
    paths = write_bundle(tmp_path, evidence, job)
    monkeypatch.setattr(cli, 'PROJECT_ROOT', tmp_path)
    monkeypatch.setattr(socket, 'socket', lambda *a, **kw: pytest.fail('network access'))
    _, plan = cli.run_plan_sections(paths['analysis'], paths['match'], paths['candidate'], paths['output'],
                                    preset='compact-1page' if compact else None, max_projects=1)
    argv = ['review-coverage', '--analysis', str(paths['analysis']), '--match', str(paths['match']),
            '--plan', str(paths['output']), '--candidate-evidence', str(paths['candidate'])]
    def state():
        return {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in tmp_path.rglob('*') if p.is_file()}
    before = state()
    assert cli.main(argv) == 0
    result = capsys.readouterr().out
    assert 'Amber' not in result and 'example.invalid' not in result
    rows = json.loads(result)['rows']
    assert rows[0]['eligible_count'] == 1
    assert rows[0]['selected_records'] == ([6] if compact else [])
    assert rows[0]['original'] == [{'record': 1, 'outcome': 'unclassified_section_no_output_mapping'}]
    assert rows[1]['selected_count'] == rows[1]['eligible_count'] == 0
    assert before == state()
    payload = json.loads(plan.model_dump_json())
    payload['planning_metadata']['planner_version'] = '9.0'
    paths['output'].write_text(json.dumps(payload))
    assert cli.main(argv) == 2


def test_language_review_requires_colocated_level():
    from resume_assistant.compact_selection import review_rows
    from resume_assistant.job_models import JobDescriptionAnalysis

    job = analysis().model_dump()
    job['languages'] = [dict(language='French', level='Fluent', quotation='Fluent French')]
    job = JobDescriptionAnalysis.model_validate(job)
    evidence = project_catalog(['French', 'Fluent', 'Fluent French'])
    match = match_for(job, evidence)
    plan = SectionPlanner(build_plan_budgets(max_projects=3)).plan(job, match, evidence, compact=True)
    assert [r['selected_records'] for r in review_rows(plan, match, evidence)] == [[3], [3]]


def test_hash_seed_stability_for_tied_groups():
    import os
    import subprocess
    import sys

    program = """
from tests.test_compact_coverage import *
from resume_assistant.compact_selection import review_rows
e = project_catalog(['Amber','Blue','Amber','Blue'])
j = analysis(required=['Amber','Blue'])
m = match_for(j,e)
p = SectionPlanner(build_plan_budgets(max_projects=2)).plan(j,m,e,compact=True)
print(p.model_dump_json(),review_rows(p,m,e))
"""
    outputs = [subprocess.check_output([sys.executable, '-c', program], env=dict(os.environ, PYTHONHASHSEED=seed))
               for seed in ('11', '37')]
    assert outputs[0] == outputs[1]


def test_review_explains_bounded_omission_and_exact_compound_optimum(monkeypatch):
    from functools import partial
    from resume_assistant import section_planner
    from resume_assistant.compact_selection import best_combination, review_rows

    evidence = project_catalog(['Filler', 'Filler', 'Filler', 'Amber', 'Blue', 'Copper', 'Filler'])
    job = analysis(required=['Amber and Blue and Copper'])
    planner = SectionPlanner(build_plan_budgets(max_projects=3))
    # First citations in unmapped records remove any legacy-seed advantage.
    preamble = [record('preamble', 'Amber Blue Copper', section=None, order=0)]
    evidence = catalog(preamble + evidence.evidence_records)
    match = match_for(job, evidence)
    exact = planner.plan(job, match, evidence, compact=True)
    assert [r['selected_count'] for r in review_rows(exact, match, evidence)] == [1, 1, 1]
    monkeypatch.setattr(section_planner, 'best_combination', partial(best_combination, exact_limit=0))
    approximate = planner.plan(job, match, evidence, compact=True)
    rows = review_rows(approximate, match, evidence)
    assert [r['selected_count'] for r in rows] == [0, 0, 0]
    assert all(r['exclusion_reasons'] == ['content_budget_exhausted'] for r in rows)


def test_replay_rejects_policy_substitution():
    from resume_assistant.section_planner import SectionPlannerError

    evidence = project_catalog(['Alpha', 'Alpha Beta'])
    job = analysis(required=['Alpha', 'Beta'])
    match = match_for(job, evidence)
    planner = SectionPlanner(build_plan_budgets(max_projects=1))
    old = planner.plan(job, match, evidence)
    new = planner.plan(job, match, evidence, compact=True)
    assert old.selected_evidence_ids != new.selected_evidence_ids
    for plan in (old, new):
        assert planner.validate_result(plan, job, match, evidence) == plan
    replaced = old.model_copy(update={'planning_metadata': new.planning_metadata})
    with pytest.raises(SectionPlannerError):
        planner.validate_result(replaced, job, match, evidence)


@pytest.mark.parametrize('n,k', [(10, 3), (40, 3), (41, 3), (85, 3)])
def test_search_benchmark_against_independent_oracle(n, k, monkeypatch):
    """Print repeatable end-to-end timings and gaps without a machine-specific speed gate."""
    from functools import partial
    from itertools import combinations
    from random import Random
    from time import perf_counter
    from resume_assistant import section_planner
    from resume_assistant.compact_selection import best_combination

    rng = Random(n)
    terms = [f'Skill{i}' for i in range(12)]
    groups = [{term for term in terms if rng.random() < .22} for _ in range(n)]
    def score(indices):
        return len(set.union(*(groups[i] for i in indices)))
    optimum = max(score(indices) for indices in combinations(range(n), k))
    texts = [' '.join(sorted(group)) for group in groups]
    legacy, _ = selections(texts, terms, k, compact=False)
    for mode, cutoff in [('production', 10_000), ('bounded', 0)]:
        monkeypatch.setattr(section_planner, 'best_combination', partial(best_combination, exact_limit=cutoff))
        start = perf_counter()
        chosen, _ = selections(texts, terms, k)
        elapsed = perf_counter() - start
        assert score(legacy) <= score(chosen) <= optimum
        if n <= 40 and mode == 'production':
            assert score(chosen) == optimum
        print(f'n={n} k={k} mode={mode} seconds={elapsed:.4f} legacy={score(legacy)} '
              f'optimum={optimum} achieved={score(chosen)} gap={optimum-score(chosen)}')


def test_later_secondary_entry_keeps_all_members_together():
    secondary = 'additional-ai-and-multimodal-applications'
    evidence = project_catalog(['Background'])
    title = record('title', '2.1 Learning project', EvidenceType.PROJECT, secondary, 3)
    title.formatting = {'style': 'Heading 2'}
    details = [record('detail', 'Developing an Amber prototype', EvidenceType.PROJECT, secondary, 4),
               record('qualifier', 'In progress', EvidenceType.PROJECT, secondary, 5)]
    filler = [record(f'filler-{i}', 'Background', EvidenceType.PROJECT, PROJECTS, 2) for i in range(20)]
    evidence = catalog(evidence.evidence_records + filler + [title, *details])
    job = analysis(required=['Amber'])
    match = match_for(job, evidence)
    planner = SectionPlanner(build_plan_budgets(max_projects=1))
    assert planner.plan(job, match, evidence, compact=True).selected_evidence_ids == [
        item.evidence_id for item in [title, *details]]
    assert title.evidence_id not in planner.plan(job, match, evidence).selected_evidence_ids


def test_other_category_original_citation_precedes_primary_tier():
    secondary = 'additional-ai-and-multimodal-applications'
    evidence = project_catalog(['Background'])
    extra = record('other', 'Operate instruments', EvidenceType.PROJECT, secondary, 2)
    evidence = catalog([*evidence.evidence_records, extra])
    job = analysis().model_dump()
    job['responsibilities'] = [dict(text='Operate instruments', quotation='Operate instruments')]
    from resume_assistant.job_models import JobDescriptionAnalysis
    job = JobDescriptionAnalysis.model_validate(job)
    match = match_for(job, evidence)
    planner = SectionPlanner(build_plan_budgets(max_projects=1))
    assert planner.plan(job, match, evidence, compact=True).selected_evidence_ids == [extra.evidence_id]


def test_refinement_stops_at_approved_swap_limit():
    from resume_assistant.compact_selection import best_combination

    n, k = 520, 21
    calls = 0
    def score(group):
        nonlocal calls
        calls += 1
        return tuple(-i for i in group)
    legacy = tuple(range(k))
    assert best_combination(n, k, legacy, score) == legacy
    greedy_evaluations = sum(n - depth for depth in range(k))
    # Two seed scores, one initial refinement score, and precisely the capped swap scan.
    assert calls == greedy_evaluations + 3 + 10_000
