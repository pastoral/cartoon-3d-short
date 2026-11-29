# Agent briefs that worked (pirates remake, Nov 2026)

Replace `<PROJECT>` and `<SCRATCH>`. Every agent reads `reference/CONTEXT.md` first. Agents may not edit project files and return their report as their final message; save it yourself to `reference/reports/`.

## Token rules for every brief (add them to the prompt)
- Every Opus agent runs at `effort: "medium"`. Never use max effort: it is the user's standing rule.
- Pass `model` on the Agent call:
  - **Sonnet** for (a)-(c) measurement, frame extraction, bake/render/QA runners and caption tables.
  - **Opus** for builders, the viewer and the verifier.
- Each prompt states a cap. Measurement ≤40 tool calls, builder ≤60, viewer ≤10, verifier ~35; no background scripts left running.
- Final message: ≤150 words (measurement reports may run to their stated word limit). Numbers, not adjectives.
- Builders check with `tools/compare_metrics.py` (text), and Read at most 2 sheets of ≤4 frames.
- Start a fresh builder per round with the fix list. Resuming an agent that already made 100+ calls re-sends its whole context on every call.

## (a) Cuts, camera moves, motion (general-purpose, Sonnet)
> You are a measurement analyst. Read <PROJECT>\reference\CONTEXT.md first. Topic: CUTS, CAMERA MOVES and MOTION for the reference 0–N s. Write scripts in <SCRATCH>\meas_cam\ (python cv2/numpy, ffmpeg). Do not edit project files. Measure per frame where useful:
> 1. Every hard cut, crossfade (start/end frame, blend curve), whip (frames of motion blur, direction).
> 2. Camera move segments: frame range, type (push, pan, tilt, whip, roll, rack), px/f translation at 1080x1920 via phase correlation or ECC on downscaled grey frames, %/f scale, roll deg, and the ease shape (ramp lengths, peak frame).
> 3. Motion-blur length in px during whips.
> 4. Character motion: bob amplitude/period, frames when expressions switch, arm moves, overlay pops (scale per frame, overshoot %).
> 5. A complete SHOT TABLE (first/last frame, content, transition in/out) and per-frame SCREEN PATHS (px) of every moving prop or overlay (hands, drops, walk-ins, pops): they go straight onto the engine's `overlay`.
> Final message: numeric report ≤ 600 words, a table of segments plus overlay timings. No adjectives without numbers.

## (b) Colour, grade, lighting (general-purpose, Sonnet)
> … Topic: COLOURS, GRADE and LIGHTING. Use full-res frames. For representative frames per beat:
> 1. Colours (dominant k-means hex) of sky top/horizon, sea near/far/crests, hulls lit vs shade, windows, stripes, skin, costume, flag, ink.
> 2. Grade: CIELAB median L*, Y p5/p50/p95, C* p50/p90, mean a*/b*, non-ink p5, corner/centre luma (vignette), grain std, glow halos.
> 3. Lighting: sun direction from cast shadows, lit/shade luma ratio, shadow hue, character tint day vs golden, rim light.
> 4. Any time-of-day transition: frames, and whether it is a crossfade or a sweep (fit a·A + (1−a)·B per frame).
> Final message: numeric report ≤ 400 words, tables, hex codes, ratios.

## (c) Depth, textures, characters, outlines, captions (general-purpose, Sonnet)
> … 1. Depth: background blur radius per beat (erf edge fits σ px on known-sharp edges), focus plane, fog/haze.
> 2. Textures: flat vs painted (32 px patch std), panel lines, water marks (shape, size, coverage), clouds.
> 3. Characters: head-heights tall, head w/h, eye size/spacing ÷ head width, pupils, mouth, limb width ÷ head width, hands, feet, outline width and colour, costume patterns, sidekick size.
> 4. World outlines: ink width near vs far, colour, which edges get lines.
> 5. Captions: font guess, cap and x-height, baseline y, fill, stroke, shadow, and the exact frame each caption appears/disappears (difference the caption band) with its text.
> Final message: numeric report ≤ 500 words, tables.

## Verifier (Opus, medium effort, never max: run ONCE on final render; use references/VIEWER_BRIEFS.md for intermediate fast-model checks)
> You are a strict visual verifier for a licensed shot-for-shot remake of <clip, section>. Compare OUR render to the REFERENCE. Do not edit any project files. Files: side-by-side sheet (pairs = reference | ours), our mp4, the reference mp4, full-res stills, gridded reference key frames, reference\reports\*.md. Scripts only in <SCRATCH>\verifyN\.
> Keep it efficient: at most ~35 tool calls, no scripts left running in the background, short printed output, images as compact sheets. Use frame numbering f1 = first frame (video index 0).
> Score out of 10: sharpness, framing & positioning, characters, colour day, colour golden/night, lighting, ink/outlines, textures, depth/blur, motion & timing (check named frame ranges frame by frame), overlays & captions. Then the top 6–8 remaining differences, each with frame and a measurable description. Final message ≤ 300 words, first line = overall score.

If a verifier stalls (waiting on its own background work), message it to report now with what it has.

## Viewer (Opus, throwaway: this is where images are looked at, so the phase session never holds them)
> You are a visual checker for a licensed remake. Do not edit files. Read these sheets (pairs are reference | ours): <paths, ≤4 frames each>.
> The current fix list is <list>, and the metrics already flagged <compare_metrics table rows>.
> Check: framing, character size and pose, expressions, props, colour, blur. At most 10 tool calls.
> Final message ≤150 words: a numbered list, most important first. Each item gives a frame, what is wrong in measurable terms (px, %, direction), and the likely file (story/sets/cast/shots). Say "no major issues" if there are none.

## Builder (Opus, fresh per round)
> You own <file> in <PROJECT>\engine\src. Read <PROJECT>\STATE.md and only these report sections: <...>.
> Fix only: <numbered fixes with frames>. Edit with Edit or an asserting apply script, never a full-file Write.
> Check each fix with `PORT=<p> bash tools/round.sh <name> <≤4 frames>`, and work from the metrics table. You may Read at most 2 sheets.
> ≤60 tool calls. Final message ≤150 words: what changed, the metrics before and after, and anything left.
