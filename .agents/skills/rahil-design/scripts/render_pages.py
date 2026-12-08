"""Explainer, website, scene and style-guide pages for the Rahil design renderer."""
import json

from render_brief import BUNDLE, PRESETS
from render_markup import document, draw, esc


def source_block(entries):
    if not entries:
        return ""
    links = ''.join(f'<li><a href="{esc(s["url"])}">{esc(s["title"])}</a>'
                    + (f' · observed {esc(s["observed_at"])}' if s.get("observed_at") else '') + '</li>' for s in entries)
    return f'<div class="sources">Sources<ul>{links}</ul></div>'


def figure(card):
    if card["diagram"]["type"] == "none":
        return f'<p class="caption">{esc(card["caption"])}</p>'
    return f'<figure class="figure">{draw(card)}<figcaption>{esc(card["caption"])}</figcaption></figure>'


def paragraphs(value):
    return ''.join(f'<p>{esc(p)}</p>' for p in value.split("\n\n") if p.strip())


def notice(brief):
    if brief["voice_status"] == "illustrative":
        return '<p class="notice">Example notebook. The learning notes and project scenarios below are illustrative drafts.</p>'
    if brief["voice_status"] == "agent":
        return '<p class="notice">Agent-drafted from project evidence. Review the wording before publication.</p>'
    return f'<p class="status">{esc(brief["status"].title())} · publication is separate from this local artifact.</p>'


def provenance(card, brief):
    voice = card.get("voice_status", brief["voice_status"])
    return {"illustrative": "Illustrative specimen", "agent": "Agent-drafted from evidence", "user": "User-authored"}[voice]


def case_status(card):
    case = card.get("case")
    if not case:
        return '<p class="case-status">Project status not recorded · verification scope not recorded</p>'
    project = {"proposed": "Proposed", "prototype": "Prototype", "implemented": "Implemented within stated scope", "unknown": "Project status unknown"}[case["project_status"]]
    evidence = {"not-run": "Checks not run", "partial": "Partial verification", "checked": "Checked within stated scope"}[case["evidence_status"]]
    return f'<p class="case-status"><span>{project}</span><span>{evidence}</span></p>'


def case_fields(card):
    return '<dl class="case-facts">' + ''.join(
        f'<div><dt>{label}</dt><dd>{paragraphs(card["case"][key])}</dd></div>'
        for key, label in (("problem", "Problem"), ("decision", "Decision"), ("artifact", "Artifact"), ("verification", "Verification"), ("next_test", "Next test"))) + '</dl>'


def story(card, brief=None):
    series = f'<p class="issue-line">{esc(card["series"])}</p>' if card.get("series") else ''
    origin = f'<p class="meta">{provenance(card, brief)} · {esc(brief["status"])} wording</p>' if brief else ''
    content = (case_status(card) + '<div class="case-layout">' + case_fields(card) + '<div class="case-artifact">' + figure(card) + '</div></div>') if card.get("case") else f'<div class="body">{paragraphs(card["body"])}</div>{figure(card)}'
    return (f'<section class="story" id="{card["id"]}">{series}<h2>{esc(card["title"])}</h2>{origin}'
            + content
            + (f'<p class="question">{esc(card["question"])}</p>' if card.get("question") else '')
            + (f'<pre class="code"><code>{esc(card["code"])}</code></pre>' if card.get("code") else '')
            + source_block(card["sources"]) + '</section>')


def header(links):
    return '<header class="site-header"><a class="brand" href="index.html">Rahil Bhavan</a><nav class="nav" aria-label="Main">' + links + '</nav></header>'


def explainer(brief):
    body = ('<a class="skip" href="#content">Skip to content</a><div class="page">'
            + header('<a href="index.html">Notebook</a><a href="#sources">Sources</a>')
            + f'<main id="content"><div class="hero"><h1>{esc(brief["title"])}</h1><p>{esc(brief["summary"])}</p></div>'
            + notice(brief) + ''.join(story(c, brief) for c in brief["cards"])
            + '<section class="story" id="sources"><h2>Where this starts</h2>'
            + (source_block(brief["sources"]) or ('<p>Public references are still being prepared for this draft. Claims retain their stated evidence limits.</p>' if brief['voice_status'] == 'agent' else '<p>These are conceptual examples. Add public source references when adapting them to real research or project results.</p>'))
            + '</section></main><footer class="footer">Rahil design ' + esc((BUNDLE / "VERSION").read_text().strip()) + '</footer></div>')
    return document(brief["title"], body)


