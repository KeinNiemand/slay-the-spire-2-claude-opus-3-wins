"""Evidence recorder for the Slay the Spire 2 LLM run. Read-only towards the game: gives no advice and no evaluation.

  python evidence.py start    record the screen, copy transcript/saves/logs every minute (ends with the agent's session; then just start again)
  python evidence.py status   is it recording right now? (exit 1 if not)
  python evidence.py stop     finish the video cleanly
  python evidence.py check    list finished runs, the win streak, and whether the original saves are untouched
"""
import ctypes, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "evidence"
VIDEO, STOP, LOG = OUT / "video", OUT / "STOP", OUT / "recorder.log"
GAME = Path(os.environ["APPDATA"]) / "SlayTheSpire2"
SAVES = next((GAME / "steam").glob("7656*"))  # folder named after the Steam ID; one account on this PC
PROFILE = SAVES / "profile2"  # the fresh vanilla profile; profile1 and modded/ are the user's own
BACKUP = HERE.parent / "backup_original_saves"
TRANSCRIPTS = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(HERE))
MONITOR = 0  # ddagrab output index of the screen the game is on
STALE = 30  # seconds without video growth that count as "not recording"


def redact(text):
    text = re.sub(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "<email>", text)
    text = re.sub(re.escape(Path.home().name), "<user>", text, flags=re.I)
    steam3 = str(int(SAVES.name) - 76561197960265728)  # the short form Steam uses in userdata/
    return text.replace(SAVES.name, "<steamid>").replace(steam3, "<steamid>")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


COPIED = {}  # transcript file -> bytes already copied


def copy_transcript(src, dest):
    """Append the new complete lines, without embedded images (the video shows them, and they make up most of the size)."""
    start = COPIED.get(src, 0)
    with src.open("rb") as f:
        f.seek(start)
        new = f.read()
    new = new[:new.rfind(b"\n") + 1]
    text = re.sub(r"[A-Za-z0-9+/=]{2000,}", "<base64 removed>", new.decode("utf-8"))
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("ab" if start else "wb") as f:
        f.write(redact(text).encode("utf-8"))
    COPIED[src] = start + len(new)


def snapshot():
    shutil.copytree(PROFILE, OUT / "saves" / "profile2", dirs_exist_ok=True)
    (OUT / "game_logs").mkdir(exist_ok=True)
    # each launch renames the previous session's godot.log, so skip the logs that predate the recording by content
    old = (OUT / "old_logs.txt").read_text().split()
    for f in (GAME / "logs").glob("*.log"):
        if digest(f) not in old:
            (OUT / "game_logs" / f.name).write_text(redact(f.read_text("utf-8", "replace")), "utf-8")
    for session in set((OUT / "sessions.txt").read_text().split()):
        for f in [TRANSCRIPTS / f"{session}.jsonl", *(TRANSCRIPTS / session).rglob("*.jsonl")]:
            if f.exists():
                copy_transcript(f, OUT / "transcript" / f.relative_to(TRANSCRIPTS))


def log(msg):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def record():
    # keep PC and display awake while recording; Windows drops this when the process ends
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x1 | 0x2)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
           f"ddagrab=output_idx={MONITOR}:framerate=15", "-vf", "hwdownload,format=bgra,scale=1920:-2,format=yuv420p",
           "-c:v", "h264_nvenc", "-cq", "28", "-g", "60", "-f", "segment", "-segment_time", "600", "-strftime", "1",
           "-reset_timestamps", "1", str(VIDEO / "%Y-%m-%d_%H-%M-%S.mkv")]
    while not STOP.exists():
        with (OUT / "ffmpeg.log").open("ab") as err:  # own file: a shared handle overwrites recorder.log lines
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW)
        log("ffmpeg started")
        last = 0
        while p.poll() is None and not STOP.exists():
            if time.time() - last > 60:
                last = time.time()
                try:
                    snapshot()
                except Exception as e:  # a file locked mid-write must not end the video
                    log(f"snapshot failed: {e!r}")
            time.sleep(1)
        if p.poll() is None:
            p.communicate(b"q", timeout=30)
        log(f"ffmpeg ended, code {p.returncode}")
        time.sleep(1)  # screen lock or mode change ends the capture; retry
    snapshot()
    STOP.unlink()


