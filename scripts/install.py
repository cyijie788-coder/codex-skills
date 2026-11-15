#!/usr/bin/env python3
"""Restore the recorded skill snapshot, verifying files before copying."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from datetime import datetime


def hashes(directory):
    if directory.is_symlink():
        return None
    result = {}
    for path in sorted(directory.rglob('*')):
        if path.is_symlink():
            return None
        if path.is_file():
            result[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', type=Path, default=Path(os.environ.get('CODEX_HOME', Path.home() / '.codex')) / 'skills')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--replace', action='store_true', help='Back up differing destinations before replacement')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    recorded = json.loads((root / 'checksums.json').read_text())
    expected = {key.removeprefix('skills/'): value for key, value in recorded.items()}
    if hashes(root / 'skills') != expected:
        sys.exit('Checksum verification failed; no files installed.')
    dest = args.dest.expanduser().resolve()
    plans = []
    for source in sorted((root / 'skills').iterdir()):
        if not source.is_dir() or not (source / 'SKILL.md').is_file():
            sys.exit('Invalid skill directory: ' + str(source))
        target = dest / source.name
        exists = target.exists() or target.is_symlink()
        same = exists and target.is_dir() and hashes(target) == hashes(source)
        action = 'skip' if same else 'replace' if exists else 'install'
        if action == 'replace' and not args.replace:
            sys.exit('Existing skill differs: ' + str(target) + '; use --replace to back it up first.')
        plans.append((source, target, action))
    for source, target, action in plans:
        print(action + ': ' + str(target))
        if args.dry_run or action == 'skip':
            continue
        if action == 'replace':
            backup = dest.parent / 'skill-backups' / (source.name + '-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target), str(backup))
            print('backup: ' + str(backup))
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, target)
        if hashes(target) != hashes(source):
            sys.exit('Post-install checksum mismatch: ' + str(target))
    print('Verified ' + str(len(plans)) + ' skills. Available on the next Codex turn.')


if __name__ == '__main__':
    main()
