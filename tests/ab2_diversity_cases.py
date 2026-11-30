"""Behavior tests run against the real Controle branch in isolation."""
from dataclasses import replace
import time
import unittest
from unittest.mock import patch

from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from agents.ab_variants import position_key, signature
from candidates import supported_turn
from game import Cell
from scripts.ab2.ab2_root_diversity import RootDiverseAB2, roles
from simulator import Position, simulate_turn


def board():
    return Position(5, 7, {(0, 0): Cell(vampires=10), (0, 3): Cell(vampires=6),
                           (6, 4): Cell(werewolves=10), (4, 0): Cell(humans=3)})


class DiversityCases(unittest.TestCase):
    def test_zero_slots_matches_controle(self):
        for position in (board(), replace(board(), to_play='werewolves')):
            bots = [AB2Controle(depth=1, max_depth=2, width=7, extra=0),
                    RootDiverseAB2(depth=1, max_depth=2, width=7, extra=0, diversity_slots=0)]
            for bot in bots:
                bot.new_game(position, position.to_play, 13)
            moves = [bot.choose_moves(position, TurnContext(None, 200)) for bot in bots]
            self.assertEqual(moves[0], moves[1])
            self.assertEqual(bots[0].info['value'], bots[1].info['value'])

    def test_promotes_missing_coordinated_and_split_candidates(self):
        node = board()
        bot = RootDiverseAB2(depth=1, width=3, diversity_slots=2)
        bot.root_key, bot.deadline, bot.max_plies = position_key(node), None, 200
        singles = [[(0, 0, 10, 1, 0)], [(0, 0, 10, 1, 1)], [(0, 3, 6, 1, 3)]]
        coordinated = [(0, 0, 10, 1, 0), (0, 3, 6, 1, 3)]
        split = [(0, 0, 4, 1, 0), (0, 0, 6, 1, 1)]
        rows = [(10-i, signature(move), simulate_turn(node, move, None))
                for i, move in enumerate(singles)]
        with patch.object(AB2Controle, '_plans', return_value=rows), \
             patch('scripts.ab2.ab2_root_diversity.generate_candidates', return_value=[*singles, coordinated, split]):
            selected = bot._plans(node)
        self.assertEqual(len(selected), 3)
        self.assertIn(rows[0], selected)
        self.assertIn(signature(coordinated), [row[1] for row in selected])
        self.assertIn(signature(split), [row[1] for row in selected])
        self.assertTrue(all(supported_turn(node.to_game_state(), row[1]) for row in selected))
        self.assertEqual(roles(coordinated), (True, False))
        self.assertEqual(roles(split), (False, True))

    def test_expired_deadline_uses_legal_fallback(self):
        node = board()
        bot = RootDiverseAB2(depth=1, width=7)
        bot.new_game(node, node.to_play, 42)
        moves, fault = safe_choose(bot, node, TurnContext(time.perf_counter()-1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), moves))
        self.assertEqual(bot.info['depth'], 0)

    def test_invalid_configuration(self):
        for slots in (-1, 7, True):
            with self.assertRaises(ValueError):
                RootDiverseAB2(width=7, diversity_slots=slots)


if __name__ == '__main__':
    unittest.main()
