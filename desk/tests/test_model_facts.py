"""Model export checks for the desk's dated editorial facts."""
import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from xdesk import model_facts


class ModelFacts(unittest.TestCase):
    def test_base_uses_the_blended_denominator(self):
        snapshot = {
            'chain': 'Base', 'block': 53384407, 'block_time_utc': '2026-11-01T18:36:01Z',
            'tokens': [
                {'symbol': 'USDC', 'address': '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913',
                 'decimals': 6, 'raw_totalSupply': '4000000000000000'},
                {'symbol': 'USDe', 'supply': 600_000_000},
            ],
            'excluded': {'defillama_usd_total': 400_000_000},
            'defillama': {'base_total_usd': 4_800_000_000},
            'usdc_share': {'of_defillama_base_total_using_onchain_usdc': 0.8},
        }
        date = dt.date(2026, 12, 7)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            export = root / 'base.json'
            raw = json.dumps(snapshot).encode()
            export.write_bytes(raw)
            with patch.object(model_facts, 'OUT', root), patch.dict(os.environ, {
                'XDESK_MODEL_BASE': str(export),
                'XDESK_MODEL_MACRO': str(root / 'missing.json'),
            }):
                record = model_facts.refresh(date)
                self.assertEqual({'macro': 'snapshot missing'}, record['skipped'])
                fact, = record['facts']
                self.assertIn('80.0%', fact['text'])
                self.assertIn('using onchain supply for USDC and USDe', fact['text'])
                snapshot['usdc_share']['of_defillama_base_total_using_onchain_usdc'] = 4 / 4.8
                export.write_text(json.dumps(snapshot))
                self.assertIn('base', model_facts.refresh(date)['skipped'])
                self.assertEqual(fact, model_facts.receipt(fact['id'], date))
                archived = root / 'models' / 'snapshots' / f'{fact["snapshot_sha256"]}.json'
                self.assertEqual(raw, archived.read_bytes())
