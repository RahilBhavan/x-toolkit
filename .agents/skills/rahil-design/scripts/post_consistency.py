#!/usr/bin/env python3
"""Check that a card, its post and its sources still agree. Exit 1 on any error.

    python post_consistency.py SPEC.json CARD.html POST.json [--no-fetch]

POST.json holds {"copy", "replies"}. Each check comes from a real failure (Oct 27, 2026):
  numbers     every number printed on the card is stated in the post or a reply with the same sign or direction,
              unit (%, $, k/M/B) and comparator, at the card's precision; a number found only in the alt is a warning
  dates       every month-day printed on the card appears in the post, replies or alt
  direction   if the spec declares "direction" (up/down/flat), the title and the post's first sentence may not
              say the opposite
  definition  a card, alt or post that cites a definition needs "definition": {"source", "applies": true|false};
              when it does not apply, the card must say how it differs
  freshness   each "evidence": [{"repo", "commit", "paths"}] path exists at that commit and on origin/main and is
              unchanged between them; a failed fetch is an error unless --no-fetch
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from card_rules import FALL, RISE  # noqa: E402

MONTH = (r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|"
         r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\b\.?")
DATE = re.compile(MONTH + r" \d{1,2}(?:\s*[–-]\s*\d{1,2})?(?:,? \d{4})?|\b20\d\d-\d\d-\d\d\b|\b(?:19|20)\d\d\b")
MONTH_DAY = re.compile(r"\b(" + MONTH + r") (\d{1,2})\b")
TOKEN = re.compile(r"(?P<cmp>[≤≥<>])?\s?(?<![\w.])(?P<sign>[-−+])?(?P<cur>\$)?(?P<num>\d[\d,]*(?:\.\d+)?)(?!\d|-[A-Z])"
                   r"\s?(?P<suf>%|bn\b|billion\b|million\b|thousand\b|[kKMB]\b)?")
MULT = {"k": 1e3, "K": 1e3, "thousand": 1e3, "M": 1e6, "million": 1e6, "B": 1e9, "bn": 1e9, "billion": 1e9}
CONTRAST = {"not", "gross", "unlike", "differs", "instead", "different", "excludes", "without"}
NEGATION = {"not", "no", "never", "didn't", "didnt", "nor", "without"}
LESS = re.compile(r"^\s*(?:or fewer|or less)\b|(?:at most|no more than|up to)\s*$")
MORE = re.compile(r"^\s*(?:or more)\b|(?:at least|no fewer than)\s*$")


def numbers(text):
    """Every number with its sign, %, $, magnitude, comparator and surrounding words. Dates and years are skipped."""
    text = re.sub(r"(^|[\s(:])–(?=\d)", r"\1−", text)  # an en dash before a digit is a minus sign
    text = DATE.sub(" ", text).replace("–", " ").replace("—", " ")
    out = []
    for m in TOKEN.finditer(text):
        num = m["num"].replace(",", "")
        before, after = text[max(0, m.start() - 40):m.start()].lower(), text[m.end():m.end() + 30].lower()
        out.append({"value": float(num), "places": len(num.split(".")[1]) if "." in num else 0,
                    "sign": -1 if m["sign"] in ("-", "−") else 1 if m["sign"] == "+" else 0,
                    "pct": m["suf"] == "%", "cur": bool(m["cur"]), "mult": MULT.get(m["suf"] or "", 1.0),
                    "cmp": m["cmp"], "before": before, "after": after})
    return out


def leaning(n):
    """-1 or +1 when the number's sign or the words beside it say which way it moved; 0 otherwise."""
    if n["sign"]:
        return n["sign"]
    words = set(re.findall(r"[a-z']+", n["before"][-25:] + " " + n["after"][:15]))
    return -1 if words & FALL else 1 if words & RISE else 0


def bound(n):
    if n["cmp"] in ("≤", "<") or LESS.search(n["after"]) or LESS.search(n["before"]):
        return "max"
    if n["cmp"] in ("≥", ">") or MORE.search(n["after"]) or MORE.search(n["before"]):
        return "min"
    return None


def same(card, stated):
    if card["pct"] != stated["pct"] or (card["cur"] and not stated["cur"]):
        return False
    if round(stated["value"] * stated["mult"] / card["mult"], card["places"]) != card["value"]:
        return False
    if leaning(card) and leaning(stated) == -leaning(card):
        return False
    if card["cmp"] and bound(stated) != bound(card):
        return False
    return True


def card_text(path):
    body = re.sub(r"(?s)<style.*?</style>", " ", Path(path).read_text())
    return html.unescape(re.sub(r"<[^>]+>", " ", body))


def says(text):
    """The direction a sentence states, ignoring direction words just after a negation."""
    words = re.findall(r"[a-z']+", text.lower())
    hits = {("up" if w in RISE else "down") for i, w in enumerate(words) if (w in RISE or w in FALL)
            and not set(words[max(0, i - 2):i]) & NEGATION}
    return hits.pop() if len(hits) == 1 else None


def first_sentence(text):
    return re.split(r"(?<![A-Z]\.[A-Z]\.)(?<=[.!?])\s+(?=[A-Z\"“])", text.strip(), maxsplit=1)[0]


