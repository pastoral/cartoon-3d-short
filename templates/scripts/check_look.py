"""0-token numeric look QA for original shorts (no reference frames required).
Usage: python -I tools/check_look.py <stills_dir> <frames comma-separated> [--preset day|golden] [--json]
Computes per-frame:
  luma   median Rec.709 Y (0..1)
  p5     5th percentile Y excluding near-black ink (Y >= 0.06)
  p98    98th percentile Y
  sat    mean HSV saturation (0..1)
  vig    corner / centre luma ratio
  ink%   % pixels with Y < 0.08
  edge%  Canny edge pixel % on 270px-wide grey
Run after every edit; only send a sheet to a viewer agent when numbers pass or can't measure expressions/framing."""
import sys, os, json, cv2, numpy as np

PRESETS = {
    "day":    dict(luma=(0.38, 0.68), p5=0.14, p98=0.98, sat=(0.22, 0.68), vig=(0.50, 1.10), ink=(0.5, 25.0)),
    "golden": dict(luma=(0.26, 0.60), p5=0.10, p98=0.99, sat=(0.25, 0.72), vig=(0.45, 1.10), ink=(0.5, 25.0)),
}


def load(d, f):
    for ext in ("png", "jpg", "jpeg"):
        p = os.path.join(d, f"f_{f:04d}.{ext}")
        if os.path.exists(p):
            return cv2.imread(p)
    return None


def vig(g):
    h, w = g.shape
    q = max(1, min(h, w) // 6)
    c = np.mean([g[:q, :q].mean(), g[:q, -q:].mean(), g[-q:, :q].mean(), g[-q:, -q:].mean()])
    return float(c / max(g[h // 3:2 * h // 3, w // 3:2 * w // 3].mean(), 1e-3))


def metrics(img):
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    y = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    non_ink = y[y >= 0.06]
    p5 = float(np.percentile(non_ink, 5)) if non_ink.size else 0.0
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32) / 255.0
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    sw = 270
    sh = max(1, int(sw * g.shape[0] / g.shape[1]))
    sm = cv2.resize(g, (sw, sh), interpolation=cv2.INTER_AREA)
    edges = cv2.Canny((sm * 255).astype(np.uint8), 60, 150)
    return dict(
        luma=float(np.median(y)),
        std=float(y.std()),
        p5=p5,
        p98=float(np.percentile(y, 98)),
        sat=float(hsv[:, :, 1].mean()),
        vig=vig(g),
        ink=float((y < 0.08).mean() * 100.0),
        edge=float((edges > 0).mean() * 100.0),
    )


def flags(m, P):
    x = []
    if m["std"] < 0.02: x.append("blank")
    if m["luma"] < 0.05: x.append("black")
    elif m["luma"] > 0.93: x.append("white")
    elif not (P["luma"][0] <= m["luma"] <= P["luma"][1]): x.append("luma")
    if m["p5"] < P["p5"]: x.append("crush")
    if m["p98"] > P["p98"]: x.append("clip")
    if not (P["sat"][0] <= m["sat"] <= P["sat"][1]): x.append("sat")
    if not (P["vig"][0] <= m["vig"] <= P["vig"][1]): x.append("vig")
    if not (P["ink"][0] <= m["ink"] <= P["ink"][1]): x.append("ink")
    return x


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit("usage: check_look.py <stills_dir> <frames comma-separated> [--preset day|golden] [--json]")
    stills_dir, fl = args[0], [int(v) for v in args[1].split(",") if v.strip()]
    preset = "day"
    if "--preset" in args:
        preset = args[args.index("--preset") + 1]
    if preset not in PRESETS:
        sys.exit(f"unknown preset {preset}; choose day or golden")
    P = PRESETS[preset]

    res = {}
    for f in fl:
        im = load(stills_dir, f)
        if im is None:
            print(f"f{f}: missing")
            continue
        m = metrics(im)
        m["x"] = flags(m, P)
        res[f] = m

    if "--json" in args:
        print(json.dumps(res, indent=1))
        return

    print(f"{'frame':>6} {'luma':>6} {'p5':>6} {'p98':>6} {'sat':>6} {'vig':>6} {'ink%':>6} {'edge%':>6}  flags ({preset})")
    for f, m in res.items():
        fl_str = "x " + ",".join(m["x"]) if m["x"] else "ok"
        print(f"{f:>6} {m['luma']:>6.2f} {m['p5']:>6.2f} {m['p98']:>6.2f} {m['sat']:>6.2f} {m['vig']:>6.2f} {m['ink']:>6.1f} {m['edge']:>6.1f}  {fl_str}")
    bad = sum(1 for m in res.values() if m["x"])
    print(f"{bad}/{len(res)} frames flagged")


if __name__ == "__main__":
    main()
