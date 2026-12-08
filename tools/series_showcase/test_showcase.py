# design-owner: rahil-design because these tests render fixtures of Rahil's Poster series cards
"""python -m unittest tools.series_showcase.test_showcase -v"""
import copy as _copy
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from . import card, copy
from .evidence import EvidenceError, validate_block
from .render import load_episode, render
from .select import choose

SAMPLES = Path(__file__).parent / 'samples'


def sample(name):
    return json.loads((SAMPLES / f'{name}.json').read_text())


def design(series):
    return card.design()['series'][series]


class Selection(unittest.TestCase):
    def test_each_sample_gets_the_form_its_data_and_point_call_for(self):
        expected = {'asset-transfer-vs-redeem': 'swimlane', 'asset-redeem-days': 'bars',
                    'fde-filing-update': 'record_diff', 'fde-two-phrases': 'excerpt',
                    'test-wrong-quarter': 'results_grid', 'test-prompt-variants': 'bars',
                    'paper-carryover-decay': 'line', 'paper-rerun-gap': 'slope',
                    'play-price-breakeven': 'line', 'play-price-breakeven-stat': 'stat'}
        for name, form in expected.items():
            ep = load_episode(SAMPLES / f'{name}.json')
            self.assertEqual(choose(ep, design(ep['series']))['chosen']['form'], form, name)

    def test_same_data_different_point_changes_the_form(self):
        ep = sample('play-price-breakeven-stat')
        self.assertEqual(choose(ep, design('play'))['chosen']['form'], 'stat')
        ep['point'] = 'threshold'
        self.assertEqual(choose(ep, design('play'))['chosen']['form'], 'line')

    def test_two_numbers_are_a_sentence_not_a_bar_chart(self):
        ep = sample('test-prompt-variants')
        ep['evidence'][0]['items'] = ep['evidence'][0]['items'][:2]
        d = choose(ep, design('test'))
        self.assertEqual(d['chosen']['form'], 'stat')
        self.assertTrue(any(r['form'] == 'bars' for r in d['rejected']))

    def test_over_capacity_is_rejected_with_a_reason_not_shrunk(self):
        ep = sample('test-wrong-quarter')
        rows = ep['evidence'][0]['rows']
        ep['evidence'][0]['rows'] = (rows * 3)[:6]
        with self.assertRaisesRegex(ValueError, 'split the rest'):
            choose(ep, design('test'))

    def test_override_needs_a_reason_and_a_drawable_form(self):
        ep = sample('play-price-breakeven-stat')
        ep['form'] = {'form': 'line'}
        with self.assertRaisesRegex(ValueError, 'written reason'):
            choose(ep, design('play'))
        ep['form'] = {'form': 'swimlane', 'reason': 'want a timeline here'}
        with self.assertRaisesRegex(ValueError, 'cannot draw'):
            choose(ep, design('play'))
        ep['form'] = {'form': 'line', 'reason': 'thread image two needs the curve'}
        d = choose(ep, design('play'))
        self.assertEqual((d['chosen']['form'], d['chosen']['selector_choice']), ('line', 'stat'))


