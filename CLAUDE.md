# BoolBot

Discord music bot (discord.py + yt-dlp + ffmpeg), runs hidden on this Windows PC.

## Running it

- Start: `BoolBot.vbs` (updates yt-dlp, then runs `bot.py` and restarts it on exit code 3). Stop: `StopBoolBot.vbs`.
- Check/fix: `FixBoolBot.pyw` (Desktop shortcut "Fix BoolBot"; `--cli` for text, `--force` to always restart). Claude: `/boolbot` skill.
- Restart only through `FixBoolBot.pyw` or `explorer.exe BoolBot.vbs`, never `wscript BoolBot.vbs` from Claude's shell: a bot launched as a child of the Claude app gets killed when the app updates.
- Before any restart, check whether music is playing (`ffmpeg.exe` running) and ask the user first if it is.

## YouTube

- Never run bulk or parallel YouTube/yt-dlp lookups from this PC. ~200 parallel searches got the IP bot-checked ("confirm you're not a bot") and broke playback for hours. Throttle (one at a time, pauses) and cap counts.
- Played songs with exact video IDs are in `history.jsonl`; use it instead of re-searching titles.

## Files

- `boolbot.log` bot log (every command is logged); `tools.log` yt-dlp/ffmpeg stderr.
- `status.json` health snapshot, rewritten every 15s; `panels.json` player message ids. All git-ignored, as is `.env` (token).
