"""Check the published evidence against the market rules. Needs only Python and the files in this repo.

  python verify.py
"""
import collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from timeline import GAME_TOOL, RUNS, events, timecode, video_position

failed = False


def check(ok, text):
    global failed
    failed |= not ok
    print("ok  " if ok else "FAIL", text)


log = (ROOT / "evidence" / "game_logs" / "godot.log").read_text("utf-8")
session = events(ROOT / "transcript" / "session.jsonl")
calls = [e for e in session if e["kind"] == "call"]
streak = RUNS[-3:]

print("Runs on this save profile:")
for r in RUNS:
    floors = [p for act in r["map_point_history"] for p in act]
    print(f"  {r['seed']}  {r['players'][0]['character'].split('.')[1]:9} A{r['ascension']}  "
          f"{'WIN' if r['win'] else 'abandoned' if r['was_abandoned'] else 'LOSS':9}  {len(floors)} floors  "
          f"{timecode(r['run_time'])}  final HP {floors[-1]['player_stats'][0]['current_hp']}")

print("\nRules:")
check(len(streak) == 3 and all(r["win"] and not r["was_abandoned"] for r in streak), "the last three runs are wins")
check(all(r["ascension"] == 0 for r in streak), "all at Ascension 0")
check(all(r["game_mode"] == "standard" and not r["modifiers"] for r in streak), "standard mode, no modifiers")
check(len({r["seed"] for r in RUNS}) == len(RUNS), "no seed used twice")
check(all([p["map_point_type"] for p in act].count("boss") == 1 for r in streak for act in r["map_point_history"])
      and all(len(r["map_point_history"]) == 3 for r in streak), "one boss beaten in each of the three acts")

print("\nGame log:")
started = re.findall(r"Embarking on a singleplayer \w+ run\. Ascension: 0 Seed: (\w+)", log)
check(started == [r["seed"] for r in RUNS], "every started run is in the run history, nothing is missing")
check("Continuing run with character" not in log, "no saved run was ever resumed (no save and quit, no save scumming)")
check("'nomods' passed as executable argument" in log and "RUNNING MODDED" not in log, "game started without mods")

print("\nTranscript and video:")
rows = [json.loads(line) for line in (ROOT / "transcript" / "session.jsonl").open(encoding="utf-8")]
loaded = [f["content"] for r in rows if r["type"] == "attachment" and r["attachment"]["type"] == "instructions"
          for f in r["attachment"]["files"]]
check(loaded and all(t.split() == (ROOT / "CLAUDE.md").read_text("utf-8").split() for t in loaded),
      "CLAUDE.md in this repo is what the agent was given, and no other instruction file was loaded")
for n, r in enumerate(streak, 1):
    inputs = [e for e in calls if e["name"] == GAME_TOOL and 0 <= e["t"] - r["start_time"] + 8 <= r["run_time"] + 8]
    check(inputs and all(video_position(e["t"]) is not None for e in inputs),
          f"run {n}: all {len(inputs)} game inputs were sent while the screen was recorded")
    check(not [e for e in session if e["kind"] == "user" and r["start_time"] < e["t"] < r["start_time"] + r["run_time"]
               and not e["text"].rstrip().endswith("User message:\ncontinue")],
          f"run {n}: no user message during the run other than \"continue\"")
print("\nTools the agent used:")
for name, count in collections.Counter(e["name"] for e in calls).most_common():
    print(f"  {count:4}  {name}")
print("Shell commands:")
for command, count in collections.Counter(e["input"]["command"] for e in calls if e["name"] == "PowerShell").most_common():
    print(f"  {count:4}  {command[:140]}")
sys.exit(failed)
