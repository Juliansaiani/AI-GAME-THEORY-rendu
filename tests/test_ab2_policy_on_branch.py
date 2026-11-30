"""End-to-end CPU smoke test of export, training, inference and resume."""
import json
import shutil
import subprocess
import sys
import unittest
from importlib.util import find_spec
from tests.test_ab2_root_sampling_on_branch import BranchIntegrationTests, ROOT


class PolicyIntegrationTests(BranchIntegrationTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for name in ('ab2_policy_features.py', 'export_ab2_policy.py', 'train_ab2_policy.py',
                     'ab2_policy_agent.py', 'compare_ab2_policy.py', 'train_v6_value.py'):
            cls.copy_script(name)
        shutil.copyfile(ROOT / 'tests/ab2_policy_cases.py', cls.target / 'tests/ab2_policy_cases.py')

    def run_command(self, *args):
        result = subprocess.run([sys.executable, '-B', *map(str, args)], cwd=self.target,
                                capture_output=True, text=True, timeout=180)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    @unittest.skipUnless(find_spec('torch'), 'PyTorch is required for this offline training test')
    def test_pipeline(self):
        source = self.target / 'teacher-campaign'
        self.run_command('scripts/ab2/compare_ab2_root_sampling.py', '--checkpoint', source,
                         '--per-family', '1', '--workers', '2', '--max-plies', '4',
                         '--move-time', '.4', '--margin', '.25', '--max-games', '8')
        # The exporter requires a complete campaign; this tiny test retains the
        # existing completed jobs and updates only its local temporary manifest.
        manifest_path = source / 'manifest.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        manifest['plan']['jobs'] = manifest['plan']['jobs'][:8]
        manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
        data, model = self.target / 'data.jsonl', self.target / 'policy.json'
        output = self.run_command('scripts/ab2/export_ab2_policy.py', '--campaigns', source, '--output', data)
        self.assertIn('Exported', output)
        output = self.run_command('scripts/ab2/train_ab2_policy.py', '--device', 'cpu', '--epochs', '2',
                                  '--batch-size', '8', '--data', data, '--output', model)
        self.assertIn('Validation', output)
        payload = json.loads(model.read_text(encoding='utf-8'))
        self.assertFalse(set(payload['training_maps']) & set(payload['validation_maps']))
        checkpoint = self.target / 'policy-campaign'
        for expected in (4, 8):
            self.run_command('scripts/ab2/compare_ab2_policy.py', '--checkpoint', checkpoint, '--model', model,
                             '--opponent', 'ab2', '--per-family', '1', '--workers', '2', '--max-plies', '4',
                             '--move-time', '.4', '--margin', '.25', '--max-games', '4')
            report = json.loads((checkpoint / 'report.json').read_text(encoding='utf-8'))
            self.assertEqual(report['completed_games'], expected)
            self.assertTrue(all(not game[side]['faults'] and not game[side]['timeouts']
                                for game in report['games'] for side in ('a_stats', 'b_stats')))
        self.assertTrue((checkpoint / 'policy-diagnostics.json').is_file())

    @unittest.skipUnless(find_spec('torch'), 'PyTorch is required for the training reference')
    def test_cpu_inference_and_fallback(self):
        self.run_command('-m', 'unittest', 'tests.ab2_policy_cases')
