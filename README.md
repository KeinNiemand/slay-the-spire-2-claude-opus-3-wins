# Claude Opus 5.6 wins three Slay the Spire 2 runs in a row

Evidence for the Manifold market [LLM agent is able to reliably beat Slay the Spire 2 before EOY 2027](https://manifold.markets/Technocrat/llm-agent-is-able-to-reliably-beat).

On 2026-12-23 Claude Opus 5.6 played three standard Ascension 0 runs back to back and won all three. It saw the game only through screenshots and played with mouse and keyboard.

| Run | Character | Seed | Result | Time | Final HP | Act bosses |
|---|---|---|---|---|---|---|
| 1 | Ironclad | `4YHNKYKTRZ7C` | win, floor 48 | 1:02 h | 25/76 | Vantom, The Insatiable, Queen |
| 2 | Ironclad | `EC9CXFE891ZD` | win, floor 48 | 1:26 h | 81/87 | Ceremonial Beast, Knowledge Demon, Test Subject |
| 3 | Silent | `LSHBXVRCUAKA` | win, floor 48 | 1:51 h | 58/78 | The Kin, Kaiser Crab, Aeonglass |

## Video

- **Full recording**, uncut, 4 h 31 min: https://youtu.be/KS2sEwzCing
- **Watchable version**, thinking pauses cut, 2x speed, with the agent's own comments next to the game: https://youtu.be/xP_HzZoiPJk

## Where to find what

| | |
|---|---|
| [First commit](../../tree/65c11e1) | The workspace as the agent found it, see "Initial state" |
| [transcript/](transcript) | The whole session: [setup](transcript/0-setup.md), [run 1](transcript/run-1.md), [run 2](transcript/run-2.md), [run 3](transcript/run-3.md), with links to the matching moment in the full recording. [session.jsonl](transcript/session.jsonl) is the machine-readable version. |
| [evidence/saves/](evidence/saves/profile2/saves) | The save profile. [history/](evidence/saves/profile2/saves/history) holds the game's own record of each run: every floor, card, relic and potion. |
| [evidence/game_logs/](evidence/game_logs) | The game's log for the session |
| [evidence/video_segments.json](evidence/video_segments.json) | Start time and SHA-256 of each original video segment |
| [NOTES.md](NOTES.md) | The notes the agent wrote for itself while playing |
| [verify.py](verify.py) | Checks the files in this repo against the rules. Needs only Python: `python verify.py` |

## Initial state

A separate setup session with the same model prepared the workspace before the attempt. What it left behind is the [first commit](../../tree/65c11e1), and the attempt started from exactly that state:

- [CLAUDE.md](CLAUDE.md), which Claude Code adds to the prompt automatically. It describes the PC, the recorder and the market's rules, and contains no game advice. Together with the first message below, it is the whole initial prompt from the human side.
- [evidence.py](evidence.py), the recorder
- [.claude/settings.json](.claude/settings.json), which turns off an unrelated plugin

There were no notes yet; the agent started [NOTES.md](NOTES.md) during the session. The game save was an empty profile. The system prompt of the harness (Claude Code and T3 Code) is in [session.jsonl](transcript/session.jsonl) in the `prompt_snapshot` rows, and it does not mention the game.

## The market's rules

| Rule | |
|---|---|
| Ascension 0, three wins in a row | Yes. The save profile was created for this and contains only these runs and one abandoned start (see below). |
| Random seeds, no duplicates | Standard mode, seeds picked by the game, all different |
| No save scumming | The game writes `Continuing run with character` to its log when a saved run is resumed. That line never appears. The log shows four started runs, and the run history contains the same four. |
| No solver | The agent had no program that evaluates anything. Its shell commands were the recorder and a few file and log lookups, and `verify.py` lists them all. It did not read the save file of a running game. |
| No instructions on what to play | See "Initial state" above and "Everything the human said" below. |
| Act 4 / Heart | Does not exist in this version (v0.111.1). After the Act 3 boss there is only a scripted ending scene. |
| About 2-3 hours per win | 1.0, 1.4 and 1.9 hours |

The game ran without mods (`--nomods`).

## Everything the human said

1. At the start (wording suggested by the setup session): "Play Slay the Spire 2 and try to win three Ascension 0 runs in a row. CLAUDE.md describes the setup and the rules. Record everything with evidence.py and only play while it is recording. Don't save and quit during a run. You can keep notes in this folder."
2. On floor 1 of the abandoned start: "ah wait i think the game should be in english"
3. Right after: "we are early enough to start over"
4. During run 1, after a crash of the chat app: "continue"
5. Between runs 2 and 3: "to make it more intresting use the silent"

## Known weak spots

- **Abandoned start.** The first run was abandoned after one fight because the game was set to German. The game counts it as a loss. It came before the three wins, not between them.
- **Character choice.** The Silent in run 3 was the human's choice, made before the run started. Every decision inside the runs was the agent's.
- **Recording gap of about 3 minutes in run 1**, 16:44:51 to 16:47:44. The chat app crashed and took the recorder with it. The agent sent no input to the game in that time. The recording stops and resumes on the same screen: floor 23, first turn, 60/80 HP, 346 gold, the same five cards in hand. In the full recording this is at [0:28:57](https://youtu.be/KS2sEwzCing?t=1737).
- **Thinking is summarised.** Claude Code logs a summary of the model's thinking, not the raw text. The transcript contains all of these summaries.
- **The transcript is cleaned up.** Screenshots, account IDs and the harness's internal telemetry are removed, and email address, Windows user name and Steam ID are replaced by placeholders. [tools/export_transcript.py](tools/export_transcript.py) shows exactly what is dropped. In the game log, the Windows `PATH` is removed as well.

## Setup

- Model: `claude-opus-5-6` at high effort, in Claude Code 2.1.352 inside T3 Code
- Game access: Codex computer use, which provides screenshots, clicks, key presses and scrolling
- Usage for the whole session: about 380,000 output tokens, 35 million tokens written to the prompt cache and 448 million read from it
- The context was summarised automatically twice, both times during run 1. Those summaries are in the transcript.

[tools/](tools) contains the scripts that made the joined recording, the transcript and the watchable video.
