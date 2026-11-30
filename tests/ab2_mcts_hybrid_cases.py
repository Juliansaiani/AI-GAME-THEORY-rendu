"""Regression checks for the AB2 and MCTS root-proposal hybrid."""
import time
import unittest
from unittest.mock import patch

from agents import TurnContext, safe_choose
from agents.ab2_controle import AB2Controle
from agents.ab_variants import position_key, signature
from candidates import supported_turn
from game import Cell
from scripts.ab2.ab2_mcts_hybrid import AB2MCTSProposal
from simulator import Position, simulate_turn


class HybridCases(unittest.TestCase):
    def setUp(self):
        self.node = Position(5, 7, {(1, 1): Cell(vampires=10), (6, 4): Cell(werewolves=10),
                                    (3, 0): Cell(humans=3)})

    def test_zero_fraction_matches_original(self):
        config = dict(depth=1, max_depth=2, width=7, extra=0)
        original, hybrid = AB2Controle(**config), AB2MCTSProposal(mcts_fraction=0, **config)
        for agent in (original, hybrid):
            agent.new_game(self.node, self.node.to_play, 11)
        self.assertEqual(original.choose_moves(self.node, TurnContext(None, 200)),
                         hybrid.choose_moves(self.node, TurnContext(None, 200)))
        self.assertEqual(original.info['value'], hybrid.info['value'])
        self.assertFalse(hybrid.info['mcts_attempted'])

    def test_novel_legal_proposal_adds_one_without_removing_originals(self):
        node = self.node
        hybrid = AB2MCTSProposal(depth=1, width=7)
        hybrid.root_key, hybrid.deadline, hybrid.max_plies = position_key(node), None, 200
        initial = [[(1, 1, 10, 0, 0)], [(1, 1, 10, 0, 1)]]
        proposal = [(1, 1, 10, 2, 1)]
        rows = [(10-i, signature(m), simulate_turn(node, m, None)) for i, m in enumerate(initial)]
        hybrid.proposal = signature(proposal)
        with patch.object(AB2Controle, '_plans', return_value=rows):
            result = hybrid._plans(node)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[:2], rows)
        self.assertEqual(result[-1][1], signature(proposal))
        self.assertEqual(hybrid.proposal_added, 1)
        hybrid.proposal = rows[0][1]
        with patch.object(AB2Controle, '_plans', return_value=rows):
            self.assertEqual(hybrid._plans(node), rows)

    def test_mcts_fallback_is_not_added(self):
        node = self.node
        hybrid = AB2MCTSProposal(depth=1, max_depth=1, width=7)
        hybrid.new_game(node, node.to_play, 7)
        def fake(position, context):
            hybrid.proposer.info = {'iterations': 0, 'fallback': True}
            return [(1, 1, 10, 2, 1)]
        with patch.object(hybrid.proposer, 'choose_moves', side_effect=fake):
            result, fault = safe_choose(hybrid, node, TurnContext(time.perf_counter()+1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), result))
        self.assertTrue(hybrid.info['mcts_attempted'])
        self.assertTrue(hybrid.info['mcts_fallback'])
        self.assertEqual(hybrid.info['proposal_added'], 0)

    def test_nonfallback_proposal_reaches_real_root_search(self):
        node = self.node
        hybrid = AB2MCTSProposal(depth=1, max_depth=1, width=7)
        hybrid.new_game(node, node.to_play, 7)
        initial = [[(1, 1, 10, 0, 0)], [(1, 1, 10, 0, 1)]]
        proposal = [(1, 1, 10, 2, 1)]
        rows = [(10-i, signature(m), simulate_turn(node, m, None)) for i, m in enumerate(initial)]
        def fake(position, context):
            hybrid.proposer.info = {'iterations': 20, 'fallback': False}
            return proposal
        with patch.object(hybrid.proposer, 'choose_moves', side_effect=fake), \
             patch.object(AB2Controle, '_plans', return_value=rows):
            result, fault = safe_choose(hybrid, node, TurnContext(time.perf_counter()+1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), result))
        self.assertEqual(hybrid.info['mcts_iterations'], 20)
        self.assertEqual(hybrid.info['proposal_added'], 1)
        self.assertEqual(hybrid.info['depth'], 1)

    def test_expired_deadline_keeps_legal_fallback(self):
        node = self.node
        hybrid = AB2MCTSProposal(depth=1, width=7)
        hybrid.new_game(node, node.to_play, 2)
        result, fault = safe_choose(hybrid, node, TurnContext(time.perf_counter()-1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(node.to_game_state(), result))
        self.assertEqual(hybrid.info['depth'], 0)
        self.assertFalse(hybrid.info['mcts_attempted'])

    def test_rejects_invalid_budget(self):
        for fraction in (-1, .51, float('nan'), True):
            with self.assertRaises(ValueError):
                AB2MCTSProposal(mcts_fraction=fraction)


if __name__ == '__main__':
    unittest.main()
