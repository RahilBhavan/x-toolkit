"""Behaviour tests for the X desk, run through the CLI on a throwaway copy so the real log is never touched."""
import datetime as dt, http.server, json, os, shutil, subprocess, sys, tempfile, threading, time, unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
EPOCH = 1288834974657


def sid_at(t):  # an X status id carrying time t
    return str((int(t.timestamp() * 1000) - EPOCH) << 22)


def sid_on(date, hour=12):
    from zoneinfo import ZoneInfo
    return sid_at(dt.datetime(*map(int, date.split('-')), hour, tzinfo=ZoneInfo('America/Detroit')))


class Desk(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); self.d = self.tmp / 'desk'
        shutil.copytree(SRC, self.d, ignore=shutil.ignore_patterns('log', 'out', 'tests', '__pycache__'))
        self.env = {**os.environ, 'XDESK_PRIVATE': str(self.tmp / 'private'), 'XDESK_LISTEN': str(self.tmp / 'none.json'),
                    'XDESK_PROJECT_ROOTS': str(self.tmp / 'no-projects'), 'XDESK_NO_GH': '1',     # never the real folders
                    'XDESK_SUGGEST_CMD': 'false', 'XDESK_CHECK_CMD': 'false',                      # never a real model
                    'XDESK_NO_SYSTEMD': '1', 'XDESK_FALLBACK_CMD': str(self.fake_mac()),        # never the real Mac
                    'XDESK_TOTS': str(self.tmp / 'no-t3-tots'),                                     # never the real phone
                    'XDESK_HUMAN_CMD': 'off'}                                                      # never the 2.8 GB detector

    def fake_mac(self):
        p = self.tmp / 'fake_mac.sh'; self.mac_log = self.tmp / 'mac.log'
        p.write_text(f'#!/bin/sh\n{{ echo "TITLE $1"; cat; echo; }} >> {self.mac_log}\n'); p.chmod(0o755); return p

    def tearDown(self): shutil.rmtree(self.tmp)

    def run_(self, *a, env=None):
        return subprocess.run([sys.executable, str(self.d / 'desk.py'), *a], capture_output=True, text=True,
                              cwd=self.d, env=env or self.env)

    def me(self, sid): return f'https://x.com/Bhavanzim/status/{sid}'

    def write(self, name, obj):
        p = self.tmp / name; p.write_text(json.dumps(obj)); return str(p)

    def fill_day(self, date):
        self.run_('post', self.me(sid_on(date, 8)), '--tier', 'made', '--date', date)
        for i in range(4): self.run_('post', self.me(sid_on(date, 9 + i)), '--tier', 'reply', '--date', date)

    # ---- logging
    def test_rejects_other_accounts_and_bad_tiers(self):
        self.assertIn('not @Bhavanzim', self.run_('post', 'https://x.com/other/status/1234567', '--tier', 'made').stderr)
        self.assertIn('invalid choice', self.run_('post', self.me(1234567), '--tier', 'thread2').stderr)

    def test_duplicate_link_counts_once(self):
        sid = sid_on('2026-11-25')
        self.run_('post', self.me(sid), '--tier', 'made', '--date', '2026-11-25')
        r = self.run_('post', f'https://twitter.com/Bhavanzim/status/{sid}?s=20', '--tier', 'made', '--date', '2026-11-25')
        self.assertIn('Already logged', r.stdout)
        self.assertIn('made 1/1 · quick 0/4', self.run_('today', '--date', '2026-11-25').stdout)

    # ---- contract, checks, streak
    def test_contract_checks_and_streak(self):
        self.assertIn('0 of 5 done', self.run_('coach', 'check', '13:00', '--date', '2026-11-25').stdout)
        self.fill_day('2026-11-25')
        self.assertIn('MET', self.run_('today', '--date', '2026-11-25').stdout)
        for at in ('13:00', '18:30', '21:00'):
            self.assertEqual('', self.run_('coach', 'check', at, '--date', '2026-11-25').stdout)  # on track: silent
        self.assertIn('streak 1', self.run_('coach', 'morning', '--date', '2026-11-26').stdout)
        self.assertNotIn('Never miss twice', self.run_('coach', 'morning', '--date', '2026-11-26').stdout)
        r = self.run_('coach', 'check', '21:00', '--date', '2026-11-27').stdout      # Nov 26 missed, Nov 27 behind
        self.assertIn('Never miss twice', r)
        self.assertIn('Missed yesterday', self.run_('coach', 'morning', '--date', '2026-11-27').stdout)

    def test_coach_is_silent_outside_the_sprint(self):
        for a, d in ((('morning',), '2026-11-24'), (('check', '21:00'), '2026-11-24'), (('sunday',), '2026-11-22')):
            self.assertEqual('', self.run_('coach', *a, '--date', d).stdout)

    def test_light_day_is_stored_as_iso_whatever_the_input_form(self):
        r = self.run_('light', '20261203'); self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn('2026-12-03', json.loads((self.d / 'config.json').read_text())['light_days'])
        self.assertNotIn('20261203', json.loads((self.d / 'config.json').read_text())['light_days'])

    def test_manual_reply_count_and_light_day(self):
        self.run_('light', '2026-12-12')
        self.run_('replies', '2', '--date', '2026-12-12')
        self.assertIn('made 0/0 · quick 2/2 · MET', self.run_('today', '--date', '2026-12-12').stdout)

    # ---- plan
    def test_plan_covers_sprint_without_repeats(self):
        self.run_('plan', '--build')
        days = json.loads((self.d / 'made.json').read_text())['days']
        self.assertEqual(30, len(days))
        ids = [x['id'] for x in days if x['kind'] == 'bank']
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual({'satmath'}, {x['kind'] for x in days if dt.date.fromisoformat(x['date']).weekday() == 0})

    # ---- scheduled batches
    def batch(self, start, days=5):
        r = self.run_('batch', start, '--days', str(days), '--no-cards'); self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads((self.d / 'out/batches' / start / 'batch.json').read_text())['slots']

    def test_batch_balances_lanes_and_never_repeats_a_take(self):
        a, b = self.batch('2026-11-27'), self.batch('2026-12-02')
        ids = [s['id'] for s in a + b if s.get('id')]
        self.assertEqual(len(ids), len(set(ids)))
        for d in {s['date'] for s in a}:
            day = [s for s in a if s['date'] == d]
            n = len(json.loads((self.d / 'config.json').read_text())['batch']['slots'])
            self.assertEqual(n, len(day)); self.assertEqual(n, len({s['time'] for s in day}))
            if all(s['lane'] for s in day): self.assertEqual({'btc', 'rwa', 'ai'}, {s['lane'] for s in day})
        made = {x['id'] for x in json.loads((self.d / 'made.json').read_text())['days'] if x['kind'] == 'bank'}
        for s in a:
            if s.get('id') and s['id'] in made: self.assertTrue(s.get('made'), s)   # made takes only on their own day
        self.assertNotEqual(0, self.run_('batch', '2026-11-27', '--no-cards').returncode)   # no silent overwrite

    def test_batch_skips_refresh_and_places_stale_takes_in_time(self):
        slots = self.batch('2026-11-27')
        from xdesk.core import bank
        texts = {b['id']: b for b in bank()}
        for s in slots:
            if s.get('live'): continue
            self.assertNotIn('[REFRESH', s['text']); self.assertEqual('PASS', s['preflight'], s)
            if s.get('expires'): self.assertLessEqual(s['date'], s['expires'])
        self.assertTrue(any(s.get('live') for s in slots if s['date'] == '2026-11-30'))   # Sat Math stays live
        late = self.batch('2026-12-10')
        self.assertFalse([s['id'] for s in late if s.get('id', '').startswith('rwa') and s.get('expires')])

    def test_batch_expiry_rules(self):
        from xdesk.batch import expires
        latest = {'lane': 'btc', 'text': "Strategy's latest buy averaged $1.", 'source': 'Strategy 8-K filed Nov 23, 2026'}
        self.assertEqual(dt.date(2026, 11, 29), expires(latest))
        snap = {'lane': 'rwa', 'text': 'x', 'source': 'https://app.rwa.xyz (as of 2026-11-24, retrieved 2026-11-24)'}
        self.assertEqual(dt.date(2026, 12, 1), expires(snap))
        law = {'lane': 'rwa', 'text': 'x', 'source': 'https://www.congress.gov/x (18 months after = 2027-01-18); retrieved 2026-11-24'}
        self.assertIsNone(expires(law))
        self.assertIsNone(expires({'lane': 'btc', 'text': 'Q3 total', 'source': '10-Q filed Nov 2, 2026'}))

    def test_a_stale_made_take_becomes_a_live_slot(self):
        made = [s for s in self.batch('2026-12-10', 1) if s.get('made')]
        self.assertEqual(1, len(made)); self.assertTrue(made[0].get('live'), made)
        self.assertIn('stale', made[0].get('live_reason', ''))

    def test_a_live_made_slot_says_why_and_hides_the_stale_copy(self):
        made = [s for s in self.batch('2026-12-10', 1) if s.get('made')][0]
        from xdesk.core import take
        self.assertNotIn(take(made['title'].split(':')[0])['text'][:40], made['text'])
        self.assertIn('Why LIVE', (self.d / 'out/batches/2026-12-10/BATCH.md').read_text())

    def test_failed_preflight_is_held_and_reserves_nothing(self):
        fake = self.tmp / 'pf.py'; fake.write_text('import json; print(json.dumps({"result": "FAIL", "findings": ["em dash"]}))')
        cfg = json.loads((self.d / 'config.json').read_text()); cfg['preflight'] = str(fake)
        (self.d / 'config.json').write_text(json.dumps(cfg))
        r = self.run_('batch', '2026-11-27', '--days', '1', '--no-cards'); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(' 0 to schedule', r.stdout); self.assertIn('HELD', r.stdout)   # the CLI counts like BATCH.md
        slots = json.loads((self.d / 'out/batches/2026-11-27/batch.json').read_text())['slots']
        sched = [s for s in slots if not s.get('live')]
        self.assertTrue(sched and all(s.get('held') for s in sched), slots)
        self.assertIn('0 posts to schedule', (self.d / 'out/batches/2026-11-27/BATCH.md').read_text())
        r = subprocess.run([sys.executable, '-c', 'from xdesk import batch; print(sorted(batch.batched_ids()))'],
                           capture_output=True, text=True, cwd=self.d, env=self.env)
        self.assertEqual('[]', r.stdout.strip(), r.stderr)

    def test_batch_slots_decide_made_vs_quick_and_exact_copy_wins(self):
        d = '2026-11-28'
        quick, made_t = 'Strategy bought back more STRC than it bought bitcoin. Here is the split.', 'Strategy has four USD preferreds. Which one pays the most, and who sets its rate?'
        folder = self.d / 'out/batches' / d; folder.mkdir(parents=True)
        (folder / 'batch.json').write_text(json.dumps({'slots': [
            {'date': d, 'time': '08:30', 'lane': 'btc', 'id': 'btc-006', 'made': True, 'text': made_t, 'preflight': 'PASS'},
            {'date': d, 'time': '12:00', 'lane': 'btc', 'id': 'btc-001', 'text': quick, 'preflight': 'PASS'}]}))
        exact = next(t for i, t in self._bank() if i == 'btc-003')   # posted word for word from the bank
        items = [{'url': self.me(sid_on(d, 7)), 'type': 'post', 'text': quick},      # the quick post goes out first
                 {'url': self.me(sid_on(d, 9)), 'type': 'post', 'text': made_t},
                 {'url': self.me(sid_on(d, 10)), 'type': 'post', 'text': exact}]
        self.run_('inbox', 'log', self.write('log.json', {'date': d, 'items': items}))
        rows = (self.d / 'log' / 'posts.csv').read_text().strip().splitlines()[1:]
        by = {r.split(',')[6]: r for r in rows}
        self.assertIn(',take,', by[sid_on(d, 7)]); self.assertIn(',btc-001,', by[sid_on(d, 7)])
        self.assertIn(',made,', by[sid_on(d, 9)]); self.assertIn(',btc-006,', by[sid_on(d, 9)])
        self.assertIn(',btc-003,', by[sid_on(d, 10)])

    def test_an_unbatched_quick_before_the_made_slot_stays_quick(self):
        d, made_t = '2026-11-28', 'Strategy has four USD preferreds. Which one pays the most, and who sets its rate?'
        folder = self.d / 'out/batches' / d; folder.mkdir(parents=True)
        (folder / 'batch.json').write_text(json.dumps({'slots': [
            {'date': d, 'time': '12:00', 'lane': 'btc', 'id': 'btc-006', 'made': True, 'text': made_t, 'preflight': 'PASS'}]}))
        quick = next(t for i, t in self._bank() if i == 'btc-003')
        items = [{'url': self.me(sid_on(d, 7)), 'type': 'post', 'text': quick}, {'url': self.me(sid_on(d, 12)), 'type': 'post', 'text': made_t}]
        self.run_('inbox', 'log', self.write('log.json', {'date': d, 'items': items}))
        by = {r.split(',')[6]: r for r in (self.d / 'log' / 'posts.csv').read_text().strip().splitlines()[1:]}
        self.assertIn(',take,', by[sid_on(d, 7)]); self.assertIn(',made,', by[sid_on(d, 12)])

    def test_an_exact_take_copy_does_not_steal_the_made_slot(self):
        d = '2026-11-28'
        exact = next(t for i, t in self._bank() if i == 'btc-003')
        teaser = exact[:120] + ' Which period sold highest?'   # the made teaser opens like the take
        folder = self.d / 'out/batches' / d; folder.mkdir(parents=True)
        (folder / 'batch.json').write_text(json.dumps({'slots': [
            {'date': d, 'time': '12:00', 'lane': 'btc', 'id': 'btc-006', 'made': True, 'text': teaser, 'preflight': 'PASS'}]}))
        # the made teaser has not gone out; the exact take copy only resembles it, so it must not reserve the made slot
        items = [{'url': self.me(sid_on(d, 7)), 'type': 'post', 'text': exact}]
        self.run_('inbox', 'log', self.write('log.json', {'date': d, 'items': items}))
        row = (self.d / 'log' / 'posts.csv').read_text().strip().splitlines()[-1]
        self.assertIn(',btc-003,', row); self.assertIn(',made,', row)   # first take of the day still counts as made

    def test_an_exact_long_copy_beats_a_teaser_with_the_same_opening(self):
        d, long = '2026-11-29', 'x ' * 130 + 'the exact take ends here.'
        folder = self.d / 'out/batches' / d; folder.mkdir(parents=True)
        (folder / 'batch.json').write_text(json.dumps({'slots': [
            {'date': d, 'id': 'a', 'text': 'x ' * 130 + 'a different teaser.'}, {'date': d, 'id': 'b', 'text': long}]}))
        r = subprocess.run([sys.executable, '-c', 'import sys, datetime as d; from xdesk import batch; '
                            'print(batch.slot_for(sys.argv[1], d.date(2026, 11, 29))["id"])', long],
                           capture_output=True, text=True, cwd=self.d, env=self.env)
        self.assertEqual('b', r.stdout.strip(), r.stderr)

    def test_log_matches_a_batch_teaser_to_its_take(self):
        d, teaser = '2026-11-28', 'Strategy has four USD preferreds. Which one pays the most, and who sets its rate?'
        folder = self.d / 'out/batches' / d; folder.mkdir(parents=True)
        (folder / 'batch.json').write_text(json.dumps({'slots': [{'date': d, 'time': '08:30', 'lane': 'btc', 'id': 'btc-006',
                                                                  'made': True, 'text': teaser, 'preflight': 'PASS'}]}))
        f = self.write('log.json', {'date': d, 'items': [{'url': self.me(sid_on(d, 9)), 'type': 'post', 'text': teaser}]})
        self.assertIn('logged 1', self.run_('inbox', 'log', f).stdout)
        row = (self.d / 'log' / 'posts.csv').read_text().strip().splitlines()[-1]
        self.assertIn(',btc-006,', row); self.assertIn(',made,', row)

    def test_scout_facts_exclude_batched_takes(self):
        slots = self.batch('2026-11-27')
        r = subprocess.run([sys.executable, '-c', 'import datetime as d; from xdesk import plan; '
                            'print(" ".join(b["id"] for b in plan.ammo(d.date(2026,11,27), 200)))'],
                           capture_output=True, text=True, cwd=self.d, env=self.env)
        self.assertFalse({s['id'] for s in slots if s.get('id')} & set(r.stdout.split()), r.stderr)

    # ---- Grok's nightly log
    def test_inbox_log_classifies_retries_and_refuses(self):
        made = json.loads((self.d / 'made.json').read_text())['days'][1]   # Nov 26, a bank take
        text = next(b for b in self._bank() if b[0] == made['id'])[1]
        d = '2026-11-26'
        items = [{'url': self.me(sid_on(d, 8)), 'type': 'post', 'text': text},
                 {'url': self.me(sid_on(d, 9)), 'type': 'reply', 'parent_url': f'https://x.com/BigAcct/status/{sid_on(d, 8)}'},
                 {'url': self.me(sid_on(d, 10)), 'type': 'quote', 'target': '@OtherAcct'},
                 {'url': self.me(sid_on(d, 11)), 'type': 'post', 'text': 'A one-line opinion, no bank match.'},
                 {'url': f'https://x.com/someoneelse/status/{sid_on(d, 12)}', 'type': 'post'}]
        f = self.write('log.json', {'date': d, 'items': items})
        r = self.run_('inbox', 'log', f).stdout
        self.assertIn('logged 4, duplicate 0, refused 1', r)
        self.assertIn('made 1/1 · quick 3/4', r)
        self.assertIn('logged 0, duplicate 4, refused 1', self.run_('inbox', 'log', f).stdout)   # retry is harmless
        self.assertIn(f'## {made["id"]}\nused: ', (self.d / 'bank' / f'{made["lane"]}.md').read_text())
        log = (self.d / 'log' / 'posts.csv').read_text()
        self.assertIn(',bigacct,', log); self.assertIn(',otheracct,', log)

    def _bank(self):
        import re
        out = []
        for p in (self.d / 'bank').glob('*.md'):
            for blk in re.split(r'^## ', p.read_text(), flags=re.M)[1:]:
                h, _, body = blk.partition('\n')
                out.append((h.strip(), re.sub(r'^(source|used|status|checked):.*\n?', '', body, flags=re.M).strip()))
        return out

    # ---- Grok's scout candidates
    def test_scout_refuses_unsourced_numbers_old_posts_and_own_posts(self):
        fresh = sid_at(dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=20))
        old = sid_at(dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=30))
        cands = [
            {'target': '@\u2060BigAcct', 'post_url': f'https://x.com/BigAcct/status/{fresh}', 'kind': 'reply', 'fact_id': 'btc-004',
             'draft': 'Strategy held 851,305 BTC on Nov 22, 2026, from 672,497 on Dec 28, 2025.', 'why': 'asked about holdings'},
            {'target': '@BigAcct', 'post_url': f'https://x.com/BigAcct/status/{fresh}', 'kind': 'reply', 'fact_id': 'btc-004',
             'draft': 'Strategy held 900,000 BTC on Nov 22.', 'why': 'made-up number'},
            {'post_url': f'https://x.com/BigAcct/status/{old}', 'kind': 'quote', 'fact_id': 'btc-004', 'draft': 'Strategy held 851,305 BTC.'},
            {'post_url': self.me(fresh), 'kind': 'reply', 'fact_id': 'btc-004', 'draft': 'Strategy held 851,305 BTC.'},
            {'target': '@\u2060OtherAcct', 'post_url': f'https://x.com/BigAcct/status/{fresh}', 'kind': 'reply',
             'fact_id': 'btc-004', 'draft': 'Strategy held 851,305 BTC.'}]
        r = self.run_('inbox', 'scout', self.write('scout.json', {'candidates': cands})).stdout
        self.assertIn('1 checked, 4 refused', r)
        self.assertIn('numbers not in the cited fact: 900000', r)
        self.assertIn('target does not match the post link', r)
        self.assertIn('h old', r); self.assertIn('his own posts', r)

    # ---- delivery
    def test_notify_posts_to_webhook_without_printing_secrets(self):
        got = []
        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(s):
                got.append((s.headers.get('Authorization'), json.loads(s.rfile.read(int(s.headers['content-length'])))))
                s.send_response(200); s.end_headers()
            def log_message(s, *a): pass
        srv = http.server.HTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
        conf = self.write('listen.json', {'url': f'http://127.0.0.1:{srv.server_port}/hook', 'headers': {'Authorization': 'Bearer s3cret'}})
        r = self.run_('coach', 'morning', '--date', '2026-11-26', '--send', env={**self.env, 'XDESK_LISTEN': conf})
        srv.shutdown(); srv.server_close()
        self.assertIn('sent xdesk.scout_request (HTTP 200)', r.stdout)
        self.assertNotIn('s3cret', r.stdout + r.stderr)
        self.assertEqual('Bearer s3cret', got[0][0])
        self.assertTrue(got[0][1]['ammo']); self.assertIn('btc-001', got[0][1]['text'])

    def test_no_listen_config_saves_to_outbox(self):
        r = self.run_('coach', 'check', '13:00', '--date', '2026-11-26', '--send')
        self.assertIn('no notify.json yet', r.stdout)
        self.assertEqual(1, len(list((self.d / 'out' / 'outbox').glob('*xdesk.nudge.json'))))


    # ---- never silent: Mac fallback, health alerts, slot handoff
    def at(self, t): return {**self.env, 'XDESK_NOW': t}

    def test_unsent_message_also_reaches_the_mac(self):
        r = self.run_('coach', 'check', '13:00', '--date', '2026-11-26', '--send', env=self.at('2026-11-26T13:00'))
        self.assertIn('no notify.json yet', r.stdout); self.assertIn('Mac notified', r.stdout)
        log = self.mac_log.read_text()
        self.assertIn('TITLE X desk 13:00', log); self.assertIn('0 of 5 done', log)
        self.assertIn('X desk problem:', log); self.assertIn('Grok link not set up', log)   # the health alert rides along

    def test_failed_webhook_counts_and_alerts_once_a_day(self):
        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(s): s.rfile.read(int(s.headers['content-length'])); s.send_response(500); s.end_headers()
            def log_message(s, *a): pass
        srv = http.server.HTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
        conf = self.write('listen.json', {'url': f'http://127.0.0.1:{srv.server_port}/hook', 'headers': {'Authorization': 'Bearer s3cret'}})
        env = {**self.at('2026-11-26T13:00'), 'XDESK_LISTEN': conf}
        r = self.run_('coach', 'check', '13:00', '--date', '2026-11-26', '--send', env=env)
        self.assertIn('send failed (HTTPError 500)', r.stdout); self.assertIn('Mac notified', r.stdout)
        self.assertNotIn('s3cret', r.stdout + r.stderr)
        self.assertIn('1 send(s) to Grok failed', self.mac_log.read_text())
        before = self.mac_log.read_text().count('X desk problem')
        self.run_('health', '--send', env=env)                        # same problems, same day: no second alert
        srv.shutdown(); srv.server_close()
        self.assertEqual(before, self.mac_log.read_text().count('X desk problem'))

    def test_health_flags_silent_grok_until_it_answers(self):
        conf = self.write('listen.json', {'url': 'http://127.0.0.1:9/none', 'headers': {}})
        priv = self.tmp / 'private'; priv.mkdir(exist_ok=True)
        (priv / 'delivery.json').write_text(json.dumps({'first_ok': '2026-11-25T07:45:00', 'last_ok': '2026-11-26T23:30:00', 'fails': 0}))
        env = {**self.at('2026-11-27T08:00'), 'XDESK_LISTEN': conf}
        r = self.run_('health', env=env).stdout
        self.assertIn('Grok sent no scout candidates for Thu Nov 26', r)
        self.assertIn('Grok did not log your posts for Thu Nov 26', r)
        self.assertIn('0 posts logged for Thu Nov 26', r)
        self.assertIn('No posts queued for Sat Nov 28', r)
        self.run_('inbox', 'scout', self.write('s.json', {'date': '2026-11-26', 'candidates': []}), env=self.at('2026-11-26T09:00'))
        self.run_('inbox', 'log', self.write('l.json', {'date': '2026-11-26', 'items': [
            {'url': self.me(sid_on('2026-11-26', 10)), 'type': 'reply', 'text': 'x'}]}), env=self.at('2026-11-26T23:31'))
        r = self.run_('health', env=env).stdout
        self.assertNotIn('scout candidates', r); self.assertNotIn('did not log', r); self.assertNotIn('0 posts logged', r)

    def test_slot_hands_over_the_due_post_once(self):
        b = self.d / 'out' / 'batches' / '2026-11-26'; b.mkdir(parents=True)
        (b / 'batch.json').write_text(json.dumps({'slots': [
            {'date': '2026-11-26', 'time': '08:30', 'lane': 'btc', 'id': 'btc-001', 'text': 'Exact slot text 851,305 BTC.',
             'source': 'https://www.sec.gov/x'},
            {'date': '2026-11-26', 'time': '12:00', 'lane': 'ai', 'live': True, 'live_reason': 'needs numbers', 'title': 'x', 'text': 'Live [REFRESH n]'},
            {'date': '2026-11-26', 'time': '16:00', 'lane': 'rwa', 'id': 'rwa-002', 'held': 'news', 'text': 'held'}]}))
        r = self.run_('coach', 'slot', '08:15', '--date', '2026-11-26').stdout
        self.assertIn('**Post at 08:30** · btc · btc-001', r); self.assertIn('Approve: https://x.com/intent/post?text=Exact+slot+text+851%2C305+BTC%2E\n', r)   # the exact text, in X's composer
        self.assertIn('Reply 1 (source): https://www.sec.gov/x', r); self.assertNotIn('Live', r)
        live = self.run_('coach', 'slot', '11:45', '--date', '2026-11-26').stdout
        self.assertIn('LIVE: needs numbers', live); self.assertIn('Live [REFRESH n]', live); self.assertNotIn('Approve:', live)
        self.assertEqual('', self.run_('coach', 'slot', '15:45', '--date', '2026-11-26').stdout)   # held
        self.assertEqual('', self.run_('coach', 'slot', '10:00', '--date', '2026-11-26').stdout)   # nothing due
        self.run_('post', self.me(sid_on('2026-11-26', 8)), '--tier', 'made', '--bank', 'btc-001', '--date', '2026-11-26')
        self.assertEqual('', self.run_('coach', 'slot', '08:15', '--date', '2026-11-26').stdout)   # already posted

    # ---- analysis (synthetic export: column names from the hub's alias map, numbers invented for the test)
    def test_analyze_joins_export_with_log(self):
        d = '2026-11-26'; rows = []
        for i in range(5):
            mine, parent = sid_on(d, 9 + i), sid_on(d, 9 + i)
            parent = str(int(mine) - ((10 * 60 * 1000) << 22))          # their post 10 minutes earlier
            self.run_('post', self.me(mine), '--tier', 'reply', '--target', 'BigAcct', '--parent',
                      f'https://x.com/BigAcct/status/{parent}', '--date', d)
            rows.append(f'{mine},https://x.com/Bhavanzim/status/{mine},@BigAcct reply {i},{d} 10:00,{100 * (i + 1)},{i},{i % 2}')
        csvp = self.tmp / 'export.csv'
        csvp.write_text('Post id,Post Link,Post text,Date,Impressions,Profile visits,New follows\n' + '\n'.join(rows) + '\n')
        r = self.run_('analyze', str(csvp))
        self.assertEqual('', r.stderr, r.stderr)
        self.assertIn('5 matched to the desk log', r.stdout)
        self.assertIn('| @bigacct | - | 5 | 300 | 2.00 | 0.40 |', r.stdout)
        self.assertIn('| under 15 min | 5 | 300 |', r.stdout)

    def test_notify_setup_validates_and_locks_file(self):
        bad = subprocess.run([sys.executable, str(self.d / 'desk.py'), 'notify-setup'], input='nope\n', capture_output=True, text=True, env=self.env)
        self.assertIn('paste the webhook URL', bad.stderr)
        env = {**self.env, 'XDESK_LISTEN': str(self.tmp / 'notify.json')}
        ok = subprocess.run([sys.executable, str(self.d / 'desk.py'), 'notify-setup'], input='https://example.invalid/h\nAuthorization: Bearer k\n',
                            capture_output=True, text=True, env=env)
        self.assertIn('saved notify.json', ok.stdout); self.assertNotIn('Bearer k', ok.stdout)
        self.assertEqual(0o600, (self.tmp / 'notify.json').stat().st_mode & 0o777)


