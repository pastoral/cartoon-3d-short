# Original Story Shorts — HyperFrames Path (Default)

Use this workflow for original 55–70 s vertical cartoon 3D shorts rendered via HyperFrames + GPU Chrome bake.
Portable across Claude Code and Antigravity.

## 0. Project Setup
1. `npx hyperframes init <dir>` (set root composition to `1080x1920`, `30` fps).
2. Copy into `<dir>`:
   - `templates/hyperframes/*`
   - `templates/remake/engine` -> `engine/`
   - `templates/scripts/{stills.sh,round_orig.sh,check_look.py,bake.mjs,bake_all.sh,short_qa.py,sbs_sheet.py,sbs_final.py}` -> `tools/`
   - `templates/captions/make_captions.py` and `templates/publish/thumbs.py` -> `tools/`
3. Install core modules and dependencies:
   ```bash
   cd engine && bash setup.sh <skill>/templates/bridge
   npm run build && npm run check
   ```
4. Set `OUT_W = 1080`, `OUT_H = 1920`, `FPS = 30`, `DURATION` in `engine/src/story.ts`.
5. Pick a dedicated HTTP port for this project (e.g. `PORT=8766 python -m http.server 8766`). A stale server on the same port serves the wrong project.

## 1. Engine Boundary (Token Rule)
- **Edit ONLY the 4 files in `engine/src/`:**
  - `story.ts` (output config, `LOOKS`, `SHOTS`)
  - `shots.ts` (`SHOT_LIST`: camera keys, cast placements, overlays, props, fades)
  - `sets.ts` (`SETS`: 3D environments built with `./core/kit`, `./core/mats`, `./core/sky`)
  - `cast.ts` (`CAST`: 2D characters/props drawn with `./core/pen`)
- **NEVER read or edit `engine/src/core/`** (`main.ts`, `world.ts`, `timeline.ts`, `sky.ts`, `mats.ts`, `sharpen.ts`, `kit.ts`, `shade.ts`, `ink.ts`, `cardshade.ts`, `grade.ts`, `lensblur.ts`, `pen.ts`, `paint_hd.ts`).

## 2. Four-Phase Handoff Protocol (Prevents Context Snowballing)
**Never stall:** a phase keeps going until its exit check passes. Watch background jobs (newest output file, log tail); if one dies or stops writing for >5 min, read its log, fix, and resume it (bake is incremental). If the phase must stop, tell the user at once why, what is done and the exact resume command, and add a `## Stopped` section to `HANDOFF.md` with the same.
Run each phase cleanly and write/update `HANDOFF.md` (<40 lines) at the end of each phase. Start the next phase yourself in a fresh session (`start_session`, "user_asked", context "fresh") reading ONLY `HANDOFF.md` + that phase's files; don't wait for the user to approve it.

### Phase 1 — Story & Voice
- Pick 1 surprising true story with visible cause-and-effect + everyday analogy. Write sources at top of `SCRIPT.md`.
- Write script (~3.7 words/s, 55–70 s) using the 8-beat formula in `SKILL.md`. Get user approval.
- Generate/record `voice/voice.wav` and word-timed `voice/words.json`. Hand-fix word timings.
- Write `HANDOFF.md`: topic, duration, frame count, key beat frame numbers from `words.json`, light presets used.

### Phase 2 — 3D World, Cast & Camera
- Edit ONLY `engine/src/{story,sets,cast,shots}.ts`. Every visual reaction lands 0–3 frames before its word in `words.json`.
- **Look-check loop (0-token numbers first):**
  ```bash
  bash tools/round_orig.sh round1 30,300,900,1500 day
  ```
  - Read ONLY the printed `check_look.py` table. Fix any `luma`, `crush`, `clip`, `sat`, `vig`, `ink` flags in `story.ts`/`sets.ts`.
  - **NEVER open `out/look/*.jpg` in the main editing thread.** When numbers pass (or to check framing/expressions), pass the sheet path to a throwaway **Intermediate Still Viewer** subagent (`references/VIEWER_BRIEFS.md`, fast/cheap model: Sonnet/Flash).
  - Cap intermediate visual checks at 1–2 rounds unless fixing a specific regression.
- Update `HANDOFF.md` with locked `DURATION`, shot table (`shots.json`), and any timing notes.

