import json
import shutil
import subprocess
import sys
from hashlib import sha256
from tests.test_ab2_root_sampling_on_branch import BranchIntegrationTests, ROOT
from tests.test_benchmark_v6_value import dummy_model


class RoundRobinIntegrationTests(BranchIntegrationTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for name in ('overnight_round_robin.py', 'ab2_mcts_hybrid.py', 'screen_ab2_mcts_hybrid.py',
                     'ab2_policy_agent.py', 'ab2_policy_features.py', 'compare_v6_value_fast.py',
                     'compare_v6_value.py', 'benchmark_v6_value.py', 'train_v6_value.py'):
            cls.copy_script(name)
        value = dummy_model()
        value['trainer_sha256'] = sha256((cls.target / 'scripts/train_v6_value.py').read_bytes()).hexdigest()
        value['training_maps'], value['validation_maps'] = [], []
        (cls.target / 'value.json').write_text(json.dumps(value))
        n = 20
        policy = dict(schema_version=1, feature_version='ab2-policy-features-1',
                      architecture=[n, 32, 1], means=[0.]*n, scales=[1.]*n,
                      weights=[[[0.]*n for _ in range(32)], [[0.]*32]],
                      biases=[[0.]*32, [0.]], training_maps=[], validation_maps=[])
        (cls.target / 'policy.json').write_text(json.dumps(policy))

    def command(self, *args):
        cmd = [sys.executable, '-B', 'scripts/overnight_round_robin.py', *map(str, args)]
        result = subprocess.run(cmd, cwd=self.target, capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_models_spawn_checkpoint_and_summary(self):
        base = self.target / 'tourney'
        common = ('--base', base, '--value-model', self.target / 'value.json',
                  '--policy-model', self.target / 'policy.json', '--per-family', '1',
                  '--workers', '2', '--max-plies', '3', '--move-time', '.4', '--margin', '.25')
        self.assertIn('15 pairings, 6 maps, 360 games', self.command(*common, '--preflight'))
        for pair in ('0', '1', '2', '3', '4', '9'):
            self.command(*common, '--pair', pair, '--max-games', '2')
        self.command(*common, '--pair', '0', '--max-games', '2')
        report = json.loads((base / 'ab2-vs-v6/report.json').read_text())
        self.assertEqual(report['completed_games'], 4)
        for folder in base.iterdir():
            data = json.loads((folder / 'report.json').read_text())
            self.assertTrue(all(not g[s]['faults'] and not g[s]['timeouts']
                                for g in data['games'] for s in ('a_stats', 'b_stats')))
        text = self.command('--base', base, '--summary')
        self.assertIn('partial', text)
        self.assertIn('missing', text)
        self.assertTrue((base / 'summary.md').exists())
