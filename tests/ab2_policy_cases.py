"""Regression checks for the AB2 policy experiment with a synthetic model."""
import json
import tempfile
import time
import unittest
from pathlib import Path

import torch
from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from candidates import supported_turn
from game import Cell
from scripts.ab2.ab2_policy_agent import PolicyAB2, PolicyModel
from scripts.ab2.ab2_policy_features import FEATURE_COUNT, FEATURE_VERSION, features
from simulator import Position


class PolicyCases(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(3)
        net = torch.nn.Sequential(torch.nn.Linear(FEATURE_COUNT, 32), torch.nn.ReLU(), torch.nn.Linear(32, 1))
        state = net.state_dict()
        self.net = net
        self.data = dict(schema_version=1, feature_version=FEATURE_VERSION,
                         architecture=[FEATURE_COUNT, 32, 1], means=[0.2]*FEATURE_COUNT,
                         scales=[0.7]*FEATURE_COUNT,
                         weights=[state['0.weight'].tolist(), state['2.weight'].tolist()],
                         biases=[state['0.bias'].tolist(), state['2.bias'].tolist()])
        self.node = Position(5, 7, {(0, 0): Cell(vampires=10), (0, 3): Cell(vampires=6),
                                    (6, 4): Cell(werewolves=10), (4, 0): Cell(humans=3)})

    def test_cpu_matches_torch(self):
        moves = [(0, 0, 10, 1, 0), (0, 3, 6, 1, 3)]
        x = torch.tensor([(v-.2)/.7 for v in features(self.node, moves)])
        expected = self.net(x).item()
        self.assertAlmostEqual(PolicyModel(self.data).score(self.node, moves), expected, places=5)

    def test_zero_slots_is_controle_and_expiry_is_legal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'policy.json'
            path.write_text(json.dumps(self.data), encoding='utf-8')
            baseline = AB2Controle(depth=1, max_depth=2, width=7, extra=0)
            candidate = PolicyAB2(model=path, policy_slots=0, depth=1, max_depth=2, width=7, extra=0)
            for bot in (baseline, candidate):
                bot.new_game(self.node, self.node.to_play, 10)
            self.assertEqual(baseline.choose_moves(self.node, TurnContext(None, 200)),
                             candidate.choose_moves(self.node, TurnContext(None, 200)))
            active = PolicyAB2(model=path, policy_slots=2, depth=1, width=7, extra=0)
            active.new_game(self.node, self.node.to_play, 10)
            moves, fault = safe_choose(active, self.node, TurnContext(time.perf_counter()-1, 200))
            self.assertIsNone(fault)
            self.assertTrue(supported_turn(self.node.to_game_state(), moves))
            self.assertEqual(active.info['depth'], 0)


if __name__ == '__main__':
    unittest.main()
