// READ-ONLY CORE MODULE — do not read or edit during normal short production.
// Reusable timeline types, easing, camera interpolation, and crossfade layering.
import type { GradeParams } from "./grade";
import type { CharOpts } from "../cast";

export type V3 = [number, number, number];
export type C3 = [number, number, number];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };

export type Look = {
  sky: { c: string[]; e: number[] }; clouds: boolean; fog?: [string, number, number];
  sunAz: number; sunEl: number;          // degrees; az from the set's -z axis (+ = toward +x), el above the horizon
  lit: C3; shade: C3; lift: C3; sat: number; charTint: C3; charGrad?: number; bodyGrad?: number;
  emissive?: string;                     // optional add-on for set materials that ask for it (e.g. night tint)
  grade: GradeParams;
};

/** a 2D card in the world: cast.ts drawing on a camera-facing plane anchored at `anchor` (foot by default) */
export type CastE = { key: string; opts?: CharOpts; pos: V3; scale?: number; anchor?: "foot" | "rim"; yaw?: number; roll?: number; screen?: boolean; shadow?: boolean; order?: number };
/** a screen-space overlay (px at OUT_W x OUT_H): use for anything whose SCREEN path was measured (hands, pops, drops) */
export type Ov = { key: string; opts?: CharOpts; x: number; y: number; h: number; anchor?: "top" | "center" | "foot"; alpha?: number; roll?: number };
export type Key = { f: number; pos: V3; look: V3; fov: number; roll?: number; ease?: "glide" | "in" | "out" | "linear" | "hold" };
export type Shot = {
  id: string; set: string; a: number; b: number; look: string; lookAt?: (f: number) => string;
  keys: Key[]; camFn?: (f: number) => Cam;
  cast?: (f: number) => CastE[]; overlay?: (f: number) => Ov[];
  props?: (f: number) => Record<string, unknown>;          // free-form state for the set's update() (flyers, props ...)
  dof?: (f: number) => { cInf: number; focus?: number };    // thin-lens blur (verify it works in your composer!)
  blurAt?: (f: number) => number;                            // whole-frame display-space blur sigma (px at OUT_W)
  dimAt?: (f: number) => [number, number];                   // display-space multiply, frame top / bottom
  shutterAt?: (f: number) => number; extraBlurPx?: (f: number) => number; shadowR?: number;
  fadeIn?: number;                                           // linear crossfade length (frames) at the start
  fade?: (f: number) => number;                              // measured alpha curve of the incoming shot (overrides fadeIn)
};

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const EASE = { glide, linear: clamp01, in: (u: number) => clamp01(u) ** 2.2, out: (u: number) => 1 - (1 - clamp01(u)) ** 2.2, hold: () => 0 };
const L3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

/** camera at frame f: keys interpolate with the ease of the key being approached (fov too, so pushes can zoom) */
export const camAt = (s: Shot, f: number): Cam => {
  if (s.camFn) return s.camFn(f);
  const K = s.keys;
  if (f <= K[0].f) return { pos: K[0].pos, look: K[0].look, fov: K[0].fov, roll: K[0].roll ?? 0 };
  for (let i = 1; i < K.length; i++) {
    if (f <= K[i].f) {
      const a = K[i - 1], b = K[i], u = EASE[b.ease ?? "glide"]((f - a.f) / (b.f - a.f));
      return { pos: L3(a.pos, b.pos, u), look: L3(a.look, b.look, u), fov: a.fov + (b.fov - a.fov) * u, roll: (a.roll ?? 0) + ((b.roll ?? 0) - (a.roll ?? 0)) * u };
    }
  }
  const z = K[K.length - 1];
  return { pos: z.pos, look: z.look, fov: z.fov, roll: z.roll ?? 0 };
};

/** shots visible at frame f with their alpha: two overlapping shots = crossfade (the later one fades in on top) */
export const makeLayersAt = (shots: Shot[]) => (f: number): { shot: Shot; alpha: number }[] => {
  const on = shots.filter((s) => f >= s.a && f < s.b + 1);
  if (on.length <= 1) return on.map((shot) => ({ shot, alpha: 1 }));
  on.sort((x, y) => x.a - y.a);
  const top = on[on.length - 1];
  const a = top.fade ? clamp01(top.fade(f)) : top.fadeIn ? clamp01((f - top.a) / top.fadeIn) : 1;
  return a >= 1 ? [{ shot: top, alpha: 1 }] : [{ shot: on[on.length - 2], alpha: 1 }, { shot: top, alpha: a }];
};
