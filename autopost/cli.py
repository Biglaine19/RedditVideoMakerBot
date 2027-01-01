"""python -m autopost <command>"""

import argparse
import getpass
import os
import sys
import uuid

from autopost import platforms, queue
from autopost.http import ApiError, UnknownOutcome
from autopost.tokens import Tokens


def ask(label, env, secret=True):
    return os.environ.get(env) or (getpass.getpass if secret else input)(f"{label}: ").strip()


def show(post):
    state = "approved" if queue.is_approved(post) else "NOT APPROVED"
    print(
        f"\n{post['id']}  [{state}]  goes out {queue.parse_when(post['when']).astimezone():%a %d %b %Y %H:%M %Z}"
    )
    print(f"  title: {post['title']}")
    for name, t in post["targets"].items():
        extra = " | ".join(str(t[k]) for k in ("url", "note", "error") if t.get(k))
        print(f"  {name:10} {t['status']}" + (f"  ({extra})" if extra else ""))


def cmd_connect(a):
    tokens = Tokens()
    if a.platform == "youtube":
        creds = ask("Google client ID", "YOUTUBE_CLIENT_ID", False), ask(
            "Google client secret", "YOUTUBE_CLIENT_SECRET"
        )
        platforms.youtube_connect(tokens, *creds, paste=a.paste)
    elif a.platform == "tiktok":
        creds = ask("TikTok client key", "TIKTOK_CLIENT_KEY", False), ask(
            "TikTok client secret", "TIKTOK_CLIENT_SECRET"
        )
        platforms.tiktok_connect(tokens, *creds, paste=a.paste)
    else:

        def choose(accounts):
            for i, acc in enumerate(accounts, 1):
                print(f"  {i}. @{acc['username']}")
            return accounts[int(input("Which account? ")) - 1]

        creds = ask("Meta app ID", "META_APP_ID", False), ask("Meta app secret", "META_APP_SECRET")
        platforms.instagram_connect(
            tokens, *creds, ask("Graph API Explorer token", "META_SHORT_TOKEN"), choose
        )
    print(f"Connected {a.platform}: {platforms.WHO[a.platform](tokens)}")


def cmd_accounts(a):
    tokens = Tokens()
    for name in queue.PLATFORMS:
        if not tokens.get(name):
            print(f"{name:10} not connected")
            continue
        try:
            print(f"{name:10} {platforms.WHO[name](tokens)}")
        except (ApiError, UnknownOutcome) as e:
            print(f"{name:10} PROBLEM: {e}")


def cmd_add(a):
    tags = [t.strip().lstrip("#") for t in a.tags.split(",") if t.strip()]
    names = [p.strip() for p in a.to.split(",") if p.strip()]
    post = queue.add(
        a.video,
        a.title,
        a.caption,
        tags,
        names,
        queue.parse_when(a.when),
        a.ai == "yes",
        a.privacy,
        a.kids,
    )
    show(post)
    print(f"\nNothing goes out until you approve it: python -m autopost approve {post['id']}")


def cmd_list(a):
    posts = queue.load_all()
    for post in posts:
        show(post)
    if not posts:
        print("The queue is empty.")


def cmd_approve(a):
    post = queue.load(a.id)
    queue.approve(post)
    show(post)


def cmd_cancel(a):
    post = queue.load(a.id)
    for t in post["targets"].values():
        if t["status"] == "waiting":
            t["status"] = "cancelled"
    post["approved"] = None
    queue.save(post)
    show(post)


def cmd_retry(a):
    post = queue.load(a.id)
    t = post["targets"].get(a.platform)
    if not t or t["status"] not in ("failed", "check", "sending"):
        raise ValueError(f"{a.platform} does not need a retry")
    if t["status"] != "failed" and not a.not_posted:
        raise ValueError(
            "this one may already be live. Look at the account first, then add --not-posted"
        )
    post["targets"][a.platform] = {"status": "waiting"}
    queue.save(post)
    show(post)


