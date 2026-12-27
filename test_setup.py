"""New instances must be separate from framework checkouts."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class SetupTests(unittest.TestCase):
    def test_new_instance_builds_and_contains_no_framework_git_metadata(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            destination = Path(tmp) / 'instance'
            p = subprocess.run([sys.executable, str(ROOT / 'tools/new_instance.py'), str(destination)],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertFalse((destination / '.git').exists())
            cli = [sys.executable, str(destination / 'shared_truth.py'), '--store', str(destination / 'knowledge')]
            subprocess.run(cli + ['init', 'garden', '--title', 'Fictional garden'], check=True, capture_output=True)
            subprocess.run([sys.executable, str(destination / 'shared_repo.py'), 'build'], check=True, capture_output=True)
            subprocess.run([sys.executable, str(destination / 'shared_repo.py'), 'check'], check=True, capture_output=True)
            self.assertTrue((destination / 'context/START.md').is_file())
            self.assertTrue((destination / '.framework-lock.json').is_file())
            verified = subprocess.run([sys.executable, str(ROOT / 'tools/check_instance.py'),
                                       '--instance', str(destination)], capture_output=True, text=True)
            self.assertEqual(verified.returncode, 0, verified.stderr)
            self.assertNotIn('Fictional garden', verified.stdout)
            self.assertIn('"projects": 1', verified.stdout)
            self.assertNotEqual(subprocess.run([sys.executable, str(ROOT / 'tools/new_instance.py'), str(destination)],
                                               capture_output=True).returncode, 0)
