#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
APP="$ROOT/build/ShareSafe.app"
if [[ ! -x "$APP/Contents/MacOS/ShareSafe" || ! -x "$APP/Contents/Resources/Engine/sharesafe-engine/sharesafe-engine" ]]; then
  if ! bash "$ROOT/scripts/build-macos.sh"; then
    echo "ShareSafe could not be built. Resolve the setup error above, then open this launcher again." >&2
    exit 1
  fi
fi
open "$APP"
