#!/usr/bin/env python3
"""Fail-closed publication inventory and heuristic scan. Human privacy review is still required."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def audit(root, approved=None):
    root = Path(root).absolute()
    manifest_bytes = (root / 'PUBLICATION.json').read_bytes()
    if approved and digest(manifest_bytes) != approved:
        raise ValueError('Approval digest mismatch')
    files = json.loads(manifest_bytes)['files']
    if not isinstance(files, dict) or not files:
        raise ValueError('Empty inventory')
    expected = set(files) | {'PUBLICATION.json'}
    for name in expected:
        path = PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or str(path) != name or '.git' in path.parts:
            raise ValueError('Unsafe inventory path')
    actual = set()
    def walk(directory):
        for path in directory.iterdir():
            relative = path.relative_to(root)
            if path.is_symlink():
                raise ValueError('Symlink refused')
            if path.is_dir():
                if relative == Path('.git') or path.name == '__pycache__':
                    continue
                walk(path)
            elif path.is_file():
                if path.stat().st_nlink != 1:
                    raise ValueError('Hardlink refused')
                actual.add(relative.as_posix())
            else:
                raise ValueError('Special file refused')
    walk(root)
    if actual != expected:
        raise ValueError('Unlisted or missing publication file')
    if (root / '.git').exists():
        result = subprocess.run(['git', '-C', str(root), 'ls-files', '-z'], capture_output=True, check=True)
        tracked = set(result.stdout.decode().strip('\0').split('\0')) - {''}
        if tracked != expected:
            raise ValueError('Git index differs from publication inventory')
        for name in sorted(expected):
            staged = subprocess.check_output(['git', '-C', str(root), 'show', ':' + name])
            if staged != (root / name).read_bytes():
                raise ValueError('Staged content differs from reviewed files')
    patterns = [r'gh[pousr]_[A-Za-z0-9]{20,}', r'AKIA[0-9A-Z]{16}',
                r'sk-[A-Za-z0-9_-]{20,}', r'-----BEGIN [A-Z ]*PRIVATE KEY-----',
                r'/opt/' + r'data/', r'\b(?:10|127)\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
                r'\b192\.168\.\d{1,3}\.\d{1,3}\b']
    for name in sorted(expected):
        data = (root / name).read_bytes()
        if name in files and digest(data) != files[name]:
            raise ValueError('Changed file digest')
        content = data.decode('utf-8')
        if '\x00' in content or any(re.search(pattern, content) for pattern in patterns):
            raise ValueError('Sensitive-looking content requires local review')
        for email in re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', content):
            if email.split('@')[1] not in ('example.com', 'example.org', 'example.net', 'example.invalid', 'users.noreply.github.com'):
                raise ValueError('Non-example email requires local review')
    return {'status': 'inventory-and-heuristics-pass-not-a-privacy-proof', 'files': len(expected),
            'manifest_sha256': digest(manifest_bytes)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--approved-manifest-sha256')
    args = p.parse_args()
    try:
        print(json.dumps(audit(args.root, args.approved_manifest_sha256)))
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print('Publication refused: inventory, content, index or approval mismatch. Inspect privately.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
