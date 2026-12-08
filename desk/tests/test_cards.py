"""Card system contract: data-only specs, the form registry, rotation and the browser checks.

The browser tests open Firefox through the hub .venv; they skip when that Python or Playwright is missing.
"""
import importlib, json, subprocess, sys, types, unittest
from pathlib import Path

DESK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DESK))
from xdesk import card, card_page  # noqa: E402

SYSTEMS = card_page.SYSTEMS
CLAIMS = card_page.CLAIMS
# Numbers a system key may hold: declared units, colour order, symbols per row. Everything else that is a number is
# layout and must be computed from the data by the form.
NUMERIC_OK = {'unit_value', 'order', 'per_row'}
SPECS = sorted(p.stem for p in (DESK / 'cards').glob('*.json'))


def numbers_in(x, path=''):
    if isinstance(x, bool): return []
    if isinstance(x, (int, float)): return [path]
    if isinstance(x, dict): return [p for k, v in x.items() if k not in NUMERIC_OK for p in numbers_in(v, f'{path}.{k}')]
    if isinstance(x, list): return [p for i, v in enumerate(x) for p in numbers_in(v, f'{path}[{i}]')]
    return []


def venv_ok():
    try: return subprocess.run([str(card.VENV_PY), '-c', 'import playwright'], capture_output=True).returncode == 0
    except OSError: return False


class SpecContract(unittest.TestCase):
    def test_system_keys_hold_no_layout_numbers(self):
        for i in SPECS:
            s = json.loads((DESK / 'cards' / f'{i}.json').read_text())
            for sysname in SYSTEMS:
                if sysname in s:
                    self.assertEqual(numbers_in(s[sysname], sysname), [], f'{i}: layout numbers in the spec')

    def test_every_spec_declares_a_known_claim(self):
        for i in SPECS:
            s = json.loads((DESK / 'cards' / f'{i}.json').read_text())
            self.assertIn(s.get('claim'), CLAIMS, i)

    def test_every_system_has_a_form_for_every_claim_it_uses_and_is_measured(self):
        for sysname in SYSTEMS:
            m = importlib.import_module(f'xdesk.designs.{sysname}')
            self.assertTrue(getattr(m, 'MEASURED', False), sysname)
            for kind, f in m.FORMS.items():
                self.assertIn(f['claim'], CLAIMS, f'{sysname}.{kind}')
            for i in SPECS:
                s = json.loads((DESK / 'cards' / f'{i}.json').read_text())
                if sysname in s:
                    kind = s[sysname]['kind']
                    self.assertEqual(m.FORMS[kind]['claim'], s['claim'], f'{i} {sysname}.{kind}')
                    self.assertIsNone(m.fits(s, kind), f'{i} {sysname}.{kind}')


class Rotation(unittest.TestCase):
    def test_consecutive_made_posts_use_different_systems(self):
        seq = card_page.made_sequence()
        picks = [card_page.system_for(i, {}) for i in seq]
        self.assertTrue(all(a != b for a, b in zip(picks, picks[1:])), picks)
        self.assertEqual(set(picks[:3]), set(SYSTEMS))

    def test_a_spec_can_pin_its_system(self):
        self.assertEqual(card_page.system_for('btc-001', {'system': 'munich2'}), 'munich2')

    def test_approved_variants_render_through_lane_style(self):
        for bank_id, system, marker in (
            ('btc-061', 'dubois2', 'Nov 29'),
            ('rwa-008', 'isotype2', 'Franklin 24.01%'),
        ):
            spec = card.spec(bank_id)
            self.assertEqual(card_page.system_for(bank_id, spec), system)
            self.assertIn(marker, card_page.page(spec, bank_id.split('-')[0], 'lane'))

    def test_approved_alternate_does_not_replace_primary_render(self):
        spec = card.spec('rwa-008')
        self.assertIn('Franklin 24.01%', card_page.page(spec, 'rwa', 'lane'))
        self.assertIn('30-day change (pp)', card_page.page(spec, 'rwa', 'lane:dubois2'))

    def test_rotation_palette_respects_variant_and_keeps_direct_style(self):
        spec = dict(card.spec('ai-040'), rotation_palettes={'munich_concentration': 'grape-jade'})
        approved = card_page.page(spec, 'ai', 'lane')
        self.assertIn('#493773', approved)
        self.assertIn('#4cbf87', approved)
        self.assertIn('#594383', card_page.page(spec, 'ai', 'd:munich_concentration'))

    def test_unplanned_ids_still_get_a_stable_system(self):
        a = card_page.system_for('ai-999', {})
        self.assertIn(a, SYSTEMS)
        self.assertEqual(a, card_page.system_for('ai-999', {}))