class Rules(unittest.TestCase):
    def test_slogan_headlines_and_missing_numbers_are_rejected(self):
        ep = sample('fde-filing-update')
        ep.update(headline='Wrong year. No write.', dek='')
        problems = ' '.join(copy.lint(ep))
        self.assertIn('slogan', problems)
        self.assertIn('number', problems)
        ep.update(headline='Transfer ≠ redemption for 3 funds')
        self.assertIn('≠', ' '.join(copy.lint(ep)))

    def test_hero_numbers_must_be_traceable(self):
        ep = sample('paper-rerun-gap')
        self.assertEqual(copy.lint(ep), [])
        ep['hero'][0]['value'] = '−42%'
        self.assertIn('does not match its derivation', ' '.join(copy.lint(ep)))
        ep = sample('test-prompt-variants')
        ep['hero'][0]['value'] = '13/12'
        self.assertIn('traceable', ' '.join(copy.lint(ep)))

    def test_hero_number_may_not_repeat_in_headline(self):
        ep = sample('test-prompt-variants')
        ep['headline'] = 'Two changes got 11 of 12 cases right.'
        self.assertIn('repeated in the headline', ' '.join(copy.lint(ep)))
        ep = sample('test-wrong-quarter')
        self.assertEqual(copy.lint(ep), [], 'computed pass counts count as traceable')

    def test_each_series_has_its_own_structure(self):
        layouts = {sd['layout'] for sd in card.design()['series'].values()}
        self.assertEqual(len(layouts), 5)
        pages = {k: card.page(load_episode(SAMPLES / f'{n}.json'), card.design()['series'][k], '')
                 for k, n in [('asset', 'asset-transfer-vs-redeem'), ('fde', 'fde-two-phrases'),
                              ('test', 'test-wrong-quarter'), ('paper', 'paper-rerun-gap'), ('play', 'play-price-breakeven')]}
        for marker, key in [('class="duo', 'asset'), ('class="slip"', 'fde'), ('class="score"', 'test'),
                            ('class="spine"', 'paper'), ('class="band"', 'play')]:
            self.assertIn(marker, pages[key])
            self.assertEqual(sum(marker in p for p in pages.values()), 1, marker)

    def test_post_must_not_repeat_the_card(self):
        ep = sample('fde-filing-update')
        self.assertEqual(copy.lint(ep), [])
        ep['post'] = 'Look: ' + ep['headline']
        self.assertIn('repeats the card headline', ' '.join(copy.lint(ep)))

    def test_poster_is_default_and_every_theme_passes_contrast(self):
        d = card.design()
        self.assertEqual(d['default_theme'], 'poster')
        for name, theme in d['themes'].items():
            for key, colors in theme['series'].items():
                self.assertTrue(copy.contrast(colors)['passed'], (name, key))

    def test_hill_climb_winners_are_the_defaults(self):
        d = card.design()
        self.assertEqual({k: sd['variant'] for k, sd in d['series'].items()}, d['hill_climb']['selected'])

    def test_every_series_palette_passes_text_contrast(self):
        for key, sd in card.design()['series'].items():
            self.assertTrue(copy.contrast(sd['colors'])['passed'], key)

    def test_excerpt_highlights_must_be_verbatim(self):
        b = _copy.deepcopy(sample('fde-two-phrases')['evidence'][0])
        b['highlights'] = ['as restated later']
        with self.assertRaises(EvidenceError):
            validate_block(b)

    def test_alt_text_carries_the_data(self):
        ep = load_episode(SAMPLES / 'test-wrong-quarter.json')
        alt = copy.alt_text(ep, ep['evidence'][0], 'results_grid')
        self.assertIn('A passed 1 of 3', alt)
        self.assertIn('Sample data', alt)


