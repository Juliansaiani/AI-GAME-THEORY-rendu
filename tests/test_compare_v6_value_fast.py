from dataclasses import replace
from hashlib import sha256
import json
import random
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from agents import TurnContext
from game import Cell
from mapgen import generate_maps
from scripts.benchmark_v6_value import ValueModel
from scripts.compare_v6_value_fast import FastValueModel, FastValueMCTSAgent, comparison_plan
from simulator import Position
from tests.test_benchmark_v6_value import dummy_model


def random_payload():
    rng = random.Random(51)
    model = dummy_model()
    for name, values in model["parameters"].items():
        if name.endswith("weight"):
            model["parameters"][name] = [[rng.uniform(-1, 1) for _ in row] for row in values]
        else:
            model["parameters"][name] = [rng.uniform(-1, 1) for _ in values]
    count = model["feature_count"]
    model["normalization"] = {"mean": [rng.uniform(-1, 1) for _ in range(count)],
                              "scale": [rng.uniform(.1, 2) for _ in range(count)]}
    model.update(training_maps=[], validation_maps=[])
    return model


class FastValueTests(unittest.TestCase):
    def test_predictions_match_original_across_sizes_and_game_states(self):
        payload = random_payload()
        original, fast = ValueModel(payload), FastValueModel(payload)
        checked = 0
        for family in ("small", "medium", "large"):
            for _, position in generate_maps(20, family=family, split="test", seed=21):
                # Include both perspectives, varied game clock, and multiple groups.
                for species in ("vampires", "werewolves"):
                    for ply in (0, 90, 199):
                        current = replace(position, to_play=species, ply=ply)
                        state = current.to_dict()
                        expected = original.predict(state, 200)
                        actual = fast.predict(state, 200)
                        for a, b in zip(actual, expected):
                            self.assertAlmostEqual(a, b, places=12)
                        checked += 1
        self.assertEqual(checked, 360)
        # Adjacent groups, multiple sources, and an empty village set.
        position = Position(5, 6, {(0, 0): Cell(vampires=4), (1, 0): Cell(vampires=3),
                                   (2, 0): Cell(werewolves=8), (5, 4): Cell(werewolves=2)}, ply=190)
        for a, b in zip(original.predict(position.to_dict(), 200), fast.predict(position.to_dict(), 200)):
            self.assertAlmostEqual(a, b, places=12)

    def test_agent_uses_fast_model_in_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.json"
            path.write_text(json.dumps(random_payload()), encoding="utf-8")
            agent = FastValueMCTSAgent(str(path), iterations=4, rollout_depth=0,
                                      model_sha256=sha256(path.read_bytes()).hexdigest())
            position = generate_maps(1, family="small", seed=12)[0][1]
            agent.new_game(position, position.to_play, 42)
            moves = agent.choose_moves(position, TurnContext(None, 200))
            position.to_game_state().validate_moves(moves)
            self.assertGreater(agent.info["value_evaluations"], 0)
            self.assertEqual(agent.info["version"], "v6-value-fast")

    def test_plan_rejects_changed_model_and_has_balanced_games(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.json"
            path.write_text(json.dumps(random_payload()), encoding="utf-8")
            plan = comparison_plan(path, opponent="network", workers=1, iterations=2)
            self.assertEqual(len(plan["jobs"]), 32)
            self.assertIn("mcts-v6-value-experiment", plan["agents"][1])
            with self.assertRaisesRegex(ValueError, "differs"):
                FastValueMCTSAgent(str(path), model_sha256="bad")

    def test_spawn_workers_and_checkpoint_resume(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            model, checkpoint = Path(tmp) / "model.json", Path(tmp) / "campaign"
            model.write_text(json.dumps(random_payload()), encoding="utf-8")
            cmd = [sys.executable, "-B", str(root / "scripts/compare_v6_value_fast.py"),
                   "--model", str(model), "--checkpoint", str(checkpoint), "--opponent", "network",
                   "--workers", "2", "--iterations", "1", "--move-time", "0", "--margin", "0",
                   "--max-plies", "4", "--max-games", "2"]
            for expected in (2, 4):
                run = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=90)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                report = json.loads((checkpoint / "report.json").read_text(encoding="utf-8"))
                self.assertEqual(report["completed_games"], expected)
                self.assertTrue(all(not game[side]["faults"] for game in report["games"]
                                    for side in ("a_stats", "b_stats")))


if __name__ == "__main__":
    unittest.main()
