---
name: boolbot
description: Check BoolBot (the Discord music bot) and restart it if it's down, frozen or disconnected. Use when the user types /boolbot or says the bot is down, not responding, stuck, or asks to restart it.
---

Run exactly this, once, and relay its output in one or two lines. Do not investigate further unless the output says it failed.

```bash
python "C:/Users/Kaan/Projects/boolbot/FixBoolBot.pyw" --cli
```

- If the user asked to restart even though it's healthy, add `--force`.
- Never start the bot any other way (not `wscript BoolBot.vbs` from the shell): FixBoolBot launches it through Explorer so Claude app updates can't kill it.
- If it reports YouTube is blocking, say the bot resumes on its own; don't restart and don't run YouTube lookups.
- Only if it says it isn't online after 90 seconds: read the last 30 lines of `C:/Users/Kaan/Projects/boolbot/boolbot.log` and report the cause.
