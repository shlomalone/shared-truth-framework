#!/usr/bin/env python3
"""Private compatibility check: snapshot canonical files, exercise this framework, emit only counts/status."""
import argparse
from contextlib import closing, redirect_stdout, redirect_stderr
import io
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared_truth import context_packet
from shared_repo import load, build, context_views
from framework_sync import read_regular, digest


def verify(source):
    source = Path(source)
    # Caller supplies an immutable private checkout/snapshot, not an active writer store.
    names = sorted(p.name for p in (source / 'knowledge').glob('*.json'))
    if not names:
        raise ValueError('No projects')
    contents = {name: read_regular(source / 'knowledge', name) for name in names}
    with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as directory:
        root = Path(directory)
        (root / 'knowledge').mkdir(mode=0o700)
        for name, data in contents.items():
            p = root / 'knowledge' / name
            p.write_bytes(data)
            p.chmod(0o600)
        projects = load(root)
        build(root, projects)
        for relative, expected in context_views(projects).items():
            if (root / 'context' / relative).read_text() != expected:
                raise ValueError('Projection mismatch')
        records = sum(len(p['records']) for p in projects)
        for project in projects:
            packet = context_packet(project, '', 100000)
            if packet['revision'] != project['revision']:
                raise ValueError('Packet revision mismatch')
        with closing(sqlite3.connect(root / '.local/shared-truth.sqlite3')) as db:
            if db.execute('SELECT COUNT(*) FROM records').fetchone()[0] != records:
                raise ValueError('Index count mismatch')
        if any((root / 'knowledge' / name).read_bytes() != data for name, data in contents.items()):
            raise ValueError('Canonical snapshot changed')
    if names != sorted(p.name for p in (source / 'knowledge').glob('*.json')) or any(read_regular(source / 'knowledge', name) != data for name, data in contents.items()):
        raise ValueError('Source snapshot changed; quiesce writers')
    return {'status': 'private-compatibility-pass', 'projects': len(projects), 'records': records,
            'source_canonical_unchanged': True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--instance', type=Path, required=True)
    args = p.parse_args()
    try:
        # Capture library diagnostics; never echo private input or exception values.
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            result = verify(args.instance)
        print(json.dumps(result))
        return 0
    except Exception:
        print('Private compatibility failed. Inspect locally; no record values were emitted.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
