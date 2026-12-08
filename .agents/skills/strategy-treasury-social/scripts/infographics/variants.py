# design-owner: client:Strategy because these scripts generate treasury-account infographic drafts.
#!/usr/bin/env python3
"""Render every card of a built round in each theme (whiteout, blackout, orangeout) and check each export.

Usage: variants.py PACKAGE --version vN [--themes whiteout,blackout,orangeout]
Writes rounds/vN/variants/<theme>/{charts,feed,checks}/ and rounds/vN/variants/variants.json. The round's own
charts (its spec theme) stay the frozen candidate; variants are alternatives that pass the same geometry, font,
contrast and layout checks. Choosing a theme for a post is an editorial decision, recorded in the spec's `theme`.
"""
import argparse, copy, json, os, shutil, subprocess
from pathlib import Path
from drawing import render, standalone, THEMES
from check import inspect, notes_printed
from layout_rules import card as layout_card, set_misses

def run(package, version, themes):
    r = package / 'rounds' / version
    env = dict(os.environ, FONTCONFIG_FILE=str(r / 'fontconfig.xml'), GIO_USE_VFS='local')
    os.environ['FONTCONFIG_FILE'] = str(r / 'fontconfig.xml')
    specs = json.loads((r / 'figure-specs.json').read_text())
    report = {'version': version, 'themes': {}}
    for theme in themes:
        out = r / 'variants' / theme
        for d in ['charts', 'feed', 'checks']: (out / d).mkdir(parents=True, exist_ok=True)
        cards, layouts = {}, {}
        for s in specs:
            v = copy.deepcopy(s); v['theme'] = theme
            svg = render(v, r / 'assets'); f = out / 'charts' / f"{s['id']}.svg"; f.write_text(svg)
            f.with_suffix('.html').write_text(standalone(svg, r / 'assets', theme))
            subprocess.run(['rsvg-convert', '-o', str(f.with_suffix('.png')), str(f)], env=env, check=True)
            for w in [282, 312]: subprocess.run(['rsvg-convert', '-w', str(w), '-o', str(out / 'feed' / f"{s['id']}-{w}.png"), str(f)], env=env, check=True)
            fontnames, font_ok, texts, outside, collisions, contacts, ratios = inspect(f, out / 'checks', env)
            layouts[s['id']], misses = layout_card(texts, set(notes_printed(s)))
            cards[s['id']] = {'png': str(f.with_suffix('.png').relative_to(r)), 'font_pass': font_ok, 'native_fonts': sorted(set(fontnames)),
                              'overflow': outside, 'collisions': collisions, 'mark_contacts': contacts, 'layout_misses': misses,
                              'min_text_contrast': round(min(ratios), 2)}
        shared = set_misses(layouts)
        for c in cards.values(): c['layout_misses'] += shared
        ok = all(c['font_pass'] and not (c['overflow'] or c['collisions'] or c['mark_contacts'] or c['layout_misses']) and c['min_text_contrast'] >= 4.5 for c in cards.values())
        subprocess.run([*(['magick', 'montage'] if shutil.which('magick') else ['montage']), *[str(out / 'feed' / f"{s['id']}-312.png") for s in specs], '+repage', '-tile', '3x', '-geometry', '+12+12', '-background', THEMES[theme]['SHEET'], str(out / 'contact-sheet.png')], check=True)
        report['themes'][theme] = {'pass': ok, 'cards': cards}
    (r / 'variants' / 'variants.json').write_text(json.dumps(report, indent=2) + '\n')
    return report

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('package', type=Path); p.add_argument('--version', required=True)
    p.add_argument('--themes', default=','.join(THEMES)); a = p.parse_args()
    rep = run(a.package.resolve(), a.version, a.themes.split(','))
    for t, v in rep['themes'].items():
        print(t, 'PASS' if v['pass'] else 'FAIL', {k: c['min_text_contrast'] for k, c in v['cards'].items()})
        for k, c in v['cards'].items():
            bad = {x: c[x] for x in ['overflow', 'collisions', 'mark_contacts', 'layout_misses'] if c[x]}
            if bad or not c['font_pass']: print('  ', k, bad, c['native_fonts'])
    raise SystemExit(0 if all(v['pass'] for v in rep['themes'].values()) else 1)
