#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
USER_HOME="$(/usr/bin/dscl . -read "/Users/$(/usr/bin/id -un)" NFSHomeDirectory | /usr/bin/awk '{print $2}')"
RUNTIME_DIR="$USER_HOME/Library/Application Support/iPhoneFilesUSBMount"
AGENT_FILE="$USER_HOME/Library/LaunchAgents/com.local.iphone-files-usb-mount.plist"
DOMAIN="gui/$(/usr/bin/id -u)"
LABEL="com.local.iphone-files-usb-mount"

"$SCRIPT_DIR/stop.command"
/bin/launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
rm -f "$AGENT_FILE"
rm -rf "$RUNTIME_DIR"
echo "Removed the LaunchAgent and runtime. Homebrew dependencies were left installed."
