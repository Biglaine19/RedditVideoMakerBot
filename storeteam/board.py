"""The rules of the team. Every command goes through here, so no worker can skip a step.

Task:     todo -> working -> review -> done   (review can send it back to todo)
          the owner can stop, redo or remove a task
Approval: waiting -> approved -> used         (or refused)
"""
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

WORKERS = ("product-scout", "listing-writer", "video-writer", "creator-scout", "order-watcher")
CHECKER = "rule-checker"
KINDS = ("spend", "publish", "message", "change")
NO = re.compile(r"\b(no|not|don'?t|dont|never|wait|stop|cancel|hold|later|maybe|unsure)\b", re.I)
YES = re.compile(r"\b(yes|yep|yeah|approved?|go ahead|do it|ok|okay|sure)\b", re.I)


class RuleError(Exception):
    """The request breaks a team rule."""


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def money(value):
    try:
        amount = Decimal(str(value).replace("$", "").replace(",", ""))
    except InvalidOperation:
        raise RuleError(f"'{value}' is not an amount of money") from None
    if not amount.is_finite() or amount < 0:
        raise RuleError("Amounts must be zero or more")
    return amount.quantize(Decimal("0.01"), ROUND_HALF_UP)


def profit(price, product, shipping, creator_pct=0, ads=0, fee_pct=6, returns_pct=5):
    """Money left from one average order. Returned items are treated as a total loss."""
    price, product, shipping, ads = map(money, (price, product, shipping, ads))
    fee_rate, creator, returns = (money(x) / 100 for x in (fee_pct, creator_pct, returns_pct))
    if not price:
        raise RuleError("Price must be more than zero")
    if returns >= 1 or fee_rate + creator >= 1:
        raise RuleError("Percentages are too high")
    fee = price * fee_rate
    # A refund loses the product, postage and the 20% of the fee TikTok keeps (at most $5).
    loss = product + shipping + min(fee * Decimal("0.2"), Decimal(5))
    left = (1 - returns) * (price - product - shipping - fee - price * creator) - returns * loss - ads
    return {"left": money_signed(left), "margin_pct": money_signed(left / price * 100),
            "fee": money_signed(fee), "creator": money_signed(price * creator)}


def money_signed(value):
    return value.quantize(Decimal("0.01"), ROUND_HALF_UP)


