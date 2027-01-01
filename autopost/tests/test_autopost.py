"""Runs the real code against a local stand-in for the three platforms. No network, no accounts.

python -m unittest discover -s autopost/tests -t .
"""

import contextlib
import datetime as dt
import hashlib
import http.server
import io
import json
import os
import re
import stat
import tempfile
import threading
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

from autopost import cli, oauth, platforms, queue
from autopost.http import ApiError
from autopost.tokens import Tokens


class Fake(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, data=None, headers=()):
        body = json.dumps(data or {}).encode()
        self.send_response(code)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_any(self):
        s, base = self.server, f"http://127.0.0.1:{self.server.server_port}"
        url = urllib.parse.urlsplit(self.path)
        query = dict(urllib.parse.parse_qsl(url.query))
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        kind, key = self.headers.get("Content-Type", ""), (self.command, url.path)
        form = dict(urllib.parse.parse_qsl(body.decode())) if "urlencoded" in kind else {}
        data = json.loads(body) if "json" in kind else {}
        s.calls.append((key, query, form, data, dict(self.headers)))
        if key in s.break_on:
            code = s.break_on[key]
            return self.connection.close() if code is None else self.reply(code, {"error": "boom"})
        # Google
        if key == ("POST", "/gtoken"):
            return self.reply(200, {"access_token": "yt-access", "refresh_token": "yt-refresh"})
        if key == ("POST", "/upload/youtube/v3/videos"):
            return self.reply(200, {}, [("Location", base + "/yt-session")])
        if key == ("PUT", "/yt-session"):
            s.files["youtube"] = body
            return self.reply(201, {"id": "YT1", "status": {"privacyStatus": s.yt_privacy}})
        if key == ("GET", "/youtube/v3/videos"):
            return self.reply(
                200, {"items": [{"statistics": {"viewCount": "12", "likeCount": "3"}}]}
            )
        # Meta
        if key == ("GET", "/graph/oauth/access_token"):
            return self.reply(200, {"access_token": "long"})
        if key == ("GET", "/graph/me/accounts"):
            return self.reply(
                200,
                {"data": [{"id": "P0", "access_token": "p0"}, {"id": "P1", "access_token": "p1"}]},
            )
        if key == ("GET", "/graph/P0"):
            return self.reply(200, {"id": "P0"})
        if key == ("GET", "/graph/P1"):
            return self.reply(200, {"instagram_business_account": {"id": "IG", "username": "owl"}})
        if key == ("POST", "/graph/IG/media"):
            return self.reply(200, {"id": "BOX", "uri": base + "/rupload/BOX"})
        if key == ("POST", "/rupload/BOX"):
            ok = self.headers["offset"] == "0" and int(self.headers["file_size"]) == len(body)
            s.files["instagram"] = body
            return self.reply(200, {"success": ok})
        if key == ("GET", "/graph/BOX"):
            return self.reply(
                200, {"status_code": s.ig_states.pop(0) if s.ig_states else "FINISHED"}
            )
        if key == ("POST", "/graph/IG/media_publish"):
            return self.reply(200, {"id": "M1"})
        if key == ("GET", "/graph/M1"):
            return self.reply(200, {"permalink": "https://instagram.com/reel/x"})
        if key == ("GET", "/graph/M1/insights"):
            return self.reply(200, {"data": [{"name": "views", "values": [{"value": 7}]}]})
        # TikTok: a refresh token works once
        if key == ("POST", "/tt/oauth/token/"):
            if form["refresh_token"] != f"r{s.rotation}":
                return self.reply(200, {"error": "invalid_grant", "error_description": "used"})
            s.rotation += 1
            return self.reply(200, {"access_token": "tt", "refresh_token": f"r{s.rotation}"})
        if key == ("POST", "/tt/post/publish/inbox/video/init/"):
            s.tt_source, s.files["tiktok"] = data["source_info"], b""
            return self.reply(
                200,
                {
                    "data": {"publish_id": "J", "upload_url": base + "/ttup?sig=1"},
                    "error": {"code": s.tt_error},
                },
            )
        if key == ("PUT", "/ttup"):
            first, last, total = map(
                int, re.match(r"bytes (\d+)-(\d+)/(\d+)", self.headers["Content-Range"]).groups()
            )
            if first != len(s.files["tiktok"]) or last - first + 1 != len(body):
                return self.reply(416)
            s.files["tiktok"] += body
            return self.reply(201 if last + 1 == total else 206)
        if key == ("POST", "/tt/post/publish/status/fetch/"):
            return self.reply(
                200, {"data": {"status": "SEND_TO_USER_INBOX"}, "error": {"code": "ok"}}
            )
        self.reply(404, {"error": str(key)})

    do_GET = do_POST = do_PUT = handle_any


