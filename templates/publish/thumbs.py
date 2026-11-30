"""Three simple, high-CTR thumbnails from the short's own frames -> thumbs/thumb_A_bold.jpg, thumb_B_minimal.jpg,
thumb_C_question.jpg (1080x1920), plus thumbs/preview.jpg (YouTube Shorts and TikTok covers are both 9:16).

usage (from the project root):  python -I tools/thumbs.py [thumbs.json]

Use frames with NO captions: out/bake/f_NNNN.png (the 3D layer), or a still grabbed from the render between phrases.
thumbs.json (every coordinate is in 1080x1920 frame pixels):
{
  "A": {"frame": "out/bake/f_0036.png", "crop": [0,160,1080,1880],      optional crop, scaled back to full frame
        "line1": "IT MELTED", "line2": "A CAR", "tag": "a skyscraper did it", "glow": [380,1180]},
  "B": {"frame": "out/bake/f_0500.png", "kicker": "LONDON'S", "title": "DEATH RAY",
        "sub": "built by accident · 2013", "beam": [600,820,540,1700]},  optional light beam from (x0,y0) to (x1,y1)
  "C": {"top": "out/bake/f_0100.png", "top_crop": [140,0,940,1422], "bottom": "thumbs/src/f1058.png",
        "bottom_crop": [0,330,1080,1290], "question": "A BUILDING DID THIS?", "arrow": [330,1280]}
}
Design rules: one focal subject, at most 2-5 words of headline, 2-3 colours, text in the top third (the Shorts UI covers
the bottom ~20 % and the right edge), high contrast, no clutter. A = bold claim, B = minimal and elegant, C = question/reaction.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1920
CFG = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "thumbs.json", encoding="utf-8"))
FONT_DIRS = ["C:/Windows/Fonts/", "/usr/share/fonts/truetype/msttcorefonts/", "/Library/Fonts/", "/System/Library/Fonts/Supplemental/"]
os.makedirs("thumbs", exist_ok=True)


def font(names, size, var=None):
    for d in FONT_DIRS:
        for n in names:
            if os.path.exists(d + n):
                f = ImageFont.truetype(d + n, size)
                if var:
                    try:
                        f.set_variation_by_name(var)
                    except Exception:
                        pass
                return f
    return ImageFont.load_default(size)


IMPACT = ["impact.ttf", "Impact.ttf", "ariblk.ttf", "Arial Black.ttf"]
COND = ["bahnschrift.ttf", "impact.ttf", "Impact.ttf"]
SANS_B = ["seguibl.ttf", "ariblk.ttf", "Arial Black.ttf"]


def load(p, box=None, size=(W, H)):
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    return (im.crop(box) if box else im).resize(size, Image.LANCZOS)


def text_c(d, y, s, f, fill, stroke=0):
    b = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    while b[2] - b[0] > W - 80 and f.size > 30:          # never wider than the frame
        f = f.font_variant(size=int(f.size * 0.93))
        b = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    d.text(((W - (b[2] - b[0])) / 2 - b[0], y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill="black")
    return y + b[3] - b[1]


def shade(h1, a0, col=(0, 0, 0)):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(h1):
        d.line([(0, y), (W, y)], fill=col + (int(a0 * (1 - y / h1)),))
    return g


def glow(im, cx, cy, r, col, a):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
    return Image.alpha_composite(im.convert("RGBA"), g.filter(ImageFilter.GaussianBlur(r * 0.45)))


out = []
if "A" in CFG:   # bold claim: warm grade, huge 2-line headline with ink stroke, small pill tag
    c = CFG["A"]
    im = ImageEnhance.Color(load(c["frame"], c.get("crop"))).enhance(1.25).convert("RGBA")
    if c.get("glow"):
        im = glow(im, *c["glow"], 420, (255, 190, 60), 150)
        im = glow(im, *c["glow"], 180, (255, 250, 220), 170)
    im = Image.alpha_composite(im, shade(760, 200))
    d = ImageDraw.Draw(im)
    y = text_c(d, 120, c["line1"], font(IMPACT, 210), "white", 10)
    text_c(d, y + 40, c["line2"], font(IMPACT, 290), (255, 200, 40), 12)
    if c.get("tag"):
        f = font(SANS_B, 50)
        tw = d.textbbox((0, 0), c["tag"], font=f)[2]
        d.rounded_rectangle([W / 2 - tw / 2 - 40, 1240, W / 2 + tw / 2 + 40, 1330], 45, fill=(0, 0, 0, 200))
        text_c(d, 1252, c["tag"], f, "white")
    out.append(("A_bold", im))

if "B" in CFG:   # minimal: darkened frame, one light accent, condensed two-tone type, thin rule
    c = CFG["B"]
    im = ImageEnhance.Brightness(ImageEnhance.Color(load(c["frame"], c.get("crop"))).enhance(0.85)).enhance(0.8).convert("RGBA")
    if c.get("beam"):
        x0, y0, x1, y1 = c["beam"]
        b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.polygon([(x0 - 40, y0), (x0 + 40, y0), (x1 + 180, y1), (x1 - 180, y1)], fill=(255, 215, 110, 190))
        bd.polygon([(x0 - 15, y0), (x0 + 15, y0), (x1 + 40, y1), (x1 - 40, y1)], fill=(255, 250, 220, 230))
        im = Image.alpha_composite(im, b.filter(ImageFilter.GaussianBlur(18)))
        im = glow(im, x1, y1, 320, (255, 160, 30), 235)
        im = glow(im, x1, y1, 110, (255, 255, 235), 230)
    im = Image.alpha_composite(im, shade(640, 235, (8, 14, 32)))
    d = ImageDraw.Draw(im)
    y = text_c(d, 120, c.get("kicker", ""), font(COND, 120, b"Bold SemiCondensed"), (210, 225, 255)) if c.get("kicker") else 120
    y = text_c(d, y + 25, c["title"], font(COND, 210, b"Bold Condensed"), (255, 196, 50))
    d.line([(W / 2 - 120, y + 70), (W / 2 + 120, y + 70)], fill=(255, 196, 50), width=6)
    if c.get("sub"):
        text_c(d, y + 95, c["sub"], font(COND, 52, b"SemiLight"), "white")
    out.append(("B_minimal", im))

if "C" in CFG:   # question / reaction: split frame, yellow band with the question, red arrow to the subject
    c = CFG["C"]
    im = Image.new("RGBA", (W, H))
    im.paste(load(c["top"], c.get("top_crop"), (W, 960)), (0, 0))
    im.paste(load(c["bottom"], c.get("bottom_crop"), (W, 960)), (0, 960))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 900, W, 1030], fill=(255, 214, 0))
    text_c(d, 912, c["question"], font(SANS_B, 78), (20, 20, 20))
    if c.get("arrow"):
        ax, ay = c["arrow"]
        d.polygon([(ax - 30, 1060), (ax + 30, 1060), (ax + 30, ay - 80), (ax + 70, ay - 80), (ax, ay),
                   (ax - 70, ay - 80), (ax - 30, ay - 80)], fill=(255, 40, 40), outline="black")
    out.append(("C_question", im))

sheet = Image.new("RGB", (len(out) * 380, 640), "white")
for i, (n, im) in enumerate(out):
    im = im.convert("RGB")
    im.save(f"thumbs/thumb_{n}.jpg", quality=92)
    sheet.paste(im.resize((360, 640)), (i * 380, 0))
sheet.save("thumbs/preview.jpg", quality=85)
print("wrote", ", ".join(f"thumbs/thumb_{n}.jpg" for n, _ in out), "+ thumbs/preview.jpg")