if __name__ == '__main__':
    unittest.main()


class CardNumbers(unittest.TestCase):
    def test_card_numbers_must_come_from_the_take(self):
        from xdesk import card
        t = {'text': 'Opus is 52% of sessions, Oct 8 to Nov 24.', 'source': 'usage table'}
        s = {'headline': 'Opus leads', 'dek': 'Oct 8 to Nov 24', 'source': 'x',
             'rows': [{'label': 'Sessions', 'display': '52%'}, {'label': 'Output', 'display': '68%'}]}
        self.assertEqual(card.check_numbers(s, t), ['68%'])
        s['rows'].pop()
        self.assertEqual(card.check_numbers(s, t), [])

    def test_magnitudes_count_and_scale_labels_stay_on_the_card(self):
        from xdesk import card
        t = {'text': 'It raised $2M in seed money.', 'source': 'filing'}
        self.assertEqual(card.check_numbers({'rows': [{'display': '$2B'}], 'post': 'x'}, t), ['2B'])
        self.assertEqual(card.check_numbers({'rows': [{'display': '$2M'}], 'post': 'x'}, t), [])
        self.assertEqual(card.check_numbers({'rows': [{'display': '2 seeds'}], 'post': 'x'}, t), [])   # bare numbers keep working
        s = {'rows': [{'display': '$2M'}], 'derived': [{'show': '$5B', 'unit': True}], 'unit': '= $5B', 'post': 'It is now $5B.'}
        self.assertEqual(card.check_numbers(s, t), ['5B'])   # the unit label is fine on the card, not as a claim in the post
        self.assertEqual(card.check_numbers({'rows': [{'display': '$2b'}], 'post': 'x'}, t), ['2B'])   # case does not hide it

    def test_a_value_must_match_what_its_display_shows(self):
        from xdesk import card
        ok = {'rows': [{'label': 'A', 'value': 1750, 'display': '$1.75B'}, {'label': 'B', 'value': 980, 'display': '$0.98B'}]}
        pct = {'rows': [{'label': 'F', 'value': 24.01, 'display': '24.01%', 'prior': 18.27, 'prior_display': '18.27% then'}]}
        self.assertEqual(card.check_values(ok), []); self.assertEqual(card.check_values(pct), [])
        ok['rows'][0]['value'] = 1820
        self.assertEqual(len(card.check_values(ok)), 1)
        mixed = {'rows': [{'label': 'A', 'value': 1750, 'display': '$1.75B'}, {'label': 'B', 'value': 425, 'display': '$425M'}]}
        self.assertEqual(card.check_values(mixed), [])          # one conversion ($M) across $B and $M displays
        tenth = {'rows': [{'label': 'F', 'value': 24.01, 'display': '24.01%'}, {'label': 'O', 'value': 2.226, 'display': '22.26%'},
                          {'label': 'C', 'value': 14.31, 'display': '14.31%'}]}
        self.assertEqual(len(card.check_values(tenth)), 1)      # off by a power of ten against the card's other values
        allten = {'rows': [{'label': k, 'value': v / 10, 'display': f'{v}%'} for k, v in (('S', 52), ('O', 68), ('C', 83))]}
        self.assertEqual(len(card.check_values(allten)), 3)     # percentages are plotted 1:1 even when every row agrees

    def test_shipped_specs_pass_the_number_check(self):
        from xdesk import card, core
        for p in (core.HERE / 'cards').glob('*.json'):
            self.assertEqual(card.check_numbers(card.spec(p.stem), core.take(p.stem)), [], p.name)


