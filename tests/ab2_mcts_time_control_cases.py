"""Run against the actual AB2 branch before submitting a comparison."""
import time
import unittest
from unittest.mock import patch

from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from candidates import supported_turn
from game import Cell
from scripts.ab2.ab2_mcts_time_control import TimeOnlyAB2
from simulator import Position


class TimeControlCases(unittest.TestCase):
    def setUp(self):
        self.node = Position(5, 7, {(1, 1): Cell(vampires=10), (6, 4): Cell(werewolves=10),
                                    (3, 0): Cell(humans=3)})

    def test_zero_delay_matches_original_untimed(self):
        cfg = dict(depth=1, max_depth=2, width=7, extra=0)
        original, control = AB2Controle(**cfg), TimeOnlyAB2(mcts_fraction=0, **cfg)
        for agent in (original, control):
            agent.new_game(self.node, self.node.to_play, 11)
        self.assertEqual(original.choose_moves(self.node, TurnContext(None, 200)),
                         control.choose_moves(self.node, TurnContext(None, 200)))
        self.assertEqual(original.info['value'], control.info['value'])
        self.assertEqual(control.info['planned_wait'], 0)

    def test_delay_uses_same_context_and_hybrid_budget(self):
        agent = TimeOnlyAB2()
        context = TurnContext(101.5, 200)
        expected = [(1, 1, 10, 2, 1)]
        def choose(_node, received):
            self.assertIs(received, context)
            agent.info = {'depth': 1, 'bootstrap': False}
            return expected
        with patch('scripts.ab2.ab2_mcts_time_control.time.perf_counter', side_effect=[100., 100.225]), \
             patch('scripts.ab2.ab2_mcts_time_control.time.sleep') as sleep, \
             patch.object(AB2Controle, 'choose_moves', side_effect=choose):
            self.assertEqual(agent.choose_moves(self.node, context), expected)
        sleep.assert_called_once()
        self.assertAlmostEqual(sleep.call_args.args[0], .225)
        self.assertAlmostEqual(agent.info['planned_wait'], .225)
        self.assertAlmostEqual(agent.info['actual_wait'], .225)

    def test_expired_deadline_returns_legal_fallback(self):
        agent = TimeOnlyAB2(depth=1, width=7)
        agent.new_game(self.node, self.node.to_play, 2)
        result, fault = safe_choose(agent, self.node, TurnContext(time.perf_counter()-1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(self.node.to_game_state(), result))
        self.assertEqual(agent.info['depth'], 0)
        self.assertEqual(agent.info['planned_wait'], 0)

    def test_bad_budget_rejected(self):
        for fraction in (-1, .51, float('nan'), True):
            with self.assertRaises(ValueError):
                TimeOnlyAB2(mcts_fraction=fraction)


if __name__ == '__main__':
    unittest.main()
