"""Exercise experiments against the frozen submission sources in isolation."""

from pathlib import Path
from hashlib import sha256
import json
import shutil
import subprocess
import sys
import zipfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "deliverables/bot.zip"


class BranchIntegrationTests(unittest.TestCase):
    @classmethod
    def copy_script(cls, name):
        relative = Path('ab2') / name if (ROOT / 'scripts/ab2' / name).is_file() else Path(name)
        destination = cls.target / 'scripts' / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'scripts' / relative, destination)

    @classmethod
    def setUpClass(cls):
        local = ROOT / ".local"
        local.mkdir(exist_ok=True)
        cls.temporary = tempfile.TemporaryDirectory(dir=local)
        cls.target = Path(cls.temporary.name)
        with zipfile.ZipFile(BUNDLE) as archive:
            manifest = json.loads(archive.read("SOURCE_SHA256.json"))
            for name, expected in manifest.items():
                destination = (cls.target / name).resolve()
                if not destination.is_relative_to(cls.target.resolve()):
                    raise ValueError("Unsafe source path in submission bundle")
                data = archive.read(name)
                if sha256(data).hexdigest() != expected:
                    raise ValueError("Submission source checksum mismatch: " + name)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
        for name in ("ab2_root_sampling.py", "compare_ab2_root_sampling.py",
                     "compare_v6_ab2_varied.py", "export_v6_examples.py"):
            cls.copy_script(name)
        (cls.target / "tests").mkdir(exist_ok=True)
        (cls.target / "tests/__init__.py").touch()
        shutil.copyfile(ROOT / "tests/ab2_root_sampling_cases.py", cls.target / "tests/ab2_root_sampling_cases.py")

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_behavior_against_real_controle(self):
        result = subprocess.run([sys.executable, "-B", "-m", "unittest", "tests.ab2_root_sampling_cases"],
                                cwd=self.target, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_two_worker_campaign_and_resume(self):
        checkpoint = Path(tempfile.mkdtemp(prefix="campaign-", dir=self.target)) / "results"
        cmd = [sys.executable, "-B", "scripts/ab2/compare_ab2_root_sampling.py", "--checkpoint", str(checkpoint),
               "--per-family", "1", "--workers", "2", "--max-plies", "4", "--move-time", ".4",
               "--margin", ".25", "--max-games", "4"]
        for expected in (4, 8):
            result = subprocess.run(cmd, cwd=self.target, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads((checkpoint / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["completed_games"], expected)
            self.assertTrue(all(not game[side]["faults"] and not game[side]["timeouts"]
                                for game in report["games"] for side in ("a_stats", "b_stats")))
            diagnostics = json.loads((checkpoint / "sampling-diagnostics.json").read_text(encoding="utf-8"))
            self.assertEqual(diagnostics["completed_games"], expected)


if __name__ == "__main__":
    unittest.main()
