import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.ab2.compare_v6_ab2_varied import make_maps, point_symmetric, comparison_plan
from scripts.export_v6_examples import export, map_digest
from simulator import get_outcome


class VariedMapsTests(unittest.TestCase):
    def test_maps_have_diverse_symmetry_sizes_and_equal_starting_populations(self):
        maps = make_maps()
        self.assertEqual(len(maps), 24)
        self.assertEqual(len({map_digest(p.to_dict()) for _, p in maps}), 24)
        for name, position in maps:
            with self.subTest(name=name):
                self.assertEqual(point_symmetric(position), name.startswith("symmetric-"))
                vamp = [c.vampires for c in position.cells.values() if c.vampires]
                wolf = [c.werewolves for c in position.cells.values() if c.werewolves]
                self.assertEqual(len(vamp), 1)
                self.assertEqual(vamp, wolf)
                self.assertTrue(any(c.humans for c in position.cells.values()))
                self.assertLessEqual(sum(c.humans + c.vampires + c.werewolves
                                         for c in position.cells.values()), 255)
                self.assertIsNone(get_outcome(position))
        self.assertEqual([(n, p.to_dict()) for n, p in maps],
                         [(n, p.to_dict()) for n, p in make_maps()])

    def test_role_balance_and_source_fingerprints(self):
        plan = comparison_plan("unused-checkpoint", opponent="mcts-v5:iterations=1", workers=1)
        self.assertEqual(len(plan["jobs"]), 96)
        self.assertIn("scripts/mcts_v6/agent.py", plan["varied_source_sha256"])
        for name in {j["map_name"] for j in plan["jobs"]}:
            jobs = [j for j in plan["jobs"] if j["map_name"] == name]
            self.assertEqual(len(jobs), 4)
            self.assertEqual(len({(j["a_species"], j["first"]) for j in jobs}), 4)

    def test_spawn_resume_traces_and_replay(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / "campaign"
            cmd = [sys.executable, "-B", str(root / "scripts/ab2/compare_v6_ab2_varied.py"),
                   "--checkpoint", str(checkpoint), "--agent", "mcts-v6:iterations=1",
                   "--opponent", "mcts-v5:iterations=1", "--workers", "2", "--per-family", "1",
                   "--max-plies", "4", "--move-time", "0", "--margin", "0", "--max-games", "2"]
            for expected in (2, 4):
                result = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=90)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                report = json.loads((checkpoint / "report.json").read_text(encoding="utf-8"))
                self.assertEqual(report["completed_games"], expected)
                self.assertTrue((checkpoint / "breakdown.md").exists())
                for game in report["games"]:
                    self.assertTrue(Path(game["trace_file"]).is_file())
                    self.assertEqual(game["a_stats"]["faults"], [])
                    self.assertEqual(game["b_stats"]["faults"], [])
            games, decisions, maps = export(checkpoint, Path(tmp) / "examples.jsonl")
            self.assertEqual(games, 4)
            self.assertGreater(decisions, 0)
            self.assertEqual(maps, 1)


if __name__ == "__main__":
    unittest.main()
