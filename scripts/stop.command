#!/bin/bash
set -euo pipefail

USER_HOME="$(/usr/bin/dscl . -read "/Users/$(/usr/bin/id -un)" NFSHomeDirectory | /usr/bin/awk '{print $2}')"
RUNTIME_DIR="$USER_HOME/Library/Application Support/iPhoneFilesUSBMount"
CONFIG_FILE="$RUNTIME_DIR/config.env"
LABEL="com.local.iphone-files-usb-mount"
DOMAIN="gui/$(/usr/bin/id -u)"

if [[ -f "$CONFIG_FILE" ]]; then
  # shellcheck disable=SC1090
  source "$CONFIG_FILE"
  MOUNT_POINT="${MOUNT_POINT:-$USER_HOME/Desktop/$MOUNT_NAME}"
  if /sbin/mount | /usr/bin/grep -Fq "on $MOUNT_POINT "; then
    /sbin/umount "$MOUNT_POINT"
  fi
  rmdir "$MOUNT_POINT" 2>/dev/null || true
fi
/bin/launchctl kill SIGTERM "$DOMAIN/$LABEL" 2>/dev/null || true
echo "Disconnected. Files on the iPhone were not deleted."
