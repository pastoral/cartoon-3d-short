---
name: cartoon-3d-short
description: Make a ~55-70 s vertical cartoon story short in the "2D characters in a colourful 3D world" style (flat bean-head cartoon cards with ink outlines, painted 3D town/world with black ink lines, saturated sky, depth-of-field backgrounds, gliding cameras, voice narration, synthesized SFX + march-style music), rendered with three.js inside Remotion (default) or HyperFrames (baked with GPU Chrome). Proven on "The Bridge That Fell for a Song" (2026-10-31) and on two licensed shot-for-shot remakes: the pirates-vs-cruise opening (12 s, 2026-11-22) and a 35 s, 1050-frame, 720x1280 village-and-barrels short (2026-11-24, generic remake engine in templates/remake/engine). Use when the user asks for another video "like the bridge video", "like the soldiers/bridge short", "in that cartoon 3D style", a history/science story short with cartoon characters in 3D, a HyperFrames version of this style, to remake or recreate an existing cartoon clip in this style (with the owner's permission), or says "use the cartoon short skill".
---

# Cartoon 3D story short (three.js + Remotion)

Proven example: **The Bridge That Fell for a Song**. It is an original 67 s short about the 1831 Broughton bridge and 74 soldiers marching in step.
- Code: `src/videos/bridge/` of your Remotion project (composition `BridgeShort`, 1080x1920, 30 fps).
- Script, voice and sound: `~/bridge-short/`.
- Style research: `references/`.

The style reference is a channel studied privately (`references/`: STYLE_BIBLE.md, reports/*.md, frames/).
- Those videos are private study material. Never upload, publish or send them.
- Never copy their scripts, characters or shots. Story, characters and voice are always OUR OWN.
- Never say the channel's name in a voice-over or description.

User rules that apply:
- No captions or labels in the video.
- English only.
- Voice: one steady tone.
- Jokes are researched real facts.
- Standard mix: music +3 dB, SFX -6 dB, voice unchanged.
- Final export 2K vertical: 1440x2560, `--scale 1.3333`.
- Opus max verifies the final render (P5). Look rounds use `compare_metrics.py` numbers first and a capped viewer agent second (see "Token budget").
- Save after every step.
- "Just do it" once the script is approved.

## Engine choice
- **Remotion (default)** for original story shorts: the bridge pipeline below.
- **HyperFrames** when the person asks for it, and always for remakes. See "HyperFrames path" and "Remake mode" at the end.
  - Why it bakes: HyperFrames' own headless capture renders this engine at ~40 s/frame and stalls on whip frames.
  - So the three.js layer is rendered frame by frame in GPU Chrome (`bake.mjs`, 1–5 s/frame), mounted as a muted video, and captions, overlays and audio stay live HyperFrames clips.
- **Remakes of someone else's clip** need the owner's permission, stated by the person. The result stays private. The "never copy shots/characters" rule above still holds for original shorts.

## Token budget (read before any long run)
Measured on a 30 s remake: ~430M tokens, 74 % from one main thread that made 703 calls at ~430K context each, with
83 never-dropped images. Cost grows as **calls x context**, so:
1. **One phase per session.** Run remakes and long shorts as the phases in `references/remake/PHASES.md`, each in a
   FRESH session that reads only `STATE.md` (template: `templates/remake/STATE_template.md`) and the files the phase
   names. At the end of a phase update STATE.md and propose the next phase as a new session (`start_session`,
   context "fresh", brief "read <project>/STATE.md and run phase N"). Never start a remake in a session that already
   holds another job; `/compact` at a phase boundary is only the fallback.
2. **The phase session never Reads an image.** Sheets (`stills.sh`, `sbs_final.py`, capped at 1600 px, <=4 frames)
   go to a throwaway **viewer** agent (`AGENT_BRIEFS.md`), which returns <=150 words; its images die with it.
3. **Numbers before pictures.** `tools/round.sh <name> <frames> [apply_roundN.py]` = edit + build + check + stills +
   `compare_metrics.py` table in ONE call. View pictures only when the numbers pass or can't tell (faces, shapes).
   At most 3 visual rounds before P4.
4. **Edit, don't rewrite.** Edit or asserting `apply_roundN.py` scripts on shots/sets/cast, never Write; read big
   files with Grep or offset/limit.
5. **Small, fresh subagents.** Each brief names its model and a tool-call cap and asks for <=150 words. Sonnet for
   mechanical work (frames, measurement scripts, bake/render/QA, captions), Opus for builders, viewer and verifier.
   Start a fresh builder per round with the fix list; don't resume a 150-call agent.
6. **Meter it.** `python -I tools/token_report.py <session.jsonl>` at the end of each phase; P5 writes the table
   into REPORT.md.

## Where things are
- Remotion path (original shorts; pipeline, final look values, targets, look-match loop, gotchas): `references/remotion_path.md`.
- HyperFrames look values and all remake gotchas: `references/remake/GOTCHAS.md` (open when debugging).
- Remake method, phases and agent briefs: `references/remake/{METHOD.md,PHASES.md,AGENT_BRIEFS.md}`.
- `references/reports/*.md` (340 KB) are the bridge style measurements: read only the one section you need, and
  never for a remake (a remake measures its own reference into `reference/reports/`).

## HyperFrames path (standalone three.js, baked)
1. **Project.**
   - Run `npx hyperframes init <dir>`. Make the root composition the **reference's native size** (e.g. 720x1280) so measured px apply 1:1.
   - Copy `templates/hyperframes/*`, and `templates/remake/engine` → `engine/`. That is the generic engine: a shot list, a set registry, the card pool, overlays and measured crossfades (see its README). Then `cd engine && bash setup.sh <skill>/templates/bridge`: it copies the shared look modules and installs everything, including `puppeteer-core` for the bake.
   - Set `OUT_W`/`OUT_H`/`FPS`/`DURATION` in `engine/src/story.ts`. Replace the example `cast.ts`, `sets.ts` and `shots.ts` with your own.
   - Copy `templates/scripts/{extract_frames.sh,stills.sh,sbs_final.py,captions_from_table.py,bake.mjs,bake_all.sh,short_qa.py}` and `templates/remake/*.py` → `tools/`, plus `templates/scripts/{compare_metrics.py,round.sh,token_report.py}`. Copy `templates/remake/STATE_template.md` → `STATE.md`.
   - `templates/pirates/` is the older sea-specific engine, kept on the author's PC only.
2. **Build.** `cd engine && npm run build && npm run check` (esbuild IIFE → `assets/js/world.js`). The runtime draws from `hf-seek` time and registers `window.__hf.buildReady`.
3. **Look.**
   - Serve the folder on the project's **own port** (`python -m http.server 8766`; the tools read the `PORT` env). A stale server from another project on the same port silently shows that project's world.
   - Then run `tools/stills.sh <name> <frames>` for reference | ours sheets from GPU stills (seconds per frame).
4. **Bake.**
   - Run `tools/bake_all.sh <frames>`. It bakes every frame in GPU Chrome (`--use-angle=d3d11`, headless:false, `MAXSUB=12-24`), retries after a hang, and encodes `assets/world3d.mp4` (CRF 10). It is incremental: delete PNGs to re-bake a range.
   - Keep the machine awake (request keep-awake) for bakes and renders. A sleeping laptop stalled Chrome once (protocol timeout at frame 420) and stalled the HyperFrames audio mix for 3 h.
5. **Composite.**
   - `compositions/world3d.html` is the baked video; `world3d-live.html` is the live engine, for editing.
   - Captions: run `python -I tools/captions_from_table.py captions.txt compositions/captions.html --w 720 --h 1280 --duration 35 ...` on the measured switch table.
   - Pops and moving overlays: use the engine's screen-space `overlay` (baked in) or GSAP `set()` per frame.
6. **Render.** Run `npx hyperframes check`, stop any `hyperframes preview`, then `npx hyperframes render -o out/x.mp4 --quality delivery -w 2` (~2 min for 12 s, ~5 min for 35 s). Then run `short_qa.py` and `sbs_final.py` on the **render**.

Look values proven on this path and every gotcha so far: `references/remake/GOTCHAS.md`.

## Remake mode (measure → solve → build → verify)
Full method: `references/remake/METHOD.md`. Agent prompts: `references/remake/AGENT_BRIEFS.md`. Worked example (numbers + 10 gridded frames): `references/knox_example/`, kept on the author's PC only (third-party frames), so it may be missing here.
1. `hyperframes measure cuts`, then **3 parallel measurement agents** (cuts/camera/motion; colour/grade/lighting; depth/texture/characters/ink/captions). Their reports go to `reference/reports/`.
2. Gridded key frames → anchors → `templates/remake/fit_layout.py`: a least-squares fit of camera **plus** crew positions/scales **plus** horizon and waterlines. Target < 2 % of frame height.
   - Within a shot, lock the crew from the first key (`prior: 50`).
3. `emit_cams.py` writes `CAMS`/`ROLL`. Measured velocity profiles (trucks) are integrated and emitted **one key per frame**.
4. Fix one area per round, with `apply_roundN.py` edit scripts that assert every search string.
5. Put anything whose **screen path** was measured on the shot's `overlay`, at those px per frame: giant hands, a coin drop and bounce, a walk-in, a bulb or heart pop. It is faster and more exact than solving them in 3D.
6. Derive **lenses from motion**, not only from framing.
   - A push measured as a global scale (x2.5 at up to 11 %/f) is a zoom: animate fov together with the dolly.
   - The whip-pan travel between neighbours gives the close-up lens: 950 px between heads 0.9 m apart means about 20°.
   - This was the biggest motion-score gain of the second remake (4.5 → 6).
7. After the final render (P5), run a **fresh Opus max verifier**; it scores 11 areas.
   - A new verifier may score lower, so check its list for regressions you introduced before adding anything new.
   - **Check its claims too.** One reported a one-frame offset across the whole timeline that was really a repeated first frame in the source.
   - Run it on the final render, not before late fixes.
8. Bake, render, QA. Record scores and open items in the project's `REPORT.md`.
