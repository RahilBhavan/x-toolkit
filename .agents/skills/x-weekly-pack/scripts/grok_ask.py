#!/usr/bin/env python3
"""Publish a Grok Bot advice request (trends or critique) and write the paste-in fallback file."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, time, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (DEFAULT_ADVICE_DIR, TZ, WEEKLY_DIR, content_advice, load_json,  # noqa: E402
                     parse_day)

TEXT_LIMIT = 4000

TREND_QUESTIONS = [
    ("q1", "What is moving on X this week in each niche: Strategy (MSTR, bitcoin treasury), BitMine "
           "(ETH treasury), Coinbase and Base (tokenization, RWA, x402), product management, AI "
           "engineering and forward-deployed work, and frontend? Give links."),
    ("q2", "Which accounts and conversations are active at Strategy, BitMine, Coinbase/Base, in PM, "
           "in AI eng/FDE and in frontend? Give handles and links. Do not write replies."),
    ("q3", "Which angles are crowded this week and worth avoiding?"),
    ("q4", "Which of last week's posts landed, if visible to you? Say what you can see and what you cannot."),
    ("q5", "What posting times did you observe working best for accounts like this one?"),
]
CRITIQUE_QUESTIONS = [
    ("q1", "For each draft: will the first line stop a scroll? Say why or why not."),
    ("q2", "Does any draft repeat another draft's angle or wording this week? Name the slot ids."),
    ("q3", "For each draft: is there a better first line? Give it as suggested_text, keeping every figure unchanged."),
    ("q4", "For each draft: does the framing read as native to X, without bait or hashtags beyond one?"),
]
RULES = ("Advice only. Do not post, reply, follow or DM. Do not write replies to other accounts. "
         "Every lead needs a link. Facts are checked against primary sources before use.")


def clip(s: str) -> str:
    return s if len(s) <= TEXT_LIMIT else s[: TEXT_LIMIT - 1] + "…"


def lookback(monday) -> str | None:
    prev = WEEKLY_DIR / (monday - timedelta(days=7)).isoformat()
    for name in ("LOOKBACK.md", "lookback.md"):
        p = prev / name
        if p.exists():
            return p.read_text().strip()
    return None


def trends_request(monday, respond_by: str | None, now: datetime) -> dict:
    back = lookback(monday)
    brief = (f"Week of {monday.isoformat()} for @Bhavanzim, a student building toward internships at "
             f"Strategy, BitMine, Coinbase, in PM and in AI/FDE/frontend. Two posts a day: a card-backed "
             f"anchor in the morning and a text note in the evening. {RULES}")
    brief += f"\n\nLast week's look-back:\n{back}" if back else "\n\nNo look-back for last week was available."
    default = datetime.combine(monday - timedelta(days=1), time(14, 0), tzinfo=TZ)
    return {
        "request_id": f"{monday.isoformat()}-trends", "round": "trends", "week_of": monday.isoformat(),
        "created_at": now.isoformat(), "respond_by": respond_by or default.isoformat(),
        "brief": clip(brief), "questions": [{"id": i, "text": t} for i, t in TREND_QUESTIONS],
    }


def critique_request(week_dir: Path, respond_by: str | None, now: datetime) -> dict:
    m = load_json(week_dir / "weekly-manifest.json")
    drafts = [{"slot_id": s["slot_id"], "text": s["post"]["text"], "replies": s["post"].get("replies", [])}
              for s in m["slots"] if s.get("post") and s["post"].get("text") and s.get("state") != "skipped"]
    if not drafts:
        raise SystemExit("no drafted slots in the manifest; nothing to critique")
    return {
        "request_id": f"{m['from']}-critique", "round": "critique", "week_of": m["from"],
        "created_at": now.isoformat(),
        "respond_by": respond_by or (now + timedelta(minutes=90)).isoformat(),
        "brief": clip(f"Critique the {len(drafts)} drafts for the week of {m['from']}. Judge each draft "
                      f"separately and answer every question once, naming slot ids. Do not change figures. {RULES}"),
        "questions": [{"id": i, "text": t} for i, t in CRITIQUE_QUESTIONS],
        "drafts": drafts,
    }


def answer_template(request: dict) -> dict:
    t = {"request_id": request["request_id"], "advisor": "Grok Bot", "external_run_ref": None,
         "run_reference_status": "not_exposed",
         "answers": [{"question_id": q["id"], "text": "...", "sources": ["https://..."]}
                     for q in request["questions"]]}
    if request["round"] == "critique":
        t["draft_notes"] = [{"slot_id": d["slot_id"], "verdict": "keep or change",
                             "suggested_text": "required when verdict is change", "reason": "..."}
                            for d in request["drafts"]]
    return t


def render_fallback(request: dict) -> str:
    lines = [f"GROK ASK {request['request_id']} (round: {request['round']})",
             f"Answer by {request['respond_by']}.", "", request["brief"], "", "QUESTIONS"]
    lines += [f"{q['id']}. {q['text']}" for q in request["questions"]]
    if request.get("drafts"):
        lines += ["", "DRAFTS"]
        for d in request["drafts"]:
            lines += [f"[{d['slot_id']}]", d["text"]] + [f"  reply {i}: {r}" for i, r in enumerate(d["replies"], 1)]
            lines.append("")
    lines += ["ANSWER FORMAT", "Reply with only this JSON. Use https URLs. Each text is at most 4000 characters.",
              json.dumps(answer_template(request), indent=2), "",
              "Save the reply as answer.json, then run:",
              f"python .agents/skills/x-weekly-pack/scripts/import_advice.py --request-id {request['request_id']} --file answer.json"]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="round", required=True)
    t = sub.add_parser("trends")
    t.add_argument("--monday", required=True)
    t.add_argument("--week-dir", help="default exports/content-weekly/<monday>")
    c = sub.add_parser("critique")
    c.add_argument("--week-dir", required=True)
    for p in (t, c):
        p.add_argument("--respond-by", help="ISO datetime with offset")
        p.add_argument("--advice-dir", default=str(DEFAULT_ADVICE_DIR))
        p.add_argument("--now", help="ISO datetime with offset (tests)")
    a = ap.parse_args(argv)
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(TZ)
    if a.round == "trends":
        monday = parse_day(a.monday)
        week_dir = Path(a.week_dir) if a.week_dir else WEEKLY_DIR / monday.isoformat()
        request = trends_request(monday, a.respond_by, now)
    else:
        week_dir = Path(a.week_dir)
        request = critique_request(week_dir, a.respond_by, now)
    week_dir.mkdir(parents=True, exist_ok=True)
    fallback = week_dir / f"GROK-ASK-{request['round']}.txt"
    fallback.write_text(render_fallback(request))
    print(f"wrote {fallback}")
    module = content_advice()
    if module is None:
        print("hub.content_advice not found; request not published, use the paste-in file", file=sys.stderr)
        return 2
    try:
        result = module.publish_request(a.advice_dir, request)
    except Exception as e:  # Invalid or Conflict from the connector
        print(f"publish failed ({type(e).__name__}): {e}; use the paste-in file", file=sys.stderr)
        return 2
    print(f"published {result['request_id']} (duplicate: {result['duplicate']}) to {a.advice_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
