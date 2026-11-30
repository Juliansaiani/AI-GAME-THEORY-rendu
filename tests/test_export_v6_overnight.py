import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.ab2.compare_v6_ab2_varied import AB2, V6, make_maps
from scripts.export_v6_examples import map_digest
from scripts.export_v6_overnight import prepare


class OvernightExportTests(unittest.TestCase):
    def create(self, folder, *, overlap=False, games=48):
        root = Path(folder)
        campaign = root / "campaign"
        campaign.mkdir()
        maps = make_maps(20261222, 2)
        jobs = [{"map": position.to_dict()} for _, position in maps for _ in range(4)]
        plan = {"agents": [V6, AB2], "jobs": jobs, "varied_source_sha256": {"v6": "hash"}}
        (campaign / "manifest.json").write_text(json.dumps({"plan": plan}), encoding="utf-8")
        baseline = root / "old.json"
        baseline.write_text(json.dumps({"training_maps": [map_digest(maps[0][1].to_dict())] if overlap else [],
                                        "validation_maps": []}), encoding="utf-8")
        results = {i: {"a_stats": {"faults": [], "timeouts": 0},
                       "b_stats": {"faults": [], "timeouts": 0}} for i in range(games)}
        return campaign, baseline, results

    def test_checks_complete_set_and_writes_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            campaign, baseline, results = self.create(tmp)
            output = Path(tmp) / "examples.jsonl"
            def mock_export(folder, destination):
                destination.write_text("example\n", encoding="utf-8")
                return 48, 70, 12
            with patch("scripts.export_v6_overnight.read_games", return_value=results), \
                    patch("scripts.export_v6_overnight.export", side_effect=mock_export):
                meta = prepare(campaign, output, baseline, "ab2")
            self.assertEqual(meta["games"], 48)
            self.assertEqual(meta["maps"], 12)
            self.assertEqual(meta["varied_source_sha256"], {"v6": "hash"})
            self.assertTrue(output.with_suffix(".jsonl.metadata.json").exists())

    def test_rejects_incomplete_overlapping_and_wrong_opponent(self):
        for mode in ("incomplete", "overlap", "opponent"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                campaign, baseline, results = self.create(tmp, overlap=mode == "overlap",
                                                          games=47 if mode == "incomplete" else 48)
                with patch("scripts.export_v6_overnight.read_games", return_value=results):
                    with self.assertRaises(ValueError):
                        prepare(campaign, Path(tmp) / "output", baseline, "v5" if mode == "opponent" else "ab2")


if __name__ == "__main__":
    unittest.main()
