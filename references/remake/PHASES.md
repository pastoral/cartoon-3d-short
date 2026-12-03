# Remake phases: one fresh session per phase, STATE.md as the only handoff

Why: a 30 s remake run as a single session cost ~430M tokens. 74 % of that was one main thread, which made 703 calls at an average context of ~430K and carried 83 images.

A fresh session per phase keeps each phase's context under ~150K. Each phase reads `STATE.md` plus the files listed under "Read" below. It never reads earlier transcripts.

## Rules for every phase
- **Start:** read `STATE.md`, then only the files listed under the phase's "Read" entry.
- **End:**
  - update `STATE.md`: phase done, decisions, open fixes with frame numbers, scores, the exact next command;
  - run `python -I tools/token_report.py <this session's jsonl>` and add its TOTAL line to `STATE.md`'s cost log;
  - start the next phase yourself as a new session (`start_session`, initiation "user_asked", context "fresh", brief "read <project>/STATE.md and run phase N"); don't wait for the user's click (fall back to a card only if the app refuses).
- **Images:** never Read an image in the phase session. Sheets go to a viewer agent (`AGENT_BRIEFS.md`).
- **Batching:** batch shell work. One `round.sh` call per look round; one `bake_all.sh` call for the whole bake.
- **Long jobs:** run anything over ~2 min in the background, and request keep-awake for bakes and renders.
- **Never stall:** watch background jobs (newest output file, log tail). If one dies or stops writing for >5 min, read its log, fix it and resume it yourself. If the phase must stop, tell the user at once why, what is done and the exact resume command, and add a `## Stopped` section to `STATE.md`.

## P1 Measure (Sonnet agents, main session Opus)
- **Read:** the request, `references/remake/METHOD.md` §1, and `AGENT_BRIEFS.md` (a–c).
- **Do:**
  1. Create the project and run `tools/extract_frames.sh`, checking the frame count.
  2. Make the grid sheets.
  3. Write `reference/CONTEXT.md` (beat brief). The main session may look at **one** 4-frame grid to write it, or hand that to the viewer.
  4. Launch the 3 measurement agents in parallel, each on Sonnet with a ≤40-call cap, and save their reports to `reference/reports/`.
- **Exit check:** all 3 reports exist, and the shot table covers every frame.

## P2 Build (Opus builders, one per file)
- **Read:**
  - `STATE.md`;
  - `reference/reports/*.md` (the numbers, not the images);
  - `templates/remake/engine/README.md`.
- **Do:**
  1. Write `story.ts` looks from the colour report.
  2. Have one fresh builder each write `cast.ts`, `sets.ts` and `shots.ts` (≤60 calls, ≤2 small sheets each; they check with `compare_metrics.py`).
  3. Solve shots that have clear anchors with `fit_layout.py` + `emit_cams.py`.
- **Exit check:** `npm run build && npm run check` passes, and `tools/round.sh p2 <4 key frames>` runs.

## P3 Look rounds (≤3)
- **Read:** `STATE.md` (fix list), and the report sections the fixes name.
- **Do, per round:**
  1. Write `apply_roundN.py` (asserting edits) for the fix list.
  2. Run `tools/round.sh rN <frames>`, using ≤4 frames per sheet and several sheets if needed.
  3. Fix whatever the metrics flag; this costs no images.
  4. When the numbers pass, or the problem is unmeasurable (faces, shapes, props), send the sheet paths to **one viewer agent**. Its ≤150-word list becomes the next round's fix list.
  5. For a fix that needs real building (a new prop, a set rework), start a **fresh** builder with the fix list and file owner. Don't resume an old one.
- **Exit check:** 3 rounds done, or the viewer reports no item above "minor".

## P4 Bake, render, QA (Sonnet runner)
- **Read:** `STATE.md`, and the HyperFrames-path section of SKILL.md.
- **Do:**
  1. Request keep-awake.
  2. Run `bake_all.sh` in the background.
  3. Run `hyperframes check` + `render`.
  4. Run `short_qa.py` with `tools/shots.json` (shots, xfade windows, planned fast moves).
  5. Run `sbs_final.py` on the render: 3–4 sheets of 4 key frames each.
- A Sonnet agent can run the whole phase and report the QA summary in ≤150 words.
- **Exit check:** QA is clean, apart from planned fast moves.

## P5 Verify and report (Opus verifier at medium effort, ~35-call cap)
- **Read:** `STATE.md`, and the verifier brief.
- **Do:**
  1. Run **one** fresh verifier on the final render.
  2. Check its claims, then write `REPORT.md`: scores, open items, and the `token_report.py --md` table of every phase session.
  3. Deliver with SendUserFile.
- **Exit check:** the user has the MP4, the comparison sheet and `REPORT.md`.

## Targets
- Peak context under ~150K per phase.
- Under ~60M tokens for the whole remake.
- The verifier score holds at ≥6, as in the single-session runs.
