"""Experimental AB2 with a tiny CPU neural ranker for root candidates."""
from hashlib import sha256
import json
import math
from pathlib import Path

from agents import register
from agents.ab2_controle import AB2Controle
from agents.ab2_risk import uncertain_combat
from agents.ab_variants import position_key, signature
from candidates import generate_candidates
from scripts.ab2.ab2_policy_features import FEATURE_COUNT, FEATURE_VERSION, features
from simulator import get_outcome, simulate_turn


class PolicyModel:
    def __init__(self, data):
        if (data.get('schema_version') != 1 or data.get('feature_version') != FEATURE_VERSION or
                data.get('architecture') != [FEATURE_COUNT, 32, 1]):
            raise ValueError('Unsupported policy model format.')
        self.means, self.scales = data['means'], data['scales']
        self.weights, self.biases = data['weights'], data['biases']
        if (len(self.means) != FEATURE_COUNT or len(self.scales) != FEATURE_COUNT or
                len(self.weights) != 2 or len(self.biases) != 2 or
                len(self.weights[0]) != 32 or any(len(row) != FEATURE_COUNT for row in self.weights[0]) or
                len(self.weights[1]) != 1 or len(self.weights[1][0]) != 32 or
                len(self.biases[0]) != 32 or len(self.biases[1]) != 1):
            raise ValueError('Invalid policy model dimensions.')
        all_numbers = (self.means + self.scales + self.biases[0] + self.biases[1] +
                       [v for matrix in self.weights for row in matrix for v in row])
        if any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in all_numbers):
            raise ValueError('Non-finite policy parameters.')
        if any(v <= 0 for v in self.scales):
            raise ValueError('Invalid feature scaling.')

    def score(self, node, moves):
        x = features(node, moves)
        x = [(v - mean) / scale for v, mean, scale in zip(x, self.means, self.scales)]
        hidden = [max(0.0, b + sum(w * v for w, v in zip(row, x)))
                  for row, b in zip(self.weights[0], self.biases[0])]
        return self.biases[1][0] + sum(w * v for w, v in zip(self.weights[1][0], hidden))


@register('ab2-policy')
class PolicyAB2(AB2Controle):
    def __init__(self, model, model_sha256=None, policy_slots=2, expansion=3, **kwargs):
        super().__init__(**kwargs)
        if type(policy_slots) is not int or not 0 <= policy_slots < self.width:
            raise ValueError('policy_slots must be an integer in [0, width).')
        if type(expansion) is not int or not 1 <= expansion <= 8:
            raise ValueError('expansion must be an integer between 1 and 8.')
        raw = Path(model).read_bytes()
        if model_sha256 is not None and sha256(raw).hexdigest() != model_sha256:
            raise ValueError('Model checksum mismatch.')
        self.policy = PolicyModel(json.loads(raw))
        self.policy_slots, self.expansion = policy_slots, expansion
        self.policy_added = self.policy_scored = 0

    def choose_moves(self, position, context):
        self.policy_added = self.policy_scored = 0
        moves = super().choose_moves(position, context)
        self.info.update(experiment='ab2-policy', policy_added=self.policy_added,
                         policy_scored=self.policy_scored, policy_slots=self.policy_slots)
        return moves

    def _plans(self, node):
        rows = super()._plans(node)
        if not self.policy_slots or position_key(node) != self.root_key:
            return rows
        candidates = generate_candidates(node, limit=max(2, self.width * self.expansion),
                                         deadline=self.deadline)
        existing = {row[1] for row in rows}
        ranked = []
        for moves in candidates:
            self.check()
            moves = signature(moves)
            if moves not in existing:
                ranked.append((self.policy.score(node, moves), moves))
                self.policy_scored += 1
        ranked.sort(key=lambda item: (-item[0], item[1]))
        protected = []
        for row in rows:
            outcome = get_outcome(row[2], max_plies=self.max_plies)
            if outcome and outcome.winner == node.to_play and not uncertain_combat(node, row[1]):
                protected.append(row)
        if rows and rows[0] not in protected:
            protected.append(rows[0])
        count = min(len(ranked), self.policy_slots, max(0, self.width-len(protected)))
        selected = list(protected)
        for row in rows:
            if row not in selected and len(selected) < self.width-count:
                selected.append(row)
        for _, moves in ranked[:count]:
            self.check()
            child = simulate_turn(node, moves, None)
            selected.append((-self.leaf(child), moves, child))
        self.policy_added += count
        return selected
