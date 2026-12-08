#!/usr/bin/env python3
# design-owner: rahil-design because these are rahil-design 4.0's exhibit card rules
"""Exhibit spec rules beyond Proof Desk's R1-R13 (round 7, 2026-10-28): glyph coverage, signs and receipts.

Split from exhibit_card.py (size limit). exhibit_card.rule_errors calls these.
"""
from __future__ import annotations

from pathlib import Path


def hubcard():
    from exhibit_card import hubcard as load
    return load()


def archivo_codepoints() -> set[int]:
    """Characters Archivo can draw, cached by the font's hash (fontTools runs under uv when the caller lacks it)."""
    import hashlib
    import json
    import subprocess
    font = Path(__file__).resolve().parents[1] / "assets/fonts/Archivo-VF.ttf"
    cache = Path.home() / ".cache/rahil-design" / f"cmap-{hashlib.sha256(font.read_bytes()).hexdigest()[:16]}.json"
    if not cache.exists():
        code = f"import json; from fontTools.ttLib import TTFont; print(json.dumps(sorted(TTFont({str(font)!r}).getBestCmap())))"
        try:
            from fontTools.ttLib import TTFont
            points = sorted(TTFont(font).getBestCmap())
        except ImportError:
            points = json.loads(subprocess.run(["uv", "run", "--quiet", "--with", "fonttools", "python", "-c", code],
                                               capture_output=True, text=True, check=True).stdout)
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(points))
    return set(json.loads(cache.read_text()))


def spec_glyph_errors(ex: dict) -> list[str]:
    """A character Archivo cannot draw would fall back to a system face (round-7 F2: a typed ₿ passed the card rules)."""
    def strings(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for v in value.values():
                yield from strings(v)
        elif isinstance(value, (list, tuple)):
            for v in value:
                yield from strings(v)
    have = archivo_codepoints()
    missing = sorted({ch for s in strings(ex) for ch in s if not ch.isspace() and ord(ch) not in have})
    return [f"exhibit text uses {ch!r}, which Archivo cannot draw" for ch in missing]

SIGNED = r"(?<![\w.,])([-+\u2212])\$?(\d[\d,]*(?:\.\d+)?)"


def sign_errors(ex: dict) -> list[str]:
    """A signed number must have a receipt of the same sign: a hero of -48% against +48% data is refused (R5 compares
    magnitudes only)."""
    import re
    from proofdesk.research import rules
    hubcard()  # puts Proof Desk on the path

    def signed(value):
        if isinstance(value, bool):
            return
        if isinstance(value, (int, float)):
            yield float(value)
        elif isinstance(value, str):
            for tok in rules._NUM.findall(rules._DATE.sub(" ", value)):
                tok = tok.replace("\u2212", "-").replace("$", "").replace(",", "").lstrip("+")
                if tok not in ("", "-"):
                    yield float(tok)
        elif isinstance(value, dict):
            for v in value.values():
                yield from signed(v)
        elif isinstance(value, (list, tuple)):
            for v in value:
                yield from signed(v)

    pool = set(signed(ex.get("params", {})))
    for d in ex.get("derived") or []:
        try:
            pool.add(rules.derive(d["expr"]))
        except (ValueError, SyntaxError, KeyError, ZeroDivisionError, TypeError):
            pass
    params = ex.get("params", {})
    hero = ex.get("hero") or ["", ""]
    lines = [("title", ex.get("title", "")), ("hero", hero[0]), ("hero caption", hero[1])]
    lines += [("note", ln) for ln in params.get("note") or []] + [("compare", params.get("compare", ""))]
    errors = []
    for where, line in lines:
        for sign, digits in re.findall(SIGNED, rules._DATE.sub(" ", line or "")):
            value = float(digits.replace(",", ""))
            negative = sign != "+"
            if not any(rules._close(value, abs(h)) and (h < 0) == negative for h in pool if h):
                errors.append(f"exhibit R5: {sign}{digits} in the {where} has no receipt of the same sign")
    return errors


# Text a writer types is never its own receipt (round-7 F3); axis bounds and indexes are not data either.
NOT_DATA = {"note", "compare", "sentence", "loop", "total_caption", "vline_label", "xlabel", "ylabel", "heads", "hi",
            "hi_points", "result", "ylo", "yhi", "ref_label", "unit", "per_row"}
UNIT_AFTER = r"\s*(?:BTC|ETH|USD|USDC|sats|shares|%|×|x\b|[MBK]\b|million|billion)"


def _numbers(text, keep_years=False):
    """Numbers a reader sees, dates removed. A bare 4-digit year counts as a number when it is outside 1990-2035 or
    is followed by a unit ("2048 BTC"), so a year-shaped figure still needs a receipt (round-7 F5)."""
    import re
    text = re.sub(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:,\s*\d{4})?|\b\d{4}-\d{2}-\d{2}\b",
                  " ", text or "")
    out = []
    for m in re.finditer(r"[-+−]?\$?\d[\d,]*(?:\.\d+)?", text):
        tok = m.group(0).replace("−", "-").replace("$", "").replace(",", "").lstrip("+-")
        if not tok:
            continue
        year = re.fullmatch(r"(19|20)\d{2}", tok) and 1990 <= int(tok) <= 2035 and not re.match(UNIT_AFTER, text[m.end():])
        if year and not keep_years:
            continue
        out.append(float(tok))
    return out


