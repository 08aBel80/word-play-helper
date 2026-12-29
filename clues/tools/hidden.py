import random
from itertools import islice, product
from math import prod

from clues.core import Match, Option, Result, Tool


def find_patterns(words, text, min_len, count=None):
    """Every way to cut `text` over 2+ words, fewest words first.

    A pattern is (first, choices). `first` is how many letters the first word
    supplies, and `choices` lists the candidates for each word. The first word
    ends with the first piece, the last word starts with the last piece, and
    the words between them are used whole.
    """
    known = set(words)
    n = len(text)
    ending = {i: [w for w in words if w.endswith(text[:i])] for i in range(1, n)}
    starting = {i: [w for w in words if w.startswith(text[i:])] for i in range(1, n)}
    patterns = []

    def extend(first, pos, middle):
        if starting[pos] and count in (None, len(middle) + 2):
            patterns.append((first, [ending[first]] + [[w] for w in middle] + [starting[pos]]))
        for end in range(pos + min_len, n):
            if text[pos:end] in known:
                extend(first, end, middle + [text[pos:end]])

    for first in range(1, n):
        if ending[first]:
            extend(first, first, [])
    return sorted(patterns, key=lambda p: len(p[1]))


def to_match(words, first, length):
    start = len(words[0]) - first
    return Match(words, ((start, start + length),))


def all_matches(patterns, length):
    for first, choices in patterns:
        for words in product(*choices):
            yield to_match(words, first, length)


def random_matches(patterns, length, limit):
    """Up to `limit` different matches, mixing all the ways to cut the text."""
    seen = set()
    for _ in range(limit * 20):
        if len(seen) == limit:
            return
        first, choices = random.choice(patterns)
        match = to_match(tuple(random.choice(c) for c in choices), first, length)
        if match not in seen:
            seen.add(match)
            yield match


class Hidden(Tool):
    name = "hidden"
    title = "Hidden word"
    help = "Finds words that hide your word across their borders when joined, like i[s now man]datory for snowman."
    example = "საქართველო"
    order = 40
    min_letters = 2
    max_letters = 30
    options = (
        Option("words", "Words in a group", None, 2, 10),
        Option("min_len", "Shortest word", 3, 2, 6),  # 1 would allow too many cuts
    )

    def search(self, lexicon, text, limit=None, words=None, min_len=3):
        patterns = find_patterns(lexicon.letters_only(min_len), text, min_len, words)
        total = sum(prod(map(len, choices)) for _, choices in patterns)
        if limit is not None and limit < total:
            return Result(total, random_matches(patterns, len(text), limit), sampled=True)
        return Result(total, islice(all_matches(patterns, len(text)), limit))