class Case(unittest.TestCase):
    def setUp(self):
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
        for k, v in dict(
            calls=[],
            files={},
            break_on={},
            ig_states=[],
            rotation=1,
            yt_privacy="public",
            tt_error="ok",
        ).items():
            setattr(self.srv, k, v)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir, base = Path(tmp.name), f"http://127.0.0.1:{self.srv.server_port}"
        env = {
            "AUTOPOST_HOME": str(self.dir / "home"),
            "AUTOPOST_QUEUE": str(self.dir / "q"),
            "no_proxy": "127.0.0.1",
        }
        for p in (
            mock.patch.dict(os.environ, env),
            mock.patch.multiple(
                platforms,
                GOOGLE_TOKEN=base + "/gtoken",
                YOUTUBE=base,
                GRAPH=base + "/graph",
                TIKTOK=base + "/tt",
                POLL_SECONDS=0,
            ),
        ):
            p.start()
            self.addCleanup(p.stop)
        os.environ.pop("AUTOPOST_TOKENS", None)
        self.src = self.dir / "clip.mp4"
        self.src.write_bytes(os.urandom(70_000))
        t = Tokens()
        t.set("youtube", {"client_id": "c", "client_secret": "s", "refresh_token": "r"})
        t.set("instagram", {"id": "IG", "username": "owl", "token": "p1"})
        t.set("tiktok", {"client_key": "k", "client_secret": "s", "refresh_token": "r1"})

    def go(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cli.main([str(a) for a in args])
        return code, out.getvalue()

    def add(self, to="youtube", *more, approve=True):
        code, out = self.go(
            "add",
            self.src,
            "--title",
            "My clip",
            "--caption",
            "Hi",
            "--tags",
            "a,#b",
            "--to",
            to,
            "--ai",
            "yes",
            *more,
        )
        self.assertEqual(code, 0, out)
        post_id = re.search(r"autopost approve (\S+)", out)[1]
        if approve:
            self.assertEqual(self.go("approve", post_id)[0], 0)
        return post_id

    def target(self, post_id, name):
        return queue.load(post_id)["targets"][name]

    def sent(self, method, path):
        return [c for c in self.srv.calls if c[0] == (method, path)]

    def test_posts_everywhere_with_the_exact_file(self):
        self.srv.ig_states = ["IN_PROGRESS"]
        pid = self.add("youtube,instagram,tiktok")
        code, out = self.go("run")
        self.assertEqual(code, 0, out)
        for name in queue.PLATFORMS:
            self.assertEqual(self.srv.files[name], self.src.read_bytes(), name)
        self.assertEqual(self.target(pid, "youtube")["url"], "https://youtube.com/shorts/YT1")
        self.assertEqual(self.target(pid, "instagram")["url"], "https://instagram.com/reel/x")
        self.assertEqual(self.target(pid, "tiktok")["status"], "in your TikTok inbox")
        meta = self.sent("POST", "/upload/youtube/v3/videos")[0][3]
        self.assertTrue(meta["status"]["containsSyntheticMedia"])
        self.assertEqual(meta["snippet"]["description"], "Hi\n\n#a #b")
        self.assertEqual(self.sent("POST", "/graph/IG/media")[0][2]["is_ai_generated"], "true")
        self.assertIn("views 7", self.go("stats")[1])

    def test_second_run_sends_nothing(self):
        self.add()
        self.go("run")
        self.assertIn("Nothing is due", self.go("run")[1])
        self.assertEqual(len(self.sent("PUT", "/yt-session")), 1)

    def test_unapproved_and_future_posts_stay_put(self):
        self.add(approve=False)
        self.add("youtube", "--when", "2999-01-01T10:00")
        self.assertIn("Nothing is due", self.go("run")[1])
        self.assertEqual(self.srv.calls, [])

    def test_any_edit_cancels_the_approval(self):
        for field, value in (
            ("caption", "other"),
            ("title", "x"),
            ("ai", False),
            ("when", "2020-01-01T00:00:00+00:00"),
        ):
            pid = self.add()
            post = queue.load(pid)
            post[field] = value
            queue.save(post)
            self.assertFalse(queue.is_approved(queue.load(pid)), field)
        pid = self.add()
        queue.video(queue.load(pid)).write_bytes(b"different")
        self.assertFalse(queue.is_approved(queue.load(pid)))
        self.assertIn("Nothing is due", self.go("run")[1])

    def test_edit_between_claim_and_send_is_not_posted(self):
        pid = self.add()
        self.assertEqual(self.go("claim", "r")[1].strip(), "1")
        queue.video(queue.load(pid)).write_bytes(b"different")
        self.assertEqual(self.go("send", "r")[0], 1)
        self.assertEqual(self.srv.calls, [])

    def test_lost_connection_while_publishing_is_never_retried_blindly(self):
        for failure in (None, 503):
            self.srv.break_on = {("POST", "/graph/IG/media_publish"): failure}
            pid = self.add("instagram")
            self.assertEqual(self.go("run")[0], 1)
            self.assertEqual(self.target(pid, "instagram")["status"], "check")
            self.assertIn("Nothing is due", self.go("run")[1])
            self.assertEqual(self.go("retry", pid, "instagram")[0], 1)
            self.srv.break_on = {}
            self.assertEqual(self.go("retry", pid, "instagram", "--not-posted")[0], 0)
            self.assertEqual(self.go("run")[0], 0)

    def test_link_lookup_failure_still_counts_as_posted(self):
        self.srv.break_on = {("GET", "/graph/M1"): 400}
        pid = self.add("instagram")
        self.assertEqual(self.go("run")[0], 0)
        self.assertEqual(self.target(pid, "instagram")["status"], "posted")

    def test_one_platform_failing_does_not_stop_the_others(self):
        self.srv.break_on = {("POST", "/upload/youtube/v3/videos"): 403}
        pid = self.add("youtube,instagram")
        self.assertEqual(self.go("run")[0], 1)
        self.assertEqual(self.target(pid, "youtube")["status"], "failed")
        self.assertEqual(self.target(pid, "instagram")["status"], "posted")

    def test_crashed_run_is_not_resent(self):
        self.add()
        self.go("claim", "dead-run")
        self.assertIn("Nothing is due", self.go("run")[1])
        self.assertEqual(self.go("send", "other-run")[0], 0)
        self.assertEqual(self.srv.calls, [])

    def test_lock_blocks_a_second_run(self):
        self.add()
        with queue.lock():
            self.assertIn("another run is active", self.go("run")[1])

    def test_privacy_changed_by_youtube_is_reported(self):
        self.srv.yt_privacy = "private"
        pid = self.add()
        self.go("run")
        self.assertIn("set this video to private", self.target(pid, "youtube")["note"])

    def test_instagram_processing_error_is_not_published(self):
        self.srv.ig_states = ["ERROR"]
        self.add("instagram")
        self.assertEqual(self.go("run")[0], 1)
        self.assertEqual(self.sent("POST", "/graph/IG/media_publish"), [])

    def test_tiktok_error_inside_http_200(self):
        self.srv.tt_error = "scope_not_authorized"
        pid = self.add("tiktok")
        self.go("run")
        self.assertIn("scope_not_authorized", self.target(pid, "tiktok")["error"])

    def test_tiktok_saves_each_new_refresh_token(self):
        for _ in range(2):
            self.add("tiktok")
            self.assertEqual(self.go("run")[0], 0)
        self.assertEqual(Tokens().get("tiktok")["refresh_token"], "r3")

    def test_tiktok_chunk_rules(self):
        mb = 1_000_000
        for size in (1, 4 * mb, 19_999_999, 20 * mb, 50_000_123, 64 * mb + 1, 999 * mb):
            chunk, count = platforms.tiktok_chunks(size)
            self.assertEqual(count, size // chunk)
            self.assertLessEqual(chunk, 64 * mb)
            self.assertLessEqual(size - chunk * (count - 1), 128 * mb)
            self.assertTrue(chunk >= 5 * 1024 * 1024 or count == 1)

    def test_tiktok_large_file_arrives_in_order(self):
        self.src.write_bytes(os.urandom(1000) * 25_001)
        self.add("tiktok")
        self.assertEqual(self.go("run")[0], 0)
        self.assertEqual(self.srv.files["tiktok"], self.src.read_bytes())
        self.assertEqual(self.srv.tt_source["total_chunk_count"], 2)

    def test_instagram_connect_finds_the_linked_account(self):
        t = Tokens()
        platforms.instagram_connect(t, "app", "secret", "short")
        self.assertEqual(t.get("instagram"), {"id": "IG", "username": "owl", "token": "p1"})

    def test_sign_in_checks_state_and_pkce_styles(self):
        self.assertEqual(oauth.read_callback("http://x/?code=abc&state=s", "s"), "abc")
        with self.assertRaises(ApiError):
            oauth.read_callback("http://x/?code=abc&state=evil", "s")
        verifier, challenge = oauth.pkce(hex_challenge=True)
        self.assertEqual(challenge, hashlib.sha256(verifier.encode()).hexdigest())
        self.assertTrue(43 <= len(verifier) <= 128)
        self.assertNotIn("=", oauth.pkce()[1])

    def test_tokens_are_private_and_export_leaves_out_tiktok(self):
        mode = stat.S_IMODE((self.dir / "home/tokens.json").stat().st_mode)
        self.assertEqual(mode, 0o600)
        self.assertEqual(self.go("export", self.dir / "x.json")[0], 0)
        self.assertEqual(
            set(json.loads((self.dir / "x.json").read_text())), {"youtube", "instagram"}
        )
        with mock.patch.dict(os.environ, {"AUTOPOST_TOKENS": (self.dir / "x.json").read_text()}):
            self.add("youtube,tiktok")
            self.assertEqual(self.go("claim", "r")[1].strip(), "1")
            self.assertEqual(self.go("send", "r")[0], 0)

    def test_errors_hide_secrets(self):
        self.assertNotIn(
            "SECRET", str(ApiError('{"access_token": "SECRET"} client_secret=SECRET&x=1'))
        )

    def test_bad_input_is_refused(self):
        when = dt.datetime.now(dt.timezone.utc)
        for bad in (
            dict(platforms=["myspace"]),
            dict(title=""),
            dict(title="a<b"),
            dict(caption="x" * 2201),
            dict(src="nope.mp4"),
        ):
            args = (
                dict(
                    src=self.src,
                    title="t",
                    caption="",
                    tags=[],
                    platforms=["youtube"],
                    when=when,
                    ai=True,
                )
                | bad
            )
            with self.assertRaises(ValueError):
                queue.add(**args)
        self.assertEqual(self.go("approve", "../../etc")[0], 1)


if __name__ == "__main__":
    unittest.main()
