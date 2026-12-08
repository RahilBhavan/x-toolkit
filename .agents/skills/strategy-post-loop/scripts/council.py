"""Outer hill climb: a three-reviewer council scores feed screenshots and fixes the system that makes the posts.

  council.py snapshot PKG LABEL              freeze the sample's copy and cards as LABEL
  council.py review PKG --round N --previous L --current L
  council.py implement PKG --round N         apply agreed fixes; revert any that break checks
  council.py run PKG --rounds 3 [--budget-usd 60]   review -> implement -> re-climb -> apply -> repeat

See references/council-plan.md.
"""
import argparse, hashlib, html, json, os, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
CATS = ['Hook', 'Clarity', 'Concreteness', 'Truth and qualifiers', 'Hierarchy', 'Typography', 'Spacing and density',
        'Colour and contrast', 'Consistency and brand', 'Phone legibility', 'Card adds information', 'Overall']
LENSES = {
    'editor': 'an attention and copy editor who knows the research on hooks, concreteness and clickbait costs',
    'designer': "a visual designer working inside Strategy's identity (Inter, #FA660F, grid), judging hierarchy and phone legibility",
    'practitioner': 'a sceptical BI and data-engineering practitioner who checks that every claim is precise, qualified and useful'}
TARGETS = {'philosophy': SKILL / 'references/philosophy.md', 'spec_guide': 'cards/SPEC-GUIDE.md', 'card_css': 'scripts/build_cards.py'}
FLAGS = ['--strict-mcp-config', '--disable-slash-commands', '--setting-sources', '', '--no-session-persistence', '--output-format', 'json']
FIX = {'type': 'object', 'required': ['priority', 'target', 'post_id', 'change', 'evidence', 'truth'], 'properties': {
    'priority': {'type': 'string', 'enum': ['MUST', 'SHOULD', 'COULD']}, 'target': {'type': 'string', 'enum': [*TARGETS, 'post']},
    'post_id': {'type': 'string'}, 'change': {'type': 'string'}, 'evidence': {'type': 'string'}, 'truth': {'type': 'boolean'}}}
REVIEW_SCHEMA = {'type': 'object', 'required': ['scores', 'candidate_better', 'fixes', 'notes'], 'properties': {
    'scores': {'type': 'object', 'additionalProperties': {'type': 'object', 'additionalProperties': {'type': 'number'}}},
    'candidate_better': {'type': 'array', 'items': {'type': 'string'}}, 'fixes': {'type': 'array', 'items': FIX}, 'notes': {'type': 'string'}}}
MERGED_SCHEMA = {'type': 'object', 'required': ['fixes'], 'properties': {'fixes': {'type': 'array', 'items': {
    **FIX, 'required': [*FIX['required'], 'raised_by'], 'properties': {**FIX['properties'], 'raised_by': {'type': 'array', 'items': {'type': 'string'}}}}}}}
e = html.escape


