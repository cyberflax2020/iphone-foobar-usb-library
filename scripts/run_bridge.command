#!/bin/bash
set -euo pipefail

RUNTIME_DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG_FILE="$RUNTIME_DIR/config.env"

if [[ ! -f "$CONFIG_FILE" ]]; then
  echo "Missing $CONFIG_FILE. Run scripts/install.command first." >&2
  exit 1
fi

# shellcheck disable=SC1090
source "$CONFIG_FILE"

ARGS=(
  "$RUNTIME_DIR/webdav_bridge.py"
  --app-id "$IPHONE_APP_ID"
  --root "$IPHONE_ROOT"
  --port "$BRIDGE_PORT"
)
if [[ -n "${IPHONE_UDID:-}" ]]; then
  ARGS+=(--udid "$IPHONE_UDID")
fi

export PYTHONDONTWRITEBYTECODE=1
exec /usr/bin/python3 "${ARGS[@]}"
