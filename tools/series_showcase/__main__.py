"""Series showcase cards.

  new SERIES EPISODE_ID --reservation HQ_ID --dir DIR   scaffold a real episode tied to an HQ reservation
  choose EPISODE.json...                                 show the chosen form, alternatives and copy problems
  render EPISODE.json... [--out DIR]                     render card, feed preview, alt, post and manifest
  ready EPISODE.json [--renders DIR]                     checklist: is this ready to hand to Rahil?
"""
import argparse
import json
import sys
from pathlib import Path

from .render import load_episode, plan, render


def main(argv=None):
    ap = argparse.ArgumentParser(prog='series_showcase', description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='command', required=True)
    n = sub.add_parser('new')
    n.add_argument('series')
    n.add_argument('episode_id')
    n.add_argument('--reservation', required=True, help='HQ episode_id from episode-reservations.json')
    n.add_argument('--dir', required=True, help='folder for the episode (usually <series project>/showcase)')
    for name in ('choose', 'render'):
        c = sub.add_parser(name)
        c.add_argument('episodes', nargs='+')
        c.add_argument('--theme', help='colour theme (default: design/series.json default_theme)')
        c.add_argument('--variant', help='layout variant (default: the series hill-climb winner)')
        if name == 'render':
            c.add_argument('--out', help='output root (default: renders/ beside the episode)')
    r = sub.add_parser('ready')
    r.add_argument('episode')
    r.add_argument('--renders', help="folder holding this episode's renders (default: renders/ beside it)")
    a = ap.parse_args(argv)
    try:
        if a.command == 'new':
            from .ready import new
            print(new(a.series, a.episode_id, a.reservation, a.dir))
            return 0
        if a.command == 'ready':
            from .ready import ready
            ok, items = ready(a.episode, a.renders)
            for i in items:
                print(('PASS ' if i['passed'] else 'FAIL ') + i['check'] + ('' if i['passed'] or not i['detail'] else f"  -> {i['detail']}"))
            print("READY for Rahil's approval (not published)" if ok else 'NOT READY')
            return 0 if ok else 1
    except (ValueError, KeyError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    code = 0
    for path in a.episodes:
        try:
            if a.command == 'choose':
                ep = load_episode(path)
                _, decision, problems = plan(ep, a.theme, a.variant)
                print(json.dumps({'episode': path, 'chosen': decision['chosen'],
                                  'alternatives': [(c['form'], c['score']) for c in decision['alternatives']],
                                  'rejected': decision['rejected'], 'copy_problems': problems}, indent=2))
                code |= bool(problems)
            else:
                out = None
                if a.out:
                    ep = load_episode(path)
                    base = Path(a.out).resolve()
                    out = (base / f"{ep['series']}-{ep['episode_id']}").resolve()
                    if not out.is_relative_to(base):
                        raise ValueError('output folder escapes --out')
                result = render(path, out, a.theme, a.variant)
                print(json.dumps(result))
                code |= not result['passed']
        except (ValueError, KeyError) as exc:
            print(f'ERROR {path}: {exc}', file=sys.stderr)
            code = 1
    return code


if __name__ == '__main__':
    raise SystemExit(main())
