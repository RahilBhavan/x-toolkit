"""Content agents: angle writer (Grok trends -> checked quotes), bank promoter, auto-batcher, nightly metrics."""
import csv, json, unittest
from test_desk import Desk, sid_on

TREND_URL = 'https://x.com/BigAcct/status/2000000000000000001'


class Agents(Desk):
    def model(self, drafts, verdicts):
        m = self.tmp / 'model.json'; m.write_text(json.dumps({'drafts': drafts}))
        v = self.tmp / 'verdicts.json'; v.write_text(json.dumps({'verdicts': verdicts}))
        return {**self.env, 'XDESK_NOW': '2026-11-28T10:31', 'XDESK_SUGGEST_CMD': f'cat {m}', 'XDESK_CHECK_CMD': f'cat {v}'}

    def trends(self, env):
        body = {'kind': 'trends', 'date': '2026-11-28', 'items': [
            {'lane': 'btc', 'topic': 'Strategy cost basis', 'post_urls': [TREND_URL], 'summary': 'people argue about cost', 'missing': 'the average'},
            {'lane': 'btc', 'topic': 'buys vs average', 'post_urls': [], 'summary': 's', 'missing': 'm'},
            {'lane': 'nope', 'topic': 'bad lane'}]}
        return self.run_('inbox', 'trends', self.write('t.json', body), env=env)

    GOOD = {'trend': 0, 'kind': 'quote', 'lane': 'btc', 'fact_id': 'btc-002', 'draft': "Strategy's average cost across 851,305 BTC is $75,446.",
            'evidence': ['Its average cost across 851,305 BTC is $75,446.'], 'why': 'adds the average'}
    POST = {'trend': 1, 'kind': 'post', 'lane': 'btc', 'fact_id': 'btc-002', 'draft': "Strategy paid an average of $64,898 per bitcoin in its latest filing, under its $75,446 average cost.",
            'evidence': ["Strategy's latest bitcoin buy averaged $64,898.", 'Its average cost across 851,305 BTC is $75,446.'], 'why': 'w'}

    def test_angle_writer_gates_numbers_and_needs_the_checker(self):
        bad_num = {**self.GOOD, 'draft': 'Strategy holds 900,000 BTC at $75,446.'}
        no_url = {**self.GOOD, 'trend': 1}
        env = self.model([self.GOOD, bad_num, no_url, self.POST],
                         [{'id': 'ang-20261128-1031-1', 'verdict': 'pass', 'reason': 'ok'},
                          {'id': 'ang-20261128-1031-2', 'verdict': 'drop', 'reason': 'overstated'}])
        r = self.trends(env)
        self.assertEqual('', r.stderr, r.stderr)
        self.assertIn('fresh angles: 1 checked', r.stdout)
        self.assertIn(f'QUOTE {TREND_URL}', r.stdout); self.assertIn('851,305 BTC is $75,446', r.stdout)
        rec = json.loads((self.d / 'out' / 'angles' / '2026-11-28.json').read_text())[-1]
        why = ' | '.join(' '.join(x['refused']) for x in rec['refused'])
        self.assertIn('numbers not in the cited fact: 900000', why)
        self.assertIn('quote without a post to quote', why)
        self.assertIn('fact check: overstated', why)
        self.assertEqual(2, len(rec['trends']))                    # the bad-lane item never reaches the model

    def test_trend_inbox_shows_fresh_repost_leads_without_checked_copy(self):
        date = '2026-11-28'
        fresh_id = sid_on(date, 9)
        fresh = f'https://x.com/Builder/status/{fresh_id}'
        lead = {'lane': 'ai', 'topic': 'Reproducible demo', 'post_urls': [fresh],
                'repost_reason': 'Includes the demo and its inputs.'}
        body = {'kind': 'trends', 'date': date, 'items': [
            lead,
            {**lead, 'post_urls': [f'https://twitter.com/Builder/status/{fresh_id}?s=20']},
            {**lead, 'post_urls': [f'https://x.com/Builder/status/{sid_on(date, 3)}']},
            {**lead, 'post_urls': [f'https://x.com/Builder/status/{sid_on(date, 11)}']},
            {**lead, 'post_urls': [f'https://x.com/Bhavanzim/status/{sid_on(date, 8)}']},
            {**lead, 'post_urls': ['https://example.org/post', fresh]},
        ]}
        result = self.run_('inbox', 'trends', self.write('reposts.json', body),
                           env=self.model([], []))
        self.assertEqual('', result.stderr)
        self.assertIn('none this scan', result.stdout)
        self.assertEqual(1, result.stdout.count(f'REPOST {fresh}'))
        rec = json.loads((self.d / 'out' / 'angles' / f'{date}.json').read_text())[-1]
        self.assertEqual([{'post_url': fresh, 'lane': 'ai', 'reason': lead['repost_reason']}], rec['reposts'])
        self.assertEqual([], rec['accepted'])

    def test_legacy_scout_payload_can_get_repost_lead_from_angle_writer(self):
        date = '2026-11-28'
        url = f'https://x.com/Builder/status/{sid_on(date, 9)}'
        body = {'kind': 'trends', 'date': date, 'items': [{
            'lane': 'btc', 'topic': 'Reproducible analysis', 'post_urls': [url],
            'summary': 'The author shares the analysis and source data.',
        }]}
        env = self.model([], [])
        (self.tmp / 'model.json').write_text(json.dumps({
            'drafts': [], 'reposts': [{'trend': 0, 'reason': 'Includes source data.'}, {'trend': 8, 'reason': 'Invalid'}],
        }))
        result = self.run_('inbox', 'trends', self.write('legacy-trends.json', body), env=env)
        self.assertEqual('', result.stderr)
        self.assertIn(f'REPOST {url}', result.stdout)
        self.assertIn('Includes source data.', result.stdout)
        self.assertEqual(1, result.stdout.count('REPOST '))

    def test_checker_down_means_nothing_is_shown(self):
        env = {**self.model([self.GOOD], []), 'XDESK_CHECK_CMD': 'false'}
        r = self.trends(env)
        self.assertIn('none this scan', r.stdout); self.assertNotIn('QUOTE', r.stdout)

    def test_promoter_banks_checked_originals_once(self):
        env = self.model([self.GOOD, self.POST], [{'id': 'ang-20261128-1031-1', 'verdict': 'pass', 'reason': 'ok'},
                                                  {'id': 'ang-20261128-1031-2', 'verdict': 'pass', 'reason': 'ok'}])
        self.trends(env)
        r = self.run_('promote', '--date', '2026-11-28', env=env).stdout
        self.assertIn('banked 1: ang-20261128-1031-2', r)          # the original; the quote stays with its conversation
        btc = (self.d / 'bank' / 'btc.md').read_text()
        self.assertIn('## ang-20261128-1031-2\nstatus: ready', btc)
        self.assertIn('banked 0', self.run_('promote', '--date', '2026-11-28', env=env).stdout)

    def test_autobatch_fills_the_next_uncovered_days(self):
        env = {**self.env, 'XDESK_NOW': '2026-12-20T07:45'}
        r = self.run_('promote', '--date', '2026-12-20', '--batch', env=env)
        self.assertEqual('', r.stderr, r.stderr)
        self.assertIn('for Mon Dec 21 to Wed Dec 23 (batch 2026-12-21)', r.stdout)
        slots = json.loads((self.d / 'out' / 'batches' / '2026-12-21' / 'batch.json').read_text())['slots']
        self.assertEqual({'2026-12-21', '2026-12-22', '2026-12-23'}, {s['date'] for s in slots})
        r = self.run_('promote', '--date', '2026-12-21', '--batch', env=env).stdout
        self.assertIn('for Thu Dec 24 to Thu Dec 24', r)           # stops at the sprint end
        self.assertIn('already queued', self.run_('promote', '--date', '2026-12-21', '--batch', env=env).stdout)

    def test_nightly_log_keeps_metrics_for_own_posts_only(self):
        mine = self.me(sid_on('2026-11-28', 9))
        body = {'kind': 'log', 'date': '2026-11-28', 'items': [], 'metrics': [
            {'url': mine, 'views': '1,204', 'likes': 9, 'replies': 2},
            {'url': 'https://x.com/other/status/2000000000000000002', 'views': 5}]}
        r = self.run_('inbox', 'log', self.write('l.json', body))
        self.assertIn('metrics for 1 posts', r.stdout)
        rows = list(csv.DictReader((self.d / 'log' / 'metrics.csv').open()))
        self.assertEqual(1, len(rows)); self.assertEqual('1204', rows[0]['views']); self.assertEqual('', rows[0]['reposts'])


if __name__ == '__main__':
    unittest.main()
