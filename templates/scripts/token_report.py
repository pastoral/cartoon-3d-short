"""Token meter for one Claude Code session: main thread + every subagent.
Usage: python -I token_report.py <session.jsonl> [--md]
Session transcripts live in ~/.claude/projects/<project-slug>/<session-id>.jsonl; subagents in <session-id>/subagents/.
Cost grows as calls x context: watch 'avg ctx' and 'images' first."""
import sys, json, glob, os, collections

KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def scan(path):
    t = collections.Counter(); calls = imgs = 0; ctx = []; tools = collections.Counter()
    for line in open(path, encoding="utf-8"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        m = d.get("message") or {}
        u = m.get("usage")
        if u and d.get("type") == "assistant":
            calls += 1
            for k in KEYS:
                t[k] += u.get(k) or 0
            ctx.append((u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0))
        c = m.get("content")
        if isinstance(c, list):
            for b in c:
                if b.get("type") == "tool_use":
                    tools[b.get("name")] += 1
                if b.get("type") == "tool_result" and isinstance(b.get("content"), list):
                    imgs += sum(1 for x in b["content"] if x.get("type") == "image")
    total = sum(t.values())
    return dict(name=os.path.basename(path)[:28], calls=calls, total=total, read=t["cache_read_input_tokens"],
                write=t["cache_creation_input_tokens"], out=t["output_tokens"], imgs=imgs,
                avg=int(sum(ctx) / len(ctx)) if ctx else 0, peak=max(ctx) if ctx else 0, tools=tools)


def fmt(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}K"


main = sys.argv[1]
rows = [scan(main)] + [scan(p) for p in sorted(glob.glob(os.path.join(main[:-6], "subagents", "*.jsonl")))]
md = "--md" in sys.argv
hdr = ["part", "calls", "total", "cache read", "cache write", "output", "images", "avg ctx", "peak ctx"]
print(("| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr)) if md else "  ".join(f"{h:>11}" for h in hdr))
for i, r in enumerate(rows):
    v = ["main" if i == 0 else r["name"], r["calls"], fmt(r["total"]), fmt(r["read"]), fmt(r["write"]), fmt(r["out"]), r["imgs"], fmt(r["avg"]), fmt(r["peak"])]
    print(("| " + " | ".join(map(str, v)) + " |") if md else "  ".join(f"{str(x):>11}" for x in v))
g = sum(r["total"] for r in rows)
print(f"\nTOTAL {fmt(g)} tokens; main {100 * rows[0]['total'] / max(g, 1):.0f}%; {len(rows) - 1} subagents; "
      f"main tools {dict(rows[0]['tools'].most_common(6))}")
