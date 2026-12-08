"""`design_check.py system`: drift, contrast, version and documentation checks for the bundle."""
import re
import subprocess

from design_lint import lint_text
from design_tokens import (BUNDLE, CVD, CVD_PAIRS, DECORATIVE, HEX, PAIRS, QUIET, REBINDINGS, TEXT, TEXT_ROLES,
                           TOKENS, VERSION_DOCS, colors, contrast, cvd_errors, font_files, fonts, hex6, radii, token)


def frontmatter(text):
    block = text.split("---", 2)[1]
    values, section = {}, None
    for line in block.splitlines():
        if re.match(r"^\w", line):
            section = line.split(":")[0]
        m = re.match(r'^\s{2}"?([\w-]+)"?:\s*"(.+)"$', line)
        if m and section:
            values[(section, m.group(1))] = m.group(2)
        m = re.match(r'^\s{2}([\w-]+):\s*$', line)
        if m and section in ("typography", "components"):
            role = m.group(1)
        m = re.match(r'^\s{4}(\w+):\s*"?([^"]+?)"?$', line)
        if m and section == "components":
            values[("component", role, m.group(1))] = m.group(2)
        m = re.match(r'^\s{4}(\w+):\s*"?([^"]+?)"?$', line)
        if m and section == "typography":
            if m.group(1) == "fontFamily":
                values.setdefault(("fontFamily", None), set()).add(m.group(2).split(",")[0].strip())
                values[("type", role, "family")] = m.group(2).split(",")[0].strip()
            else:
                values[("type", role, m.group(1))] = m.group(2)
    return values


def semver(text):
    return tuple(int(x) for x in text.split("."))


def doc_errors(version):
    errors = []
    tops = re.findall(r"^## (\d+\.\d+\.\d+)", (BUNDLE / "CHANGELOG.md").read_text(), re.M)
    if not tops or tops[0] != version:
        errors.append(f"CHANGELOG top entry {tops[:1]} != VERSION {version}")
    if any(semver(a) <= semver(b) for a, b in zip(tops, tops[1:])):
        errors.append("CHANGELOG versions are not strictly decreasing; VERSION went backwards or repeated")
    head = subprocess.run(["git", "-C", str(BUNDLE), "show", "HEAD:./VERSION"], capture_output=True, text=True)
    if head.returncode == 0 and re.fullmatch(r"\d+\.\d+\.\d+", head.stdout.strip()) and \
            semver(version) < semver(head.stdout.strip()):
        errors.append(f"VERSION {version} is below the committed {head.stdout.strip()}")
    docs = [p for pattern in VERSION_DOCS for p in sorted(BUNDLE.glob(pattern))]
    ref_headings = {}
    for path in docs:
        name, text = path.relative_to(BUNDLE).as_posix(), path.read_text()
        # Any version number except a pinned dependency (==1.63.0) must be the current one.
        for found in re.findall(r"(?<![=\d.])(?<!==)v?(\d+\.\d+\.\d+)(?![\d.]*\d)", text):
            if found != version:
                errors.append(f"{name} names version {found}, VERSION is {version}")
        if path.suffix != ".md":
            continue
        headings = [h.strip() for h in re.findall(r"^#+ (.+)$", text, re.M)]
        for heading in headings:
            month = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
            dated = (r"(?:·|\(|\bv|\s)\s*\d+\.\d+(?:\.\d+)?\)?\s*$|\d{4}[-/]\d{1,2}[-/]\d{1,2}|\b" + month + r" \d{1,2}\b|"
                     r"\b\d{1,2} " + month + r"\b|\bround \d+|\b(?:patch|update|changes|correction)s?\b")
            if re.search(dated, heading, re.I):
                errors.append(f"{name}: dated patch heading {heading!r}; fold it into the current rule")
        def topic(h):
            words = re.sub(r"[^a-z ]", "", h.lower().replace("colour", "color")).split()
            return " ".join(re.sub(r"s$", "", w) for w in words if w not in ("rule", "rules", "note", "notes", "guide"))
        lower = [topic(h) for h in headings]
        for heading in sorted({h for h in lower if lower.count(h) > 1}):
            errors.append(f"{name}: duplicated heading {heading!r}")
        if name.startswith("references/"):
            for heading in set(lower):
                ref_headings.setdefault(heading, []).append(name)
    for heading, names in sorted(ref_headings.items()):
        if len(names) > 1 and not heading.startswith("#"):
            errors.append(f"heading {heading!r} appears in {', '.join(names)}; keep one current rule per topic")
    floor = {k: v["$value"]["value"] for k, v in TOKENS["feed"].items()}
    rules = (BUNDLE / "references/design.md").read_text()
    if floor["label-floor"] < 14 or floor["point-floor"] < floor["label-floor"] * 2:
        errors.append(f"feed floors {floor} are below the 14px label size or the 2x headline ratio")
    for key in ("label-floor", "point-floor", "content-width-min"):
        if f"{floor[key]}px" not in rules:
            errors.append(f"references/design.md does not state feed.{key} = {floor[key]}px")
    for sentence in re.split(r"(?<=[.!?])\s+", rules):
        if re.search(r"(?i)\b(?:label|caption|tick|axis|text|type)", sentence) and "canvas" not in sentence:
            for found in re.findall(r"\b(\d+(?:\.\d+)?)\s?px\b", sentence):
                if float(found) < floor["label-floor"]:
                    errors.append(f"references/design.md allows {found}px text: {sentence[:80]!r}")
    for word, key in (("labels", "label-floor"), ("point", "point-floor")):
        for found in re.findall(word + r"[^.]{0,40}?at least (\d+)px", rules):
            if int(found) != floor[key]:
                errors.append(f"references/design.md says {word} at least {found}px; feed.{key} is {floor[key]}px")
    return errors


