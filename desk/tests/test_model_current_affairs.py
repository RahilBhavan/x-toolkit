"""Only fresh desk evidence can produce a model-backed current affairs preview."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_desk import sid_at
from xdesk import angles


class CurrentAffairs(unittest.TestCase):
    def test_requires_fresh_link_and_independent_relevance_verdict(self):
        at = dt.datetime.fromisoformat('2026-12-07T12:00:00-05:00')
        text = 'On 2026-11-01, USDC was 84.9% of Base stablecoins using onchain USDC and USDe and DefiLlama for the rest.'
        fact = {'id': 'model-base-test', 'as_of': '2026-11-01', 'lane': 'rwa', 'kind': 'observation',
                'text': text, 'source': 'https://defillama.com/stablecoins/Base'}
        draft = {'trend': 0, 'kind': 'quote', 'lane': 'rwa', 'draft': text, 'fact_id': fact['id'], 'evidence': [text]}
        scan = {'received': at.isoformat(), 'trends': [
            {'lane': 'rwa', 'topic': 'Base stablecoin concentration', 'summary': 'USDC share of Base stablecoins'}
        ]}
        trend = scan['trends'][0]
        with tempfile.TemporaryDirectory() as tmp, patch.object(angles, 'folder', return_value=Path(tmp)):
            path = Path(tmp) / '2026-12-07.json'
            stale = at - dt.timedelta(hours=7)
            trend['post_url'] = f'https://x.com/Research/status/{sid_at(stale)}'
            path.write_text(json.dumps([scan]))
            self.assertIn('last 6 hours', angles.current_affairs({'facts': [fact]}, at)['error'])

            trend['post_url'] = f'https://x.com/Research/status/{sid_at(at)}'
            original = json.dumps([scan])
            path.write_text(original)
            for verdict in ('drop', 'pass'):
                response = {'verdicts': [{'id': 'ang-20261207-1200-1', 'verdict': verdict}]}
                with patch.object(angles.suggest, 'call_model', side_effect=[{'drafts': [draft]}, response]) as call, \
                     patch.object(angles.human, 'score', return_value=[None]):
                    result = angles.current_affairs({'facts': [fact]}, at)
                self.assertEqual('claude-opus-4-5', call.call_args_list[0].kwargs['model'])
                self.assertIn(trend['summary'], call.call_args_list[1].args[0])
                if verdict == 'pass':
                    accepted, = result['accepted']
                    self.assertEqual(fact, accepted['model_fact'])
                    self.assertEqual(trend['post_url'], accepted['post_url'])
                else:
                    self.assertFalse(result['accepted'])
            self.assertEqual(original, path.read_text())
