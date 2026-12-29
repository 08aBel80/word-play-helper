"""What every tool shares: Tool, Option, Result and Match."""
from bisect import bisect_right
from dataclasses import dataclass
from itertools import accumulate
from typing import Iterable, NamedTuple, Optional, Tuple

MAX_SAVED = 5_000_000  # a download stops here so it can't fill the disk


class InputError(ValueError):
    """The user's input is wrong. The message is shown to them as it is."""


class Match(NamedTuple):
    """One answer: its words, and the highlighted parts of their joined letters.

    `spans` are sorted (start, end) pairs counted over the letters without
    spaces, so ("is", "now", "mandatory") hiding "snowman" has the span (1, 8).
    """
    words: Tuple[str, ...]
    spans: Tuple[Tuple[int, int], ...] = ()

    @property
    def plain(self):
        return " ".join(self.words)

    @property
    def marked(self):
        """The words with highlighted letters in []: i[s now man]datory"""
        plain = self.plain
        borders = list(accumulate(map(len, self.words)))
        parts, done = [], 0
        for start, end in self.spans:
            # Each border before a letter adds one space in front of it.
            a = start + bisect_right(borders, start)
            b = end + bisect_right(borders, end - 1)
            parts += [plain[done:a], "[", plain[a:b], "]"]
            done = b
        return "".join(parts) + plain[done:]


def spans_of(positions):
    """Merge letter positions into spans: {0, 1, 4} -> ((0, 2), (4, 5))"""
    spans = []
    for p in sorted(positions):
        if spans and spans[-1][1] == p:
            spans[-1][1] = p + 1
        else:
            spans.append([p, p + 1])
    return tuple(map(tuple, spans))


@dataclass
class Result:
    total: int                 # how many answers exist
    matches: Iterable[Match]   # may be lazy, and may hold fewer than `total`
    note: str = ""             # short extra for the summary, e.g. "4 words each"
    sampled: bool = False      # True if `matches` is a random pick


@dataclass(frozen=True)
class Option:
    """A setting of a tool. Whole number if it has min and max, else yes/no."""
    name: str
    label: str
    default: Optional[int] = None  # for numbers, None means "any"
    min: Optional[int] = None
    max: Optional[int] = None

    @property
    def is_number(self):
        return self.min is not None

    def parse(self, value):
        """Turn text from the web page into a checked value."""
        if not self.is_number:
            return value in (True, "1")
        if value in (None, ""):
            return self.default
        try:
            number = int(value)
        except ValueError:
            number = None
        if number is None or not self.min <= number <= self.max:
            raise InputError(f"{self.label}: use a number from {self.min} to {self.max}.")
        return number


class Tool:
    """Base class. To add a tool, subclass this in a new file in clues/tools/."""
    name = ""        # used in URLs and file names
    title = ""       # tab name on the web page
    help = ""        # one sentence
    example = ""     # sample input
    options = ()
    min_letters = 1
    max_letters = 100
    order = 100          # position among the tabs, low first
    saves = True         # False: the answer is short, so offer no download
    save_marked = True   # False: downloads get only the plain words

    def search(self, lexicon, text, limit=None, **options):
        """Return a Result. `limit` caps the matches; None means all of them."""
        raise NotImplementedError

    def run(self, lexicon, text, limit=None, raw_options=None):
        """Check the input, then search. The web page calls this."""
        raw_options = raw_options or {}
        text = "".join(text.split())
        if not text:
            raise InputError("Type something first.")
        if not self.min_letters <= len(text) <= self.max_letters:
            raise InputError(f"Use {self.min_letters} to {self.max_letters} letters.")
        options = {o.name: o.parse(raw_options.get(o.name)) for o in self.options}
        return self.search(lexicon, text, limit, **options)

    def lines(self, result):
        """The lines of a downloaded file."""
        for match in result.matches:
            yield f"{match.plain} {match.marked}" if self.save_marked else match.plain
