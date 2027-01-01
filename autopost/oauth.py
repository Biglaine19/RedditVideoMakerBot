"""Browser sign-in for YouTube and TikTok (OAuth with PKCE and a local callback)."""

import base64
import hashlib
import http.server
import secrets
import urllib.parse
import webbrowser

from autopost.http import ApiError


def pkce(hex_challenge=False):
    verifier = secrets.token_urlsafe(64)[:96]
    digest = hashlib.sha256(verifier.encode()).digest()
    # TikTok wants the hash in hex, everyone else in base64url.
    challenge = (
        digest.hex() if hex_challenge else base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    )
    return verifier, challenge


def read_callback(url, state):
    query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
    if query.get("state") != state:
        raise ApiError("sign-in reply did not match this request; start again")
    if "code" not in query:
        raise ApiError("sign-in was refused: " + query.get("error", "no code returned"))
    return query["code"]


def sign_in(authorize_url, params, path="/callback/", paste=False):
    """Open the sign-in page and return (code, redirect_uri).

    With paste=True the browser can be on another device: its last page will fail to load, and the
    person pastes that page's address here."""
    state = secrets.token_urlsafe(24)
    got = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if urllib.parse.urlsplit(self.path).path != path:
                self.send_error(404)
                return
            got["url"] = self.path
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<h1>Done</h1><p>You can close this page.</p>")

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    try:
        redirect = f"http://127.0.0.1:{server.server_port}{path}"
        url = (
            authorize_url
            + "?"
            + urllib.parse.urlencode(
                {**params, "response_type": "code", "redirect_uri": redirect, "state": state}
            )
        )
        print("\nOpen this page and sign in:\n\n" + url + "\n")
        if paste:
            got["url"] = input("Paste the full address of the page you end up on: ").strip()
        else:
            webbrowser.open(url)
            server.timeout = 300
            while "url" not in got:
                before = len(got)
                server.handle_request()
                if len(got) == before and "url" not in got:
                    raise ApiError("no sign-in within 5 minutes")
        return read_callback(got["url"], state), redirect
    finally:
        server.server_close()
