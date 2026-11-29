# Story 3D Engine (three.js, baked for HyperFrames)

Generic runtime for vertical cartoon 3D shorts (original stories and shot-for-shot remakes).

## Setup
```bash
cp -r <skill>/templates/remake/engine <project>/engine
cd <project>/engine && bash setup.sh <skill>/templates/bridge
npm run build && npm run check   # -> ../assets/js/world.js
```
Serve the project on its own port (`python -m http.server 8766`) and open `engine/debug.html?t=SECONDS` to check a frame.

## Token-Lean Layout: `src/` vs `src/core/`
**Edit ONLY the 4 small story files in `src/` (~10 KB total):**
- `src/story.ts`: `OUT_W`, `OUT_H`, `FPS`, `DURATION`, `LOOKS`, `SHOTS`, `layersAt`.
- `src/shots.ts`: `SHOT_LIST` (camera keys, cast placements, overlays, props, fades).
- `src/sets.ts`: `SETS` registry (built with `./core/kit`, `./core/mats`, `./core/sky`).
- `src/cast.ts`: `CAST` 2D drawings (`./core/pen`).

**Do NOT read or edit `src/core/` during normal short production:**
- `src/core/main.ts`, `world.ts`, `timeline.ts`, `sky.ts`, `mats.ts`, `sharpen.ts`, `kit.ts`
- Copied by `setup.sh`: `shade.ts`, `ink.ts`, `cardshade.ts`, `grade.ts`, `lensblur.ts`, `pen.ts`, `paint_hd.ts`
