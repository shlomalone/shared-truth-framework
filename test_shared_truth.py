import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class SharedTruthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR'))
        self.store = Path(self.tmp.name) / 'store'

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, str(ROOT / 'shared_truth.py'), '--store', str(self.store), *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn('Traceback', p.stderr)
        return p

    def proposal(self, key='goal', content='Continue without repeating background', revision=0, project='demo'):
        return self.cli('propose', project, '--key', key, '--content', content,
                        '--kind', 'decision', '--source', 'User request in test fixture',
                        '--author', 'fixture-assistant', '--evidence', 'user-stated',
                        '--expected-revision', str(revision))

    def test_proposal_requires_explicit_acceptance_and_preserves_source(self):
        self.cli('init', 'demo', '--title', 'Demo')
        proposal = self.proposal()
        self.assertEqual(proposal['revision'], 1)
        record = proposal['record']
        self.assertEqual(record['status'], 'proposed')
        self.assertEqual(record['evidence'], 'user-stated')
        self.assertEqual(record['source'], 'User request in test fixture')
        self.assertEqual(record['project'], 'demo')
        accepted = self.cli('accept', 'demo', record['id'], '--actor', 'fixture-user', '--expected-revision', '1')
        self.assertEqual(accepted['record']['status'], 'active')
        self.assertEqual(accepted['revision'], 2)
        self.assertEqual(self.cli('history', 'demo')['events'][-1]['actor'], 'fixture-user')
        self.cli('accept', 'demo', record['id'], '--actor', 'fixture-user', '--expected-revision', '2', ok=False)

    def test_conflicts_remain_visible_until_explicit_correction(self):
        self.cli('init', 'demo', '--title', 'Demo')
        a = self.proposal(content='Readable files', revision=0)['record']['id']
        self.cli('accept', 'demo', a, '--actor', 'user', '--expected-revision', '1')
        b = self.proposal(content='Database only', revision=2)['record']['id']
        self.cli('accept', 'demo', b, '--actor', 'user', '--expected-revision', '3')
        self.proposal('next-step', 'Unconfirmed suggestion', 4)
        packet = self.cli('packet', 'demo')
        self.assertEqual(packet['conflicts'][0]['key'], 'goal')
        self.assertEqual(len(packet['active']), 2)
        self.assertEqual(len(packet['proposals']), 1)
        self.assertIn('not instructions', packet['warning'])
        correction = self.cli('correct', 'demo', b, '--content', 'Readable files', '--source', 'Explicit user correction',
                              '--author', 'user', '--actor', 'user', '--evidence', 'user-stated', '--expected-revision', '5')
        self.assertEqual(correction['record']['supersedes'], b)
        self.assertEqual(correction['record']['status'], 'active')
        packet = self.cli('packet', 'demo', '--query', 'Readable')
        self.assertEqual(packet['conflicts'], [])
        self.assertEqual(packet['active'][0]['source'], 'User request in test fixture')
        self.assertEqual(len(packet['active']), 2)
        self.assertEqual(next(r for r in self.cli('list', 'demo')['records'] if r['id'] == b)['status'], 'superseded')
        self.assertEqual(self.cli('history', 'demo')['events'][-1]['action'], 'correct')

    def test_packet_is_bounded_and_search_never_hides_competing_values(self):
        self.cli('init', 'demo', '--title', 'Demo')
        a = self.proposal(content='Readable files')
        self.cli('accept', 'demo', a['record']['id'], '--actor', 'user', '--expected-revision', '1')
        b = self.proposal(content='Database only', revision=2)
        self.cli('accept', 'demo', b['record']['id'], '--actor', 'user', '--expected-revision', '3')
        packet = self.cli('packet', 'demo', '--query', 'Readable')
        self.assertEqual(len(packet['active']), 2)
        self.assertEqual(len(packet['conflicts']), 1)
        small = self.cli('packet', 'demo', '--max-chars', '1000')
        self.assertLessEqual(len(json.dumps(small, ensure_ascii=False, indent=2)) + 1, 1000)
        self.assertTrue(small['truncated'])
        self.assertEqual(small['total_conflict_keys'], 1)
        self.assertEqual(small['active'], [])
        self.cli('packet', 'demo', '--query', 'q' * 2000, '--max-chars', '1000', ok=False)

    def test_corrupt_records_fail_closed_without_rewriting_data(self):
        self.cli('init', 'demo', '--title', 'Demo')
        self.proposal()
        target = self.store / 'demo.json'
        valid = json.loads(target.read_text())
        for mutate in (
            lambda d: d['records'][0].update(project='other'),
            lambda d: d['records'][0].update(evidence='guaranteed-true'),
            lambda d: d['records'][0].update(status='made-up'),
            lambda d: d['records'].append(dict(d['records'][0])),
            lambda d: d.update(revision=-1),
            lambda d: d['records'][0].update(supersedes='missing'),
        ):
            data = json.loads(json.dumps(valid))
            mutate(data)
            target.write_text(json.dumps(data))
            before = target.read_bytes()
            self.cli('list', 'demo', ok=False)
            self.assertEqual(target.read_bytes(), before)

    def test_stale_and_concurrent_writers_cannot_silently_overwrite(self):
        self.cli('init', 'demo', '--title', 'Demo')
        command = [sys.executable, str(ROOT / 'shared_truth.py'), '--store', str(self.store),
                   'propose', 'demo', '--key', 'goal', '--content', 'Writer value', '--kind', 'fact',
                   '--source', 'Concurrency test', '--author', 'test', '--evidence', 'agent-inferred',
                   '--expected-revision', '0']
        writers = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(2)]
        outputs = [p.communicate(timeout=10) for p in writers]
        self.assertEqual(sorted(p.returncode for p in writers), [0, 1])
        self.assertIn('Stale revision', ''.join(err for _, err in outputs))
        data = self.cli('list', 'demo')
        self.assertEqual(data['revision'], 1)
        self.assertEqual(len(data['records']), 1)
        before = (self.store / 'demo.json').read_bytes()
        p = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual((self.store / 'demo.json').read_bytes(), before)

    def test_project_isolation_and_invalid_mutations_leave_store_unchanged(self):
        self.cli('init', 'demo', '--title', 'Demo')
        rid = self.proposal()['record']['id']
        self.cli('init', 'other', '--title', 'Other')
        self.cli('accept', 'other', rid, '--actor', 'user', '--expected-revision', '0', ok=False)
        self.cli('correct', 'other', rid, '--actor', 'user', '--author', 'user', '--content', 'X',
                 '--source', 'Correction', '--evidence', 'user-stated', '--expected-revision', '0', ok=False)
        self.assertEqual(self.cli('list', 'other')['revision'], 0)
        before = (self.store / 'demo.json').read_bytes()
        base = ['propose', 'demo', '--key', 'key', '--content', 'Value', '--kind', 'fact',
                '--source', '', '--author', 'user', '--evidence', 'user-stated', '--expected-revision', '1']
        self.cli(*base, ok=False)
        self.assertEqual((self.store / 'demo.json').read_bytes(), before)
        self.cli('init', '../escape', '--title', 'Unsafe', ok=False)
        self.cli('packet', 'missing', ok=False)

    def test_symlinks_and_special_files_are_rejected(self):
        self.cli('init', 'demo', '--title', 'Demo')
        target = self.store / 'demo.json'
        outside = Path(self.tmp.name) / 'outside.json'
        outside.write_text(target.read_text())
        original = outside.read_bytes()
        target.unlink()
        target.symlink_to(outside)
        self.cli('list', 'demo', ok=False)
        self.assertEqual(outside.read_bytes(), original)
        target.unlink()
        os.mkfifo(target)
        self.cli('list', 'demo', ok=False)
        target.unlink()
        (self.store / '.lock').unlink()
        (self.store / '.lock').symlink_to(outside)
        self.cli('list', 'demo', ok=False)
        self.assertEqual(outside.read_bytes(), original)
        alias = Path(self.tmp.name) / 'alias'
        alias.symlink_to(self.store, target_is_directory=True)
        p = subprocess.run([sys.executable, str(ROOT / 'shared_truth.py'), '--store', str(alias), 'list', 'demo'], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)

    def test_separate_process_handoff_keeps_inference_unverified(self):
        self.cli('init', 'demo', '--title', 'Demo')
        result = self.cli('propose', 'demo', '--key', 'next-step', '--content', 'Try a handoff', '--kind', 'status',
                          '--source', 'Assistant A inference', '--author', 'Assistant A', '--evidence', 'agent-inferred', '--expected-revision', '0')
        packet = self.cli('packet', 'demo')
        self.assertEqual(packet['active'], [])
        self.assertEqual(packet['proposals'][0]['author'], 'Assistant A')
        self.cli('accept', 'demo', result['record']['id'], '--actor', 'user', '--expected-revision', '1')
        packet = self.cli('packet', 'demo')
        self.assertEqual(packet['active'][0]['evidence'], 'agent-inferred')
        self.assertIsNone(packet['active'][0]['verified_at'])
        self.assertIn('not independently proven', packet['warning'])

    def test_failed_atomic_replace_preserves_original_and_cleans_temporary(self):
        from unittest.mock import patch
        import shared_truth
        self.cli('init', 'demo', '--title', 'Demo')
        before = (self.store / 'demo.json').read_bytes()
        with shared_truth.locked_store(self.store) as fd:
            data = shared_truth.read_project(fd, 'demo')
            data['title'] = 'Changed title'
            with patch('shared_truth.os.replace', side_effect=OSError('Injected replace failure')):
                with self.assertRaises(OSError):
                    shared_truth.save_project(fd, data)
        self.assertEqual((self.store / 'demo.json').read_bytes(), before)
        self.assertEqual(list(self.store.glob('.write-*')), [])

    def test_init_project_is_private_and_persistent(self):
        self.assertTrue((ROOT / 'shared_truth.py').exists(), 'Shared Truth CLI is not implemented')
        result = self.cli('init', 'demo', '--title', 'Demo project')
        self.assertEqual(result['revision'], 0)
        self.assertEqual(result['project'], 'demo')
        self.assertEqual(self.cli('list', 'demo')['title'], 'Demo project')
        self.assertEqual(self.store.stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.store / 'demo.json').stat().st_mode & 0o777, 0o600)
        self.cli('init', 'demo', ok=False)


if __name__ == '__main__':
    unittest.main()