def send(run_id):
    tokens, problems = Tokens(), 0
    for post in queue.load_all():
        for name, t in post["targets"].items():
            if t["status"] != "sending" or t.get("run") != run_id:
                continue
            try:
                if not queue.is_approved(post):
                    raise ApiError("the post changed after it was approved")
                if not tokens.get(name):
                    raise ApiError(f"{name} is not connected")
                result = platforms.SEND[name](tokens, post, queue.video(post))
            except ApiError as e:
                result = {"status": "failed", "error": str(e)}
            except Exception as e:  # anything unexpected may have happened after the post went live
                result = {
                    "status": "check",
                    "error": f"may or may not be live, look first: {e or type(e).__name__}",
                }
            problems += "error" in result
            post["targets"][name] = result
            queue.save(post)
            print(
                f"{post['id']} {name}: {result['status']} {result.get('url') or result.get('error') or ''}"
            )
    return 1 if problems else 0


def cmd_run(a):
    run_id = uuid.uuid4().hex
    with queue.lock():
        if not queue.claim(run_id):
            print("Nothing is due.")
            return 0
        return send(run_id)


def cmd_claim(a):
    found = queue.claim(a.run_id, [p for p in queue.PLATFORMS if p != "tiktok"])
    print(len(found))


def cmd_send(a):
    return send(a.run_id)


def cmd_stats(a):
    tokens = Tokens()
    for post in queue.load_all():
        for name, t in post["targets"].items():
            if t["status"] != "posted" or name not in platforms.STATS or not tokens.get(name):
                continue
            try:
                found = platforms.STATS[name](tokens, t["id"])
            except (ApiError, UnknownOutcome) as e:
                found = {"problem": e}
            print(f"{post['id']} {name}: " + ", ".join(f"{k} {v}" for k, v in found.items()))


def cmd_export(a):
    path = os.path.abspath(a.file)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(Tokens().export())
    print(
        f"Saved to {path}. Copy its contents into the GitHub secret AUTOPOST_TOKENS, then delete the file."
    )


def parser():
    p = argparse.ArgumentParser(prog="python -m autopost", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)

    def command(name, func, help_text):
        c = sub.add_parser(name, help=help_text)
        c.set_defaults(func=func)
        return c

    c = command("connect", cmd_connect, "sign in to an account")
    c.add_argument("platform", choices=queue.PLATFORMS)
    c.add_argument(
        "--paste", action="store_true", help="sign in on another device and paste the address back"
    )
    command("accounts", cmd_accounts, "show connected accounts")
    c = command("add", cmd_add, "put a video in the queue")
    c.add_argument("video")
    c.add_argument("--title", required=True)
    c.add_argument("--caption", default="")
    c.add_argument("--tags", default="", help="comma-separated")
    c.add_argument("--to", required=True, help="comma-separated: " + ", ".join(queue.PLATFORMS))
    c.add_argument("--when", default="now", help="'now' or a time such as 2027-01-31T19:00")
    c.add_argument(
        "--ai", required=True, choices=("yes", "no"), help="AI-made voice, people or scenes?"
    )
    c.add_argument(
        "--privacy", default="public", choices=("public", "unlisted", "private"), help="YouTube only"
    )
    c.add_argument("--kids", action="store_true", help="the video is made for children (YouTube)")
    command("list", cmd_list, "show the queue")
    command("approve", cmd_approve, "allow a post to go out").add_argument("id")
    command("cancel", cmd_cancel, "stop a post that has not gone out").add_argument("id")
    c = command("retry", cmd_retry, "try a failed platform again")
    c.add_argument("id")
    c.add_argument("platform", choices=queue.PLATFORMS)
    c.add_argument("--not-posted", action="store_true", help="you checked, and it is not live")
    command("run", cmd_run, "send every approved post that is due")
    command("stats", cmd_stats, "views and likes of what was posted")
    command("export", cmd_export, "write the sign-ins to a file for GitHub Actions").add_argument(
        "file"
    )
    command("claim", cmd_claim, "(GitHub Actions) reserve due posts").add_argument("run_id")
    command("send", cmd_send, "(GitHub Actions) send reserved posts").add_argument("run_id")
    return p


def main(argv=None):
    a = parser().parse_args(argv)
    try:
        return a.func(a) or 0
    except (ApiError, UnknownOutcome, ValueError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
