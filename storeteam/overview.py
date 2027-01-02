"""Writes the worker overview: one private web page made from the board."""
import json
from decimal import Decimal
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from storeteam.board import CHECKER, WORKERS, now

JOBS = {"product-scout": "Finds products and rules out bad ones", "listing-writer": "Writes product pages",
        "video-writer": "Writes TikTok scripts", "creator-scout": "Finds creators to work with",
        "order-watcher": "Watches orders, returns and stock", CHECKER: "Looks for mistakes in everyone's work"}
STATES = {"working": "Working", "review": "Being checked", "todo": "Up next", "done": "Finished", "stopped": "Stopped"}

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff3dc,#2a0b12);--ink:light-dark(#2a0b12,#fff3dc);--card:light-dark(#fff,#421620);--red:#c92c10;--sun:#ffb81c;--dark:#2a0b12}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Hanken Grotesk",system-ui,sans-serif;overflow-x:clip}
header,section{padding:clamp(24px,4vw,48px) max(5vw,16px)}header{background:var(--red);color:#fff}
h1,h2,h3{line-height:1.1;margin:0}h1{font-size:clamp(32px,6vw,52px);font-weight:800}h2{font-size:28px;margin-bottom:18px}h3{font-size:19px}p{margin:6px 0;max-width:68ch}
.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr))}header .grid{margin-top:24px}section .grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));margin-top:16px}
article{background:var(--card);color:var(--ink);border-radius:14px;padding:18px;overflow-wrap:anywhere}
.state{display:inline-block;border-radius:99px;padding:2px 12px;margin-bottom:12px;font-size:14px;font-weight:700;border:2px solid currentColor}
.on .state{background:var(--sun);border-color:var(--sun);color:var(--dark)}.big{font-size:36px;font-weight:800;line-height:1.1}small{font-size:14px}
.sun{background:var(--sun);color:var(--dark)}a{color:inherit;font-weight:700}
button{font:700 16px/1 inherit;font-family:inherit;min-height:44px;padding:0 20px;border:0;border-radius:99px;background:var(--dark);color:#fff;cursor:pointer}:focus-visible{outline:3px solid currentColor;outline-offset:3px}
blockquote{margin:16px 0;padding:16px;background:#fff;border-radius:14px;max-width:72ch}li{margin-bottom:8px}ul{padding-left:20px;margin:0}"""


def worker_state(name, tasks):
    """The worker's most pressing task and a plain word for it."""
    if name == CHECKER:
        waiting = [t for t in tasks if t["status"] == "review"]
        checks = sum(len(t["notes"]) for t in tasks)
        return ("Working", f"Checking {waiting[0]['id']}") if waiting else (
            ("Ready", f"{checks} check{'s' * (checks != 1)} done") if checks else ("Waiting", "Nothing to check yet"))
    mine = [t for t in tasks if t["worker"] == name]
    for status in ("working", "review", "todo", "stopped"):
        for t in mine:
            if t["status"] == status:
                return STATES[status], t["goal"]
    return ("Finished", mine[-1]["goal"]) if mine else ("Waiting", "No task yet")


def link(url):
    parts = urlsplit(url)
    return escape(url) if parts.scheme == "https" and parts.netloc else "#"


def page(board, shop="EPIC"):
    data = board._need()
    tasks = [t for t in data["tasks"] if t["status"] != "removed"]
    cards = ""
    for name in (*WORKERS, CHECKER):
        state, text = worker_state(name, tasks)
        on = " class=on" if state in ("Working", "Being checked") else ""
        cards += (f"<article{on}><span class=state>{state}</span><h3>{escape(name.replace('-', ' ').capitalize())}</h3>"
                  f"<p>{JOBS[name]}</p><small>{escape(text)}</small></article>")
    waiting = [a for a in data["approvals"] if a["status"] == "waiting"]
    asks = "".join(f"<li><b>{escape(a['id'])}</b> {escape(a['action'])} (${escape(a['amount'])})</li>" for a in waiting)
    guess = "" if "not confirmed" not in data["limit_set_by"] else " This limit is a guess until you confirm it."
    return f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width">
<title>{escape(shop)} worker overview</title>
<meta name="claude:search" content="Status board for a small shop's team of AI workers. Shows what each worker is doing, spending against the limit, decisions waiting for the owner, and suppliers to contact with a message to copy. Red header over rounded cards.">
<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;700;800&display=swap"><style>{CSS}</style></head><body>
<header><h1>{escape(shop)} worker overview</h1><p>Updated {escape(now())}. This is a snapshot, so ask your manager to refresh it.</p>
<div class=grid>{cards}</div></header>
{suppliers(board)}
<section><h2>Money and decisions</h2><div class=grid>
<article><div class=big>${board.spent():.2f}</div><p>spent of a ${escape(data['limit'])} limit.{guess}</p></article>
<article><div class=big>{len(waiting)}</div><p>decision{'s' * (len(waiting) != 1)} waiting for your yes</p>{f'<ul>{asks}</ul>' if asks else ''}</article>
<article><div class=big>{sum(t['status'] == 'done' for t in tasks)}</div><p>of {len(tasks)} task{'s' * (len(tasks) != 1)} finished and checked</p></article></div></section>
<script>{{const b=document.getElementById('copy');if(b)b.onclick=()=>navigator.clipboard.writeText(document.getElementById('msg').textContent).then(()=>b.textContent='Copied',()=>b.textContent='Select the text to copy it')}}</script></body></html>"""


def suppliers(board):
    path = board.folder / "suppliers.json"
    if not path.exists():
        return ""
    s = json.loads(path.read_text("utf-8"))
    limit = Decimal(s["limit"])
    cards = "".join(
        f"<article><h3>{escape(i['name'])}</h3><p class=big>${escape(i['price'])}</p><p>a bag before shipping and duty. "
        f"Leaves <b>${limit - Decimal(i['price']):.2f}</b> for both.</p><small>Smallest order {escape(i['min'])}. {escape(i['years'])}. "
        f"Rated {escape(i['rating'])}. {escape(i['note'])}</small><p><a href=\"{link(i['url'])}\">Open the listing</a></p></article>"
        for i in s["items"])
    return (f"<section class=sun><h2>Ask these suppliers for a price</h2><p>{escape(s['product'])}. Delivered price must be "
            f"${limit} or less ({escape(s['limit_note'])}). Listings seen {escape(s['seen'])}. Not contacted, and nothing ordered.</p>"
            f"<div class=grid>{cards}</div><blockquote id=msg>{escape(s['message'])}</blockquote><button id=copy>Copy message</button></section>")


def write(board):
    html = page(board)
    out = board.folder / "overview.html"
    out.write_text(html, "utf-8")
    return out


def panel_docs(board):
    """What the control panel's database should hold, one JSON file per document."""
    data = board._need()
    out = board.folder / "panel"
    docs = {"board/summary": {"limit": data["limit"], "spent": f"{board.spent():.2f}", "updated": now(),
                              "guess": "not confirmed" in data["limit_set_by"],
                              "waiting": sum(a["status"] == "waiting" for a in data["approvals"])}}
    for t in data["tasks"]:
        if t["status"] == "removed":
            continue
        docs[f"tasks/{t['id']}"] = {"worker": t["worker"], "goal": t["goal"], "status": t["status"],
                                    "note": t["notes"][-1] if t["notes"] else "", "has": bool(t["file"])}
        if t["file"]:
            docs[f"results/{t['id']}"] = {"text": Path(t["file"]).read_text("utf-8")}
    for name, doc in docs.items():
        path = out / f"{name}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc), "utf-8")
    return docs
