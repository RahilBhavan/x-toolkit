"""Place a card in a mock X phone feed (dark mode, 390 px wide) between plain filler posts.
usage: feedmock.py card.png out.png [--light]
Filler posts are grey text bars and one generic chart-like screenshot, so the card is judged against a busy column."""
import subprocess, sys
card, out = sys.argv[1], sys.argv[2]; light = '--light' in sys.argv
bg, fg, mute, line = ('#ffffff', '#0f1419', '#d7dbdf', '#eff3f4') if light else ('#000000', '#e7e9ea', '#2f3336', '#2f3336')
W, H = 390, 1500
cmd = ['magick', '-size', f'{W}x{H}', f'xc:{bg}']
def post(y, h_text, img=None, img_h=0):
    c = ['-fill', mute, '-draw', f'circle 34,{y+30} 34,{y+12}', '-draw', f'roundrectangle 64,{y+14} 170,{y+26} 4,4',
         '-draw', f'roundrectangle 176,{y+14} 240,{y+26} 4,4']
    ty = y + 40
    for k in range(h_text):
        c += ['-draw', f'roundrectangle 64,{ty} {370 - (k == h_text - 1) * 90},{ty+11} 4,4']; ty += 20
    return c, ty
y = 8; parts = []
c, y = post(y, 3); parts += c; y += 10
parts += ['-fill', '#1d2a33' if not light else '#e8eef2', '-draw', f'roundrectangle 64,{y} 374,{y+170} 14,14',
          '-fill', '#3b5566', '-draw', f'polyline 80,{y+140} 140,{y+110} 200,{y+120} 260,{y+60} 350,{y+40}']; y += 190
parts += ['-fill', line, '-draw', f'rectangle 0,{y} {W},{y+1}']; y += 12
c, y = post(y, 2); parts += c; y += 10
card_y = y
cmd += parts
cmd += ['(', card, '-resize', '310x', ')', '-geometry', f'+64+{card_y}', '-composite']
ch = int(310 * 1500 / 1200); y = card_y + ch + 14
cmd += ['-fill', mute, '-draw', f'roundrectangle 64,{y} 110,{y+10} 4,4', '-draw', f'roundrectangle 150,{y} 196,{y+10} 4,4',
        '-draw', f'roundrectangle 236,{y} 282,{y+10} 4,4']; y += 26
cmd += ['-fill', line, '-draw', f'rectangle 0,{y} {W},{y+1}']; y += 12
for _ in range(2):
    c, y = post(y, 4); cmd += c; y += 16; cmd += ['-fill', line, '-draw', f'rectangle 0,{y} {W},{y+1}']; y += 12
cmd += ['-crop', f'{W}x{min(H, y)}+0+0', out]
subprocess.run(cmd, check=True)