class Board:
    def __init__(self, folder="store/team"):
        self.folder = Path(folder)
        self.path = self.folder / "board.json"
        self.data = json.loads(self.path.read_text("utf-8")) if self.path.exists() else None

    def _need(self):
        if self.data is None:
            raise RuleError("No board yet. Run: python3 -m storeteam init --limit 150")
        return self.data

    def save(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.folder, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)
        os.replace(tmp, self.path)

    def _log(self, text):
        self.data["log"].append(f"{now()}  {text}")

    def _find(self, group, item_id):
        for item in self._need()[group]:
            if item["id"] == item_id:
                return item
        raise RuleError(f"There is no {item_id}")

    def init(self, limit, owner_words=""):
        if self.data is not None:
            raise RuleError("The board already exists")
        self.data = {"limit": str(money(limit)), "limit_set_by": owner_words or "assumed, not confirmed",
                     "tasks": [], "approvals": [], "log": []}
        self._log(f"Board made with a ${money(limit)} limit")
        self.save()

    def set_limit(self, limit, words):
        self._need()
        self._check_yes(words, allow_plain=True)
        self.data.update(limit=str(money(limit)), limit_set_by=words)
        self._log(f"Limit set to ${money(limit)}: \"{words}\"")
        self.save()

    # Tasks
    def add(self, worker, goal):
        data = self._need()
        if worker not in WORKERS:
            raise RuleError(f"Unknown worker. Choose from: {', '.join(WORKERS)}")
        if not goal.strip():
            raise RuleError("A task needs a goal")
        task = {"id": f"T{len(data['tasks']) + 1}", "worker": worker, "goal": goal.strip(),
                "status": "todo", "file": None, "notes": [], "tries": 0}
        data["tasks"].append(task)
        self._log(f"{task['id']} given to {worker}")
        self.save()
        return task

    def _move(self, task_id, before, after):
        task = self._find("tasks", task_id)
        if task["status"] != before:
            raise RuleError(f"{task_id} is '{task['status']}', it must be '{before}' first")
        task["status"] = after
        self._log(f"{task_id} is now {after}")
        return task

    def start(self, task_id):
        self._move(task_id, "todo", "working")["tries"] += 1
        self.save()

    def submit(self, task_id, file):
        path = Path(file)
        if not path.is_file() or not path.read_text("utf-8").strip():
            raise RuleError("Submit a file that exists and is not empty")
        self._move(task_id, "working", "review")["file"] = str(path)
        self.save()

    def check(self, task_id, passed, note, by=CHECKER):
        task = self._find("tasks", task_id)
        if by != CHECKER:
            raise RuleError(f"Only {CHECKER} can check work")
        if not note.strip():
            raise RuleError("A check needs a note that says what was checked")
        self._move(task_id, "review", "done" if passed else "todo")
        task["notes"].append(f"{'PASS' if passed else 'FAIL'}: {note.strip()}")
        self.save()

    # The owner's controls
    def _from(self, task_id, before, after):
        task = self._find("tasks", task_id)
        if task["status"] not in before:
            raise RuleError(f"{task_id} is '{task['status']}', it must be {' or '.join(before)}")
        task["status"] = after
        self._log(f"{task_id} is now {after}, asked by the owner")
        return task

    def stop(self, task_id):
        self._from(task_id, ("working", "review"), "stopped")
        self.save()

    def redo(self, task_id, note=""):
        task = self._from(task_id, ("done", "stopped"), "todo")
        if note.strip():
            task["notes"].append(f"OWNER: {note.strip()}")
        self.save()

    def remove(self, task_id):
        """Hide a task. It stays on the board so ids and history never change."""
        self._from(task_id, ("todo", "done", "stopped"), "removed")
        self.save()

    # Approvals
    def spent(self):
        return sum((Decimal(a["amount"]) for a in self._need()["approvals"] if a["status"] == "used"), Decimal(0))

    def promised(self):
        return sum((Decimal(a["amount"]) for a in self._need()["approvals"]
                    if a["status"] in ("approved", "used")), Decimal(0))

    def _check_room(self, amount):
        room = Decimal(self.data["limit"]) - self.promised()
        if amount > room:
            raise RuleError(f"${amount} is over the limit: ${room} is left of ${self.data['limit']}")

    def ask(self, kind, action, amount=0):
        data = self._need()
        amount = money(amount)
        if kind not in KINDS:
            raise RuleError(f"Kind must be one of: {', '.join(KINDS)}")
        if len(action.strip()) < 10:
            raise RuleError("Describe the exact action")
        if (kind == "spend") != (amount > 0):
            raise RuleError("A spend needs an amount, and nothing else can have one")
        self._check_room(amount)
        item = {"id": f"A{len(data['approvals']) + 1}", "kind": kind, "action": action.strip(),
                "amount": str(amount), "status": "waiting", "words": None}
        data["approvals"].append(item)
        self._log(f"{item['id']} waiting for the owner")
        self.save()
        return item

    @staticmethod
    def _check_yes(words, allow_plain=False):
        if NO.search(words or "") or not (words or "").strip() or not (allow_plain or YES.search(words)):
            raise RuleError("Those words are not a clear yes")

    def approve(self, item_id, words):
        item = self._find("approvals", item_id)
        if item["status"] != "waiting":
            raise RuleError(f"{item_id} is already {item['status']}")
        self._check_yes(words)
        self._check_room(Decimal(item["amount"]))
        item.update(status="approved", words=words)
        self._log(f"{item_id} approved: \"{words}\"")
        self.save()

    def refuse(self, item_id):
        item = self._find("approvals", item_id)
        if item["status"] not in ("waiting", "approved"):
            raise RuleError(f"{item_id} is already {item['status']}")
        item["status"] = "refused"
        self._log(f"{item_id} refused")
        self.save()

    def use(self, item_id):
        """Mark an approved action as carried out. Each approval works once."""
        item = self._find("approvals", item_id)
        if item["status"] != "approved":
            raise RuleError(f"{item_id} is {item['status']}, not approved. Do not do it")
        item["status"] = "used"
        self._log(f"{item_id} carried out")
        self.save()

    def report(self):
        data = self._need()
        lines = [f"Limit ${data['limit']} ({data['limit_set_by']})  spent ${self.spent():.2f}  "
                 f"approved ${self.promised():.2f}", "", "NEEDS THE OWNER"]
        waiting = [a for a in data["approvals"] if a["status"] == "waiting"]
        lines += [f"  {a['id']}  {a['kind']}  ${a['amount']}  {a['action']}" for a in waiting] or ["  nothing"]
        lines += ["", "TASKS"]
        for t in data["tasks"]:
            if t["status"] == "removed":
                continue
            lines.append(f"  {t['id']}  {t['status']:<8} {t['worker']:<15} {t['goal'][:80]}")
            if t["notes"]:
                lines.append(f"      {t['notes'][-1][:200]}")
        return "\n".join(lines if data["tasks"] else lines + ["  none"])
