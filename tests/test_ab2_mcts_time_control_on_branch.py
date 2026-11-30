import json
import shutil
import subprocess
import sys
from tests.test_ab2_root_sampling_on_branch import BranchIntegrationTests, ROOT


class TimeControlIntegrationTests(BranchIntegrationTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for name in ('ab2_mcts_hybrid.py', 'screen_ab2_mcts_hybrid.py', 'ab2_mcts_time_control.py',
                     'compare_ab2_mcts_time_control.py'):
            cls.copy_script(name)
        shutil.copyfile(ROOT / 'tests/ab2_mcts_time_control_cases.py', cls.target / 'tests/ab2_mcts_time_control_cases.py')

    def command(self, *args):
        result = subprocess.run([sys.executable, '-B', *map(str, args)], cwd=self.target,
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_controls_and_matched_checkpoint_campaigns(self):
        self.command('-m', 'unittest', 'tests.ab2_mcts_time_control_cases')
        base = self.target / 'experiment'
        common = ('scripts/ab2/compare_ab2_mcts_time_control.py', '--base', base, '--per-family', '1',
                  '--workers', '2', '--max-plies', '3', '--move-time', '.4', '--margin', '.25')
        self.assertIn('5 conditions, 6 maps, 120 games', self.command(*common, '--preflight'))
        plans = []
        for condition in ('hybrid-v6', 'time-only-v6', 'full-v6', 'hybrid-ab2', 'time-only-ab2'):
            self.command(*common, '--condition', condition, '--max-games', '2')
            report = json.loads((base / condition / 'report.json').read_text())
            self.assertEqual(report['completed_games'], 2)
            self.assertTrue(all(not g[s]['faults'] and not g[s]['timeouts'] for g in report['games']
                                for s in ('a_stats', 'b_stats')))
            plans.append(report['plan'])
            stats = json.loads((base / condition / 'time-control-diagnostics.json').read_text())
            self.assertGreater(stats['decisions'], 0)
        self.command(*common, '--condition', 'time-only-v6', '--max-games', '2')
        report = json.loads((base / 'time-only-v6/report.json').read_text())
        self.assertEqual(report['completed_games'], 4)
        fields = ('map_name', 'map', 'round', 'a_species', 'first', 'seed', 'settings')
        for plan in plans[1:]:
            for left, right in zip(plans[0]['jobs'], plan['jobs']):
                self.assertTrue(all(left[k] == right[k] for k in fields))
        text = self.command('scripts/ab2/compare_ab2_mcts_time_control.py', '--base', base, '--summary')
        self.assertIn('Incomplete', text)
        self.assertTrue((base / 'summary.md').exists())
        # Treat the first two saved games per fixture as a complete tiny plan.
        for condition in ('hybrid-v6', 'time-only-v6', 'full-v6', 'hybrid-ab2', 'time-only-ab2'):
            folder = base / condition
            manifest = folder / 'manifest.json'
            payload = json.loads(manifest.read_text())
            payload['plan']['jobs'] = payload['plan']['jobs'][:2]
            manifest.write_text(json.dumps(payload))
            for game in sorted((folder / 'games').glob('game-*.json'))[2:]:
                game.unlink()
        text = self.command('scripts/ab2/compare_ab2_mcts_time_control.py', '--base', base, '--summary')
        self.assertNotIn('unavailable:', text)
        self.assertIn('| time-only-v6 | 2 |', text)
