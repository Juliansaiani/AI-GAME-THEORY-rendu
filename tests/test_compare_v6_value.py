import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from dataclasses import replace
from unittest.mock import patch

from agents import TurnContext
from scripts.compare_v6_value import ValueMCTSAgent, comparison_plan
from scripts.export_v6_examples import map_digest
from mapgen import generate_maps
from simulator import Position
from tests.test_benchmark_v6_value import dummy_model
from tests.test_train_v6_value import sample_state


def save_model(folder, *, training_maps=(), validation_maps=()):
    path = Path(folder) / "model.json"
    payload = dummy_model()
    payload.update(training_maps=list(training_maps), validation_maps=list(validation_maps))
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


class ValueAgentTests(unittest.TestCase):
    def test_leaf_blends_correct_perspective_and_exact_terminal(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = ValueMCTSAgent(str(save_model(tmp)), weight=0.25)
            position = Position.from_dict(sample_state())
            with patch("scripts.mcts_v6.agent.EndgameMCTSAgent.leaf_value", return_value=0.4):
                # Dummy model is (loss, draw, win) = (1/6, 2/6, 3/6).
                self.assertAlmostEqual(agent.leaf_value(position, "vampires", max_plies=200),
                                       .75 * .4 + .25 / 3)
                self.assertAlmostEqual(agent.leaf_value(position, "werewolves", max_plies=200),
                                       .75 * .4 - .25 / 3)
                self.assertEqual(agent.leaf_value(replace(position, ply=200), "vampires", max_plies=200), 1)
            self.assertEqual(agent.value_evaluations, 2)

    def test_zero_weight_and_missing_cap_do_not_call_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = ValueMCTSAgent(str(save_model(tmp)), weight=0)
            position = Position.from_dict(sample_state())
            with patch.object(agent.model, "predict", side_effect=AssertionError("network called")):
                with patch("scripts.mcts_v6.agent.EndgameMCTSAgent.leaf_value", return_value=0.4):
                    self.assertEqual(agent.leaf_value(position, "vampires", max_plies=200), .4)
                    agent.weight = .25
                    self.assertEqual(agent.leaf_value(position, "vampires", max_plies=None), .4)
            with self.assertRaises(TimeoutError):
                agent.leaf_value(position, "vampires", deadline=time.perf_counter()-1, max_plies=200)

    def test_inference_past_deadline_discards_iteration(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = ValueMCTSAgent(str(save_model(tmp)))
            position = Position.from_dict(sample_state())
            with patch("scripts.mcts_v6.agent.EndgameMCTSAgent.leaf_value", return_value=0.4):
                with patch("scripts.compare_v6_value.check_deadline", side_effect=[None, None, TimeoutError]):
                    with self.assertRaises(TimeoutError):
                        agent.leaf_value(position, "vampires", deadline=1, max_plies=200)
            self.assertEqual(agent.value_evaluations, 0)

    def test_search_uses_network_and_returns_a_legal_turn(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = ValueMCTSAgent(str(save_model(tmp)), iterations=4, rollout_depth=0)
            position = Position.from_dict(sample_state())
            agent.new_game(position, position.to_play, 42)
            moves = agent.choose_moves(position, TurnContext(None, 200))
            position.to_game_state().validate_moves(moves)
            self.assertGreater(agent.info["value_evaluations"], 0)
            self.assertFalse(agent.info["fallback"])

    def test_plan_excludes_seen_exact_maps_and_fingerprints_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_model(tmp)
            plan = comparison_plan(path, iterations=1, workers=1)
            self.assertEqual(len(plan["jobs"]), 32)
            self.assertEqual(len({job["map_name"] for job in plan["jobs"]}), 8)
            self.assertEqual({job["a_species"] for job in plan["jobs"]}, {"vampires", "werewolves"})
            self.assertEqual({job["first"] for job in plan["jobs"]}, {"vampires", "werewolves"})
            self.assertIn(plan["model_sha256"], plan["agents"][0])
            first = generate_maps(2, family="small", split="test", seed=20261201)[0][1]
            save_model(tmp, validation_maps=[map_digest(first.to_dict())])
            with self.assertRaisesRegex(ValueError, "matches a training or validation map"):
                comparison_plan(path, iterations=1, workers=1)

    def test_spawn_workers_complete_and_resume(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            model = save_model(tmp)
            checkpoint = Path(tmp) / "campaign"
            command = [sys.executable, "-B", str(root / "scripts/compare_v6_value.py"),
                       "--model", str(model), "--checkpoint", str(checkpoint),
                       "--workers", "2", "--iterations", "1", "--move-time", "0",
                       "--margin", "0", "--max-plies", "4", "--max-games", "2"]
            for expected in (2, 4):
                result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=90)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                report = json.loads((checkpoint / "report.json").read_text())
                self.assertEqual(report["completed_games"], expected)
                for game in report["games"]:
                    self.assertEqual(game["a_stats"]["faults"], [])
                    self.assertEqual(game["b_stats"]["faults"], [])


if __name__ == "__main__":
    unittest.main()
