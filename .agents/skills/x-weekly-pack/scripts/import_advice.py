#!/usr/bin/env python3
"""Import a pasted Grok answer (paste-in fallback), or list stored responses for a request."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DEFAULT_ADVICE_DIR, TZ, content_advice  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--request-id", required=True)
    ap.add_argument("--file", help="answer.json")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--advice-dir", default=str(DEFAULT_ADVICE_DIR))
    ap.add_argument("--now", help="ISO datetime with offset (tests)")
    a = ap.parse_args(argv)
    if bool(a.file) == a.list:
        ap.error("give exactly one of --file or --list")
    module = content_advice()
    if module is None:
        print("hub.content_advice not found", file=sys.stderr)
        return 2
    if a.list:
        for r in module.responses(a.advice_dir, a.request_id):
            print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    try:
        response = json.loads(Path(a.file).read_text())
    except (OSError, ValueError) as e:
        print(f"cannot read {a.file}: {e}", file=sys.stderr)
        return 2
    if not isinstance(response, dict):
        print("answer must be a JSON object", file=sys.stderr)
        return 2
    response.setdefault("request_id", a.request_id)
    response.setdefault("advisor", "Grok Bot")
    if response.get("external_run_ref") is None:
        response["external_run_ref"] = None
        response.setdefault("run_reference_status", "not_exposed")
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(TZ)
    try:
        r = module.submit(a.advice_dir, a.request_id, response, now)
    except Exception as e:
        print(f"rejected ({type(e).__name__}): {e}", file=sys.stderr)
        return 1
    print(f"stored={r['stored']} duplicate={r['duplicate']} late={r['late']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
