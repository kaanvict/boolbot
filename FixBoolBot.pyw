"""Fix BoolBot: one double-click to check the bot and restart it if it needs it.

Double-click (runs with pythonw, shows popups), or from a terminal / Claude's /boolbot:
    python FixBoolBot.pyw --cli            check, restart only if needed
    python FixBoolBot.pyw --cli --force    restart no matter what

It never uses Claude or the network beyond what the bot itself does. It reads status.json,
which the bot rewrites every 15 seconds, and checks the bot's single-instance port.
"""
import ctypes
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATUS = HERE / "status.json"
LAUNCHER = HERE / "BoolBot.vbs"
LOCK_PORT = 47613  # bot.py's single-instance lock
STALE = 60         # seconds: the bot writes status.json every 15s
CLI = "--cli" in sys.argv
if CLI and sys.stdout:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FORCE = "--force" in sys.argv
NO_WINDOW = 0x08000000


def say(text, ask=False):
    """Popup (double-click) or print (--cli). With ask=True returns True for Yes."""
    if CLI:
        print(text)
        return FORCE
    flags = 0x40 | (0x4 if ask else 0) | 0x40000  # info icon, Yes/No, keep on top
    return ctypes.windll.user32.MessageBoxW(None, text, "BoolBot", flags) == 6


def running():
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", LOCK_PORT))
        return False  # port free: no bot holds the lock
    except OSError:
        return True
    finally:
        s.close()


def read_status():
    try:
        st = json.loads(STATUS.read_text(encoding="utf-8"))
        st["age"] = time.time() - st.get("t", 0)
        return st
    except (OSError, ValueError):
        return None


def stop():
    # Launcher first (so it can't relaunch), then the bot. Same match as StopBoolBot.vbs.
    ps = ("Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne " + str(os.getpid()) + " -and ("
          "($_.Name -eq 'wscript.exe' -and $_.CommandLine -like '*\\BoolBot.vbs*') -or "
          "($_.Name -like 'python*' -and $_.CommandLine -like '*boolbot\\bot.py*')) } | "
          "Sort-Object { $_.Name -ne 'wscript.exe' } | "
          "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }")
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], creationflags=NO_WINDOW)
    for _ in range(20):
        if not running():
            return
        time.sleep(0.5)


def start():
    # Through Explorer, so the bot never belongs to whatever launched this (e.g. the Claude app).
    started = time.time()
    subprocess.run(["explorer.exe", str(LAUNCHER)])
    for _ in range(90):  # launcher updates yt-dlp first, so allow ~90s
        time.sleep(1)
        st = read_status()
        if st and st["t"] > started and st.get("gateway"):
            return st
    return None


def restart(reason):
    if CLI:
        print(f"Restarting: {reason}")
    stop()
    st = start()
    if st:
        say(f"✅ BoolBot is back online ({reason}).\n\nIn {st['guilds']} server(s). Use /play to start music again.")
    else:
        say(f"⚠️ Restarted ({reason}), but it isn't online after 90 seconds.\n\n"
            "Check your internet, then run Fix BoolBot again. Details: boolbot.log in the bot folder.")


def main():
    if FORCE:
        return restart("restart requested")
    if not running():
        return restart("it wasn't running")
    st = read_status()
    if not st or st["age"] > STALE:
        return restart("it was frozen")
    if not st.get("gateway"):
        return restart("it had lost its Discord connection")
    playing = f", playing in {st['playing']} channel(s)" if st.get("playing") else ""
    if st.get("youtube_blocked"):
        msg = ("⛔ BoolBot is online, but YouTube is blocking this connection for now.\n\n"
               "It resumes on its own when the block clears (it checks every 10 minutes). "
               "Restarting won't help.\n\nRestart anyway?")
    else:
        msg = f"✅ BoolBot looks healthy: online in {st['guilds']} server(s){playing}.\n\nRestart anyway?"
    if say(msg, ask=True):
        restart("restart requested")


if __name__ == "__main__":
    main()