class Council:
    def __init__(self, pkg, args):
        self.pkg, self.args = pkg, args
        self.dir = pkg / 'council'
        self.dir.mkdir(exist_ok=True)
        self.v3 = pkg.parent / 'strategy-post-redesigns-v3-2026-10-24'
        self.ledger = self.dir / 'ledger.jsonl'

    # ---------- shared ----------
    def posts(self):
        return {p['id']: p for p in json.loads((self.pkg / 'posts.json').read_text())}

    def spent(self):
        total = 0.0
        for f in (self.ledger, self.pkg / 'loop/ledger.jsonl'):
            if f.exists():
                total += sum(json.loads(l).get('cost', 0) for l in f.open())
        return total

    def log(self, entry):
        with self.ledger.open('a') as f:
            f.write(json.dumps({'t': time.strftime('%Y-%m-%dT%H:%M:%S'), **entry}, ensure_ascii=False) + '\n')

    def call(self, model, system, prompt, schema, tools='', dirs=(), mode=None):
        if self.spent() >= self.args.budget_usd:
            raise RuntimeError(f'budget reached: ${self.spent():.2f}')
        cmd = ['claude', '-p', '--model', model, '--tools', tools, *FLAGS, '--system-prompt', system, '--json-schema', json.dumps(schema)]
        if tools:
            cmd += ['--allowedTools', *tools.split(',')]
        for d in dirs:
            cmd += ['--add-dir', str(d)]
        if mode:
            cmd += ['--permission-mode', mode]
        out = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=1800, cwd=tempfile.gettempdir())
        data = json.loads(out.stdout)
        if data.get('is_error') or not data.get('structured_output'):
            raise RuntimeError(f"{model} failed: {str(data.get('result', out.stderr))[:300]}")
        return data['structured_output'], data.get('total_cost_usd', 0)

    def sample(self):
        f = self.dir / 'sample.json'
        if f.exists():
            return json.loads(f.read_text())
        posts = sorted(self.posts().values(), key=lambda p: p['id'])
        rng = random.Random(11)
        want = {'static': 5, 'carousel': 3, 'text': 3, 'demo-brief': 1}
        ids = []
        for fmt, n in want.items():
            pool = [p['id'] for p in posts if p['format'] == fmt]
            ids += rng.sample(pool, min(n, len(pool)))
        remaining = [p['id'] for p in posts if p['id'] not in ids]
        ids += rng.sample(remaining, min(12 - len(ids), len(remaining)))
        f.write_text(json.dumps(ids))
        return ids

    # ---------- snapshot ----------
    def snapshot(self, label):
        out = self.dir / 'snapshots' / label
        shutil.rmtree(out, ignore_errors=True)
        (out / 'cards').mkdir(parents=True)
        posts, items = self.posts(), []
        for i in self.sample():
            p = posts[i]
            if label == 'v1':
                items.append({'id': i, 'text': p.get('copy_before_attention', p['copy']), 'images': []})
                continue
            imgs = []
            for img in p.get('card_images', []):
                src = self.pkg / img
                shutil.copy2(src, out / 'cards' / src.name)
                imgs.append(f'cards/{src.name}')
            items.append({'id': i, 'text': p['copy'], 'images': imgs})
        (out / 'posts.json').write_text(json.dumps(items, indent=1, ensure_ascii=False))
        print(f'snapshot {label}: {len(items)} posts')

    def references(self):
        out = self.dir / 'snapshots' / 'reference'
        if (out / 'posts.json').exists():
            return
        (out / 'cards').mkdir(parents=True, exist_ok=True)
        items = []
        originals = json.loads((self.v3 / 'original-posts.json').read_text())['posts']
        for n, p in enumerate(originals, 1):
            text = re.sub(r'^Strategy@MicroStrategy\w{3} \d+', '', p['text'])
            text = re.sub(r'Show more[\d.KM]*$', '', text).strip()
            src = self.v3 / f'originals/X{n}.webp'
            dst = out / 'cards' / f'X{n}.png'
            subprocess.run(['magick', str(src), str(dst)], check=True)
            items.append({'id': f'X{n}', 'text': text[:270] + ('… Show more' if len(text) > 270 else ''), 'images': [f'cards/X{n}.png']})
        for p in json.loads((self.v3 / 'copy.json').read_text())['posts']:
            shutil.copy2(self.v3 / f"redesigns/{p['id']}.png", out / 'cards' / f"{p['id']}.png")
            items.append({'id': p['id'], 'text': p['root'], 'images': [f"cards/{p['id']}.png"]})
        for extra in sorted((SKILL / 'references/extra').glob('*.json')) if (SKILL / 'references/extra').exists() else []:
            items += json.loads(extra.read_text())  # approved outside references: [{"id","text","images":[abs paths]}]
        (out / 'posts.json').write_text(json.dumps(items, indent=1, ensure_ascii=False))

    # ---------- mockups ----------
    def mockup(self, item, base):
        imgs = [Path(x) if Path(x).is_absolute() else base / x for x in item['images']]
        n = len(imgs)
        grid = {1: '1fr', 2: '1fr 1fr', 3: '1fr 1fr', 4: '1fr 1fr'}.get(n, '1fr')
        media = ''
        if n:
            cells = ''.join(f'<img src="{p.resolve().as_uri()}" style="width:100%;aspect-ratio:1;object-fit:cover;display:block{";grid-row:span 2;height:100%" if n == 3 and k == 0 else ""}">' for k, p in enumerate(imgs))
            media = f'<div style="margin-top:12px;border:1px solid #cfd9de;border-radius:16px;overflow:hidden;display:grid;grid-template-columns:{grid};gap:2px">{cells}</div>'
        text = e(item['text']).replace('\n', '<br>')
        return ('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">'
                '<article style="width:390px;padding:12px 16px 16px;box-sizing:border-box;display:grid;grid-template-columns:40px 1fr;gap:10px;'
                'font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;color:#0f1419;border-bottom:1px solid #eff3f4">'
                '<div style="width:40px;height:40px;border-radius:50%;background:#cfd9de"></div><div style="min-width:0">'
                '<div style="font-size:15px"><b>Strategy</b> <span style="color:#536471">@MicroStrategy</span></div>'
                f'<div style="font-size:15px;line-height:20px;margin-top:2px;overflow-wrap:anywhere">{text}</div>{media}</div></article></body>')

    def render_set(self, label, letter, rnd):
        snap = self.dir / 'snapshots' / label
        out = rnd / 'sets' / letter
        out.mkdir(parents=True, exist_ok=True)
        items = json.loads((snap / 'posts.json').read_text())
        for k, item in enumerate(items):
            (out / f'{k + 1:02}-{item["id"]}.html').write_text(self.mockup(item, snap))
        subprocess.run(['node', str(SKILL / 'scripts/render_feed.mjs'), str(out)], check=True, capture_output=True)
        pngs = sorted(out.glob('*.png'))
        sheets = []
        for k in range(0, len(pngs), 6):
            sheet = rnd / f'set-{letter}-sheet-{k // 6 + 1}.png'
            subprocess.run(['montage', '-label', '%t', '-pointsize', '22', *map(str, pngs[k:k + 6]), '-tile', '3x', '-geometry', '600x+10+10', '-background', '#e6ecf0', str(sheet)], check=True)
            sheets.append(sheet)
        return sheets

    # ---------- review ----------
    def review(self, n, previous, current):
        rnd = self.dir / f'round-{n}'
        shutil.rmtree(rnd, ignore_errors=True)
        rnd.mkdir(parents=True)
        self.references()
        labels = ['v1', previous, current, 'reference']
        letters = ['A', 'B', 'C', 'D']
        random.Random(n * 101).shuffle(letters)
        mapping = dict(zip(letters, labels))  # letter -> label, hidden from reviewers
        (self.dir / f'round-{n}-mapping.json').write_text(json.dumps(mapping))
        cand = next(k for k, v in mapping.items() if v == current)
        sheets = {k: self.render_set(v, k, rnd) for k, v in sorted(mapping.items())}
        # Give truth reviewers actual recorded evidence instead of asking them to infer it from art.
        source_by_id = {s['id']: s for s in json.loads((self.pkg / 'sources.json').read_text())}
        records = [{'id': pid, 'sources': [source_by_id[sid] for sid in post['source_ids']],
                    'release_gates': post.get('release_gates', [])}
                   for pid, post in self.posts().items() if pid in self.sample()]
        (rnd / 'source-evidence.json').write_text(json.dumps(records, indent=2, ensure_ascii=False))
        prior = ''
        if n > 1 and (self.dir / f'round-{n - 1}/fixes.json').exists():
            prior = json.dumps(json.loads((self.dir / f'round-{n - 1}/fixes.json').read_text())['applied'], ensure_ascii=False)[:4000]
        brief = (f'# Council brief, round {n}\n\nYou review draft X posts for Strategy\'s software account (@MicroStrategy): BI, the Mosaic semantic layer and enterprise AI agents. '
                 'Audience: data engineers, BI practitioners, analytics leaders. Each image shows posts as they would appear in the X feed at phone width.\n\n'
                 f'## Sets\n\nFour sets, A to D. **Set {cand} is the candidate under development**; the others are earlier versions or references, in no stated order. '
                 'Each mockup is labelled with its position and post ID (e.g. 03-P092); always give post_id as that ID (P092) for post fixes. Three sets show the same 12 posts; one set shows different posts (score its craft, not its topic). Draft-only posts have no image by design; '
                 'judge whether the text alone does the job. Read source-evidence.json beside this brief before making a factual finding. Recorded evidence is not a live source refresh.\n\n'
                 + ''.join(f'- Set {k}: ' + ', '.join(str(s) for s in v) + '\n' for k, v in sheets.items())
                 + '\nOpen every sheet with the Read tool. Individual mockups are in ' + str(rnd / 'sets') + '/<letter>/ if you need detail.\n\n'
                 '## Categories (score 1 to 10; 10 = best-in-class B2B software post, 5 = acceptable, 1 = harmful)\n\n'
                 + ''.join(f'- {c}\n' for c in CATS)
                 + '\nA truth problem (claim stronger than the recorded source, missing qualifier, invented UI or number) caps that set\'s Truth and Overall at 5.\n\n'
                 '## Design philosophy the posts follow\n\n' + (SKILL / 'references/philosophy.md').read_text()
                 + ('\n\n## Fixes applied last round\n\n' + prior if prior else '')
                 + f'\n\n## Output\n\n1. `scores`: for every set A to D, every category. 2. `candidate_better`: what Set {cand} does better than the others. '
                 f'3. `fixes` for Set {cand}, prioritised MUST / SHOULD / COULD. Each fix names its target: `philosophy` (a rule in the philosophy), `spec_guide` (card '
                 'layout and content rules), `card_css` (exact CSS values in the card renderer: sizes in px at 1080 canvas, weights, colours, spacing) or `post` '
                 '(one post, with post_id). Give the exact change and the evidence you saw. Prefer system fixes that improve many posts over single-post edits. '
                 'Set truth=true only for a conflict with the supplied recorded evidence or a visibly missing qualifier. Mark unverified naming or features as a question, not a confirmed truth failure. 4. `notes`: anything that limits your scores.\n')
        (rnd / 'BRIEF.md').write_text(brief)
        reviews = {}
        for lens, who in LENSES.items():
            system = f'You are {who}, acting as one member of a three-person review council. Work read-only. Be specific and demanding; cite what you saw.'
            prompt = f'Read the brief at {rnd / "BRIEF.md"} and follow it exactly. Open every sheet listed there with Read (they are PNG images).'
            out, cost = self.call(self.args.reviewer, system, prompt, REVIEW_SCHEMA, tools='Read', dirs=[rnd])
            self.log({'step': 'review', 'round': n, 'lens': lens, 'cost': cost})
            reviews[lens] = out
            (rnd / f'review-{lens}.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
        self.synthesize(n, rnd, mapping, reviews)

    def synthesize(self, n, rnd, mapping, reviews):
        table = {}
        for letter, label in mapping.items():
            table[label] = {c: round(sum(r['scores'].get(letter, r['scores'].get(f'Set {letter}', {})).get(c, 0) for r in reviews.values()) / len(reviews), 1) for c in CATS}
        allfix = [{**f, 'lens': lens} for lens, r in reviews.items() for f in r['fixes']]
        merged, cost = self.call(self.args.synthesizer, 'You merge review findings. Return only JSON.',
                                 'Merge these fixes from three reviewers into distinct fixes. Combine duplicates (same target and same intent), list every lens that '
                                 'raised it in raised_by, keep the most exact change wording and the strongest priority, and keep truth=true if any duplicate had it. '
                                 'Drop nothing that is distinct.\n\n' + json.dumps(allfix, ensure_ascii=False, indent=1), MERGED_SCHEMA)
        self.log({'step': 'synthesize', 'round': n, 'cost': cost})
        fixes = merged['fixes']
        for f in fixes:
            f['final'] = 'MUST' if f['truth'] or len(set(f['raised_by'])) >= 2 else f['priority'] if f['priority'] != 'MUST' else 'SHOULD'
        result = {'round': n, 'mapping': mapping, 'scores': table, 'fixes': fixes, 'applied': [], 'reverted': [],
                  'candidate_better': [b for r in reviews.values() for b in r['candidate_better']], 'notes': {k: r['notes'] for k, r in reviews.items()}}
        (rnd / 'fixes.json').write_text(json.dumps(result, indent=1, ensure_ascii=False))
        self.report(n)

    def report(self, n):
        rnd = self.dir / f'round-{n}'
        r = json.loads((rnd / 'fixes.json').read_text())
        labels = list(r['scores'])
        order = ['v1'] + [l for l in labels if l not in ('v1', 'reference')] + ['reference']
        names = {'v1': 'Draft v1', 'reference': 'Strategy refs'}
        head = ''.join(f'<th>{e(names.get(l, l))}</th>' for l in order)
        rows = ''.join('<tr><td>' + e(c) + '</td>' + ''.join(f'<td>{r["scores"][l][c]:.1f}</td>' for l in order) + '</tr>' for c in CATS)
        fx = ''.join(f'<li><b>{e(f["final"])}</b> · {e(f["target"])}{" " + e(f["post_id"]) if f["post_id"] else ""} · {e(f["change"])}'
                     f'<br><small>{e(f["evidence"])} (raised by {e(", ".join(f["raised_by"]))})</small></li>' for f in sorted(r['fixes'], key=lambda f: ['MUST', 'SHOULD', 'COULD'].index(f['final'])))
        status = ''.join(f'<li>{e(a)}</li>' for a in r['applied']) or '<li>Not implemented yet.</li>'
        rev = ''.join(f'<li>{e(a)}</li>' for a in r['reverted'])
        better = ''.join(f'<li>{e(b)}</li>' for b in r['candidate_better'][:9])
        css = ('body{margin:0;background:#F4F4F1;color:#111;font-family:Inter,Arial,sans-serif}main{max-width:1000px;margin:auto;padding:28px}h1{font-weight:500}'
               'table{border-collapse:collapse;width:100%;background:#fff}td,th{padding:9px 14px;border-bottom:1px solid #e5e5e0;text-align:right}td:first-child,th:first-child{text-align:left}'
               'tr:last-child td{font-weight:600}th{font-weight:600}li{margin:8px 0;line-height:1.45}small{color:#555}.k{color:#FA660F}')
        page = (f'<!doctype html><meta charset="utf-8"><title>Council round {n}</title><style>{css}</style><main><p class="k">Strategy post council · round {n}</p>'
                f'<h1>Scores from three reviewers, 1 to 10</h1><table><tr><th>Category</th>{head}</tr>{rows}</table>'
                '<p><small>Model reviewers scoring phone-width feed mockups of a fixed 12-post sample; references are five real @MicroStrategy posts (19–22 Oct) and five reviewed redesigns. '
                'Scores are reviewer preference, not predicted reach. Sets were shown blind as A to D.</small></p>'
                f'<h2>What the current version does better</h2><ul>{better}</ul><h2>Prioritised fixes</h2><ul>{fx}</ul><h2>Applied</h2><ul>{status}</ul>'
                + (f'<h2>Reverted</h2><ul>{rev}</ul>' if rev else '') + '</main>')
        (rnd / 'REPORT.html').write_text(page)
        print(f'round {n} report: {rnd / "REPORT.html"}')

    # ---------- implement ----------
    def checks(self):
        res = {}
        for name, cmd in [('cards', ['python3', 'scripts/build_cards.py']), ('render', ['node', 'scripts/render_cards.mjs'])]:
            p = subprocess.run(cmd, cwd=self.pkg, capture_output=True, text=True)
            res[name] = (p.returncode, (p.stdout + p.stderr)[-3000:])
        return res

    def implement(self, n):
        rnd = self.dir / f'round-{n}'
        r = json.loads((rnd / 'fixes.json').read_text())
        files = {k: (v if isinstance(v, Path) else self.pkg / v) for k, v in TARGETS.items()}
        backup = rnd / 'backup'
        backup.mkdir(exist_ok=True)
        for k, f in files.items():
            shutil.copy2(f, backup / f.name)
        watch = {p: p.read_bytes() for p in list(self.pkg.rglob('*.py')) + list(self.pkg.rglob('*.mjs')) + list(self.pkg.rglob('*.md')) if 'council' not in p.parts}
        system_fixes = [f for f in r['fixes'] if f['target'] in TARGETS and f['final'] in ('MUST', 'SHOULD')]
        post_fixes = [f for f in r['fixes'] if f['target'] == 'post' and f['final'] in ('MUST', 'SHOULD') and f['post_id']]
        if system_fixes:
            prompt = ('Apply these review fixes by editing ONLY these files: ' + ', '.join(str(f) for f in files.values()) + '. '
                      'Make each change exactly and minimally; keep each file\'s style. In build_cards.py change only CSS values, the LIMITS table or layout markup, '
                      'never the lint rules that protect truth (qualifiers, slide counts). In philosophy.md keep the truth veto. If a fix conflicts with the truth rules '
                      'or would require inventing facts, skip it and say why. Return what you applied and skipped.\n\n' + json.dumps(system_fixes, ensure_ascii=False, indent=1))
            out, cost = self.call(self.args.implementer, 'You are a careful implementer. Edit files with the Edit tool.', prompt,
                                  {'type': 'object', 'required': ['applied', 'skipped'], 'properties': {'applied': {'type': 'array', 'items': {'type': 'string'}},
                                                                                                         'skipped': {'type': 'array', 'items': {'type': 'string'}}}},
                                  tools='Read,Edit', dirs=[SKILL / 'references', self.pkg / 'cards', self.pkg / 'scripts'], mode='acceptEdits')
            self.log({'step': 'implement', 'round': n, 'cost': cost})
            # Revert edits outside the allowed files.
            for p, h in watch.items():
                if p not in files.values() and (not p.exists() or p.read_bytes() != h):
                    p.write_bytes(h)
                    r['reverted'].append(f'restored out-of-scope edit to {p.name}')
            res = self.checks()
            if res['render'][0] != 0 or res['cards'][0] not in (0, 1):
                shutil.copy2(backup / files['card_css'].name, files['card_css'])
                r['reverted'].append('card_css changes reverted: render check failed: ' + res['render'][1][-400:])
                res = self.checks()
            r['applied'] += out['applied']
            r['reverted'] += [f'skipped: {s}' for s in out['skipped']]
            lint_fail = re.findall(r'^(P\d{3}) ', res['cards'][1], re.M)
        else:
            lint_fail = []
        # Hand post-level fixes and new lint failures to the inner loop.
        state_f = self.pkg / 'loop/state.json'
        state = json.loads(state_f.read_text())
        system_changed = any(hashlib.sha256((backup / f.name).read_bytes()).hexdigest() != hashlib.sha256(f.read_bytes()).hexdigest() for f in files.values())
        reopen = set(lint_fail) | {f['post_id'] for f in post_fixes if f['post_id'] in state}
        if system_changed:
            reopen |= set(state)
        flags = self.pkg / 'loop/open-truth-flags.json'
        if flags.exists():  # truth problems the inner judge found in versions still in place
            reopen |= set(json.loads(flags.read_text()))
            flags.rename(flags.with_suffix('.handled.json'))
        notes = {}
        for f in post_fixes:
            notes.setdefault(f['post_id'], []).append(f['change'])
        for pid in reopen:
            s = state[pid]
            s.update(closed=False, losses=0, rounds=0)
            if pid in notes:
                s['critique'] = 'Council: ' + ' '.join(notes[pid])[:600]
            elif s.get('critique', '').startswith('Truth:'):
                pass
            elif pid in lint_fail:
                s['critique'] = 'Council: the card no longer meets the updated card guide limits; rewrite it to fit.'
        state_f.write_text(json.dumps(state, indent=1, ensure_ascii=False))
        r['reopened'] = sorted(reopen)
        (rnd / 'fixes.json').write_text(json.dumps(r, indent=1, ensure_ascii=False))
        self.report(n)
        print(f'implemented round {n}: {len(r["applied"])} applied, {len(r["reverted"])} reverted/skipped, {len(reopen)} posts reopened')
        return reopen

    # ---------- orchestrate ----------
    def run(self):
        loop = SKILL / 'scripts/loop.py'
        if not (self.dir / 'snapshots/v1/posts.json').exists():
            self.snapshot('v1')
        history = []
        start = self.args.start
        prev = self.args.previous
        cur = self.args.current
        for n in range(start, start + self.args.rounds):
            self.review(n, prev, cur)
            r = json.loads((self.dir / f'round-{n}/fixes.json').read_text())
            history.append(r['scores'][cur]['Overall'])
            ref = r['scores']['reference']['Overall']
            print(f'round {n}: current overall {history[-1]}, reference {ref}, spent ${self.spent():.2f}')
            musts = [f for f in r['fixes'] if f['final'] == 'MUST']
            if not musts:
                print('no MUST fixes: stopping')
                break
            if len(history) >= 3 and history[-1] - history[-2] < 0.2 and history[-2] - history[-3] < 0.2:
                print('plateau: stopping')
                break
            reopen = self.implement(n)
            if reopen:
                subprocess.run([sys.executable, str(loop), str(self.pkg), '--rounds', '1', '--patience', '1', '--budget-usd', str(self.args.budget_usd)], check=True)
            subprocess.run([sys.executable, str(loop), str(self.pkg), '--apply'], check=True)
            prev, cur = cur, f'r{n}'
            self.snapshot(cur)
        else:
            self.review(start + self.args.rounds, prev, cur)
        print(f'council done, spent ${self.spent():.2f}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['snapshot', 'review', 'implement', 'run'])
    ap.add_argument('package', type=Path)
    ap.add_argument('label', nargs='?')
    ap.add_argument('--round', type=int, default=1)
    ap.add_argument('--previous')
    ap.add_argument('--current')
    ap.add_argument('--start', type=int, default=1)
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--budget-usd', type=float, default=60)
    ap.add_argument('--reviewer', default='opus')
    ap.add_argument('--synthesizer', default='sonnet')
    ap.add_argument('--implementer', default='sonnet')
    a = ap.parse_args()
    c = Council(a.package.resolve(), a)
    if a.cmd == 'snapshot':
        c.snapshot(a.label)
    elif a.cmd == 'review':
        c.review(a.round, a.previous, a.current)
    elif a.cmd == 'implement':
        c.implement(a.round)
    else:
        c.run()