def freshness(ev, fetch):
    repo, errors, warnings = Path(ev["repo"]).expanduser(), [], []
    if fetch:
        got = subprocess.run(["git", "-C", str(repo), "fetch", "-q", "origin"], capture_output=True, text=True, timeout=90)
        if got.returncode:
            return [f"freshness: could not fetch {repo.name}: {got.stderr.strip()[:80]}"], []
    else:
        warnings.append(f"freshness: {repo.name} not fetched; compared with the last fetched origin/main")
    for ref in (ev["commit"], "origin/main"):
        for path in ev["paths"]:
            if subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{ref}:{path}"], capture_output=True).returncode:
                errors.append(f"freshness: {repo.name} has no {path} at {ref[:8]}")
    if not errors:
        diff = subprocess.run(["git", "-C", str(repo), "diff", "--stat", ev["commit"], "origin/main", "--", *ev["paths"]],
                              capture_output=True, text=True)
        if diff.returncode:
            errors.append(f"freshness: cannot compare {repo.name} {ev['commit'][:8]} with origin/main")
        elif diff.stdout.strip():
            errors.append(f"freshness: {repo.name} changed since {ev['commit'][:8]}: {diff.stdout.strip().splitlines()[-1]}")
    return errors, warnings


def check(spec, card, post, fetch=True, warnings=None):
    """Errors that block release. Pass a list as `warnings` to collect the non-blocking notes."""
    errors, notes = [], warnings if warnings is not None else []
    replies = " ".join(post.get("replies", []))
    stated, alt = numbers(post["copy"] + " " + replies), numbers(spec.get("alt", ""))
    allowed = {float(x) for x in spec.get("scale", []) if isinstance(x, (int, float))}
    for n in numbers(card):
        if n["value"] in allowed and not (n["sign"] or n["cmp"]):
            continue
        if any(same(n, s) for s in stated):
            continue
        label = f"{'−' if n['sign'] < 0 else '+' if n['sign'] > 0 else ''}{n['cmp'] or ''}{n['value']:g}{'%' if n['pct'] else ''}"
        if any(same(n, s) for s in alt):
            notes.append(f"numbers: {label} is on the card and in the alt but not in the post or replies")
        else:
            errors.append(f"numbers: {label} is on the card but not stated with the same sign and unit in the post")
    prose_dates = {(m[0][:3], m[1]) for m in MONTH_DAY.findall(" ".join([post["copy"], replies, spec.get("alt", "")]))}
    for month, day in MONTH_DAY.findall(card):
        if (month[:3], day) not in prose_dates:
            errors.append(f"dates: {month} {day} is on the card but not in the post, replies or alt")
    direction = spec.get("direction")
    if direction in ("up", "down", "flat"):
        for where, text in (("title", spec["title"]), ("first sentence", first_sentence(post["copy"]))):
            word = says(text)
            if word and word != direction:
                errors.append(f"direction: the {where} says {word}, the data is {direction}")
    cites = re.compile(r"\bdef\.|\bdefinitions?\s*:|'s (?:[\w-]+ ){0,4}definition\b|\b(?:its|their|the) (?:[\w-]+ ){0,3}"
                       r"definition\b(?! of\b)|\bdefined (?:as|by)\b|\bas defined\b", re.I)
    cited = cites.search(" ".join([card, spec.get("alt", ""), post["copy"], replies]).replace("’", "'"))
    definition = spec.get("definition")
    if cited and not definition:
        errors.append('definition: a definition is cited; add "definition": {"source", "applies": true|false}')
    elif definition and not isinstance(definition.get("applies"), bool):
        errors.append('definition: "applies" must be true or false')
    elif definition and definition["applies"] is False and not set(re.findall(r"[a-z]+", card.lower())) & CONTRAST:
        errors.append("definition: the cited definition does not apply, and the card does not say how it differs")
    for ev in spec.get("evidence", []):
        found, warned = freshness(ev, fetch)
        errors += found
        notes += warned
    return errors


def cold_read_errors(spec_dir):
    """A cold read of this exact image (its hash is in the image path the reader saw), re-scored against the spec."""
    import hashlib
    from cold_read_score import score
    spec_dir = Path(spec_dir)
    path = spec_dir / "cold-read.json"
    if not path.exists():
        return ["cold read: none recorded; run cold_read_score.py --prepare, the cold-reader agent, then --write"]
    record = json.loads(path.read_text())
    sha = hashlib.sha256((spec_dir / "card.png").read_bytes()).hexdigest()
    read = record.get("read") or {}
    if Path(str(read.get("image", ""))).name != f"{sha}.png":
        return ["cold read: the reader did not see this exact image; read the current card again"]
    return [] if score(read, spec_dir)["pass"] else ["cold read: a stranger did not read the card as intended"]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 3:
        sys.exit(__doc__)
    spec, post = json.loads(Path(args[0]).read_text()), json.loads(Path(args[2]).read_text())
    notes = []
    errors = check(spec, card_text(args[1]), post, fetch="--no-fetch" not in sys.argv, warnings=notes)
    for e in errors:
        print(f"{args[0]}: {e}")
    for w in notes:
        print(f"{args[0]}: warning: {w}")
    print(f"{args[0]}: {'ok' if not errors else f'{len(errors)} problem(s)'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
