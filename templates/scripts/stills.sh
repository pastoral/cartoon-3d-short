#!/usr/bin/env bash
# usage: tools/stills.sh <name> <frames comma-separated, 1-based>  -> out/look/<name>.jpg
# GPU stills straight from the engine (seconds each).
# env: PORT, MAXSUB (6 for speed), COLS (2), MAXPX (1200: long side of the sheet),
#      CROP=x,y,w,h (zoom), MODE=orig|ref (auto-detects orig if reference/frames/f_NNNN.jpg is absent)
# Token budget: <=4 frames per sheet.
set -e; cd "$(dirname "$0")/.."
(cd engine && npm run build --silent)
rm -rf out/stills && mkdir -p out/stills out/look
BAKE_OUT=out/stills FRAMES="$2" MAXSUB=${MAXSUB:-6} node tools/bake.mjs - - > out/stills/log.txt 2>&1 || { tail -20 out/stills/log.txt; exit 1; }
grep "\[page" out/stills/log.txt | grep -v 404 | head -5 || true
n=$(echo "$2" | tr "," " " | wc -w); [ "$n" -gt 4 ] && echo "warning: $n frames on one sheet (budget 4)" >&2
python -I - "$1" "${COLS:-2}" "${MAXPX:-1200}" "${CROP:-}" "${MODE:-auto}" <<'PY'
import sys, glob, os, cv2, numpy as np
name, cols, maxpx, crop, mode = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
tiles = []
for p in sorted(glob.glob("out/stills/f_*.png")):
    f = int(os.path.basename(p)[2:6])
    o = cv2.imread(p)
    ref_path = f"reference/frames/f_{f:04d}.jpg"
    use_ref = (mode == "ref") or (mode == "auto" and os.path.exists(ref_path))
    if use_ref:
        r = cv2.imread(ref_path)
        if r is None:
            r = np.zeros_like(o)
        o = cv2.resize(o, (r.shape[1], r.shape[0]))
        if crop:
            x, y, w, h = map(int, crop.split(","))
            r, o = r[y:y + h, x:x + w], o[y:y + h, x:x + w]
        tile = np.hstack([r, np.full((r.shape[0], 4, 3), 30, np.uint8), o])
        cv2.putText(tile, f"f{f} ref|ours", (6, 22), 0, 0.7, (255, 255, 255), 2)
    else:
        if crop:
            x, y, w, h = map(int, crop.split(","))
            o = o[y:y + h, x:x + w]
        tile = o.copy()
        cv2.putText(tile, f"f{f}", (8, 28), 0, 0.85, (255, 255, 255), 2)
    tiles.append(tile)
if not tiles:
    sys.exit("no stills rendered")
while len(tiles) % cols:
    tiles.append(np.zeros_like(tiles[0]))
g = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
k = maxpx / max(g.shape[:2])
if k < 1:
    g = cv2.resize(g, (round(g.shape[1] * k), round(g.shape[0] * k)), interpolation=cv2.INTER_AREA)
print(f"sheet {g.shape[1]}x{g.shape[0]}", file=sys.stderr)
cv2.imwrite(f"out/look/{name}.jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 82])
PY
echo "out/look/$1.jpg"
