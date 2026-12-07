"""Local lexical representation and deterministic whole-project search."""
from collections import defaultdict
from itertools import combinations
from math import comb

from resume_assistant.matching import lexical_witnesses
from resume_assistant.section_plan import skill_identity


class CoverageIndex:
    """Use a separate component bit per context. Count each normalized skill once."""

    def __init__(self, match, records):
        records = list(records)
        self.rows = []
        self.record_masks = defaultdict(int)
        tiers = [defaultdict(list) for _ in range(3)]
        witnesses = {}
        for requirement in match.requirements:
            full_mask = 0
            name = skill_identity(requirement.requirement_text)
            for position, component in enumerate(requirement.components):
                bit = 1 << len(self.rows)
                ids = ()
                if component.status == 'supported':
                    companion = None
                    if component.kind == 'language_level':
                        companion = requirement.requirement_text
                    elif component.kind == 'language' and requirement.status == 'supported':
                        companion = requirement.language_level
                    key = (component.text, companion)
                    if key not in witnesses:
                        witnesses[key] = tuple(r.evidence_id for r in lexical_witnesses(records, *key))
                    ids = witnesses[key]
                    for evidence_id in ids:
                        self.record_masks[evidence_id] |= bit
                    full_mask |= bit
                    if requirement.category == 'required_skills' and requirement.status == 'partially_supported':
                        tiers[1][skill_identity(component.text)].append(bit)
                self.rows.append((requirement, position, component, ids))
            if requirement.status == 'supported' and requirement.category in ('required_skills', 'preferred_skills'):
                tier = 0 if requirement.category == 'required_skills' else 2
                tiers[tier][name].append(full_mask)
        self.goals = [list(tier.values()) for tier in tiers]

    def mask(self, evidence_ids):
        result = 0
        for evidence_id in evidence_ids:
            result |= self.record_masks.get(evidence_id, 0)
        return result

    def score(self, mask):
        # A context is complete only if its own component bits all survive.
        return tuple(
            sum(any((mask & goal) == goal for goal in contexts) for contexts in tier)
            for tier in self.goals
        )


def best_combination(n, k, legacy, score, *, exact_limit=10_000, swap_limit=10_000):
    """Return source ordinals. The bounded branch always retains its best seed."""
    if k in (0, n):
        return tuple(range(k))
    if comb(n, k) <= exact_limit:
        return max(combinations(range(n), k), key=score)

    chosen = ()
    for _ in range(k):
        available = (i for i in range(n) if i not in chosen)
        chosen = max((tuple(sorted((*chosen, i))) for i in available), key=score)
    chosen = max((tuple(sorted(legacy)), chosen), key=score)
    remaining = swap_limit
    while remaining:
        current = set(chosen)
        winner = chosen
        best = score(winner)
        for removed in chosen:
            for added in range(n):
                if added in current:
                    continue
                candidate = tuple(sorted(current.difference([removed]) | {added}))
                value = score(candidate)
                if value > best:
                    winner, best = candidate, value
                remaining -= 1
                if not remaining:
                    return winner
        if winner == chosen:
            break
        chosen = winner
    return chosen


def review_rows(plan, match, catalog):
    """Build content-free references in catalog order from an already validated plan."""
    eligible = {r.evidence_id for r in plan.evidence_provenance if r.content_eligible}
    records = catalog.evidence_records
    ordinals = {record.evidence_id: i for i, record in enumerate(records, 1)}
    index = CoverageIndex(match, (r for r in records if r.evidence_id in eligible))
    selected = set(plan.selected_evidence_ids)
    exclusions = {r.evidence_id: r.reason for r in plan.excluded_evidence}
    rows = []
    for requirement, position, component, ids in index.rows:
        kept = [ordinals[i] for i in ids if i in selected]
        reasons = sorted({exclusions[i] for i in ids if i in exclusions})
        if not ids:
            reasons = ['no_eligible_record' if component.status == 'supported' else component.status]
        rows.append({
            'category': requirement.category,
            'requirement_index': requirement.source_index,
            'component_index': position,
            'catalog_status': requirement.status,
            'component_status': component.status,
            'original': [
                {'record': ordinals[i], 'outcome': exclusions.get(i, 'selected')}
                for i in component.matched_evidence_ids
            ],
            'eligible_count': len(ids),
            'selected_count': len(kept),
            'selected_records': kept,
            'exclusion_reasons': reasons,
        })
    return rows
