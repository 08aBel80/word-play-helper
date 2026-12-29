from collections import Counter

from clues.core import Match, Result, Tool, spans_of


def find_letters(word, letters):
    """Positions in `word` that supply `letters`, or None if any is missing."""
    left = Counter(letters)
    used = []
    for i, ch in enumerate(word):
        if left[ch] > 0:
            left[ch] -= 1
            used.append(i)
    return used if len(used) == len(letters) else None


class Anagram(Tool):
    name = "anagram"
    title = "Anagram"
    help = "Finds words that contain all the letters of your word, in any order."
    example = "დედა"
    order = 20

    def search(self, lexicon, text, limit=None):
        found = []
        for word in lexicon.words:
            used = find_letters(word, text)
            if used:
                found.append(Match((word,), spans_of(used)))
        return Result(len(found), found[:limit])
