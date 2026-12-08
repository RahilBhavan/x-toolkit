"""Hill-climb Strategy posts against the design philosophy.

Each round: a challenger model proposes one variant per open post, aimed at its weakest principle.
Deterministic gates (text constraints, card limits, render fit) reject broken variants. A blind judge
compares incumbent and challenger in both A/B orders; the challenger wins only if it wins both orders
and passes the truth veto. A post closes after `--patience` straight losses or `--rounds` rounds.

Usage: loop.py PACKAGE_DIR [--rounds 3] [--patience 2] [--batch 8] [--budget-usd 40] [--ids P001 ...]
       loop.py PACKAGE_DIR --apply      # write winners into the package and rebuild it
"""
import argparse, concurrent.futures as cf, importlib.util, json, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
PRINCIPLES = ['F', 'C', 'P', 'G', 'S', 'R', 'B', 'V']
FLAGS = ['--tools', '', '--strict-mcp-config', '--disable-slash-commands', '--setting-sources', '',
         '--no-session-persistence', '--output-format', 'json']
SPEC = {'type': ['object', 'null']}
CHALLENGER_SCHEMA = {'type': 'object', 'required': ['variants'], 'properties': {'variants': {'type': 'array', 'items': {
    'type': 'object', 'required': ['id', 'copy', 'visual_headline', 'card', 'target', 'rationale'], 'properties': {
        'id': {'type': 'string'}, 'copy': {'type': 'string'}, 'visual_headline': {'type': 'string'}, 'card': SPEC,
        'target': {'type': 'string', 'enum': PRINCIPLES}, 'rationale': {'type': 'string'}}}}}}
