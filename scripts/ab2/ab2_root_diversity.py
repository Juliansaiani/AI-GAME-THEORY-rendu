"""Experimental root-only action diversity for AB2 Controle.

Reserve up to two of the normal search-width slots for coordinated or split
turns missing from the original shortlist. The candidates come from the same
legal-turn generator; their values are still determined by Controle's search.
"""
from agents import register
from agents.ab2_controle import AB2Controle
from agents.ab2_risk import uncertain_combat
from agents.ab_variants import position_key, signature
from candidates import generate_candidates
from simulator import get_outcome, simulate_turn


def roles(moves):
    sources = {move[:2] for move in moves}
    return (len(sources) > 1, len(moves) > len(sources))


@register('ab2-root-diverse')
class RootDiverseAB2(AB2Controle):
    def __init__(self, diversity_slots=2, expansion=3, **kwargs):
        super().__init__(**kwargs)
        if type(diversity_slots) is not int or not 0 <= diversity_slots < self.width:
            raise ValueError('diversity_slots must be an integer in [0, width)')
        if type(expansion) is not int or not 1 <= expansion <= 8:
            raise ValueError('expansion must be an integer between 1 and 8')
        self.diversity_slots, self.expansion = diversity_slots, expansion
        self.diverse_added = 0

    def choose_moves(self, position, context):
        self.diverse_added = 0
        moves = super().choose_moves(position, context)
        self.info.update(experiment='ab2-root-diverse', diverse_added=self.diverse_added,
                         diversity_slots=self.diversity_slots, expansion=self.expansion)
        return moves

    def _plans(self, node):
        rows = super()._plans(node)
        if not self.diversity_slots or position_key(node) != self.root_key:
            return rows
        present = [any(roles(row[1])[i] for row in rows) for i in range(2)]
        if all(present):
            return rows
        candidates = generate_candidates(node, limit=max(2, self.width * self.expansion),
                                         deadline=self.deadline)
        existing = {row[1] for row in rows}
        reserves = []
        for moves in candidates:
            self.check()
            moves = signature(moves)
            category = roles(moves)
            if moves in existing or not any(category[i] and not present[i] for i in range(2)):
                continue
            child = simulate_turn(node, moves, None)
            reserves.append((-self.leaf(child), moves, child))
            existing.add(moves)
            present = [present[i] or category[i] for i in range(2)]
            if len(reserves) >= self.diversity_slots or all(present):
                break
        if not reserves:
            return rows
        # Never discard a certain immediate win; the top existing candidate is
        # also retained. Promotions replace only the tail of the shortlist.
        protected = []
        for row in rows:
            outcome = get_outcome(row[2], max_plies=self.max_plies)
            if outcome and outcome.winner == node.to_play and not uncertain_combat(node, row[1]):
                protected.append(row)
        if rows and rows[0] not in protected:
            protected.append(rows[0])
        count = min(len(reserves), max(0, self.width - len(protected)))
        selected = list(protected)
        for row in rows:
            if row not in selected and len(selected) < self.width - count:
                selected.append(row)
        selected.extend(reserves[:count])
        self.diverse_added += count
        return selected
