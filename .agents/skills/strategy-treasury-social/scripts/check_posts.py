"""Mechanical checks for a treasury posts.json. Passing is necessary, not sufficient: a fact checker still reads the sources."""
import json
import re
import sys
from pathlib import Path

BANNED = ["guaranteed", "guarantee", "risk-free", "risk free", "safe yield", "can't lose", "cannot lose", "to the moon",
          "will rise", "will go up", "outperform", "best investment", "free money", "passive income",
          "financial advice", "number go up", "#"]
BANNED_WORDS = re.compile(r"\b(buy now|you should buy|sell now|price target)\b", re.I)
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
FORMATS = {"text", "card", "thread", "image"}
THEMES = {"whiteout", "blackout", "orangeout"}
LAYOUTS = {"pairs", "steps", "figure"}
KPI = re.compile(r"\b(BTC Yield|BTC Gain|BTC \$ Gain|mNAV)\b")


def weighted_len(text):
    # X counts URLs as 23 and most characters as 1; CJK/emoji as 2 (rough).
    text = re.sub(r"https?://\S+", "x" * 23, text)
    return sum(2 if ord(c) > 0x2FFF else 1 for c in text)


def plain(raw):
    """Filing text as quotes are copied from it: tags removed, entities decoded, whitespace collapsed."""
    import html
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", raw)).split())


def quote_fails(posts, archive):
    """Every claim's source_quote must appear verbatim (whitespace-collapsed) in the archived filing it cites."""
    reg = json.loads(Path(archive).read_text()); root = Path(archive).parent
    by = {s["id"]: s for s in reg} | {s["url"]: s for s in reg}; cache, out = {}, []
    for p in posts:
        for i, c in enumerate(p.get("claims", [])):
            q = c.get("source_quote")
            if not q:
                continue
            src = by.get(c.get("source_id")) or by.get(c.get("source_url"))
            if not src:
                out.append(f"{p.get('id')}: claim {i} cites a source not in the archive ({c.get('source_id') or c.get('source_url')})"); continue
            if src["id"] not in cache:
                cache[src["id"]] = plain((root / src["cached_path"]).read_text(errors="ignore"))
            if " ".join(q.split()) not in cache[src["id"]]:
                out.append(f"{p.get('id')}: claim {i} source_quote is not in {src['id']} verbatim: {q[:70]!r}")
    return out


