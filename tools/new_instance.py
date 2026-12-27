#!/usr/bin/env python3
"""Create a new empty instance outside this trusted framework checkout. No Git/network operations."""
import argparse
import json
from pathlib import Path
import sys
from framework_sync import CORE, digest, read_regular


def create(destination):
    root = Path(__file__).resolve().parents[1]
    destination = Path(destination).absolute()
    if destination.exists() or root == destination or root in destination.parents or destination in root.parents:
        raise ValueError('Destination must be new and outside the framework')
    if any(p.is_symlink() for p in destination.parents):
        raise ValueError('Symlink parents refused')
    release = json.loads(read_regular(root, 'framework-release.json'))
    contents = {name: read_regular(root, name) for name in CORE}
    if set(release['files']) != set(CORE) or any(digest(data) != release['files'][name] for name, data in contents.items()):
        raise ValueError('Release hash mismatch')
    # For a newly created instance only; existing private installations use reviewed upgrade plans.
    for name in ('AGENTS.md', 'instructions/01-read-and-start.md', 'instructions/02-propose-and-writeback.md'):
        contents[name] = read_regular(root, name)
    contents['.framework-lock.json'] = (json.dumps(release, indent=2) + '\n').encode()
    contents['.gitignore'] = b'.local/\n__pycache__/\nknowledge/.lock\nknowledge/.write-*\n'
    contents['README.md'] = b'# Private Shared Truth instance\n\nKeep this repository private. Canonical records belong in knowledge/. Start with AGENTS.md.\nCore code is pinned by .framework-lock.json; only reviewed core releases are imported.\n'
    destination.mkdir(mode=0o700)
    (destination / 'knowledge').mkdir(mode=0o700)
    for name, data in contents.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        target.write_bytes(data)
        target.chmod(0o600)
    return {'status': 'empty-private-instance-created', 'files': len(contents)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination', type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(create(args.destination)))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print('Setup refused: destination or trusted release invalid; inspect locally.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
