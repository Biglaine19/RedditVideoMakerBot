"""Sending a video to each platform. Every function returns a dict to store on the post.

Limits that come from the platforms, not from this code:
- TikTok's rules do not allow a personal tool to post directly to your own account, so TikTok gets a
  draft: it lands in the app's inbox and you tap Post there.
- Instagram needs a Business or Creator account linked to a Facebook Page.
"""

import mimetypes
import os
import time

from autopost import oauth
from autopost.http import ApiError, UnknownOutcome, request

GOOGLE_AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN = "https://oauth2.googleapis.com/token"
YOUTUBE = "https://www.googleapis.com"
GRAPH = "https://graph.facebook.com/v27.0"
TIKTOK_AUTH = "https://www.tiktok.com/v2/auth/authorize/"
TIKTOK = "https://open.tiktokapis.com/v2"
POLL_SECONDS = 15
POLL_TRIES = 40
CHUNK = 10_000_000


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def mime(path):
    return mimetypes.guess_type(str(path))[0] or "video/mp4"


def full_caption(post):
    tags = " ".join("#" + t for t in post["tags"])
    return "\n\n".join(x for x in (post["caption"], tags) if x)


# ------------------------------------------------------------------ YouTube


def youtube_connect(tokens, client_id, client_secret, paste=False):
    verifier, challenge = oauth.pkce()
    scopes = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
    code, redirect = oauth.sign_in(
        GOOGLE_AUTH,
        {
            "client_id": client_id,
            "scope": scopes,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "access_type": "offline",
            "prompt": "consent",
        },
        paste=paste,
    )
    form = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
        "code_verifier": verifier,
        "grant_type": "authorization_code",
        "redirect_uri": redirect,
    }
    reply = request("POST", GOOGLE_TOKEN, form=form).json()
    keep = {
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": reply["refresh_token"],
    }
    tokens.set("youtube", keep)


def youtube_token(tokens):
    t = tokens.get("youtube")
    try:
        return request("POST", GOOGLE_TOKEN, form={**t, "grant_type": "refresh_token"}).json()[
            "access_token"
        ]
    except ApiError as e:
        if "invalid_grant" in str(e):
            raise ApiError(
                "the YouTube sign-in has expired; run: python -m autopost connect youtube"
            ) from None
        raise


def youtube_who(tokens):
    params = {"part": "snippet", "mine": "true"}
    reply = request(
        "GET", f"{YOUTUBE}/youtube/v3/channels", params=params, headers=bearer(youtube_token(tokens))
    )
    items = reply.json().get("items")
    return items[0]["snippet"]["title"] if items else "no channel on this Google account"


def youtube_send(tokens, post, path):
    token, size = youtube_token(tokens), os.path.getsize(path)
    meta = {
        "snippet": {"title": post["title"], "description": full_caption(post), "tags": post["tags"]},
        "status": {
            "privacyStatus": post["privacy"],
            "selfDeclaredMadeForKids": post["made_for_kids"],
            "containsSyntheticMedia": post["ai"],
        },
    }
    start = request(
        "POST",
        f"{YOUTUBE}/upload/youtube/v3/videos",
        params={"uploadType": "resumable", "part": "snippet,status"},
        data=meta,
        headers={
            **bearer(token),
            "X-Upload-Content-Length": str(size),
            "X-Upload-Content-Type": mime(path),
        },
    )
    with open(path, "rb") as f:
        headers = {**bearer(token), "Content-Length": str(size), "Content-Type": mime(path)}
        done = request(
            "PUT", start.headers["Location"], body=f, headers=headers, timeout=1800
        ).json()
    result = {
        "status": "posted",
        "id": done["id"],
        "url": f"https://youtube.com/shorts/{done['id']}",
    }
    actual = done.get("status", {}).get("privacyStatus")
    if actual and actual != post["privacy"]:
        result["note"] = f"YouTube set this video to {actual}, not {post['privacy']}"
    return result