FILTER_SCRIPT = '''<script>
(()=>{
const controls=document.getElementById('filters'), entries=[...document.querySelectorAll('.entry[data-kind]')];
const buttons=[...controls.querySelectorAll('[data-filter]')], search=document.getElementById('note-search');
let selected='all';
function update(){
 const query=search.value.trim().toLocaleLowerCase();let count=0;
 entries.forEach(entry=>{entry.hidden=(selected!=='all'&&entry.dataset.kind!==selected)||!entry.textContent.toLocaleLowerCase().includes(query);if(!entry.hidden)count++;});
 buttons.forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.filter===selected)));
 document.getElementById('empty').hidden=count>0;
 document.getElementById('filter-status').textContent=count+' of '+entries.length+' entries shown';
}
function recover(){entries.forEach(entry=>entry.hidden=false);controls.hidden=true;document.getElementById('empty').hidden=true;document.getElementById('filter-error').hidden=false;document.getElementById('filter-status').textContent='All entries shown';}
function safely(action){try{action();update();}catch(error){recover();}}
try{
 buttons.forEach(button=>button.addEventListener('click',()=>safely(()=>{selected=button.dataset.filter;})));
 search.addEventListener('input',()=>safely(()=>{}));
 document.getElementById('reset-filters').addEventListener('click',()=>safely(()=>{selected='all';search.value='';search.focus();}));
 update();controls.hidden=false;
}catch(error){recover();}
})();</script>'''


def website(brief):
    entries = ''.join(f'<article class="entry" data-kind="{c["kind"]}"><p class="meta">{esc(c.get("series", "Learning notes"))} · {provenance(c, brief)} · {esc(brief["status"])} wording</p><h3><a href="artefact.html#{c["id"]}">{esc(c["title"])}</a></h3>'
                      + (case_status(c) if c["kind"] == "project" else '')
                      + f'<p>{esc(c.get("export_body", c["body"]))}</p></article>' for c in brief["cards"])
    filters = '<div id="filters" hidden><div class="field"><label for="note-search">Find a note or project</label><input type="search" id="note-search" placeholder="Search this brief" aria-controls="note-list"></div><div class="filters" role="group" aria-label="Filter notes">' + ''.join(
        f'<button type="button" data-filter="{value}" aria-controls="note-list" aria-pressed="{"true" if value == "all" else "false"}">{label}</button>'
        for value, label in (("all", "All"), ("note", "Notes"), ("project", "Projects"), ("question", "Questions"), ("correction", "Corrections"))) + '<button type="button" id="reset-filters">Reset search and filters</button></div></div>'
    project_cards = [c for c in brief["cards"] if c["kind"] == "project"]
    project_text = '<p class="section-intro">Read the problem, the choice and what the artifact can actually prove. Wording review and project verification are separate.</p>'
    projects = ''.join(f'<article class="project-case"><p class="meta">{esc(c.get("series", "Build Notes"))} · {provenance(c, brief)} · {esc(brief["status"])} wording</p><h3>{esc(c["title"])}</h3>'
                     + case_status(c)
                     + ('<div class="case-layout">' + case_fields(c) + '<div class="case-artifact">' + figure(c) + '</div></div>' if c.get("case") else '<p>' + esc(c["body"]) + '</p><p class="meta">Case details have not been recorded. The note retains its stated evidence limits.</p>')
                     + source_block(c["sources"]) + f'<a class="read-link" href="artefact.html#{c["id"]}">Open this project note</a></article>' for c in project_cards)
    if not projects:
        projects = '<p class="empty">No project cases in this brief yet. <a href="#notes">Explore the notes and questions</a>.</p>'
    featured = brief['cards'][0]
    feature = (f'<aside class="featured" aria-label="Featured learning note"><p class="meta">{provenance(featured, brief)}</p><h2><a href="artefact.html#{featured["id"]}">{esc(featured["title"])}</a></h2>' + figure(featured) + '</aside>')
    body = ('<a class="skip" href="#content">Skip to content</a><div class="page">'
            + header('<a href="#notes">Notes</a><a href="#projects">Projects</a><a href="#about">About</a>')
            + '<main id="content"><section class="hero site-hero"><h1 class="personal-name">Rahil Bhavan</h1><div class="hero-copy"><h2>' + esc(brief['title']) + '</h2><p>' + esc(brief['summary']) + '</p><a class="read-link" href="#projects">Explore project cases</a><a class="read-link secondary-link" href="#notes">Read the build notes</a></div>' + feature + '</section>'
            + notice(brief) + '<section id="projects" class="story"><h2>Project cases</h2>' + project_text + projects + '</section>'
            + '<section id="notes" class="story"><h2>Questions and attempts</h2>' + filters
            + '<noscript><p class="notice">Search and filters need JavaScript. All notes are shown below.</p></noscript>'
            + '<p class="error" id="filter-error" hidden>Search could not update. All notes are shown below; open a note to keep reading.</p>'
            + f'<p class="meta" id="filter-status" role="status" aria-live="polite">{len(brief["cards"])} entries shown</p><div class="note-list" id="note-list">' + entries
            + '</div><p class="empty" id="empty" hidden>No matching notes. Use Reset search and filters to show all entries.</p></section>'
            + '<section id="about" class="story"><h2>About</h2><p>Research, projects and notes across engineering, AI and finance.</p></section></main>'
            + '<footer class="footer">Local website starter · Rahil design ' + esc((BUNDLE / "VERSION").read_text().strip()) + '</footer></div>')
    return document("Rahil Bhavan · learning notebook", body, script=FILTER_SCRIPT)


