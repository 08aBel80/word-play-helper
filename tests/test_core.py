import unittest

from clues.core import InputError, Match, Option, spans_of
from clues.tools import TOOLS


class CoreTest(unittest.TestCase):
    def test_marked(self):
        self.assertEqual(Match(("back",), ((0, 3),)).marked, "[bac]k")
        self.assertEqual(Match(("is", "now", "mandatory"), ((1, 8),)).marked, "i[s now man]datory")
        self.assertEqual(Match(("snow", "man"), ((0, 4),)).marked, "[snow] man")
        self.assertEqual(Match(("ab", "cd"), ((0, 1), (2, 3))).marked, "[a]b [c]d")
        self.assertEqual(Match(("ab",)).marked, "ab")

    def test_spans(self):
        self.assertEqual(spans_of({4, 0, 1}), ((0, 2), (4, 5)))

    def test_option(self):
        option = Option("n", "N", 3, 2, 5)
        self.assertEqual(option.parse(None), 3)
        self.assertEqual(option.parse("5"), 5)
        for bad in ("1", "6", "x"):
            with self.assertRaises(InputError):
                option.parse(bad)

    def test_every_tool_is_complete(self):
        for tool in TOOLS.values():
            with self.subTest(tool.name):
                self.assertTrue(tool.name and tool.title and tool.help and tool.example)
                names = [o.name for o in tool.options]
                self.assertFalse({"tool", "text"} & set(names), "taken by the web page")
                self.assertEqual(len(names), len(set(names)))
