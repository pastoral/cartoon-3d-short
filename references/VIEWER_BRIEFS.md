# Viewer & Auditor Subagent Briefs (Tiered Verification)

Harness-portable prompts for **Claude Code** and **Antigravity**.
**Core rule:** NEVER load still sheets or contact sheets into the main editing session. Always delegate image inspection to a fresh throwaway subagent so vision tokens stay isolated and are discarded after the reply.

---

## 1. Intermediate Still Viewer (Fast / Cheap Model — Sonnet or Flash, Normal Effort)

Use during Phase 2 **only after** `check_look.py` (or `compare_metrics.py`) passes, or when you need to verify framing, character expressions, or pose readability.

**Prompt template:**
> You are a fast visual checker for a vertical cartoon 3D short. Do NOT edit any files and do NOT run background scripts.
> Read ONLY:
> - Sheet: `<PATH_TO_SHEET>` (<= 4 frames, <= 1200 px)
> - Numeric QA: `<PASTE_CHECK_LOOK_OR_METRICS_TABLE>`
>
> Check for: framing/clipping (props <2 m from lens or cut-off foreground blobs), character readability (bean head, stick limbs, plum ink, clear expression), swing/prop traps, and lighting/sky/shadow consistency.
> Return <= 120 words: a numbered fix list with exact frame numbers (`fN`). No prose padding.

---

## 2. Final Render Auditor (Opus 5.5, Medium Effort — Run ONCE on Final Render; never max)

Use **only** in Phase 4 after `short_qa.py` passes on the final `.mp4`.

**Prompt template:**
> You are a strict final visual auditor for a vertical cartoon 3D short. Do NOT edit any project files and do NOT leave any background scripts running.
> Cap: at most 20 tool calls total.
> Inspect:
> - `out/qa/report.md` (from `short_qa.py`)
> - 2 to 3 representative 2 s contact sheets from `out/qa/sheet_*.jpg` (and 1–2 full-res stills only if a defect needs zooming)
>
> Score out of 10: framing & composition, characters & expressions, colour & lighting, ink/outlines, depth/blur, motion & timing, audio/sync notes (from QA).
> List the top 5–8 remaining defects with exact frame numbers (`fN`) and measurable fixes.
> Return <= 250 words. First line must be: `OVERALL: X.X/10`.
