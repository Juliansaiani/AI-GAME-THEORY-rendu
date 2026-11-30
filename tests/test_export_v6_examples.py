import copy
import random
import unittest

from game import Cell
from scripts.export_v6_examples import examples_for_game, map_digest
from simulator import Position, get_outcome, simulate_turn


def example_game():
    initial = Position(3, 3, {(0, 0): Cell(vampires=10), (1, 0): Cell(werewolves=5)})
    moves = [[0, 0, 10, 1, 0]]
    final = simulate_turn(initial, moves, random.Random(7))
    outcome = get_outcome(final, max_plies=200)
    job = dict(i=0, j=1, a="ab2controle", b="mcts-v6:iterations=32", round=0,
               map_name="example", map=initial.to_dict(), a_species="werewolves",
               first="vampires", seed=7, settings={"max_plies": 200, "move_time": 0, "margin": 0})
    result = {key: job[key] for key in ("i", "j", "map_name", "round", "a_species", "first", "seed")}
    result.update(winner=outcome.winner, termination=outcome.reason, plies=final.ply,
                  final_populations={name: sum(getattr(c, name) for c in final.cells.values())
                                     for name in ("vampires", "werewolves")},
                  a_stats={"timeouts": 0, "faults": []}, b_stats={"timeouts": 0, "faults": []})
    trace = {"job": copy.deepcopy(job), "result": copy.deepcopy(result), "turns": [
        {"position": initial.to_dict(), "moves": moves, "fault": None,
         "info": {"version": "v6", "fallback": False, "iterations": 32}, "wall_seconds": 0.1}]}
    return job, result, trace


class ExportTests(unittest.TestCase):
    def test_replay_and_outcome_are_from_actor_perspective(self):
        job, result, trace = example_game()
        record, = examples_for_game(job, result, trace, "source")
        self.assertEqual(record["value_target"], 1)
        self.assertEqual(record["state"]["to_play"], "vampires")
        self.assertEqual(record["policy_target_kind"], "chosen_move_only")
        self.assertEqual(record["search_iterations"], 32)

    def test_fallback_and_faults_not_treated_as_training_moves(self):
        job, result, trace = example_game()
        trace["turns"][0]["info"]["fallback"] = True
        self.assertEqual(examples_for_game(job, result, trace, "source"), [])
        result["b_stats"]["timeouts"] = 1
        with self.assertRaisesRegex(ValueError, "fault or timeout"):
            examples_for_game(job, result, trace, "source")

    def test_tampering_and_truncation_are_rejected(self):
        job, result, trace = example_game()
        trace["turns"][0]["moves"] = [[0, 0, 1, 2, 2]]
        with self.assertRaises(ValueError):
            examples_for_game(job, result, trace, "source")
        job, result, trace = example_game()
        trace["turns"] = []
        with self.assertRaisesRegex(ValueError, "completed game result"):
            examples_for_game(job, result, trace, "source")

    def test_first_player_does_not_change_exact_map_identity(self):
        job, _, _ = example_game()
        different_first = job["map"] | {"to_play": "werewolves", "ply": 10}
        self.assertEqual(map_digest(job["map"]), map_digest(different_first))


if __name__ == "__main__":
    unittest.main()
