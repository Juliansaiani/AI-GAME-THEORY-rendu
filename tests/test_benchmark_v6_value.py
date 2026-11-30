from hashlib import sha256
from pathlib import Path
import math
import unittest

from scripts.benchmark_v6_value import ROOT, ValueModel
from scripts.train_v6_value import FEATURE_VERSION, features
from tests.test_train_v6_value import sample_state


def dummy_model():
    n = len(features(sample_state(), 200))
    return {"schema_version": 1, "feature_version": FEATURE_VERSION, "classes": [-1, 0, 1],
            "activation": "relu", "feature_count": n, "architecture": [n, 32, 16, 3],
            "trainer_sha256": sha256((ROOT / "scripts/train_v6_value.py").read_bytes()).hexdigest(),
            "normalization": {"mean": [0] * n, "scale": [1] * n},
            "parameters": {"0.weight": [[0] * n for _ in range(32)], "0.bias": [0] * 32,
                           "2.weight": [[0] * 32 for _ in range(16)], "2.bias": [0] * 16,
                           "4.weight": [[0] * 16 for _ in range(3)],
                           "4.bias": [0, math.log(2), math.log(3)]}}


class ValueModelTests(unittest.TestCase):
    def test_known_output_and_class_order(self):
        result = ValueModel(dummy_model()).predict(sample_state(), 200)
        for actual, expected in zip(result, (1/6, 2/6, 3/6)):
            self.assertAlmostEqual(actual, expected)

    def test_rejects_changed_feature_source(self):
        model = dummy_model()
        model["trainer_sha256"] = "wrong"
        with self.assertRaisesRegex(ValueError, "source differs"):
            ValueModel(model)

    def test_rejects_malformed_weights(self):
        model = dummy_model()
        model["parameters"]["2.weight"][0] = [1]
        with self.assertRaisesRegex(ValueError, "dimensions"):
            ValueModel(model)

    def test_rejects_zero_normalization_scale(self):
        model = dummy_model()
        model["normalization"]["scale"][0] = 0
        with self.assertRaisesRegex(ValueError, "normalization"):
            ValueModel(model)


if __name__ == "__main__":
    unittest.main()
