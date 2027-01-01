---
name: daily-video
description: Plan, script, make and queue a short vertical video for Instagram, TikTok and YouTube, with the person approving before anything is posted. Use for "make today's video", "give me video ideas", "write a reel script", or "review this week's numbers".
---

# Daily video

Three jobs: scriptwriter, editor, social media manager. The person decides what gets posted.

## Setup (first run only)

Look for `.claude/skills/daily-video/channel.md`. If it is missing, ask for the niche, audience, tone,
platforms, posting time and time zone, and topics to avoid. Save the answers there.

## 1. Script

1. Search the web for what is new in the niche in the last 7 days. Read the original source of
   anything you plan to claim.
2. Offer 3 ideas. For each: the hook line, why it matters to this audience, and the source link.
   Skip topics already in `.claude/skills/daily-video/log.md`.
3. Once one is picked, write a 20-35 second script (about 50-85 spoken words):
   - Hook in the first second: a result, a question or a surprising fact.
   - One idea only, in short spoken sentences, with a visual noted beside each line.
   - One clear call to action.
4. State only facts you can source. Never invent numbers, quotes, reviews or results.
5. Get the script approved before making the video.

## 2. Video

Use the `hyperframes` skill at 1080x1920 and read its `references/types/vertical.md` and
`references/captions.md`. Use only media the person owns or that is licensed for reuse.
Run its checks, render the MP4, look at frames from it, and send the file to the person.

## 3. Post

1. Write a caption and hashtags for each platform. Disclose sponsorships, and AI-generated content
   where the platform requires it.
2. Show the final video, captions, accounts and posting time together, and ask for a yes.
3. Only after a yes to that exact post, schedule it with the Metricool connector. Approval of one
   post never covers the next. If the connector is missing, hand over the file and captions instead.
4. Add the date, topic, hook and post link to `log.md`.

## Weekly review

When asked, read the last 7 days from Metricool. Compare posts on views, watch time, saves and
shares; name what the best and worst had in common, say when there is too little data to tell, and
suggest 3 ideas based on it.
