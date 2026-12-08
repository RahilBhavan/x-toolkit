"""Phone delivery: every alert says what it is first; T3 Tots path is used when the listener runs."""
import os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from xdesk import notify, page


class Phone(unittest.TestCase):
    def test_every_event_kind_has_plain_meaning(self):
        for ev in [{'event': 'xdesk.post_ready', 'title': 'X desk post 08:30', 'text': 'x'},
                   {'event': 'xdesk.alert', 'title': 'X desk problem', 'text': 'x'},
                   {'event': 'xdesk.nudge', 'title': 'X desk 13:00', 'text': '**X desk 13:00: 0 of 5 done.** Left: 4 quick.'},
                   {'event': 'xdesk.nudge', 'title': 'X desk scorecard', 'text': 'x'},
                   {'event': 'xdesk.scout_request', 'title': 'X desk morning', 'text': 'x'},
                   {'event': 'xdesk.trend_request', 'title': 'X desk trend scan 10:30', 'text': 'x'},
                   {'event': 'xdesk.log_request', 'title': 'X desk log', 'text': 'x'}]:
            what, todo = page.meaning(ev)
            self.assertTrue(what and todo, ev); self.assertNotEqual(what, ev['title'])
        self.assertIn('0 of 5 done', page.meaning({'event': 'xdesk.nudge', 'title': 'X desk 13:00',
                                                   'text': '**X desk 13:00: 0 of 5 done.**'})[1])

    def test_phone_text_fits_lastreply_and_points_to_full_copy(self):
        msg = notify.phone_text({'event': 'xdesk.post_ready', 'title': 'X desk post 08:30', 'text': 'word ' * 400}, '/box/p.html')
        self.assertLessEqual(len(msg), notify.TOTS_MAX); self.assertTrue(msg.startswith('Time to post.'))
        self.assertIn('/box/p.html', msg)

    def test_page_escapes_and_links(self):
        h = page.render({'event': 'xdesk.post_ready', 'title': 'X desk post 08:30', 'text': '<b>hi</b> https://x.com/a/status/1'})
        self.assertIn('&lt;b&gt;hi', h); self.assertIn('href="https://x.com/a/status/1"', h); self.assertIn('Time to post', h)

    def test_tots_not_ready_without_listen_config(self):
        d = tempfile.mkdtemp(); old = notify.TOTS; notify.TOTS = Path(d)
        try: self.assertFalse(notify.tots_ready())
        finally: notify.TOTS = old

    def test_grok_jobs_go_to_the_routine_and_alerts_to_t3_tots(self):
        import http.server, json, threading
        got = []
        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(s): got.append(json.loads(s.rfile.read(int(s.headers['content-length'])))); s.send_response(200); s.end_headers()
            def log_message(s, *a): pass
        srv = http.server.HTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
        d = Path(tempfile.mkdtemp()); conf = d / 'notify.json'
        conf.write_text(json.dumps({'url': f'http://127.0.0.1:{srv.server_port}/h', 'headers': {}}))
        sent = []; saved = (notify.tots_ready, notify.tots_send, notify.conf_path, notify._save_page, notify._record)
        notify.tots_ready = lambda: True; notify.tots_send = lambda ev, p: (sent.append(ev['event']) or (True, 'ok'))
        notify.conf_path = lambda: conf; notify._save_page = lambda ev, n: d / n; notify._record = lambda *a, **k: None
        try:
            notify.send({'event': 'xdesk.scout_request', 'title': 'X desk morning', 'text': 'plan', 'ammo': []})
            notify.send({'event': 'xdesk.post_ready', 'title': 'X desk post 08:30', 'text': 'post'})
        finally:
            notify.tots_ready, notify.tots_send, notify.conf_path, notify._save_page, notify._record = saved; srv.shutdown()
        self.assertEqual(['xdesk.scout_request'], [e['event'] for e in got]); self.assertIn('ammo', got[0])
        self.assertEqual(['xdesk.post_ready'], sent)

    def _slot(self, slots, at='08:15', with_path=False):
        import datetime as dt, json, tempfile
        from xdesk import coach
        d = Path(tempfile.mkdtemp()); (d / 'batches' / 'b').mkdir(parents=True)
        (d / 'batches' / 'b' / 'batch.json').write_text(json.dumps({'slots': slots}))
        old = coach.OUT; coach.OUT = d
        try:
            h, m = map(int, at.split(':')); ev = coach.slot(dt.datetime(2026, 12, 2, h, m))
            return (ev, str(d / 'pages' / '20261202-081500-xdesk-post_ready.html')) if with_path else ev
        finally: coach.OUT = old

    def test_approve_link_is_exact_and_only_letters_digits_and_escapes(self):
        import re
        from urllib.parse import unquote_plus
        from xdesk import coach
        for text in ['STRC bill fell $1,091.6M -> $910.1M (-16.6%); "12% of $1,512.6M" & #BTC? 50/50 @x + é 🚀\nnext.',
                     'Cost fell (again).', 'Check **this** first.', 'totalSupply() is _the_ ~answer~-', ' padded \n']:
            link = coach.compose_link({'text': text})
            q = link.split('?text=', 1)[1]
            self.assertRegex(q, r'^[A-Za-z0-9+%]+$', text)          # nothing a linkifier could stop at
            self.assertEqual(text, unquote_plus(q), text)            # whitespace and punctuation kept exactly

    def test_rendered_page_link_opens_the_full_text(self):
        import re
        texts = ['Cost fell (again).', 'Check **this** first.', 'rwa-024 calls totalSupply() on-chain.']
        ev = self._slot([{'date': '2026-12-02', 'time': '08:30', 'lane': 'ai', 'id': f'ai-{i}', 'text': t}
                         for i, t in enumerate(texts)])
        hrefs = re.findall(r'href="(https://x\.com/intent/post[^"]+)"', page.render(ev))
        from urllib.parse import unquote_plus
        self.assertEqual(texts, [unquote_plus(h.split('?text=', 1)[1]) for h in hrefs])

    def test_every_link_in_the_phone_message_is_whole_even_with_several_slots(self):
        from xdesk import coach
        cases = [
            [{'date': '2026-12-02', 'time': '08:30', 'lane': 'btc', 'id': 'a', 'text': 'a' * 280},
             {'date': '2026-12-02', 'time': '08:40', 'lane': 'ai', 'id': 'b', 'text': 'b' * 280}],
            [{'date': '2026-12-02', 'time': '08:30', 'lane': 'btc', 'id': 'c', 'text': 'word, ' * 46, 'card': 'cards/c.png',
              'source': 'https://www.sec.gov/' + 'x' * 200}],
            [{'date': '2026-12-02', 'time': '08:30', 'lane': 'ai', 'live': True, 'live_reason': 'r' * 200, 'text': 'L' * 280},
             {'date': '2026-12-02', 'time': '08:35', 'lane': 'rwa', 'id': 'd', 'text': 'Ready post.'}]]
        for slots in cases:
            ev, page_path = self._slot(slots, with_path=True)
            msg = notify.phone_text(ev, page_path)
            self.assertLessEqual(len(msg), notify.TOTS_MAX)
            for s in slots:
                link = coach.compose_link(s)
                if link and ('Approve: ' + link) in ev['text']:
                    self.assertIn('Approve: ' + link, msg)
                    if s.get('card'): self.assertIn('Card: attach ' + s['card'], msg)
            self.assertIn(ev['approve'], ('all', 'some', 'none'))
        self.assertNotEqual('all', self._slot(cases[0])['approve'])   # links that can't fit whole fall back to copy text

    def test_identical_texts_in_two_slots_are_each_measured(self):
        from xdesk import coach
        slots = [{'date': '2026-12-02', 'time': '08:30', 'lane': 'btc', 'id': i, 'text': 'z' * 280} for i in ('a', 'b')]
        ev, path = self._slot(slots, with_path=True)
        msg = notify.phone_text(ev, path)
        self.assertEqual(ev['text'].count('Approve: '), msg.count('Approve: ' + coach.compose_link(slots[0])))

    def test_emoji_count_double_like_t3_tots(self):
        from xdesk import coach
        slots = [{'date': '2026-12-02', 'time': '08:30', 'lane': 'ai', 'live': True, 'live_reason': 'x', 'text': '🚀' * 170},
                 {'date': '2026-12-02', 'time': '08:35', 'lane': 'rwa', 'id': 'd', 'text': 'b' * 100}]
        ev, path = self._slot(slots, with_path=True)
        msg = notify.phone_text(ev, path)
        self.assertLessEqual(notify.u16(msg), notify.TOTS_MAX)
        link = coach.compose_link(slots[1])
        if 'Approve: ' in ev['text']: self.assertIn('Approve: ' + link, msg)
        self.assertNotRegex(msg, r'https://x\.com/intent/post\?text=b*…')

    def test_copy_text_block_holds_only_the_post(self):
        import re
        ev = self._slot([{'date': '2026-12-02', 'time': '08:30', 'lane': 'ai', 'id': 'c', 'text': 'Final post [REFRESH x]',
                          'card': 'cards/c.png'}])
        blocks = re.findall(r'<textarea hidden>(.*?)</textarea>', page.render(ev), re.S)
        self.assertIn('Final post [REFRESH x]', blocks); self.assertFalse(any('Final post' in b and 'Card' in b for b in blocks))

    def test_mixed_message_says_what_to_do_for_each_kind(self):
        ev = self._slot([{'date': '2026-12-02', 'time': '08:30', 'lane': 'ai', 'live': True, 'live_reason': 'x', 'text': 'L [REFRESH n]'},
                         {'date': '2026-12-02', 'time': '08:35', 'lane': 'rwa', 'id': 'd', 'text': 'Ready post.'}])
        self.assertEqual('some', ev['approve']); self.assertIn('copy the others', page.meaning(ev)[1])

    def test_a_cut_never_leaves_half_a_link(self):
        link = 'https://x.com/intent/post?text=' + 'a' * 600
        msg = notify.phone_text({'event': 'xdesk.post_ready', 'title': 'X desk post 08:30', 'text': 'head\nApprove: ' + link}, '/p.html')
        self.assertNotIn('https://x.com/intent', msg); self.assertIn('head', msg); self.assertLessEqual(len(msg), notify.TOTS_MAX)

    def test_truncation_lands_exactly_on_the_cap(self):
        msg = notify.phone_text({'event': 'xdesk.post_ready', 'title': 'X desk post 08:30', 'text': 'x' * 1000}, '/box/p.html')
        self.assertEqual(notify.TOTS_MAX, len(msg))

    def test_no_approve_link_until_the_text_is_final(self):
        from xdesk import coach
        self.assertIsNone(coach.compose_link({'text': 'merged [REFRESH PRs: A] PRs'}))
        self.assertIsNone(coach.compose_link({'text': 'Total is [REFRESH USD'}))
        self.assertIsNone(coach.compose_link({'text': 'final words', 'live': True}))
        self.assertIsNone(coach.compose_link({'text': '  '}))
        self.assertIsNotNone(coach.compose_link({'text': 'Holdings: [BTC] vs ETH.'}))


if __name__ == '__main__':
    unittest.main()
