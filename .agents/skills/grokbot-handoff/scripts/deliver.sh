#!/usr/bin/env bash
# Deliver the Grok Bot kit to the Mac: SSH when Remote Login is on, Taildrop otherwise.
# Usage: bash .agents/skills/grokbot-handoff/scripts/deliver.sh [mac-host]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
OUT="$REPO/exports/grokbot-handoff/general"  # the design-r4 pack owns exports/grokbot-handoff itself
ZIP="$OUT/grokbot-handoff-kit.zip"
MAC="${1:-${MAC_HOST:-rahils-macbook-air-1}}"
LINK="$REPO/scripts/cross_host/link.py"

[ -f "$ZIP" ] || { echo "No kit at $ZIP. Run build_kit.py first."; exit 2; }
if ! timeout 15 tailscale ping -c 1 "$MAC" >/dev/null 2>&1; then
  echo "Mac $MAC is offline on Tailscale. Kit stays at $ZIP; rerun when it is online."; exit 3
fi
echo "Mac $MAC is online."

if timeout 8 ssh mac true 2>/dev/null; then
  echo "SSH works. Pushing the kit (checksum-verified) and installing the Mac skill."
  python3 "$LINK" push "$ZIP"
  ssh mac 'set -e; d=~/Downloads/grokbot-handoff-kit; rm -rf "$d"; mkdir -p "$d";
    cp ~/handoff/from-box/grokbot-handoff-kit.zip ~/Downloads/grokbot-handoff-kit.zip;
    cd "$d" && unzip -q ../grokbot-handoff-kit.zip;
    mkdir -p ~/.claude/skills && rm -rf ~/.claude/skills/grokbot-mac-setup && cp -R "$d/mac" ~/.claude/skills/grokbot-mac-setup;
    echo "installed: $d and ~/.claude/skills/grokbot-mac-setup"'
  echo "Next: on the Mac, open Claude Code in ~/Downloads/grokbot-handoff-kit and say: set up Grok Bot from the T3 kit."
else
  echo "ssh mac failed (run: python3 scripts/cross_host/link.py doctor). Sending by Taildrop."
  timeout 120 tailscale file cp "$ZIP" "$MAC:"
  echo "Sent. On the Mac it appears in Downloads (accept it in the Tailscale menu if asked)."
  echo "Then unzip it, open Claude Code in the folder and say: set up Grok Bot from the T3 kit."
fi
