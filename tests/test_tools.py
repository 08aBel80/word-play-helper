"""Each tool against a tiny word list, so expected answers can be read by eye."""
import unittest
from itertools import product

from clues.core import InputError
from clues.lexicon import Lexicon
from clues.tools import TOOLS
from clues.tools.prime import decode


def marked(tool, entries, text, limit=None, **options):
    return [m.marked for m in TOOLS[tool].run(Lexicon(entries), text, limit, options).matches]


class ToolsTest(unittest.TestCase):
    def test_anagram(self):
        self.assertEqual(marked("anagram", ["back", "cab", "ab", "abdc"], "abc"), ["[cab]", "[ab]d[c]", "[bac]k"])
        self.assertEqual(marked("anagram", ["aba", "ab"], "aa"), ["[a]b[a]"])

    def test_contains(self):
        words = ["man", "mandate", "snowman", "humans", "men"]
        self.assertEqual(marked("contains", words, "man"), ["[man]", "hu[man]s", "[man]date", "snow[man]"])
        self.assertEqual(marked("contains", words, "man", start="1"), ["[man]", "[man]date"])
        self.assertEqual(marked("contains", words, "man", end="1"), ["[man]", "snow[man]"])
        self.assertEqual(marked("contains", words, "man", start="1", end="1"), ["[man]"])

    def test_hidden(self):
        words = ["is", "now", "mandatory", "snow", "snowman"]
        self.assertEqual(marked("hidden", words, "snowman", min_len=2), ["[snow man]datory", "i[s now man]datory"])
        self.assertEqual(marked("hidden", words, "snowman", min_len=2, words=3), ["i[s now man]datory"])

    def test_prime_matches_brute_force(self):
        words = ["".join(p) for n in (1, 2, 3) for p in product("ab", repeat=n)]
        for text in ("a", "ab", "aba", "abba"):
            groups = [g for n in range(1, 5) for g in product(words, repeat=n) if decode("".join(g)) == text]
            fewest = min(map(len, groups))
            expected = sorted(g for g in groups if len(g) == fewest)
            result = TOOLS["prime"].run(Lexicon(words), text, None, {"min_len": 1})
            self.assertEqual(sorted(m.words for m in result.matches), expected)
            self.assertEqual(result.total, len(expected))

    def test_decode(self):
        self.assertEqual(marked("decode", [], "აგარ მყავხარ აჯილდოებდა მარიხი"), ["გამარჯობა"])

    def test_limit_gives_different_valid_answers(self):
        words = ["".join(p) for p in product("ab", repeat=3)]
        for tool in ("prime", "hidden"):
            full = set(marked(tool, words, "abab"))
            some = marked(tool, words, "abab", 3)
            self.assertEqual(len(set(some)), 3)
            self.assertLess(set(some), full)

    def test_bad_input(self):
        for tool, text in (("prime", "  "), ("hidden", "a"), ("hidden", "a" * 31)):
            with self.assertRaises(InputError):
                marked(tool, ["abc"], text)
