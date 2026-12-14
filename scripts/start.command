#!/bin/bash
set -euo pipefail

USER_HOME="$(/usr/bin/dscl . -read "/Users/$(/usr/bin/id -un)" NFSHomeDirectory | /usr/bin/awk '{print $2}')"
RUNTIME_DIR="$USER_HOME/Library/Application Support/iPhoneFilesUSBMount"
CONFIG_FILE="$RUNTIME_DIR/config.env"
LABEL="com.local.iphone-files-usb-mount"
DOMAIN="gui/$(/usr/bin/id -u)"

if [[ ! -f "$CONFIG_FILE" ]]; then
  echo "Not installed. Run scripts/install.command first." >&2
  exit 1
fi
# shellcheck disable=SC1090
source "$CONFIG_FILE"
MOUNT_POINT="${MOUNT_POINT:-$USER_HOME/Desktop/$MOUNT_NAME}"

if ! /usr/bin/curl --silent --fail --request PROPFIND --header 'Depth: 0' \
  "http://127.0.0.1:$BRIDGE_PORT/" >/dev/null 2>&1; then
  : >"$RUNTIME_DIR/bridge.log"
  /bin/launchctl kickstart -k "$DOMAIN/$LABEL"
  READY=0
  for _ in {1..40}; do
    if /usr/bin/curl --silent --fail --request PROPFIND --header 'Depth: 0' \
      "http://127.0.0.1:$BRIDGE_PORT/" >/dev/null; then
      READY=1
      break
    fi
    sleep 0.25
  done
  if [[ "$READY" != 1 ]]; then
    /bin/launchctl kill SIGTERM "$DOMAIN/$LABEL" 2>/dev/null || true
    echo "Bridge failed. Keep the iPhone unlocked, trusted, and connected by USB." >&2
    /bin/cat "$RUNTIME_DIR/bridge.log" >&2
    exit 1
  fi
fi

mkdir -p "$MOUNT_POINT"
if ! /sbin/mount | /usr/bin/grep -Fq "on $MOUNT_POINT "; then
  /sbin/mount_webdav -S -v "$MOUNT_NAME" \
    "http://127.0.0.1:$BRIDGE_PORT/" "$MOUNT_POINT"
fi
/usr/bin/open "$MOUNT_POINT"
echo "Mounted at $MOUNT_POINT"
