import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / '.agents/skills/x-post-production/scripts'
sys.path.insert(0, str(SCRIPTS))
from post_packet import COPY_SCORES, VISUAL_SCORES, sha, subject


def scratch():
    root = Path.home() / 'scratch/main-x-post-tests'
    root.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=root)


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def draft(root, visual=False):
    bundle = ROOT / '.agents/skills/rahil-design'
    (root / 'copy.txt').write_text('What would distinguish a lost response from a failed operation?')
    row = {'schema_version': 1, 'id': 'retry-question', 'stage': 'draft', 'producer': 'producer-fixture',
           'account': 'personal', 'identity': {'owner': 'rahil-design',
             'version': (bundle / 'VERSION').read_text().strip(), 'tokens_sha256': sha(bundle / 'assets/tokens.json')},
           'reader': 'Learners debugging retries', 'takeaway': 'Define what a timeout tells us.',
           'format': 'text', 'visual_kind': 'none', 'claims': [],
           'artifacts': [{'role': 'copy', 'path': 'copy.txt', 'sha256': sha(root / 'copy.txt')}],
           'checks': [], 'reviews': []}
    if visual:
        row.update(format='visual', visual_kind='numeric')
        for role, filename in [('visual_source', 'card.html'), ('media', 'card.png'), ('alt', 'alt.txt'),
                               ('feed_360', 'feed360.png'), ('feed_390', 'feed390.png')]:
            (root / filename).write_text('Synthetic packet fixture; not a rendered/approved visual')
            row['artifacts'].append({'role': role, 'path': filename, 'sha256': sha(root / filename)})
    write(root / 'post-review.json', row)
    return row


def complete(root, row):
    """Synthetic declarations exercise receipt binding, never certify real artwork."""
    current = subject(row)
    checks = {'preflight'}
    reviews = {'copy'} | ({'sources'} if row['claims'] else set())
    if row['visual_kind'] != 'none':
        checks |= {'feed', 'layout', 'palette'}
        reviews.add('visual')
    if row['visual_kind'] == 'numeric':
        checks.add('figure')
    for kind, names in [('checks', checks), ('reviews', reviews)]:
        for name in sorted(names):
            evidence = f'{kind}-{name}.txt'
            (root / evidence).write_text('SYNTHETIC receipt-binding test, not a performed production check.')
            receipt = {'role': name, 'subject_sha256': current, 'evidence': evidence,
                       'evidence_sha256': sha(root / evidence)}
            if kind == 'checks':
                receipt.update(passed=True, command='synthetic-fixture-command')
            else:
                scores = COPY_SCORES if name == 'copy' else VISUAL_SCORES if name == 'visual' else set()
                receipt.update(reviewer='independent-fixture', verdict='pass', findings=[],
                               scores={k: 4 for k in scores})
            file = f'{kind}-{name}.json'
            write(root / file, receipt)
            row[kind].append(file)
    write(root / 'post-review.json', row)


def cli(root, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / 'check_post.py'), *args,
                           str(root / 'post-review.json')], capture_output=True, text=True)


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, text=True).stdout


def repo(root):
    git(root, 'init', '-q')
    git(root, 'config', 'user.email', 'fixture@example.invalid')
    git(root, 'config', 'user.name', 'Synthetic Fixture')
    for name in ['scripts/hooks/x_post_guard.py', '.githooks/pre-commit',
                 '.agents/skills/rahil-design/VERSION', '.agents/skills/rahil-design/assets/tokens.json']:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    shutil.copytree(SCRIPTS, root / '.agents/skills/x-post-production/scripts',
                    ignore=shutil.ignore_patterns('__pycache__'))
    git(root, 'add', '.')
    git(root, 'commit', '-qm', 'Synthetic hook fixture')
