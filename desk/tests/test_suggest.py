"""Project census and suggestions, through the CLI, with fake projects and fake models (no real folders, no real model)."""
import datetime as dt, json, os, subprocess, sys, unittest
from pathlib import Path
from test_desk import Desk, sid_at

FAKE = '''import json, sys
sys.stdin.read()
print(open(sys.argv[1]).read())
'''


def git(path, *a):
    subprocess.run(['git', '-C', str(path), *a], check=True, capture_output=True,
                   env={**os.environ, 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'})


class Suggest(Desk):
    def setUp(self):
        super().setUp()
        root = self.tmp / 'projects'; root.mkdir()
        self.env.update(XDESK_PROJECT_ROOTS=str(root))
        self.repo(root / 'nav-audit', 'git@github.com:RahilBhavan/nav-audit.git',
                  '# NAV audit\n\nOne feed posted 588 of 601 NAV values on the next change date.\n',
                  ['Measure feed delay: 588 of 601 on the next date', 'Fix path in /home/rahil/projects/nav-audit/run.sh and mail me@example.com'])
        self.repo(root / 'agent-box', '', '# Agent box\n\nA gate runs one heavy job at a time.\n', ['Add the heavy-job gate: 4 GB free memory'])
        self.repo(root / 'case-acme', '', '# Acme case\n\nConfidential client numbers 42.\n', ['Case work 42'])
        wt = root / 'nav-audit-wt'; git(root / 'nav-audit', 'worktree', 'add', '-q', str(wt))
        (self.tmp / 'fake.py').write_text(FAKE)
        self.vis({'rahilbhavan/nav-audit': 'PUBLIC'})

    def repo(self, path, origin, readme, commits):
        path.mkdir(); git(path, 'init', '-q', '-b', 'main')
        if origin: git(path, 'remote', 'add', 'origin', origin)
        (path / 'README.md').write_text(readme); git(path, 'add', '.')
        for c in commits: git(path, 'commit', '-q', '--allow-empty', '-m', c)

    def vis(self, m):
        p = self.d / 'out' / 'projects' / f'repos-{self.today()}.json'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(m))

    def today(self):
        return subprocess.run([sys.executable, '-c', 'from xdesk.core import now; print(now().date())'], cwd=self.d,
                              capture_output=True, text=True, env=self.env).stdout.strip()

    def models(self, suggestions, verdicts=None):
        s = self.write('s.json', {'suggestions': suggestions})
        self.env['XDESK_SUGGEST_CMD'] = f'{sys.executable} {self.tmp / "fake.py"} {s}'
        if verdicts is None: verdicts = [{'id': f'prj-{self.today().replace("-", "")}-{i}', 'verdict': 'pass', 'reason': 'ok'} for i in range(1, 20)]
        c = self.write('c.json', {'verdicts': verdicts})
        self.env['XDESK_CHECK_CMD'] = f'{sys.executable} {self.tmp / "fake.py"} {c}'

    def good(self, **kw):
        return {'kind': 'text', 'lane': 'rwa', 'project': 'nav-audit', 'draft': 'One feed posted 588 of 601 NAV values on the next change date.',
                'reply1': 'https://github.com/RahilBhavan/nav-audit', 'evidence': ['588 of 601 NAV values on the next change date'], 'why': 'x', **kw}

    def suggest(self):
        r = self.run_('suggest')
        return r, json.loads((self.d / 'out' / 'suggest' / self.today() / 'suggestions.json').read_text())

    # ---- census
    def test_census_skips_worktrees_and_keeps_excluded_projects_textless(self):
        out = self.run_('projects').stdout
        self.assertIn('nav-audit', out); self.assertNotIn('nav-audit-wt', out)
        self.assertIn('excluded: case-competition material', out)
        self.assertIn('PUBLIC', out); self.assertIn('LOCAL', out)
        self.models([])
        self.run_('suggest')
        dg = (self.d / 'out' / 'projects' / f'{self.today()}.json').read_text()
        self.assertNotIn('Acme', dg); self.assertNotIn('42', dg)                 # excluded project text never reaches a model
        self.assertNotIn('/home/rahil', dg); self.assertNotIn('me@example.com', dg)   # scrubbed
        self.assertIn('<path>', dg); self.assertIn('<email>', dg)

    # ---- the gate
    def test_gate_accepts_supported_draft_and_refuses_each_failure(self):
        self.models([
            self.good(),
            self.good(draft='One feed posted 590 of 601 NAV values on the next change date.'),                 # invented number
            self.good(draft='Feeds are always late.', evidence=['feeds are always late']),                     # quote not in the digest
            self.good(project='agent-box', lane='ai', draft='My gate admits a heavy job only with 4 GB free memory.',
                      evidence=['4 GB free memory'], reply1='https://github.com/RahilBhavan/agent-box'),        # links a non-public repo
            self.good(project='agent-box', lane='ai', draft='The heavy-job gate on rahils-macbook-air needs 4 GB free memory.',
                      evidence=['4 GB free memory'], reply1='from my agent setup'),                             # private machine name
            self.good(project='case-acme', draft='Client numbers 42.', evidence=['42']),                       # excluded project
        ])
        r, rec = self.suggest()
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual(1, len(rec['accepted'])); self.assertEqual('588 of 601', rec['accepted'][0]['evidence'][0][:10])
        why = ' | '.join(x['refused'][0] for x in rec['refused'])
        for w in ('numbers not in the evidence: 590', 'evidence not in the project digest', 'not this project\'s public repo',
                  'private term', "project 'case-acme' is not in the digest"):
            self.assertIn(w, why)
        self.assertIn('Text posts (no image)', r.stdout)

    def test_fact_check_fails_closed(self):
        t = self.today().replace('-', '')
        self.models([self.good(), self.good(kind='ammo', draft='Delivery audit: 601 values checked; 588 landed when the issuer changed its number.')],
                    verdicts=[{'id': f'prj-{t}-1', 'verdict': 'drop', 'reason': 'overstated'}])     # no verdict for the second
        _, rec = self.suggest()
        self.assertEqual([], rec['accepted'])
        self.assertEqual(['fact check: overstated', 'fact check: no verdict from the fact checker'], [x['refused'][0] for x in rec['refused']])
        self.env['XDESK_CHECK_CMD'] = 'false'                                                              # checker down: nothing shown
        r = self.run_('suggest', '--refresh'); rec = json.loads((self.d / 'out' / 'suggest' / self.today() / 'suggestions.json').read_text())
        self.assertEqual([], rec['accepted']); self.assertIn('fact check did not run', rec['error'])

    def test_repeat_of_a_bank_take_is_refused(self):
        bank = (self.d / 'bank' / 'rwa.md'); bank.write_text(bank.read_text() + '\n## rwa-999\nstatus: ready\nsource: x\nOne feed posted 588 of 601 NAV values on the next change date.\n')
        self.models([self.good()])
        _, rec = self.suggest()
        self.assertIn('repeats an existing take', rec['refused'][0]['refused'][0])

    # ---- into the morning, the scout and the inbox
    def test_morning_shows_ideas_and_scout_gets_project_facts(self):
        self.models([self.good(), self.good(kind='ammo', draft='Delivery audit: 601 values checked; 588 landed when the issuer changed its number.')])
        date = self.today()
        out = self.run_('coach', 'morning', '--date', date).stdout
        if 'outside' in out or not out.strip(): self.skipTest('today is outside the sprint')
        self.assertIn('From your projects', out); self.assertIn('MENU.md', out)
        pack = json.loads((self.d / 'out' / 'facts' / f'{date}.json').read_text())
        fid = f'prj-{date.replace("-", "")}-2'
        self.assertIn(fid, [a['id'] for a in pack['ammo']])
        from zoneinfo import ZoneInfo
        fresh = sid_at(dt.datetime.now(ZoneInfo('America/Detroit')) - dt.timedelta(minutes=20))
        f = self.write('scout.json', {'kind': 'scout', 'candidates': [
            {'target': '@someone', 'post_url': f'https://x.com/someone/status/{fresh}', 'kind': 'reply', 'fact_id': fid,
             'draft': '588 of 601 NAV values arrived on the next change date in one audit.', 'why': 'missing delivery data'},
            {'kind': 'post', 'fact_id': fid, 'draft': 'I counted NAV delivery: 588 of 601 arrived on the next change date.', 'why': 'standalone'},
            {'kind': 'post', 'fact_id': fid, 'draft': 'I counted NAV delivery: 599 of 601 arrived.', 'why': 'invented'}]})
        card = self.run_('inbox', 'scout', f).stdout
        self.assertIn('2 checked, 1 refused', card); self.assertIn('**post** (standalone, no image)', card)
        self.assertIn('numbers not in the cited fact: 599', card)

    def test_model_failure_never_blocks_the_morning(self):
        self.env['XDESK_SUGGEST_CMD'] = 'false'
        out = self.run_('coach', 'morning', '--date', self.today())
        self.assertEqual(0, out.returncode, out.stderr)
        if out.stdout.strip(): self.assertIn('model exited', out.stdout)

    def test_failed_run_is_retried_not_cached(self):
        self.env['XDESK_SUGGEST_CMD'] = 'false'
        self.assertEqual(1, self.run_('suggest').returncode)       # model down: error recorded
        self.models([self.good()])                                  # model back: the next call runs again
        _, rec = self.suggest()
        self.assertEqual(1, len(rec['accepted'])); self.assertEqual('', rec['error'])
        self.models([])                                             # a good day stays cached
        _, rec = self.suggest()
        self.assertEqual(1, len(rec['accepted']))


if __name__ == '__main__':
    unittest.main()
