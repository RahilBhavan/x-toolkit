# design-owner: client:Strategy because this previews its treasury-account infographic drafts in an X timeline mock.
#!/usr/bin/env python3
"""See cards the way a person meets them on X: inside a phone timeline, after X's JPEG recompression, and under
common perception stresses. Preview only; it never posts or contacts X.

Usage: feed_mock.py PACKAGE --version vN --out DIR [--cards C01:whiteout,H01:blackout,R01:orangeout]
Writes, per X display mode (light, dim, lights-out), a 390-pt phone timeline rendered at 3x, plus a stress sheet
per card and theme: X-like JPEG (q85, 4:2:0), squint blur, grayscale, protanopia, deuteranopia and a dim screen.
X's UI is approximated (Inter instead of Chirp, placeholder avatar); colours follow X's published display modes.
"""
import argparse, base64, json, shutil, subprocess, tempfile, html
MAGICK = ['magick'] if shutil.which('magick') else ['convert']  # ImageMagick 7, else 6
from pathlib import Path

MODES = {'light': {'bg': '#FFFFFF', 'text': '#0F1419', 'muted': '#536471', 'rule': '#EFF3F4'},
         'dim': {'bg': '#15202B', 'text': '#F7F9F9', 'muted': '#8B98A5', 'rule': '#38444D'},
         'lights-out': {'bg': '#000000', 'text': '#E7E9EA', 'muted': '#71767B', 'rule': '#2F3336'}}
W, PAD, AV, IMG = 390, 16, 40, 306  # phone width (pt), padding, avatar, image width (pt) in X's single-image layout
# Linear-RGB colour-vision-deficiency matrices (Viénot, Brettel & Mollon 1999, full dichromacy).
CVD = {'protanopia': '0.1124 0.8876 0 0.1124 0.8876 0 0.0040 -0.0040 1',
       'deuteranopia': '0.2927 0.7073 0 0.2927 0.7073 0 -0.0223 0.0223 1'}

def jpeg_like_x(png, out):
    """X recompresses uploads as JPEG; chroma subsampling softens orange edges and thin coloured lines."""
    subprocess.run([*MAGICK, str(png), '-sampling-factor', '4:2:0', '-quality', '85', str(out)], check=True)

def wrap(text, n=40):
    words, lines, cur = text.split(), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > n: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return lines + ([cur] if cur else [])

def timeline(mode, posts, out):
    m = MODES[mode]; y = 8; body = ''
    for kind, text, img in posts:
        lines = wrap(text)[:3]
        body += f'<circle cx="{PAD + AV / 2}" cy="{y + AV / 2 + 4}" r="{AV / 2}" fill="{"#FA660F" if kind == "card" else "#8B98A5"}"/>'
        x = PAD + AV + 12
        body += f'<text x="{x}" y="{y + 18}" font-size="15" font-weight="700" fill="{m["text"]}">{"Strategy" if kind == "card" else "Another account"}</text>'
        body += f'<text x="{x + (68 if kind == "card" else 128)}" y="{y + 18}" font-size="15" fill="{m["muted"]}">{"@Strategy · 2h" if kind == "card" else "@someone · 3h"}</text>'
        ty = y + 40
        for ln in lines:
            body += f'<text x="{x}" y="{ty}" font-size="15" fill="{m["text"]}">{html.escape(ln)}</text>'; ty += 20
        if img:
            data = base64.b64encode(Path(img).read_bytes()).decode()
            cid = f'c{abs(hash((img, y)))}'
            body += f'<clipPath id="{cid}"><rect x="{x}" y="{ty}" width="{IMG}" height="{IMG}" rx="16"/></clipPath>'
            body += f'<image x="{x}" y="{ty}" width="{IMG}" height="{IMG}" clip-path="url(#{cid})" href="data:image/jpeg;base64,{data}"/>'
            body += f'<rect x="{x}" y="{ty}" width="{IMG}" height="{IMG}" rx="16" fill="none" stroke="{m["rule"]}" stroke-width="1"/>'
            ty += IMG + 8
        ty += 26
        body += f'<line x1="0" y1="{ty}" x2="{W}" y2="{ty}" stroke="{m["rule"]}" stroke-width="1"/>'
        y = ty + 12
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}">'
           f'<!-- design-owner: client:Strategy because this is a preview mock of its treasury cards in an X timeline. -->'
           f'<rect width="{W}" height="{y}" fill="{m["bg"]}"/><g font-family="Inter">{body}</g></svg>')
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / 'mock.svg'; f.write_text(svg)
        subprocess.run(['rsvg-convert', '-w', str(W * 3), '-o', str(out), str(f)], check=True)

def stress(png, out):
    """One row: as posted (X JPEG) | squint | grayscale | protanopia | deuteranopia | dim screen, each at feed size."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); j = t / 'x.jpg'; jpeg_like_x(png, j); s = str(IMG * 2)
        tiles = []
        def tile(name, *ops):
            p = t / f'{name}.png'; subprocess.run([*MAGICK, str(j), '-resize', s, *ops, str(p)], check=True); tiles.append(p)
        tile('posted')
        tile('squint', '-blur', '0x6')
        tile('gray', '-colorspace', 'Gray')
        for name, mat in CVD.items():
            tile(name, '-colorspace', 'RGB', '-color-matrix', mat, '-colorspace', 'sRGB')
        tile('dim', '-modulate', '55', '-level', '8%,100%')
        subprocess.run([*MAGICK, *map(str, tiles), '-bordercolor', '#888888', '-border', '2', '+append', str(out)], check=True)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('package', type=Path); a.add_argument('--version', required=True); a.add_argument('--out', type=Path, required=True)
    a.add_argument('--cards', default='C01:whiteout,H01:blackout,R01:orangeout'); a = a.parse_args()
    r = a.package.resolve() / 'rounds' / a.version; a.out.mkdir(parents=True, exist_ok=True)
    posts = {p['id']: p for p in json.loads((r / 'posts.json').read_text())}
    picks = [c.split(':') for c in a.cards.split(',')]
    with tempfile.TemporaryDirectory() as t:
        feed = []
        for cid, theme in picks:
            png = r / 'variants' / theme / 'charts' / f'{cid}.png'; j = Path(t) / f'{cid}-{theme}.jpg'; jpeg_like_x(png, j)
            feed += [('other', 'Markets open in an hour. Here is what we are watching today across rates, credit and crypto.', None),
                     ('card', posts[cid]['copy'][0].split('\n')[0], j)]
        for mode in MODES: timeline(mode, feed[1:], a.out / f'timeline-{mode}.png')
    for cid, theme in picks:
        for th in ['whiteout', 'blackout', 'orangeout']:
            stress(r / 'variants' / th / 'charts' / f'{cid}.png', a.out / f'stress-{cid}-{th}.png')
    print('wrote', sorted(p.name for p in a.out.iterdir()))
