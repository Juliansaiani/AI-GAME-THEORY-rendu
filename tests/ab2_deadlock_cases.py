"""Regression checks for the AB2 repetition-escape experiment."""
from collections import Counter
from dataclasses import replace
import math
import time
import unittest
from unittest.mock import patch

from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from agents.ab2_experiments import repetition_key
from agents.ab_variants import SCORE, position_key
from candidates import generate_candidates, supported_turn
from game import Cell
from scripts.ab2.ab2_deadlock_escape import DeadlockEscapeAB2, adjust, inverse_adjust
from simulator import Position, simulate_turn


class DeadlockCases(unittest.TestCase):
    def setUp(self):
        self.node = Position(5, 7, {(0, 0): Cell(vampires=8), (6, 4): Cell(werewolves=12),
                                    (3, 2): Cell(humans=3)})

    def test_score_transform_is_monotone_invertible_and_preserves_verdicts(self):
        for weight in (0, .01, .05):
            values = [-SCORE-1, -SCORE, -750000, -500000, -300000, 0,
                      300000, 500000, 750000, SCORE, SCORE+1]
            mapped = [adjust(v, weight) for v in values]
            self.assertTrue(all(a < b for a, b in zip(mapped, mapped[1:])))
            for original, value in zip(values, mapped):
                self.assertAlmostEqual(inverse_adjust(value, weight), original, places=6)
                self.assertLessEqual(value, original + 1e-8)
            for verdict in (-SCORE, 0, SCORE):
                self.assertEqual(adjust(verdict, weight), verdict)

    def test_quiet_repeat_adjusts_windows_and_combat_delegates(self):
        agent = DeadlockEscapeAB2(depth=1, width=7, repeat_weight=.01)
        node = self.node
        quiet = [(0, 0, 8, 1, 0)]
        child = simulate_turn(node, quiet, None)
        agent.root_key, agent.max_plies, agent.deadline = position_key(node), 200, None
        agent.escape_behind = True
        agent.escape_history = Counter({repetition_key(child): 1})
        with patch.object(AB2Controle, 'action_value', return_value=300000) as original:
            value = agent.action_value(node, quiet, child, 2, -400000, 200000, 0)
            self.assertAlmostEqual(value, adjust(300000, .01))
            args = original.call_args.args
            self.assertAlmostEqual(args[4], inverse_adjust(-400000, .01))
            self.assertAlmostEqual(args[5], inverse_adjust(200000, .01))
            other = replace(node, ply=node.ply+1)
            self.assertEqual(agent.action_value(other, quiet, child, 2, -4, 9, 0), 300000)
            agent.escape_behind = False
            self.assertEqual(agent.action_value(node, quiet, child, 2, -4, 9, 0), 300000)
        self.assertEqual(agent.escape_adjustments, 1)

    def test_real_repeated_root_candidate_is_adjusted(self):
        node = self.node
        moves = generate_candidates(node, limit=7)[0]
        self.assertTrue(all(not node.cells.get((m[3], m[4]), Cell()).humans for m in moves))
        agent = DeadlockEscapeAB2(depth=1, max_depth=1, width=7, extra=0)
        agent.new_game(node, node.to_play, 2)
        result, fault = safe_choose(agent, node, TurnContext(None, 200, history=[(node, moves)]))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), result))
        self.assertTrue(agent.info['escape_behind'])
        self.assertGreater(agent.info['escape_adjustments'], 0)

    def test_disabled_parity_and_expired_fallback(self):
        node = self.node
        control = AB2Controle(depth=1, max_depth=2, width=7, extra=0)
        disabled = DeadlockEscapeAB2(depth=1, max_depth=2, width=7, extra=0, repeat_weight=0)
        for agent in (control, disabled):
            agent.new_game(node, node.to_play, 3)
        self.assertEqual(control.choose_moves(node, TurnContext(None, 200)),
                         disabled.choose_moves(node, TurnContext(None, 200)))
        self.assertEqual(control.info['value'], disabled.info['value'])
        active = DeadlockEscapeAB2(depth=1, width=7, extra=0)
        active.new_game(node, node.to_play, 3)
        moves, fault = safe_choose(active, node, TurnContext(time.perf_counter()-1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), moves))
        self.assertEqual(active.info['depth'], 0)

    def test_rejects_invalid_parameters(self):
        for weight in (-.01, .051, float('nan'), True):
            with self.assertRaises(ValueError):
                DeadlockEscapeAB2(repeat_weight=weight)


if __name__ == '__main__':
    unittest.main()
