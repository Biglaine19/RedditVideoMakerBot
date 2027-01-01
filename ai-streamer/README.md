# AI streamer

An AI character called Miso who talks, moves her mouth, watches your screen and reads your Twitch
chat while you play. She runs on your own computer with no accounts or API keys.

The character app is [Open-LLM-VTuber](https://github.com/Open-LLM-VTuber/Open-LLM-VTuber). It has no
Twitch support, so `twitch_chat.py` here adds it. Nothing here touches the video bot in this repository.

## Set up

Install [git](https://git-scm.com/downloads), [uv](https://docs.astral.sh/uv/getting-started/installation/)
and [Ollama](https://ollama.com/download). Allow about 10 GB of disk. She is much quicker with a
graphics card. Then, in this folder:

```
python setup.py install --character savage --your-name Sam
python setup.py start
```

The first start downloads about 1 GB for speech recognition. When it says it is running:

1. Open http://localhost:12393 in Chrome and allow the microphone.
2. Gear icon → General → set **WebSocket URL** to `ws://localhost:12393/proxy-ws` and save. Once only.
   Without this she can't hear Twitch.
3. Talk to her. Use the **Screen** tab to let her see your game.

Then, in a second terminal, connect your chat (reading only, no Twitch login):

```
python setup.py chat YOUR_TWITCH_CHANNEL
```

## Go live

1. Install [OBS](https://obsproject.com) and connect it to Twitch.
2. Add your game, then a **Window Capture** of the Chrome window, cropped to her.
3. Make sure OBS records desktop audio, so viewers hear her. Wear headphones, or she will hear herself.
4. Do one private recording first. Then press Start Streaming.

Stay with the stream while she is on. She can still say something wrong, and it's your channel.

## Make her yours

| Change | Where |
|---|---|
| Who she is | `characters/*.yaml`: `sweet`, `savage`, `chaos`, or copy one to make your own |
| Her voice | `sid` in the same file, 0 to 903 |
| What she must never do | `rules.txt` |
| Words in chat she never sees | `blocklist.txt`. **Add slurs here before you go live** |
| A smarter or smaller brain | `--model`, any Ollama model. It needs vision to see your screen |

Run `install` again after a change, then restart. It keeps the downloads and saves the old settings as
`app/conf.yaml.previous`.

She answers the newest three chat messages at a time, and skips links, `!commands`, bots and anything
over 45 seconds old.

## Before you earn money from it

- **Her look** is a Live2D sample character. Read `app/LICENSE-Live2D.md`, or use a model you own.
- **Her voice** was trained on LibriTTS-R (CC BY 4.0, credit it), starting from a voice called lessac.
  Check the terms of both.
- Tell viewers that she is an AI.

Tests: `app/.venv/bin/python tests/test_twitch_chat.py` (Windows: `app\.venv\Scripts\python`)
