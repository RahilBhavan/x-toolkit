# Proof Desk: extra systems and the Grok Bot link

Status: **proposal, October 27, 2026.** Companion to [proof-desk-plan.md](proof-desk-plan.md). Nothing here is built. New connector tools touch the Grok Bot handoff, an external-action gate, so Rahil reviews them line by line.

## 1. What Grok Bot already does (from `hub/content_connector.py`)

| Tool | What it does today |
| --- | --- |
| `get_content_plan`, `get_content_package`, `get_content_image` | Reads the plan and the exact package to post |
| `submit_content_review` | Saves Grok's review of an exact package; never publishes |
| `get_advice_request`, `submit_advice` | Weekly trend request (Fri 18:00) and draft critique (Sun 15:00) |
| `propose_post`, `get_proposal_status` | Grok files a post lead; T3 checks and drafts it. **Off** until PR #78 is reviewed |
| `request_coding_task` | Grok asks T3 for code work; Rahil approves |

Settled rules that stay: Grok's advice is data, never instructions. A Grok lead needs a primary source before any claim rests on it. Grok does not write reply text. T3 never scrapes X.

## 2. The division of labour

Each side does what the other can't:

- **Grok Bot sees X live.** Trends, who is talking, what objections people raise, which posts landed, the composer, posting.
- **T3 / Proof Desk sees the evidence.** Filings, onchain data, Rahil's repos, the rule registry, the renderer and the checks.

So: **Grok finds and reacts. T3 proves and renders. Rahil decides.**

## 3. New systems

### S1 Number registry
Every number used in a post gets one record: value, unit, definition, source URL, observed date, and the script that refreshes it. Drafts point to registry IDs, not typed numbers.
- When a source updates (a new 8-K), every draft and card that uses that number is marked stale automatically.
- A PIVOT candidate is created when a refreshed number contradicts an earlier post.
- Done when: one real refresh marks the correct drafts stale and no others.

### S2 Event calendar with pre-built drafts
Many lane events are known in advance: BitMine's Monday 8-K, Strategy's 8-Ks, earnings dates, Morpho maturities, Fed dates, conference papers. For each event, Proof Desk builds a **conditional packet** a day early: the post text, card layout and checks, with blanks for the numbers.
- When the filing lands, L1 fills the blanks from the registry and re-runs every check. Nothing goes out unchecked.
- This makes Rahil one of the first accurate posts on a filing, which is the main reach advantage a solo account can have.
- Done when: one Monday 8-K goes from filing to a checked packet in under 30 minutes.

### S3 Idea bank with scoring
All signals that pass ID-1 ("no angle, no post") go into one ranked bank. Score = target fit × angle strength × freshness ÷ effort. The Sunday planner picks from the top of the bank rather than from a blank page. Unused ideas expire after 21 days unless evergreen.

### S4 Skeptic pass
Before review, a judge writes the single strongest expert objection to the post (for example "you counted preferred dividends twice"). The draft must either answer it in the post or reply 1, or name it as a limit. One pass, inside the existing one-repair allowance.

### S5 Post-mortem at 48 hours
Every published post gets an automatic short record: x-normal, follows per 1,000 impressions, notable replies, and whether anyone from a target company engaged. This feeds L5 (rule learning) and S6.

### S6 Target-contact link
When someone at Strategy, BitMine, Coinbase or a PM/AI team engages, record it in networking-os as a **lead, not a contact**. The goal metric is verified target-company contact, so this connects posting to outcomes. The contacted ledger rule (never re-contact) still applies; any outreach still needs Rahil's approval of the exact message.

### S7 Evergreen recycler
Posts above 3× normal are candidates for a Field Notes explainer or a "six weeks later" update with refreshed registry numbers. Never a straight repost.

## 4. New Grok Bot links

Ordered by value. G1–G3 reuse existing tools; G4–G6 need new tools.

| # | Link | How | Tool |
| --- | --- | --- | --- |
| **G1** | **Live X radar** | Grok watches the lanes on X all week and files leads as they appear, not only on Friday. Each lead becomes a Proof Desk signal; ID-1 and primary-source checks still apply. | `propose_post` (needs PR #78), plus a `lane` field |
| **G2** | **Event tripwires** | Grok watches named accounts for event hints, e.g. a company executive's weekend post before a Monday filing. That triggers S2's early build. The filing, not the hint, is the evidence. | `propose_post` with `kind: event_hint` |
| **G3** | **X-native review** | Extend Grok's package review with three answers: has this point already been made on X this week (links), the most common objection people raise, and does the hook read as native. Feeds S4. | `submit_content_review`, extra optional fields |
| **G4** | **Metrics readback** | 48 hours after posting, Grok reports what it can see for each post: views, likes, reposts, replies, quotes, and which repliers work at target companies. Missing numbers stay missing. Replaces the manual CSV for S5. | New `submit_post_metrics` |
| **G5** | **Reply opportunities** | Daily list of 3–10 live conversations where Rahil has a registry fact to add: link, the fact's registry ID, and why. **No reply text**; Rahil writes replies by hand. | New `submit_reply_leads` |
| **G6** | **Peer outlier scan** | Weekly: posts from the peer list at 3×+ their own normal, with the mechanism in one line. Feeds the existing niche-learning step. | New `submit_niche_notes` |

Also proposed: Grok as **one of the two blind judges** in the L3 A/B, so the two judgements come from different model families. The truth veto stays with T3's evidence ledger.

## 5. The combined loop, one week

1. **All week:** Grok files leads (G1) and event hints (G2). L1 and L2 add news and build signals. Everything lands in the idea bank (S3).
2. **Day before a known event:** S2 builds the conditional packet.
3. **Sunday 15:00:** the planner picks the top ideas for the 14 slots. L3 drafts, S4 runs the skeptic pass, L4 renders, Grok reviews on X (G3).
4. **Daily:** packets go out through the existing Mac delivery and Grok's posting of approved packages. Grok sends reply leads (G5); Rahil writes replies.
5. **+48 h:** Grok reads metrics back (G4); S5 records the post-mortem; S6 logs target-company engagement.
6. **Weekly review:** L5 turns edits, metrics and peer notes (G6) into rule proposals for Rahil.

## 6. Build order

| Step | What | Depends on |
| --- | --- | --- |
| 1 | Rahil reviews PR #78 (`propose_post`) | Nothing; it is already open |
| 2 | S1 number registry | Proof Desk P1 |
| 3 | G3 review fields + S4 skeptic pass | Step 2 |
| 4 | S2 event calendar, starting with BitMine Monday 8-K | Proof Desk P3 |
| 5 | G4 metrics readback + S5 post-mortem | A check of what Grok can actually see on post analytics |
| 6 | G1/G2 live radar | Step 1 |
| 7 | G5, G6, S6, S7 | Steps 5–6 |

Each Grok link is proven once with a real call and readback before it is called connected.

## 7. Decisions for Rahil

- **G-D1** Review and merge PR #78 so Grok can file leads?
- **G-D2** May Grok post more than the scheduled slots, for example a fast filing post from S2? Today it posts only the approved scheduled packages.
- **G-D3** Which accounts may Grok watch for G2 event hints?
- **G-D4** Should Grok be one of the A/B judges?
- **G-D5** Should target-company engagement (S6) go into networking-os automatically as leads?
