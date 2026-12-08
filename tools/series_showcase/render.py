# design-owner: rahil-design because the feed preview wraps QSL 5.0.0 series cards from design/series.json
"""Validate -> select -> compose -> render -> check. Outputs are drafts; nothing publishes."""
import asyncio
import base64
import hashlib
import json
import re
from html import escape as esc
from pathlib import Path

from . import card, copy
from .evidence import validate_block
from .select import choose
from .integrity import verify_render

REQUIRED = ('schema', 'series', 'episode_id', 'is_fixture', 'number', 'point', 'headline', 'source', 'evidence')


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_episode(path):
    ep = json.loads(Path(path).read_text())
    missing = [k for k in REQUIRED if k not in ep]
    if missing:
        raise ValueError('episode missing: ' + ', '.join(missing))
    if ep['schema'] != 'showcase/1':
        raise ValueError('schema must be showcase/1')
    systems = card.design()['series']
    if ep['series'] not in systems:
        raise ValueError('series must be one of ' + ', '.join(systems))
    if not isinstance(ep['is_fixture'], bool):
        raise ValueError('is_fixture must be explicit')
    if not isinstance(ep['episode_id'], str) or not re.fullmatch('[a-z0-9][a-z0-9-]{0,63}', ep['episode_id']):
        raise ValueError('episode_id must be a lowercase slug (letters, digits, hyphens)')
    if not ep['is_fixture'] and not ep['source'].get('url') and not ep['source'].get('path'):
        raise ValueError('a real episode needs a source url or path')
    for b in ep['evidence']:
        validate_block(b)
    if len({b['id'] for b in ep['evidence']}) != len(ep['evidence']):
        raise ValueError('evidence ids must be unique')
    return ep


def plan(ep, theme=None, variant=None):
    d = card.design()
    sd = dict(d['series'][ep['series']])
    if 'editorial_label' in ep:
        if ep['editorial_label'] != 'Build Notes':
            raise ValueError('Unsupported showcase editorial label')
        sd['name'] = ep['editorial_label']
    theme = theme or d.get('default_theme')
    if theme and theme != 'qsl':
        if theme not in d.get('themes', {}):
            raise ValueError('theme must be one of: qsl, ' + ', '.join(d.get('themes', {})))
        sd['colors'] = d['themes'][theme]['series'][ep['series']]
    sd['theme'] = theme or 'qsl'
    sd['variant'] = variant or sd.get('variant', 'base')
    decision = choose(ep, sd)
    problems = copy.lint(ep)
    return sd, decision, problems


