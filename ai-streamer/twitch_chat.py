"""Let her read a Twitch chat. Read-only and anonymous: no Twitch login or key.

Chat is kept here, not queued in the app. When she is free she gets the newest few messages, so she
never works through a backlog of old ones.
"""

import argparse
import asyncio
import json
import random
import re
import time
from collections import deque
from pathlib import Path

import websockets

TWITCH = "wss://irc-ws.chat.twitch.tv:443"
APP = "ws://localhost:12393/proxy-ws"
MAX_CHARS = 200
LINE = re.compile(r"^(?:@(?P<tags>\S+) )?:(?P<nick>[^!\s]+)!\S+ PRIVMSG #\S+ :(?P<text>.*)$")
LINK = re.compile(r"https?://|www\.|\b[\w-]+\.(?:com|net|org|gg|tv|io|ru|xyz|ly|me)\b", re.I)


def parse(line):
    """Return (nick, display name, text) for a chat message, else None."""
    m = LINE.match(line.rstrip("\r\n"))
    if not m:
        return None
    tags = dict(t.partition("=")[::2] for t in (m["tags"] or "").split(";"))
    text = m["text"]
    if text.startswith("\x01ACTION "):  # /me
        text = text[8:]
    text = " ".join("".join(c if c.isprintable() else " " for c in text).split())
    return m["nick"], tags.get("display-name") or m["nick"], text


def load_blocklist(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    words = [w.strip() for w in lines if w.strip() and not w.startswith("#")]
    if not words:
        return None
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, words)) + r")(?!\w)", re.I)


def allowed(nick, text, blocked, ignore):
    if not text or text.startswith("!") or nick.lower() in ignore or LINK.search(text):
        return False
    return not (blocked and blocked.search(text))


class Bridge:
    def __init__(self, blocked=None, ignore=(), gap=4.0, batch=3, stale=45.0, stuck=90.0):
        self.blocked, self.ignore = blocked, {n.lower() for n in ignore}
        self.gap, self.batch, self.stale, self.stuck = gap, batch, stale, stuck
        self.waiting = deque(maxlen=batch)
        self.busy_since = None
        self.free_at = 0.0

    def on_chat(self, line, now):
        msg = parse(line)
        if not msg:
            return
        nick, name, text = msg
        if allowed(nick, text, self.blocked, self.ignore) and not (self.blocked and self.blocked.search(name)):
            self.waiting.append((now, name, text[:MAX_CHARS]))

    def on_app(self, msg, now):
        if msg.get("type") == "audio":
            self.busy_since = now  # still talking, so not stuck
        elif msg.get("type") == "control":
            if msg.get("text") == "conversation-chain-start":
                self.busy_since = now
            elif msg.get("text") == "conversation-chain-end":
                self.busy_since = None
                self.free_at = now + self.gap

    def next(self, now):
        """The next message for the app, or None."""
        if self.busy_since is not None:
            if now - self.busy_since < self.stuck:
                return None
            self.busy_since = None
            self.free_at = now + self.gap
            print("No reply finished in a while. Is http://localhost:12393 open and set to /proxy-ws?")
            return {"type": "interrupt-signal", "text": ""}
        fresh = [(n, t) for at, n, t in self.waiting if now - at < self.stale]
        if now < self.free_at or not fresh:
            return None
        self.waiting.clear()
        self.busy_since = now
        return {"type": "text-input", "text": "[Twitch chat]\n" + "\n".join(f"{n}: {t}" for n, t in fresh)}


async def read_twitch(bridge, channel, url):
    while True:
        try:
            async with websockets.connect(url) as ws:
                await ws.send("CAP REQ :twitch.tv/tags")
                await ws.send(f"NICK justinfan{random.randint(10000, 99999)}")
                await ws.send(f"JOIN #{channel}")
                async for frame in ws:
                    for line in frame.split("\r\n"):
                        if line.startswith("PING"):
                            await ws.send("PONG" + line[4:])
                        elif " 366 " in line:
                            print(f"Reading twitch.tv/{channel}")
                        else:
                            bridge.on_chat(line, time.monotonic())
        except (OSError, websockets.WebSocketException) as e:
            print(f"Twitch connection lost ({e})")
        await asyncio.sleep(5)


async def talk_to_app(bridge, url):
    while True:
        try:
            async with websockets.connect(url, max_size=None, proxy=None) as ws:
                print("Connected to her")
                bridge.busy_since = None

                async def listen():
                    async for frame in ws:
                        bridge.on_app(json.loads(frame), time.monotonic())

                listener = asyncio.create_task(listen())
                try:
                    while not listener.done():
                        msg = bridge.next(time.monotonic())
                        if msg:
                            print(msg["text"] or "(reset)")
                            await ws.send(json.dumps(msg))
                        await asyncio.sleep(0.25)
                    await listener
                finally:
                    listener.cancel()
        except (OSError, websockets.WebSocketException) as e:
            print(f"Can't reach her, retrying. Is 'python setup.py start' running? ({e})")
        await asyncio.sleep(5)


async def main():
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("channel", help="your Twitch channel name")
    p.add_argument("--ignore", default="nightbot,streamelements,streamlabs,moobot,fossabot")
    p.add_argument("--gap", type=float, default=4, help="seconds of quiet after she speaks")
    p.add_argument("--app", default=APP)
    p.add_argument("--twitch", default=TWITCH, help=argparse.SUPPRESS)
    a = p.parse_args()
    channel = a.channel.rstrip("/").rsplit("/", 1)[-1].lstrip("#@").lower()
    if not re.fullmatch(r"\w{1,25}", channel, re.A):
        p.error("that doesn't look like a Twitch channel name")
    bridge = Bridge(load_blocklist(here / "blocklist.txt"), a.ignore.split(","), a.gap)
    await asyncio.gather(read_twitch(bridge, channel, a.twitch), talk_to_app(bridge, a.app))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
