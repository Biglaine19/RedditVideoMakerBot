# autopost

A free, self-hosted poster for YouTube Shorts, Instagram Reels and TikTok. It talks straight to each
platform's official API with your own developer keys. No subscription, no middleman, and nothing to
install except Python 3.10 or newer.

| Platform | What happens | Needs |
|---|---|---|
| YouTube | Posts fully by itself | A Google Cloud project |
| Instagram | Posts fully by itself | A Business or Creator account linked to a Facebook Page, and a Meta app |
| TikTok | Puts the video in your TikTok inbox; you paste the caption and tap Post | A TikTok developer app approved for `video.upload` |

**Why TikTok is different:** its rules list "a utility tool to help upload contents to the account(s)
you or your team manages" as not acceptable for direct posting, and unapproved apps can only post
privately. Paid services have been through TikTok's audit. TikTok may also turn down the draft
permission for a personal app. If so, upload to TikTok by hand.

## Use

```
python -m autopost add clip.mp4 --title "..." --caption "..." --tags "a,b" \
    --to youtube,instagram --when 2027-01-31T19:00 --ai yes
python -m autopost list
python -m autopost approve <id>
python -m autopost run        # sends whatever is approved and due
python -m autopost stats      # YouTube and Instagram
```

- Nothing goes out without `approve`. Changing the video, text, time or platforms cancels approval.
- `--ai yes` turns on YouTube's and Instagram's AI label. Use it for AI voices, people or realistic
  scenes. TikTok drafts have no such setting, so switch the label on in the app.
- Times without a zone use the computer's own time zone.
- `failed` means the platform refused it: fix the cause, then `retry <id> <platform>`.
- `check` or a stuck `sending` means it may be live. Look at the account first, then use
  `retry <id> <platform> --not-posted`. It is never resent by itself, so you don't get double posts.

## Connect your accounts

Do this on your own computer. Sign-ins are saved in `~/.autopost/tokens.json`, outside this repository.
Never commit that file or paste its contents into a chat.

**YouTube**
1. At console.cloud.google.com, create a project and enable **YouTube Data API v3**.
2. Set up the OAuth consent screen (External), then set its publishing status to **In production**.
   In *Testing*, Google ends the sign-in every 7 days. Google may warn that the app is unverified; it is your own.
3. Create an OAuth client of type **Desktop app**.
4. Run `python -m autopost connect youtube`.

**Instagram**
1. Switch the account to Business or Creator and link it to a Facebook Page you manage.
2. At developers.facebook.com, create a Business app with the Instagram API (Facebook Login).
3. In Graph API Explorer, pick your app and create a user token with `instagram_basic`,
   `instagram_content_publish`, `instagram_manage_insights`, `pages_show_list`, `pages_read_engagement`.
4. Run `python -m autopost connect instagram`. It swaps that for a token with no expiry date.

**TikTok**
1. At developers.tiktok.com, create an app with Login Kit (Desktop) and the Content Posting API.
2. Add the redirect address `http://127.0.0.1:*/callback/` and request `user.info.basic` and `video.upload`.
3. Once approved, run `python -m autopost connect tiktok`.

If the browser is on another device, add `--paste` to the YouTube or TikTok command.

## Scheduling

**On your computer:** run `python -m autopost run` every 15 minutes with cron or Task Scheduler. The
computer must be on. Works for all three platforms, and keeps videos private until they are posted.

**On GitHub, free, computer off:** YouTube and Instagram only.
1. Merge this folder and `.github/workflows/autopost.yml` into the default branch.
2. Run `python -m autopost export tokens-export.json`, copy its contents into a repository secret
   named `AUTOPOST_TOKENS`, and delete the file.
3. Create a repository variable `AUTOPOST_ENABLED` with the value `true`.
4. To queue a post: `add`, `approve`, then `git add -f autopost/queue/<id>`, commit and push.

In a public repository, anyone can see a queued video before it is posted, and it stays in the
history. Use a private repository if that matters. GitHub refuses files over 100 MB, can start
scheduled runs late, and pauses schedules in public repositories after 60 days without activity.

## Tests

`python -m unittest discover -s autopost/tests -t .` runs against a local stand-in, not the real platforms.
