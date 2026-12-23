"""Cut the watchable version: thinking pauses removed, 2x speed, the agent's own words and actions next to the game.

  python tools/watch_video.py               render video/watch.mp4 and the YouTube texts with chapters
  python tools/watch_video.py --preview N   only write the frame of step N as video/preview.png

Needs ffmpeg with NVENC, Pillow, video/full_recording.mp4 and transcript/session.jsonl.
"""
import re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from timeline import GAME_TOOL, ROOT, RUNS, events, timecode, video_position

FULL, OUT = ROOT / "video" / "full_recording.mp4", ROOT / "video"
W, H, GAME_W, GAME_H = 2560, 1440, 1920, 1080
SPEED, FPS = 2, 30
LEAD = 0.6  # seconds shown before an action starts
READ = 22  # characters per second the viewer gets for the agent's text
CARD = 4  # seconds a title card stays
BG, FG, DIM, ACCENT = "#14161c", "#f2f2f2", "#8a90a0", "#f0b440"
ENC = ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "24", "-b:v", "0", "-g", "60", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]
CHAPTER = re.compile(r"(?:Enter|Visit) the Act (\d) ancient|(Go to the boss$|Enter the (?:Act \d|final) boss)")


def font(size, bold=False):
    return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)


def wrap(text, f, width):
    lines = []
    for paragraph in text.splitlines():
        line = ""
        for word in paragraph.split():
            if line and f.getlength(f"{line} {word}") > width:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        lines.append(line)
    return [l for l in lines if l]


def character(run):
    return run["players"][0]["character"].split(".")[1].title()


def label(call):
    """The agent's own title for an action; it gave none in the first minutes, so describe the inputs there."""
    if call["input"].get("title"):
        return call["input"]["title"]
    code = call["input"].get("code", "")
    cards = len(re.findall(r"\bp\(\d", code))
    parts = [f"Play {cards} card{'s' * (cards > 1)}"] * bool(cards) + ["end turn"] * bool(re.search(r"\bE\(", code))
    return ", ".join(parts).capitalize() or ("Scroll" if "scrn(" in code else "Click" if "c(" in code else "")


def steps():
    """One step per game input: which part of the recording to show and what to write next to it."""
    out, wins, session = [], [r for r in RUNS if r["win"]], events(ROOT / "transcript" / "session.jsonl")
    for n, run in enumerate(wins, 1):
        begin, end = run["start_time"] - 8, run["start_time"] + run["run_time"] + 85  # up to the summary screen
        said, last = [], 0.0
        for e in session:
            if not begin <= e["t"] <= end:
                continue
            if e["kind"] == "agent":
                said.append(e["text"].strip())
            if e["kind"] != "call" or e["name"] != GAME_TOOL:
                continue
            start, stop = video_position(e["t"]), video_position(e["end"])
            if start is None or stop is None:
                continue
            text = "\n".join(said)
            need = max(len(text) / READ, 1) * SPEED
            start = max(last, min(start - LEAD, stop - need))
            out.append({"run": n, "info": run, "start": start, "stop": stop, "text": text,
                        "title": label(e)})
            said, last = [], stop
    return out


def panel(items, i):
    s = items[i]
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    x, y = GAME_W + 36, 28
    d.text((x, y), f"Run {s['run']} of 3", FG, font(52, True))
    for line in (f"{character(s['info'])} · Ascension 0", f"Seed {s['info']['seed']}", "Played by Claude Opus 5.6"):
        d.text((x, y + 76), line, DIM, font(30))
        y += 42
    y += 110
    d.line((x, y, W - 36, y), "#2c303b", 3)
    small, rows = font(27), []
    for item in reversed(items[:i]):
        if item["run"] != s["run"] or len(rows) > 30:
            break
        if item["title"]:
            lines = wrap(item["title"], small, W - x - 36 - 120)
            rows = [(timecode(item["start"]) if k == 0 else "", l) for k, l in enumerate(lines)] + rows
    y += 24
    for stamp, line in rows[-28:]:
        d.text((x, y), stamp, "#5b6170", small)
        d.text((x + 120, y), line, DIM, small)
        y += 38
    d.text((x, H - 58), f"full recording {timecode(s['start'])} · {SPEED}x", "#5b6170", font(25))

    x, y = 40, GAME_H + 24
    if s["title"]:
        d.text((x, y), "▶", ACCENT, ImageFont.truetype("seguisym.ttf", 36))
        d.text((x + 52, y - 4), s["title"], ACCENT, font(38, True))
    y += 66
    text, colour = s["text"], FG
    if not text:  # nothing new was said: keep the last words, greyed out
        text = next((p["text"] for p in reversed(items[:i]) if p["text"] and p["run"] == s["run"]), "")
        colour = "#5b6170"
    size = 40
    while len(lines := wrap(text, font(size), GAME_W - 2 * x)) * size * 1.35 > H - y - 20:
        size -= 2
    for line in lines:
        d.text((x, y), line, colour, font(size))
        y += int(size * 1.35)
    return img


