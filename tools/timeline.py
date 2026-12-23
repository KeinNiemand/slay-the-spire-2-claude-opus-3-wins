"""Shared helpers: reads the agent's session log and maps wall-clock times to positions in the full recording."""
import datetime, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEGMENTS = json.loads((ROOT / "evidence" / "video_segments.json").read_text("utf-8"))
RUNS = sorted((json.loads(f.read_text("utf-8")) for f in
               (ROOT / "evidence" / "saves" / "profile2" / "saves" / "history").glob("*.run")),
              key=lambda r: r["start_time"])
GAME_TOOL = "mcp__codex-computer-use__js"


def epoch(iso):
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


def video_position(t):
    """Seconds into the full recording at wall-clock time t, or None if nothing was recorded then."""
    for s in reversed(SEGMENTS):
        start = epoch(s["start"])
        if t >= start:
            # segment names have whole seconds, so allow a little over the end
            return s["position"] + min(t - start, s["seconds"]) if t - start < s["seconds"] + 2 else None
    return None


def timecode(seconds):
    s = int(seconds)
    return f"{s // 3600}:{s // 60 % 60:02}:{s % 60:02}"


def events(session):
    """The session in order, as dicts with t (start), kind, text; tool calls also have end, name, input and result."""
    out, open_calls = [], {}
    for line in session.open(encoding="utf-8"):
        r = json.loads(line)
        if r["type"] == "attachment" and r["attachment"]["type"] == "queued_command":
            a = r["attachment"]
            kind = "user" if a["commandMode"] == "prompt" else "harness"
            out.append({"t": epoch(a["timestamp"]), "kind": kind, "text": a["prompt"]})
        if r["type"] not in ("user", "assistant"):
            continue
        t, content = epoch(r["timestamp"]), r["message"]["content"]
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        for c in content:
            if c["type"] == "text":
                kind = "agent" if r["type"] == "assistant" else "summary" if r.get("isCompactSummary") else "user"
                out.append({"t": t, "kind": kind, "text": c["text"]})
            elif c["type"] == "thinking":
                out.append({"t": t, "kind": "thinking", "text": c["thinking"]})
            elif c["type"] == "tool_use":
                e = {"t": t, "end": t, "kind": "call", "name": c["name"], "input": c["input"], "result": ""}
                open_calls[c["id"]] = e
                out.append(e)
            elif c["type"] == "tool_result":
                e, body = open_calls[c["tool_use_id"]], c["content"]
                e["end"] = t
                e["result"] = body if isinstance(body, str) else "\n".join(b.get("text", "") for b in body)
    return sorted(out, key=lambda e: e["t"])
