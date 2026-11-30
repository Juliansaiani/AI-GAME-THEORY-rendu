import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.ab2.compare_v6_ab2_varied import make_maps
from scripts.ab2.compare_v6_nn_ab2 import build_plan, summarize
from scripts.export_v6_examples import map_digest
from tests.test_compare_v6_value_fast import random_payload


class MatchedCampaignTests(unittest.TestCase):
    def test_same_conditions_and_reject_seen_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model = root / "model.json"
            payload = random_payload()
            model.write_text(json.dumps(payload), encoding="utf-8")
            options = dict(workers=1, iterations=1, opponent="mcts-v5:iterations=1")
            baseline = build_plan(model, root / "baseline", version="v6", **options)
            candidate = build_plan(model, root / "candidate", version="network", **options)
            self.assertEqual(len(baseline["jobs"]), 96)
            for x, y in zip(baseline["jobs"], candidate["jobs"]):
                for key in ("map", "map_name", "a_species", "first", "round", "seed", "settings"):
                    self.assertEqual(x[key], y[key])
            target = make_maps(20261230, 4)[0][1]
            payload["validation_maps"] = [map_digest(target.to_dict())]
            model.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly matches"):
                build_plan(model, root / "candidate", version="network", **options)

    def test_spawn_campaigns_and_paired_summary(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            temp = Path(tmp)
            model = temp / "model.json"
            model.write_text(json.dumps(random_payload()), encoding="utf-8")
            for version in ("v6", "network"):
                cmd = [sys.executable, "-B", str(root / "scripts/ab2/compare_v6_nn_ab2.py"),
                       "--model", str(model), "--checkpoint", str(temp / version), "--version", version,
                       "--opponent", "mcts-v5:iterations=1", "--workers", "2", "--per-family", "1",
                       "--iterations", "1", "--move-time", "0", "--margin", "0", "--max-plies", "4"]
                result = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=90)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(json.loads((temp / version / "report.json").read_text())["completed_games"], 24)
            text = summarize(temp / "v6", temp / "network")
            self.assertIn("| all | 24 |", text)
            self.assertIn("| asymmetric | 12 |", text)
            manifest = temp / "network" / "manifest.json"
            data = json.loads(manifest.read_text())
            data["plan"]["model_sha256"] = "changed"
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(temp / "v6", temp / "network")


if __name__ == "__main__":
    unittest.main()
