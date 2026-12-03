# cartoon-3d-short · Step-by-step workflow

This page shows how a 55–70 s vertical cartoon story short goes from idea to final render with the **cartoon-3d-short** skill.
- **Where it runs:** Claude Code or Antigravity.
- **The look:** flat 2D bean-head characters, drawn as cards with ink outlines, inside a painted 3D world with black ink lines, a saturated sky, blurred backgrounds and gliding cameras.
- **The sound:** narration, synthesized sound effects and an original march-style score.

Claude does the work at each step. You pick the story, approve the script and record (or approve) the voice.

## 1. Before your first short (one-time)

| What | Why |
|---|---|
| Node 20+, Python 3, ffmpeg | Build, sound and QA tools |
| `npx hyperframes` | The engine: composites, captions and final render |
| Google Chrome | Bakes the three.js layer on the GPU, 1–5 s per frame |
| Remotion + `@remotion/three` (optional) | Only when Remotion has to be used (§7) |

Start it by asking: *"Use the cartoon short skill and make a short about …"*.

## 2. How a run is organised

```mermaid
flowchart LR
  A[Story idea] --> P1[Phase 1<br/>story + voice]
  P1 --> P2[Phase 2<br/>world, cast, camera]
  P2 --> P3[Phase 3<br/>audio]
  P3 --> P4[Phase 4<br/>captions, bake, render,<br/>QA, one final audit]
  P4 --> P5[Phase 5<br/>publish kit:<br/>publish.md + 3 covers]
  P5 --> F[MP4 + covers + publish.md]
```

- **Engine:** HyperFrames by default. Remotion only when it has to be (§7).
  - The 3D layer is baked frame by frame in GPU Chrome and mounted as a muted video. HyperFrames' own headless capture takes ~40 s per frame for this engine.
  - Captions, overlays and audio stay live HyperFrames clips.
- **One phase per session.** Each phase ends by writing a short handoff file:
  - `HANDOFF.md` for original shorts;
  - `STATE.md` for remakes.
  The next phase starts in a fresh session that reads only that file. This stops the context from snowballing.
- **Numbers before pictures.** Look checks print a numeric table first. Sheets go to a throwaway viewer agent only when the numbers pass, or when the question is about framing or expressions.
- **Models:**
  - mechanical agents run on Sonnet;
  - builders, the viewer and the single final audit run on Opus 5.5 at **medium** effort, never max.

Full detail: [`references/hyperframes_path.md`](../references/hyperframes_path.md).

## 3. Original short: the five phases

### Set-up
1. `npx hyperframes init <dir>`: 1080×1920, 30 fps.
2. Copy in:
   - `templates/hyperframes/*`;
   - `templates/remake/engine` → `engine/`;
   - the tools from `templates/scripts/`.
3. `cd engine && bash setup.sh <skill>/templates/bridge && npm run build && npm run check`.
4. Give the project its own port. A stale server on the same port serves the wrong project.
5. Edit only `engine/src/{story,shots,sets,cast}.ts`, never `engine/src/core/`.

### Phase 1: story and voice
1. **Topic and facts.** One surprising, *true* story with a visible cause and effect, plus an everyday analogy that explains it. Facts and sources go at the top of `SCRIPT.md`.
2. **Script** (~3.7 words per second, 55–70 s), in this beat order:
    - **Hook:** the absurd fact in one line.
    - **Setting:** year, place, pride.
    - **Action:** escalation over three or four beats, each bigger.
    - **Snap:** the moment it breaks.
    - **Deadpan double line:** "Luckily … / Unluckily …".
    - **Explanation:** one physics idea through an everyday analogy.
    - **Consequence:** the rule it created.
    - **Callback twist:** the ending.
    - Never narrate what the viewer can already see.

    *You approve the script; after that Claude runs to the end.*
3. **Voice.** Record or generate `voice/voice.wav`, then make the word timings `voice/words.json` and hand-fix them. Everything is timed to these words.

### Phase 2: world, cast and camera
- Fill in the four files:

  | File | Holds |
  |---|---|
  | `story.ts` | output size, looks (day/golden), the shot table |
  | `shots.ts` | camera keys, cast placement, overlays, props, fades |
  | `sets.ts` | the 3D world |
  | `cast.ts` | the 2D characters and props, drawn with the `Pen` API |

- Every visual reaction lands 0–3 frames before its word.
- Run each look round as one call: `bash tools/round_orig.sh roundN <frames> day`. It edits, builds, makes stills and prints the `check_look.py` table.
  - Fix the flagged numbers first.
  - Then send a sheet of up to 4 frames to the viewer agent (`references/VIEWER_BRIEFS.md`).
  - Keep it to 1–2 visual rounds.

### Phase 3: audio
1. Lock the picture timing first.
2. Copy `templates/audio/*.py` to `audio/`.
3. Build an event table from `words.json` and the shot table.
4. Synthesize the SFX and the score, ducked under the voice.
5. Mix to an exact-length 48 kHz `mix.wav` with stems: music +3 dB, SFX −6 dB, voice unchanged.

### Phase 4: bake, render, QA, one audit
1. Keep the machine awake. Run `PORT=<p> bash tools/bake_all.sh <frames>`. It is incremental: delete PNGs to re-bake a range.
   Claude watches the bake. If it stops, Claude reads the log and resumes it without being asked.
