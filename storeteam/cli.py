import argparse

from storeteam.board import Board, RuleError, profit
from storeteam.overview import panel_docs, write


def parser():
    p = argparse.ArgumentParser(prog="storeteam", description="Run the store's team of AI workers")
    p.add_argument("--folder", default="store/team")
    sub = p.add_subparsers(dest="cmd", required=True)

    def cmd(name, text, *args):
        c = sub.add_parser(name, help=text)
        for a in args:
            c.add_argument(a, required=a.startswith("--")) if a.startswith("--") else c.add_argument(a)
        return c

    cmd("init", "make the board", "--limit").add_argument("--words", default="")
    cmd("limit", "change the limit", "amount", "--words")
    cmd("report", "show tasks, approvals and money")
    cmd("overview", "write the worker overview page")
    cmd("log", "show everything that happened")
    cmd("add", "give a worker a task", "worker", "goal")
    cmd("start", "start a task", "id")
    cmd("submit", "send work to the checker", "id", "file")
    cmd("pass", "checker accepts work", "id", "--note")
    cmd("fail", "checker sends work back", "id", "--note")
    cmd("stop", "owner stops a task", "id")
    cmd("redo", "owner sends a task back", "id").add_argument("--note", default="")
    cmd("remove", "owner hides a task", "id")
    cmd("panel", "write the control panel's data files")
    cmd("ask", "ask the owner", "kind", "action").add_argument("--amount", default=0)
    cmd("approve", "record the owner's yes", "id", "--words")
    cmd("refuse", "record the owner's no", "id")
    cmd("use", "an approved action was carried out", "id")
    c = cmd("profit", "money left per order", "--price", "--product", "--shipping")
    for name, default in (("--creator", 0), ("--ads", 0), ("--fee", 6), ("--returns", 5)):
        c.add_argument(name, default=default)
    return p


def run(a):
    if a.cmd == "profit":
        r = profit(a.price, a.product, a.shipping, a.creator, a.ads, a.fee, a.returns)
        return f"left ${r['left']} per order ({r['margin_pct']}%)  TikTok fee ${r['fee']}  creator ${r['creator']}"
    b = Board(a.folder)
    if a.cmd == "init":
        b.init(a.limit, a.words)
    elif a.cmd == "limit":
        b.set_limit(a.amount, a.words)
    elif a.cmd == "overview":
        return str(write(b))
    elif a.cmd == "panel":
        return "\n".join(panel_docs(b))
    elif a.cmd == "redo":
        b.redo(a.id, a.note)
    elif a.cmd == "log":
        return "\n".join(b._need()["log"])
    elif a.cmd == "add":
        return b.add(a.worker, a.goal)["id"]
    elif a.cmd == "start":
        b.start(a.id)
    elif a.cmd == "submit":
        b.submit(a.id, a.file)
    elif a.cmd in ("pass", "fail"):
        b.check(a.id, a.cmd == "pass", a.note)
    elif a.cmd == "ask":
        return b.ask(a.kind, a.action, a.amount)["id"]
    elif a.cmd == "approve":
        b.approve(a.id, a.words)
    elif a.cmd in ("refuse", "use", "stop", "remove"):
        getattr(b, a.cmd)(a.id)
    else:
        return b.report()
    return "ok"


def main(argv=None):
    try:
        print(run(parser().parse_args(argv)))
        return 0
    except RuleError as e:
        print(f"Blocked: {e}")
        return 1
