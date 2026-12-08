#!/usr/bin/env python3
"""Check managed X drafts on edit and staged packets on commit; never approves release."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MANAGED = 'exports/x-posts/'
SKILL = '.agents/skills/x-post-production/'
IDENTITY = '.agents/skills/rahil-design/'
CHECK = SKILL + 'scripts/check_post.py'


def git(*args, input=None):
    return subprocess.run(['git', '-C', str(REPO), *args], input=input,
                          capture_output=True, check=True).stdout


def run(root, directories):
    errors = []
    for directory in sorted(set(directories)):
        folder = root / directory
        # Deleting a complete packet is allowed; partial deletion is checked.
        if not folder.exists() or not any(p.is_file() for p in folder.rglob('*')):
            continue
        manifest = folder / 'post-review.json'
        if not manifest.is_file():
            errors.append(f'{directory}: missing post-review.json; create a draft packet first')
            continue
        result = subprocess.run([sys.executable, str(root / CHECK), str(manifest)],
                                capture_output=True, text=True, timeout=20)
        if result.returncode:
            errors.append(result.stdout.strip() or result.stderr.strip())
    return errors


def packet_directories(paths):
    return {MANAGED + p[len(MANAGED):].split('/')[0] for p in paths
            if p.startswith(MANAGED) and '/' in p[len(MANAGED):]}


def working(paths=None):
    managed = REPO / MANAGED
    if paths is None:
        directories = [p.relative_to(REPO).as_posix() for p in managed.iterdir() if p.is_dir()] if managed.is_dir() else []
    else:
        directories = packet_directories(paths)
    return run(REPO, directories)


def staged(paths):
    directories = packet_directories(paths)
    if not directories:
        return []
    scratch = Path.home() / 'scratch/main-x-post-guard'
    scratch.mkdir(parents=True, exist_ok=True)
    mirror = Path(tempfile.mkdtemp(dir=scratch))
    try:
        tracked = git('ls-files', '-z').decode().split('\0')
        prefixes = tuple(d + '/' for d in directories)
        needed = [p for p in tracked if p and (p.startswith(prefixes) or p.startswith(SKILL + 'scripts/')
                  or p in (IDENTITY + 'VERSION', IDENTITY + 'assets/tokens.json'))]
        git('checkout-index', '--prefix=' + str(mirror) + '/', '-z', '--stdin',
            input='\0'.join(needed).encode() + b'\0')
        return run(mirror, directories)
    finally:
        shutil.rmtree(mirror)
        try:
            scratch.rmdir()
        except OSError:
            pass  # another simultaneous guard owns a mirror here


def main():
    hook = len(sys.argv) == 1
    try:
        if hook:
            payload = json.load(sys.stdin)
            tool = payload.get('tool_name')
            value = payload.get('tool_input', {})
            name = value.get('file_path') or value.get('notebook_path')
            if name and tool != 'Bash':
                try:
                    paths = [Path(name).resolve().relative_to(REPO).as_posix()]
                except ValueError:
                    paths = []
                errors = working(paths)
            else:
                errors = working()  # Bash writes need not name their output path
        elif sys.argv[1] == '--staged':
            errors = staged(sys.argv[2:])
        else:
            errors = working(sys.argv[1:])
    except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as error:
        errors = [f'X post guard failed: {error}']
    if errors:
        print('X post production blocked:\n' + '\n'.join(errors), file=sys.stderr)
        return 2 if hook else 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
