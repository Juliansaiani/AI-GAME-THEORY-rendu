"""Regression checks for the previous-depth ordering hint."""
from dataclasses import replace
import unittest
from unittest.mock import patch

from agents import TurnContext
from agents.ab2_controle import AB2Controle
from agents.ab_variants import position_key
from game import Cell
from scripts.ab2.ab2_previous_move import PreviousMoveAB2
from simulator import Position


class PreviousMoveCases(unittest.TestCase):
    def setUp(self):
        self.node = Position(3, 5, {(0, 0): Cell(vampires=10), (4, 2): Cell(werewolves=10),
                                    (2, 1): Cell(humans=3)})

    def test_disabled_matches_unchanged_controle(self):
        control = AB2Controle(depth=1, max_depth=3, width=7, extra=0)
        candidate = PreviousMoveAB2(depth=1, max_depth=3, width=7, extra=0, hints_enabled=False)
        for agent in (control, candidate):
            agent.new_game(self.node, self.node.to_play, 1)
        self.assertEqual(control.choose_moves(self.node, TurnContext(None, 200)),
                         candidate.choose_moves(self.node, TurnContext(None, 200)))
        self.assertEqual(control.info['value'], candidate.info['value'])

    def test_previous_internal_move_only_orders_existing_candidates(self):
        agent = PreviousMoveAB2(depth=1, width=7)
        agent.root_key = position_key(self.node)
        child = replace(self.node, ply=1, to_play='werewolves')
        hint = ((4, 2, 10, 3, 2),)
        agent.previous_moves[position_key(child)] = (2, hint)
        rows = [(0, hint, child)]
        with patch.object(AB2Controle, 'plans', return_value=rows) as original:
            self.assertEqual(agent.plans(child), rows)
            self.assertEqual(original.call_args.kwargs['principal'], hint)
            self.assertEqual(agent.hint_matches, 1)
            agent.plans(self.node)
            self.assertIsNone(original.call_args.kwargs['principal'])

    def test_same_fixed_depth_search_value_as_controle(self):
        control = AB2Controle(depth=3, max_depth=3, width=4, extra=0)
        candidate = PreviousMoveAB2(depth=3, max_depth=3, width=4, extra=0)
        for agent in (control, candidate):
            agent.new_game(self.node, self.node.to_play, 1)
            agent.choose_moves(self.node, TurnContext(None, 200))
        self.assertEqual(control.info['value'], candidate.info['value'])
        self.assertGreater(candidate.info['hint_saved'], 0)


if __name__ == '__main__':
    unittest.main()