def token_doc_errors():
    errors = []
    front = frontmatter((BUNDLE / "DESIGN.md").read_text())
    expected = {("colors", k): v["$value"] for k, v in TOKENS["color"].items()}
    expected.update({("colors", f"chart-{k}"): v["$value"] for k, v in TOKENS["chart"].items()})
    for (section, name), value in expected.items():
        if hex6(front.get((section, name), "")) != hex6(value):
            errors.append(f"DESIGN.md {section}.{name} {front.get((section, name))!r} != token {value}")
    dims = lambda group: {k: f'{v["$value"]["value"]}{v["$value"]["unit"]}' for k, v in TOKENS[group].items()}
    for section, group in (("rounded", "radius"), ("spacing", "space")):
        documented = {k[1]: v for k, v in front.items() if len(k) == 2 and k[0] == section}
        tokens = dims(group)
        for name in documented.keys() | tokens.keys():
            if (section, name) == ("rounded", "flat") and documented.get(name) == "0":
                continue
            if documented.get(name) != tokens.get(name):
                errors.append(f"DESIGN.md {section}.{name} {documented.get(name)!r} != token {tokens.get(name)!r}")
    text = (BUNDLE / "DESIGN.md").read_text()
    f = {k: v["$value"]["value"] for k, v in TOKENS["format"].items()}
    sizes = lambda name: f"({f[name + '-headline']}px / {f[name + '-body']}px / {f[name + '-caption']}px)"
    for name in ("landscape", "square", "portrait"):
        if sizes(name) not in text:
            errors.append(f"DESIGN.md Layout does not state {name} sizes {sizes(name)} from format tokens")
    def largest(role):
        return max(float(x) for x in re.findall(r"([\d.]+)px", TOKENS["type"][role]["$value"]["fontSize"]))
    order = ["personal-name", "display", "headline", "body", "label"]
    if any(largest(a) <= largest(b) for a, b in zip(order, order[1:])):
        errors.append(f"type roles out of order: {[(r, largest(r)) for r in order]}")
    block = text.split("---", 2)[1].split("components:", 1)[-1]
    for ref in re.findall(r"\{([\w-]+)\.([\w-]+)\}", block):
        if not ((ref[0], ref[1]) in front or (ref[0] == "spacing" and ("spacing", ref[1]) in front)):
            errors.append(f"DESIGN.md components reference {{{ref[0]}.{ref[1]}}}, which is not defined")
    if HEX.search(block):
        errors.append("DESIGN.md components use a literal colour; reference {colors.*}")
    resolve = lambda ref: front.get(tuple(ref.strip("{}").split(".", 1))) if ref and ref.startswith("{") else None
    for (kind, name, key), value in [(k, v) for k, v in front.items() if len(k) == 3]:
        if kind == "component" and key == "textColor":
            bg = resolve(front.get(("component", name, "backgroundColor")))
            fg = resolve(value)
            if bg and fg and contrast(hex6(fg), hex6(bg)) < TEXT:
                errors.append(f"DESIGN.md component {name}: text on background is {contrast(hex6(fg), hex6(bg)):.2f}:1")
    for role, entry in TOKENS["type"].items():
        expected = TOKENS["font"][entry["$value"]["fontFamily"].strip("{}").split(".")[1]]["$value"][0]
        if front.get(("type", role, "family"), expected) != expected:
            errors.append(f"DESIGN.md typography.{role} uses {front.get(('type', role, 'family'))!r}; token is {expected!r}")
    families = {e["$value"][0] for e in TOKENS["font"].values()}
    for family in front.get(("fontFamily", None), set()) - families:
        errors.append(f"DESIGN.md typography uses {family!r}, not a token family")
    for role, entry in TOKENS["type"].items():
        for field, value in entry["$value"].items():
            if field != "fontFamily" and front.get(("type", role, field)) != str(value):
                errors.append(f"DESIGN.md typography.{role}.{field} {front.get(('type', role, field))!r} != token {value!r}")
    return errors


