"""Bounded exact one-turn elimination detector for the current simulator rules.

Integer max flow assigns available creatures to adjacent enemy groups. Only
guaranteed battles are allowed. A missing result is inconclusive: the detector
intentionally caps its scope and does not reason about future turns.
"""
from collections import deque

from agents import register
from agents.ab2_controle import AB2Controle
from agents.ab_variants import SCORE
from candidates import supported_turn
from game import distance
from simulator import get_outcome, opponent


def forced_elimination(node, *, check=lambda: None, max_targets=4, max_sources=16):
    actor = node.to_play
    targets = sorted((p, getattr(c, opponent(actor))) for p, c in node.cells.items()
                     if getattr(c, opponent(actor)))
    if not targets or len(targets) > max_targets:
        return None
    demands = [(3 * count + 1) // 2 for _, count in targets]
    if any(n > 255 for n in demands):
        return None
    sources = []
    for p, cell in sorted(node.cells.items()):
        check()
        count = getattr(cell, actor)
        if count and any(distance(p, target) == 1 for target, _ in targets):
            sources.append((p, count))
    if not sources or len(sources) > max_sources or sum(n for _, n in sources) < sum(demands):
        return None
    for (target, _), demand in zip(targets, demands):
        check()
        if sum(n for source, n in sources if distance(source, target) == 1) < demand:
            return None

    # Integral max flow: source -> own groups -> adjacent enemies -> sink.
    group_count, target_count = len(sources), len(targets)
    start, sink = 0, 1 + group_count + target_count
    adjacency = [[] for _ in range(sink + 1)]
    capacity = {}

    def edge(a, b, limit):
        adjacency[a].append(b)
        adjacency[b].append(a)
        capacity[a, b] = limit
        capacity[b, a] = 0

    for i, (source, count) in enumerate(sources):
        edge(start, 1 + i, count)
        for j, (target, _) in enumerate(targets):
            if distance(source, target) == 1:
                edge(1 + i, 1 + group_count + j, count)
    for j, demand in enumerate(demands):
        edge(1 + group_count + j, sink, demand)
    total = 0
    while total < sum(demands):
        check()
        parent = {start: None}
        queue = deque([start])
        while queue and sink not in parent:
            check()
            current = queue.popleft()
            for nxt in adjacency[current]:
                if nxt not in parent and capacity[current, nxt] > 0:
                    parent[nxt] = current
                    queue.append(nxt)
        if sink not in parent:
            return None
        amount = 255 * target_count
        vertex = sink
        while vertex != start:
            previous = parent[vertex]
            amount = min(amount, capacity[previous, vertex])
            vertex = previous
        vertex = sink
        while vertex != start:
            previous = parent[vertex]
            capacity[previous, vertex] -= amount
            capacity[vertex, previous] += amount
            vertex = previous
        total += amount
    moves = []
    for i, (source, _) in enumerate(sources):
        for j, (target, _) in enumerate(targets):
            group, enemy = 1 + i, 1 + group_count + j
            amount = capacity.get((enemy, group), 0)
            if amount:
                moves.append((*source, amount, *target))
    return tuple(sorted(moves)) if supported_turn(node.to_game_state(), moves) else None


@register('ab2-forced-win')
class ForcedWinAB2(AB2Controle):
    def __init__(self, forced_enabled=True, **kwargs):
        super().__init__(**kwargs)
        if type(forced_enabled) is not bool:
            raise ValueError('forced_enabled must be a boolean.')
        self.forced_enabled = forced_enabled
        self.forced_checks = self.forced_wins = self.forced_root_wins = 0

    def choose_moves(self, node, context):
        self.forced_checks = self.forced_wins = self.forced_root_wins = 0
        moves = super().choose_moves(node, context)
        self.info.update(experiment='ab2-forced-win', forced_checks=self.forced_checks,
                         forced_wins=self.forced_wins, forced_root_wins=self.forced_root_wins)
        return moves

    def search(self, node, depth, alpha, beta, qleft=0):
        if self.forced_enabled:
            self.check()
            if get_outcome(node, max_plies=self.max_plies) is None:
                self.forced_checks += 1
                winning = forced_elimination(node, check=self.check)
                if winning:
                    self.stats['nodes'] += 1
                    self.forced_wins += 1
                    if depth > 0 and node.ply == self.root_key[3]:
                        self.forced_root_wins += 1
                    return SCORE, winning
        return super().search(node, depth, alpha, beta, qleft)