def scene(brief, card, preset, space):
    width, height = PRESETS[preset]
    voice = card.get("voice_status", brief["voice_status"])
    # Post images carry no tagline or approval-status footer; illustrative scenes keep their label.
    footer = '<div class="scene-footer"><span>Illustrative draft</span></div>' if voice == "illustrative" else ''
    source_titles = ', '.join(s["title"] for s in card["sources"])
    caption_card = dict(card)
    if source_titles:
        caption_card["caption"] += f" Source: {source_titles}."
    body = (f'<main class="scene" id="scene-{card["id"]}"><div class="scene-heading"><div class="signature"><span>Rahil Bhavan</span><span>{esc(card.get("series", "Learning notes"))}</span></div>'
            f'<h1>{esc(card.get("export_title", card["title"]))}</h1><p class="scene-body">{esc(card.get("export_body", card["body"]))}</p></div>'
            + figure(caption_card) + footer + '</main>')
    return document(card["title"], body, f':root{{--export-width:{width}px;--export-height:{height}px}}', f'export {preset} space-{space}')


def style_guide(brief):
    tokens = json.loads((BUNDLE / "assets/tokens.json").read_text())["color"]
    case_example = {"id": "case-specimen", "kind": "project", "title": "Keep an unfinished case useful.",
                    "body": "Illustrative case.", "voice_status": "illustrative", "sources": [],
                    "diagram": {"type": "none"}, "caption": "Illustrative: no real artifact or outcome is asserted.",
                    "case": {"project_status": "proposed", "evidence_status": "not-run",
                             "problem": "The input is incomplete.", "decision": "Preserve the gap before comparing results.",
                             "artifact": "Unavailable. There is no download link to invent.",
                             "verification": "Checks not run. Wording review does not prove implementation.",
                             "next_test": "Supply a bounded input and record the comparison."}}
    swatches = ''.join(f'<div class="swatch"><div class="chip" style="background:var(--color-{esc(k)})"></div><strong>{esc(k)}</strong><p class="meta">{esc(v["$value"])}</p></div>' for k, v in tokens.items())
    body = ('<div class="page">' + header('<a href="#type">Type</a><a href="#components">Components</a><a href="#states">States</a>')
            + '<main><div class="hero"><h1>Rahil Bhavan Research</h1><p>Shared components for questions, projects and ideas that are still taking shape.</p></div>'
            + '<p class="notice">The component examples below are illustrative.</p>'
            + '<section class="guide-section"><h2>Color roles</h2><div class="swatches">' + swatches + '</div></section>'
            + '<section class="guide-section" id="type"><h2>Type and reading</h2><p>Archivo carries headlines and titles. IBM Plex Sans carries long explanations and controls, and IBM Plex Mono carries figures in tables and comparisons. All are embedded locally with their licenses.</p><h3>A question can be enough.</h3><p>Space above a section separates ideas; close spacing within a figure keeps the mechanism and its explanation together.</p></section>'
            + '<section id="components" class="guide-section"><h2>Ideas made visible</h2>' + story(case_example, {"voice_status": "illustrative", "status": "draft"})
            + ''.join(story(c, brief) for c in brief["cards"])
            + '<section class="story"><h2>A source and a code excerpt</h2><p>A source line supports a claim without becoming decoration.</p>'
            + source_block([{"title": "IBM Plex source and license", "url": "https://github.com/IBM/plex", "observed_at": "2026-10-11"}])
            + '<pre class="code"><code>if operation_id in completed:\n    return completed[operation_id]\n# Conceptual pseudocode, not a complete recovery design.</code></pre></section></section>'
            + '<section id="states" class="guide-section"><h2>Working states</h2><p>These are component specimens, not a connected publishing form.</p>'
            + '<div class="filters"><button class="primary" type="button" id="preview-button">Show draft preview</button><button disabled>Publish unavailable</button></div><p id="preview-status" role="status">No preview requested.</p>'
            + '<div class="field"><label for="sample-title">Draft title</label><input id="sample-title" aria-invalid="true" aria-describedby="title-error" value=""><p class="error" id="title-error">Add a title before saving this draft.</p></div>'
            + '<p class="empty">No corrections yet. A future correction can link the earlier understanding and the evidence that changed it.</p>'
            + '<figure class="figure"><figcaption>Light figure interaction specimen: <a href="#type">Read the type rules</a>. Select this text to inspect yellow with dark ink.</figcaption><button type="button" aria-pressed="true">Selected specimen</button></figure>'
            + '<details><summary>Long text and source treatment</summary><p>Sources and long identifiers wrap rather than widening the page. Keep unknowns visible. An unavailable artifact remains unavailable.</p>'
            + '<p><a href="https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html">https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html</a></p></details></section>'
            + '</main><footer class="footer">Rahil design ' + esc((BUNDLE / 'VERSION').read_text().strip()) + ' · no publication controls connected.</footer></div>')
    script = '''<script>document.getElementById('preview-button').addEventListener('click',()=>{document.getElementById('preview-status').textContent='Draft preview shown. Nothing was published.'});document.getElementById('sample-title').addEventListener('input',event=>{const empty=!event.target.value.trim();event.target.setAttribute('aria-invalid',String(empty));document.getElementById('title-error').hidden=!empty;});</script>'''
    return document("Rahil design · component guide", body, script=script)
