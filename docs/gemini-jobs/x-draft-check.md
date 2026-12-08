# X Draft Check Runbook (Daily Gemini 3.8 Flash Job)

Daily automated pre-review check of staged X post drafts in `exports/content-studio/outbox/` before Rahil reviews them.

## 1. Operating Rules & Constraints

- **Strict Read-Only Verification**: Never edit `post.md`, never package for Grok Bot (`python -m hub.content_handoff package ...`), and never post or schedule anything to X.
- **No Hub API Mutations**: Never POST to the local hub service on port 8791.
- **Never Commit to Git**: Other agents run concurrently; leave git repository state untouched.
- **No External Messaging**: Do not send messages, replies, or notifications.
- **No Folder-Specific Logic**: Helper scripts and procedures must apply identically across all outbox folders without folder-specific branching.
- **Truth Rules**: Trace every number, percentage, dollar figure, and factual claim to sources within the folder (`notes.md`, `brief.json`, `links.txt`, or project artifacts). If any number or claim lacks a backing source in the folder, flag it explicitly as `UNSOURCED: "<exact phrase>"`.

---

## 2. Workflow Steps

### Step 1: Discover Pending Drafts

Find which outbox folders need checking (folders dated today or later that have no check file yet, or whose `post.md` sha256 changed since the last check):

```bash
python3 scripts/x_draft_check.py list --as-of $(date +%Y-%m-%d)
```

*(Use `--json` for machine-readable output including folder dates, SHAs, and change reasons).*

If the command outputs nothing, no drafts need checking. Stop and report "No drafts require checking as of `<date>`".

---

### Step 2: Perform Four-Pillar Check on Each Draft

For each pending folder `exports/content-studio/outbox/<date>-<slug>/`, inspect `post.md`, `brief.json`, `notes.md`, media assets, and any scripts in the folder. Evaluate against four pillars:

#### Pillar (a): Factual Claims & Number Provenance
1. Extract every factual claim, number, percentage, dollar amount, duration, and date across:
   - Main post
   - Alternates (A, B, etc.)
   - Thread posts (2/4, 3/4, 4/4)
   - Toggle or other conditional variants
2. Trace each item to a concrete source in the folder:
   - `notes.md` (recompute logs, snapshot tables, gas formulas, drift analysis)
   - `brief.json` (metadata, sources list, diagram specifications)
   - `links.txt` or cited repository code / PRs
3. If an item cannot be verified from folder evidence, flag it as:
   `UNSOURCED: "<exact phrase>"`
4. Verify freshness: note whether the figures are pinned to a specific snapshot date and whether a recompute on posting day is required.

#### Pillar (b): X-Growth Algorithmic Checks
Run the algorithmic verification scripts from `.agents/skills/x-growth/`:

1. **Character Counts & Text Rules (`preflight.py`)**:
   ```bash
   # Check thread or package from brief.json
   python3 .agents/skills/x-growth/scripts/preflight.py --draft-review exports/content-studio/outbox/<folder>/brief.json

   # Check individual alternates or posts
   python3 .agents/skills/x-growth/scripts/preflight.py --draft-review --text "<post text>"
   ```
   - Verify thread length (2 to 4 posts; post 1 makes sense standalone).
   - Check link placement (links belong in first self-reply or post 4/4; post 1 root link only if recorded as a link test).
   - Check that any cashtag refers to the subject.

2. **Algorithm Weights Check (`check_weights.py`)**:
   ```bash
   python3 .agents/skills/x-growth/scripts/check_weights.py
   ```
   Paste the output in the check report to confirm ranker weights match pinned defaults.

3. **Media & Assets Check**:
   - Check cards and clips in `media/`: phone readability at ~390px, contrast, zero-based axes, single accent color, and matching numbers between text and media.
   - Verify alt text is provided for every image and clip.

#### Pillar (c): Dat-Accretion Framing Rules
Check strict adherence to `framing.md` guidelines:
- **Facts, never verdicts**: Never describe a decision or outcome as right, smart, costly, good, or bad. State the mechanism and the measured per-share or break-even effect.
- **No investment or forecast language**: No words like `buy`, `sell`, `undervalued`, `overvalued`, `opportunity`, `cheap`, `expensive`, `smart`, `costly`, `bullish`, `bearish`, `price target`, `moon`, `guaranteed`.
- **No em dashes**: Em dashes (`—`) are strictly forbidden; use parentheses, colons, or periods.
- **No adjectives on numbers**: Keep numbers plain and unadorned.
- **Headlines & titles**: State what is measured in plain words; never carry a verdict.

#### Pillar (d): Series & Slot Alignment
Cross-check against `docs/specs/x-series-by-target.md` and active schedule plans:
- Confirm the series matches one of the six approved internship-target series:
  - Sat Math (Strategy)
  - Wei Math (BitMine)
  - Receipts (Coinbase)
  - Requested (Coinbase, AI/FDE, PM)
  - Held Out (AI Engineering / FDE)
  - One Lever (Product Management, Frontend)
  - Old names, renamed Oct 28, 2026: Sats per Share, ETH per Share, Onchain Receipts, Eval Log, Spec It and Drag the Number. Flag drafts for slots on or after Nov 2, 2026 that use them; earlier slots keep the old names.
- Verify schedule slot: from Nov 2, 2026 a morning anchor (09:30 weekdays / 10:30 weekends Detroit) uses its weekday's series: Mon Sat Math, Tue Wei Math, Wed Receipts, Thu Requested, Fri Held Out, Sat One Lever, Sun Receipts. Evening notes (18:00 weekdays / 17:00 weekends) may use any series.
- Verify author availability: ensure scheduled time allows Rahil a 2-hour reply window for the new-author lift.

---

### Step 3: Write Check Report

Write `exports/content-studio/outbox/<folder>/check-<date>.md` with:
- **Header**: Folder, target series, planned slot, post SHA-256, and check date.
- **Verdict**: Exactly `ready` (can be reviewed by Rahil as-is) or `fix-first` (action required before Rahil reviews or approves).
- **Top Fix**: The single highest-priority fix or prerequisite.
- **Section 1: Factual Claims & Provenance Trace**: Table of every claim/number, source reference, and any `UNSOURCED` flags.
- **Section 2: X-Growth Script Checks**: Raw output of `preflight.py` and `check_weights.py`, character counts, media alt text verification.
- **Section 3: Framing Verification**: Explicit pass/fail on forbidden words, em dashes, adjectives on numbers, and headline framing.
- **Section 4: Series & Slot Plan Match**: Mapping to the approved target series, planned slot, and active schedule.
- **Exact Fixes Required**: Numbered list of concrete fixes required before publication.

---

### Step 4: Record Completed Check

Record the check in the `.checked.json` state file:

```bash
python3 scripts/x_draft_check.py record exports/content-studio/outbox/<folder> \
  --check-file check-<date>.md \
  --verdict <ready|fix-first> \
  --top-fix "<description of top fix>"
```

This ensures idempotency: subsequent runs of `list` will ignore this folder until `post.md` changes.

---

## 3. Verification

1. Verify check report exists:
   ```bash
   ls -la exports/content-studio/outbox/<folder>/check-<date>.md
   ```
2. Verify state recording:
   ```bash
   python3 scripts/x_draft_check.py status
   ```
3. Verify idempotency:
   ```bash
   python3 scripts/x_draft_check.py list --as-of $(date +%Y-%m-%d)
   # Must return 0 folders
   ```
