import time
import unittest
from unittest.mock import patch

from agents import TurnContext, safe_choose
from agents.hybrid_root_win import HybridRootWin
from agents.tournament_hybrid import TournamentHybrid
from game import Cell
from simulator import Position, get_outcome, simulate_turn


class RootWinCases(unittest.TestCase):
    def test_guaranteed_split_is_taken_without_search(self):
        p = Position(3, 4, {(1, 1): Cell(vampires=12),
                            (0, 1): Cell(werewolves=4), (2, 1): Cell(werewolves=4)})
        bot = HybridRootWin()
        bot.new_game(p, p.to_play, 10)
        with patch.object(TournamentHybrid, 'choose_moves', side_effect=AssertionError('unneeded search')):
            moves, fault = safe_choose(bot, p, TurnContext(time.perf_counter() + 2, 200))
        self.assertIsNone(fault)
        self.assertEqual(len(moves), 2)
        self.assertEqual(get_outcome(simulate_turn(p, moves, None)).winner, 'vampires')
        self.assertTrue(bot.info['root_win'])

    def test_normal_position_delegates(self):
        p = Position(3, 5, {(0, 0): Cell(vampires=10), (4, 2): Cell(werewolves=10)})
        bot = HybridRootWin()
        sentinel = [(0, 0, 10, 1, 1)]
        def original(self, position, context):
            self.info = {'depth': 1}
            return sentinel
        with patch.object(TournamentHybrid, 'choose_moves', original):
            self.assertEqual(bot.choose_moves(p, TurnContext(None, 200)), sentinel)
        self.assertFalse(bot.info['root_win'])

    def test_expired_deadline_delegates(self):
        p = Position(3, 4, {(1, 1): Cell(vampires=12),
                            (0, 1): Cell(werewolves=4), (2, 1): Cell(werewolves=4)})
        bot = HybridRootWin()
        bot.new_game(p, p.to_play, 1)
        moves, fault = safe_choose(bot, p, TurnContext(time.perf_counter() - 1, 200))
        self.assertIsNone(fault)
        self.assertFalse(bot.info['root_win'])
        self.assertTrue(moves)


if __name__ == '__main__':
    unittest.main()
