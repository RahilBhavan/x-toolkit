"""Equity desk feed: desk numbers become dated, sourced facts for the morning, the scout and the angle writer."""
import json, shutil, socket, unittest
from pathlib import Path
from test_desk import Desk

FIX = Path(__file__).resolve().parent / 'fixtures' / 'equity'     # trimmed real desk payloads, Nov 25, 2026 close


class Equity(Desk):
    def env_at(self, when, fixtures=FIX, **extra):
        return {**self.env, 'XDESK_NOW': when, 'XDESK_EQUITY_FIXTURES': str(fixtures), **extra}

    def rec(self, date):
        return json.loads((self.d / 'out' / 'equity' / f'{date}.json').read_text())

    def edited(self, name, fn):
        """A copy of the fixtures with one endpoint changed by fn(payload)."""
        f = self.tmp / 'fix'; shutil.copytree(FIX, f, dirs_exist_ok=True)
        p = f / f'{name}.json'; d = json.loads(p.read_text()); fn(d); p.write_text(json.dumps(d)); return f

    def facts(self, date='2026-11-28', **kw):
        r = self.run_('equity', '--date', date, '--refresh', env=self.env_at(f'{date}T07:45', **kw))
        return r, {f['key']: f for f in self.rec(date)['facts']}

    def test_facts_carry_desk_numbers_conditions_dates_and_sources(self):
        r, by = self.facts()
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn('MSTR was $79.96, Net BPS was $85.27 and mNAV was 0.94×', by['mnav']['text'])
        self.assertIn("Strategy's July 2026 net definition", by['mnav']['text'])
        self.assertIn('MSTR close from https://api.nasdaq.com', by['mnav']['source'])               # the market receipt, not a local path
        self.assertIn('MSTR rose 2.8% from the Nov 20, 2026 close to the Nov 25, 2026 close', by['week']['text'])
        self.assertIn('BTC price change +3.7, mNAV premium change -1.0', by['week']['text'])
        self.assertIn("Contributions to MSTR's log return", by['week']['text'])
        self.assertIn('fell 30% to $42,268', by['btc_drop']['text'])
        self.assertIn('from $85.27 to $49.69 (-41.7%)', by['btc_drop']['text'])
        self.assertIn('implied MSTR mark is $46.60', by['btc_drop']['text'])
        self.assertIn('Assumes: mNAV is held at its close value and there is no new financing.', by['btc_drop']['text'])
        self.assertIn('STRF $3,780, STRC $12,688', by['impairment']['text'])     # most senior first
        self.assertIn('0% haircut; a sale haircut raises every price', by['impairment']['text'])
        self.assertIn("model value for Strategy's mNAV is 0.64×", by['justified']['text'])
        self.assertIn('not a price target', by['justified']['text'])
        self.assertIn('raises Net BPS only when mNAV is above 1.01× (SML-006 break-even with a 1% issuance fee)', by['issuance']['text'])
        self.assertIn('tested 240 model-and-horizon cells', by['forecast']['text'])
        self.assertIn('Key figures: Purchase-week estimate per $1: $22.05', by['sml-018']['text'])
        for f in by.values():
            self.assertTrue(f['id'].startswith('eq-20261128-'), f['id'])
            self.assertIn('Strategy Model Lab equity desk', f['source']); self.assertIn(f['as_of'], f['source'])
        # unreviewed, in-review, plumbing and the desk itself never become facts
        self.assertFalse({'sml-008', 'sml-001', 'sml-010', 'sml-026'} & set(by))
        self.assertIn('## Stress test', r.stdout); self.assertIn('**eq-20261128-btc_drop**', r.stdout)
        self.assertIn('Dropped as too old: eq-20261128-week_before', r.stdout)     # week ending Nov 20 is 8 days old

    def test_each_fact_ages_out_on_its_own_date(self):
        old = self.edited('models', lambda d: [m.update(headline_as_of='2026-10-01') for m in d['models']])
        _, by = self.facts(fixtures=old)
        self.assertNotIn('sml-018', by); self.assertIn('mnav', by)
        _, by = self.facts(date='2026-12-03')                      # every fact keeps 7 days
        self.assertFalse({'mnav', 'sml-018'} & set(by))
        self.assertTrue(self.rec('2026-12-03')['stale'])              # no fresh market fact: the feed sends nothing
        figs = self.edited('models', lambda d: [m['figures'].update(as_of='2026-10-01') for m in d['models'] if m.get('figures')])
        _, by = self.facts(fixtures=figs)
        self.assertNotIn('sml-018', by)                             # old key figures age the finding out too

    def test_findings_keep_their_conditions_and_refuse_bad_figures(self):
        _, by = self.facts()
        self.assertIn('descriptive associations over 69 weeks', by['sml-018']['text'])
        self.assertIn('A model result, not a forecast.', by['sml-016']['text'])
        for value in (float('nan'), 'NaN×', '∞×'):
            def nan(d, value=value):
                for m in d['models']:
                    if m['id'] == 'SML-018': m['figures']['values'][0]['value'] = value
            _, by = self.facts(fixtures=self.edited('models', nan))
            self.assertNotIn('nan', by['sml-018']['text'].lower()); self.assertNotIn('Key figures', by['sml-018']['text'])
        def unreviewed(d):
            for m in d['models']:
                if m['id'] == 'SML-016': m.update(review=None, stage='in_review')
        _, by = self.facts(fixtures=self.edited('models', unreviewed))
        self.assertNotIn('sml-016', by); self.assertNotIn('What decides it', by['justified']['text'])

    def test_figures_need_a_date_on_or_before_the_close(self):
        for when in (None, '2026-12-25'):
            def fn(d, when=when):
                for m in d['models']:
                    if m['id'] == 'SML-018':
                        if when: m['figures']['as_of'] = when
                        else: m['figures'].pop('as_of')
            _, by = self.facts(fixtures=self.edited('models', fn))
            self.assertNotIn('Key figures', by['sml-018']['text'])

    def test_a_walkthrough_from_another_day_is_refused(self):
        for fn in (lambda d: d.update(as_of='2026-11-16'), lambda d: d['what_if'].update(as_of='2026-10-01')):
            r, by = self.facts(fixtures=self.edited('walkthrough', fn))
            self.assertEqual(1, r.returncode); self.assertEqual({}, by)

    def test_bad_numbers_never_reach_a_fact_or_a_message(self):
        bad = self.edited('what-if', lambda d: d.update(mstr_price='NaN'))
        r, by = self.facts(fixtures=bad)
        self.assertEqual({}, by); self.assertEqual(1, r.returncode)
        leak = self.edited('what-if', lambda d: d.update(mstr_price='SECRET-HOST box.internal'))
        (self.d / 'out' / 'equity' / '2026-11-28.json').unlink()          # today's cache holds the NaN failure
        r = self.run_('coach', 'morning', env=self.env_at('2026-11-28T07:45', fixtures=leak))
        self.assertIn('SECRET', self.rec('2026-11-28')['error'])           # the detail stays on the box
        self.assertIn('Equity desk: no facts today', r.stdout); self.assertNotIn('SECRET', r.stdout)

    def test_cached_per_day_and_a_corrupt_cache_never_stops_the_morning(self):
        self.facts()
        gone = self.tmp / 'missing'
        r = self.run_('equity', '--date', '2026-11-28', env=self.env_at('2026-11-28T09:00', fixtures=gone))
        self.assertEqual(0, r.returncode, r.stderr); self.assertIn('eq-20261128-mnav', r.stdout)
        cache = self.d / 'out' / 'equity' / '2026-11-28.json'
        bad_list = json.dumps({**self.rec('2026-11-28'), 'facts': None})
        good = self.rec('2026-11-28'); undated = {**good, 'facts': [{**good['facts'][0], 'as_of': None}] + good['facts'][1:]}
        for bad in ('', '{"facts": null}', bad_list, json.dumps(undated), json.dumps({**good, 'version': 1})):   # empty, invalid, old format
            cache.write_text(bad)
            r = self.run_('coach', 'morning', env=self.env_at('2026-11-28T07:45', fixtures=gone))
            self.assertEqual('', r.stderr); self.assertIn('X desk', r.stdout); self.assertIn('Equity desk: no facts today', r.stdout)
            cache.write_text(bad)
            r = self.run_('coach', 'morning', env=self.env_at('2026-11-28T07:45'))       # refetched, not reused
            self.assertIn('Equity desk (Nov 25, 2026 close)', r.stdout)

    def test_stale_desk_data_sends_no_facts(self):
        r = self.run_('coach', 'morning', env=self.env_at('2026-12-10T07:45'))
        self.assertIn('Equity desk data is from Nov 25, 2026, 15 days old', r.stdout)
        pack = json.loads((self.d / 'out' / 'facts' / '2026-12-10.json').read_text())
        self.assertFalse([a for a in pack['ammo'] if a['id'].startswith('eq-')])

    def test_desk_down_is_one_line_and_never_a_missing_morning(self):
        s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()     # nothing listens here
        env = {**self.env, 'XDESK_NOW': '2026-11-28T07:45', 'XDESK_EQUITY_URL': f'http://127.0.0.1:{port}'}
        r = self.run_('coach', 'morning', env=env)
        self.assertIn('X desk', r.stdout); self.assertIn('Equity desk: no facts today', r.stdout)
        self.assertEqual(1, self.run_('equity', '--date', '2026-11-28', '--refresh', env=env).returncode)

    def test_fresh_facts_reach_the_scout_pack_and_the_morning(self):
        r = self.run_('coach', 'morning', env=self.env_at('2026-11-28T07:45'))
        self.assertIn('Equity desk (Nov 25, 2026 close):', r.stdout)
        pack = json.loads((self.d / 'out' / 'facts' / '2026-11-28.json').read_text())
        ids = {a['id'] for a in pack['ammo']}
        self.assertIn('eq-20261128-mnav', ids); self.assertIn('eq-20261128-sml-018', ids)

    def test_scout_can_cite_a_desk_fact_and_invented_numbers_are_refused(self):
        env = self.env_at('2026-11-28T08:00')
        self.run_('equity', '--date', '2026-11-28', env=env)
        good = {'kind': 'post', 'fact_id': 'eq-20261128-mnav',
                'draft': 'At the Nov 25 close MSTR was $79.96 against $85.27 of Net BPS, an mNAV of 0.94.', 'why': 'w'}
        bad = {**good, 'draft': 'At the Nov 25 close MSTR was $79.96 against $91.10 of Net BPS.'}
        stale = {**good, 'fact_id': 'eq-20261121-mnav'}
        r = self.run_('inbox', 'scout', self.write('s.json', {'candidates': [good, bad, stale]}), env=env).stdout
        self.assertIn('1 checked, 2 refused', r)
        self.assertIn('numbers not in the cited fact: 91.10', r)
        self.assertIn("fact_id 'eq-20261121-mnav' is not a checked take", r)

    def test_angle_writer_can_cite_a_desk_fact_and_sees_its_source(self):
        from test_agents import TREND_URL
        env = self.env_at('2026-11-28T10:31')
        self.run_('equity', '--date', '2026-11-28', env=env)
        draft = {'trend': 0, 'kind': 'quote', 'lane': 'btc', 'fact_id': 'eq-20261128-mnav',
                 'draft': 'MSTR closed Nov 25 at $79.96 against $85.27 of Net BPS: 0.94× mNAV, under its bitcoin.',
                 'evidence': ['MSTR was $79.96, Net BPS was $85.27 and mNAV was 0.94×'], 'why': 'adds the definition'}
        m = self.tmp / 'model.json'; m.write_text(json.dumps({'drafts': [draft]}))
        prompt = self.tmp / 'prompt.txt'
        v = self.tmp / 'v.json'; v.write_text(json.dumps({'verdicts': [{'id': 'ang-20261128-1031-1', 'verdict': 'pass', 'reason': 'ok'}]}))
        fake = self.tmp / 'fake_model.sh'; fake.write_text(f'#!/bin/sh\ncat > {prompt}\ncat {m}\n'); fake.chmod(0o755)
        env = {**env, 'XDESK_SUGGEST_CMD': str(fake), 'XDESK_CHECK_CMD': f'cat {v}'}
        body = {'kind': 'trends', 'date': '2026-11-28', 'items': [
            {'lane': 'btc', 'topic': 'MSTR below its bitcoin', 'post_urls': [TREND_URL], 'summary': 's', 'missing': 'the definition'}]}
        r = self.run_('inbox', 'trends', self.write('t.json', body), env=env)
        self.assertIn('fresh angles: 1 checked', r.stdout, r.stdout + r.stderr)
        self.assertIn('MSTR close from https://api.nasdaq.com', prompt.read_text())


if __name__ == '__main__':
    unittest.main()
