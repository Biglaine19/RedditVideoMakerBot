"""The post queue: one folder per post, holding the video and a post.json."""

import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import shutil
from pathlib import Path

PLATFORMS = ("youtube", "instagram", "tiktok")


def root():
    return Path(os.environ.get("AUTOPOST_QUEUE") or Path(__file__).parent / "queue")


def now():
    return dt.datetime.now(dt.timezone.utc)


def parse_when(text):
    if text == "now":
        return now()
    when = dt.datetime.fromisoformat(text)
    return (when if when.tzinfo else when.astimezone()).astimezone(dt.timezone.utc)


def fingerprint(post):
    """Covers everything the audience would see, so an edit after approval cancels the approval."""
    h = hashlib.sha256()
    with open(video(post), "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    keys = ("title", "caption", "tags", "when", "ai", "privacy", "made_for_kids")
    shown = {k: post[k] for k in keys} | {"platforms": sorted(post["targets"])}
    h.update(json.dumps(shown, sort_keys=True).encode())
    return h.hexdigest()


def video(post):
    return root() / post["id"] / post["video"]


def save(post):
    path = root() / post["id"] / "post.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(post, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def load(post_id):
    if not re.fullmatch(r"[a-z0-9-]+", post_id):
        raise ValueError(f"no post called {post_id}")
    path = root() / post_id / "post.json"
    if not path.exists():
        raise ValueError(f"no post called {post_id}")
    return json.loads(path.read_text(encoding="utf-8"))


def load_all():
    posts = [json.loads(p.read_text(encoding="utf-8")) for p in root().glob("*/post.json")]
    return sorted(posts, key=lambda p: p["when"])


def add(src, title, caption, tags, platforms, when, ai, privacy="public", made_for_kids=False):
    src = Path(src)
    if src.suffix.lower() not in (".mp4", ".mov"):
        raise ValueError("the video must be an .mp4 or .mov file")
    if not src.is_file() or not src.stat().st_size:
        raise ValueError(f"no video at {src}")
    unknown = set(platforms) - set(PLATFORMS)
    if unknown or not platforms:
        raise ValueError("platforms must be chosen from " + ", ".join(PLATFORMS))
    if not title.strip() or len(title) > 100 or re.search("[<>]", title + caption):
        raise ValueError("the title must be 1 to 100 characters, and no < or > in title or caption")
    if len(caption) > 2200:
        raise ValueError("the caption must be at most 2200 characters")
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40].strip("-") or "post"
    base = post_id = f"{when:%Y%m%d}-{slug}"
    n = 2
    while (root() / post_id).exists():
        post_id, n = f"{base}-{n}", n + 1
    (root() / post_id).mkdir(parents=True)
    name = "video" + src.suffix.lower()
    shutil.copyfile(src, root() / post_id / name)
    post = {
        "id": post_id,
        "video": name,
        "title": title.strip(),
        "caption": caption,
        "tags": tags,
        "when": when.isoformat(timespec="seconds"),
        "ai": ai,
        "privacy": privacy,
        "made_for_kids": made_for_kids,
        "approved": None,
        "targets": {p: {"status": "waiting"} for p in dict.fromkeys(platforms)},
    }
    save(post)
    return post


def approve(post):
    post["approved"] = fingerprint(post)
    save(post)


def is_approved(post):
    return bool(post["approved"]) and post["approved"] == fingerprint(post)


@contextlib.contextmanager
def lock():
    """Stops two runs on one machine from sending the same post."""
    root().mkdir(parents=True, exist_ok=True)
    path = root() / ".lock"
    try:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        raise ValueError(f"another run is active (if not, delete {path})") from None
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def claim(run_id, platforms=PLATFORMS):
    """Mark due, approved targets as 'sending' before anything is sent. A run that dies midway leaves
    them in that state, and they are never retried on their own, so nothing is posted twice."""
    claimed = []
    for post in load_all():
        if dt.datetime.fromisoformat(post["when"]) > now() or not is_approved(post):
            continue
        for name, target in post["targets"].items():
            if target["status"] == "waiting" and name in platforms:
                target.update(status="sending", run=run_id)
                claimed.append((post["id"], name))
        save(post)
    return claimed
