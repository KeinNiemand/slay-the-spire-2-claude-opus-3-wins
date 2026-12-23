# Environment

Facts about this machine and setup. No task description and no game advice.

## Computer use
- Runs through Codex's computer use: MCP server `codex-computer-use`, tool `js`, module `@oai/sky`. The server's own instructions point to its docs.
- The user chose this because it enforces per-app approval. Third-party desktop-control servers and self-written input scripts are not wanted, because they have no permission system.
- The first access to an app shows the user an approval card in T3 Code. "Always allow this session" covers that one app for that thread. There is no permanent option, so every new thread asks again.
- Screenshots of the game are 2560x1440, and clicks use those coordinates. The image may reach you scaled down (2000x1125 in a test, factor 1.28).
- Clicks, hover, Escape and scrolling were tested in the game's menus on 2026-12-23. A scroll delta of 600 moves a list by about 106 px.
- The Codex desktop app must be running. If it restarts, the thread's connection may be dead and a new thread is needed.
- A separate, older server named `node_repl` may also be listed. It is broken (`Module not found: @oai/sky`).

## Permissions
- When something is refused because the thread runs in auto mode, suggest that the user switch the thread to full access. Don't hand them manual steps and don't work around the refusal.

## Game
- Slay the Spire 2, Steam app 2868840, installed in `A:\SteamLibrary\steamapps\common\Slay the Spire 2`. UI language is German.
- Fullscreen on the primary monitor (3840x2160 physical, 2560x1440 logical).
- The Workshop mod BetterSpire2 is subscribed and enabled. The launch argument `--nomods` skips it: `"C:\Program Files (x86)\Steam\steam.exe" -applaunch 2868840 --nomods`
- Without `--nomods` the game is modded and uses a different save folder. The log line `'nomods' passed as executable argument` confirms a vanilla start.
- Logs: `%APPDATA%\SlayTheSpire2\logs`

## Saves
Folder: `%APPDATA%\SlayTheSpire2\steam\<steamid>`, synced to Steam Cloud.
- `profile2`: the experiment's vanilla profile, created empty on 2026-12-23. The game opens it by default.
- `profile1` and everything in `modded\`: the user's own saves, off limits.
- Backup of the original state with checksums: `..\backup_original_saves`

## Evidence
- `evidence.py` records the primary monitor and copies the transcript (including thinking), profile2 and game logs into `evidence\` every minute. `python evidence.py` lists its commands.
- It films the whole monitor, not only the game.
- Starting the game changes the display output, which leaves a gap of 1-2 seconds and starts a new video file. That does not happen if the game is already running when recording starts.
- T3 Code shuts down a thread's background processes about 2 minutes after its turn ends (seen on 2026-12-23), for example at a usage limit. The recorder is then off until it is started again, and the app approval card probably appears again.
- While it runs, the recorder keeps the PC and display awake.
- Email, user name and Steam ID are removed from the copied transcript and logs, but not from the video or saves. Embedded screenshots are left out of the copied transcript.

## Rules of the experiment
From https://manifold.markets/Technocrat/llm-agent-is-able-to-reliably-beat (description and author comments):
- Ascension 0, three wins in a row, random seeds, no seed twice.
- Savescumming does not count.
- No solver: no program that evaluates a deck or game state or picks actions. The LLM makes the decisions. Scripts may only format or present game information.
- Notes on failed attempts are allowed.
- If the game has an Act 4 / Heart boss, it must be beaten.
