import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rahil-design/scripts'))
from social_table import value_markup


class HighlightIntegrityTests(unittest.TestCase):
    def test_highlight_cannot_invent_a_value(self):
        with self.assertRaises(ValueError):
            value_markup({'value': '16/30', 'highlight': '26/30'})

    def test_valid_highlight_preserves_and_escapes_the_original_value(self):
        self.assertEqual(value_markup({'value': 'A < 26/30', 'highlight': '26/30'}),
                         'A &lt; <span class="focus">26/30</span>')


class AltValueIntegrityTests(unittest.TestCase):
    def brief(self, alt):
        return {'id': 'subset', 'title': 'Subset result', 'alt': alt,
                'displayed_values': ['6'], 'required_phrases': []}

    def test_larger_number_does_not_satisfy_displayed_value(self):
        import check_alt
        self.assertFalse(check_alt.check(self.brief('Subset result: 16 victims.'))['passed'])

    def test_sign_change_does_not_satisfy_displayed_value(self):
        import check_alt
        self.assertFalse(check_alt.check(self.brief('Subset result: −6 victims.'))['passed'])

    def test_exact_value_in_prose_is_accepted(self):
        import check_alt
        self.assertTrue(check_alt.check(self.brief('Subset result: 6 victims.'))['passed'])


class WeeklyCoverageTests(unittest.TestCase):
    def setUp(self):
        self.plan = {'revision': 'live-1', 'episodes': [
            {'episode_id': 'one', 'start': '2026-10-26T09:30:00-04:00', 'series': 'Sats per Share'}]}
        self.packet = {'from': '2026-10-26', 'through': '2026-11-01', 'plan_revision': 'live-1',
                       'slots': [{'episode_id': 'one', 'start': '2026-10-26T09:30:00-04:00',
                                  'series': 'Sats per Share', 'state': 'source_hold', 'ready': False,
                                  'template': 'Use the dated filing.', 'required_fields': ['filing URL'],
                                  'skip_criteria': ['No filing']}]}

    def test_wrong_week_cannot_pass_with_zero_slots(self):
        import weekly_check
        self.packet.update({'from': '2027-01-01', 'through': '2027-01-07', 'slots': []})
        self.assertFalse(weekly_check.check(self.packet, self.plan)['passed'])

    def test_correct_coverage_is_stable_and_never_release_approval(self):
        import weekly_check
        first = weekly_check.check(self.packet, self.plan)
        self.assertTrue(first['passed'])
        self.assertFalse(first['release_approval'])
        self.assertEqual(first, weekly_check.check(self.packet, self.plan))

    def test_missing_and_duplicate_slots_fail(self):
        import copy
        import weekly_check
        missing = copy.deepcopy(self.packet)
        missing['slots'] = []
        self.assertFalse(weekly_check.check(missing, self.plan)['passed'])
        duplicate = copy.deepcopy(self.packet)
        duplicate['slots'].append(duplicate['slots'][0])
        self.assertFalse(weekly_check.check(duplicate, self.plan)['passed'])
