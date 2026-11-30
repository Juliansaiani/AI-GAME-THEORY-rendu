import json
import math
from pathlib import Path
import tempfile
import unittest

from scripts.train_v6_value import features, load_records, split_maps


def sample_state():
    return {"schema_version": 1, "rows": 5, "columns": 7, "to_play": "vampires", "ply": 8,
            "rules_profile": "server-v3.2.1",
            "cells": [[0, 0, 0, 8, 0], [2, 1, 4, 0, 0], [4, 3, 0, 0, 5], [5, 4, 0, 3, 0]]}


def sample_record(map_id="map1", game_id="game1"):
    return {"schema_version": 1, "teacher": "mcts-v6", "target_kind": "sampled_game_outcome",
            "policy_target_kind": "chosen_move_only", "search_fallback": False, "value_target": 1,
            "game_id": game_id, "map_id": map_id, "map_name": "train-small-example",
            "opponent_spec": "ab2controle", "settings": {"max_plies": 200}, "state": sample_state()}


class FeatureTests(unittest.TestCase):
    def test_actor_color_swap_preserves_features(self):
        original = sample_state()
        swapped = original | {"to_play": "werewolves", "cells": [
            [x, y, human, werewolves, vampires]
            for x, y, human, vampires, werewolves in original["cells"]]}
        self.assertEqual(features(original, 200), features(swapped, 200))

    def test_reflection_preserves_features(self):
        original = sample_state()
        reflected = original | {"cells": [[original["columns"]-1-x, y, h, v, w]
                                          for x, y, h, v, w in original["cells"]]}
        self.assertEqual(features(original, 200), features(reflected, 200))

    def test_exact_maps_do_not_cross_validation_split(self):
        maps = {f"{size}-{index}": size for size in ("small", "medium", "large") for index in range(5)}
        training, validation = split_maps(maps, 42, 0.2)
        self.assertFalse(training & validation)
        self.assertEqual(training | validation, set(maps))
        self.assertEqual(len(validation), 3)
        self.assertEqual((training, validation), split_maps(maps, 42, 0.2))

    def test_duplicate_game_turn_is_rejected(self):
        record = sample_record()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.jsonl"
            path.write_text(json.dumps(record) + "\n" + json.dumps(record) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_records([path])

    def test_rule_and_clock_inputs_are_checked(self):
        with self.assertRaises(ValueError):
            features(sample_state() | {"rules_profile": "unknown"}, 200)
        with self.assertRaises(ValueError):
            features(sample_state(), 0)

    def test_endgame_without_humans_still_has_finite_features(self):
        state = sample_state()
        state["cells"] = [cell for cell in state["cells"] if not cell[2]]
        state["ply"] = 199
        result = features(state, 200)
        self.assertTrue(all(math.isfinite(value) for value in result))
        self.assertEqual(len(result), len(features(sample_state(), 200)))

    def test_inconsistent_actor_in_same_game_is_rejected(self):
        first = sample_record()
        second = sample_record()
        second["state"] = sample_state() | {"to_play": "werewolves", "ply": 10}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.jsonl"
            path.write_text(json.dumps(first) + "\n" + json.dumps(second) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "inconsistent"):
                load_records([path])


if __name__ == "__main__":
    unittest.main()