class SolFindings(unittest.TestCase):
    """Regressions for the PR 170 GPT Sol review (F3-F13 unit level; F1-F3 browser level below)."""

    def test_f5_derivation_is_bounded_arithmetic(self):
        from .integrity import arithmetic
        self.assertAlmostEqual(arithmetic('(1.9 - 3.1) / 3.1'), -0.387, 3)
        for bad in ('9**9**9', '1/0', '1+', '__import__("os")', 'a+1', '1e400*1'):
            with self.assertRaises(ValueError):
                arithmetic(bad)
        ep = sample('paper-rerun-gap')
        ep['hero'][0]['from'] = '1/0'
        self.assertIn('rejected', ' '.join(copy.lint(ep)))

    def test_f6_episode_id_cannot_escape_output(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            ep = sample('test-wrong-quarter')
            ep['episode_id'] = 'x/../../outside'
            p = tmp / 'e.json'
            p.write_text(json.dumps(ep))
            with self.assertRaisesRegex(ValueError, 'slug'):
                load_episode(p)
        finally:
            shutil.rmtree(tmp)

    def test_f7_hero_numbers_match_whole_numbers_not_substrings(self):
        ep = sample('test-prompt-variants')
        ep['hero'][0]['value'] = '1/2'
        self.assertIn('traceable', ' '.join(copy.lint(ep)))

    def test_f8_nonfinite_values_rejected(self):
        b = _copy.deepcopy(sample('paper-carryover-decay')['evidence'][0])
        b['lines'][0]['points'][3][1] = float('nan')
        with self.assertRaises(EvidenceError):
            validate_block(b)

    def test_f9_f11_f12_selector_capacity(self):
        from .select import CAPACITY
        neg = {'kind': 'values', 'zero_baseline': True, 'items': [{'label': 'A', 'value': -0.1}, {'label': 'B', 'value': 10}, {'label': 'C', 'value': 20}]}
        self.assertFalse(CAPACITY['bars'](neg)[0])
        mismatch = {'lines': [{'name': 'A', 'points': [[0, 1], [1, 2]]}, {'name': 'B', 'points': [[10, 3], [20, 4]]}]}
        self.assertFalse(CAPACITY['slope'](mismatch)[0])
        rows = [{'field': f'f{i}', 'source': '1', 'current': '1', 'action': 'keep'} for i in range(5)]
        rows.append({'field': 'g', 'source': '2', 'current': '1', 'action': 'write'})
        self.assertTrue(CAPACITY['record_diff']({'rows': rows})[0])

    def test_f10_refined_bars_draw_reference(self):
        from . import forms_v2
        from .evidence import fmt
        b = _copy.deepcopy(sample('asset-redeem-days')['evidence'][0])
        b['reference'] = {'value': 2, 'label': 'Payout target'}
        self.assertIn('Payout target', ''.join(forms_v2.bars(b, 936, 600, fmt, 'b')))

    def test_f4_cache_verifier_rejects_empty_or_partial_manifests(self):
        from .integrity import verify_render
        tmp = Path(tempfile.mkdtemp())
        try:
            (tmp / 'manifest.json').write_text(json.dumps({'artifacts': {}, 'checks': {'x': {'passed': True}}, 'passed': True}))
            _, bad = verify_render(tmp)
            self.assertTrue(any('lacks card.png' in b for b in bad))
            (tmp / 'manifest.json').write_text(json.dumps({'artifacts': {'card.png': '0' * 64}, 'checks': {'x': {'passed': False}}, 'passed': True}))
            _, bad = verify_render(tmp)
            self.assertIn('card.png missing', bad)
            self.assertIn('recorded verdict disagrees with its checks', bad)
        finally:
            shutil.rmtree(tmp)


class Readiness(unittest.TestCase):
    def setUp(self):
        from . import ready
        self.ready = ready
        self.tmp = Path(tempfile.mkdtemp())
        self.hq = self.tmp / 'reservations.json'
        self.hq.write_text(json.dumps({'episodes': [
            {'episode_id': 'r-test', 'series': 'break-the-model', 'question': 'Millions versus thousands', 'publication_url': None},
            {'episode_id': 'r-done', 'series': 'break-the-model', 'question': 'old', 'publication_url': 'https://x.com/p/1'}]}))
        self._hq, ready.HQ = ready.HQ, self.hq

    def tearDown(self):
        self.ready.HQ = self._hq
        shutil.rmtree(self.tmp)

    def checks(self, path):
        ok, items = self.ready.ready(path)
        return ok, {i['check']: i['passed'] for i in items}

    def test_scaffold_is_not_ready_until_filled_rendered_and_reviewed(self):
        p = self.ready.new('test', 'ep-1', 'r-test', self.tmp)
        ok, c = self.checks(p)
        self.assertFalse(ok)
        self.assertFalse(c['no TODO placeholders'])
        self.assertTrue(c['HQ reservation matches series'])
        self.assertFalse(c['rendered from this exact episode file'])

    def test_reservation_must_exist_and_match_series(self):
        with self.assertRaisesRegex(ValueError, 'not found'):
            self.ready.new('test', 'ep-2', 'missing', self.tmp)
        with self.assertRaisesRegex(ValueError, 'belongs to'):
            self.ready.new('play', 'ep-3', 'r-test', self.tmp)

    def test_fixtures_and_published_reservations_are_never_ready(self):
        ok, c = self.checks(SAMPLES / 'test-wrong-quarter.json')
        self.assertFalse(ok)
        self.assertFalse(c['real episode (is_fixture false)'])
        p = self.ready.new('test', 'ep-4', 'r-done', self.tmp)
        ok, c = self.checks(p)
        self.assertFalse(c['reservation not already published'])


@unittest.skipUnless(os.environ.get('SHOWCASE_RENDER'), 'set SHOWCASE_RENDER=1 to run the browser test')
class Rendering(unittest.TestCase):
    def test_f1_crossing_gate_detects_line_through_label(self):
        import asyncio
        from playwright.async_api import async_playwright

        async def run():
            async with async_playwright() as p:
                b = await p.chromium.launch()
                tab = await b.new_page(viewport={'width': 1080, 'height': 1350})
                await tab.set_content('<body><h1>x</h1><main id="figure"><svg data-chart viewBox="0 0 600 300" width="600" height="300">'
                                      '<polyline class="data" points="0,150 600,150" style="fill:none;stroke:red;stroke-width:4"/>'  # design-lint: allow synthetic gate fixture
                                      '<line class="guide" x1="400" x2="400" y1="0" y2="300" style="stroke:black;stroke-width:2"/>'  # design-lint: allow synthetic gate fixture
                                      '<text x="40" y="160" style="font:600 46px sans-serif">Treated</text>'
                                      '<text x="380" y="60" style="font:600 46px sans-serif">day 15</text>'
                                      '<text x="40" y="280" style="font:600 46px sans-serif">clear</text></svg></main></body>')
                m = await tab.evaluate(card.CHECK_JS)
                await b.close()
                return m
        m = asyncio.run(run())
        self.assertEqual(sorted(m['crossed']), ['Treated', 'day 15'])

    def test_f2_and_f3_width_gate_and_ready_reverifies_artifacts(self):
        from . import ready as ready_mod
        tmp = Path(tempfile.mkdtemp(dir=Path.home() / 'scratch'))
        try:
            ep = sample('play-price-breakeven')
            ep['headline'] = 'W' * 72
            wide = tmp / 'wide.json'
            wide.write_text(json.dumps(ep))
            res = render(wide, tmp / 'wide')
            self.assertFalse(res['passed'])
            self.assertIn('page_width', res['failed'])
            good = render(SAMPLES / 'test-wrong-quarter.json', tmp / 'good')
            out = Path(good['dir'])
            man, bad = __import__('tools.series_showcase.integrity', fromlist=['x']).verify_render(out)
            self.assertEqual(bad, [])
            (out / 'card.png').write_bytes(b'tampered')
            _, bad = __import__('tools.series_showcase.integrity', fromlist=['x']).verify_render(out)
            self.assertIn('card.png modified after render', bad)
        finally:
            shutil.rmtree(tmp)

    def test_render_passes_reuses_and_refuses_tampering(self):
        tmp = Path(tempfile.mkdtemp(dir=Path.home() / 'scratch'))
        try:
            first = render(SAMPLES / 'test-wrong-quarter.json', tmp)
            self.assertTrue(first['passed'], first)
            again = render(SAMPLES / 'test-wrong-quarter.json', tmp)
            self.assertEqual(again['status'], 'cached')
            (Path(first['dir']) / 'alt.txt').write_text('edited\n')
            with self.assertRaisesRegex(ValueError, 'modified'):
                render(SAMPLES / 'test-wrong-quarter.json', tmp)
        finally:
            shutil.rmtree(tmp)


if __name__ == '__main__':
    unittest.main()
