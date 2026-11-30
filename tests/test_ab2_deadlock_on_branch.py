import shutil
import subprocess
import sys
import json
from tests.test_ab2_root_sampling_on_branch import BranchIntegrationTests, ROOT


class DeadlockIntegrationTests(BranchIntegrationTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        shutil.copyfile(ROOT / 'scripts/ab2/ab2_deadlock_escape.py', cls.target / 'scripts/ab2/ab2_deadlock_escape.py')
        shutil.copyfile(ROOT / 'scripts/ab2/screen_ab2_deadlock.py', cls.target / 'scripts/ab2/screen_ab2_deadlock.py')
        shutil.copyfile(ROOT / 'tests/ab2_deadlock_cases.py', cls.target / 'tests/ab2_deadlock_cases.py')

    def test_actual_controle_behavior(self):
        result = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'tests.ab2_deadlock_cases'],
                                cwd=self.target, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_all_conditions_and_checkpoint_resume(self):
        plans = {}
        for condition in ('escape-ab2', 'escape-v6', 'control-v6'):
            with self.subTest(condition=condition):
                checkpoint = self.target / condition
                cmd = [sys.executable, '-B', 'scripts/ab2/screen_ab2_deadlock.py', '--checkpoint', str(checkpoint),
                       '--condition', condition, '--workers', '2', '--max-plies', '4', '--move-time', '.4',
                       '--margin', '.25', '--max-games', '4']
                for expected in (4, 8):
                    result = subprocess.run(cmd, cwd=self.target, capture_output=True, text=True, timeout=90)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    report = json.loads((checkpoint / 'report.json').read_text(encoding='utf-8'))
                    self.assertEqual(report['completed_games'], expected)
                    self.assertTrue(all(not game[side]['faults'] and not game[side]['timeouts']
                                        for game in report['games'] for side in ('a_stats', 'b_stats')))
                    diagnostics = json.loads((checkpoint / 'deadlock-diagnostics.json').read_text(encoding='utf-8'))
                    self.assertEqual(diagnostics['completed_games'], expected)
                plans[condition] = report['plan']['jobs']
        fields = ('map_name', 'map', 'round', 'a_species', 'first', 'seed', 'settings')
        for first, second in zip(plans['escape-v6'], plans['control-v6']):
            self.assertTrue(all(first[key] == second[key] for key in fields))
