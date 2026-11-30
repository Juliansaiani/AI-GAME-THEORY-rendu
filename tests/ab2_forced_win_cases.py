"""Regression checks for the root elimination experiment against AB2 Controle."""
from dataclasses import replace
import random
import time
import unittest

from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from agents.ab_variants import position_key
from candidates import supported_turn
from game import Cell
from scripts.ab2.ab2_forced_win import ForcedWinAB2, forced_elimination
from simulator import Position, get_outcome, simulate_turn


class ForcedWinCases(unittest.TestCase):
    def test_split_finds_certain_victory_not_in_baseline_shortlist(self):
        position = Position(3, 4, {(1, 1): Cell(vampires=12),
                                   (0, 1): Cell(werewolves=4), (2, 1): Cell(werewolves=4)})
        control = AB2Controle(depth=1, max_depth=1, width=7, extra=0)
        candidate = ForcedWinAB2(depth=1, max_depth=1, width=7, extra=0)
        for bot in (control, candidate):
            bot.new_game(position, position.to_play, 1)
        old = control.choose_moves(position, TurnContext(None, 200))
        new = candidate.choose_moves(position, TurnContext(None, 200))
        self.assertIsNone(get_outcome(simulate_turn(position, old, None)))
        self.assertEqual(get_outcome(simulate_turn(position, new, None)).winner, 'vampires')
        self.assertEqual(len(new), 2)
        self.assertEqual(new[0][:2], new[1][:2])
        self.assertGreater(candidate.info['forced_root_wins'], 0)

    def test_coordinated_attack_and_stochastic_false_positives(self):
        node = Position(3, 4, {(0, 0): Cell(vampires=4), (0, 2): Cell(vampires=5),
                               (1, 1): Cell(werewolves=6)})
        moves = forced_elimination(node)
        self.assertTrue(supported_turn(node.to_game_state(), moves))
        self.assertEqual(len(moves), 2)
        for seed in range(5):
            self.assertEqual(get_outcome(simulate_turn(node, moves, random.Random(seed))).winner, 'vampires')
        too_weak = replace(node, cells={(0, 0): Cell(vampires=4), (0, 2): Cell(vampires=4),
                                        (1, 1): Cell(werewolves=6)})
        self.assertIsNone(forced_elimination(too_weak))

    def test_impossible_allocation_is_not_a_win(self):
        node = Position(4, 5, {(1, 1): Cell(vampires=6), (0, 1): Cell(werewolves=4),
                               (2, 1): Cell(werewolves=4)})
        self.assertIsNone(forced_elimination(node))
        distant = replace(node, cells={(1, 1): Cell(vampires=50), (4, 3): Cell(werewolves=1)})
        self.assertIsNone(forced_elimination(distant))

    def test_allocation_can_reroute_a_shared_group(self):
        # The first group can attack either target; the second can reach only
        # (1, 2). A greedy assignment of the first group there must be undone.
        node = Position(4, 4, {(1, 1): Cell(vampires=6), (2, 2): Cell(vampires=6),
                               (1, 2): Cell(werewolves=4), (2, 0): Cell(werewolves=4)})
        moves = forced_elimination(node)
        self.assertIsNotNone(moves)
        self.assertEqual(get_outcome(simulate_turn(node, moves, None)).winner, 'vampires')

    def test_random_detected_wins_are_legal_and_guaranteed_in_both_rule_profiles(self):
        rng = random.Random(887)
        detected = 0
        for profile in ('brief', 'server-v3.2.1'):
            for _ in range(250):
                coordinates = rng.sample([(x, y) for x in range(5) for y in range(5)], 7)
                cells = {p: Cell(vampires=rng.randint(2, 18)) for p in coordinates[:4]}
                cells.update({p: Cell(werewolves=rng.randint(1, 8)) for p in coordinates[4:]})
                node = Position(5, 5, cells, rules_profile=profile)
                moves = forced_elimination(node)
                if moves:
                    detected += 1
                    self.assertTrue(supported_turn(node.to_game_state(), moves))
                    for seed in (0, 1, 2):
                        self.assertEqual(get_outcome(simulate_turn(node, moves, random.Random(seed))).winner,
                                         'vampires')
        self.assertGreater(detected, 0)

    def test_disabled_matches_original_and_expiry_is_legal(self):
        node = Position(3, 5, {(0, 0): Cell(vampires=10), (4, 2): Cell(werewolves=10),
                               (2, 1): Cell(humans=3)})
        old = AB2Controle(depth=1, max_depth=2, width=7, extra=0)
        new = ForcedWinAB2(depth=1, max_depth=2, width=7, extra=0, forced_enabled=False)
        for bot in (old, new):
            bot.new_game(node, node.to_play, 10)
        self.assertEqual(old.choose_moves(node, TurnContext(None, 200)),
                         new.choose_moves(node, TurnContext(None, 200)))
        active = ForcedWinAB2(depth=1, width=7, extra=0)
        active.new_game(node, node.to_play, 10)
        moves, fault = safe_choose(active, node, TurnContext(time.perf_counter()-1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), moves))
        self.assertEqual(active.info['depth'], 0)

    def test_finished_game_is_not_an_immediate_attack(self):
        node = Position(3, 4, {(1, 1): Cell(vampires=12),
                               (0, 1): Cell(werewolves=4)}, ply=200)
        bot = ForcedWinAB2(depth=1, width=7, extra=0)
        bot.new_game(node, node.to_play, 1)
        # search() needs the ordinary context setup used by choose_moves.
        bot.deadline, bot.max_plies, bot.stats = None, 200, {'nodes': 0}
        bot.root_key = position_key(node)
        value, moves = bot.search(node, 1, -1000001, 1000001)
        self.assertIsNone(moves)
        self.assertEqual(value, 1000000)


if __name__ == '__main__':
    unittest.main()
