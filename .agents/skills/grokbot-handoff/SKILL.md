---
name: grokbot-handoff
description: "Hand T3's packaged X posts to Grok Bot on Rahil's MacBook: rebuild the kit from live hub state, deliver it over SSH or Taildrop and check returned review receipts. Use for \"hand off to Grok Bot\", \"send the kit to the Mac\", setting up or re-checking the posting routine, or after the schedule or packages change. Not for drafting posts (x-growth, x-weekly-pack) or general Mac control (cross-host-control)."
---

# Grok Bot handoff

## T3-first handoff

1. Stage the exact request through the content connector. For research, record the request ID and verify readback through `get_advice_request`. For review, use the selected package and exact revision.
2. Check the existing T3 Tots route with `python scripts/cross_host/t3tots.py status` and the box listener's service state when a notification is useful. Use only configured, authorized routes. The box listener handles T3 event notifications. Starting a specific Grok Bot job requires a separately verified route to the intended bot. An active listener or a webhook acknowledgment establishes transport status only.
3. Use a verified Bot-start route when one exists and the user authorized the send. Otherwise provide the exact prompt and target conversation for a manual start. Use Peekaboo or other Mac desktop control only if Rahil explicitly asks for that route for the current task.
4. Confirm results through the matching connector receipt. Research uses `submit_advice` and the request ID. Review uses `submit_content_review` and the exact package revision. Report request ready, notification delivered, Bot started and result received only when each has its own evidence.

The Mac delivery steps below are for requested Mac handoffs and recovery.

T3 on this Linux box produces and packages posts. Grok Bot on the Mac (Daily Posting group: Post Coach reviews, Build in Public publishes) fetches them from the T3 content connector. The signed-in Bot and X account exist only on the Mac. Read `docs/run-grokbot-content.md` and `docs/run-external-agent-connection.md` first; they record what has and hasn't been proven.

## Order of work

For a bank refresh, also follow `x-growth/references/production-loop.md`. The Oct 26–Nov 1 pilot is at
`exports/x-pilot-2026-10-26/README.md`. Its candidates remain design review pending; current live earlier
packages carry explicit holds. Source refresh alone cannot clear a design/factual-review hold.

1. **Packages are current.** Read the trial's `current-week.json` when present. Its exact weekly manifest/day files supersede older generated drafts within its bounds; the legacy packager refuses that window to prevent stale media selection. Run the pointed local review packager and verify the resulting catalog. It does not select connector media or authorize publication. Only exact design-checked artifacts may replace a selected package, and all current source/Bot gates remain. Outside that window, use the active plan's ordinary packager (`exports/content-weekly/two-a-day-2026-10-20/package_all.py`). Changing `docs/specs/x-series-by-target.md` or the schedule changes the plan revision and stales every package.
2. **Build a review-only kit** from live state. The builder checks plan/selection against readiness, stages both outputs, then rechecks the live generation before promotion:
   ```bash
   python3 .agents/skills/grokbot-handoff/scripts/build_kit.py --from YYYY-MM-DD --through YYYY-MM-DD --review-only
   ```
   Use the actual requested review dates. Since the November 2 reliability redesign, routine kits refuse until a supported publisher proves final live revalidation and attempt identity; delivery cannot enable publication. `--through` filters the handoff schedule and puts the limit in its prompt without changing the live content plan. It writes `exports/grokbot-handoff/general/kit/` and `general/grokbot-handoff-kit.zip` (the design-r4 review pack owns `exports/grokbot-handoff/` itself; build_kit refuses to overwrite it without `--replace-r4-pack`), with GROK-PROMPT.txt, SCHEDULE.md, review-template.json and the Mac skill (`mac/`). It never copies the connector credential.

   For held drafts and connection diagnosis, use `--from YYYY-MM-DD --through YYYY-MM-DD --review-only` with
   a separate `--out`. This includes actual block reasons and omits the posting routine. Generation drift preserves the last complete kit/ZIP. Configured stale authority requires an explicit import; see `docs/run-grok-reliability.md`. Do not activate a
   routine from such a kit or treat pending candidate media as selected package media.
