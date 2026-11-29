// Story config: output dimensions, time-of-day LOOKS, and shot timeline.
import type { GradeParams } from "./core/grade";
import type { C3, Look, Shot } from "./core/timeline";
import { makeLayersAt } from "./core/timeline";
import { SHOT_LIST } from "./shots";

export { V3, C3, Cam, Look, CastE, Ov, Key, Shot, clamp01, glide, camAt } from "./core/timeline";

// ---------------- output (1080x1920 @30 for original shorts, or match reference in remakes) ----------------
export const OUT_W = 720, OUT_H = 1280;
export const FPS = 30;
export const DURATION = 6;              // seconds (frames = DURATION * FPS)

// ---------------- looks: sky, light, grade per time of day ----------------
const G = (ky: number[], sat: C3, vig: [number, number], tintS: [number, number] = [0, 0], tintM: [number, number] = [0, 0], tintH: [number, number] = [0, 0]): GradeParams => ({ ky, sat, vig, tintS, tintM, tintH });
export const LOOKS: Record<string, Look> = {
  day: { sky: { c: ["#cfe1f2", "#a3cbef", "#68a9e6", "#4592dc", "#2f7fd6"], e: [0, 3, 10, 25, 55] }, clouds: true, sunAz: 140, sunEl: 36,
    lit: [1.55, 1.5, 1.36], shade: [0.55, 0.56, 0.68], lift: [0.03, 0.04, 0.08], sat: 1.05, charTint: [1, 1, 1], charGrad: 0.05, bodyGrad: 0.1,
    grade: G([0, 0.11, 0.3, 0.61, 0.85, 0.95, 1], [1, 1.1, 1], [0.3, 0.4]) },
  night: { sky: { c: ["#2b3466", "#1a2659", "#101d5c", "#0b1953", "#061144"], e: [0, 3, 10, 25, 55] }, clouds: false, sunAz: 180, sunEl: 35,
    lit: [0.62, 0.52, 0.62], shade: [0.36, 0.32, 0.5], lift: [0.03, 0.03, 0.08], sat: 0.45, charTint: [0.95, 0.82, 0.85], emissive: "#1a0c16",
    grade: G([0, 0.09, 0.25, 0.52, 0.78, 0.92, 1], [0.75, 0.8, 0.85], [0.5, 0.3], [0.04, 0.05], [0.02, 0.04], [0, 0.02]) },
};

export const SHOTS: Shot[] = SHOT_LIST;
export const layersAt = makeLayersAt(SHOTS);
