"""Minimal design module (interface example, not a design).

design-owner: X desk lane cards, Rahil's Nov 25, 2026 override of Proofline for these cards.
"""

def design(s, ctx):
    e, f = ctx['esc'], ctx['fonts']
    css = f"""@font-face{{font-family:Gloock;src:url('file://{f}/Gloock-Regular.ttf')}}
.card{{background:#eee;padding:80px}} h1{{font:400 90px/1 Gloock}} .src{{position:absolute;left:80px;bottom:60px;font:34px serif}}"""
    rows = ''.join(f'<p style="font:40px serif;margin-top:20px">{e(r["label"])}: {e(r["display"])}</p>' for r in s.get('rows', []))
    return {'css': css, 'html': f'<h1>{e(s["headline"])}</h1>{rows}<p class="src">{e(s["source"])}</p>', 'lines': 3}
