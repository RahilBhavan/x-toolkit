# Proof Desk: plan for a post engine built on what Rahil makes and what the market does

Status: **in build, October 27, 2026.** Rahil said "do all of this", so the recommended defaults for D1–D6 were applied (see section 11). Code: `~/projects/proof-desk`. Hub changes sit on branches stacked on PR #78 for line-by-line review.

## 1. What already exists (do not rebuild)

About two-thirds of the request already runs in this hub. The new project feeds it; it does not replace it.

| Need | Already owned by |
| --- | --- |
| Identity, voice, tokens, renderer, design checks | `rahil-design` 3.11.0 ("A student trynna learn", charcoal/white/yellow, Anton + Plex) |
| Tweet rules and deterministic preflight | `x-growth` (`preflight.py`, ranking weights, hard limits), dat-accretion `framing.md` (facts, never verdicts) |
| Evidence → copy → visual → review packet | `x-post-production` (packet, rubric, one blind A/B challenger, one repair) |
| Weekly 14-slot batch, slots, packaging | `x-weekly-pack`, `docs/specs/x-series-by-target.md` (six series) |
| Daily delivery to the Mac, alarms | `daily_posts.py`, `docs/run-daily-posts.md` |
| Metrics, x-normal, edits-become-rules | `x-growth` measurement and learning loop |
| Chart integrity | `present-data`, `tufte-graphics`, `dataviz` |

**What is missing**, and what Proof Desk adds:

1. **A build feed.** Today episodes are planned by hand. Nothing turns a commit, merged PR, finished chart or test result into a post candidate.
2. **A news radar.** Nothing watches crypto, RWA/tokenization, equities, AI engineering or FPGA sources and asks "can Rahil add a check to this?"
3. **Rules as data.** Tweet and diagram rules are spread across six skills in prose. There is no single versioned rule registry that every check cites by ID.
4. **A diagram grammar.** Charts are well governed. Non-chart diagrams (flows, mechanisms, block diagrams) have no fixed type list.
5. **A rule-evolution loop.** The learning loop records edits. Nothing proposes a rule change, tests it and retires rules that never matter.

## 2. What we take from Kem / Glitch Cat Club