def check(path, archive=None):
    posts = json.loads(Path(path).read_text())
    sources_file = Path(path).with_name("sources.json")
    source_ids = {s["id"] for s in json.loads(sources_file.read_text())} if sources_file.exists() else set()
    fails, ids = [], set()
    for p in posts:
        pid = p.get("id", "?")
        err = lambda m: fails.append(f"{pid}: {m}")
        if pid in ids:
            err("duplicate id")
        ids.add(pid)
        if p.get("format") not in FORMATS:
            err(f"format must be one of {sorted(FORMATS)}")
        copy = p.get("copy")
        if not isinstance(copy, list) or not copy or not all(isinstance(c, str) and c.strip() for c in copy):
            err("copy must be a non-empty list of strings")
            continue
        if p["format"] != "thread" and len(copy) != 1:
            err("only threads have more than one copy item")
        if p["format"] == "thread" and not 2 <= len(copy) <= 5:
            err("threads have 2-5 posts")
        for i, c in enumerate(copy):
            if weighted_len(c) > 280:
                err(f"copy[{i}] is {weighted_len(c)} weighted characters (max 280)")
        card = p.get("card")
        texts = list(copy)
        if p["format"] == "card":
            if not isinstance(card, dict) or card.get("layout") not in LAYOUTS or not card.get("title") or not card.get("footer"):
                err("card posts need card.title, card.layout (pairs|steps|figure) and card.footer")
            else:
                texts += card["title"] + card["footer"]
                texts += [x for pair in card.get("pairs", []) for x in pair] + card.get("steps", [])
                texts += [f'{f.get("label", "")} {f.get("value", "")} {f.get("unit", "")}' for f in card.get("figure", [])]
        elif card:
            err("only card posts carry a card")
        image = p.get("media")
        if p["format"] == "image":
            # An image post attaches a checked infographic export: one choice per theme, each passing variants.py.
            if not isinstance(image, dict) or image.get("theme") not in THEMES or not isinstance(image.get("options"), dict) or not image.get("alt"):
                err("image posts need media.theme (whiteout|blackout|orangeout), media.options {theme: png} and media.alt")
            else:
                if image["theme"] not in image["options"]:
                    err("media.theme must be one of media.options")
                for theme, png in image["options"].items():
                    f = (Path(path).parent / png).resolve()
                    if theme not in THEMES or not f.exists():
                        err(f"image option {theme} missing: {png}")
                    elif image.get("variants_report"):
                        rep = json.loads((Path(path).parent / image["variants_report"]).read_text())
                        if not rep["themes"].get(theme, {}).get("pass"):
                            err(f"image option {theme} has no passing variants check")
                texts.append(image["alt"])
                # One alt serves every theme option, so it may not name colours that change between themes.
                hue = re.search(r"\b(orange|gr[ae]y|black|white|peach|dark|light)\b", image["alt"], re.I)
                if hue:
                    err(f"media.alt names a theme colour ({hue.group(0)!r}); describe the mark, not its colour")
        elif image:
            err("only image posts carry media")
        claims = p.get("claims") or []
        if not claims:
            err("no claims")
        evidence = " ".join(f'{c.get("value", "")} {c.get("text", "")} {c.get("as_of", "")}' for c in claims)
        evidence_nums = {n.replace(",", "") for n in NUM.findall(evidence)}
        for c in claims:
            if c.get('type')=='source-bound-analysis':
                for k in ('text','as_of','input_source_ids','derivation','fact_ledger','source_evidence'):
                    if not c.get(k):err('analysis claim missing '+k)
                if c.get('source_quote') or c.get('source_id'):err('analysis must not impersonate a single issuer quotation')
                if not set(c.get('input_source_ids',[]))<=source_ids:err('analysis has unregistered input source')
                if not p.get('release_holds') or not p.get('qualifiers'):err('calculated analysis post needs release_holds and qualifiers')
                continue
            for k in ("text", "as_of", "source_id", "source_quote"):
                if not str(c.get(k, "")).strip():
                    err(f"claim missing {k}")
            if source_ids and c.get("source_id") not in source_ids:
                err(f"claim source_id {c.get('source_id')} not in sources.json")
        blob = " ".join(texts)
        for n in NUM.findall(blob):
            if n.replace(",", "") not in evidence_nums:
                err(f"number {n} in copy/card has no claim")
        low = blob.lower()
        for b in BANNED:
            if b in low:
                err(f"banned phrase: {b!r}")
        if BANNED_WORDS.search(blob):
            err(f"banned phrase: {BANNED_WORDS.search(blob).group(0)!r}")
        if "—" in blob:
            err("em dash in copy/card")
        if KPI.search(blob) and not any("kpi" in q.lower() or "defin" in q.lower() for q in p.get("qualifiers", [])):
            err("KPI named without a definition qualifier")
        if p.get("source_reply") and weighted_len(p["source_reply"]) > 280:
            err(f"source_reply is {weighted_len(p['source_reply'])} weighted characters (max 280; it posts as its own reply)")
        if type(p.get("refresh_before_posting")) is not bool:
            err("refresh_before_posting must be true/false")
    if archive:
        fails += quote_fails(posts, archive)
    print(f"{path}: {len(posts)} posts, {len(fails)} failures" + (" (quotes verified against the archive)" if archive else ""))
    for f in fails:
        print("  FAIL", f)
    return not fails


if __name__ == "__main__":
    # Usage: check_posts.py POSTS.json [...] [--archive FACTORY/sources.json]  (--archive verifies every source_quote)
    args = sys.argv[1:]; archive = None
    if "--archive" in args:
        i = args.index("--archive"); archive = args[i + 1]; args = args[:i] + args[i + 2:]
    ok = all([check(a, archive) for a in args])
    sys.exit(0 if ok else 1)
