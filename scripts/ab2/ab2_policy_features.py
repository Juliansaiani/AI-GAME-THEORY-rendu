"""Small actor-relative state/action features shared by offline and CPU inference."""
from game import Cell, distance
from simulator import opponent

FEATURE_VERSION = 'ab2-policy-features-1'
FEATURE_COUNT = 20


def features(node, moves):
    mine, other = node.to_play, opponent(node.to_play)
    own = [(p, getattr(c, mine)) for p, c in node.cells.items() if getattr(c, mine)]
    enemies = [(p, getattr(c, other)) for p, c in node.cells.items() if getattr(c, other)]
    humans = [(p, c.humans) for p, c in node.cells.items() if c.humans]
    diameter = max(1, node.rows - 1, node.columns - 1)
    own_total = sum(n for _, n in own)
    enemy_total = sum(n for _, n in enemies)
    sources, destinations, moved, recruit, attack = set(), set(), 0, 0, 0
    h_progress = e_progress = threatened = 0.0
    arrivals = {}
    for x, y, n, tx, ty in moves:
        source, target = (x, y), (tx, ty)
        sources.add(source)
        destinations.add(target)
        moved += n
        arrivals[target] = arrivals.get(target, 0) + n
        h = [p for p, count in humans if count <= n]
        if h:
            goal = min(h, key=lambda p: (distance(source, p), p))
            h_progress += n * (distance(source, goal) - distance(target, goal))
        if enemies:
            goal = min((p for p, _ in enemies), key=lambda p: (distance(source, p), p))
            e_progress += n * (distance(source, goal) - distance(target, goal))
    for target, n in arrivals.items():
        cell = node.cells.get(target, Cell())
        recruit += cell.humans
        attack += getattr(cell, other)
        danger = sum(count for p, count in enemies if p != target and distance(p, target) == 1)
        threatened += min(n, danger)
    scale = max(1, own_total)
    result = [node.rows / 32, node.columns / 32, own_total / 255, enemy_total / 255,
              (own_total - enemy_total) / 255, len(own) / 32, len(enemies) / 32,
              sum(n for _, n in humans) / 255, len(humans) / 32,
              len(moves) / 16, len(sources) / 16, len(destinations) / 16,
              moved / scale, float(len(moves) > len(sources)),
              float(len(sources) > 1), recruit / 255, attack / 255,
              h_progress / scale, e_progress / scale, threatened / scale]
    assert len(result) == FEATURE_COUNT
    return result
