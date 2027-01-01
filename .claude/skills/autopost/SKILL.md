---
name: autopost
description: Queue, approve, post and track short videos on YouTube, Instagram and TikTok with this repository's free autopost tool, no paid service. Use for "post this video", "schedule this", "what's in my queue", "how did my posts do", or "connect my YouTube/Instagram/TikTok".
---

Run `python -m autopost` from the repository root. Read `autopost/README.md` for setup and limits.

1. `python -m autopost accounts` shows what is connected. Connecting is done by the user on their own
   computer, following the README. Never ask for keys, tokens or `tokens.json` in chat, and never print them.
2. `add` the video. Ask whether it has AI voices, people or realistic scenes if you don't know, and set
   `--ai` truthfully. Use the user's time zone in `--when`, with an offset (2027-01-31T19:00-05:00).
3. Show the user the video, title, caption, platforms, time and AI label. Run `approve` only after they
   say yes to that exact post. A yes to one post does not cover another, and any change needs a new yes.
4. `run` sends what is due. Report the real result for each platform. TikTok only receives a draft: tell
   the user to open the app, paste the caption, set the AI label if needed, and tap Post.
5. `failed`: explain the error and fix it before `retry`. `check` or `sending`: it may already be live, so
   have the user look at the account. Use `--not-posted` only once they confirm it isn't there.

The GitHub repository may be public: `git add -f` on a queue folder publishes that video early. Say so
and get a yes first.
