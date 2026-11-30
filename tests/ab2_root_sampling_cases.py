"""Regression checks for root battle sampling against AB2 Controle."""

from dataclasses import replace
import time
import unittest
from unittest.mock import patch

from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from agents.ab_variants import SCORE, position_key
from candidates import supported_turn
from game import Cell
from scripts.ab2.ab2_root_sampling import RootSampledAB2
from simulator import Position, simulate_turn


def contested():
    return Position(4, 5, {(0, 0): Cell(vampires=10), (1, 0): Cell(werewolves=10),
                           (4, 3): Cell(werewolves=1), (0, 3): Cell(humans=3)})


class RootSamplingTests(unittest.TestCase):
    def test_zero_samples_is_an_exact_control(self):
        positions = [contested(), replace(contested(), to_play="werewolves")]
        for position in positions:
            config = dict(depth=1, max_depth=2, width=7, extra=0, tt_size=100)
            control, sampled = AB2Controle(**config), RootSampledAB2(samples=0, **config)
            for bot in (control, sampled):
                bot.new_game(position, position.to_play, 17)
            moves1 = control.choose_moves(position, TurnContext(None, 200))
            moves2 = sampled.choose_moves(position, TurnContext(None, 200))
            self.assertEqual(moves1, moves2)
            self.assertEqual(control.info["depth"], sampled.info["depth"])
            self.assertEqual(control.info["value"], sampled.info["value"])
            self.assertEqual(sampled.info["sampled_outcomes"], 0)

    def test_uses_both_battle_branches_and_full_child_windows(self):
        position = contested()
        moves = [(0, 0, 10, 1, 0)]
        agent = RootSampledAB2(samples=64, depth=1, width=7, extra=0, tt_size=100)
        agent.new_game(position, position.to_play, 27)
        agent.root_key, agent.deadline, agent.max_plies = position_key(position), None, 200
        seen = []

        def reply(node, depth, alpha, beta, qleft):
            self.assertEqual((alpha, beta), (-SCORE - 1, SCORE + 1))
            won = bool(node.cells.get((1, 0), Cell()).vampires)
            seen.append(won)
            return (-100 if won else 100), None

        child = simulate_turn(position, moves, None)
        with patch.object(agent, "search", side_effect=reply):
            value = agent.action_value(position, moves, child, 1, -4, 9, 0)
            self.assertIn(True, seen)
            self.assertIn(False, seen)
            self.assertLess(abs(value), 35)
            first = list(seen)
            seen.clear()
            self.assertEqual(value, agent.action_value(position, moves, child, 1, -4, 9, 0))
            self.assertEqual(first, seen)
        self.assertEqual(agent.sampled_outcomes, 128)

    def test_non_root_and_deterministic_actions_delegate_to_controle(self):
        position = contested()
        moves = [(0, 0, 10, 0, 1)]
        agent = RootSampledAB2(samples=8, depth=1, width=7, extra=0, tt_size=100)
        agent.root_key, agent.deadline = position_key(position), None
        with patch.object(AB2Controle, "action_value", return_value=123) as original:
            self.assertEqual(agent.action_value(position, moves, None, 1, -2, 3, 0), 123)
            self.assertEqual(original.call_count, 1)
            other = replace(position, ply=position.ply + 1)
            self.assertEqual(agent.action_value(other, [(0, 0, 10, 1, 0)], None, 1, -2, 3, 0), 123)
            self.assertEqual(original.call_count, 2)

    def test_expired_deadline_produces_legal_fallback(self):
        position = contested()
        bot = RootSampledAB2(samples=8, depth=1, width=7, extra=0, tt_size=100)
        bot.new_game(position, position.to_play, 42)
        moves, fault = safe_choose(bot, position, TurnContext(time.perf_counter() - 1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(position.to_game_state(), moves))
        self.assertEqual(bot.info["depth"], 0)

    def test_rejects_invalid_sample_counts(self):
        for samples in (True, -1, 65, 1.5, "8"):
            with self.subTest(samples=samples), self.assertRaises(ValueError):
                RootSampledAB2(samples=samples)


if __name__ == "__main__":
    unittest.main()