Sources: [glitchcatclub.com](https://www.glitchcatclub.com/) (fetched Oct 27), Kem's *Your Own Design System* and *Loop Lego* field notes ([review](../research/articles/your-own-design-system.md), [review](../research/articles/loop-lego.md)), and the `artefact` skill in [Glitch-Cat-Club/insta-glitch](https://github.com/Glitch-Cat-Club/insta-glitch) (no license file: adapt ideas, copy no code). No Kem X account was found; the club posts on YouTube, Twitch, Kick and Skool. So this adapts his **system**, not his tweets.

| Kem does | Rahil's adaptation |
| --- | --- |
| Four labelled stream types: Live build, Debug, Pivot, Teardown | Four **post kinds** (section 4). Every post declares one. |
| Plain values line: "Real tools, no hype." "Practice, not outcomes." | One house line. Proposal: **"Receipts, not takes."** (D1) |
| "Field Notes": numbered, illustrated, practitioner guides | Monthly **Field Notes** explainer, 5–9 cards, from the month's best build (rahil-design explainer format) |
| Rules live in files; content generation may not add CSS | Rule registry + diagram grammar as files; drafting may not invent new styles |
| Card claim is a full sentence; captions are distinct; colour only for meaning | Adopted as diagram rules DG-1..DG-4 |
| Writing: short sentences, say it directly, no "not X, it's Y", never invent a point the author didn't make | Adopted as soft rules T-S1..T-S4 |
| Reference → build → compare → lock for a new look | The identity loop (L6) for any change to the look |
| Loop Lego: work in → something beyond the worker checks it → checked work out | The shape of every loop below |

**Not taken:** British spelling (Rahil uses American), the glitch/cat aesthetic, the banner-per-reply ritual, caption text as scene identity (use stable IDs), mandatory approval pauses on routine posts.

## 3. Identity

Keep "A student trynna learn." Make it sharper with one positioning sentence (proposal, D1):

> **I build small tools to check big claims about Bitcoin and ETH treasuries, tokenized assets, AI systems and chips. I post what I find, what broke and what I got wrong.**

Why this works for the targets: Strategy and BitMine see per-share checks; Coinbase sees RWA/onchain checks; AI/FDE teams see evals and failure reports; PM teams see the user problem and metric; FPGA/hardware teams see dataflow and timing work. Every lane shares one move: **a claim, a check, a number, a limit.**

Identity rules (all versioned in the registry):

- **ID-1 No angle, no post.** A news item becomes a candidate only if Rahil has an artifact, number, recomputation or test to add. Otherwise it is reading, not posting.
- **ID-2 Facts, never verdicts.** `framing.md` wins over growth tactics, in every lane including equities.
- **ID-3 Real scope only.** Toy, simulation, local prototype or production: say which.
- **ID-4 Failures are content.** Debug and Pivot posts are first-class, not filler.
- **ID-5 One look.** rahil-design owns the look. Proof Desk never ships its own palette.

## 4. Post kinds (from Kem's four stream types)

| Kind | Trigger | Shape | Visual |
| --- | --- | --- | --- |
| **BUILD** | Merged PR, finished chart, release, passing eval | What I built → the one number it produced → the limit | Screenshot, chart or diagram of the artifact |
| **DEBUG** | Failing test, bug fix, a wrong result found | What broke → why → the fix or the open question | Before/after or flow diagram |
| **PIVOT** | Earlier post or belief contradicted by new evidence | What I thought → what changed my mind → revised view | Before/after |
| **TEARDOWN** | News event in a lane (filing, launch, earnings, paper) | The claim → my check against the primary source → what holds, what doesn't | Comparison table or mechanism diagram |
| **FIELD NOTES** (monthly) | Best BUILD/TEARDOWN of the month | 5–9 card explainer, one claim per card | Full explainer + optional X card set |

Kinds map onto the existing six series; they do not add slots. A TEARDOWN of a BitMine 8-K is an ETH per Share episode. A BUILD from filing-research-assistant is an Eval Log episode.

## 5. Topic lanes and radar sources

All sources are candidates. Each must be exercised before the lane is called connected.

| Lane | Primary sources (free, read-only) | Rahil's existing angle |
| --- | --- | --- |
| BTC/ETH treasuries | SEC EDGAR filings feed for MSTR, BMNR, MARA; company IR pages | dat-accretion, mara-credit-case |
| RWA / tokenization | DefiLlama API, issuer pages (Ondo, BlackRock BUIDL), Base/Coinbase blogs, onchain RPC | spine, x402-exception-desk, coin-revenue-bridge |
| Equities ("regular stocks") | EDGAR 10-Q/10-K/8-K for a short watchlist; earnings dates from IR | filing-research-assistant, financial-metrics-analyst |
| AI engineering | Anthropic/OpenAI/Google changelogs, arXiv cs.CL/cs.LG listings, Hacker News front page | Eval Log projects, Orbit agents |
| FPGA / hardware (D2) | AMD/Xilinx and Altera release notes, arXiv cs.AR, conference proceedings (FPGA, FCCM) | **None public yet.** Needs a build first. |
| PM | Product launches in the lanes above | Spec It write-ups |

Trends on X come only through Grok Bot's existing advice channel. Proof Desk never scrapes X.

## 6. The rule registry (the "expert system")

An expert system is a knowledge base, an inference step and an explanation. Here:

- **Knowledge base:** `.agents/skills/x-post-production/rules/registry.json` in this hub, beside the checks that enforce it (Proof Desk reads it; it does not own it). One rule per entry: `id`, `statement`, `kind` (hard = script, soft = rubric judge), `applies_to` (post kind, lane, medium), `check` (function name or rubric prompt), `why` (source or past failure), `added`, `evidence` (posts it changed), `status` (active/trial/retired).
- **Inference:** a router picks lane → kind → format → diagram type, then runs hard rules (scripts) and soft rules (one judge call with the rubric).
- **Explanation:** every FAIL names the rule ID and the offending span. Every pass writes receipts into the existing `post-review.json` packet.

First step is **migration, not invention**: lift the word lists and limits already in `preflight.py`, `framing.md`, the x-post-production rubric and rahil-design voice into the registry, then have those scripts read it. Existing behaviour must not change (golden tests on last month's packages).

### Tweet rules (seed set)

Hard (scripted): **T-H1** no em dashes; **T-H2** no verdict/forecast/investment words; **T-H3** every figure has a source and date, else `[NEEDS SOURCE]` fails; **T-H4** at most one @mention, hashtag and cashtag; **T-H5** links go in reply 1; **T-H6** no run of 6+ words from someone else's post; **T-H7** no near-duplicate of the last 30 posts; **T-H8** post 1 within length band for its kind.

Soft (judged): **T-S1** opening names the specific thing (a portion, a balance, a gate), not a career label; **T-S2** one mechanism, visible in a source; **T-S3** the qualification that changes the claim sits beside it; **T-S4** no "not X, it's Y"; **T-S5** short sentences, ordinary words, friend/swap/proof tests pass; **T-S6** closes the thought; a question only if it is factual.

### Diagram grammar

Every diagram answers one question and is one of eight types. No ninth type without the identity loop.

| Type | Question it answers | Typical lane |
| --- | --- | --- |
| Flow | How does it move? | RWA settlement, agent pipeline |
| Before/after | What changed? | DEBUG, PIVOT |
| Per-unit ratio | How much per share/token? | Treasuries |
| Break-even | Where does it flip? | Treasuries, yield |
| Stack | What is it made of? | Tokenized fund structure |
| Timeline | When did what happen? | Filings, maturities |
| Comparison table | Which one differs, and where? | TEARDOWN |
| Block diagram | What processes the data, in what order? | FPGA, AI systems |

Diagram rules: **DG-1** title is a full-sentence claim; **DG-2** caption is one distinct sentence; **DG-3** yellow marks the one highlight only; **DG-4** colour only for meaning; **DG-5** text clears the 18 px floor in a 360 px feed; **DG-6** stable IDs, never captions, as identity; **DG-7** numbers in the image equal numbers in the post and alt; **DG-8** charts also pass present-data, tufte-graphics and dataviz. Existing tools enforce most of these (`design_check.py`, `inspect_render.py`, `check_figure.py`). The visual stays **design review pending** until Rahil's gate passes.

## 7. The loops

Each loop is Loop Lego's shape: work in, an independent check, checked work out. All obey the hub's limits: **one challenger, one shared repair, at most 6 subagents**, Sonnet for search/summaries and Opus only for judging.

| Loop | Cadence | In → check → out | Stops when |
| --- | --- | --- | --- |
| **L1 Radar** | Daily 07:00 (D4) | Lane sources → dedupe by source ID, score lane fit, apply ID-1 → `signals` with an angle or "read only" | All sources fetched or marked failed |
| **L2 Build feed** | Daily, plus on merge | Public repo events, hub task completions, `exports/charts` → extract "what changed + measured number + limit" → `signals` | Every event has a disposition |
| **L3 Draft** | Per accepted signal | Brief → draft → hard rules → one blind A/B challenger (two orders, truth veto) → packet | Pass, or one repair then hold with rule IDs |
| **L4 Diagram** | Per packet with a visual | Grammar pick → render via rahil-design → phone-width and integrity checks → one repair | Checks pass (still review pending) or hold |
| **L5 Learning** | Weekly, in the existing review | Metrics (x-normal) + Rahil's edits + Grok reviews → rule proposals with evidence | Rahil accepts, trials or rejects each |
| **L6 Identity** | Monthly or on request | Kem's reference → build → compare → lock for any look/voice change | Locked version or no change |

L5 detail, so rules get better instead of just longer:

1. Every diff between a package and the published post is a labelled example.
2. Cluster examples; a cluster of 3+ with one cause becomes a **proposed rule** with the examples attached.
3. Accepted rules start as `trial` for two cycles. A trial rule that never fires, or fires without changing outcomes, is retired.
4. Rules may never loosen `framing.md` or the hard limits.

## 8. Data shape

```
Signal (source_id, lane, kind_hint, url, observed_at, hash)
  → Angle (signal_id, rahil_artifact, check_to_run, verdict: post | read_only)
  → Brief (angle_id, reader, one_point, post_kind, diagram_type)
  → Packet (existing x-post-production post-review.json)
  → Slot (existing x-weekly-pack schedule)
  → Receipt (published URL, by Rahil or Grok Bot)
  → Metrics → Rule proposals
```

Proof Desk stores signals, angles, briefs and rule history. It writes packets in the existing contract and hands them to x-weekly-pack. Duplicate signals reuse their ID; reruns never create duplicate packets.

## 9. Build order (small vertical slices)

| Phase | Slice | Done when (checked on real data) |
| --- | --- | --- |
| P0 | Decisions D1–D6 | Rahil answers |
| P1 | Rule registry; `preflight.py` reads it | All existing tests pass; last month's packages get identical verdicts; every FAIL prints a rule ID |
| P2 | Build feed for 3 public repos | 7 days of real events, each with a disposition; rerun creates no duplicates |
| P3 | Radar for 2 lanes (EDGAR treasuries, DefiLlama RWA) | Catches the next real BitMine Monday 8-K within one run; failed fetch is visible, not empty |
| P4 | Angle → brief → L3 draft into a packet | 5 packets reach `check_post.py` with receipts; at least one correctly rejected under ID-1 |
| P5 | Diagram grammar: flow, before/after, block diagram templates | Each renders and passes DG checks at 360 px; one used in a real packet |
| P6 | L5 rule proposals | First weekly review produces proposals with attached examples |
| P7 | AI-eng and FPGA lanes; monthly Field Notes | Per D2; first Field Notes explainer reviewed by Rahil |

Proposed home: a new repo `RahilBhavan/proof-desk` (D3) for the registry, radar, build feed and briefs. Posting stays in this hub. Recurring jobs are added only after Rahil approves them (D4).

## 10. Outcome and stopping condition

- **Desired change:** more verified contact from target companies, without lowering truth or design standards.
- **Scoreboard (existing):** target-company contacts, follows per 1,000 impressions, median x-normal by post kind.
- **Independent check:** the existing weekly review, by post kind and lane, after 48 hours.
- **Stop or cut:** if a lane yields no posted packet in 4 weeks, pause it. If Proof Desk candidates do no better than hand-planned episodes after 4 weekly reviews, keep the registry and drop the radar.
- **Rahil's time:** about 15 minutes on Sunday to accept candidates, 10 minutes a week for rule proposals. Replies stay his, by hand.

## 11. Decisions for Rahil

Applied defaults (Oct 27, change any by saying so): D1 accepted as written. D2 FPGA lane reads only until a public FPGA build exists; equities watchlist MSTR, BMNR, MARA, COIN, AMD, NVDA. D3 separate repo. D4 daily 07:00 run installed as a user timer. D5 existing slots only. D6 DEBUG and PIVOT allowed.

- **D1** House line and positioning sentence: accept "Receipts, not takes" and section 3, or edit.
- **D2** FPGA and equities: AI infra/CUDA and the systems/embedded repos were retired from posting on October 12. Is FPGA back as a lane? If so, it needs a public build before it gets posts. Equities: which tickers?
- **D3** Separate repo, or a module inside this hub?
- **D4** Recurring jobs: approve L1/L2 daily runs (proposed 07:00, before the existing 07:45 job)?
- **D5** Does Proof Desk feed the existing 14 slots only, or is it allowed to propose slot changes?
- **D6** Kinds: are DEBUG and PIVOT posts OK publicly (posting your own mistakes)?
