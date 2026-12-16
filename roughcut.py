"""Transcript-driven rough cut.

Given word-level transcripts of several clips, find the passages that match an editor's
request (keywords), trim filler and long pauses, assemble them in order and export a
CMX3600 EDL any NLE (Premiere, Resolve, Avid) can import."""
import re

FILLER = {"um", "uh", "like", "you know", "so yeah"}
FPS = 25


def tc(seconds, fps=FPS):
    f = int(round(seconds * fps))
    return f"{f // (3600*fps):02d}:{f // (60*fps) % 60:02d}:{f // fps % 60:02d}:{f % fps:02d}"


def sentences(words):
    """Group words into sentences at end punctuation or pauses > 0.8 s."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if re.search(r"[.?!]$", w["w"]) or nxt is None or nxt["start"] - w["end"] > 0.8:
            out.append(cur)
            cur = []
    return out


def clean(sentence):
    """Drop leading filler words; return (start, end, text) or None if nothing left."""
    ws = [w for w in sentence]
    while ws and re.sub(r"\W", "", ws[0]["w"].lower()) in FILLER:
        ws.pop(0)
    if not ws:
        return None
    return ws[0]["start"], ws[-1]["end"], " ".join(w["w"] for w in ws)


def select(clips, keywords, pad=0.15, max_len=30.0):
    picks = []
    for clip in clips:
        for s in sentences(clip["words"]):
            c = clean(s)
            if not c:
                continue
            start, end, text = c
            low = text.lower()
            hits = [k for k in keywords if k.lower() in low]
            if hits:
                picks.append({"clip": clip["name"], "reel": clip["reel"], "in": max(0, start - pad), "out": end + pad,
                              "text": text, "hits": hits})
    picks.sort(key=lambda p: (min(keywords.index(h) for h in p["hits"]), p["clip"], p["in"]))
    out, total = [], 0.0
    for p in picks:
        d = p["out"] - p["in"]
        if total + d > max_len:
            continue
        out.append(p)
        total += d
    return out


def edl(title, events, fps=FPS):
    lines = [f"TITLE: {title}", "FCM: NON-DROP FRAME", ""]
    rec = 3600.0  # record starts at 01:00:00:00
    for n, e in enumerate(events, 1):
        d = e["out"] - e["in"]
        lines.append(f"{n:03d}  {e['reel']:<8} V     C        {tc(e['in'])} {tc(e['out'])} {tc(rec)} {tc(rec + d)}")
        lines.append(f"* FROM CLIP NAME: {e['clip']}")
        lines.append(f"* {e['text'][:70]}")
        rec += d
    return "\n".join(lines) + "\n"
