import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.ab2.compare_v6_ab2_varied import make_maps
from scripts.compare_v6_night_eval import plan_for
from scripts.export_v6_examples import map_digest
from tests.test_compare_v6_value_fast import random_payload


class NightEvaluationTests(unittest.TestCase):
    def test_plan_has_both_map_types_and_rejects_training_overlap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.json"
            payload = random_payload()
            path.write_text(json.dumps(payload), encoding="utf-8")
            plan = plan_for(path, Path(tmp) / "campaign", workers=1, iterations=1)
            self.assertEqual(len(plan["jobs"]), 48)
            self.assertEqual(sum(j["map_name"].startswith("asymmetric-") for j in plan["jobs"]), 24)
            first = make_maps(20261224, 2)[0][1]
            payload["training_maps"] = [map_digest(first.to_dict())]
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "matches a training"):
                plan_for(path, Path(tmp) / "campaign", workers=1)

    def test_spawn_evaluation_saves_candidate_breakdown(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            model, checkpoint = Path(tmp) / "model.json", Path(tmp) / "campaign"
            model.write_text(json.dumps(random_payload()), encoding="utf-8")
            cmd = [sys.executable, "-B", str(root / "scripts/compare_v6_night_eval.py"),
                   "--model", str(model), "--checkpoint", str(checkpoint), "--workers", "2",
                   "--per-family", "1", "--iterations", "1", "--move-time", "0", "--margin", "0",
                   "--max-plies", "4", "--max-games", "2"]
            result = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads((checkpoint / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["completed_games"], 2)
            self.assertIn("scores are for the neural candidate", (checkpoint / "breakdown.md").read_text())
            self.assertTrue(all(not game[side]["faults"] for game in report["games"]
                                for side in ("a_stats", "b_stats")))


if __name__ == "__main__":
    unittest.main()
