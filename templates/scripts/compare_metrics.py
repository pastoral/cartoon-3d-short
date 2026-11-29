"""Numbers before pictures: reference vs ours per frame, as one compact text table (no images enter the context).
Usage: python -I tools/compare_metrics.py <ref_dir> <ours_dir> <frames comma-separated> [--json]
  ref_dir:  reference/frames  (f_NNNN.jpg)     ours_dir: out/stills (f_NNNN.png, from stills.sh) or out/render_frames
Per frame (ours resized to the reference size):
  dL/da/db   mean CIELAB difference ours - ref (whole frame);  dEmax = worst of the 3x3 zones (mean-Lab Delta E)
  vig        corner/centre luma ratio, ref -> ours (vignette)
  bgS        background sharpness: log2(ours/ref) of Laplacian variance in the outer ring (+ = ours sharper; >1 = missing DOF blur)
  shift      framing offset in % of frame height (phase correlation of blurred grey; nan = layouts too different to align)
  edgeIoU    overlap of dilated edge maps (1 = same layout)
x marks a value past tolerance. Use it after every edit; send a sheet to the viewer only when the numbers pass
or the problem can't be measured (expressions, shapes)."""
import sys, os, json, cv2, numpy as np

TOL = dict(dL=5, dab=5, dEmax=10, vig=0.08, bgS=1.0, shift=3.0, edgeIoU=0.25)


def load(d, f):
    for ext in ("png", "jpg"):
        p = os.path.join(d, f"f_{f:04d}.{ext}")
        if os.path.exists(p):
            return cv2.imread(p)
    return None


def lab(img):
    return cv2.cvtColor(img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)


def zones(L, n=3):
    h, w = L.shape[:2]
    return [L[i * h // n:(i + 1) * h // n, j * w // n:(j + 1) * w // n].reshape(-1, 3).mean(0) for i in range(n) for j in range(n)]


def vig(g):
    h, w = g.shape; q = min(h, w) // 6
    c = np.mean([g[:q, :q].mean(), g[:q, -q:].mean(), g[-q:, :q].mean(), g[-q:, -q:].mean()])
    return c / max(g[h // 3:2 * h // 3, w // 3:2 * w // 3].mean(), 1e-3)


def ring_sharp(g):
    h, w = g.shape; m = np.ones_like(g, bool); m[h // 5:4 * h // 5, w // 5:4 * w // 5] = False
    return cv2.Laplacian(g, cv2.CV_32F)[m].var() + 1e-6


def edges(g):
    s = cv2.resize(g, (270, int(270 * g.shape[0] / g.shape[1])))
    return cv2.Canny((s * 255).astype(np.uint8), 60, 150)


def frame_metrics(r, o):
    o = cv2.resize(o, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_AREA)
    Lr, Lo = lab(r), lab(o)
    d = (Lo.reshape(-1, 3).mean(0) - Lr.reshape(-1, 3).mean(0))
    dE = max(float(np.linalg.norm(a - b)) for a, b in zip(zones(Lo), zones(Lr)))
    gr = cv2.cvtColor(r, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    go = cv2.cvtColor(o, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    er, eo = edges(gr), edges(go)
    sr, so = (cv2.GaussianBlur(cv2.resize(g, er.shape[::-1], interpolation=cv2.INTER_AREA), (0, 0), 3) for g in (gr, go))
    (dx, dy), resp = cv2.phaseCorrelate(sr, so, cv2.createHanningWindow(er.shape[::-1], cv2.CV_32F))
    k = np.ones((5, 5), np.uint8); a, b = cv2.dilate(er, k) > 0, cv2.dilate(eo, k) > 0
    return dict(dL=float(d[0]), da=float(d[1]), db=float(d[2]), dEmax=dE, vig_ref=float(vig(gr)), vig_ours=float(vig(go)),
                bgS=float(np.log2(ring_sharp(go) / ring_sharp(gr))), shift=float(100 * np.hypot(dx, dy) / er.shape[0]) if resp > 0.08 else float('nan'),
                edgeIoU=float((a & b).sum() / max((a | b).sum(), 1)))


def flags(m):
    x = []
    if abs(m["dL"]) > TOL["dL"]: x.append("L")
    if max(abs(m["da"]), abs(m["db"])) > TOL["dab"]: x.append("hue")
    if m["dEmax"] > TOL["dEmax"]: x.append("zone")
    if abs(m["vig_ours"] - m["vig_ref"]) > TOL["vig"]: x.append("vig")
    if abs(m["bgS"]) > TOL["bgS"]: x.append("dof" if m["bgS"] > 0 else "soft")
    if not m["shift"] <= TOL["shift"]: x.append("frame")
    if m["edgeIoU"] < TOL["edgeIoU"]: x.append("layout")
    return x


ref_dir, ours_dir, fl = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(",")]
res = {}
for f in fl:
    r, o = load(ref_dir, f), load(ours_dir, f)
    if r is None or o is None:
        print(f"f{f}: missing {'ref' if r is None else 'ours'}"); continue
    m = frame_metrics(r, o); m["x"] = flags(m); res[f] = m
if "--json" in sys.argv:
    print(json.dumps(res, indent=1)); sys.exit()
print(f"{'frame':>6} {'dL':>6} {'da':>6} {'db':>6} {'dEmax':>6} {'vig ref>ours':>13} {'bgS':>6} {'shift%':>7} {'edgeIoU':>8}  flags")
for f, m in res.items():
    print(f"{f:>6} {m['dL']:>6.1f} {m['da']:>6.1f} {m['db']:>6.1f} {m['dEmax']:>6.1f} {m['vig_ref']:>6.2f}>{m['vig_ours']:<6.2f} "
          f"{m['bgS']:>6.2f} {m['shift']:>7.1f} {m['edgeIoU']:>8.2f}  {'x ' + ','.join(m['x']) if m['x'] else 'ok'}")
bad = sum(1 for m in res.values() if m["x"])
print(f"{bad}/{len(res)} frames flagged (tol {TOL})")
