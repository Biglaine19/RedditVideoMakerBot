"""Small HTTP helper on top of urllib. Error messages never include tokens."""

import json
import re
import urllib.error
import urllib.parse
import urllib.request

SECRET = re.compile(
    r"((?:access_token|refresh_token|client_secret|fb_exchange_token|code_verifier)"
    r"[\"']?\s*[=:]\s*[\"']?)[^&\s\"',}]+",
    re.I,
)


class ApiError(Exception):
    """A platform refused the request, so nothing was posted by it."""

    def __init__(self, message, status=None):
        super().__init__(SECRET.sub(r"\1***", str(message)))
        self.status = status


class UnknownOutcome(Exception):
    """The connection broke, so the request may or may not have gone through."""


class Response:
    def __init__(self, status, headers, body):
        self.status, self.headers, self.body = status, headers, body

    def json(self):
        try:
            return json.loads(self.body or b"{}")
        except ValueError:
            raise ApiError(f"unexpected reply (HTTP {self.status})", self.status) from None


def request(method, url, *, params=None, form=None, data=None, body=None, headers=None, timeout=120):
    """Send a request. `form` is url-encoded, `data` is sent as JSON, `body` is raw bytes or a file."""
    headers = dict(headers or {})
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    if form is not None:
        body = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json; charset=UTF-8"
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return Response(r.status, r.headers, r.read())
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")[:600]
        # A server error can arrive after the work was done, so it does not prove a refusal.
        if e.code >= 500:
            raise UnknownOutcome(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}") from None
        raise ApiError(f"HTTP {e.code}: {text}", e.code) from None
    except (urllib.error.URLError, OSError) as e:
        host = urllib.parse.urlsplit(url).netloc
        raise UnknownOutcome(f"no answer from {host}: {type(e).__name__}") from None
