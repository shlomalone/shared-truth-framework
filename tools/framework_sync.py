#!/usr/bin/env python3
"""Stage reviewed core upgrades or outbound candidates; never write an instance or use the network."""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import sys

CORE = ('shared_truth.py', 'shared_repo.py', 'database/schema.sql')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_regular(root, relative):
    root = Path(os.path.abspath(root))
    target = root / relative
    if any(p.is_symlink() for p in (target, *target.parents)):
        raise ValueError('Symlink source refused')
    if not target.is_file() or target.stat().st_nlink != 1:
        raise ValueError('Non-regular or hardlinked source refused')
    return target.read_bytes()


def validate_hashes(files):
    if not isinstance(files, dict) or set(files) != set(CORE):
        raise ValueError('Core paths must match the explicit allowlist exactly')
    if any(not isinstance(v, str) or not re.fullmatch('[0-9a-f]{64}', v) for v in files.values()):
        raise ValueError('Invalid content digest')


def stage(args):
    output = Path(os.path.abspath(args.output))
    # Output must be new and outside both source repositories.
    for source in (getattr(args, 'framework', None), args.instance):
        if source and (output == Path(source).resolve() or Path(source).resolve() in output.parents
                       or output in Path(source).resolve().parents):
            raise ValueError('Review staging must be outside source repositories')
    if output.exists() or any(p.is_symlink() for p in output.parents):
        raise ValueError('Output must be a new directory without symlink parents')
    local = {n: read_regular(args.instance, n) for n in CORE}
    if args.command == 'baseline':
        result = {'version': 'legacy-reviewed-baseline', 'files': {n: digest(local[n]) for n in CORE}}
        payloads = {'framework.lock.json': json.dumps(result, indent=2) + '\n'}
    elif args.command == 'export':
        # These files are UNREVIEWED. This is not a publish command.
        payloads = dict(local)
        payloads['UNREVIEWED.json'] = json.dumps({'status': 'PRIVATE REVIEW ONLY', 'files': {n: digest(local[n]) for n in CORE}}, indent=2) + '\n'
    else:
        release_bytes = read_regular(args.framework, 'framework-release.json')
        if digest(release_bytes) != args.release_sha256:
            raise ValueError('Release manifest differs from the independently approved digest')
        release = json.loads(release_bytes)
        if release.get('schema_version') != 1:
            raise ValueError('Unsupported canonical schema; separate migration review required')
        validate_hashes(release.get('files'))
        # Lock files are private operator inputs; never synchronized upstream.
        lock_path = Path(args.lock)
        lock = json.loads(read_regular(lock_path.parent, lock_path.name))
        validate_hashes(lock.get('files'))
        upstream = {n: read_regular(args.framework, n) for n in CORE}
        if any(digest(upstream[n]) != release['files'][n] for n in CORE):
            raise ValueError('Release file hash mismatch')
        conflicts, patch, local_only = [], [], []
        for name in CORE:
            base, current, incoming = lock['files'][name], digest(local[name]), digest(upstream[name])
            if current == incoming:
                continue
            if incoming == base:
                local_only.append(name)
                continue
            if current != base:
                conflicts.append(name)
                continue
            patch.extend(difflib.unified_diff(local[name].decode('utf-8').splitlines(True),
                         upstream[name].decode('utf-8').splitlines(True), fromfile='a/' + name, tofile='b/' + name))
        if conflicts:
            raise ValueError('Local/upstream conflict in allowlisted core; reconcile in private review')
        payloads = {'upgrade.patch': ''.join(patch),
                    'next-lock.json': json.dumps(release, indent=2) + '\n',
                    'review.json': json.dumps({'status': 'NOT APPLIED', 'local_only': local_only,
                                               'release_manifest_sha256': args.release_sha256}, indent=2) + '\n'}
    output.mkdir(mode=0o700, parents=False)
    for name, content in payloads.items():
        target = output / name
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        target.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
        target.chmod(0o600)
    return {'status': 'staged-private-review-only', 'files': len(payloads)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for command in ('baseline', 'plan', 'export'):
        p = sub.add_parser(command)
        p.add_argument('--instance', required=True, type=Path)
        p.add_argument('--output', required=True, type=Path)
        if command == 'plan':
            p.add_argument('--framework', required=True, type=Path)
            p.add_argument('--lock', required=True, type=Path)
            p.add_argument('--release-sha256', required=True)
    try:
        print(json.dumps(stage(parser.parse_args())))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        # No record values, diffs, local paths or exception payloads in automation logs.
        print('Staging refused: invalid input, changed release, unsafe path or core conflict; review locally.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
