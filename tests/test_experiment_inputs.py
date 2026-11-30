"""Check the real experiment inputs shipped with the repository."""
from hashlib import sha256
import json
import math
from pathlib import Path
import unittest

from scripts.ab2.ab2_policy_agent import PolicyModel
from scripts.benchmark_v6_value import ValueModel
from scripts.overnight_round_robin import LABELS, setup
from simulator import Position
from tests.test_train_v6_value import sample_state

ROOT = Path(__file__).resolve().parents[1]


class ExperimentInputTests(unittest.TestCase):
    def test_supplied_models_load_and_predict(self):
        state = sample_state()
        for name in ('v6-value-2782928.json', 'v6-value-night-2784267.json'):
            with self.subTest(model=name):
                payload = json.loads((ROOT / 'models' / name).read_bytes())
                probabilities = ValueModel(payload).predict(state, 200)
                self.assertTrue(all(math.isfinite(p) and 0 <= p <= 1 for p in probabilities))
                self.assertAlmostEqual(sum(probabilities), 1)
        payload = json.loads((ROOT / 'models/ab2-policy-2788914.json').read_bytes())
        score = PolicyModel(payload).score(Position.from_dict(state), [(0, 0, 8, 1, 0)])
        self.assertTrue(math.isfinite(score))

    @unittest.skipUnless(hasattr(math, 'sumprod'), 'Fast neural comparisons need Python 3.12+')
    def test_six_agent_setup_uses_supplied_models(self):
        specs, hashes = setup(ROOT / 'models/v6-value-night-2784267.json',
                              ROOT / 'models/ab2-policy-2788914.json', 1)
        self.assertEqual(set(specs), set(LABELS))
        self.assertEqual(set(hashes), {'value', 'policy'})

    def test_shipped_data_matches_model_provenance(self):
        for name in ('v6-value-2782928.json', 'v6-value-night-2784267.json'):
            payload = json.loads((ROOT / 'models' / name).read_bytes())
            for original, expected in payload['inputs_sha256'].items():
                path = ROOT / 'data' / Path(original).name
                with self.subTest(dataset=path.name):
                    self.assertEqual(sha256(path.read_bytes()).hexdigest(), expected)
        payload = json.loads((ROOT / 'models/ab2-policy-2788914.json').read_bytes())
        data = (ROOT / 'data/ab2-policy-2788913.jsonl').read_bytes()
        self.assertEqual(sha256(data).hexdigest(), payload['dataset_sha256'])


if __name__ == '__main__':
    unittest.main()