async def _render(ep, sd, decision, out):
    from playwright.async_api import async_playwright
    block = next(b for b in ep['evidence'] if b['id'] == decision['chosen']['block'])
    form = decision['chosen']['form']
    alt = copy.alt_text(ep, block, form)
    floor = card.design()['type_floor_px']
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        tab = await browser.new_page(viewport={'width': 1080, 'height': 1350})
        errors = []
        tab.on('pageerror', lambda e: errors.append(str(e)))
        dek_on_card = False
        for attempt in (False,):
            card_ep = ep if attempt else {k: v for k, v in ep.items() if k != 'dek'}
            await tab.set_content(card.page(card_ep, sd, '', (form, block)))
            await tab.evaluate('document.fonts.ready')
            box = await tab.locator('#figure').evaluate(
                'e=>{const s=getComputedStyle(e);return {w:e.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight),'
                'h:e.clientHeight-parseFloat(s.paddingTop)-parseFloat(s.paddingBottom)}}')
            W, H = int(box['w']), int(box['h'])
            if H < 360:
                continue
            doc = card.page(card_ep, sd, card.form_markup(form, block, W, H, sd.get('variant', 'base')), (form, block))
            (out / 'card.html').write_text(doc)
            await tab.goto((out / 'card.html').as_uri())
            await tab.evaluate('document.fonts.ready')
            m = await tab.evaluate(card.CHECK_JS)
            dek_on_card = attempt
            if not m['fit'] and not m['overlap'] and not m['outside'] and not m['crossed']:
                break
        else:
            if H < 360:
                await browser.close()
                raise ValueError(f'header and footer leave only {H}px for the figure; shorten the headline')
        fonts = {f: await tab.evaluate(f"document.fonts.check(\"400 46px '{f}'\")")
                 for f in {sd['fonts']['display'], sd['fonts']['body'], sd['fonts']['mono']}}
        await tab.screenshot(path=str(out / 'card.png'), clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1350})
        img = base64.b64encode((out / 'card.png').read_bytes()).decode()
        head = ep['headline'] if ep['headline'][-1] in '.?' else ep['headline'] + '.'
        post = ep.get('post') or ' '.join(x for x in (ep.get('hook'), ep.get('dek'), 'Data and method in the reply.') if x)
        feed = ('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#fff;color:#0f1419;font:15px/1.4 Arial}'  # design-lint: allow imitates social feed
                'main{padding:12px 16px}p{white-space:pre-wrap;margin:6px 0 10px}img{width:100%;display:block;border:1px solid #cfd9de;border-radius:16px}</style>'  # design-lint: allow imitates social feed
                f'<main><b>Rahil Bhavan</b> <span style="color:#536471">@Bhavanzim · draft</span><p>{esc(post)}</p>'  # design-lint: allow imitates social feed
                f'<img src="data:image/png;base64,{img}" alt="{esc(alt, quote=True)}"></main>')
        await tab.set_viewport_size({'width': 360, 'height': 900})
        await tab.set_content(feed)
        hgt = await tab.locator('main').evaluate('e=>Math.ceil(e.getBoundingClientRect().height)')
        await tab.screenshot(path=str(out / 'feed-360.png'), clip={'x': 0, 'y': 0, 'width': 360, 'height': min(hgt, 900)})
        await browser.close()
    small = [s for s in m['sizes'] if s['size'] < (floor['support'] if s['support'] else floor['essential'])]
    checks = {
        'fonts': {'passed': all(fonts.values()), 'loaded': fonts},
        'fit': {'passed': not m['fit'] and m['page']['h'] <= 1350, 'overflow': m['fit']},
        'type_floor': {'passed': not small, 'below_floor': small, 'floor_px': floor,
                       'feed_px_at_floor': {k: round(v * 326 / 1080, 1) for k, v in floor.items()}},
        'labels': {'passed': not m['overlap'] and not m['outside'] and not m['crossed'], 'overlap': m['overlap'],
                   'outside': m['outside'], 'crossed_by_data': m['crossed']},
        'headline_lines': {'passed': m['headline_lines'] <= (4 if m['headline_px'] <= 50 else 3),
                           'lines': m['headline_lines'], 'px': m['headline_px'],
                           'rule': 'display headlines <=3 lines; 46-50 px answer lines <=4'},
        'contrast': copy.contrast(sd['colors']),
        'page_errors': {'passed': not errors, 'errors': errors},
        'page_width': {'passed': m['page']['w'] <= 1080 and not m['off_page'], 'scroll_width': m['page']['w'],
                       'text_off_page': m['off_page']},
    }
    checks['layout_priority'] = {'passed': True, 'dek_on_card': dek_on_card,
                                 'rule': 'the card answers; the hook and dek live in the post text'}
    for name, body in (('alt.txt', alt), ('post.txt', post)):
        (out / name).write_text(body + '\n')
    return checks


def render(path, out_root=None, theme=None, variant=None):
    path = Path(path).resolve()
    ep = load_episode(path)
    sd, decision, problems = plan(ep, theme, variant)
    if problems:
        raise ValueError('copy rules: ' + '; '.join(problems))
    engine = {p.name: sha(p) for p in sorted(Path(card.HERE).glob('*.py'))}
    engine['series.json'] = sha(card.HERE / 'design/series.json')
    engine.update({f'font:{f}': sha(card.FONT_DIR / f) for _, f, _ in card.FONTS})
    rev = hashlib.sha256(json.dumps({'ep': ep, 'engine': engine, 'theme': sd['theme'], 'variant': sd['variant']}, sort_keys=True).encode()).hexdigest()[:12]
    root = Path(out_root or path.parent / 'renders').resolve()
    out = (root / rev).resolve()
    if not out.is_relative_to(root):
        raise ValueError('render output escapes its output root')
    if (out / 'manifest.json').exists():
        man, bad = verify_render(out)
        if not bad:
            return {'status': 'cached', 'dir': str(out), **{k: man[k] for k in ('form', 'passed')}}
        raise ValueError(f'{out} failed verification ({"; ".join(bad)}); refusing to reuse it')
    out.mkdir(parents=True, exist_ok=True)
    try:
        checks = asyncio.run(_render(ep, sd, decision, out))
    except BaseException:
        for f in out.iterdir():
            f.unlink()
        out.rmdir()
        raise
    (out / 'decision.json').write_text(json.dumps(decision, indent=2) + '\n')
    passed = all(c['passed'] for c in checks.values())
    man = {'status': 'draft', 'publication': 'not authorized', 'series': ep['series'], 'qsl': sd['qsl'], 'theme': sd['theme'], 'variant': sd['variant'],
           'layout': sd['layout'], 'form': decision['chosen']['form'], 'block': decision['chosen']['block'],
           'is_fixture': ep['is_fixture'], 'passed': passed, 'checks': checks, 'episode_sha256': sha(path),
           'engine': engine, 'live_x_crop_checked': False, 'human_review': 'pending',
           'artifacts': {p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file()}}
    (out / 'manifest.json').write_text(json.dumps(man, indent=2) + '\n')
    return {'status': 'rendered', 'dir': str(out), 'form': man['form'], 'passed': passed,
            'failed': [k for k, c in checks.items() if not c['passed']]}
