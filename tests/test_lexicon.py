import tempfile
import unittest
from pathlib import Path

from clues.lexicon import WordFiles


class WordFilesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        (self.folder / "a.txt").write_text("bb\na\n\nbb\n", encoding="utf-8")
        (self.folder / "b.txt").write_text("\ufeffccc\r\na\r\n", encoding="utf-8")
        self.files = WordFiles(self.folder, self.folder / "settings.json")

    def test_uses_every_file_by_default(self):
        self.assertEqual(self.files.lexicon().words, ["a", "bb", "ccc"])
        self.assertEqual([f["words"] for f in self.files.list()], [2, 2])

    def test_choice_is_kept(self):
        self.files.include_only(["b.txt"])
        again = WordFiles(self.folder, self.folder / "settings.json")
        self.assertEqual(again.lexicon().words, ["a", "ccc"])
        self.assertEqual([f["included"] for f in again.list()], [False, True])
        again.include_only([])
        self.assertEqual(again.lexicon().words, [])

    def test_notices_new_and_changed_files(self):
        self.files.include_only(["b.txt"])
        (self.folder / "c.txt").write_text("new", encoding="utf-8")
        self.assertEqual(self.files.lexicon().words, ["a", "ccc", "new"])
        (self.folder / "c.txt").write_text("newer", encoding="utf-8")
        self.assertEqual(self.files.lexicon().words, ["a", "ccc", "newer"])

    def test_bad_files_do_no_harm(self):
        (self.folder / "bad.txt").write_bytes(b"\xc0\xc1\xff")
        (self.folder / "settings.json").write_text("{oops", encoding="utf-8")
        self.assertEqual(self.files.lexicon().words, ["a", "bb", "ccc"])
        self.assertIn("UTF-8", self.files.list()[-1]["error"])
