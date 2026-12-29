"""Both directions of the prime trick: letters 2, 3, 5, 7, 11... of joined words."""
import random
from collections import defaultdict
from functools import lru_cache
from itertools import islice

from clues.core import Match, Option, Result, Tool, spans_of


def primes():
    found = []
    n = 2
    while True:
        if all(n % p for p in found if p * p <= n):
            found.append(n)
            yield n
        n += 1


def decode(text):
    result = []
    for p in primes():
        if p > len(text):
            return "".join(result)
        result.append(text[p - 1])


class Index:
    """Looks up words by length and by the letter at each position."""

    def __init__(self, words):
        self.by_len = defaultdict(set)
        self.by_letter = defaultdict(set)  # (length, position, letter) -> words
        for word in words:
            self.by_len[len(word)].add(word)
            for i, ch in enumerate(word):
                self.by_letter[len(word), i, ch].add(word)

    def fitting(self, start, length, required):
        """Words of this length that fit when placed at letter `start`."""
        sets = [
            self.by_letter.get((length, i, required[start + i]), set())
            for i in range(length)
            if start + i in required
        ]
        if not sets:
            return self.by_len[length]
        return set.intersection(*sorted(sets, key=len))


@lru_cache(maxsize=2)  # building takes a moment; the web page reuses it
def index_for(lexicon, min_len):
    return Index(lexicon.letters_only(min_len))


def solve(index, text):
    """Table of every way to spell `text` using the fewest words possible.

    table[pos] = (words still needed, number of ways, choices), where a choice
    is (words needed, ways, word length, fitting words). Built from the end.
    """
    gen = primes()
    required = {next(gen) - 1: ch for ch in text}
    shortest = max(required) + 1  # must reach the last needed prime...
    longest = next(gen) - 1       # ...but stop before the following one

    table = {pos: (0, 1, []) for pos in range(shortest, longest + 1)}
    for pos in range(shortest - 1, -1, -1):
        choices = []
        for length in index.by_len:
            rest = table.get(pos + length)
            if rest:
                fits = index.fitting(pos, length, required)
                if fits:
                    choices.append((rest[0] + 1, len(fits) * rest[1], length, sorted(fits)))
        if choices:
            fewest = min(c[0] for c in choices)
            choices = [c for c in choices if c[0] == fewest]
            table[pos] = (fewest, sum(c[1] for c in choices), choices)
    return table


def all_groups(table, pos=0):
    choices = table[pos][2]
    if not choices:
        yield ()
    for _, _, length, fits in choices:
        for word in fits:
            for rest in all_groups(table, pos + length):
                yield (word,) + rest


def random_groups(table, limit):
    seen = set()
    for _ in range(limit * 20):
        if len(seen) == limit:
            return
        pos, group = 0, ()
        while table[pos][2]:
            choices = table[pos][2]
            _, _, length, fits = random.choices(choices, [c[1] for c in choices])[0]
            group += (random.choice(fits),)
            pos += length
        if group not in seen:
            seen.add(group)
            yield group


class Prime(Tool):
    name = "prime"
    title = "Prime letters"
    help = "Finds words that, joined together, spell your text at letters 2, 3, 5, 7, 11…"
    example = "გამარჯობა"
    order = 10
    save_marked = False
    options = (Option("min_len", "Shortest word", 3, 1, 6),)

    def search(self, lexicon, text, limit=None, min_len=3):
        table = solve(index_for(lexicon, min_len), text)
        if 0 not in table:
            return Result(0, [])
        fewest, total, _ = table[0]
        sampled = limit is not None and limit < total
        groups = random_groups(table, limit) if sampled else islice(all_groups(table), limit)
        spans = spans_of(p - 1 for p in islice(primes(), len(text)))
        note = f"{fewest} word{'s' if fewest > 1 else ''} each"
        return Result(total, (Match(g, spans) for g in groups), note, sampled)


class Decode(Tool):
    name = "decode"
    title = "Decode primes"
    help = "Reads the hidden text from a group of words, using letters 2, 3, 5, 7, 11…"
    example = "აგარ მყავხარ აჯილდოებდა მარიხი"
    order = 90
    min_letters = 2
    max_letters = 5000
    saves = False

    def search(self, lexicon, text, limit=None):
        return Result(1, [Match((decode(text),))])
