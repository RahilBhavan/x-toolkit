"""Brief validation for the Rahil design renderer."""
import hashlib
import json
import math
from pathlib import Path
import re
from urllib.parse import urlparse


BUNDLE = Path(__file__).resolve().parents[1]
PRESETS = {"landscape": (1200, 675), "square": (1080, 1080), "portrait": (1080, 1920)}
IDENTIFIER = re.compile(r"^[a-z][a-z0-9-]{0,63}$")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(value).hexdigest()


def text(value, name, limit=8000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{name} must be nonempty text of at most {limit} characters")
    return value


def identifier(value, name):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f"{name} must be a lowercase ID using letters, digits and hyphens")
    return value


def sources(value, name):
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a source list")
    for source in value:
        if not isinstance(source, dict):
            raise ValueError(f"{name} entries must be objects")
        text(source.get("title"), f"{name}.title", 300)
        url = text(source.get("url"), f"{name}.url", 2000)
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError(f"{name} links must be HTTP(S) URLs without credentials")
        if any(ord(c) < 32 for c in url):
            raise ValueError(f"{name} URL contains control characters")
        if "observed_at" in source:
            text(source["observed_at"], f"{name}.observed_at", 100)
    return value


def number(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if value < 0 or (positive and value == 0):
        raise ValueError(f"{name} must be {'positive' if positive else 'nonnegative'}")


def diagram(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a diagram object")
    kind = value.get("type")
    if kind == "flow":
        nodes = value.get("nodes")
        labels = value.get("labels")
        if not isinstance(nodes, list) or not 2 <= len(nodes) <= 4:
            raise ValueError(f"{name} flow needs two to four nodes")
        for node in nodes:
            text(node, f"{name}.node", 32)
        if not isinstance(labels, list) or len(labels) != len(nodes) - 1:
            raise ValueError(f"{name} needs one label per connection")
        for label in labels:
            text(label, f"{name}.label", 24)
    elif kind == "ratio":
        text(value.get("unit"), f"{name}.unit", 40)
        for side in ("before", "after"):
            if not isinstance(value.get(side), dict):
                raise ValueError(f"{name}.{side} must be an object")
            number(value[side].get("assets"), f"{name}.{side}.assets")
            number(value[side].get("shares"), f"{name}.{side}.shares", positive=True)
    elif kind == "comparison":
        for side in ("left", "right"):
            entry = value.get(side)
            if not isinstance(entry, dict):
                raise ValueError(f"{name}.{side} must be an object")
            text(entry.get("title"), f"{name}.{side}.title", 32)
            lines = entry.get("lines")
            if not isinstance(lines, list) or not 1 <= len(lines) <= 3:
                raise ValueError(f"{name}.{side} needs one to three lines")
            for line in lines:
                text(line, f"{name}.{side}.line", 40)
    elif kind == "bars":
        text(value.get("unit"), f"{name}.unit", 40)
        text(value.get("basis"), f"{name}.basis", 180)
        values = value.get("values")
        if not isinstance(values, list) or not 2 <= len(values) <= 6:
            raise ValueError(f"{name} needs two to six bars")
        for entry in values:
            if not isinstance(entry, dict):
                raise ValueError(f"{name}.values entries must be objects")
            text(entry.get("label"), f"{name}.label", 30)
            number(entry.get("value"), f"{name}.value")
    elif kind != "none":
        raise ValueError(f"{name}.type must be flow, ratio, comparison, bars or none")
    return value


def parse_brief(raw):
    if not isinstance(raw, dict) or raw.get("schema_version") != 1:
        raise ValueError("brief must be an object with schema_version 1")
    identifier(raw.get("id"), "id")
    text(raw.get("title"), "title", 300)
    text(raw.get("summary"), "summary")
    if raw.get("status") not in {"draft", "reviewed", "approved"}:
        raise ValueError("status must be draft, reviewed or approved; publishing is outside this tool")
    if raw.get("voice_status") not in {"illustrative", "agent", "user"}:
        raise ValueError("voice_status must be illustrative, agent or user")
    if raw["voice_status"] == "illustrative" and raw["status"] != "draft":
        raise ValueError("illustrative content must remain draft")
    sources(raw.get("sources"), "sources")
    cards = raw.get("cards")
    if not isinstance(cards, list) or not 1 <= len(cards) <= 30:
        raise ValueError("cards must contain one to thirty objects")
    ids = set()
    for card in cards:
        if not isinstance(card, dict):
            raise ValueError("cards entries must be objects")
        cid = identifier(card.get("id"), "card.id")
        if cid in ids:
            raise ValueError(f"duplicate card ID: {cid}")
        ids.add(cid)
        if card.get("kind") not in {"note", "project", "question", "correction"}:
            raise ValueError(f"{cid}.kind must be note, project, question or correction")
        for key in ("title", "body", "caption", "alt"):
            text(card.get(key), f"{cid}.{key}")
        for key in ("export_title", "export_body", "question", "series", "code", "say"):
            if key in card:
                text(card[key], f"{cid}.{key}")
        if "voice_status" in card and card["voice_status"] not in {"illustrative", "agent", "user"}:
            raise ValueError(f"{cid}.voice_status must be illustrative, agent or user")
        if card.get("voice_status") == "illustrative" and raw["status"] != "draft":
            raise ValueError("illustrative cards must remain in a draft brief")
        if "case" in card:
            case = card["case"]
            if card["kind"] != "project" or not isinstance(case, dict):
                raise ValueError(f"{cid}.case requires a project and an object")
            for key in ("problem", "decision", "artifact", "verification", "next_test"):
                text(case.get(key), f"{cid}.case.{key}")
            if case.get("project_status") not in {"proposed", "prototype", "implemented", "unknown"}:
                raise ValueError(f"{cid}.case.project_status must be proposed, prototype, implemented or unknown")
            if case.get("evidence_status") not in {"not-run", "partial", "checked"}:
                raise ValueError(f"{cid}.case.evidence_status must be not-run, partial or checked")
        sources(card.get("sources"), f"{cid}.sources")
        diagram(card.get("diagram"), f"{cid}.diagram")
    posts = raw.get("posts", [])
    if not isinstance(posts, list):
        raise ValueError("posts must be a list")
    for post in posts:
        text(post, "post")
    return raw
