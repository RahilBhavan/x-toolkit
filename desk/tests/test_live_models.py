"""A failed collector must not substitute a historical export for live data."""
import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from xdesk import live_models, notify


class LiveModels(unittest.TestCase):
    def test_base_draft_compares_windows_and_refuses_inconsistent_history(self):
        history = {'latest': 0.855, '7d_ago': 0.890, '30d_ago': 0.829,
                   '7d_change_pp': -3.5, '30d_change_pp': 2.6}
        day = dt.date(2026, 12, 7)
        draft = live_models.draft_result(live_models.base_draft, history, day)['draft']
        self.assertIn('fell 3.5 percentage points', draft)
        self.assertIn('2.6 points higher than 30 days earlier', draft)
        self.assertIn('may be partial', draft)
        history['30d_change_pp'] = -2.6
        self.assertIn('draft_held', live_models.draft_result(live_models.base_draft, history, day))

    def test_strategy_requires_proceeds_attribution_and_aligned_period(self):
        window = {'period_start': '2026-11-30', 'period_end': '2026-12-06'}
        filing = {'filed': '2026-12-07'}
        parsed = {
            'repurchases': [{**window, 'security': 'STRC', 'usd_m': 292.7}],
            'atm': [{**window, 'security': 'MSTR', 'net_proceeds_m': 319.7}],
            'reserve_used': [{**window, 'reserve_used_m': 17.2}],
        }
        self.assertIn('draft_held', live_models.draft_result(live_models.strategy_draft, filing, parsed))
        parsed['strc_funding_m'] = '292.7'
        draft = live_models.draft_result(live_models.strategy_draft, filing, parsed)['draft']
        self.assertIn('92% of Strategy’s $319.7M', draft)
        self.assertIn('$17.2M in preferred dividends', draft)
        parsed['atm'][0]['period_end'] = '2026-12-05'
        self.assertIn('draft_held', live_models.draft_result(live_models.strategy_draft, filing, parsed))

    def test_model_notifications_are_separate_and_go_only_to_tots(self):
        story = {'model': 'Base Stablecoin Mix', 'draft': 'Base draft',
                 'source': 'https://basescan.org/block/1 | https://defillama.com/stablecoins/Base'}
        base, strategy = live_models.delivery_events([story], {'Macro Lab → Strategy': 'filing unavailable'})
        self.assertEqual('Base draft\n\nhttps://defillama.com/stablecoins/Base', base['text'])
        self.assertIn('Draft held. filing unavailable', strategy['text'])
        self.assertNotEqual(base['event'], strategy['event'])
        with patch.object(notify, 'tots_ready', return_value=True), \
             patch.object(notify, 'tots_send', return_value=(True, 'ok')) as send, \
             patch.object(notify, '_record'), patch.object(notify, '_post_routine') as routine:
            self.assertIn('via T3 Tots', notify.send(base))
        self.assertEqual(base['text'], send.call_args.args[0]['text'])
        routine.assert_not_called()

    def test_independent_feed_failure_preserves_the_other_story(self):
        at = dt.datetime.fromisoformat('2026-12-07T12:00:00-05:00')
        story = {'model': 'Macro Lab → Strategy', 'receipt': 'example'}
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(live_models, 'OUT', Path(directory)), \
             patch.object(live_models, 'collect_base', side_effect=ValueError('stale block')), \
             patch.object(live_models, 'collect_strategy', return_value=story):
            stories, skipped = live_models.preview(at)
        self.assertEqual([story], stories)
        self.assertEqual({'Base Stablecoin Mix': 'stale block'}, skipped)