class CardChecks(unittest.TestCase):
    def test_derived_numbers_must_recompute_from_the_take(self):
        from xdesk import card
        t = {'text': 'Buybacks $1.75B, bitcoin $425M.', 'source': ''}
        s = {'headline': 'Buybacks got about 4× bitcoin.', 'dek': '', 'source': '', 'rows': [],
             'derived': [{'show': '4×', 'expr': '1.75 * 1000 / 425', 'digits': 0}]}
        self.assertEqual(card.check_numbers(s, t), [])
        s['derived'][0]['show'] = '5×'
        self.assertTrue(card.check_numbers(s, t))
        s['derived'][0] = {'show': '4×', 'expr': '1.80 * 1000 / 425', 'digits': 0}   # 1.80 isn't in the take
        self.assertTrue(card.check_numbers(s, t))

    def test_formulas_need_a_take_number_units_and_ranks_are_declared(self):
        from xdesk import card
        t = {'text': 'USDY $2.37B. USYC $2.02B. iBENJI $1.72B. BUIDL is fourth at $1.55B.', 'source': ''}
        rows = [{}, {}, {}, {}]
        s = {'headline': 'BUIDL is fourth.', 'rows': rows, 'label': '3',
             'derived': [{'show': '3', 'expr': '(100 + 100 + 100) / 100'}]}     # passes any integer: refused
        self.assertTrue(card.check_numbers(s, t))
        s['derived'] = [{'show': '3', 'rank': True}]
        self.assertEqual(card.check_numbers(s, t), [])
        s['label'], s['derived'] = '5', [{'show': '5', 'rank': True}]             # only 4 rows
        self.assertTrue(card.check_numbers(s, t))
        s['label'], s['derived'] = '$0.1B', [{'show': '$0.1B', 'unit': True}]
        self.assertEqual(card.check_numbers(s, t), [])
        s['label'], s['derived'] = '$0.3B', [{'show': '$0.3B', 'unit': True}]     # not a round unit
        self.assertTrue(card.check_numbers(s, t))
        s['label'], s['derived'] = '2', []                                         # no longer the whole part of 2.37
        self.assertTrue(card.check_numbers(s, t))

    def test_post_may_not_repeat_the_headline(self):
        from xdesk import card
        s = {'headline': 'Opus writes most and reads most.', 'post': 'Opus writes most and reads most of it.'}
        self.assertEqual(card.check_post(s), ['post repeats the headline'])
        s['post'] = 'Which model does the work in my agent setup?'
        self.assertEqual(card.check_post(s), [])
