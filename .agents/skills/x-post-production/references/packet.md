# Managed post packet v1

Keep private real artifacts under ignored `exports/x-posts/<stable-id>/`. The packet is a local review envelope, not a connector package or release record. Existing artifacts can be copied into it at their exact bytes; record the original pointer in source notes. Never put private source data in Git just to use the pre-commit hook.

## Start a draft

```bash
python .agents/skills/x-post-production/scripts/new_post.py exports/x-posts/example \
  --copy /path/to/draft.txt --account personal --producer actual-agent-or-person \
  --reader 'A learner comparing retry behavior' --takeaway 'A timeout does not prove the operation failed.'
```

This copies the draft, snapshots the current personal identity version/token hash and writes an incomplete manifest. It creates no claims, receipts or approvals. Read the output holds, supply evidence for actual assertions, and review the draft. The CLI refuses an existing directory. For Strategy pass `--identity-version` with the dated verified brand evidence; never substitute personal tokens.

## Manifest fields

`post-review.json` is an object with:

- `schema_version: 1`, stable `id`, `stage: "draft" | "review"`, actual `producer`, `account: "personal" | "strategy"`, `reader`, `takeaway`.
- `identity: {owner, version}`; owner is `rahil-design` or `strategy-software-social` according to account. Personal also includes `tokens_sha256` from its current tokens file. No identity changes through this envelope.
- `format: "text" | "thread" | "visual"`, `visual_kind: "none" | "numeric" | "diagram" | "screenshot" | "illustration" | "video"`. A visual thread uses `format: "visual"` and its canonical copy file contains root/replies. Other threads use `thread/none`.
- `claims`: list of `{kind, quantitative, statement, source, observed_at, basis, limit}`. Kinds: factual, numeric, personal, illustrative. `source` is an https URL or the path of a declared source artifact containing the actual excerpt/evidence. `observed_at` is ISO date/time. Every claim declares `quantitative: true | false`, independently of whether the evidence is illustrative, personal or factual. Every quantitative claim (including toy examples) additionally needs `unit`, `denominator`, `window`; the numeric kind requires quantitative true (write “not applicable: <reason>” when appropriate). `limit` may say “No additional limitation identified” only after actual checking. Empty claims are valid for genuine nonassertive questions; reviewers must catch omitted factual assertions.
- `artifacts`: list of `{role, path, sha256}`. Paths stay inside the packet; no traversal or symlinks to external files. One canonical `copy` file is required. Other roles: source, visual_source, media, alt, feed_360, feed_390. Visual drafts can start incomplete; reviewable visual packets need all five visual roles. Feed exports must be actual composites, not merely a renamed full-resolution image. Multiple assets in a thread can share the role; include every exact file.
- For uncertainty wording: `uncertainty: {basis, visible_in}`. State the actual method/assumption, not “error exists”; `visible_in` identifies the on-image annotation for visual packets. The checker detects common phrases; semantic review must catch other overclaims.
- `checks`, `reviews`: lists of relative receipt paths; may be empty during drafting. Extra producer/source metadata can be added and is included in the subject hash.

Refresh artifact hashes after edits, then rerun the checker. Its `subject_sha256` covers all manifest content and artifact hashes except `stage`, `checks`, `reviews`. Add receipts without changing that subject. Changed content, identity, media or provenance requires fresh receipts. Restoring exactly the reviewed content restores its identity; approval is still separate.

## Check receipts

Each JSON receipt has `role`, `subject_sha256`, `passed` (boolean), actual `command`, `evidence` (local output file), `evidence_sha256`. Capture the real command's output and outcome; don't write `passed: true` because a check is expected to pass.

Personal requires `preflight`; Strategy requires `client_copy` from its actual client checker/review procedure. Visuals additionally require `layout`, `palette`, `feed`; numeric visuals require `figure`; videos require `motion`. Existing tools produce their own outputs: preserve those files and wrap them in this receipt rather than changing their schema. A check output file is evidence for a human/reviewer to inspect; this checker does not authenticate a command or validate the report's underlying measurement.

## Independent review receipts

Each JSON receipt has `role: "sources" | "copy" | "visual"`, `subject_sha256`, actual `reviewer` identity (different from `producer`), `verdict: "pass" | "changes_requested" | "pending"`, `findings` (unresolved finding list), `evidence` (review text/raw output), `evidence_sha256`, and applicable `scores`.

A sourced packet requires sources and copy reviews; a nonassertive question requires copy review; a visual additionally requires visual review. One independent reviewer may perform multiple lenses, but its source and exact visual inspection must actually occur. Claims without recorded evidence remain a review veto even if structural checks pass.

Copy scores use `specific_opening`, `one_takeaway`, `concrete_mechanism`, `closed_payoff`, `fluent_voice`, `evidence_calibration`. Visual scores use `visual_contribution`, `feed_hierarchy`. Applicable scores are integers 4–5 with concrete rationale in the review evidence. Open research questions can score well by clearly defining what is unknown; no invented answer is needed. These scores are an editorial target, not a certificate. Preserve raw task/model identities and findings in the evidence file. Receipt declarations are not authenticated human signatures.

A blind comparison is upstream of these final reviews: retain both raw comparison packets/results in source notes, follow the rubric and use X Growth's `pilot_review.py` where installed for exact selection. Never relabel a direct review as a two-order win.

## Commands and state

`check_post.py FILE...` returns JSON per packet. Malformed/changed inputs fail at either stage. Incomplete `draft` packets return success **with explicit holds** so they can be saved. `stage: review` or `--require-review` fails while any hold remains. A clean packet is `reviewable`, never approved/publishable. Visuals always report `human_design_approval: pending`; the existing account review/release owner establishes that separately. This tool never modifies connector state, selected packages or release holds.