2. Stop any preview, then run `npx hyperframes check` and `npx hyperframes render -o out/<name>.mp4 --quality delivery -w 2`.
3. Run `python -I tools/short_qa.py out/<name>.mp4 out/qa shots.json`. It checks for black, white, frozen and pop frames, and loudness. Fix anything it finds.
4. Run **one** final Opus audit (medium effort) on the QA report and 2–3 contact sheets, including caption readability and timing.

**Captions** (on by default; made before the render):
- The house style is phrase captions on dark translucent boxes. The spoken word sits in a light-blue capsule, key words stay highlighted, and an emoji pops in after key words.
- Logos appear only for brands or places the narration names, and only from files you supply in `assets/logos/`.
- Fill `captions.json`, run `python -I tools/make_captions.py`, and mount `compositions/captions.html` in `index.html`. Captions are a live clip, so changing them needs a re-render but never a re-bake.

### Phase 5: publish kit
1. Pick 3 caption-free frames, fill `thumbs.json`, and run `python -I tools/thumbs.py`. This makes three simple 9:16 covers: **A** a bold claim, **B** minimal and elegant, **C** a question or reaction.
2. Fill `publish.md` from `templates/publish/publish_template.md`:
   - **YouTube Shorts:** 4 titles, a description with sources, tags and a pinned comment.
   - **TikTok:** the hook text, caption, hashtags, cover and settings.
3. Claude delivers the MP4, the covers and `publish.md`. You upload them yourself.

## 4. Remake mode (only with the owner's permission)

To rebuild an existing clip in this style you need the rights holder's permission, and the result stays private.
- The method is in `references/remake/METHOD.md`.
- The phases are in `PHASES.md`, and the agent prompts in `AGENT_BRIEFS.md`.

| Phase | What happens |
|---|---|
| P1 Measure | Extract the frames and check the count. Three parallel Sonnet agents measure cuts/camera/motion, colour/grade/lighting, and depth/texture/characters/ink/captions into `reference/reports/`. |
| P2 Build | Fresh Opus builders write `cast.ts`, `sets.ts` and `shots.ts`. Shots with clear anchors are solved with `fit_layout.py` + `emit_cams.py`. |
| P3 Look rounds (≤3) | Each round is `bash tools/round.sh rN <frames> apply_roundN.py`: edit, build, stills and the `compare_metrics.py` table, in one call. The viewer agent looks only when the numbers pass. |
| P4 Bake, render, QA | `bake_all.sh`, `hyperframes render`, `short_qa.py`, then `sbs_final.py` sheets of 4 frames each. |
| P5 Verify | One fresh Opus verifier (medium effort, ~35 calls) on the final render, then `REPORT.md` with the scores and the token table. |

## 5. Token budget

- **One phase per session.** The handoff file is the only memory between phases.
- **No images in the working session.** Sheets are capped at 1600 px and 4 frames, and the viewer agent returns ≤150 words.
- **Edit, don't rewrite.** Use Edit or asserting `apply_roundN.py` scripts. Read big files with search or line ranges.
- **Small agents.** Each brief names its model, a tool-call cap and a ≤150-word answer. Start a fresh builder each round instead of resuming a long-running one.
- **Meter every session** with `python -I tools/token_report.py <session.jsonl>`.

## 6. Where files go

| Folder / file | What's in it |
|---|---|
| `SCRIPT.md` | Facts with sources, then the approved script |
| `HANDOFF.md` / `STATE.md` | The handoff between phase sessions |
| `voice/` | `voice.wav` and `words.json` |
| `engine/src/` | `story.ts`, `shots.ts`, `sets.ts`, `cast.ts` (never edit `core/`) |
| `audio/` | Sound scripts, `mix.wav`, stems |
| `assets/world3d.mp4` | The baked 3D layer |
| `out/` | Stills, sheets, QA reports, the final MP4 |
| `captions.json`, `compositions/captions.html` | Caption settings and the generated caption clip |
| `assets/logos/` | Logo files you supplied for captions |
| `thumbs/`, `thumbs.json`, `publish.md` | The 3 covers, their settings, the YouTube Shorts + TikTok publish kit |

## 7. Remotion (only when it has to be)

The original bridge short was built in Remotion + three.js (`templates/bridge/`, `src/videos/bridge/`). Use Remotion only when it has to be: to maintain an existing Remotion project like that one, or for a requirement HyperFrames cannot meet. Claude says why before choosing it; everything else uses HyperFrames. Its pipeline, look values and gotchas are in [`references/remotion_path.md`](../references/remotion_path.md).
- Every Remotion bundle copies `public/` (~1.3 GB) into the temp folder and never deletes it. Set `REMOTION_TMP` (or `TEMP`/`TMP`) to a large drive.
- Remotion writes a silent audio track: mux with `-map 0:v:0 -map 1:a:0`.

## 8. Quick rules

- Claude never silently stops. A stalled job is resumed automatically. If a phase has to stop, Claude tells you why, what is done and how to resume, and writes the same into `HANDOFF.md` / `STATE.md`.
- Story, characters and voice are always your own. Use reference material for the look, never for content.
- English only; one steady voice tone; jokes are researched real facts. Captions are on by default, in the house style with emoji (and your logos).
- Standard mix: music +3 dB, SFX −6 dB, voice unchanged.
- Every hold creeps (no static hold of 4+ frames). Impact shakes flip sign every frame and decay over 7 frames.
- Nothing pops into view. Keep film grain off.

Full detail, look values and gotchas: [`SKILL.md`](../SKILL.md).
