# X Toolkit

Rahil Bhavan's working kit for [@Bhavanzim](https://x.com/Bhavanzim). Use it to find the workflow you need, prepare sourced posts, make cards, review drafts, and learn from posts that reached X.

## Start here

| Job | Where to start |
| --- | --- |
| Prepare today's Bitcoin, tokenization, and AI engineering posts | [X Desk](desk/AGENTS.md) · [CLI](desk/desk.py) · [workflow map](docs/workflows.md) |
| Turn a source or a checked result into a post or thread | [Post production](.agents/skills/x-post-production/SKILL.md) · [reader value review](docs/specs/x-post-production.md#reader-value-review-for-personal-x-posts) |
| Check copy, alt text, ranking claims, or weekly metrics | [X Growth](.agents/skills/x-growth/SKILL.md) · [metrics template](.agents/skills/x-growth/templates/weekly-log.csv) |
| Make a lane card | [Lane Cards](.agents/skills/lane-cards/SKILL.md) · [card rules](desk/cards/RULES.md) · [card climb](desk/tools/CARD-CLIMB.md) |
| Make a registered series card or a Build Notes exhibit | [X visual routing](.agents/skills/x-post-production/references/x-visual-route.md) · [Poster renderer](tools/series_showcase/RUNBOOK.md) |
| Find a source, improve a chart, or review a visual | [Present Data](.agents/skills/present-data/SKILL.md) · [Tufte Graphics](.agents/skills/tufte-graphics/SKILL.md) · [Dataviz](.agents/skills/dataviz/SKILL.md) · [Rahil Design](.agents/skills/rahil-design/SKILL.md) · [Craft Research](.agents/skills/craft-research-loop/SKILL.md) |
| Scout conversations or hand off a draft | [X Desk Grok routine](desk/grok/X-DESK-ROUTINE.md) · [Grok handoff skill and templates](.agents/skills/grokbot-handoff/) |
| Look up the earlier six-series and weekly pack workflows | [Series index](series/) · [Weekly Pack](.agents/skills/x-weekly-pack/SKILL.md) · [cadence decision](docs/specs/x-weekly-pack.md) |
| Work on Strategy's client accounts | [Treasury social](.agents/skills/strategy-treasury-social/SKILL.md) · [Treasury factory](.agents/skills/strategy-treasury-factory/SKILL.md) · [Software social](.agents/skills/strategy-software-social/SKILL.md) · [Post and card review loop](.agents/skills/strategy-post-loop/SKILL.md) |

For the active personal workflow, open **Orbit → Work → X Desk**. The three-lane sprint runs through December 24, 2026. The target is one made post and four quick posts or replies by 21:00 Eastern. Rahil publishes and records the links. Check the live desk for the schedule and current drafts.

## Try it locally

Use Python 3.11 or newer and run these from the repo root.

```sh
python3 desk/desk.py --help
python3 desk/desk.py today --date 2026-12-08
python3 .agents/skills/x-growth/scripts/preflight.py --text 'A filing can report a purchase date separately from its settlement date.'
python3 -m tools.series_showcase choose tools/series_showcase/samples/asset-redeem-days.json --theme poster
```

Install Playwright and Firefox to render the synthetic lane card. The Poster renderer uses Chromium for its image exports.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install playwright
.venv/bin/python -m playwright install firefox
.venv/bin/python desk/desk.py card ai-999 --style d:dubois2 --out build/demo
```

Swap the style for `d:isotype2` or `d:munich2` to compare how each system draws the same data. The demo take in `desk/bank/ai.md` is synthetic.

## Sources and setup

The [workflow map](docs/workflows.md) links the original repos and identifies which commands require live services. [Sources](sources.tsv) records the original path of each copied file. The live banks, draft exports, logs, analytics, recipient lists, webhook settings, and client deliverables stay with their existing owners. This checkout contains a small local demo and source snapshots for reference or reuse.
