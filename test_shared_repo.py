"""Repository-level tests. Fixture records are not user data."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class RepositoryTests(unittest.TestCase):
    def test_start_pages_show_accepted_context_and_unfinished_tasks(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            cli = [sys.executable, str(ROOT / 'shared_truth.py'), '--store', str(root / 'knowledge')]
            repo = [sys.executable, str(ROOT / 'shared_repo.py'), '--root', tmp]

            def run(project, records):
                subprocess.run(cli + ['init', project, '--title', project], capture_output=True, check=True)
                revision = 0
                for key, kind, content, accepted in records:
                    result = subprocess.check_output(cli + ['propose', project, '--key', key, '--kind', kind,
                        '--content', content, '--source', 'Fixture source', '--author', 'fixture-agent',
                        '--evidence', 'user-stated', '--expected-revision', str(revision)])
                    revision += 1
                    if accepted:
                        record_id = json.loads(result)['record']['id']
                        subprocess.run(cli + ['accept', project, record_id, '--actor', 'fixture-owner',
                            '--expected-revision', str(revision)], capture_output=True, check=True)
                        revision += 1

            run('fixture', [('goal', 'decision', 'Keep the source readable.', True),
                            ('rule', 'decision', 'Keep primary evidence.', True),
                            ('summary', 'fact', 'This is a fixture project.', True),
                            ('suggestion', 'decision', 'Not an approved suggestion.', False)])
            run('tasks', [('todo', 'status', 'Status: open. Task: Test the fixture.\n## Not a heading', True),
                          ('done', 'status', 'Status: done. Task: Already finished.', True),
                          ('pending', 'status', 'Status: open. Task: Only proposed.', False)])
            subprocess.run(repo + ['build'], capture_output=True, check=True)
            index = root / 'context/START.md'
            self.assertTrue(index.is_file(), 'Missing generated start index')
            self.assertIn('start/fixture.md', index.read_text())
            project = (root / 'context/start/fixture.md').read_text()
            self.assertIn('Keep the source readable.', project)
            self.assertIn('Keep primary evidence.', project)
            self.assertIn('This is a fixture project.', project)
            self.assertIn('../../knowledge/fixture.json', project)
            self.assertIn('tasks.md', project)
            self.assertNotIn('Not an approved suggestion.', project)
            tasks = (root / 'context/start/tasks.md').read_text()
            self.assertIn('Test the fixture.', tasks)
            self.assertNotIn('\n## Not a heading', tasks)
            self.assertNotIn('Already finished.', tasks)
            self.assertNotIn('Only proposed.', tasks)
            subprocess.run(repo + ['check'], capture_output=True, check=True)
            index.unlink()
            result = subprocess.run(repo + ['check'], text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('START.md', result.stderr)

    def test_build_indexes_authorship_and_renders_context(self):
        self.assertTrue((ROOT / 'shared_repo.py').exists(), 'Repository builder is not implemented')
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            store = root / 'knowledge'
            cli = [sys.executable, str(ROOT / 'shared_truth.py'), '--store', str(store)]
            def run(*args):
                p = subprocess.run(cli + list(args), text=True, capture_output=True, check=True)
                return json.loads(p.stdout)
            run('init', 'fixture', '--title', 'Fixture project')
            record = run('propose', 'fixture', '--key', 'goal', '--kind', 'fact', '--content', 'Readable context', '--source', 'Fixture source', '--author', 'fixture-agent', '--evidence', 'user-stated', '--expected-revision', '0')['record']
            run('accept', 'fixture', record['id'], '--actor', 'fixture-owner', '--expected-revision', '1')
            p = subprocess.run([sys.executable, str(ROOT / 'shared_repo.py'), '--root', tmp, 'build'], text=True, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            rendered = (root / 'context/fixture.md').read_text()
            self.assertIn('Readable context', rendered)
            self.assertIn('fixture-agent', rendered)
            self.assertIn('fixture-owner', rendered)
            with closing(sqlite3.connect(root / '.local/shared-truth.sqlite3')) as db:
                self.assertEqual(db.execute('SELECT author, accepted_by FROM records').fetchone(), ('fixture-agent', 'fixture-owner'))
                self.assertEqual(db.execute('SELECT COUNT(*) FROM events').fetchone()[0], 2)
            self.assertEqual((root / '.local/shared-truth.sqlite3').stat().st_mode & 0o777, 0o600)
            p = subprocess.run([sys.executable, str(ROOT / 'shared_repo.py'), '--root', tmp, 'check'], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            (root / 'context/fixture.md').write_text('Stale output')
            p = subprocess.run([sys.executable, str(ROOT / 'shared_repo.py'), '--root', tmp, 'check'], capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0)


if __name__ == '__main__':
    unittest.main()