def card(lines):
    img = Image.new("RGB", (W, H), BG)
    d, y = ImageDraw.Draw(img), H // 2 - 60 * len(lines)
    for i, line in enumerate(lines):
        d.text((W / 2, y), line, FG if i == 0 else DIM, font(110 if i == 0 else 48, i == 0), anchor="ma")
        y += 170 if i == 0 else 78
    return img


def cards(run_no):
    run = [r for r in RUNS if r["win"]][run_no - 1]
    lines = [f"Run {run_no} of 3", f"{character(run)} · Ascension 0 · seed {run['seed']}"]
    if run_no == 1:
        lines += ["Slay the Spire 2, played by Claude Opus 5.6 through screenshots, mouse and keyboard",
                  "The text is the agent's own. Its thinking pauses are cut, the rest runs at 2x.",
                  "The full recording and transcript are linked in the description."]
    if run_no == 3:
        lines += ["The user asked for the Silent before this run started."]
    return card(lines)


def end_card():
    wins = [r for r in RUNS if r["win"]]
    return card(["Three wins in a row"] + [f"{character(r)} · seed {r['seed']} · {timecode(r['run_time'])}" for r in wins])


def render(job):
    png, clip, start, frames = job
    if start is None:
        cmd = ["-loop", "1", "-framerate", str(FPS), "-i", png]
    else:
        seconds = frames / FPS * SPEED
        cmd = ["-loop", "1", "-framerate", str(FPS), "-i", png, "-ss", f"{start:.3f}", "-t", f"{seconds + 1:.3f}", "-i", FULL,
               "-filter_complex", f"[1:v]setpts=(PTS-STARTPTS)/{SPEED},fps={FPS},scale={GAME_W}:{GAME_H}[g];"
                                  "[0:v][g]overlay=0:0:eof_action=repeat,format=yuv420p"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *cmd, "-frames:v", str(frames), *ENC, clip], check=True)


def main():
    items = steps()
    if sys.argv[1:2] == ["--preview"]:
        i = int(sys.argv[2])
        img = panel(items, i)
        with tempfile.TemporaryDirectory() as tmp:
            shot = Path(tmp) / "f.png"
            subprocess.run(["ffmpeg", "-v", "error", "-ss", str((items[i]["start"] + items[i]["stop"]) / 2), "-i", FULL,
                            "-frames:v", "1", shot], check=True)
            img.paste(Image.open(shot), (0, 0))
        return img.save(OUT / "preview.png")

    chapters, clock, jobs, act = [], 0, [], 1
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        tmp = Path(tmp)
        for i, s in enumerate(items):
            if i == 0 or items[i - 1]["run"] != s["run"]:
                act = 1
                chapters.append((clock, s["start"], f"Run {s['run']} ({character(s['info'])}): Act 1"))
                cards(s["run"]).save(tmp / f"card{s['run']}.png")
                jobs.append((tmp / f"card{s['run']}.png", tmp / f"{len(jobs):04}.mp4", None, CARD * FPS))
                clock += CARD * FPS
            if m := CHAPTER.match(s["title"]):
                act = int(m[1] or act)
                chapters.append((clock, s["start"], f"Run {s['run']}: Act {act}" + ("" if m[1] else " boss")))
            frames = max(round((s["stop"] - s["start"]) / SPEED * FPS), 1)
            panel(items, i).save(tmp / f"{i:04}.png", compress_level=1)
            jobs.append((tmp / f"{i:04}.png", tmp / f"{len(jobs):04}.mp4", s["start"], frames))
            clock += frames
        end_card().save(tmp / "end.png")
        jobs.append((tmp / "end.png", tmp / f"{len(jobs):04}.mp4", None, CARD * FPS))
        clock += CARD * FPS
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(render, jobs))
        (tmp / "list.txt").write_text("".join(f"file '{j[1].name}'\n" for j in jobs), "utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", tmp / "list.txt", "-c", "copy",
                        "-movflags", "+faststart", OUT / "watch.mp4"], check=True)
    watch = "\n".join(f"{timecode(c / FPS)} {name}" for c, _, name in chapters)
    full = "0:00:00 Main menu and abandoned first attempt\n" + "\n".join(f"{timecode(p)} {name}" for _, p, name in chapters)
    (OUT / "chapters_watch.txt").write_text(watch + "\n", "utf-8")
    (OUT / "chapters_full.txt").write_text(full + "\n", "utf-8")
    print(f"{len(items)} steps, {clock / FPS / 60:.1f} min")


if __name__ == "__main__":
    main()
