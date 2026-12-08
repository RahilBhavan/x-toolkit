"""Versioned artifact output, locking and media export for the Rahil design renderer."""
from datetime import datetime, timezone
import json
import os
import shutil
import subprocess

from render_brief import BUNDLE, PRESETS, canonical, digest
from render_markup import font_licenses
from render_pages import explainer, scene, website


def system_fingerprint():
    # The renderer is render.py plus its render_*.py sibling modules.
    paths = [BUNDLE / "VERSION"] + sorted((BUNDLE / "scripts").glob("render*.py"))
    paths += sorted((BUNDLE / "assets").rglob("*"))
    paths += sorted((BUNDLE / "references").glob("*.md"))
    # The generated gallery is an output, not an input to the system revision.
    parts = [(str(p.relative_to(BUNDLE)), digest(p.read_bytes())) for p in paths
             if p.is_file() and p.name != "style-guide.html"]
    return digest(canonical(parts).encode())



def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def file_hashes(root):
    return {str(p.relative_to(root)): digest(p.read_bytes()) for p in sorted(root.rglob("*"))
            if p.is_file() and p.name not in {"manifest.json", ".render.lock"} and not p.name.endswith(".tmp")}


def media_export(root, brief, cards, options):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise ValueError("Media needs Playwright. Run this command with uv run --with playwright==1.63.0.") from exc
    browser_executable = shutil.which(options["chromium"]) if options["chromium"] else None
    if options["chromium"] and not browser_executable:
        raise ValueError("The requested Chromium executable was not found. Correct --chromium or use the installed Playwright browser.")
    if options["video"] and not shutil.which("ffmpeg"):
        raise ValueError("Video needs ffmpeg on PATH; HTML and still-only output remain available.")
    width, height = PRESETS[options["preset"]]
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=browser_executable)
        try:
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            # Everything is local/embedded: unexpected network requests fail closed.
            page.route("http://**/*", lambda route: route.abort())
            page.route("https://**/*", lambda route: route.abort())
            for card in cards:
                cid = card["id"]
                page.goto((root / "scenes" / f"{cid}.html").as_uri())
                page.evaluate("document.fonts.ready")
                fit = page.evaluate('''() => {
const elements=[...document.querySelectorAll('.scene>*')];
const bounds=document.querySelector('.scene').getBoundingClientRect();
const bad=elements.filter(e=>{const r=e.getBoundingClientRect();const glyphTolerance=e.tagName==='H1'?12:2;return r.bottom>bounds.bottom-20||r.right>bounds.right||e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+glyphTolerance}).map(e=>e.tagName);
return {width:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,bad};}''')
                if fit["bad"] or fit["width"] > width or fit["height"] > height:
                    raise ValueError(f"Scene {cid} overflows {options['preset']}. Shorten export_title/export_body/caption or split the card.")
                png = root / "images" / f"{cid}-{options['preset']}.png"
                png.parent.mkdir(exist_ok=True)
                page.screenshot(path=str(png), animations="disabled")
                if options["video"]:
                    video_dir = root / "reel"
                    video_dir.mkdir(exist_ok=True)
                    target = video_dir / f"{cid}-{options['preset']}.mp4"
                    if options["motion"] == "none":
                        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-i", str(png), "-t", str(options["hold"]), "-r", "30", "-an", "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)]
                        subprocess.run(command, check=True, timeout=180)
                    else:
                        # Stream exactly 60 deterministic frames, then hold the last frame.
                        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-vcodec", "png", "-framerate", "30", "-i", "pipe:0", "-vf", f"tpad=stop_mode=clone:stop_duration={options['hold']-2}", "-t", str(options["hold"]), "-an", "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)]
                        with subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE) as encoder:
                            try:
                                for frame in range(60):
                                    page.evaluate('''frame => document.querySelectorAll('[data-stage]').forEach(e=>{
const start=Number(e.dataset.stage)*.25;
const alpha=Math.min(1,Math.max(.22,(frame/30-start)/.55));
e.querySelectorAll('rect').forEach(shape=>shape.style.fillOpacity=alpha);
})''', frame)
                                    encoder.stdin.write(page.screenshot())
                                encoder.stdin.close()
                                result = encoder.wait(timeout=180)
                                if result:
                                    raise ValueError(f"Video encoding failed for scene {cid}")
                            except BaseException:
                                encoder.kill()
                                raise
                    # Extract actual decoded frames, rather than relabeling a still.
                    for label_time, time in (("start", 0), ("middle", options["hold"] / 2), ("end", options["hold"] - 1 / 30)):
                        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(time), "-i", str(target), "-frames:v", "1", str(video_dir / f"{cid}-{label_time}.png")], check=True, timeout=60)
        finally:
            browser.close()


