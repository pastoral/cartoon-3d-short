# Claude Animated Shorts

The free Claude skill from the video **"How to Make Viral Animated Shorts Using Claude (Full Workflow)"**.

It makes 55-70 s vertical animated story shorts: 2D characters in a colourful 3D world, with ink outlines, a painted town, lens blur, gliding cameras, a march score and sound effects. Everything is rendered on your own PC with three.js and HyperFrames (the 3D layer is baked in GPU Chrome), with no AI video generator.

Proven on **The Bridge That Fell for a Song**, a 67 s short about the 1831 Broughton bridge.

## What's inside
| Path | What it is |
|---|---|
| `SKILL.md` | The skill: the full pipeline, every rule, every fix, and the final look values |
| `docs/WORKFLOW.md` | Step-by-step workflow, idea to final render ([PDF](docs/WORKFLOW.pdf)) |
| `templates/bridge/` | The full source of the bridge short: world, characters, ink, lens blur, grade, story/camera |
| `templates/audio/` | The synthesized sound: SFX, march music, the mix with ducking and loudness |
| `templates/scripts/` | Stills, side-by-side sheets, shot merge and frame-by-frame QA helpers |
| `references/STYLE_BIBLE.md` | The script and visual formula measured from 20 reference shorts |
| `references/reports/` | Seven measured reports: motion, depth, textures, characters, lighting, outlines, grade |
| `references/frames/` | 38 full-size reference frames (540x960) to compare your frames against |
| `references/sheets/` | 20 contact sheets, one per reference short, 60 frames each (1,200 frames) |

## Install
1. Copy this folder to `~/.claude/skills/cartoon-3d-short/` (clone it there, or download the ZIP).
2. You need [HyperFrames](https://www.npmjs.com/package/hyperframes) (the default engine; the three.js layer is baked in GPU Chrome), plus Node, Python 3, ffmpeg and Chrome. Remotion with `@remotion/three` is needed only when Remotion has to be used (an existing Remotion project, or a need HyperFrames cannot meet).
3. In Claude Code, say: *"Use the cartoon short skill and make a short about …"*.

Claude then follows `SKILL.md`: topic and facts, then script, then voice, then the shot plan in `story.ts`, then stills, then renders. Agents check your frames against the reports and the frames, and you get the final 2K render and sound mix.

## Notes
- Remotion path only: set `REMOTION_TMP` to a folder on a big drive. Every Remotion bundle copies `public/` (~1.3 GB) into the temp folder.
- Story, characters and voice should always be your own. Use the references for the look, not the content.

## License
The code and docs are MIT (see `LICENSE`). The reference frames are included for style study only.

## Added 2026-11-22: HyperFrames path and remake mode
- `templates/hyperframes/`: HyperFrames project skeleton (baked 3D video + live captions/overlays/audio).
- `templates/pirates/`: standalone three.js engine for the HyperFrames path. Not published: it recreates a third-party scene. Start a new world from the `templates/bridge` look modules instead.
- `templates/remake/`: `fit_layout.py` (camera + layout least-squares solve), `emit_cams.py`, `solve_cam.py`, example keys and results.
- `templates/scripts/`: + `bake.mjs` (GPU Chrome bake), `stills.sh`, `snap.sh`, `sbs.py`.
- `references/remake/`: the remake method and the agent briefs.

## Added 2026-11-24: generic remake engine (second remake: 35 s, 1050 frames, 720x1280)
- `templates/remake/engine/`: a generic shot-list engine for remakes (any output size, set registry, card pool,
  screen-space overlays on measured paths, measured crossfade curves, display-space dim/blur). Ships with small
  original example content; `setup.sh` copies the shared look modules from `templates/bridge`.
- `templates/scripts/`: `bake.mjs` (own port, resolves puppeteer-core from the engine, `-` defaults), `bake_all.sh`
  (retries + encode), `extract_frames.sh` (re-encoded cut + frame-count check), `captions_from_table.py`,
  `sbs_final.py` (reference | render sheets), updated `stills.sh`.
- SKILL.md / METHOD.md / AGENT_BRIEFS.md: lenses from measured motion, overlays for measured screen paths, verifier
  caps and claim checks, and the new gotchas.
- `references/knox_example/`: a worked example (numbers + 10 gridded key frames). Not published: it contains frames from a third-party video.