def youtube_stats(tokens, video_id):
    params = {"part": "statistics", "id": video_id}
    reply = request(
        "GET", f"{YOUTUBE}/youtube/v3/videos", params=params, headers=bearer(youtube_token(tokens))
    )
    items = reply.json().get("items")
    if not items:
        return {}
    s = items[0]["statistics"]
    return {
        k: int(s[f])
        for k, f in (("views", "viewCount"), ("likes", "likeCount"), ("comments", "commentCount"))
        if f in s
    }


# ---------------------------------------------------------------- Instagram


def instagram_connect(tokens, app_id, app_secret, short_token, choose=lambda accounts: accounts[0]):
    """Swap a short token from Meta's Graph API Explorer for a Page token that has no expiry date."""
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": app_id,
        "client_secret": app_secret,
        "fb_exchange_token": short_token,
    }
    long_token = request("GET", f"{GRAPH}/oauth/access_token", params=params).json()["access_token"]
    pages = request("GET", f"{GRAPH}/me/accounts", headers=bearer(long_token)).json().get("data", [])
    accounts = []
    for page in pages:
        fields = {"fields": "instagram_business_account{id,username}"}
        info = request(
            "GET", f"{GRAPH}/{page['id']}", params=fields, headers=bearer(page["access_token"])
        ).json()
        ig = info.get("instagram_business_account")
        if ig:
            accounts.append(
                {
                    "id": ig["id"],
                    "username": ig.get("username", ig["id"]),
                    "token": page["access_token"],
                }
            )
    if not accounts:
        raise ApiError("no Instagram Business or Creator account is linked to your Facebook Pages")
    tokens.set("instagram", accounts[0] if len(accounts) == 1 else choose(accounts))


def instagram_who(tokens):
    t = tokens.get("instagram")
    reply = request(
        "GET", f"{GRAPH}/{t['id']}", params={"fields": "username"}, headers=bearer(t["token"])
    )
    return "@" + reply.json()["username"]


def instagram_send(tokens, post, path):
    t, size = tokens.get("instagram"), os.path.getsize(path)
    form = {
        "upload_type": "resumable",
        "media_type": "REELS",
        "caption": full_caption(post),
        "is_ai_generated": "true" if post["ai"] else "false",
    }
    box = request("POST", f"{GRAPH}/{t['id']}/media", form=form, headers=bearer(t["token"])).json()
    with open(path, "rb") as f:
        headers = {
            "Authorization": f"OAuth {t['token']}",
            "offset": "0",
            "file_size": str(size),
            "Content-Length": str(size),
            "Content-Type": "application/octet-stream",
        }
        sent = request("POST", box["uri"], body=f, headers=headers, timeout=1800).json()
    if not sent.get("success"):
        raise ApiError(f"Instagram did not accept the video: {sent}")
    for _ in range(POLL_TRIES):
        params = {"fields": "status_code,status"}
        state = request(
            "GET", f"{GRAPH}/{box['id']}", params=params, headers=bearer(t["token"])
        ).json()
        if state.get("status_code") == "FINISHED":
            break
        if state.get("status_code") in ("ERROR", "EXPIRED"):
            raise ApiError(f"Instagram could not process the video: {state.get('status')}")
        time.sleep(POLL_SECONDS)
    else:
        raise ApiError(
            "Instagram was still processing the video after 10 minutes, so it was not posted"
        )
    form = {"creation_id": box["id"]}
    media = request(
        "POST", f"{GRAPH}/{t['id']}/media_publish", form=form, headers=bearer(t["token"])
    ).json()
    result = {"status": "posted", "id": media["id"]}
    try:  # the post is live by now, so a failed link lookup must not look like a failed post
        link = request(
            "GET",
            f"{GRAPH}/{media['id']}",
            params={"fields": "permalink"},
            headers=bearer(t["token"]),
        )
        result["url"] = link.json().get("permalink")
    except (ApiError, UnknownOutcome):
        pass
    return result


def instagram_stats(tokens, media_id):
    t = tokens.get("instagram")
    params = {"metric": "views,likes,comments,shares,saved"}
    reply = request(
        "GET", f"{GRAPH}/{media_id}/insights", params=params, headers=bearer(t["token"])
    ).json()
    return {m["name"]: m["values"][0]["value"] for m in reply.get("data", []) if m.get("values")}