def _data(value, key=None):
    if key in NOT_DATA or isinstance(value, bool):
        return
    if isinstance(value, (int, float)):
        yield abs(float(value))
    elif isinstance(value, str):
        yield from _numbers(value, keep_years=True)
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from _data(v, k)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from _data(v)


def receipt_errors(ex: dict) -> list[str]:
    """R5 without its gaps: receipts come from data and declared derivations only, never from the note or compare text;
    year-shaped figures need receipts; the hero must be the highlighted datum or a declared derivation (round-7 F6)."""
    from proofdesk.research import rules
    hubcard()
    if ex.get("illustration"):
        return []
    p, form = ex.get("params", {}), ex.get("form")
    data = set(_data(p))
    made = set()
    for d in ex.get("derived") or []:
        try:
            made |= {abs(rules.derive(d["expr"]))}
        except (ValueError, SyntaxError, KeyError, ZeroDivisionError, TypeError):
            pass
    if form == "flow":
        data.add(float(len(p.get("nodes", []))))  # a pipeline's stage count is read off the figure
    pcts = made | {v for v in data if form == "hbars" or p.get("unit") == "%"} | {round(100 * v, 6) for v in data if 0 < v < 1}
    have = data | made
    hero = ex.get("hero") or ["", ""]
    lines = [("title", ex.get("title", "")), ("hero", hero[0]), ("hero caption", hero[1])]
    lines += [("note", ln) for ln in p.get("note") or []] + [("compare", p.get("compare", ""))]
    errors = []
    for where, line in lines:
        import re
        pct = {float(t.replace(",", "")) for t in re.findall(r"(\d[\d,]*(?:\.\d+)?)(?=\s*%)", line or "")}
        for n in _numbers(line):
            pool = pcts if n in pct else have
            if not any(rules._close(n, h) for h in pool):
                errors.append(f"exhibit R5: {n:g} in the {where} has no receipt in the data or a declared derivation")
    hi = p.get("hi", p.get("result", 0 if form == "hbars" else None))
    series = next((p[k] for k in ("items", "rows", "panels", "points", "events", "nodes") if k in p), None)
    if form != "trend" and isinstance(hi, int) and series and 0 <= hi < len(series):
        finding = set(_data(series[hi])) | made | ({float(len(series))} if form == "flow" else set())
        for n in _numbers(hero[0]):
            if not any(rules._close(n, h) for h in finding) and not any(rules._close(n, h) for h in pcts & made):
                errors.append(f"exhibit R4: hero {hero[0]!r} is not the highlighted datum or a declared derivation")
    return errors
