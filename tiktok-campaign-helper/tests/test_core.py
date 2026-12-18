import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tiktok_campaign_helper.core import (  # noqa: E402
    Campaign, PostedVideo, Store, make_caption, run_checklist,
    script_outline)


class TestCampaign(unittest.TestCase):
    def test_countdown(self):
        c = Campaign(name="X", deadline="2026-12-26")
        self.assertEqual(c.days_left(date(2026, 12, 18)), 8)
        self.assertEqual(c.status(date(2026, 12, 26)), "LAST DAY")
        self.assertEqual(c.status(date(2026, 12, 27)), "EXPIRED")
        self.assertEqual(Campaign(name="Y").status(), "no deadline")


class TestStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "store.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_get_persist(self):
        s = Store(self.path)
        s.add_campaign(Campaign(name="Frost", theme="Frost Festival",
                                deadline="2026-12-26",
                                hashtags=["PUBGMOBILE", "#Frost"]))
        again = Store(self.path)
        c = again.get_campaign("frost")
        self.assertEqual(c.hashtags, ["#PUBGMOBILE", "#Frost"])

    def test_duplicate_rejected(self):
        s = Store(self.path)
        s.add_campaign(Campaign(name="A"))
        with self.assertRaises(ValueError):
            s.add_campaign(Campaign(name="a"))

    def test_bad_deadline_rejected(self):
        s = Store(self.path)
        with self.assertRaises(ValueError):
            s.add_campaign(Campaign(name="B", deadline="26-12-2026"))

    def test_log_and_totals(self):
        s = Store(self.path)
        s.add_campaign(Campaign(name="Frost"))
        s.log_video(PostedVideo(campaign="Frost", title="Funny Victor",
                                views=183, likes=10))
        t = Store(self.path).totals()
        self.assertEqual((t["videos"], t["views"], t["likes"]), (1, 183, 10))
        with self.assertRaises(KeyError):
            s.log_video(PostedVideo(campaign="Nope", title="x"))


class TestChecklistAndText(unittest.TestCase):
    def test_checklist(self):
        ok, failed = run_checklist({})
        self.assertFalse(ok)
        self.assertEqual(len(failed), 8)
        from tiktok_campaign_helper.core import CHECKLIST
        ok, failed = run_checklist({k: True for k, _ in CHECKLIST})
        self.assertTrue(ok)
        self.assertEqual(failed, [])

    def test_script_and_caption(self):
        c = Campaign(name="Frost", theme="Frost Festival",
                     hashtags=["#PUBGMOBILE"], game_link="https://example.com/game")
        script = script_outline(c)
        self.assertIn("Frost Festival", script)
        self.assertIn("HOOK", script)
        caption = make_caption(c)
        self.assertIn("#PUBGMOBILE", caption)
        self.assertTrue(caption.endswith("https://example.com/game"))


if __name__ == "__main__":
    unittest.main()