# ------------------------------------------------------------------- TikTok


def tiktok_connect(tokens, client_key, client_secret, paste=False):
    verifier, challenge = oauth.pkce(hex_challenge=True)
    code, redirect = oauth.sign_in(
        TIKTOK_AUTH,
        {
            "client_key": client_key,
            "scope": "user.info.basic,video.upload",
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        },
        paste=paste,
    )
    form = {
        "client_key": client_key,
        "client_secret": client_secret,
        "code": code,
        "code_verifier": verifier,
        "grant_type": "authorization_code",
        "redirect_uri": redirect,
    }
    _tiktok_store(tokens, client_key, client_secret, form)


def _tiktok_store(tokens, key, secret, form):
    reply = request("POST", f"{TIKTOK}/oauth/token/", form=form).json()
    if "access_token" not in reply:
        raise ApiError(
            f"TikTok sign-in failed: {reply.get('error_description') or reply.get('error')}"
        )
    keep = {"client_key": key, "client_secret": secret, "refresh_token": reply["refresh_token"]}
    tokens.set("tiktok", keep)  # TikTok cancels the old refresh token at once, so save first
    return reply["access_token"]


def tiktok_token(tokens):
    if tokens.from_env:
        raise ApiError("TikTok has to run on your own computer, not from GitHub Actions")
    t = tokens.get("tiktok")
    return _tiktok_store(
        tokens, t["client_key"], t["client_secret"], {**t, "grant_type": "refresh_token"}
    )


def _tiktok(method, path, token, **kw):
    reply = request(method, TIKTOK + path, headers=bearer(token), **kw).json()
    error = reply.get("error", {})
    if error.get("code", "ok") != "ok":  # TikTok can answer HTTP 200 with an error inside
        raise ApiError(f"TikTok: {error['code']}: {error.get('message', '')}")
    return reply["data"]


def tiktok_who(tokens):
    return _tiktok("GET", "/user/info/", tiktok_token(tokens), params={"fields": "display_name"})[
        "user"
    ]["display_name"]


def tiktok_chunks(size):
    """(chunk size, count). The last chunk also carries the remainder, as TikTok requires."""
    return (size, 1) if size < 2 * CHUNK else (CHUNK, size // CHUNK)


def tiktok_send(tokens, post, path):
    token, size = tiktok_token(tokens), os.path.getsize(path)
    chunk, count = tiktok_chunks(size)
    source = {
        "source": "FILE_UPLOAD",
        "video_size": size,
        "chunk_size": chunk,
        "total_chunk_count": count,
    }
    job = _tiktok("POST", "/post/publish/inbox/video/init/", token, data={"source_info": source})
    with open(path, "rb") as f:
        for i in range(count):
            first = i * chunk
            last = size - 1 if i == count - 1 else first + chunk - 1
            headers = {
                "Content-Type": mime(path),
                "Content-Length": str(last - first + 1),
                "Content-Range": f"bytes {first}-{last}/{size}",
            }
            request(
                "PUT", job["upload_url"], body=f.read(last - first + 1), headers=headers, timeout=900
            )
    note = "open TikTok, tap the inbox message, paste the caption and post"
    for _ in range(POLL_TRIES):
        try:
            state = _tiktok(
                "POST", "/post/publish/status/fetch/", token, data={"publish_id": job["publish_id"]}
            )
        except UnknownOutcome:
            state = {}
        if state.get("status") in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"):
            return {"status": "in your TikTok inbox", "id": job["publish_id"], "note": note}
        if state.get("status") == "FAILED":
            raise ApiError(f"TikTok could not use the video: {state.get('fail_reason')}")
        time.sleep(POLL_SECONDS)
    return {"status": "sent to TikTok", "id": job["publish_id"], "note": "still processing; " + note}


SEND = {"youtube": youtube_send, "instagram": instagram_send, "tiktok": tiktok_send}
WHO = {"youtube": youtube_who, "instagram": instagram_who, "tiktok": tiktok_who}
STATS = {"youtube": youtube_stats, "instagram": instagram_stats}