def css_errors():
    errors = []
    css = (BUNDLE / "assets/components.css").read_text()
    for query in ("prefers-contrast:more", "forced-colors:active"):
        if f"@media ({query})" not in css:
            errors.append(f"components.css lacks the @media ({query}) block")
    for role in TOKENS["type"]:
        if role != "code" and f"var(--type-{role}-size)" not in css:
            errors.append(f"components.css does not read --type-{role}-size")
    for name in TOKENS["format"]:
        if f"var(--format-{name})" not in css:
            errors.append(f"components.css does not read --format-{name}")
    flat = re.sub(r"\s+", " ", css)
    for literal in re.findall(r"font(?:-size)?\s*:\s*[^;}]*?\b\d+(?:\.\d+)?(?:px|rem|em|pt)\b[^;}]*", flat):
        errors.append(f"components.css has a literal type size {literal!r}; use var(--size-*) or var(--type-*)")
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", flat):
        for prop, group, role in re.findall(r"(?<![\w-])(color|fill)\s*:\s*var\(--(color|chart)-([\w-]+)\)", body):
            text_rule = prop == "color" or re.search(r"\btext\b", selector)
            if text_rule and (group == "chart" or role not in TEXT_ROLES):
                errors.append(f"components.css {selector.strip()[:40]} draws text in --{group}-{role}, not a text role")
    if re.search(r"font-family\s*:\s*(?!var\(--font-|inherit)", flat):
        errors.append("components.css names a font; use var(--font-*)")
    contrast_block = re.search(r"@media \(prefers-contrast:more\)\{:root\{([^}]*)\}\}", css)
    if not contrast_block or "--color-secondary:var(--color-ink)" not in contrast_block.group(1):
        errors.append("prefers-contrast:more block must raise --color-secondary to ink")
    forced = re.search(r"@media \(forced-colors:active\)\{(.*?)\}\}", css)
    if not forced or "forced-color-adjust:none" not in forced.group(1):
        errors.append("forced-colors block must keep chart marks with forced-color-adjust:none")
    for name, target in re.findall(r"--color-([\w-]+)\s*:\s*var\(--color-([\w-]+)\)", css):
        if (name, target) not in REBINDINGS:
            errors.append(f"components.css rebinds --color-{name} to --color-{target}; not an approved rebinding")
    outside = re.sub(r"@media \(prefers-contrast:more\)\{:root\{[^}]*\}\}", "", css)
    for name, value in re.findall(r"(--(?:color|chart|type|font|radius|space|feed)-[\w-]+)\s*:\s*([^;}]+)", outside):
        if not re.fullmatch(r"var\(--(?:color|chart|type|font|radius|space|feed)-[\w-]+\)", value.strip()):
            errors.append(f"components.css sets {name} to {value.strip()!r}; rebind only to another token")
    if re.search(r"font-family:\s*['\"]", css):  # design-lint: allow checker pattern text
        errors.append("components.css names a font; use var(--font-*)")
    if re.search(r"border-radius:\s*[1-9][\d.]*(?:px|rem|em)", css):  # design-lint: allow checker pattern text
        errors.append("components.css hard-codes a radius; use var(--radius-*)")
    args = (colors(), fonts(), font_files(), radii())
    for path in [BUNDLE / "assets/components.css", BUNDLE / "assets/editorial-fonts.css", BUNDLE / "assets/style-guide.html",
                 *sorted((BUNDLE / "scripts").glob("*.py"))]:
        errors += [f"{path.relative_to(BUNDLE)}:{e}" for e in lint_text(path.read_text(errors="ignore"), *args,
                                                                         suffix=path.suffix)]
    return errors


