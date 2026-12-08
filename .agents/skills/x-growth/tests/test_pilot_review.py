import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import pilot_review as p
import csv
import subprocess
import tempfile


class BlindReviewTests(unittest.TestCase):
    def setUp(self):
        self.drafts = [{'id': 'one', 'facts': ['A sample of 9 cases.'], 'limits': ['Synthetic.'],
                        'incumbent': {'copy': 'The synthetic sample has 9 cases.'},
                        'challenger': {'copy': '9 cases in a synthetic sample.'}}]

    def receipts(self, winner='challenger', truth=True):
        out = []
        for packet in p.packets(self.drafts):
            row = packet['comparisons'][0]
            side = next(s for s in ('A', 'B') if row[s] == self.drafts[0][winner])
            out.append({'packet_sha256': packet['packet_sha256'], 'results': [
                {'id': 'one', 'winner': side, 'a_truth_ok': truth, 'b_truth_ok': truth, 'reason': 'Specific.'}]})
        return out

    def test_replay_and_exact_position_swap(self):
        a, b = p.packets(self.drafts)
        self.assertEqual(p.packets(self.drafts), p.packets(copy.deepcopy(self.drafts)))
        self.assertEqual(a['comparisons'][0]['A'], b['comparisons'][0]['B'])
        self.assertNotEqual(a['packet_sha256'], b['packet_sha256'])

    def test_wins_both_orders_but_no_design_approval(self):
        result = p.select(self.drafts, *self.receipts())['selections'][0]
        self.assertEqual(result['selected'], 'challenger')
        self.assertTrue(result['editorial_pass'])
        self.assertEqual(result['design_status'], 'pending')

    def test_one_order_disagreement_keeps_incumbent(self):
        a, b = self.receipts()
        b['results'][0]['winner'] = 'tie'
        self.assertEqual(p.select(self.drafts, a, b)['selections'][0]['selected'], 'incumbent')

    def test_truth_veto_blocks_false_incumbent_after_tie(self):
        a, b = self.receipts(truth=False)
        a['results'][0]['winner'] = b['results'][0]['winner'] = 'tie'
        self.assertFalse(p.select(self.drafts, a, b)['selections'][0]['editorial_pass'])

    def test_changed_draft_invalidates_both_receipts(self):
        receipts = self.receipts()
        self.drafts[0]['challenger']['copy'] += ' Changed.'
        with self.assertRaisesRegex(ValueError, 'exact packet'):
            p.select(self.drafts, *receipts)

    def test_duplicate_review_and_nonboolean_truth_rejected(self):
        a, b = self.receipts()
        a['results'].append(a['results'][0])
        with self.assertRaises(ValueError):
            p.select(self.drafts, a, b)
        a, b = self.receipts()
        a['results'][0]['a_truth_ok'] = 'true'
        with self.assertRaises(ValueError):
            p.select(self.drafts, a, b)

    def test_bad_challenger_stops_before_review(self):
        self.drafts[0]['challenger']['copy'] = '[NEEDS SOURCE]'
        with self.assertRaisesRegex(ValueError, 'preflight'):
            p.validate(self.drafts)


class MetricsObservationTests(unittest.TestCase):
    def test_cli_keeps_requested_day_and_does_not_judge_unknown_observations(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'metrics.csv'
            with path.open('w', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(['Post id', 'Date', 'Post text', 'Impressions'])
                writer.writerow(['one', '2026-10-20', 'A 1', ''])
                writer.writerow(['two', '', 'B 2', '50'])
            result = subprocess.run([sys.executable, str(Path(p.__file__).with_name('metrics.py')),
                                     str(path), '--as-of', '2026-10-26'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('as of 2026-10-26', result.stdout)
        self.assertIn('Judged posts: 0', result.stdout)
        self.assertIn('analytics unknown, not judged', result.stdout)
        self.assertIn('date unknown, not judged', result.stdout)
        self.assertIn('no cadence verdict', result.stdout)


if __name__ == '__main__':
    unittest.main()
