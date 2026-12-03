---
name: cartoon-3d-short
description: Make a ~55-70 s vertical cartoon story short in the "2D characters in a colourful 3D world" style (flat bean-head cartoon cards with ink outlines, painted 3D world with black ink lines, saturated sky, depth-of-field, gliding cameras, narration, SFX + score, captions with emoji/logos, plus a YouTube Shorts + TikTok publish kit with 3 covers), rendered with HyperFrames (default, GPU Chrome baked) or Remotion + three.js only when it has to be (an existing Remotion project, or a need HyperFrames cannot meet), or as a licensed shot-for-shot remake. Use when the user asks for a cartoon 3D short, "like the bridge short", "use the cartoon short skill", or a HyperFrames story video in this style.
---

# Cartoon 3D Story Short

## User Rules
- **Engine:** **HyperFrames is the default** for everything. Use Remotion only when it has to be: maintaining an existing Remotion project (the bridge short), or a requirement HyperFrames cannot meet. Say why before choosing Remotion.
- English only; one steady narrator tone; jokes are researched real facts.
- **Captions on by default** in the house style: phrase captions on dark translucent boxes, the spoken word in a light-blue capsule, key words stay highlighted, emoji after key words, and logos (only user-supplied files in `assets/logos/`) for brands/places the narration names. Generator: `templates/captions/make_captions.py`. No other on-screen labels.
- **Every short ends with a publish kit:** `publish.md` for YouTube Shorts + TikTok (titles, description, tags, hashtags, TikTok caption/hook text) and 3 simple 9:16 covers (bold / minimal / question) from `templates/publish/`. Never upload or post.
- Standard audio mix: music +3 dB, SFX -6 dB, voice unchanged (-14 LUFS target).
- **Tiered verification:** deterministic Python QA (`short_qa.py`, `check_look.py`) + fast/cheap model (`Sonnet`/`Flash`) for intermediate stills; **Opus 5.5 at medium effort ONLY for the final render audit (never max effort)**.
- **Opus effort:** run Opus 5.5 at **medium** effort wherever applicable (Agent `effort: "medium"`); never max.
- Save after every step; `"Just do it"` once the script is approved.
- **Never stall:** keep working until the phase's exit check passes. Run long jobs (bake, render, mix) in the background with keep-awake on, and watch them with a progress check (the newest file in `out/bake`, the log tail). When a job dies or stops writing for over 5 minutes, find the cause in its log and **resume it yourself** (`bake_all.sh` is incremental) without waiting to be asked. If you must stop (a blocker only the user can clear, a refused session start, a crash you can't fix), tell the user right away: **why it stopped, what is done, and the exact command or step to resume**, and write the same into `HANDOFF.md` under `## Stopped`.
- Reference material (`references/`) is private study only: never copy their scripts, shots, or characters, and never name the channel.

## Token-Budget Discipline (Mandatory)
1. **Never read `engine/src/core/` or `references/reports/*.md` or `references/archive/`** during normal short production. Edit ONLY `engine/src/{story,shots,sets,cast}.ts`.
2. **Phase-isolated execution:** split work into 4 phases (1: Script/Voice -> 2: 3D/Camera -> 3: Audio -> 4: Captions/Bake/Render/Audit -> 5: Publish kit) using a compact `HANDOFF.md` (<40 lines) between phases so context resets instead of snowballing. When a phase's exit check passes, **start the next phase session yourself** (`start_session`, initiation "user_asked", context "fresh", brief: read HANDOFF.md and run phase N); do the same for needed fix sessions. Don't wait for the user's click; fall back to a card only if the app refuses.
3. **Numbers before pixels:** run `tools/round_orig.sh` (`check_look.py`) or `compare_metrics.py` first. Never open `.jpg`/`.png` images in the main editing thread.
4. **Isolated throwaway viewers:** send compact sheets (<=4 frames, <=1200 px) to a fresh viewer subagent (`references/VIEWER_BRIEFS.md`).
5. **No noisy logs in context:** redirect build/bake logs to files and `tail` only on failure.

## Mode Router (Read ONLY the One Active Path)
- **Original story short with HyperFrames (default — use wherever applicable):** read `references/hyperframes_path.md`
- **Original story short with Remotion (only when it has to be — see Engine rule):** read `references/remotion_path.md`
- **Licensed shot-for-shot remake (HyperFrames, owner permission required):** read `references/remake/METHOD.md`
- **Visual checks & final audit prompts:** read `references/VIEWER_BRIEFS.md`

## Story Formula (~3.7 words/s, 55-70 s)
1. **Hook:** the absurd true fact in one line.
2. **Setting:** year, place, pride (present tense, concrete details).
3. **Action:** 3–4 escalating beats, each bigger.
4. **Snap:** the moment it breaks.
5. **Deadpan double line:** `"Luckily ... / Unluckily ..."`.
6. **Explanation:** one physics/science idea via an everyday analogy.
7. **Consequence:** the rule or legacy it created.
8. **Callback twist:** short ironic ending on the last word. Never narrate what the viewer already sees.

## Locked Look Values (Already Encoded in `templates/`)
- **Day preset:** sun az 75 / el 48, lit `[1.58, 1.5, 1.33]`, shade `[0.30, 0.29, 0.36]`, lift `[0.05, 0.06, 0.11]`, sky `#3e7fd2` -> `#b8d0ec`, fog = horizon `25->300 m`, `sat 1.08`.
- **Golden preset:** sun az 6 / el 7 (backlit), key `#FFB36B x1.5`, violet-blue shade (`#444380`), sky `#ffc47c` -> `#8a6f8a`, peach fog past 50 m.
- **Ink:** world `#000`/`#030303` (3–6 px scaled to height); character plum `#241726` on `NOINK` layer (never double-outlined by world ink).
- **Characters:** bean head (h/w ~0.94, narrower chin), ~3.5 head-heights tall, stick limbs ~0.055 HW, eyes 0.26 HW apart, no blush/catchlights, blinks 0.5–2.3 s (4 f), walk bob 3–7 %.
- **Camera:** hard cuts on big jumps; smootherstep glides 18–40 f; every hold creeps (0.15–0.35 %/f push-in, never static >=4 f); impact shakes flip sign each frame over 7 f; 4–5° rolls; foreground props in ~1/3 of shots.
- **Post:** keep film grain OFF (quadruples file size).

## Critical Readability Traps
- **Swings:** always 2 ropes to a wide plank clearing the A-frame (1 rope behind a kid reads as a hanging).
- **Near lens:** keep props/flotsam >2 m from the lens; foreground props must be recognisable, never a cut-off blob.
- **Flags & signs:** use period-correct flags; give painted signs unlit materials so side sun doesn't turn them grey-blue.
- **Golden rim:** inner rim only on head/torso (offset outer copy makes a picture-frame halo).
- **Railings:** keep lens ~2.5 m up so rails cross legs, not torsos.
