import json
import shutil
import subprocess
import sys
from tests.test_ab2_root_sampling_on_branch import BranchIntegrationTests, ROOT


class TacticalScreenIntegrationTests(BranchIntegrationTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for name in ('ab2_forced_win.py', 'ab2_previous_move.py', 'screen_ab2_tactics.py'):
            cls.copy_script(name)
        for name in ('ab2_forced_win_cases.py', 'ab2_tactical_screen_cases.py', 'ab2_previous_move_cases.py'):
            shutil.copyfile(ROOT / 'tests' / name, cls.target / 'tests' / name)

    def test_quiescence_is_active(self):
        result = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'tests.ab2_tactical_screen_cases'],
                                cwd=self.target, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_previous_move_ordering(self):
        result = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'tests.ab2_previous_move_cases'],
                                cwd=self.target, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_both_candidates_run_and_resume(self):
        for candidate in ('forced', 'quiescence', 'ordering'):
            with self.subTest(candidate=candidate):
                checkpoint = self.target / f'screen-{candidate}'
                cmd = [sys.executable, '-B', 'scripts/ab2/screen_ab2_tactics.py', '--checkpoint', str(checkpoint),
                       '--candidate', candidate, '--workers', '2', '--max-plies', '4', '--move-time', '.4',
                       '--margin', '.25', '--max-games', '4']
                for expected in (4, 8):
                    result = subprocess.run(cmd, cwd=self.target, capture_output=True, text=True, timeout=90)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    report = json.loads((checkpoint / 'report.json').read_text(encoding='utf-8'))
                    self.assertEqual(report['completed_games'], expected)
                    self.assertTrue(all(not game[side]['faults'] and not game[side]['timeouts']
                                        for game in report['games'] for side in ('a_stats', 'b_stats')))
                    diag = json.loads((checkpoint / 'tactical-diagnostics.json').read_text(encoding='utf-8'))
                    self.assertEqual(diag['completed_games'], expected)