@unittest.skipUnless(venv_ok(), 'needs the hub .venv with Playwright')
class BrowserChecks(unittest.TestCase):
    def render(self, html):
        m = types.ModuleType('fx'); m.MEASURED = True
        m.design = lambda s, ctx: {'css': '.card{background:#E3D3B8;font:40px sans-serif}.a{position:absolute}', 'html': html, 'lines': 0}
        sys.modules['xdesk.designs.fx'] = m
        out = Path.home() / 'scratch/x-series/test-cards'
        r = card.render('btc-001', str(out), 'd:fx')
        return [p for p in r['problems'] if not p.startswith(('number', 'too many', 'no web font'))]

    def bars(self, b, extra=''):
        return ('<svg width="1200" height="1500" style="position:absolute;left:0;top:0">'
                '<rect data-m="a" data-q="s" data-v="1.75" data-enc="w" x="100" y="600" width="875" height="80" fill="#D41F3A"/>'
                f'<rect data-m="b" data-q="s" data-v="0.425" data-enc="w" x="100" y="700" width="{b}" height="80" fill="#F2B320"/>{extra}</svg>')

    TEXT = '<p class="a" style="left:100px;top:300px;color:#17120E">Some label</p>'

    def test_exact_marks_and_clear_text_pass(self):
        self.assertEqual(self.render(self.bars(212.5) + self.TEXT), [])

    def test_a_mark_drawn_off_scale_fails(self):
        self.assertTrue(any('proportion off' in p for p in self.render(self.bars(300) + self.TEXT)))

    def test_a_shape_over_text_fails(self):
        cover = '<div class="a" style="left:120px;top:300px;width:80px;height:50px;background:#2443B0"></div>'
        self.assertTrue(any('text does not show' in p for p in self.render(self.bars(212.5) + self.TEXT + cover)))

    def test_pale_text_on_its_ground_fails(self):
        pale = self.TEXT.replace('#17120E', '#D9C7A8')
        self.assertTrue(any('low contrast' in p for p in self.render(self.bars(212.5) + pale)))

    def test_numbers_are_read_off_the_rendered_card(self):
        m = types.ModuleType('fx2'); m.MEASURED = False   # a number the form computes, not in any spec string
        m.design = lambda s, ctx: {'css': '.a{position:absolute}', 'html': '<p class="a" style="left:100px;top:300px">999 BTC</p>', 'lines': 0}
        sys.modules['xdesk.designs.fx2'] = m
        r = card.render('btc-001', str(Path.home() / 'scratch/x-series/test-cards'), 'd:fx2')
        self.assertIn('number not supported by the take: 999', r['problems'])

    def test_a_transformed_mark_is_measured_as_drawn(self):
        svg = ('<svg width="1200" height="1500" style="position:absolute;left:0;top:0">'
               '<rect data-m="a" data-q="s" data-v="10" data-enc="w" x="100" y="600" width="100" height="80" fill="#D41F3A"/>'
               '<rect data-m="b" data-q="s" data-v="20" data-enc="w" x="100" y="700" width="200" height="80" fill="#F2B320" transform="scale(.5 1)"/></svg>')
        self.assertTrue(any('proportion off' in p for p in self.render(svg + self.TEXT)))
        self.assertEqual(self.render(svg.replace('scale(.5 1)', 'translate(10 0)') + self.TEXT), [])

    def test_a_skewed_mark_fails(self):
        svg = ('<svg width="1200" height="1500" style="position:absolute;left:0;top:0">'
               '<rect data-m="a" data-q="s" data-v="10" data-enc="w" x="100" y="600" width="100" height="80" fill="#D41F3A"/>'
               '<rect data-m="b" data-q="s" data-v="20" data-enc="w" x="100" y="700" width="200" height="80" fill="#F2B320" transform="matrix(1 0 0.5 1 0 0)"/></svg>')
        self.assertTrue(any('skewed' in p for p in self.render(svg + self.TEXT)))

    def test_a_faint_label_hidden_under_a_shape_fails(self):
        html = (self.TEXT.replace('color:#17120E', 'color:#17120E;opacity:.5') +
                '<div class="a" style="left:90px;top:290px;width:400px;height:80px;background:#FFFFFF"></div>')
        self.assertTrue(any('text does not show' in p for p in self.render(self.bars(212.5) + html)))

    def test_a_skewed_html_mark_fails(self):
        html = ('<div class="a" data-m="a" data-q="h" data-v="10" data-enc="w" style="left:100px;top:600px;width:100px;height:80px;background:#D41F3A"></div>'
                '<div class="a" data-m="b" data-q="h" data-v="20" data-enc="w" style="left:100px;top:700px;width:200px;height:80px;background:#F2B320;transform:skewY(45deg)"></div>')
        self.assertTrue(any('skewed HTML mark' in p for p in self.render(html + self.TEXT)))

    def test_a_css_rotated_html_mark_fails(self):
        html = ('<div class="a" data-m="a" data-q="h" data-v="10" data-enc="area" style="left:100px;top:600px;width:100px;height:100px;background:#D41F3A"></div>'
                '<div class="a" data-m="b" data-q="h" data-v="20" data-enc="area" style="left:400px;top:600px;width:100px;height:100px;background:#F2B320;rotate:45deg"></div>')
        self.assertTrue(any('rotated or skewed HTML mark' in p for p in self.render(html + self.TEXT)))

    def test_a_filtered_pale_label_is_still_checked(self):
        pale = self.TEXT.replace('color:#17120E', 'color:#B9A88A;filter:opacity(50%)')
        self.assertTrue(any('low contrast' in p or 'does not show' in p for p in self.render(self.bars(212.5) + pale)))

    def test_a_near_invisible_label_hidden_under_a_shape_fails(self):
        html = (self.TEXT.replace('color:#17120E', 'color:#17120E;opacity:.1') +
                '<div class="a" style="left:90px;top:290px;width:400px;height:80px;background:#FFFFFF"></div>')
        self.assertTrue(any('text does not show' in p for p in self.render(self.bars(212.5) + html)))

    def test_a_shape_in_a_higher_stacking_context_over_text_fails(self):
        html = ('<div class="a" style="left:0;top:0;width:1200px;height:600px;z-index:1">' + self.TEXT + '</div>'
                '<div class="a" style="left:90px;top:290px;width:400px;height:80px;background:#FFFFFF;z-index:2"></div>')
        self.assertTrue(any('text does not show' in p for p in self.render(self.bars(212.5) + html)))

    def test_unmeasured_card_fails(self):
        self.assertTrue(any('no measured data marks' in p for p in self.render(self.TEXT)))


if __name__ == '__main__':
    unittest.main()
