import json
import time
import unittest
from dataclasses import replace
from pathlib import Path
from agents import TurnContext, make_agent, safe_choose
from agents.ab2_risk import uncertain_combat
from agents.ab_variants import exact_successors, signature
from candidates import supported_turn
from game import Cell, distance
from simulator import Position, get_outcome, opponent, simulate_turn

CASES = json.loads((Path(__file__).parent / "fixtures/ab2_control_cases.json").read_text())

class ControleTests(unittest.TestCase):
    def pick(self, board, name="ab2controle", depth=2, **params):
        spec = f"{name}:depth={depth},max_depth=24,width=7,extra=0"
        for key, value in params.items():
            spec += f",{key}={value!r}"
        agent = make_agent(spec)
        moves, fault = safe_choose(agent, board, TurnContext(None, 200))
        self.assertIsNone(fault)
        return agent, moves

    def test_equal_armies_choose_available_quiet_retreat(self):
        for name in ("risktie-2026212105", "replies-2026212106"):
            board = Position.from_dict(CASES[name])
            control, moves = self.pick(board)
            reference, _ = self.pick(board, "ab2risktie")
            self.assertEqual(control.info["value"], reference.info["value"])
            self.assertFalse(uncertain_combat(board, moves))
            child = simulate_turn(board, moves, None)
            own = [q for q, c in child.cells.items() if getattr(c, board.to_play)]
            enemy = [q for q, c in child.cells.items() if getattr(c, opponent(board.to_play))]
            self.assertGreaterEqual(min(distance(q, r) for q in own for r in enemy), 2)

    def test_better_searched_attack_remains_preferred(self):
        board = Position.from_dict(CASES["risktie-2026212103"])
        agent, moves = self.pick(board)
        self.assertEqual(moves, [(0, 4, 52, 1, 3)])
        self.assertGreater(agent.info["value"], 100000)

    def test_losing_army_keeps_its_gamble(self):
        board = Position.from_dict(CASES["risktie-2026212106"])
        control, moves = self.pick(board)
        reference, old_moves = self.pick(board, "ab2risktie")
        self.assertEqual(moves, old_moves)
        self.assertEqual(control.info["value"], reference.info["value"])

    def test_guaranteed_joint_elimination_is_preserved(self):
        board = Position(3, 3, {(0, 0): Cell(vampires=3), (0, 2): Cell(vampires=3),
                                (1, 1): Cell(werewolves=4)}, ply=190)
        _, moves = self.pick(board)
        child = simulate_turn(board, moves, None)
        self.assertEqual(get_outcome(child).winner, "vampires")

    def test_both_switches_off_match_reference(self):
        for name in ("isolated-20", "risktie-2026212105", "risktie-2026212103"):
            board = Position.from_dict(CASES[name])
            control, moves = self.pick(board, risk_ties=False, group_cover=False)
            reference, old_moves = self.pick(board, "ab2risktie")
            self.assertEqual(moves, old_moves)
            self.assertEqual(control.info["value"], reference.info["value"])

    def test_isolated_group_has_several_destinations(self):
        board = Position.from_dict(CASES["isolated-20"])
        agent, _ = self.pick(board, depth=3)
        rows = agent.plans(board)
        destinations = {move[3:] for _, moves, _ in rows for move in moves if move[:3] == (1, 10, 4)}
        self.assertGreaterEqual(len(destinations), 2)
        self.assertLessEqual(len(rows), 7)
        self.assertEqual(len({moves for _, moves, _ in rows}), len(rows))
        for _, moves, _ in rows:
            self.assertTrue(supported_turn(board.to_game_state(), moves))

    def test_group_switch_off_preserves_old_candidates(self):
        board = Position.from_dict(CASES["isolated-20"])
        control, _ = self.pick(board, risk_ties=False, group_cover=False)
        reference, _ = self.pick(board, "ab2risktie")
        new = {moves for _, moves, _ in control.plans(board)}
        old = {moves for _, moves, _ in reference.plans(board)}
        self.assertEqual(new, old)

    def test_humans_leave_group_coverage_disabled(self):
        board = Position(5, 7, {(0, 1): Cell(vampires=2), (0, 3): Cell(vampires=8),
                               (5, 3): Cell(werewolves=8), (3, 0): Cell(humans=3)})
        control, moves = self.pick(board, risk_ties=False)
        reference, old_moves = self.pick(board, "ab2risktie")
        self.assertIsNone(control.watched_group)
        self.assertEqual(moves, old_moves)
        self.assertEqual(control.info["value"], reference.info["value"])

    def test_species_swap_keeps_safe_retreat(self):
        board = Position.from_dict(CASES["risktie-2026212105"])
        cells = {q: Cell(humans=c.humans, vampires=c.werewolves, werewolves=c.vampires)
                 for q, c in board.cells.items()}
        other = replace(board, cells=cells, to_play=opponent(board.to_play))
        _, moves = self.pick(other)
        self.assertFalse(uncertain_combat(other, moves))

    def test_value_matches_unpruned_selected_tree(self):
        board = Position(4, 5, {(0, 0): Cell(vampires=2), (0, 2): Cell(vampires=4),
                               (3, 1): Cell(werewolves=4)}, ply=180)
        agent, _ = self.pick(board)
        def oracle(node, depth):
            if depth == 0 or get_outcome(node, max_plies=200) is not None:
                return agent.leaf(node)
            values = []
            for _, moves, _ in agent.plans(node):
                value = 0
                for probability, child in exact_successors(node, moves):
                    value += probability * -oracle(child, depth - 1)
                values.append(value)
            return max(values)
        self.assertAlmostEqual(agent.info["value"], oracle(board, 2), places=4)

    def test_reused_cache_keeps_the_safe_choice(self):
        board = Position.from_dict(CASES["risktie-2026212105"])
        agent, moves = self.pick(board)
        again, fault = safe_choose(agent, board, TurnContext(None, 200))
        self.assertIsNone(fault)
        self.assertEqual(moves, again)

    def test_expired_budget_returns_a_legal_turn(self):
        board = Position.from_dict(CASES["isolated-20"])
        agent = make_agent("ab2controle:width=7,extra=0")
        moves, fault = safe_choose(agent, board, TurnContext(time.perf_counter() - 1, 200))
        self.assertIsNone(fault)
        self.assertTrue(supported_turn(board.to_game_state(), moves))

if __name__ == "__main__":
    unittest.main()
