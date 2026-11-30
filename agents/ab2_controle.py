"""AB2 RiskTie with cautious root ties and a few moves for an isolated group."""
from agents import register
from agents.ab2_risk import uncertain_combat
from agents.ab2_risk_tie import AB2RiskTie
from agents.ab2_experiments import repetition_key
from agents.ab_variants import position_key, signature
from candidates import supported_turn
from combat import win_probability
from game import Cell, distance
from macro import groups
from simulator import get_outcome, opponent, simulate_turn

@register("ab2controle")
class AB2Controle(AB2RiskTie):
    def __init__(self, risk_ties=True, group_cover=True, cover_slots=2, **kwargs):
        super().__init__(**kwargs)
        if type(risk_ties) is not bool or type(group_cover) is not bool:
            raise ValueError("risk_ties and group_cover must be booleans")
        if type(cover_slots) is not int or not 0 <= cover_slots < self.width:
            raise ValueError("cover_slots must be in [0,width)")
        self.risk_ties = risk_ties
        self.group_cover = group_cover
        self.cover_slots = cover_slots
        self.watched_group = None
        self.policy_cache = {}
        self.risk_active = False

    def choose_moves(self, node, context):
        self.policy_cache = {}
        self.watched_group = None
        own = groups(node, node.to_play)
        enemies = groups(node, opponent(node.to_play))
        our_count = sum(n for _, n in own)
        enemy_count = sum(n for _, n in enemies)
        self.risk_active = self.risk_ties and our_count >= enemy_count
        no_humans = not any(c.humans for c in node.cells.values())
        if self.group_cover and self.cover_slots and no_humans and len(own) > 1:
            largest = max(n for _, n in own)
            exposed = []
            for source, count in own:
                danger = [distance(source, q) for q, n in enemies if 2 * n >= 3 * count]
                if count < largest and danger and min(danger) <= 4:
                    exposed.append((count, min(danger), source))
            if exposed:
                count, _, source = min(exposed)
                self.watched_group = (source, count)
        moves = super().choose_moves(node, context)
        self.info.update(risk_ties=self.risk_ties, group_cover=self.group_cover,
                         watched_group=self.watched_group, cover_slots=self.cover_slots)
        return moves

    def move_risk(self, node, moves, child):
        total = sum(n for _, n in groups(node, node.to_play))
        enemy_species = opponent(node.to_play)
        arrivals = {}
        for _, _, count, x, y in moves:
            arrivals[(x, y)] = arrivals.get((x, y), 0) + count
        risk = 0.0
        for target, count in arrivals.items():
            self.check()
            cell = node.cells.get(target, Cell())
            defenders = cell.humans or getattr(cell, enemy_species)
            if defenders:
                chance = win_probability(count, defenders, humans=bool(cell.humans),
                                         rules_profile=node.rules_profile)
                risk = max(risk, (1 - chance) * count / total)
        enemies = groups(child, enemy_species)
        for target, count in groups(child, node.to_play):
            attackers = sum(n for q, n in enemies if distance(q, target) == 1)
            if attackers:
                chance = win_probability(attackers, count, rules_profile=node.rules_profile)
                risk = max(risk, chance * count / total)
        return risk

    def group_key(self, node, moves, child):
        if self.watched_group is None:
            return (0, 0, 0)
        source, initial_count = self.watched_group
        destinations = [m[3:] for m in moves if m[:2] == source]
        target = destinations[0] if len(destinations) == 1 else source
        count = getattr(child.cells.get(target, Cell()), node.to_play)
        if count < initial_count:
            return (1, 0, node.rows + node.columns)
        friends = [(q, n) for q, n in groups(child, node.to_play) if q != target]
        ally_gap = min((distance(target, q) for q, n in friends if n > count), default=0)
        enemies = groups(child, opponent(node.to_play))
        dangerous = [(q, n) for q, n in enemies if 2 * n >= 3 * count and distance(q, target) <= 3]
        state = child.to_game_state()
        next_cells = list(state.neighbors(target))
        positions = [enemies]
        for source_enemy, enemy_count in dangerous:
            for next_enemy in state.neighbors(source_enemy):
                self.check()
                cell = child.cells.get(next_enemy, Cell())
                if cell.humans or getattr(cell, node.to_play):
                    continue
                if any(q == next_enemy for q, _ in enemies):
                    continue
                changed = [(q, n) for q, n in enemies if q != source_enemy]
                changed.append((next_enemy, enemy_count))
                positions.append(changed)
        worst_escape = len(next_cells)
        for enemy_positions in positions:
            escape_count = 0
            for step in next_cells:
                self.check()
                if any(q == step for q, _ in enemy_positions):
                    continue
                friendly = getattr(child.cells.get(step, Cell()), node.to_play)
                strength = count + friendly
                attackers = sum(n for q, n in enemy_positions if distance(q, step) == 1)
                if 2 * attackers < 3 * strength:
                    escape_count += 1
            worst_escape = min(worst_escape, escape_count)
        trapped = int(worst_escape == 0)
        return (trapped, -worst_escape, ally_gap)

    def policy_key(self, node, row):
        moves = row[1]
        if moves in self.policy_cache:
            return self.policy_cache[moves]
        child = row[2]
        outcome = get_outcome(child, max_plies=self.max_plies)
        certain_win = outcome is not None and outcome.winner == node.to_play
        certain_win = certain_win and not uncertain_combat(node, moves)
        risk = self.move_risk(node, moves, child) if self.risk_active else 0.0
        safety = self.group_key(node, moves, child)
        result = (-int(certain_win), risk, *safety)
        self.policy_cache[moves] = result
        return result

    def _plans(self, node):
        rows = super()._plans(node)
        if self.watched_group is None or position_key(node) != self.root_key:
            return rows
        source, count = self.watched_group
        state = node.to_game_state()
        base_moves = rows[0][1]
        other_moves = [m for m in base_moves if m[:2] != source]
        alternatives = []
        seen = set()
        for target in state.neighbors(source):
            self.check()
            cell = node.cells.get(target, Cell())
            if cell.humans or getattr(cell, opponent(node.to_play)):
                continue
            move = (*source, count, *target)
            for proposed in (other_moves + [move], [move]):
                moves = signature(proposed)
                if moves in seen or not supported_turn(state, moves):
                    continue
                seen.add(moves)
                child = simulate_turn(node, moves, None)
                score = -self.leaf(child)
                alternatives.append((score, moves, child))
                break
        alternatives.sort(key=lambda row: (self.policy_key(node, row), -row[0], row[1]))
        old_moves = {row[1] for row in rows}
        reserves = [row for row in alternatives if row[1] not in old_moves][:self.cover_slots]
        if not reserves:
            return rows
        protected = []
        for row in rows:
            outcome = get_outcome(row[2], max_plies=self.max_plies)
            if outcome is not None and outcome.winner == node.to_play:
                if not uncertain_combat(node, row[1]):
                    protected.append(row)
        slots = min(len(reserves), self.width - len(protected))
        selected = list(protected)
        for row in rows:
            if row not in selected and len(selected) < self.width - slots:
                selected.append(row)
        selected.extend(reserves[:slots])
        self.stats["generated"] += len(alternatives)
        return selected[:self.width]

    def plans(self, node, principal=None, tactical=False):
        rows = super().plans(node, principal, tactical)
        is_root = position_key(node) == self.root_key
        if tactical or not is_root or not (self.risk_active or self.watched_group):
            return rows
        rows.sort(key=lambda row: (self.policy_key(node, row), -row[0],
                                  self.recent_after[repetition_key(row[2])],
                                  self.root_rank.get(row[1], len(self.root_rank)), row[1]))
        return rows
