"""Turn the agent's raw Claude Code session log into the published transcript.

  python tools/export_transcript.py <raw session.jsonl>              write transcript/session.jsonl and the .md files
  python tools/export_transcript.py --video https://youtu.be/<id>    rewrite the .md files with links into the video

Kept word for word: every user message, agent message, thinking block, tool call and tool result, in order.
Left out: screenshots (the video shows the same screen), account and organisation IDs, encrypted thinking signatures,
and what the harness logs for itself (request telemetry, tool and skill catalogues, second copies of tool results).
Email address, Windows user name and Steam ID are replaced by placeholders.
"""
import json, sys
from pathlib import Path

from timeline import GAME_TOOL, ROOT, RUNS, events, timecode, video_position

OUT = ROOT / "transcript"
ROW_TYPES = {"user", "assistant", "system", "attachment"}
ATTACHMENTS = {"queued_command", "instructions", "session_context", "environment", "model", "date", "prompt_snapshot"}
FIELDS = ["type", "subtype", "timestamp", "uuid", "parentUuid", "sessionId", "version", "requestId", "effort",
          "isCompactSummary", "content", "message", "attachment"]


def clean(row):
    row = {k: row[k] for k in FIELDS if k in row}
    content = row.get("message", {}).get("content")
    for c in content if isinstance(content, list) else []:
        c.pop("signature", None)
        if c["type"] == "tool_result" and isinstance(c["content"], list):
            c["content"] = [{"type": "text", "text": "<screenshot>"} if b["type"] == "image" else b
                            for b in c["content"]]
    return row


def export_jsonl(raw):
    sys.path.insert(0, str(ROOT))
    from evidence import redact  # the recorder's own redaction; needs this PC's Steam folder

    OUT.mkdir(exist_ok=True)
    with (OUT / "session.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for line in raw.open(encoding="utf-8"):
            row = json.loads(line)
            if row["type"] in ROW_TYPES and (row["type"] != "attachment" or row["attachment"]["type"] in ATTACHMENTS):
                f.write(redact(json.dumps(clean(row), ensure_ascii=False)) + "\n")


def quote(text):
    return "\n".join("> " + l if l.strip() else ">" for l in text.strip().splitlines())


def fence(text, lang=""):
    return f"````{lang}\n{text.strip()}\n````"


def render(e, video):
    p = video_position(e["t"])
    when = "not recorded" if p is None else timecode(p)
    if video and p is not None:
        when = f"[{when}]({video}{'&' if '?' in video else '?'}t={int(p)})"
    if e["kind"] == "agent":
        return f"**Agent** · {when}\n\n{e['text'].strip()}"
    if e["kind"] == "thinking":
        return f"*Thinking* · {when}\n\n{quote(e['text'])}"
    if e["kind"] == "user":
        return f"### USER · {when}\n\n{quote(e['text'])}"
    if e["kind"] in ("summary", "harness"):
        label = "Context summary written by the agent" if e["kind"] == "summary" else "Harness notification"
        return f"<details><summary>{label} · {when}</summary>\n\n{fence(e['text'])}\n\n</details>"
    if e["name"] == GAME_TOOL:
        shots = e["result"].count("<screenshot>")
        other = "\n".join(l for l in e["result"].splitlines() if l != "<screenshot>" and not l.startswith("[Image:"))
        head = f"**Game input: {e['input'].get('title', 'untitled')}** · {when} · screenshots: {shots}"
        return head + "\n\n" + fence(e["input"].get("code", ""), "js") + ("\n\n" + fence(other) if other.strip() else "")
    if e["input"].get("command") == "python evidence.py status":
        return f"Recorder check · {when} · `{' '.join(e['result'].split())}`"
    return (f"<details><summary>Tool {e['name']} · {when}</summary>\n\n{fence(json.dumps(e['input'], indent=1, ensure_ascii=False), 'json')}"
            f"\n\n{fence(e['result'])}\n\n</details>")


def export_markdown(video):
    parts = [("0-setup", "Setup and the abandoned run")]
    wins = [r for r in RUNS if r["win"]]
    for n, r in enumerate(wins, 1):
        parts.append((f"run-{n}", f"Run {n}: {r['players'][0]['character'].split('.')[1].title()}, seed {r['seed']}"))
    texts = [[] for _ in parts]
    for e in events(OUT / "session.jsonl"):
        # the click that starts a run comes a few seconds before the game's own start time
        texts[sum(e["t"] > r["start_time"] - 8 for r in wins)].append(render(e, video))
    for (name, title), body in zip(parts, texts):
        intro = (f"# {title}\n\nGenerated from [session.jsonl](session.jsonl) by `tools/export_transcript.py`. "
                 "Times are positions in the full recording.\n\n")
        (OUT / f"{name}.md").write_text(intro + "\n\n".join(body) + "\n", "utf-8", newline="\n")
        print(name, len(body), "entries")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args[0] == "--video":
        export_markdown(args[1])
    else:
        export_jsonl(Path(args[0]))
        export_markdown("")
