#!/bin/bash
# Run once on the Mac (Terminal). Lets the T3 box SSH in and tells box over the T3 channel.
# Needs the Taildropped kit in ~/Downloads. Asks for your Mac password once (sudo). Prints no secrets.
set -u
KEY='ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFTfnet3uGluiUm7yw21wL5LvjombI3zx6VPiU+wZTr5 box-to-macbook (T3 grokbot-handoff)'
ZIP="$(ls -t ~/Downloads/grokbot-handoff-kit*.zip 2>/dev/null | head -1)"
mkdir -p ~/.ssh && chmod 700 ~/.ssh
grep -qF "$KEY" ~/.ssh/authorized_keys 2>/dev/null || echo "$KEY" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys && echo "box key installed (undo: delete its line in ~/.ssh/authorized_keys)"
sudo launchctl enable system/com.openssh.sshd
sudo launchctl bootstrap system /System/Library/LaunchDaemons/ssh.plist 2>/dev/null
if nc -z localhost 22 2>/dev/null; then RL=on; else RL=off; echo "Remote Login still off: System Settings > General > Sharing > Remote Login"; fi
echo "Remote Login: $RL"
if [ -n "$ZIP" ]; then
  URL="$(unzip -p "$ZIP" KIT.json | grep -o '"box_inbox_url": *"[^"]*"' | cut -d'"' -f4)"
  curl -fsS -o /dev/null -X POST -H 'Content-Type: application/json' \
    --data "{\"kind\":\"hello\",\"mac_user\":\"$(whoami)\",\"mac_host\":\"$(scutil --get LocalHostName)\",\"steps\":{\"ssh_key\":\"done\",\"remote_login\":\"$RL\"}}" \
    "$URL" && echo "Told box over the T3 channel."
else
  echo "Kit zip not in ~/Downloads; accept the Taildrop file, then rerun to notify box."
fi
