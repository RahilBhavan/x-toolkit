#!/usr/bin/env python3
"""Check the solid-color Rahil card palette. No browser or CVD simulation claim."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def luminance(color):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', color):
        raise ValueError('expected a six-digit hex color')
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb]
    return sum(c * w for c, w in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def check(tokens, paths):
    colors = {k: v['$value'].upper() for k, v in tokens['color'].items()}
    roles = [('ink', 'canvas'), ('figure-ink', 'figure-surface'),
             ('figure-secondary', 'figure-surface'), ('figure-ink', 'accent')]
    pairs = [{'foreground': a, 'background': b, 'ratio': contrast(colors[a], colors[b])}
             for a, b in roles]
    errors = [f"{p['foreground']} on {p['background']} below 4.5:1"
              for p in pairs if p['ratio'] < 4.5]
    # Figure cards draw marks in the chart tokens; non-text marks need 3:1 on the figure surface.
    marks = {k: v['$value'].upper() for k, v in tokens.get('chart', {}).items()}
    errors += [f'chart-{k} mark below 3:1 on figure-surface' for k in ('series-1', 'series-2', 'series-3')
               if k in marks and contrast(marks[k], colors['figure-surface']) < 3]
    cards = []
    if not paths:
        errors.append('no cards supplied')
    for path in paths:
        data = path.read_bytes()
        doc = data.decode('utf-8')
        # Check CSS only, so hex-like text or binary font data cannot become a fake color.
        styles = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', doc, re.S | re.I))
        found = {c.upper() for c in re.findall(r'#[0-9a-fA-F]{6}\b', styles)}
        unknown = sorted(found - set(colors.values()) - set(marks.values()))
        if not styles or not found:
            errors.append(f'{path}: missing literal solid-color styles')
        if unknown:
            errors.append(f'{path}: colors outside tokens: {unknown}')
        if re.search(r'(gradient\(|\bopacity\s*:|rgba?\(|hsla?\()', styles, re.I):
            errors.append(f'{path}: unsupported color composition; inspect separately')
        if re.search(r'#[0-9a-fA-F]{3}(?:[^0-9a-fA-F]|$)', styles):
            errors.append(f'{path}: shorthand hex unsupported')
        cards.append({'path': str(path), 'sha256': hashlib.sha256(data).hexdigest(),
                      'colors': sorted(found)})
    return {'scope': 'solid-color Rahil role matrix; not full CSS/CVD audit',
            'pairs': pairs, 'cards': cards, 'errors': errors, 'passed': not errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tokens', type=Path, required=True)
    parser.add_argument('cards', nargs='+', type=Path)
    args = parser.parse_args()
    try:
        report = check(json.loads(args.tokens.read_text()), args.cards)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
