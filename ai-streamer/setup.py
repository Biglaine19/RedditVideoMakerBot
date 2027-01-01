"""Install and run your AI streamer on your own computer.

    python setup.py install --character savage --your-name Sam
    python setup.py start
    python setup.py chat YOUR_TWITCH_CHANNEL
"""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = HERE / "app"
REPO = "https://github.com/Open-LLM-VTuber/Open-LLM-VTuber"
COMMIT = "992309c0aa19845960228f880013d4685fde93b5"  # the version this was tested with
VOICE = "vits-piper-en_US-libritts_r-medium"
VOICE_URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{VOICE}.tar.bz2"
VOICE_SHA256 = "10dc268f3e371696d721486123e2705a9fc1faa113491979fde4d88dba1f1b1c"
NEEDS = {
    "git": "https://git-scm.com/downloads",
    "uv": "https://docs.astral.sh/uv/getting-started/installation/",
    "ollama": "https://ollama.com/download",
}


def run(*cmd, cwd=None):
    print("$", " ".join(map(str, cmd)), flush=True)
    code = subprocess.run([str(c) for c in cmd], cwd=cwd).returncode
    if code:
        raise SystemExit(code)


def get_voice():
    models = APP / "models"
    if (models / VOICE / "tokens.txt").exists():
        return
    models.mkdir(exist_ok=True)
    print("Downloading her voice (80 MB)", flush=True)
    archive = models / f"{VOICE}.tar.bz2"
    urllib.request.urlretrieve(VOICE_URL, archive)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != VOICE_SHA256:
        archive.unlink()
        raise SystemExit("The voice download was damaged. Run install again.")
    with tarfile.open(archive) as t:
        t.extractall(models)
    archive.unlink()


def install(a):
    missing = [name for name in NEEDS if not shutil.which(name)]
    if missing:
        print("Install these first, then open a new terminal and run this again:")
        for name in missing:
            print(f"  {name}: {NEEDS[name]}")
        raise SystemExit(1)
    if not (APP / ".git").exists():
        run("git", "init", "-q", APP)
        run("git", "remote", "add", "origin", REPO, cwd=APP)
    if not (APP / "run_server.py").exists():
        run("git", "fetch", "-q", "--depth", "1", "origin", COMMIT, cwd=APP)
        run("git", "checkout", "-q", COMMIT, cwd=APP)
    run("git", "submodule", "update", "--init", "--depth", "1", cwd=APP)
    run("uv", "sync", "--frozen", cwd=APP)
    get_voice()
    run("ollama", "pull", a.model)
    run("uv", "run", "--frozen", "python", HERE / "configure.py", "--app", APP, "--voice", f"models/{VOICE}",
        "--character", a.character, "--model", a.model, "--your-name", a.your_name, cwd=APP)
    print("\nDone. Next: python setup.py start")


def need_app():
    if not (APP / "conf.yaml").exists():
        raise SystemExit("Not installed yet. Run: python setup.py install")


def start(a):
    need_app()
    print("When it says it is running, open http://localhost:12393 (first start downloads about 1 GB)")
    run("uv", "run", "--frozen", "run_server.py", cwd=APP)


def chat(a):
    need_app()
    run("uv", "run", "--frozen", "python", HERE / "twitch_chat.py", a.channel, cwd=APP)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("install", help="download everything and write her settings")
    i.add_argument("--character", default="savage", choices=sorted(f.stem for f in (HERE / "characters").glob("*.yaml")))
    i.add_argument("--model", default="gemma3:4b", help="any Ollama model; it needs vision to see your screen")
    i.add_argument("--your-name", default="Streamer", help="what she calls you")
    i.set_defaults(fn=install)
    sub.add_parser("start", help="start her").set_defaults(fn=start)
    c = sub.add_parser("chat", help="let her read a Twitch chat")
    c.add_argument("channel")
    c.set_defaults(fn=chat)
    a = p.parse_args()
    os.environ.pop("VIRTUAL_ENV", None)
    try:
        a.fn(a)
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
