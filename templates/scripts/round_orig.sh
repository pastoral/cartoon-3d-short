#!/usr/bin/env bash
# usage: tools/round_orig.sh <name> <frames comma-separated> [preset:day|golden] [apply_script.py]
# One original-short look round in ONE call: optional edit script -> build + check -> GPU stills sheet -> check_look.py.
# Prints ONLY the sheet path and numeric QA table. Do NOT read the sheet in the main editing thread;
# hand the path to a throwaway fast-model viewer (references/VIEWER_BRIEFS.md) only after numbers pass or for framing/pose.
set -e; cd "$(dirname "$0")/.."
if [ -n "$4" ]; then
  python -I "$4" || { echo "apply script failed: $4"; exit 1; }
fi
(cd engine && npm run build --silent && npm run check --silent) > out/round_build.log 2>&1 || { tail -15 out/round_build.log; exit 1; }
MODE=orig bash tools/stills.sh "$1" "$2" | tail -1
python -I tools/check_look.py out/stills "$2" --preset "${3:-day}"
