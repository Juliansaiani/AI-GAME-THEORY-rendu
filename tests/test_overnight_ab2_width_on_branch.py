import json
import shutil
import subprocess
import sys
from tests.test_ab2_root_sampling_on_branch import BranchIntegrationTests, ROOT


class AB2WidthIntegrationTests(BranchIntegrationTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        shutil.copyfile(ROOT / 'scripts/ab2/overnight_ab2_width.py', cls.target / 'scripts/ab2/overnight_ab2_width.py')

    def command(self, *args):
        result = subprocess.run([sys.executable, '-B', 'scripts/ab2/overnight_ab2_width.py', *map(str, args)],
                                cwd=self.target, capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_screen_selection_validation_and_resume(self):
        base = self.target / 'width-test'
        common = ('--base', base, '--per-family', '1', '--workers', '2', '--max-plies', '3',
                  '--move-time', '.4', '--margin', '.25')
        self.assertIn('7 screen pairings of 24 games', self.command(*common, '--stage', 'preflight'))
        for i in range(7):
            self.command(*common, '--stage', 'screen', '--index', i, '--max-games', '2')
        self.command(*common, '--stage', 'screen', '--index', '0', '--max-games', '2')
        self.assertEqual(len(list((base / 'screen/w5-vs-ab2/games').glob('*.json'))), 4)
        # Truncate the local test fixture plans to their saved games so selection
        # can be exercised without waiting for 168 full-length games.
        for folder in (base / 'screen').iterdir():
            manifest_path = folder / 'manifest.json'
            data = json.loads(manifest_path.read_text())
            n = len(list((folder / 'games').glob('*.json')))
            # All screen plans need the same test conditions.
            data['plan']['jobs'] = data['plan']['jobs'][:2]
            for game in sorted((folder / 'games').glob('*.json'))[2:]:
                game.unlink()
            manifest_path.write_text(json.dumps(data))
        self.command(*common, '--stage', 'select')
        selection = json.loads((base / 'selected.json').read_text())
        self.assertEqual(len(selection['screen_results']), 3)
        # Exercise holdout even if the tiny synthetic screen picked no width.
        selection['selected_width'] = 5
        (base / 'selected.json').write_text(json.dumps(selection))
        for i in range(3):
            self.command(*common, '--stage', 'holdout', '--index', i, '--max-games', '2')
        for folder in (base / 'holdout').iterdir():
            report = json.loads((folder / 'report.json').read_text())
            self.assertEqual(report['completed_games'], 2)
            self.assertTrue(all(not g[s]['faults'] and not g[s]['timeouts'] for g in report['games']
                                for s in ('a_stats', 'b_stats')))
        self.assertIn('incomplete', self.command(*common, '--stage', 'summary'))