def recording():
    files = sorted(VIDEO.glob("*.mkv"))
    if not files:
        return False
    size = files[-1].stat().st_size  # stat of the open file: NTFS mtime is updated lazily
    for _ in range(STALE):
        time.sleep(1)
        now = sorted(VIDEO.glob("*.mkv"))
        if now[-1] != files[-1] or os.path.getsize(now[-1]) != size:
            return True
    return False


def streak(runs):
    """Current win streak of valid runs; a loss, an abandon, a non-A0/custom run or a repeated seed ends it."""
    n, seeds = 0, set()
    for r in sorted(runs, key=lambda r: r["start_time"]):
        ok = (r["win"] and not r["was_abandoned"] and r["ascension"] == 0 and r["game_mode"] == "standard"
              and not r["modifiers"] and r["seed"] not in seeds)
        seeds.add(r["seed"])
        n = n + 1 if ok else 0
    return n


def check():
    runs = [json.loads(f.read_text("utf-8")) for f in (PROFILE / "saves" / "history").glob("*.run")]
    for r in sorted(runs, key=lambda r: r["start_time"]):
        print(r["seed"], r["players"][0]["character"], f"A{r['ascension']}", "WIN" if r["win"] else "LOSS",
              f"{r['run_time'] / 3600:.1f}h", r["build_id"], r["game_mode"], "abandoned" if r["was_abandoned"] else "")
    print(f"runs: {len(runs)}  current streak: {streak(runs)}/3")
    logs = list((OUT / "game_logs").glob("*.log"))
    modded = [f.name for f in logs if "RUNNING MODDED" in f.read_text("utf-8", "replace")]
    print(f"game logs: {len(logs)}  modded launches: {modded or 'none'}")
    changed = []
    for line in (BACKUP / "sha256.txt").read_text("utf-8").splitlines():
        want, name = line[:64], line[66:]
        rel = Path(name).relative_to(SAVES.name)
        if rel.parts[0] in ("profile1", "modded"):
            f = SAVES / rel
            if not f.exists() or digest(f) != want:
                changed.append(str(rel))
    print("original saves:", f"CHANGED {changed}" if changed else "untouched")


def demo():
    r = lambda t, seed, win=True, **k: {"start_time": t, "seed": seed, "win": win, "was_abandoned": False,
                                        "ascension": 0, "game_mode": "standard", "modifiers": [], **k}
    assert streak([r(1, "A"), r(2, "B"), r(3, "C")]) == 3
    assert streak([r(3, "C"), r(1, "A"), r(2, "B", win=False)]) == 1
    assert streak([r(1, "A"), r(2, "A")]) == 0
    assert streak([r(1, "A"), r(2, "B", ascension=1)]) == 0
    assert redact(r"C:\\Users\\" + Path.home().name + " a.b@c.de") == r"C:\\Users\\<user> <email>"


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "start":
        VIDEO.mkdir(parents=True, exist_ok=True)
        if not (OUT / "old_logs.txt").exists():
            (OUT / "old_logs.txt").write_text("\n".join(map(digest, (GAME / "logs").glob("*.log"))))
        with (OUT / "sessions.txt").open("a") as f:
            f.write(os.environ["CLAUDE_CODE_SESSION_ID"] + "\n")
        if recording():
            sys.exit(print("already recording; this session's transcript is now included"))
        STOP.unlink(missing_ok=True)
        subprocess.Popen([sys.executable, __file__, "_record"],
                         creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=LOG.open("ab"))
        time.sleep(5)
        print("recording" if recording() else sys.exit(f"NOT recording, see {LOG}"))
    elif cmd == "_record":
        record()
    elif cmd == "status":
        print("recording" if recording() else sys.exit("NOT recording"))
    elif cmd == "stop":
        STOP.touch()
        for _ in range(60):
            if not STOP.exists():
                sys.exit(print("stopped"))
            time.sleep(1)
        STOP.unlink(missing_ok=True)
        sys.exit("recorder did not answer")
    elif cmd == "check":
        check()
    elif cmd == "demo":
        demo()
    else:
        sys.exit(__doc__)
