"""Phrase captions with capsule highlight, emoji and logos -> compositions/captions.html (a live HyperFrames clip).

usage (from the project root):  python -I tools/make_captions.py [captions.json]

The style (house default for original shorts):
- small sentence-case Outfit words build up phrase by phrase on up to 2 lines;
- each line sits on its own dark translucent rounded box that grows as words appear;
- the word being spoken sits in a light-blue capsule (black bold), earlier words drop to regular light grey;
- key words keep the capsule after they are spoken;
- an emoji, or a small logo image, pops in right after chosen words.

Inputs: voice/words.json ([{w,s,e}]), shots.json ({"shots":[{id,a,b}]}, 1-based frames), captions.json (below).
Edit captions.json, never the generated html. Every key is optional.
{
  "fps": 30, "duration": 71.0,
  "y_default": 70,                         block centre, % of frame height
  "y_override": {"shot_id": 84},           per-shot centre where y_default would cover the action
  "line_max": 20,                          characters per line
  "capsule": "#8fd6ff",                    capsule colour (light blue default)
  "fix": {"walkie-scorchie.": "Walkie-Scorchie."},   spelling fixes, keyed by the lower-case spoken word
  "keywords": ["melted", "car.", "death#0"],         lower-case word with punctuation; "#n" = nth occurrence (default 0)
  "emoji": {"car.": "🚗", "sun.": "🌞"},
  "logos": {"nasa": "assets/logos/nasa.png"}         PNG/SVG the user supplied or approved; path relative to index.html
}
Logos: use only for real brands, places or organisations the narration names, from files the user supplied or approved
(assets/logos/). Never fetch or draw a logo yourself. A logo takes the emoji slot for that word.
"""
import html
import json
import os
import re
import sys

