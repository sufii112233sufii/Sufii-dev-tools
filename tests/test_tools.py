import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from sufii_dev_tools import data, files, links


class TestFiles(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.root = Path(self.dir.name)

    def tearDown(self):
        self.dir.cleanup()

    def test_category(self):
        self.assertEqual(files.category_for("photo.JPG"), "Images")
        self.assertEqual(files.category_for("app.apk"), "Apps")
        self.assertEqual(files.category_for("weird.xyz"), "Other")

    def test_organize_dry_then_apply(self):
        (self.root / "a.jpg").write_bytes(b"1")
        (self.root / "b.pdf").write_bytes(b"2")
        moves = files.plan_organize(self.root)
        self.assertEqual(len(moves), 2)
        self.assertTrue((self.root / "a.jpg").exists())  # dry-run moved nothing
        files.apply_organize(moves)
        self.assertTrue((self.root / "Images" / "a.jpg").exists())
        self.assertTrue((self.root / "Documents" / "b.pdf").exists())

    def test_organize_name_clash(self):
        (self.root / "Images").mkdir()
        (self.root / "Images" / "a.jpg").write_bytes(b"old")
        (self.root / "a.jpg").write_bytes(b"new")
        moves = files.plan_organize(self.root)
        self.assertEqual(moves[0][1].name, "a (1).jpg")

    def test_duplicates(self):
        (self.root / "x.txt").write_text("same")
        sub = self.root / "sub"; sub.mkdir()
        (sub / "y.txt").write_text("same")
        (self.root / "z.txt").write_text("different!")
        groups = files.find_duplicates(self.root)
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]), 2)


class TestLinks(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(links.normalize("example.com"), "https://example.com")
        self.assertEqual(links.normalize("http://a.b"), "http://a.b")

    def test_check_many_skips_comments(self):
        # No network: invalid host must come back as down, not crash.
        results = links.check_many(["# comment", ""], timeout=1)
        self.assertEqual(results, [])


class TestData(unittest.TestCase):
    def test_csv_to_json_cleaned(self):
        text = "Name , Age\n Ali , 20 \nAli,20\n,\nSara,30\n"
        out = json.loads(data.convert(text, "json"))
        self.assertEqual(out, [{"name": "Ali", "age": 20}, {"name": "Sara", "age": 30}])

    def test_json_to_csv(self):
        out = data.convert('[{"a": 1, "b": "x"}]', "csv")
        self.assertIn("a,b", out)
        self.assertIn("1,x", out)

    def test_header_cleaning(self):
        self.assertEqual(data.clean_header("First Name!"), "first_name")

    def test_bad_json(self):
        with self.assertRaises(ValueError):
            data.json_to_rows("[1,2]")


if __name__ == "__main__":
    unittest.main()