### Phase 3 — Audio
- Lock picture timing first. Copy `templates/audio/*.py` to `audio/` (do NOT read `references/archive/bridge_cues.md`).
- Build `audio/timeline.py` event table from `words.json` + `shots.json` -> synthesize SFX + score -> `mix.wav` (48 kHz, exact length; music +3 dB, SFX -6 dB, voice unchanged).
- Update `HANDOFF.md` with `mix.wav` path and loudness check.

### Phase 4 — Bake, Render, QA & Single Final Opus Audit
1. Keep machine awake. Bake 3D layer in GPU Chrome (in the background; watch it and resume it yourself if it stops, see the Never-stall rule in SKILL.md):
   ```bash
   PORT=8766 bash tools/bake_all.sh <total_frames>
   ```
   (Incremental: delete specific `out/bake/f_*.png` to re-bake a range.)
2. Stop any `hyperframes preview`, run `npx hyperframes check`, then:
   ```bash
   npx hyperframes render -o out/<name>.mp4 --quality delivery -w 2
   ```
3. Run deterministic QA (0 LLM tokens):
   ```bash
   python -I tools/short_qa.py out/<name>.mp4 out/qa shots.json
   ```
   Fix any black, white, frozen (>=12 f), pop frames, or loudness issues.
4. Run **ONE Final Render Auditor** (`references/VIEWER_BRIEFS.md`, Opus 5.5 at medium effort, never max) on `out/qa/report.md` + 2–3 `out/qa/sheet_*.jpg` contact sheets. It also checks caption readability, timing and that no caption covers the key action.

**Captions (house style, on by default; do this before step 2's render):**
- Write `captions.json` (see the header of `tools/make_captions.py`): duration, keywords (8–16 story words that keep the capsule), one emoji after ~12–20 key words, `y_override` for shots where 70 % height covers the action, spelling `fix`es.
- **Logos:** only for real brands, places or organisations the narration names, from files the user supplied or approved in `assets/logos/`; never fetch or draw one. Ask the user once per short which logos (if any) to use.
- Run `python -I tools/make_captions.py`, then mount it in `index.html` above the 3D layer:
  ```html
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
    data-start="0" data-duration="<DUR>" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:5"></div>
  ```
- Captions are a live HyperFrames clip: changing them needs a re-render, never a re-bake. Snapshot 4–6 phrase frames (`npx hyperframes snapshot`) and send them to a viewer to check nothing important is covered.

### Phase 5 — Publish kit (can run at the end of the Phase 4 session)
1. **Covers:** pick 3 frames with no captions (`out/bake/f_NNNN.png`, or a render still between phrases), write `thumbs.json` (see the header of `tools/thumbs.py`) and run `python -I tools/thumbs.py`. It makes 3 simple, distinct 9:16 covers: **A bold claim**, **B minimal/elegant**, **C question/reaction**. One viewer agent checks `thumbs/preview.jpg` (text inside the frame, readable at phone-thumbnail size, nothing in the bottom 20 %).
2. **`publish.md`:** fill `templates/publish/publish_template.md` for **YouTube Shorts** (4 titles, description with sources, tags, pinned comment) and **TikTok** (on-screen hook text, caption, hashtags, cover, settings). Every claim must be in `SCRIPT.md`'s sources table.
3. Deliver the MP4, the 3 covers and `publish.md` with SendUserFile. Never upload or post anything yourself.

## 3. Proven HyperFrames Look & Gotchas
- **Shading:** two-tone `lambert 0`, `term 0.02`; `PCFShadowMap` (hard shadows); no bloom; flat cards (`charGrad 0`, `bodyGrad 0`).
- **Ink:** `#000`, 6->3 px, drawn **after** lens passes so outlines stay sharp over blurred backgrounds.
- **Motion blur:** averaged sub-frames, 180° shutter (`MAXSUB=12-24` on whips). Ghosting = camera step between keys, not a blur bug.
- **Card anchor:** `anchorY - h/2` is built into `core/world.ts`. Spin round props inside `draw(pen, opts)` using `opts.t`.
- **No popping:** hide objects that appear later inside/behind something that exits first.
- **No static holds >=4 f:** every hold creeps (0.15–0.35 %/f push-in).