ROOT = os.getcwd()
CFG = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "captions.json"), encoding="utf-8"))
W = json.load(open(os.path.join(ROOT, "voice", "words.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(ROOT, "shots.json"), encoding="utf-8"))["shots"]
FPS, DUR = CFG.get("fps", 30), float(CFG["duration"])
Y_DEFAULT, Y_OVERRIDE = CFG.get("y_default", 70.0), CFG.get("y_override", {})
LINE_MAX, CAP, FIX = CFG.get("line_max", 20), CFG.get("capsule", "#8fd6ff"), CFG.get("fix", {})


def keyed(d):
    """{"word#n": v} or {"word": v} -> {(word, n): v}"""
    out = {}
    for k, v in d.items():
        w, _, n = k.lower().partition("#")
        out[(w, int(n or 0))] = v
    return out


KEYWORDS = keyed({k: True for k in CFG.get("keywords", [])})
EMOJI, LOGOS = keyed(CFG.get("emoji", {})), keyed(CFG.get("logos", {}))

# 1. merge split hyphen tokens ("brand" "-new" -> "brand-new"), mark keywords / emoji / logos
words, seen = [], {}
for w in W:
    t = w["w"].strip()
    if not t:
        continue
    if t.startswith("-") and words:
        words[-1] = {**words[-1], "w": words[-1]["w"] + t, "e": float(w["e"])}
    else:
        words.append({"w": t, "s": float(w["s"]), "e": float(w["e"])})
for w in words:
    k = w["w"].lower()
    n = seen.get(k, 0)
    seen[k] = n + 1
    w["key"] = (k, n) in KEYWORDS
    w["logo"] = LOGOS.get((k, n))
    w["emo"] = None if w["logo"] else EMOJI.get((k, n))
    w["w"] = FIX.get(k, w["w"])
    for p in [w["logo"]] if w["logo"] else []:
        if not os.path.exists(os.path.join(ROOT, p)):
            sys.exit(f"make_captions: logo file missing: {p}")


def lines_of(ws):
    out, cur = [], []
    for w in ws:
        if cur and len(" ".join(x["w"] for x in cur + [w])) > LINE_MAX:
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


# 2. phrases end at . ? !, at a pause >= 0.35 s, at a comma followed by a pause >= 0.2 s, or before a 3rd line
phrases, cur = [], []
for i, w in enumerate(words):
    nxt = words[i + 1] if i + 1 < len(words) else None
    if cur and len(lines_of(cur + [w])) > 2:
        phrases.append(cur)
        cur = []
    cur.append(w)
    gap = (nxt["s"] - w["e"]) if nxt else 9
    if nxt is None or re.search(r"[.!?]$", w["w"]) or gap >= 0.35 or (w["w"].endswith(",") and gap >= 0.2):
        phrases.append(cur)
        cur = []


def shot_at(t):
    f = int(t * FPS) + 1
    for s in SHOTS:
        if s["a"] <= f <= s["b"]:
            return s["id"]
    return SHOTS[-1]["id"]


css = f"""
    @font-face {{ font-family: 'Segoe UI Emoji'; src: local('Segoe UI Emoji'); }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cap {{ position: absolute; left: 60px; width: 960px; transform: translateY(-50%); text-align: center; visibility: hidden;
      font-family: 'Outfit', sans-serif; font-size: 62px; line-height: 1.12; letter-spacing: 0.2px; }}
    .ln {{ display: block; margin: 0 0 7px 0; }}
    .box {{ display: none; padding: 3px 18px 7px 18px; border-radius: 14px; background: rgba(18, 18, 22, 0.74); }}
    .w {{ display: none; color: #cfcfd2; font-weight: 400; margin-left: 0.26em; border-radius: 9px; padding: 0 0 2px 0; }}
    .w.f {{ margin-left: 0; }}
    .e {{ display: none; margin-left: 0.14em; font-family: 'Segoe UI Emoji', sans-serif; font-size: 1.0em; }}
    .lg {{ display: none; margin-left: 0.16em; height: 0.92em; width: auto; vertical-align: -0.12em; }}
    .w.k {{ color: #0b1622; font-weight: 700; background: {CAP}; padding: 0 9px 2px 9px; }}
"""
ON = f'color: "#0b1622", fontWeight: 700, backgroundColor: "{CAP}", paddingLeft: 9, paddingRight: 9'
OFF = 'color: "#cfcfd2", fontWeight: 400, backgroundColor: "rgba(0,0,0,0)", paddingLeft: 0, paddingRight: 0'
POP = '{{ display: "inline-block", scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.14, ease: "back.out(2.6)", immediateRender: false }}'
rows, tw, meta = [], [], []
for pi, ph in enumerate(phrases):
    pid = f"p{pi:03d}"
    start = max(0.05, ph[0]["s"] - 0.03)
    nxt = phrases[pi + 1][0]["s"] - 0.03 if pi + 1 < len(phrases) else DUR
    end = min(nxt, ph[-1]["e"] + 0.5, DUR - 0.03)
    sid = shot_at((start + end) / 2)
    y = Y_OVERRIDE.get(sid, Y_DEFAULT)
    lns, k, order = [], 0, []
    for li, ln in enumerate(lines_of(ph)):
        spans = []
        for j, w in enumerate(ln):
            cls = "w" + (" f" if j == 0 else "") + (" k" if w["key"] else "")
            spans.append(f'<span class="{cls}" id="{pid}w{k}">{html.escape(w["w"])}</span>')
            if w["emo"]:
                spans.append(f'<span class="e" id="{pid}e{k}">{w["emo"]}</span>')
            if w["logo"]:
                spans.append(f'<img class="lg" id="{pid}e{k}" src="{html.escape(w["logo"])}" alt="">')
            order.append((k, li, j, w))
            k += 1
        lns.append(f'<div class="ln"><span class="box" id="{pid}b{li}">{"".join(spans)}</span></div>')
    rows.append(f'    <div id="{pid}" class="cap" style="top:{y * 19.2:.0f}px">{"".join(lns)}</div>  <!-- {sid} -->')
    tw.append(f'    tl.set("#{pid}", {{ visibility: "visible" }}, {start:.3f});')
    prev = None
    for k, li, j, w in order:
        t = max(start, w["s"] - 0.03)
        if j == 0:
            tw.append(f'    tl.set("#{pid}b{li}", {{ display: "inline-block" }}, {t:.3f});')
        tw.append(f'    tl.set("#{pid}w{k}", {{ display: "inline"' + ("" if w["key"] else f", {ON}") + f' }}, {t:.3f});')
        if w["emo"] or w["logo"]:
            tw.append(f'    tl.fromTo("#{pid}e{k}", {POP.format()}, {t + 0.04:.3f});')
        if prev is not None and not prev[1]["key"]:
            tw.append(f'    tl.set("#{pid}w{prev[0]}", {{ {OFF} }}, {t:.3f});')
        prev = (k, w)
    tw.append(f'    tl.set("#{pid}", {{ visibility: "hidden" }}, {end:.3f});')
    meta.append({"id": pid, "start": round(start, 3), "end": round(end, 3), "shot": sid, "y": y,
                 "lines": [" ".join(w["w"] for w in ln) for ln in lines_of(ph)]})

doc = f"""<template>
  <style>{css}  </style>
  <!-- Phrase captions generated by tools/make_captions.py from voice/words.json + captions.json ({len(meta)} phrases). Edit captions.json, not this file. -->
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(rows)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tw)}
    tl.set({{}}, {{}}, {DUR});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
open(os.path.join(ROOT, "compositions", "captions.html"), "w", encoding="utf-8").write(doc)
json.dump(meta, open(os.path.join(ROOT, "out", "captions_phrases.json"), "w"), indent=1)
print(f"{len(meta)} phrases, {sum(w['key'] for w in words)} keywords, "
      f"{sum(bool(w['emo']) for w in words)} emoji, {sum(bool(w['logo']) for w in words)} logos")
