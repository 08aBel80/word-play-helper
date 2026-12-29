# Georgian clue tools

Helps the user write cryptic clues and puzzles in Georgian. Each clue mechanism is
one **tool**: it takes some text and finds words or word groups in the word list.
The web page is the only interface; the user does not want a command line one.
Python 3.9, standard library only, no build step.

## Commands (run from this folder)

    python3 -m unittest                      # all tests, about a second
    python3 -m clues                         # web page on http://localhost:8000

This machine uses a company proxy: test the web page with `curl --noproxy '*'`.

## Layout

    clues/core.py          Tool, Option, Result, Match (highlighting), InputError
    clues/lexicon.py       word files: reading them, and which are switched on
    clues/tools/*.py       one file per clue mechanism, found automatically
    clues/web/             server and page, generated from the tools
    data/*.txt             word files, one word per line, UTF-8; the user adds more
    settings.json          files switched off on the Settings page (made when first changed)
    scripts/               one-off helpers for the word files, run by hand
    tests/                 tiny word lists with answers you can check by eye

Dependencies go one way: `web` -> `tools` -> `core`. Tools never print,
read files, or know about the web page. `web` never names a specific tool.

## Adding a tool

1. Create `clues/tools/<name>.py` with a `Tool` subclass. `contains.py` is the
   simplest example with options; `hidden.py` shows one with too many answers to list.
2. Implement `search()`. Return `Match(words, spans)`, where spans are positions in
   the joined letters. `Match.marked` does the [] highlighting, so don't build it by hand.
3. Add a test to `tests/test_tools.py` with a small word list.

The web tab appears by itself. Restart the server to see it.

## Rules

- `limit=None` means every answer. If there can be millions, yield them lazily, and
  for a small `limit` return a varied random pick with `sampled=True`.
- Single-word results are sorted shortest first. Groups use `lexicon.letters_only()`,
  because hyphenated entries such as დღე-ღამეს don't join cleanly.
- Repeated letters count: დედა needs two დ.
- Georgian has no upper and lower case, so don't change the case of input.
- Entries of 1-2 letters are mostly fragments, so groups default to words of 3+ letters.
- Raise `InputError` with a plain sentence for bad input; it is shown to the user.
- `.github/modernize/` belongs to a VS Code extension. It is not part of this project.