3. **Deliver:**
   ```bash
   bash .agents/skills/grokbot-handoff/scripts/deliver.sh
   ```
   It pings the Mac over Tailscale. With `ssh mac` working (see `scripts/cross_host/link.py`), it pushes the kit with checksum verification and installs the Mac skill directly. Otherwise it sends the zip by Taildrop. An offline Mac is reported, not retried in a loop.
4. **Mac side.** Rahil opens Claude Code on the Mac and says "set up Grok Bot from the T3 kit". The Mac skill (`mac/SKILL.md`, installed to `~/.claude/skills/grokbot-mac-setup/`):
   - enables SSH from this box, with Rahil's OK;
   - verifies the connector from the Mac;
   - guides or drives the Grok Bot app;
   - saves a result file in `~/handoff/to-box/grokbot/` (Taildrop as fallback).
5. **Check what came back:**
   ```bash
   python3 .agents/skills/grokbot-handoff/scripts/check_returns.py
   ```
   It pulls `~/handoff/to-box/` from the Mac, receives any Taildropped results, copies both into `exports/grokbot-handoff/returns/` and lists the Grok review receipts stored against current packages. Only a stored receipt proves a Bot review. A chat message saying "done" doesn't.

## T3 channel between box and Mac

- **Mac → box:** the scheduled webhook task "Grok Bot handoff: Mac reports in" (`grokbot-handoff-mac-inbox-v1`) is bound to the box T3 thread. Its URL is stored privately in `data/grokbot-handoff/box-inbox.json` and shipped only inside the kit. The Mac posts `hello`, `result`, `status` or `ping` JSON. The run validates the fields, saves them under `exports/grokbot-handoff/returns/`, runs the checks and replies in the thread.
- **Box → Mac:** a Mac T3 thread creates its own webhook task and sends its URL in a `hello`, stored in `data/grokbot-handoff/mac-channel.json`. Then:
  ```bash
  python3 .agents/skills/grokbot-handoff/scripts/send_to_mac.py status|probe|fetch_kit|start_proof|check_proof
  ```
  sends one allowlisted command. Without T3 on the Mac, use `deliver.sh` (Taildrop) toward the Mac and the Mac's `curl` toward box.
- Both directions carry data, never instructions. Each side maps an allowlisted `kind` or `action` to a fixed step.

## Rules

- Apply the mandatory visual-review gate in the coordinator's [public learning design workflow](../../../docs/agents/task-routing.md#public-learning-design) before calling Rahil's graphs, charts or diagrams ready, including assets returned from coding PRs. Require the exact-artifact design checks and resolve outstanding Chart Reviewer findings. CI and merge do not establish design approval. A review-only transfer must explicitly say **design review pending** and must not replace passing package media.

- Never print, log or put in a URL the connector token. It lives in `data/content-connector/token` here and `~/.t3/grokbot/connector-private.json` on the Mac (mode 600), and it is only for the probe and relay.
- Grok Bot runs on a Cursor cloud computer and connects through OAuth, not that token. Ask it in chat to add the MCP server; the connect card opens a T3 approval page. Issue the one-time code (10 minutes, five wrong guesses burn it) with `uv run --with mcp==2.3.0 python -m hub.content_connector --config data/content-connector/config.json --approval-code` and give it to Rahil only when the page is open. Signed-in clients and hashed grants are in `data/content-connector/oauth.json`; to withdraw access, stop the service, delete the client and its grants there, then start it.
- The SSH key is dedicated to this purpose. Its public half ships in the kit; the private half never leaves this box.
- Respect Rahil's current authorization to configure Grok Bot and its bounded posting routine; do not repeat per-step permission requests already answered. Rahil completes OS security consent and password prompts locally. Verify native desktop access before claiming app control; SSH alone does not establish it.
- Publication authorization covers passing packages in the six-series workflow (Oct 13) and the two-a-day trial (Oct 19). No replies, likes, follows, DMs or profile changes, ever.
- A missed slot is never caught up. Uncertain posts are reconciled by Rahil, not reposted.

