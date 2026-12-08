import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from support import draft, scratch, sha, write
import eval_set


def run(*argv):
    out = StringIO()
    with redirect_stdout(out):
        code = eval_set.main([str(a) for a in argv])
    return code, json.loads(out.getvalue().strip().splitlines()[-1])


class EvalSetTests(unittest.TestCase):
    def setUp(self):
        self.temp = scratch()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.packet = self.root / 'packet'
        self.packet.mkdir()
        draft(self.packet)
        row = json.loads((self.packet / 'post-review.json').read_text())
        (self.packet / 'math.txt').write_text('20% of 100 is 20; 100/1.2 = 83.3')
        row['claims'] = [{'kind': 'numeric', 'quantitative': True, 'statement': 'A 20% rise leaves room to lose 16 of 100.',
                          'source': 'math.txt', 'observed_at': '2026-11-12', 'basis': 'arithmetic',
                          'limit': 'hypothetical', 'unit': 'customers', 'denominator': '100', 'window': 'one month'}]
        (self.packet / 'copy.txt').write_text('Lose 17 and revenue drops. https://example.test/34-106402.pdf')
        row['artifacts'][0]['sha256'] = sha(self.packet / 'copy.txt')
        write(self.packet / 'post-review.json', row)
        self.manifest = self.root / 'eval-cases.json'
        self.private = self.root / 'private'
        self.base = ('--manifest', self.manifest, '--private', self.private)
        self.assertEqual(run(*self.base, 'freeze', self.packet, '--why', 'fixture')[0], 0)
        self.case = json.loads(self.manifest.read_text())['cases'][0]['id']

    def candidate(self, name, text):
        folder = self.root / name
        folder.mkdir(exist_ok=True)
        (folder / f'{self.case}.txt').write_text(text)
        return folder

    def test_freeze_pins_hash_and_refuses_silent_refreeze(self):
        case = json.loads(self.manifest.read_text())['cases'][0]
        self.assertEqual((case['claims'], case['quantitative'], case['why']), (1, True, 'fixture'))
        self.assertEqual((case['local_sources'], case['incumbent_copy_review'], case['control']),
                         (['math.txt'], 'none', 'unreviewed'))
        with self.assertRaises(SystemExit):
            run(*self.base, 'freeze', self.packet)
        self.assertEqual(run(*self.base, 'verify')[0], 0)

    def test_verify_reports_changed_and_missing_briefs(self):
        brief = self.private / 'briefs' / f'{self.case}.json'
        brief.write_text(brief.read_text().replace('16 of 100', '15 of 100'))
        code, report = run(*self.base, 'verify')
        self.assertEqual((code, report['problems']), (1, [{'id': self.case, 'status': 'changed'}]))
        brief.unlink()
        self.assertEqual(run(*self.base, 'verify')[1]['problems'][0]['status'], 'missing')

    def test_incumbent_numbers_and_url_digits_are_supported(self):
        folder = self.candidate('same', 'A 20% rise: lose 16 of 100 fine, 17 too many. https://x.test/999')
        code, report = run(*self.base, 'check', folder)
        self.assertEqual((code, report['passed'], report['total']), (0, 1, 1))

    def test_date_parts_do_not_support_numbers(self):
        # observed_at is 2026-11-12: 11, 12 and 2026 must not count as support.
        folder = self.candidate('dates', 'Nov 12, 2026: 11 of 12 users, -5 points, .5x and 016 of 100.')
        vetoes = run(*self.base, 'check', folder)[1]['results'][0]['vetoes']
        self.assertEqual(vetoes[0]['detail'], ['-5', '0.5', '11', '12'])

    def test_words_starting_with_a_month_and_numbers_after_a_date_are_kept(self):
        for text, expected in (('40 decisions', {'40'}), ('Decreased 40%', {'40'}), ('margin 12%', {'12'}),
                               ('12 markets', {'12'}), ('As of 2026-11-20 23 users', {'23'}),
                               ('2026-11-20 23:15 UTC: 5 left', {'5'}), ('Dec. 3, 2026 and 3 December: 7', {'7'})):
            self.assertEqual(eval_set.numbers(text), expected, text)
        folder = self.candidate('month-words', 'Decreased 40% across 12 markets.')
        vetoes = run(*self.base, 'check', folder)[1]['results'][0]['vetoes']
        self.assertEqual(vetoes[0]['detail'], ['12', '40'])

    def test_incumbent_only_number_is_a_warning(self):
        folder = self.candidate('warn', 'Lose 17 and revenue drops.')
        result = run(*self.base, 'check', folder)[1]['results'][0]
        self.assertEqual((result['passed'], result['warnings'][0]['detail']), (True, ['17']))

    def test_prompt_leaves_out_incumbent_copy(self):
        out = self.root / 'producer'
        self.assertEqual(run(*self.base, 'prompt', '--out', out)[0], 0)
        producer = json.loads((out / f'{self.case}.json').read_text())
        self.assertNotIn('incumbent_copy', producer)
        self.assertNotIn('Lose 17', json.dumps(producer))
        self.assertEqual(producer['source_excerpts']['math.txt'], '20% of 100 is 20; 100/1.2 = 83.3')

    def test_control_needs_exact_subject_pass_with_scores_at_4(self):
        from post_packet import COPY_SCORES, subject
        row = json.loads((self.packet / 'post-review.json').read_text())
        row['reviews'] = ['review-copy.json']
        write(self.packet / 'post-review.json', row)
        review = {'role': 'copy', 'subject_sha256': subject(row), 'verdict': 'pass', 'findings': [],
                  'scores': {name: 4 for name in COPY_SCORES}}
        for scores, expected in ((None, 'pass'), ({'closed_payoff': 3}, 'pass_below_4')):
            write(self.packet / 'review-copy.json', {**review, 'scores': {**review['scores'], **(scores or {})}})
            run(*self.base, 'freeze', self.packet, '--replace')
            case = json.loads(self.manifest.read_text())['cases'][0]
            self.assertEqual(case['incumbent_copy_review'], expected)
        write(self.packet / 'review-copy.json', {**review, 'subject_sha256': 'old'})
        run(*self.base, 'freeze', self.packet, '--replace')
        self.assertEqual(json.loads(self.manifest.read_text())['cases'][0]['control'], 'unreviewed')

    def control_for(self, receipts, copy=None):
        from post_packet import COPY_SCORES, subject
        row = json.loads((self.packet / 'post-review.json').read_text())
        row['reviews'] = []
        for index, receipt in enumerate(receipts):
            write(self.packet / f'review-{index}.json', {'role': 'copy', 'subject_sha256': subject(row),
                  'verdict': 'pass', 'findings': [], 'scores': {n: 4 for n in COPY_SCORES}, **receipt})
            row['reviews'].append(f'review-{index}.json')
        write(self.packet / 'post-review.json', row)
        if copy is not None:
            (self.packet / 'copy.txt').write_text(copy)
        run(*self.base, 'freeze', self.packet, '--replace')
        case = json.loads(self.manifest.read_text())['cases'][0]
        return case['incumbent_copy_review'], case['control']

    def test_pass_with_findings_is_not_a_positive_control(self):
        self.assertEqual(self.control_for([{'findings': ['payoff is vague']}]), ('pass_with_findings', 'known_weak'))

    def test_copy_edited_after_review_is_not_a_positive_control(self):
        self.assertEqual(self.control_for([{}], copy='Lose 18 and revenue drops.'), ('copy_changed', 'unreviewed'))

    def test_latest_bound_copy_review_decides(self):
        self.assertEqual(self.control_for([{'verdict': 'changes_requested'}, {}]), ('pass', 'positive'))
        self.assertEqual(self.control_for([{}, {'verdict': 'changes_requested'}]),
                         ('changes_requested', 'known_weak'))
        self.assertEqual(self.control_for([{'subject_sha256': 'old'}, {}]), ('pass', 'positive'))

    def test_failed_batch_freeze_changes_nothing(self):
        before = (self.manifest.read_text(), sorted(p.name for p in (self.private / 'briefs').iterdir()))
        brief = (self.private / 'briefs' / f'{self.case}.json').read_text()
        broken = self.root / 'broken'
        broken.mkdir()
        draft(broken)
        row = json.loads((broken / 'post-review.json').read_text())
        row['artifacts'] = []
        write(broken / 'post-review.json', row)
        (self.packet / 'copy.txt').write_text('Changed copy 99.')
        with self.assertRaises(ValueError):
            run(*self.base, 'freeze', self.packet, broken, '--replace')
        self.assertEqual((self.manifest.read_text(), sorted(p.name for p in (self.private / 'briefs').iterdir())),
                         before)
        self.assertEqual((self.private / 'briefs' / f'{self.case}.json').read_text(), brief)

    def test_freeze_refuses_source_outside_packet(self):
        row = json.loads((self.packet / 'post-review.json').read_text())
        row['claims'][0]['source'] = '../outside.txt'
        (self.root / 'outside.txt').write_text('x')
        write(self.packet / 'post-review.json', row)
        with self.assertRaises(ValueError):
            run(*self.base, 'freeze', self.packet, '--replace')

    def test_empty_manifest_fails_every_command(self):
        empty = ('--manifest', self.root / 'none.json', '--private', self.private)
        self.assertEqual(run(*empty, 'verify')[0], 1)
        self.assertEqual(run(*empty, 'check', self.root)[0], 1)
        self.assertEqual(run(*empty, 'judge', self.root, self.root, '--out', self.root / 'j', '--seed', 1)[0], 1)
        self.assertFalse((self.root / 'j').exists())

    def test_new_number_and_unsupported_uncertainty_are_vetoed(self):
        folder = self.candidate('bad', 'Lose 23 of 100 and it is within the noise.')
        code, report = run(*self.base, 'check', folder)
        vetoes = {v['veto']: v['detail'] for v in report['results'][0]['vetoes']}
        self.assertEqual(code, 1)
        self.assertEqual(vetoes['number_not_in_frozen_inputs'], ['23'])
        self.assertIn('uncertainty_without_basis', vetoes)

    def test_missing_candidate_copy_fails(self):
        code, report = run(*self.base, 'check', self.root / 'nothing')
        self.assertEqual((code, report['results'][0]['vetoes'][0]['veto']), (1, 'empty'))

    def test_judge_writes_both_orders_and_keeps_mapping_apart(self):
        baseline = self.candidate('baseline', 'Old copy 16.')
        candidate = self.candidate('candidate', 'New copy 17.')
        out = self.root / 'judge'
        code, report = run(*self.base, 'judge', baseline, candidate, '--out', out, '--seed', 7)
        self.assertEqual(code, 0)
        ab = json.loads((out / 'packets' / f'{self.case}-ab.json').read_text())
        ba = json.loads((out / 'packets' / f'{self.case}-ba.json').read_text())
        self.assertEqual((ab['A'], ab['B']), (ba['B'], ba['A']))
        self.assertNotIn('baseline', json.dumps(ab))
        self.assertNotIn('Lose 17', json.dumps(ab))
        self.assertFalse(list(out.rglob('*mapping*')))
        mapping = json.loads((self.root / 'judge.mapping.private.json').read_text())['cases'][self.case]
        texts = {'baseline': 'Old copy 16.', 'candidate': 'New copy 17.'}
        self.assertEqual((ab['A'], ba['A']), (texts[mapping['ab']['A']], texts[mapping['ba']['A']]))
        self.assertEqual(run(*self.base, 'judge', baseline, candidate, '--out', out, '--seed', 7)[1]['packets'],
                         report['packets'])

    def test_judge_refuses_missing_copy(self):
        baseline = self.candidate('baseline', 'Old copy.')
        code, _ = run(*self.base, 'judge', baseline, self.root / 'nothing', '--out', self.root / 'j', '--seed', 1)
        self.assertEqual(code, 1)


if __name__ == '__main__':
    unittest.main()
