# STATE — <project name>  (the ONLY handoff between phase sessions; keep it under ~60 lines)

## Project
- dir: <absolute project dir>      port: <8766+>      ref: reference/source_<N>s.mp4 (<frames> frames, <W>x<H> @<fps>)
- output: <W>x<H> @<fps>, <dur> s; audio: <original | new>; captions: <yes/no, table tools/captions.txt>
- permission: owner's permission stated by the user on <date>; result stays private

## Phase
- done: <P1 ...>          next: <P3 round 2>
- next command: `<e.g. PORT=8767 bash tools/round.sh r2 5,110,150,898 tools/apply_round2.py>`

## Decisions (do not re-litigate)
- <e.g. hall at origin, balcony at x 4000; sunset faces away from the castle>
- <e.g. falling balls and the thrown inventor are screen-space overlays on measured paths>

## Open fixes (frame numbers, measurable; owner file)
1. <f5-110: hall dL -14, da +8.5 vs ref (too dark, too magenta) -> story.ts hall look>
2. <f110/150: bgS +2 (missing background blur, ref sigma 4-5) -> shots.ts blurAt>

## Known gaps accepted
- <e.g. dragon geometry cruder than the reference's sculpted dragons>

## Scores
| when | verifier | overall | notes |
|---|---|---|---|

## Cost log (token_report.py TOTAL line per phase session)
- P1: <...>
