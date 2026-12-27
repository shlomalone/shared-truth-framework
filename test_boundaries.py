"""Regression tests for portable instance boundaries. All data is fictional."""
import copy
import unittest
from shared_truth import parser, TruthError, validate_project
from shared_repo import render


STAMP = '2020-01-01T00:00:00+00:00'


def fixture():
    return dict(schema_version=1, project='demo', title='Demo', created_at=STAMP, revision=1,
                records=[dict(id='r1', project='demo', key='goal', kind='fact', content='Fictional goal',
                              source='Fictional source', author='demo-agent', evidence='agent-inferred',
                              created_at=STAMP, observed_at=STAMP, verified_at=None,
                              status='proposed', supersedes=None)],
                history=[dict(revision=1, record_id='r1', action='propose', actor='demo-agent', timestamp=STAMP)])


class BoundaryTests(unittest.TestCase):
    def test_active_requires_matching_acceptance_history(self):
        data = fixture()
        data['records'][0].update(status='active', accepted_by='reviewer', accepted_at=STAMP)
        with self.assertRaises(TruthError):
            validate_project(data, 'demo')

    def test_history_requires_timezone_timestamp(self):
        data = fixture()
        del data['history'][0]['timestamp']
        with self.assertRaises(TruthError):
            validate_project(data, 'demo')

    def test_record_text_cannot_forge_markdown_structure(self):
        data = fixture()
        data['records'][0]['content'] = 'Text\n## counterfeit — active\n</pre><script>bad</script>'
        output = render(data)
        self.assertNotIn('\n## counterfeit', output)
        self.assertNotIn('<script>', output)
        self.assertIn('&lt;/pre&gt;', output)

    def test_orphan_view_blocks_rebuild(self):
        import os
        import tempfile
        from pathlib import Path
        from shared_repo import build
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            root = Path(tmp)
            (root / 'context').mkdir()
            orphan = root / 'context/removed.md'
            orphan.write_text('Old record view')
            with self.assertRaises(TruthError):
                build(root, [fixture()])
            self.assertEqual(orphan.read_text(), 'Old record view')

    def test_store_must_be_explicit(self):
        import contextlib
        import io
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parser().parse_args(['init', 'demo', '--title', 'Demo'])
