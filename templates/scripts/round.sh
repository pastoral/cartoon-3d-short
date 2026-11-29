#!/usr/bin/env bash
# usage: tools/round.sh <name> <frames comma-separated> [apply_roundN.py]
# One look round in ONE call: apply the asserting edit script -> build + check -> GPU stills sheet -> metrics table.
# Prints only the metrics table and the sheet path. Do not Read the sheet in the phase session: hand the path to a
# throwaway viewer agent (references/remake/AGENT_BRIEFS.md, "Viewer") only when the numbers pass or can't tell.
# env: PORT, MAXSUB, COLS (passed to stills.sh)
set -e; cd "$(dirname "$0")/.."
if [ -n "$3" ]; then python -I "$3" || { echo "apply script failed: $3"; exit 1; }; fi
(cd engine && npm run build --silent && npm run check --silent) > out/round_build.log 2>&1 || { tail -15 out/round_build.log; exit 1; }
bash tools/stills.sh "$1" "$2" | tail -1
python -I tools/compare_metrics.py reference/frames out/stills "$2"
