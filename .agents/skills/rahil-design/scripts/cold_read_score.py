#!/usr/bin/env python3
"""Score a cold-reader's report against each card's spec: did a stranger read what the card means to say?

    python cold_read_score.py --prepare OUT_DIR SPEC_DIR...       # copy each card.png to OUT_DIR/<sha256>.png
    python cold_read_score.py READS.json SPEC_DIR... [--model haiku] [--write]

The reader sees only the hash-named copies, so each read names the exact image it saw. Reads are matched to cards
by that hash; --write stores SPEC_DIR/cold-read.json, and release scripts re-score it against the current spec.

Per card: title read correctly (every word in order; numbers the card prints may sit between them), share of the
card's printed numbers read back, the highlighted element found, and the direction (when the spec declares one). A card passes when the title and highlight are right and at least 80%
of its numbers were read. Prints a table and a JSON summary; exit 1 if any card fails.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from card_rules import highlights  # noqa: E402
from post_consistency import card_text, numbers  # noqa: E402

norm = lambda t: re.sub(r"[^a-z0-9%$]+", " ", str(t).lower()).strip()


def accented_texts(spec):
    """The label and value text of whichever element carries the accent, so a reader may name either."""
    kind, out = spec.get("kind", "bars"), []
    if kind == "exhibit":
        import exhibit_card
        out = exhibit_card.accented_texts(spec)
    elif kind == "fill":
        out = [spec["taken"]["label"], spec["taken"]["text"]]
    elif kind == "range":
        out = [spec["marker"]["label"], spec["marker"]["text"]]
    elif kind == "panels":
        out = [t for p in spec["panels"] for r in p["rows"] if r.get("highlight") for t in (r["label"], r["text"])]
    elif kind == "bridge":
        out = [t for st in spec["steps"] if st.get("highlight") for t in (st["label"], st["text"])]
    elif kind == "change":
        out = [t for r in spec["rows"] if r.get("highlight") for t in (r["label"], r.get("delta_text") or r["to_text"])]
    elif kind == "units":
        out = [r["highlight"] for r in spec["rows"] if r.get("highlight")]
    elif kind == "timeline":
        out = ([spec["span"].get("text", "")] if spec.get("span") else []) + [e["text"] for e in spec["events"] if e.get("highlight")]
    elif kind != "dots":
        out = [t for r in spec.get("rows", []) if r.get("highlight") for t in (r.get("label", ""), r.get("text", r.get("value", "")))]
    return [t for t in out if t]


def title_read(read_title, title, text):
    """The headline read as printed. Every word of the title must come back in order; the only extra words allowed are
    numbers printed on the card. A headline that ends in a hand-off ("Per diluted share:") or is split across two
    bands ("More bitcoin." / "Less per share.") is often reported with the number it leads into
    ("... Per diluted share: +3.3%"): that is a correct reading, not a different title. A missing word still fails."""
    want, got = norm(title).split(), norm(read_title).split()
    if got == want:
        return True
    printed = {t for t in norm(text).split() if any(c.isdigit() for c in t)}
    i = 0
    for tok in got:
        if i < len(want) and tok == want[i]:
            i += 1
        elif tok not in printed:
            return False
    return i == len(want)


def score(read, spec_dir):
    spec = json.loads((spec_dir / "spec.json").read_text())
    text = card_text(spec_dir / "card.html")
    title = title_read(read.get("title") or "", spec["title"], text)
    printed = {(n["value"], n["pct"]) for n in numbers(text)}
    seen = {(n["value"], n["pct"]) for n in numbers(" ".join(map(str, read.get("numbers", []))))}
    recall = len(printed & seen) / len(printed) if printed else 1.0
    _, named = highlights(spec)
    hi = norm(read.get("highlighted") or "")
    marks = [norm(m) for m in [named] + accented_texts(spec) if m and len(norm(m)) >= 2]
    highlight = (spec.get("accent") == "none" and not hi) or bool(len(hi) >= 2 and any(
        m in hi or (hi in m and len(hi) >= 0.5 * len(m)) for m in marks))
    parts = spec.get("title_parts") or []
    if not title and highlight and len(parts) > 1:
        # A headline split across bands (Sat Math: "More bitcoin." over the setup, "Less per share." heading the
        # highlighted band). A part printed as the highlighted band's head may come back as the highlight instead of
        # the title; every other part must still be read as the title.
        rest = [p for p in parts if norm(p) not in marks]
        title = 0 < len(rest) < len(parts) and title_read(read.get("title") or "", " ".join(rest), text)
    direction = spec.get("direction")
    dir_ok = None if direction is None else read.get("direction") == direction
    ok = title and highlight and recall >= 0.8 and dir_ok is not False
    return {"card": spec_dir.name, "title": title, "number_recall": round(recall, 2), "highlight": highlight,
            "direction": dir_ok, "unclear": read.get("unclear", []), "pass": ok}


def sha_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(out, dirs):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lines = []
    for d in dirs:
        target = out / f"{sha_of(Path(d) / 'card.png')}.png"
        target.write_bytes((Path(d) / "card.png").read_bytes())
        lines.append(str(target))
    (out / "images.txt").write_text("\n".join(lines) + "\n")
    print(out / "images.txt")
    return 0


def main():
    if sys.argv[1:2] == ["--prepare"]:
        return prepare(sys.argv[2], sys.argv[3:])
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "unknown"
    if "--model" in sys.argv:
        args.remove(model)
    reads = {Path(r["image"]).stem: r for r in json.loads(Path(args[0]).read_text())}
    rows = [score(reads.get(sha_of(Path(d) / "card.png"), {}), Path(d)) for d in args[1:]]
    if "--write" in sys.argv:
        for d, r in zip(args[1:], rows):
            png = Path(d) / "card.png"
            (Path(d) / "cold-read.json").write_text(json.dumps({**r, "model": model, "read": reads.get(sha_of(png)),
                "card_sha256": sha_of(png)}, indent=2, ensure_ascii=False) + "\n")
    for r in rows:
        print(f"{r['card']:28} title={r['title']!s:5} numbers={r['number_recall']:.2f} highlight={r['highlight']!s:5} "
              f"direction={r['direction']!s:5} {'PASS' if r['pass'] else 'FAIL'} {'; '.join(r['unclear'])[:60]}")
    print(json.dumps({"cards": len(rows), "passed": sum(r["pass"] for r in rows),
                      "mean_number_recall": round(sum(r["number_recall"] for r in rows) / len(rows), 3)}))
    return 0 if all(r["pass"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
