"""Voice patterns refuse machine-sounding drafts; the human score picks the most human wording that passed the gate."""
import json, os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class Voice(unittest.TestCase):
    def test_catches_ai_cadence_and_spares_plain_posts(self):
        from xdesk.voice import violations
        for bad in ["It's not a bug, it's a feature of the rollout.", "Fix: put marketing and ops in one harness.",
                    "That's it. That's the whole playbook.", "Swapping models is a config change, not a migration.",
                    "The #1 reason agents fail is context."]:
            self.assertTrue(violations(bad), bad)
        for good in ["From Sep 21 to Nov 22, 2026, Strategy spent $1.75B buying back its STRC preferred stock and $425M buying bitcoin.",
                     "this is the most insane advice i've ever heard\n\ni can build a 50 question eval from my own real bugs in 10 minutes",
                     "Tokenized U.S. Treasury funds on rwa.xyz hold $14.08B on Nov 24.\nThat is 3.92% less than 30 days earlier."]:
            self.assertEqual([], violations(good), good)

    def test_new_drafts_with_ai_cadence_are_refused(self):
        from xdesk import inbox
        self.assertTrue(any('machine-written' in r for r in inbox.preflight("Fix: a timer runs the check every minute.")))


class Human(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        fake = self.tmp / 'fake.py'   # "human" score = share of lowercase letters, deterministic
        fake.write_text('import json,sys\nt=json.load(sys.stdin)\nprint(json.dumps([{"p_human": round(sum(c.islower() for c in x)/max(1,len(x)),4)} for x in t]))\n')
        self.old = {k: os.environ.get(k) for k in ('XDESK_HUMAN_CMD', 'XDESK_PRIVATE')}
        os.environ.update(XDESK_HUMAN_CMD=f'{sys.executable} {fake}', XDESK_PRIVATE=str(self.tmp / 'private'))

    def tearDown(self):
        for k, v in self.old.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v

    def test_picks_most_human_passing_wording_and_keeps_refusals(self):
        from xdesk import human
        drafts = [{'id': 'a', 'draft': 'STRATEGY BOUGHT 457 BTC.', 'variants': ['strategy bought 457 btc last week', 'BANNED wording']},
                  {'id': 'b', 'draft': 'BANNED only'}]
        chosen, refused = human.choose_all(drafts, lambda d: ['banned'] if 'BANNED' in d['draft'] else [])
        self.assertEqual(['strategy bought 457 btc last week'], [c['draft'] for c in chosen])
        self.assertEqual(3, chosen[0]['variants_tried']); self.assertNotIn('variants', chosen[0])
        self.assertEqual(['b'], [r['id'] for r in refused]); self.assertEqual(['banned'], refused[0]['refused'])

    def test_score_is_cached_and_off_means_none(self):
        from xdesk import human
        self.assertEqual([1.0], human.score(['abc']))
        os.environ['XDESK_HUMAN_CMD'] = 'false'                   # a broken scorer: the cache still answers
        self.assertEqual([1.0, None], human.score(['abc', 'XYZ']))
        os.environ['XDESK_HUMAN_CMD'] = 'off'
        self.assertEqual([None], human.score(['abc']))
        self.assertIn('rewrite', human.label(0.2)); self.assertEqual('human 0.81', human.label(0.81))


if __name__ == '__main__':
    unittest.main()
