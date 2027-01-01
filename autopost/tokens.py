"""Account tokens. Kept outside the repository, because the repository may be public."""

import json
import os
from pathlib import Path


def home():
    return Path(os.environ.get("AUTOPOST_HOME") or Path.home() / ".autopost")


class Tokens:
    def __init__(self):
        self.path = home() / "tokens.json"
        env = os.environ.get("AUTOPOST_TOKENS")
        self.from_env = bool(env)
        if env:
            self.data = json.loads(env)
        elif self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.data = {}

    def get(self, platform):
        return self.data.get(platform)

    def set(self, platform, values):
        self.data[platform] = values
        if self.from_env:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        tmp = self.path.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)
        os.replace(tmp, self.path)

    def export(self):
        """What GitHub Actions needs. TikTok is left out: its refresh token changes on every use,
        and a repository secret cannot be updated from a run."""
        return json.dumps({k: v for k, v in self.data.items() if k != "tiktok"})
