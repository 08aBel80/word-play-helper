from clues.core import Match, Option, Result, Tool, spans_of


def find_places(word, text, start, end):
    """Where `text` begins inside `word`, given the start/end conditions."""
    if (start and not word.startswith(text)) or (end and not word.endswith(text)):
        return []
    if start or end:
        return ([0] if start else []) + ([len(word) - len(text)] if end else [])
    return [i for i in range(len(word)) if word.startswith(text, i)]


class Contains(Tool):
    name = "contains"
    title = "Contains"
    help = "Finds words that contain your word as it is written."
    example = "დედა"
    order = 30
    options = (
        Option("start", "Starts with it"),
        Option("end", "Ends with it"),
    )

    def search(self, lexicon, text, limit=None, start=False, end=False):
        found = []
        for word in lexicon.words:
            places = find_places(word, text, start, end)
            if places:
                letters = {i for p in places for i in range(p, p + len(text))}
                found.append(Match((word,), spans_of(letters)))
        return Result(len(found), found[:limit])
