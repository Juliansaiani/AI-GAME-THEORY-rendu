"""Validate the existing Controle quiescence configuration on its real branch."""
import unittest
from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from candidates import supported_turn
from game import Cell
from simulator import Position


class TacticalScreenCases(unittest.TestCase):
    def test_quiescence_actually_searches_tactical_nodes(self):
        node = Position(4, 5, {(0, 0): Cell(vampires=10), (1, 0): Cell(werewolves=2),
                               (4, 3): Cell(werewolves=2), (0, 3): Cell(humans=3)})
        agent = AB2Controle(depth=1, max_depth=1, width=7, extra=0,
                            tactical=True, qdepth=1, qwidth=2)
        agent.new_game(node, node.to_play, 17)
        moves, fault = safe_choose(agent, node, TurnContext(None, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), moves))
        self.assertTrue(agent.features.quiescence)
        self.assertGreater(agent.info['qnodes'], 0)
        self.assertEqual(agent.info['depth'], 1)


if __name__ == '__main__':
    unittest.main()
