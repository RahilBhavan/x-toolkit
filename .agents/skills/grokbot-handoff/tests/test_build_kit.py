import importlib.util
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / 'scripts/build_kit.py'
spec = importlib.util.spec_from_file_location('build_kit', path)
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)


class HandoffScopeTests(unittest.TestCase):
    def test_local_date_filter_across_dst_excludes_other_slots(self):
        plan = {'episodes': [{'start': t} for t in ['2026-10-25T17:00:00-04:00',
                '2026-10-26T09:30:00-04:00', '2026-11-01T17:00:00-05:00', '2026-11-02T09:30:00-05:00']]}
        result = kit.selected_episodes(plan, date(2026, 10, 26), date(2026, 11, 1))
        self.assertEqual([r['start'][:10] for r in result], ['2026-10-26', '2026-11-01'])
        with self.assertRaises(ValueError):
            kit.selected_episodes(plan, date(2026, 11, 2), date(2026, 11, 1))

    def test_design_rejection_is_not_presented_as_refresh(self):
        with patch.object(kit, 'verify_package', return_value={'evidence_gaps': ['Chart Reviewer rejected labels']}):
            _, status = kit.package_state(Path('/unused'), {'e': 'revision'}, {'episode_id': 'e'})
        self.assertIn('BLOCKED: Chart Reviewer rejected labels', status)
        self.assertNotIn('refreshed', status)

    def test_required_design_review_blocks_unreviewed_images_only(self):
        payload = {'evidence_gaps': [], 'assets': [{'path': 'media/images/a.png', 'sha256': 'reviewed'},
                                                   {'path': 'media/images/b.png', 'sha256': 'new'},
                                                   {'path': 'media/notes.md', 'sha256': 'text'}]}
        reviews = {'reviewed': 'passed'}
        with patch.object(kit, 'verify_package', return_value=payload), \
                patch.object(kit, 'design_review', side_effect=lambda sha, image=None: reviews.get(sha, 'missing')):
            _, relaxed = kit.package_state(Path('/unused'), {'e': 'r'}, {'episode_id': 'e'})
            strict_payload, strict = kit.package_state(Path('/unused'), {'e': 'r'}, {'episode_id': 'e'}, True)
            reviews['new'] = 'passed'
            _, cleared = kit.package_state(Path('/unused'), {'e': 'r'}, {'episode_id': 'e'}, True)
        self.assertIn('design review 1/2 passed', relaxed)
        self.assertEqual(strict, 'BLOCKED: design review pending: media/images/b.png')
        self.assertEqual(strict_payload['evidence_gaps'], ['design review pending: media/images/b.png'])
        self.assertEqual(payload['evidence_gaps'], [])
        self.assertIn('design review 2/2 passed', cleared)

    def test_design_review_is_required_by_default_after_the_trial(self):
        self.assertFalse(kit.review_required(False, date(2026, 11, 2)))
        self.assertTrue(kit.review_required(False, date(2026, 11, 3)))
        self.assertTrue(kit.review_required(True, date(2026, 10, 26)))

    def test_review_only_has_no_posting_steps(self):
        fields = dict(first_day='2026-10-20', last_day='2026-11-02', timezone='America/Detroit',
                      endpoint='https://example.com/mcp', plan_revision='plan', proof_episode='episode', proof_package='package')
        text = kit.review_only_prompt(fields, date(2026, 10, 26), date(2026, 11, 1))
        self.assertIn('No publication, routine activation or schedule changes', text)
        self.assertIn('genuine changes_requested', text)
        self.assertNotIn('STEP 2', text)
        self.assertNotIn('At the slot time', text)

    def test_media_rubric_is_per_series_and_reaches_both_prompts(self):
        rubric = kit.review_media_text()
        for needle in ('REVIEWING MEDIA', '1080x1350', 'STANDARD.md', 'Sofia Sans Extra Condensed', 'not Rahil\'s design approval'):
            self.assertIn(needle, rubric)
        fields = dict(first_day='a', last_day='b', timezone='z', endpoint='e', plan_revision='p',
                      proof_episode='x', proof_package='y', review_media=rubric)
        self.assertIn('REVIEWING MEDIA', kit.review_only_prompt(fields, None, None))
        self.assertIn('{review_media}', (kit.SKILL / 'templates/GROK-PROMPT.txt').read_text())

    def test_series_rules_are_copied_for_every_series(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            kit.copy_series_rules(Path(tmp))
            root = Path(tmp) / 'design-rules/series'
            self.assertTrue((root / 'STANDARD.md').exists())
            self.assertEqual(sorted(p.name for p in root.iterdir() if p.is_dir()),
                             ['held-out', 'one-lever', 'receipts', 'requested', 'sat-math', 'wei-math'])


if __name__ == '__main__':
    unittest.main()