def acquire_lock(path):
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        try:
            pid = int(path.read_text())
            os.kill(pid, 0)
        except ProcessLookupError:
            path.unlink()
            return acquire_lock(path)
        except (ValueError, PermissionError):
            raise ValueError("Render lock cannot be verified; inspect .render.lock before retrying")
        raise ValueError("This revision is already rendering; wait for that run instead of duplicating it")
    with os.fdopen(fd, "w") as lock:
        lock.write(str(os.getpid()))


def build(brief, output, options):
    by_id = {c["id"]: c for c in brief["cards"]}
    selection = options["cards"] or list(by_id)
    if len(set(selection)) != len(selection) or any(cid not in by_id for cid in selection):
        raise ValueError("--cards must name distinct existing card IDs")
    chosen = [by_id[cid] for cid in selection]
    system_hash = system_fingerprint()
    content_hash = digest(canonical(brief).encode())
    revision = digest(canonical({"brief": brief, "system": system_hash, "export": options}).encode())[:16]
    root = (output / brief["id"] / revision).resolve()
    root.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "manifest.json"
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text())
        if existing.get("render_state") == "complete" and existing.get("files") == file_hashes(root):
            return root, True
    lock = root / ".render.lock"
    acquire_lock(lock)
    manifest = {"artifact_id": brief["id"], "revision": revision,
                "system_version": (BUNDLE / "VERSION").read_text().strip(),
                "system_hash": system_hash, "content_hash": content_hash,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "review_state": brief["status"], "voice_status": brief["voice_status"],
                "sources": brief["sources"], "card_ids": selection,
                "export": options, "render_state": "rendering"}
    try:
        write(manifest_path, json.dumps(manifest, indent=2, ensure_ascii=False))
        write(root / "artefact.html", explainer(brief))
        write(root / "index.html", website(brief))
        write(root / "brief.json", json.dumps(brief, indent=2, ensure_ascii=False))
        write(root / "FONT-LICENSE.txt", font_licenses())
        post_text = "# Post drafts\n\n" + ("Illustrative copy. Confirm personal framing before publication.\n\n" if brief["voice_status"] == "illustrative" else f"Status: {brief['status']}. Not published by this tool.\n\n")
        for i, post in enumerate(brief.get("posts", []), 1):
            post_text += f"## Draft {i}\n\n{post}\n\nCharacters (Python code points): {len(post)}. Platform limits not validated.\n\n"
        write(root / "posts.md", post_text)
        write(root / "alt-text.md", "# Figure descriptions\n\n" + '\n\n'.join(f"## {c['id']}\n\n{c['alt']}" for c in brief["cards"]))
        script = {"preset": options["preset"], "hold_seconds": options["hold"], "space": options["space"], "motion": options["motion"], "narration": "none", "scenes": [{"id": c["id"], "say": c.get("say", c.get("export_body", c["body"])), "caption": c["caption"], "alt": c["alt"]} for c in chosen]}
        write(root / "script.json", json.dumps(script, indent=2, ensure_ascii=False))
        for card in chosen:
            write(root / "scenes" / f"{card['id']}.html", scene(brief, card, options["preset"], options["space"]))
        if options["images"] or options["video"]:
            media_export(root, brief, chosen, options)
        manifest["render_state"] = "complete"
        manifest["files"] = file_hashes(root)
        write(manifest_path, json.dumps(manifest, indent=2, ensure_ascii=False))
        return root, False
    except BaseException:
        manifest["render_state"] = "incomplete"
        write(manifest_path, json.dumps(manifest, indent=2, ensure_ascii=False))
        raise
    finally:
        lock.unlink(missing_ok=True)
