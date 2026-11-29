#!/usr/bin/env bash
# Copy the shared look & core modules into src/core/ (not duplicated in the repo), then install.
# Usage (from the project's engine/ folder):
#   bash setup.sh <path to the skill>/templates/bridge   (or <path to the skill>/templates)
set -e
ARG="${1:?pass the path to templates/bridge or templates}"
if [ -d "$ARG/bridge" ] && [ -d "$ARG/core" ]; then
  B="$ARG/bridge"
  CORE="$ARG/core"
else
  B="$ARG"
  CORE="$(dirname "$ARG")/core"
fi
mkdir -p src/core
for f in shade ink cardshade grade lensblur; do cp "$B/$f.ts" "src/core/$f.ts"; done
for f in pen paint_hd; do cp "$CORE/$f.ts" "src/core/$f.ts"; done
npm i
echo "core modules copied to src/core/; now: npm run build && npm run check"
