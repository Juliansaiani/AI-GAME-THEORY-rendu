import shutil
import subprocess
import sys
import json
from tests.test_ab2_root_sampling_on_branch import BranchIntegrationTests, ROOT


class ForcedWinIntegrationTests(BranchIntegrationTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        shutil.copyfile(ROOT / 'scripts/ab2/ab2_forced_win.py', cls.target / 'scripts/ab2/ab2_forced_win.py')
        shutil.copyfile(ROOT / 'scripts/ab2/compare_ab2_forced_win.py', cls.target / 'scripts/ab2/compare_ab2_forced_win.py')
        shutil.copyfile(ROOT / 'tests/ab2_forced_win_cases.py', cls.target / 'tests/ab2_forced_win_cases.py')

    def test_tactical_correctness(self):
        result = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'tests.ab2_forced_win_cases'],
                                cwd=self.target, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_campaign_and_resume(self):
        checkpoint = self.target / 'forced-win-results'
        cmd = [sys.executable, '-B', 'scripts/ab2/compare_ab2_forced_win.py', '--checkpoint', str(checkpoint),
               '--per-family', '1', '--workers', '2', '--max-plies', '4', '--move-time', '.4',
               '--margin', '.25', '--max-games', '4']
        for expected in (4, 8):
            result = subprocess.run(cmd, cwd=self.target, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads((checkpoint / 'report.json').read_text(encoding='utf-8'))
            self.assertEqual(report['completed_games'], expected)
            self.assertTrue(all(not game[side]['faults'] and not game[side]['timeouts']
                                for game in report['games'] for side in ('a_stats', 'b_stats')))
            diagnostics = json.loads((checkpoint / 'forced-win-diagnostics.json').read_text(encoding='utf-8'))
            self.assertEqual(diagnostics['completed_games'], expected)
