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
        if path.name == '.DS_Store' or path.suffix == '.pyc' or '__pycache__' in path.relative_to(directory).parts:
            continue
        if path.is_file():
            result[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', type=Path, default=Path(os.environ.get('CODEX_HOME', Path.home() / '.codex')) / 'skills')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--verify-only', action='store_true', help='Check the entire backup without installing')
    parser.add_argument('--group', choices=('codex', 'creative', 'feishu'), default='codex',
                        help='Restore only the specified group. Defaults to the personal Codex directory.')
    parser.add_argument('--replace', action='store_true', help='Back up differing destinations before replacement')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    groups = {'codex': 'skills', 'creative': 'collections/creative', 'feishu': 'collections/feishu/skills'}
    manifests = [('checksums.json', ('skills',)), ('archive-checksums.json', ('collections', 'variants'))]
    for manifest, folders in manifests:
        if not args.verify_only and groups[args.group].split('/')[0] not in folders:
            continue
        recorded = json.loads((root / manifest).read_text(encoding='utf-8'))
        actual = {}
        for folder in folders:
            content = hashes(root / folder)
            if not content:
                sys.exit('Missing, empty or unsafe folder: ' + folder)
            actual.update({folder + '/' + key: value for key, value in content.items()})
        if actual != recorded:
            changed = sorted(k for k in actual.keys() | recorded.keys() if actual.get(k) != recorded.get(k))
            sys.exit('Checksum verification failed; no files installed. Check: ' + ', '.join(changed[:5]))
        if args.verify_only:
            print(f'{manifest}: {len(actual)} files verified.')
    if args.verify_only:
        return
    source_root = root / groups[args.group]
    dest = args.dest.expanduser().resolve()
    plans = []
    for source in sorted(source_root.iterdir()):
        if source.name == '.DS_Store' and source.is_file():
            continue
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
        shutil.copytree(source, target, ignore=shutil.ignore_patterns('.DS_Store', '*.pyc', '__pycache__'))
        if hashes(target) != hashes(source):
            sys.exit('Post-install checksum mismatch: ' + str(target))
    print('Verified ' + str(len(plans)) + ' skills in group ' + args.group + '.')


if __name__ == '__main__':
    main()