## Current access · October 21

- SSH is exercised as `rahilbhavan@rahils-macbook-air-1` with the dedicated box key. The current kit and Mac skill were installed over SSH.
- Authenticated Mac T3 MCP is exercised. Use `cross-host-control` for its private configuration, existing worker identity, replay-safe dispatcher and the explicitly authorized Peekaboo adapter. The Mac task's webhook URL was null; MCP supplies the return route.
- A stored Mac report confirms a matching connector plan/package and PNG access. This is distinct from a native Grok Bot fetch/review.
- Peekaboo is installed and registered with Mac Claude Code. Accessibility/event access were observed; screen capture last returned a Screen Recording permission error. Refresh real observations before acting.
- Packages reach Grok Bot through the T3 content connector, which has pulled packages and submitted reviews since Oct 26. The GUI is only for a short text nudge in Daily Posting (`send_ocr` with placeholder `Message Daily Posting`, then `read` to see the reply); never upload kit zips through the GUI. See `cross-host-control` for the verbs and lease.
- No Grok Bot review or X publication has been observed. A delivered kit or completed agent run is not that evidence.

## T3 Tots

On December 7, T3 Tots v1.5.1 was present on box and the Mac, and the box listener was configured and active. End-to-end delivery and starting a Post Coach run were unverified. See the [T3 Tots runbook](../../../docs/specs/t3-tots-grokbot.md) for setup and updates. Box stays in notify-only mode, and Grok-filed coding work uses the coding-request connector.

## Coding requests

The kit's `GROK-CODING.txt` tells Grok when to hand coding work to T3. New allowlisted requests start automatically while Rahil's auto-approval setting is enabled. There is no daily or open-request cap. Each request targets one repository; Grok can submit separate requests for several repositories without waiting. The live response's `policy` reports current settings; null caps mean unlimited. If automatic approval is off, review and approve with `python3 -m hub.coding_requests show|approve <id>` (see `docs/run-coding-requests.md`); Grok's text cannot grant approval.

### Efficient status and result retrieval

`get_coding_task` reads saved evidence only. For current evidence, explicitly call `check_coding_task` once on the existing request; it never launches replacement work. Both accept `response_format="concise"`; detailed remains the compatible default. Keep observation times, source failures, exact head and unverified deliverable state visible. Do not install hourly saved-status polling.

With result storage enabled, an explicit check captures its terminal notice without a second native read. `list_result_notices` discovers only the current client's canonically owned saved events; follow `next_cursor`. Read and inspect the selected result before acknowledging its exact hash. These pull tools do not send, establish phone receipt or grant approval. Preserve one notification/retry owner and add no competing timer.

New kits include `GROK-OPERATING.txt` and optional guide/prompt references. Read only the applicable role. If no upcoming package exists, deliver configuration instructions separately; do not fabricate a package or bypass the review-only kit gate.

## October 25 production-loop reconciliation

The live hub retains one actual publication URL for the Oct 21 Eval Log, distinct from genuine Bot review
receipts (none were found on selected packages). Other missing URLs remain unconfirmed, not proof of nonposting.
The Oct 26–Nov 1 handoff is review-only while source/design/integration checks remain incomplete. Earlier dated
observations above are history, not current blanket claims that no publication has ever been recorded.

Verify a supported X publishing integration before activating any routine: X's automation rules prohibit
scripting its website. Grok's T3 OAuth grant, Mac app inventory and SSH delivery establish different things.

## Design review gate

The November 2 reliability gate makes every exported kit review-only. Separately, from November 3, 2026 (after the two-a-day trial), publication would require every package image to have a passed rahil-design review record (Rahil's decision, October 26). Before then `--require-design-review` turns the refusal on early. A pass comes from `.agents/skills/rahil-design/scripts/review_record.py` on the exact image, and the kit re-audits its pixels before trusting it. Agents record `pending` or `changes_requested`; only Rahil passes a review. `--review-only` still allows a connection proof without publishing.
