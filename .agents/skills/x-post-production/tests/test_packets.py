import json
import subprocess
import sys
import unittest
from pathlib import Path

from support import ROOT, SCRIPTS, cli, complete, draft, scratch, write
from post_packet import inspect, sha


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.temp = scratch()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.row = draft(self.root)

    def save(self):
        write(self.root / 'post-review.json', self.row)

    def test_incomplete_draft_saves_but_cannot_be_handed_off_as_reviewed(self):
        result = cli(self.root)
        self.assertEqual(result.returncode, 0, result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'blocked')
        self.assertIn('Missing independent review: copy', report['holds'])
        self.assertEqual(cli(self.root, '--require-review').returncode, 1)
        self.row['stage'] = 'review'
        self.save()
        self.assertEqual(cli(self.root).returncode, 1)

    def test_question_can_be_reviewable_without_a_number_or_fake_visual(self):
        complete(self.root, self.row)
        first, second = cli(self.root, '--require-review'), cli(self.root, '--require-review')
        self.assertEqual(first.returncode, 0, first.stdout)
        self.assertEqual(first.stdout, second.stdout)
        report = json.loads(first.stdout)
        self.assertEqual(report['status'], 'reviewable')
        self.assertEqual(report['publication'], 'not_authorized_by_this_check')

    def test_changed_bytes_fail_even_if_receipts_still_exist(self):
        complete(self.root, self.row)
        (self.root / 'copy.txt').write_text('Changed after review')
        self.assertEqual(cli(self.root).returncode, 1)
        self.row['artifacts'][0]['sha256'] = sha(self.root / 'copy.txt')
        self.save()
        self.assertIn('Stale', cli(self.root, '--require-review').stdout)

    def test_changed_provenance_and_takeaway_invalidate_review(self):
        complete(self.root, self.row)
        self.row['takeaway'] = 'A different conclusion'
        self.save()
        self.assertEqual(cli(self.root, '--require-review').returncode, 1)

    def test_changed_evidence_file_is_not_reused_as_a_pass(self):
        complete(self.root, self.row)
        (self.root / 'reviews-copy.txt').write_text('CHANGES REQUESTED')
        self.assertIn('Changed evidence', cli(self.root, '--require-review').stdout)

    def test_self_review_rejection_low_score_and_nonboolean_check_are_holds(self):
        complete(self.root, self.row)
        p = self.root / 'reviews-copy.json'
        review = json.loads(p.read_text())
        review.update(reviewer=self.row['producer'], verdict='changes_requested', findings=['Unreadable'])
        review['scores']['one_takeaway'] = 2
        write(p, review)
        p = self.root / 'checks-preflight.json'
        check = json.loads(p.read_text())
        check['passed'] = 'true'
        write(p, check)
        report = cli(self.root, '--require-review')
        for phrase in ('Self-review', 'Unresolved review', 'one_takeaway', 'Check did not pass'):
            self.assertIn(phrase, report.stdout)
        self.assertEqual(report.returncode, 1)

    def test_missing_numeric_denominator_is_invalid(self):
        self.row['claims'] = [{'kind': 'numeric', 'quantitative': True, 'statement': 'The estimate changed 0.03%',
            'source': 'https://example.invalid/filing', 'observed_at': '2026-10-25',
            'basis': 'Supplied figure, not verified', 'limit': 'Estimated', 'unit': 'ETH', 'window': 'one week'}]
        self.save()
        self.assertIn('denominator', cli(self.root).stdout)
        self.assertEqual(cli(self.root).returncode, 1)

    def test_numeric_illustration_needs_context_independently_of_kind(self):
        self.row['claims'] = [{'kind': 'illustrative', 'quantitative': True,
            'statement': 'Five of seven operations completed', 'source': 'https://example.invalid/toy',
            'observed_at': '2026-10-26', 'basis': 'Supplied toy example', 'limit': 'Not measured'}]
        self.save()
        self.assertEqual(cli(self.root).returncode, 1)
        self.assertIn('unit', cli(self.root).stdout)
        self.row['claims'][0].update(unit='operations', denominator='seven client timeouts',
                                     window='single illustrative exercise')
        self.save()
        self.assertEqual(cli(self.root).returncode, 0)
        del self.row['claims'][0]['quantitative']
        self.save()
        self.assertIn('quantitative true/false', cli(self.root).stdout)

    def test_wrong_account_identity_and_stale_tokens_fail(self):
        self.row['account'] = 'strategy'
        self.save()
        self.assertEqual(cli(self.root).returncode, 1)
        self.row['account'] = 'personal'
        self.row['identity']['tokens_sha256'] = '0' * 64
        self.save()
        self.assertIn('tokens changed', cli(self.root).stdout)

    def test_within_error_without_basis_blocks_even_after_copy_pass(self):
        (self.root / 'copy.txt').write_text('ETH per share is within error.')
        self.row['artifacts'][0]['sha256'] = sha(self.root / 'copy.txt')
        complete(self.root, self.row)
        self.assertIn('Uncertainty wording', cli(self.root, '--require-review').stdout)

    def test_visual_needs_annotation_checks_feeds_and_independent_review(self):
        self.row = draft(self.root, visual=True)
        self.row['takeaway'] = 'ETH per share within error'
        self.row['uncertainty'] = {'basis': 'Model sensitivity, not measurement error'}
        complete(self.root, self.row)
        self.assertIn('visible on the visual', cli(self.root, '--require-review').stdout)
        self.row['uncertainty']['visible_in'] = 'On-image annotation identifying the sensitivity assumption'
        # Legacy personal visual packets cannot pass without a design route.
        self.assertIn('needs a design_route', cli(self.root, '--require-review').stdout)
        self.row['identity'].update(
            version='X Poster', tokens_sha256=sha(ROOT / 'tools/series_showcase/design/series.json'))
        self.row['design_route'] = dict(series='build-notes', frame='fde', theme='poster',
                                       renderer='tools/series_showcase', reason='Source excerpt',
                                       render_manifest='render.json')
        render = self.root / 'render.json'
        write(render, dict(series='fde', theme='poster', passed=True,
                           artifacts={'card.png': sha(self.root / 'card.png')}))
        self.row['artifacts'].append(dict(role='visual_source', path=render.name, sha256=sha(render)))
        # Rebuild synthetic receipt set after a content edit.
        self.row['checks'], self.row['reviews'] = [], []
        complete(self.root, self.row)
        result = cli(self.root, '--require-review')
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(result.stdout)['human_design_approval'], 'pending')
        self.row['design_route']['theme'] = 'proofline'
        self.save()
        self.assertIn('theme poster', cli(self.root, '--require-review').stdout)
        self.row['design_route']['theme'] = 'poster'
        write(render, dict(series='test', theme='poster', passed=True,
                           artifacts={'card.png': sha(self.root / 'card.png')}))
        self.row['artifacts'][-1]['sha256'] = sha(render)
        self.save()
        self.assertIn('declared X Poster frame', cli(self.root, '--require-review').stdout)
        (self.root / 'feed360.png').unlink()
        self.assertEqual(cli(self.root).returncode, 1)

    def test_malformed_input_and_path_escape_fail_closed(self):
        for value in ([], {'schema_version': True}, {'schema_version': 1}):
            write(self.root / 'post-review.json', value)
            self.assertEqual(cli(self.root).returncode, 1)
        self.row['artifacts'][0]['path'] = '../private.txt'
        self.save()
        self.assertIn('inside packet', cli(self.root).stdout)

    def test_unlisted_visual_cannot_hide_in_a_text_packet(self):
        complete(self.root, self.row)
        (self.root / 'unlisted.png').write_text('new media after review')
        self.assertIn('Unregistered media', cli(self.root, '--require-review').stdout)

    def test_duplicate_receipts_fail(self):
        complete(self.root, self.row)
        self.row['reviews'] *= 2
        self.save()
        self.assertIn('Duplicate review', cli(self.root).stdout)

    def test_initializer_uses_identity_and_refuses_to_overwrite(self):
        output = self.root / 'new-post'
        command = [sys.executable, str(SCRIPTS / 'new_post.py'), str(output), '--copy',
            str(self.root / 'copy.txt'), '--account', 'personal', '--producer', 'fixture',
            '--reader', 'Learners', '--takeaway', 'A question about retries']
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(inspect(output / 'post-review.json')['status'], 'blocked')
        self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)


if __name__ == '__main__':
    unittest.main()
