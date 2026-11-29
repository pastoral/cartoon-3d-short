# HyperFrames path: proven look values and gotchas (load when a bug or a look question comes up, not up front)

## Look values proven on the HyperFrames path
- Shading: two-tone `lambert 0`, `term 0.02`; `PCFShadowMap` (hard shadows); no bloom; flat cards (`charGrad 0`, `bodyGrad 0`).
- Ink: #000, 6→3 px, drawn **after** the lens passes, so outlines stay sharp over a blurred background.
- Resolution: 2× supersample (2160×3840, MSAA off) with a box downscale, plus an unsharp mask (0.6 / 1 px). The reference was sharpened.
- Motion blur: averaged sub-frames, 180° shutter (full shutter on whips); sub-frame count from the measured screen motion at 10 m depth.
- Character cards: texture density from projected size (≥1 texel per output px), with an LRU cache of 40 textures.

## Gotchas from the pirates remake
- **Prism walls must wind outward.** DoubleSide flips back-face normals, and inward-wound hulls rendered fully in shade.
- **Character card plane anchored at the foot:** `translate(0, (footY − h/2)·SU, 0)`. The wrong sign put every pirate under the deck.
- **Cards are children of set roots:** place them in set-local coordinates and pass the origin only for the yaw-to-camera. Adding it twice moved cards 3 km away.
- **`InstancedMesh` needs `frustumCulled = false`.** Its bounds are the base box at the origin, so containers vanished.
- **Motion-blur "ghosting"** means a camera step between keys (34 px/f at f59→61), not a blur bug. Check `camAt` across sub-frame times.
- **The LensBlur EffectPass showed no effect** in a standalone postprocessing 6.36 composer (cInf 25 did nothing; it works under R3F/Remotion). Verify blur on a test frame. The rack focus was done as a display-space canvas blur matched on Laplacian variance (σ 1.2 → 0).
- **Keep props on the hull.** Containers overhung a 34 m bow taper; use a blunt bow (12 m) and stacks up to the stem, as the reference draws them.
- **Card-only measurements lie about the world:** derive ship freeboard and size from on-screen heights against the solved horizon.
- **Stale `debug.html` bundles:** the page cache-busts `world.js`. A fresh puppeteer profile always loads the current build.
- **Stop `hyperframes preview` and close debug tabs before render or bake** (GPU contention). `hyperframes reverse` needs Pro; on Free, do its steps by hand.

## Gotchas from the second remake (35 s, 1050 frames, 720x1280)
- **Invisible characters.** A card material compiled without a map never picks one up later (three only recompiles on `needsUpdate`). Give every card a blank map at construction; `templates/remake/engine/src/world.ts` does this.
- **Card roll pivots on the anchor (the foot).** A rolled tumbleweed card sank underground. Spin round props inside the drawing (`opts.t`).
- **Never append `//` comments to a code line in an edit script.** It silently commented out the rest of the line, and the hen coop vanished from the ending. Use `/* */`, or put the comment on its own line.
- **Nothing may pop into view.** QA flags a visibility switch. Hide an object that must appear later inside something that leaves first (fields inside the house row that lifts away).
- **Frame numbering.** Extract with `tools/extract_frames.sh` and check the count: it re-encodes the cut, because a `-c copy` cut gave 1053 frames for 1050. A repeated first frame can be in the source itself, so check that before shifting a timeline.
- **Don't depend on the npx cache.** Its puppeteer-core vanished between sessions. The engine now installs `puppeteer-core` itself, and `bake.mjs` resolves it from `engine/node_modules`.
- **Many shots, many framings.** With 25+ framings, cameras were matched by iterating side-by-side stills (11 rounds) instead of `fit_layout.py`, and framing scored only 5-6. Solve shots with clear anchors (horizon, ground lines, known props) with fit_layout, and keep by-eye iteration for the rest.
- **Verifier runs.** Cap the verifier's tool calls (~35) and forbid background scripts. The first verifier timed out, and the second waited on its own script until told to report.
