"""AI-voice patterns that make a post read machine-written. Adapted from voice_gate_v3/v4/v5 in
poseljacob/Inkling-2-Mini-tweet-v5 (MIT, Nov 2026). Rules only: no model. violations(text) -> ['antithesis:not_x_its_y', ...].
New drafts with a violation are refused (inbox.preflight); bank and batch posts only get a warning."""
import re

ANTITHESIS = [
    ('not_x_its_y', r"\b(?:it(?:'s|’s| is)|that(?:'s|’s| is)|this is|they(?:'re|’re| are))\s+not\s+[^.!?\n]{2,65}[.,;:\n]+\s*(?:it(?:'s|’s| is)|that(?:'s|’s| is)|this is|they(?:'re|’re| are))\b"),
    ('is_not_x_it_is_y', r"\b(?:is|are|was|were)\s+not\s+[^.!?\n]{2,60}[.,;:\n]+\s*(?:it|they|this|that)(?:\s+(?:is|are|was|were)|(?:'s|’s|'re|’re))\b"),
    ('isnt_x_its_y', r"\b(?:isn't|isn’t|aren't|aren’t|wasn't|wasn’t|weren't|weren’t)\s+[^.!?\n]{2,65}[.,;:\n]+\s*(?:it(?:'s|’s| is| was)|they(?:'re|’re| are| were)|that(?:'s|’s| is| was))\b"),
    ('never_x_it_was_y', r"\b(?:was|were|is|are)\s+never\s+[^.!?\n]{2,55}[.,;:\n]+\s*(?:it(?:'s|’s| is| was)|they(?:'re|’re| are| were)|that(?:'s|’s| is| was))\b"),
    ('not_about_x_about_y', r"\bnot\s+(?:just\s+)?about\s+[^.!?\n]{2,55}[.,;:\n]+\s*(?:it(?:'s|’s| is)\s+)?about\b"),
    ('not_x_comma_its_y', r"\bnot\s+(?:a\s+|an\s+|the\s+)?[A-Za-z0-9\s-]{2,40},\s*(?:it(?:'s|’s| is)|but\s+(?:a|an|the|it))\b"),
    ('double_not_fragments', r"\bnot\s+[A-Za-z0-9\s-]{2,22}\.\s*not\s+[A-Za-z0-9\s-]{2,22}\."),
    ('not_because_because', r"\bnot\s+because\s+[^.!?\n]{3,55}[.,;\n]+\s*(?:it(?:'s|’s| is)\s+)?because\b"),
    ('less_x_more_y', r"\bless\s+(?:about\s+)?[A-Za-z0-9\s-]{2,30},\s*more\s+(?:about\s+)?[A-Za-z0-9\s-]{2,30}"),
    ('stop_x_start_y', r"\bstop\s+[^.!?\n]{3,45}[.,;\n]+\s*start\s+"),
    ('x_not_y_closer', r"(?:^|\n)[A-Z][^.!\n]{2,28}\.\s+Not\s+[^.!\n]{2,28}\.(?:\s*$|\n)"),
]
SLOP = [
    ('ai_buzzword', r"\b(?:revolutionize|game[- ]changer|tapestry|delve|seamlessly|unlock the power|supercharge|elevate your|in today's fast[- ]paced|paradigm shift|synergy)\b"),
    ('meta_preamble', r"^(?:here(?:'s| is) (?:a |the )?(?:draft|tweet|post)|sure[,!:]|certainly[,!:])"),
    ('emoji_spam', r"[1-9]️⃣|🚨|👇"),
    ('placeholder', r"@?\[(?:agent|link|name|company|handle|url|product|tool|insert)[^\]]*\]"),
]
COPYWRITER = [
    ('num1_reason', r"(?:^|\n)\s*the\s+#?1\s+(?:reason|mistake|thing|way)\b"),
    ('heres_how_why', r"(?:^|\n)\s*here(?:'s|’s| is)\s+(?:how|why|what|the\s+\d+[- ]step)\b"),
    ('what_if_pitch', r"(?:^|\n)\s*what\s+if\s+you\s+(?:could|gave|had|stopped|built)\b"),
    ('one_thing_in_common', r"\ball\s+have\s+one\s+thing\s+in\s+common\b"),
    ('takeaway_label', r"(?:^|\n)\s*(?:the\s+)?takeaway(?:\s+changed|\s*:|\s+is)\b"),
    ('let_that_sink', r"\b(?:let\s+that\s+sink\s+in|read\s+that\s+again|think\s+about\s+that)\b"),
    ('the_secret_is', r"(?:^|\n)\s*the\s+(?:secret|truth|reality)\s+(?:is|isn't|wasn't)\b"),
    ('why_because_qa', r"(?:^|\n)\s*why\?\s+because\b"),
    ('heres_how_to_do_it', r"\bhere(?:'s|’s| is)\s+how\s+to\s+do\s+it\b"),
    ('label_colon_line', r"(?:^|\n)\s*(?:fix|result|verdict|moral|lesson|tl;?dr)\s*:\s"),
    ('thats_it_closer', r"\bthat(?:'s|’s)\s+it\.\s*that(?:'s|’s)\s+the\b"),
    ('still_underrated_closer', r"\bis\s+still\s+underrated\.?\s*$"),
    ('not_a_closer', r"\bis\s+a\s+[a-z -]{2,24},\s*not\s+a\s+[a-z -]{2,24}\.?\s*$"),
]


def violations(text):
    t = (text or '').strip(); out = []
    for group, pats in (('antithesis', ANTITHESIS), ('slop', SLOP), ('ai_crutch', COPYWRITER)):
        for name, pat in pats:
            if re.search(pat, t, flags=re.I | re.M | re.S): out.append(f'{group}:{name}')
    return out