EXHIBIT_WORDS = {"hero": r"hero (\d+)", "hero-long": r"hero \d+,? (?:\(|or )(\d+)", "title": r"title (\d+)", "units": r"units (\d+)",
                 "value": r"values(?: on marks)? (\d+)", "label": r"labels (\d+)", "small": r"small (\d+)", "stamp": r"stamp (\d+)"}


def identity_errors():
    """4.0 drift: the exhibit scale as documented, the font files the scripts load, and Anton described as 3.x only."""
    errors = []
    for doc in ("DESIGN.md", "references/design.md", "references/checks.md"):
        lines = [ln for ln in (BUNDLE / doc).read_text().splitlines() if re.search(r"title \d+", ln) and re.search(r"stamp \d+", ln)]
        if not lines:
            errors.append(f"{doc} no longer states the exhibit type scale")
        for line in lines:
            for name, pattern in EXHIBIT_WORDS.items():
                found = re.search(pattern, line)
                if not found or int(found.group(1)) != TOKENS["exhibit"][name]["$value"]["value"]:
                    errors.append(f"{doc} exhibit {name} {found and found.group(1)!r} != token "
                                  f"{TOKENS['exhibit'][name]['$value']['value']}")
    fonts = BUNDLE / "assets/fonts"
    for name in sorted({n for s in (BUNDLE / "scripts").glob("*.py") for n in re.findall(r"[\w-]+\.ttf", s.read_text())}):
        if not (fonts / name).exists():
            errors.append(f"scripts load assets/fonts/{name}, which is missing")
    for doc in ["DESIGN.md", "SKILL.md", "assets/fonts/SOURCES.md"] + [f"references/{p.name}" for p in (BUNDLE / "references").glob("*.md")]:
        for sentence in re.split(r"(?<=[.!?])\s+", (BUNDLE / doc).read_text()):
            if "Anton" in sentence and ("3.x" not in sentence or ((fonts / "Anton-Regular.ttf").exists() and "removed" in sentence)):
                errors.append(f"{doc}: Anton is the retired 3.x face (kept only for released 3.x cards): {sentence.strip()[:80]!r}")
    return errors


def system():
    version = (BUNDLE / "VERSION").read_text().strip()
    errors = doc_errors(version) + token_doc_errors() + css_errors() + cvd_errors() + identity_errors()
    covered = {p for pair in PAIRS for p in pair[:2]} | {p for pair in QUIET + CVD_PAIRS for p in pair} | DECORATIVE
    for group in ("color", "chart"):
        for name in TOKENS[group]:
            if f"{group}.{name}" not in covered:
                errors.append(f"{group}.{name} has no contrast, CVD or decorative role in design_check.py")
    canary = lint_text(".a{color:red;font-family:Papyrus}", colors(), fonts(), font_files(), radii(), suffix=".css")  # design-lint: allow self-test canary
    if len(canary) < 2:
        errors.append("design_lint self-test failed: a known-bad snippet passed lint")
    for fg, bg, minimum in PAIRS:
        ratio = contrast(hex6(token(fg)), hex6(token(bg)))
        if ratio < minimum:
            errors.append(f"contrast {fg} on {bg} {ratio:.2f}:1 < {minimum}:1")
    for fg, bg in QUIET:
        ratio = contrast(hex6(token(fg)), hex6(token(bg)))
        if not 1.2 <= ratio < 4.5:
            errors.append(f"decorative {fg} on {bg} {ratio:.2f}:1 should be visible but quiet (1.2 to 4.5)")
    for error in errors:
        print(error)
    print(f"rahil-design@{version}: {len(PAIRS)} contrast pairs, {len(CVD_PAIRS)} pairs x {len(CVD)} CVD simulations, "
          f"{len(colors())} colours, {'FAIL' if errors else 'ok'} ({len(errors)} errors)")
    return bool(errors)
