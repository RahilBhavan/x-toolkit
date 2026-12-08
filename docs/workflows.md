# X workflow map

## Personal desk

The [X Desk playbook](../desk/AGENTS.md) describes the active personal workflow. Start in Orbit to choose a made post or review the quick drafts. Use sources and observed dates for every numeric claim. Use the Grok routine to find current conversations, read the original sources, and confirm the facts before keeping an angle. After Rahil publishes a post, record its X URL in the live desk so the scorecard can count it.

The three lane systems are Du Bois, Isotype, and Munich-72. The [lane rules](../desk/cards/RULES.md) govern cards about Bitcoin, tokenization, and AI engineering. For the five registered series and Build Notes, use the evidence-first Poster frames in the [visual route](../.agents/skills/x-post-production/references/x-visual-route.md). The [series design archive](https://github.com/RahilBhavan/x-series-design) holds the earlier six-series visuals. Review the exact image with its copy and sources before using it.

For publication reviews, use the [post packet format](../.agents/skills/x-post-production/references/packet.md) and the [editorial rubric](../.agents/skills/x-post-production/references/rubric.md). The local [post checker](../.agents/skills/x-post-production/scripts/check_post.py) validates the packet. The [post guard](../scripts/hooks/x_post_guard.py) is the hook implementation used by the hub. This repo also includes an X-only Git hook. Enable it in a fresh clone with `git config core.hooksPath .githooks`.

## Canonical repos and services

| Source | What it owns |
| --- | --- |
| [x-series](https://github.com/RahilBhavan/x-series) | Live desk, post bank, card inputs, approved references, sprint plan, and timer configuration |
| [Operations hub](https://github.com/RahilBhavan/main) | Orbit X Desk UI, content package approvals, T3 content connector, advice inbox, and publication receipts |
| [Review Panel](https://github.com/RahilBhavan/review-panel) | Upcoming post reviews and lane poster exports |
| [Proof Desk](https://github.com/RahilBhavan/proof-desk) | Project and signal scouting, reusable research briefs, and candidate exhibits |
| [dat-accretion](https://github.com/RahilBhavan/dat-accretion) | Treasury calculations and framing for data-backed posts |
| [Strategy 8-K Ledger](https://github.com/RahilBhavan/strategy-8k-ledger) · [Ask Filings](https://github.com/RahilBhavan/strategy-ask-filings) | Public filing tools and reproducible treasury source material |

The five registered series have separate project repos. [Behind the Asset](https://github.com/RahilBhavan/x-behind-the-asset), [Built for the Job](https://github.com/RahilBhavan/x-built-for-the-job), [Break the Model](https://github.com/RahilBhavan/x-break-the-model), [Paper to Playground](https://github.com/RahilBhavan/x-paper-to-playground), and [Can You Run It?](https://github.com/RahilBhavan/x-can-you-run-it) each own their examples and source history.

## Running the tools

- **Standalone commands.** Use the README examples for the desk CLI, synthetic cards, copy preflight, and Poster form selection. Save local output under `build/`. The repo includes [post packet tests](../.agents/skills/x-post-production/tests/test_packets.py), [growth script tests](../.agents/skills/x-growth/tests/test_scripts.py), and [desk voice tests](../desk/tests/test_voice_human.py).
- **Live X Desk.** The local snapshot includes the desk code, timer definitions, Grok prompts, and model adapters. Use the canonical desk for the actual bank, batches, T3 Tots and Grok delivery, and publication records. The demo config starts with project suggestions and equity lookups disabled. Its bank and private settings are local to the checkout.
- **Grok and Orbit.** Use the [T3-first handoff](../.agents/skills/grokbot-handoff/SKILL.md#t3-first-handoff) in the hub for the connector, delivery, and receipts. Its Mac setup and return scripts require the paired environment. The weekly pack's live plan, schedule writes, and full release tests also depend on the hub.
- **Strategy.** Start with the owning account skill. The factory turns public EDGAR disclosures into facts, candidate posts, checked visuals, and a review queue. The software workflow uses its own brand rules. Both need the original operating inputs for a live run.
- **Research.** The [craft loop](../.agents/skills/craft-research-loop/SKILL.md) uses the hub's research ledger and original notes. The [X growth research snapshot](research/x-growth-best-practices-20261014.md) and [pinned ranker notes](../.agents/skills/x-growth/references/ranking-signals.md) record their source dates.

## Snapshot provenance

Compiled on December 8, 2026. The source baselines were operations hub `43b14ee3a84e7897cf94ccf3d7168ae4a2862d49` and x-series `a13e228ab4a00e920608d0c6981ca6e3811f741a`. The snapshot takes current working copies of the selected files, including local edits and additions. The clone-specific changes are the desk demo configuration, relative path handling, an X-only pre-commit entry point, and use of the running Python environment for Firefox. Original runbooks may refer to paths or dependencies in their source workspace. Licensed fonts retain their bundled notices.
