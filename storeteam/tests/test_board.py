import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from storeteam.board import Board, RuleError, profit
from storeteam.overview import link, page, panel_docs, worker_state


class BoardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.b = Board(self.dir)
        self.b.init(150)
        self.work = self.dir / "w.md"
        self.work.write_text("work")

    def blocked(self, fn, *a, **k):
        with self.assertRaises(RuleError):
            fn(*a, **k)

    def test_work_cannot_skip_the_checker(self):
        t = self.b.add("product-scout", "find products")["id"]
        self.blocked(self.b.submit, t, self.work)
        self.b.start(t)
        self.blocked(self.b.check, t, True, "fine")
        self.b.submit(t, self.work)
        self.blocked(self.b.check, t, True, "fine", by="product-scout")
        self.blocked(self.b.check, t, True, " ")
        self.b.check(t, False, "no sources")
        self.assertEqual(Board(self.dir).data["tasks"][0]["status"], "todo")
        self.b.start(t); self.b.submit(t, self.work); self.b.check(t, True, "sources open")
        self.assertEqual(Board(self.dir).data["tasks"][0]["status"], "done")

    def test_empty_work_and_unknown_worker(self):
        self.blocked(self.b.add, "hacker", "x")
        t = self.b.add("video-writer", "scripts")["id"]
        self.b.start(t)
        self.blocked(self.b.submit, t, self.dir / "missing.md")

    def test_money_needs_a_clear_yes_and_works_once(self):
        a = self.b.ask("spend", "Buy 10 samples from Example", 60)["id"]
        self.blocked(self.b.use, a)
        for words in ("", "no", "yes but wait", "don't do it", "what is it", "not sure, ok?"):
            self.blocked(self.b.approve, a, words)
        self.b.approve(a, "yes buy them")
        self.b.use(a)
        self.blocked(self.b.use, a)
        self.assertEqual(self.b.spent(), Decimal("60.00"))

    def test_limit_counts_approved_money(self):
        a = self.b.ask("spend", "Buy the first batch", 100)["id"]
        c = self.b.ask("spend", "Buy the second batch", 100)["id"]
        self.b.approve(a, "yes")
        self.blocked(self.b.approve, c, "yes")
        self.blocked(self.b.ask, "spend", "Buy a third batch", 50.01)
        self.b.refuse(a)
        self.b.approve(c, "yes")

    def test_hidden_cost_is_blocked(self):
        self.blocked(self.b.ask, "publish", "Publish the product listing", 20)
        self.blocked(self.b.ask, "spend", "Buy some samples now", 0)
        self.blocked(self.b.ask, "spend", "Buy some samples now", "-5")
        self.blocked(self.b.ask, "spend", "Buy some samples now", "nan")

    def test_profit(self):
        self.assertEqual(profit(24.99, 6, 5, returns_pct=0)["left"], Decimal("12.49"))
        self.assertEqual(profit(24.99, 6, 5, 15, returns_pct=0)["left"], Decimal("8.74"))
        # 5% returned: .95 * 8.7421 - .05 * (11 + .29988)
        self.assertEqual(profit(24.99, 6, 5, 15)["left"], Decimal("7.74"))
        self.assertLess(profit(10, 8, 5)["left"], 0)

    def test_overview_shows_real_state_and_escapes_text(self):
        t = self.b.add("video-writer", "<script>bad()</script>")["id"]
        self.assertEqual(worker_state("video-writer", self.b.data["tasks"])[0], "Up next")
        self.b.start(t); self.b.submit(t, self.work)
        self.assertEqual(worker_state("rule-checker", self.b.data["tasks"]), ("Working", "Checking T1"))
        self.assertNotIn("<script>bad", page(self.b))
        self.assertEqual(link("javascript:alert(1)"), "#")

    def test_owner_controls(self):
        t = self.b.add("video-writer", "scripts")["id"]
        self.blocked(self.b.stop, t)
        self.b.start(t)
        self.blocked(self.b.remove, t)
        self.b.stop(t)
        self.blocked(self.b.submit, t, self.work)
        self.b.redo(t, "make it shorter")
        self.assertEqual(self.b.data["tasks"][0]["notes"], ["OWNER: make it shorter"])
        self.b.remove(t)
        self.assertNotIn("scripts", self.b.report())
        self.assertEqual(list(panel_docs(self.b)), ["board/summary"])


if __name__ == "__main__":
    unittest.main()
