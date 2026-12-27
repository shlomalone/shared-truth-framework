"""Distribution boundaries use temporary, entirely fictional repositories."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
CORE = ('shared_truth.py', 'shared_repo.py', 'database/schema.sql')


def digest(data):
    return hashlib.sha256(data).hexdigest()


class DistributionTests(unittest.TestCase):
    def test_export_does_not_copy_private_records_or_history(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            instance = root / 'instance'
            for name in CORE:
                p = instance / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('fictional core\n')
            (instance / 'knowledge').mkdir()
            (instance / 'knowledge/secret.json').write_text('PRIVATE CANARY')
            (instance / '.env').write_text('PRIVATE CANARY')
            output = root / 'review'
            p = subprocess.run([sys.executable, str(ROOT / 'tools/framework_sync.py'), 'export',
                                '--instance', str(instance), '--output', str(output)], capture_output=True)
            self.assertEqual(p.returncode, 0)
            self.assertEqual({str(p.relative_to(output)) for p in output.rglob('*') if p.is_file()},
                             set(CORE) | {'UNREVIEWED.json'})
            self.assertFalse(any(b'PRIVATE CANARY' in p.read_bytes() for p in output.rglob('*') if p.is_file()))
            (instance / CORE[0]).unlink()
            (instance / CORE[0]).symlink_to(instance / '.env')
            p = subprocess.run([sys.executable, str(ROOT / 'tools/framework_sync.py'), 'export',
                                '--instance', str(instance), '--output', str(root / 'refused')], capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse((root / 'refused').exists())

    def test_publication_gate_rejects_unlisted_files_and_changed_hash(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            (root / 'README.md').write_text('Fictional project\n')
            (root / 'PUBLICATION.json').write_text(json.dumps({'files': {'README.md': digest((root / 'README.md').read_bytes())}}))
            command = [sys.executable, str(ROOT / 'tools/publication_gate.py'), '--root', str(root)]
            p = subprocess.run(command, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            (root / 'personal.json').write_text('Private fixture')
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            (root / 'personal.json').unlink()
            (root / 'README.md').write_text('Changed after approval\n')
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)

    def test_matching_inventory_does_not_make_credentials_publication_safe(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            token = 'gh' + 'p_' + 'A' * 36
            (root / 'README.md').write_text(token)
            (root / 'PUBLICATION.json').write_text(json.dumps({'files': {'README.md': digest(token.encode())}}))
            p = subprocess.run([sys.executable, str(ROOT / 'tools/publication_gate.py'), '--root', str(root)],
                               capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertNotIn(token, p.stderr + p.stdout)

    def test_upgrade_is_staged_and_conflicting_local_edit_is_not_overwritten(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            upstream, instance = root / 'upstream', root / 'instance'
            for folder in (upstream, instance):
                for name in CORE:
                    p = folder / name
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text('base\n')
            lock = root / 'lock.json'
            lock.write_text(json.dumps({'version': 'legacy', 'files': {n: digest(b'base\n') for n in CORE}}))
            (upstream / CORE[0]).write_text('improved\n')
            release = {'version': '0.1.0', 'schema_version': 1,
                       'files': {n: digest((upstream / n).read_bytes()) for n in CORE}}
            (upstream / 'framework-release.json').write_text(json.dumps(release))
            approved = digest((upstream / 'framework-release.json').read_bytes())
            command = [sys.executable, str(ROOT / 'tools/framework_sync.py'), 'plan',
                       '--framework', str(upstream), '--instance', str(instance), '--lock', str(lock),
                       '--release-sha256', approved]
            staged = root / 'staged'
            p = subprocess.run(command + ['--output', str(staged)], text=True, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn('improved', (staged / 'upgrade.patch').read_text())
            self.assertEqual((instance / CORE[0]).read_text(), 'base\n')
            (instance / CORE[0]).write_text('local edit\n')
            p = subprocess.run(command + ['--output', str(root / 'conflict')], text=True, capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual((instance / CORE[0]).read_text(), 'local edit\n')
            self.assertFalse((root / 'conflict/upgrade.patch').exists())