SCORES = {'type': 'object', 'required': PRINCIPLES, 'properties': {p: {'type': 'integer', 'minimum': 1, 'maximum': 5} for p in PRINCIPLES}}
JUDGE_SCHEMA = {'type': 'object', 'required': ['results'], 'properties': {'results': {'type': 'array', 'items': {
    'type': 'object', 'required': ['id', 'a_scores', 'b_scores', 'a_truth_ok', 'b_truth_ok', 'truth_notes', 'winner', 'reason'],
    'properties': {'id': {'type': 'string'}, 'a_scores': SCORES, 'b_scores': SCORES, 'a_truth_ok': {'type': 'boolean'},
                   'b_truth_ok': {'type': 'boolean'}, 'truth_notes': {'type': 'string'},
                   'winner': {'type': 'string', 'enum': ['A', 'B', 'tie']}, 'reason': {'type': 'string'}}}}}}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Loop:
    def __init__(self, pkg, args):
        self.pkg, self.args = pkg, args
        self.dir = pkg / 'loop'
        self.dir.mkdir(exist_ok=True)
        self.text_gate = load(pkg / 'scripts/check_attention.py', 'check_attention')
        self.cards = load(pkg / 'scripts/build_cards.py', 'build_cards')
        self.philosophy = (SKILL / 'references/philosophy.md').read_text()
        self.guide = (pkg / 'cards/SPEC-GUIDE.md').read_text()
        posts = json.loads((pkg / 'posts.json').read_text())
        sources = {s['id']: s for s in json.loads((pkg / 'sources.json').read_text())}
        specs = {s['id']: s for f in sorted((pkg / 'cards/specs').glob('*.json')) for s in json.loads(f.read_text())}
        self.context = {p['id']: {
            'format': p['format'], 'claim_type': p['claim_type'], 'release_gates': p['release_gates'],
            'original_copy': p.get('copy_before_attention', p['copy']), 'visual_brief': p['visual_brief'],
            'sources': [{k: sources[i][k] for k in ('title', 'supported_facts', 'limits')} for i in p['source_ids']]}
            for p in posts}
        state_file = self.dir / 'state.json'
        self.state = json.loads(state_file.read_text()) if state_file.exists() else {p['id']: {
            'copy': p['copy'], 'visual_headline': p['visual_headline'], 'card': specs.get(p['id']),
            'losses': 0, 'rounds': 0, 'closed': False, 'critique': '', 'scores': None, 'wins': 0} for p in posts}
        self.spent = sum(json.loads(l).get('cost', 0) for l in (self.dir / 'ledger.jsonl').open()) if (self.dir / 'ledger.jsonl').exists() else 0.0

    def save(self):
        (self.dir / 'state.json').write_text(json.dumps(self.state, indent=1, ensure_ascii=False))

    def log(self, entry):
        with (self.dir / 'ledger.jsonl').open('a') as f:
            f.write(json.dumps({'t': time.strftime('%Y-%m-%dT%H:%M:%S'), **entry}, ensure_ascii=False) + '\n')

    def call(self, model, system, prompt, schema):
        if self.spent >= self.args.budget_usd:
            raise RuntimeError(f'budget reached: ${self.spent:.2f}')
        out = subprocess.run(['claude', '-p', '--model', model, *FLAGS, '--system-prompt', system,
                              '--json-schema', json.dumps(schema)], input=prompt, capture_output=True, text=True,
                             timeout=900, cwd=tempfile.gettempdir())
        data = json.loads(out.stdout)
        self.spent += data.get('total_cost_usd', 0)
        if data.get('is_error') or not data.get('structured_output'):
            raise RuntimeError(f"{model} failed: {data.get('result', out.stderr)[:300]}")
        return data['structured_output'], data.get('total_cost_usd', 0)

    def version(self, pid, v):
        return {'copy': v['copy'], 'visual_headline': v['visual_headline'], 'card': v['card']}

    def challenge(self, ids):
        posts = [{'id': i, **self.context[i], 'current': self.version(i, self.state[i]),
                  'judge_scores': self.state[i]['scores'], 'last_critique': self.state[i]['critique']} for i in ids]
        system = 'You improve draft X posts for Strategy\'s software account (@MicroStrategy) against a fixed design philosophy. Truth outranks attention. Return only the JSON requested.'
        prompt = (f'# Design philosophy\n{self.philosophy}\n\n# Card spec guide\n{self.guide}\n\n'
                  '# Task\nFor each post write ONE challenger version that beats `current` on the philosophy. Aim at its weakest principle '
                  '(see judge_scores and last_critique) and name it in `target`. Constraints: facts only from sources and original_copy; '
                  'keep every qualifier and product name in the current copy; no more words than original_copy; at most 260 characters; '
                  'keep the question status (a "?" in copy or visual headline stays, none added); no hashtags, @mentions, URLs, em dashes or emoji. '
                  '`card` must be a full spec per the guide for static/carousel posts (keep its format: 1 slide for static, 2-4 for carousel) '
                  'and null for text or demo-brief posts. The visual headline should match the card title. If `current` already scores 5 '
                  'everywhere, make the smallest change that could still help.\n\n# Posts\n' + json.dumps(posts, ensure_ascii=False, indent=1))
        out, cost = self.call(self.args.challenger, system, prompt, CHALLENGER_SCHEMA)
        self.log({'step': 'challenge', 'ids': ids, 'cost': cost})
        return {v['id']: v for v in out['variants'] if v['id'] in ids}

    def gate(self, pid, v):
        others = {i: s['copy'] for i, s in self.state.items()}
        problems = self.text_gate.problems({'id': pid, 'copy': v['copy'], 'visual_headline': v['visual_headline']}, others)
        problems = [p for p in problems if p != 'unchanged']
        fmt = self.context[pid]['format']
        if fmt in ('static', 'carousel'):
            card = v.get('card')
            if not card:
                return problems + ['missing card']
            card['id'] = pid
            n = len(card.get('slides', []))
            if (fmt == 'static' and n != 1) or (fmt == 'carousel' and not 2 <= n <= 4):
                problems.append(f'{fmt} needs {"1" if fmt == "static" else "2-4"} slides, got {n}')
            try:
                problems += self.cards.lint(card)
            except (KeyError, TypeError) as e:
                problems.append(f'malformed card: {e}')
        elif v.get('card'):
            v['card'] = None
        return problems

    def render_fit(self, variants):
        """Render challenger cards in a scratch folder; return {id: [problems]}."""
        root = Path(tempfile.mkdtemp(prefix='loop-cards-', dir=Path.home() / 'scratch'))
        (root / 'html').mkdir()
        for pid, v in variants.items():
            for i, s in enumerate(v['card']['slides']):
                (root / 'html' / f'{pid}-{i + 1}.html').write_text(self.cards.slide_html(s, i + 1, len(v['card']['slides'])))
        subprocess.run(['node', str(self.pkg / 'scripts/render_cards.mjs')], env={**__import__('os').environ, 'CARDS_ROOT': str(root)},
                       capture_output=True, text=True, timeout=600)
        checks = json.loads((root / 'render-checks.json').read_text()) if (root / 'render-checks.json').exists() else []
        bad = {}
        for c in checks:
            if not c['ok']:
                bad.setdefault(c['id'].rsplit('-', 1)[0], []).append(f"render {c['id']}: clipped={c['clipped']} gap={c['contentFooterGap']}")
        for pid in variants:
            if not any(c['id'].startswith(pid + '-') for c in checks):
                bad.setdefault(pid, []).append('render produced nothing')
        shutil.rmtree(root)
        return bad

    def judge(self, ids, challengers, flip):
        items = []
        for i in ids:
            inc, ch = self.version(i, self.state[i]), self.version(i, challengers[i])
            a, b = (ch, inc) if flip else (inc, ch)
            items.append({'id': i, **self.context[i], 'A': a, 'B': b})
        system = 'You are a strict, independent judge of draft X posts for Strategy\'s software account. You did not write either version. Return only the JSON requested.'
        prompt = (f'# Design philosophy\n{self.philosophy}\n\n# Task\nFor each post compare versions A and B (copy, visual headline and card spec). '
                  'First apply the truth veto to each against `sources` and `original_copy`: any claim stronger than the source, a dropped or detached '
                  'qualifier, an invented label, date, number or order, or a hedge turned into a verdict fails it; explain in truth_notes. Then score each '
                  'principle 1-5 for both. Pick the winner a demanding practitioner editor would publish; say "tie" when neither is clearly better. '
                  'Do not prefer a version for being longer, newer or more different. In `reason`, name the deciding principle and the weakest '
                  'remaining principle of the winner.\n\n# Posts\n' + json.dumps(items, ensure_ascii=False, indent=1))
        out, cost = self.call(self.args.judge, system, prompt, JUDGE_SCHEMA)
        self.log({'step': 'judge', 'ids': ids, 'flip': flip, 'cost': cost})
        res = {}
        for r in out['results']:
            if r['id'] not in ids:
                continue
            # Map back to incumbent/challenger regardless of order.
            ch_side, inc_side = ('a', 'b') if flip else ('b', 'a')
            res[r['id']] = {'challenger_wins': r['winner'].lower() == ch_side and r[f'{ch_side}_truth_ok'],
                            'challenger_truth': r[f'{ch_side}_truth_ok'], 'incumbent_truth': r[f'{inc_side}_truth_ok'],
                            'challenger_scores': r[f'{ch_side}_scores'], 'incumbent_scores': r[f'{inc_side}_scores'],
                            'truth_notes': r['truth_notes'], 'reason': r['reason']}
        return res

    def run_batch(self, ids):
        challengers = self.challenge(ids)
        verdicts = {}
        for pid in ids:
            v = challengers.get(pid)
            problems = ['no variant returned'] if not v else self.gate(pid, v)
            if problems:
                verdicts[pid] = ('gate', problems)
        cards = {i: challengers[i] for i in ids if i not in verdicts and challengers[i].get('card')}
        for pid, problems in (self.render_fit(cards) if cards else {}).items():
            verdicts[pid] = ('render', problems)
        live = [i for i in ids if i not in verdicts]
        if live:
            first, second = self.judge(live, challengers, False), self.judge(live, challengers, True)
            for pid in live:
                j1, j2 = first.get(pid), second.get(pid)
                if not (j1 and j2):
                    verdicts[pid] = ('judge', ['missing judgement'])
                    continue
                won = j1['challenger_wins'] and j2['challenger_wins']
                verdicts[pid] = ('win' if won else 'lose', [j1['reason'], j2['reason'], j1['truth_notes'], j2['truth_notes']])
                s = self.state[pid]
                s['scores'] = j1['challenger_scores'] if won else j1['incumbent_scores']
                if not j1['incumbent_truth'] or not j2['incumbent_truth']:
                    self.log({'step': 'incumbent-truth-flag', 'id': pid, 'notes': [j1['truth_notes'], j2['truth_notes']]})
        return challengers, verdicts

    def climb(self):
        rng = random.Random(7)
        for rnd in range(1, self.args.rounds + 1):
            open_ids = [i for i, s in self.state.items() if not s['closed'] and (not self.args.ids or i in self.args.ids)]
            if not open_ids:
                break
            rng.shuffle(open_ids)
            batches = [open_ids[k:k + self.args.batch] for k in range(0, len(open_ids), self.args.batch)]
            print(f'round {rnd}: {len(open_ids)} open posts, {len(batches)} batches, spent ${self.spent:.2f}', flush=True)
            with cf.ThreadPoolExecutor(max_workers=self.args.workers) as pool:
                futures = {pool.submit(self.run_batch, b): b for b in batches}
                for fut in cf.as_completed(futures):
                    try:
                        challengers, verdicts = fut.result()
                    except Exception as e:  # one failed batch should not stop the round
                        self.log({'step': 'batch-error', 'ids': futures[fut], 'error': str(e)})
                        print('batch error:', e, flush=True)
                        continue
                    for pid, (kind, notes) in verdicts.items():
                        s = self.state[pid]
                        s['rounds'] += 1
                        if kind == 'win':
                            v = challengers[pid]
                            s.update(copy=v['copy'], visual_headline=v['visual_headline'], card=v['card'], losses=0,
                                     wins=s['wins'] + 1, critique=notes[0])
                        else:
                            s['losses'] += 1
                            s['critique'] = '; '.join(n for n in notes if n)[:600]
                        s['closed'] = s['losses'] >= self.args.patience or s['rounds'] >= self.args.rounds
                        self.log({'step': 'decision', 'round': rnd, 'id': pid, 'kind': kind,
                                  'target': (challengers.get(pid) or {}).get('target'), 'notes': notes})
                    self.save()
        wins = sum(s['wins'] > 0 for s in self.state.values())
        print(f'done: {wins} posts improved, spent ${self.spent:.2f}')

    def apply(self):
        winners = {i: s for i, s in self.state.items() if s['wins']}
        decisions = [json.loads(l) for l in (self.dir / 'ledger.jsonl').open() if '"decision"' in l]
        notes = {d['id']: d for d in decisions if d['kind'] == 'win'}
        rewrites = [{'id': i, 'copy': s['copy'], 'visual_headline': s['visual_headline'],
                     'techniques': [notes[i]['target']] if notes.get(i, {}).get('target') else [],
                     'note': 'Loop: ' + (notes.get(i, {}).get('notes') or [''])[0][:240]} for i, s in sorted(winners.items())]
        (self.pkg / 'attention/rewrites-z-loop.json').write_text(json.dumps(rewrites, indent=1, ensure_ascii=False))
        for f in sorted((self.pkg / 'cards/specs').glob('*.json')):
            specs = json.loads(f.read_text())
            specs = [winners[s['id']]['card'] if s['id'] in winners and winners[s['id']]['card'] else s for s in specs]
            f.write_text(json.dumps(specs, indent=1, ensure_ascii=False))
        steps = [['python3', 'scripts/build_cards.py'], ['node', 'scripts/render_cards.mjs'], ['python3', 'scripts/build_gallery.py'],
                 ['python3', 'scripts/build_package.py'], ['python3', 'scripts/build_answers.py'], ['node', 'scripts/check_desk.cjs', '390']]
        for cmd in steps:
            r = subprocess.run(cmd, cwd=self.pkg, capture_output=True, text=True)
            print(' '.join(cmd), '->', 'ok' if r.returncode == 0 else 'FAILED\n' + (r.stdout + r.stderr)[-1500:])
            if r.returncode:
                sys.exit(1)
        print(f'applied {len(rewrites)} winning posts')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('package', type=Path)
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--patience', type=int, default=2)
    ap.add_argument('--batch', type=int, default=8)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--budget-usd', type=float, default=40)
    ap.add_argument('--challenger', default='sonnet')
    ap.add_argument('--judge', default='opus')
    ap.add_argument('--ids', nargs='*')
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    loop = Loop(a.package.resolve(), a)
    loop.apply() if a.apply else loop.climb()
