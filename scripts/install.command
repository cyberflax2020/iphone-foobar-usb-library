#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
USER_HOME="$(/usr/bin/dscl . -read "/Users/$(/usr/bin/id -un)" NFSHomeDirectory | /usr/bin/awk '{print $2}')"
RUNTIME_DIR="$USER_HOME/Library/Application Support/iPhoneFilesUSBMount"
AGENT_DIR="$USER_HOME/Library/LaunchAgents"
AGENT_FILE="$AGENT_DIR/com.local.iphone-files-usb-mount.plist"
DOMAIN="gui/$(/usr/bin/id -u)"
LABEL="com.local.iphone-files-usb-mount"

for command in /usr/bin/python3 /sbin/mount_webdav /opt/homebrew/bin/afcclient; do
  if [[ ! -x "$command" ]]; then
    if [[ "$command" == */afcclient ]] && [[ -x /usr/local/bin/afcclient ]]; then
      continue
    fi
    echo "Missing dependency: $command" >&2
    echo "Install libimobiledevice first: brew install libimobiledevice ideviceinstaller" >&2
    exit 1
  fi
done

mkdir -p "$RUNTIME_DIR" "$AGENT_DIR"
install -m 755 "$PROJECT_DIR/src/iphone_afc.py" "$RUNTIME_DIR/iphone_afc.py"
install -m 755 "$PROJECT_DIR/src/webdav_bridge.py" "$RUNTIME_DIR/webdav_bridge.py"
install -m 755 "$PROJECT_DIR/src/build_m3u.py" "$RUNTIME_DIR/build_m3u.py"
install -m 755 "$PROJECT_DIR/scripts/run_bridge.command" "$RUNTIME_DIR/run_bridge.command"

if [[ ! -f "$RUNTIME_DIR/config.env" ]]; then
  install -m 600 "$PROJECT_DIR/config.env.example" "$RUNTIME_DIR/config.env"
fi

/usr/bin/sed \
  -e "s|__RUNTIME_DIR__|$RUNTIME_DIR|g" \
  -e "s|__LOG_PATH__|$RUNTIME_DIR/bridge.log|g" \
  "$PROJECT_DIR/launchd/com.local.iphone-files-usb-mount.plist.template" >"$AGENT_FILE"
/bin/chmod 600 "$AGENT_FILE"

/bin/launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
/bin/launchctl bootstrap "$DOMAIN" "$AGENT_FILE"

echo "Installed runtime: $RUNTIME_DIR"
echo "Configuration: $RUNTIME_DIR/config.env"
echo "Next: run $PROJECT_DIR/scripts/start.command"
