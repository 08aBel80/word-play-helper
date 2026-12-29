# Georgian word tools

Helps write cryptic clues and puzzles in Georgian. Each clue mechanism is one
**tool**: it takes some text and finds words or word groups in the word files.
It is a static site for GitHub Pages: plain JavaScript modules, no server, no
build step, no dependencies. The web page is the only interface to the tools.

## Commands

    node --test                              # all tests, under a second
    python3 scripts/serve.py                 # http://localhost:8000, updates data/files.json

## Layout

    index.html, src/style.css
    src/app.js             the page: tabs, results, settings (kept in localStorage)
    src/worker.js          runs searches in the background; the only file that fetches
    src/core.js            options, input checks, highlighting, sampling
    src/lexicon.js         turns word files into one sorted word list
    src/tools/*.js         one file per clue mechanism, listed in index.js
    data/*.txt             word files, one word per line, UTF-8; more get added
    data/files.json        list of the word files; must match the folder
    scripts/               Python helpers, kept out of git; may be missing
    tests/                 tiny word lists with answers you can check by eye

Tools use only `core.js`: they never touch the page or load files. `app.js` and
`worker.js` never name a specific tool. Use relative URLs, because the site lives
in a subfolder on GitHub Pages.

## Adding a tool

1. Create `src/tools/<name>.js`. `contains.js` is the simplest example with options;
   `hidden.js` shows one with too many answers to list.
2. `search()` returns `{ total, matches }`, with `total` as a BigInt. A match is
   `{ words, spans }`, and `marked()` does the [] highlighting, so don't build it by hand.
3. Add it to `src/tools/index.js`. The tab and options appear by themselves.
4. Add a test to `tests/tools.test.js` with a small word list.

## Rules

- `limit` caps the matches. If there can be millions, yield them lazily, and for a
  small limit return a varied random pick with `sampled: true`.
- Single-word results are sorted shortest first. Groups use `lexicon.lettersOnly()`,
  because hyphenated entries such as დღე-ღამეს don't join cleanly.
- Repeated letters count: დედა needs two დ.
- Georgian has no upper and lower case, so don't change the case of input.
- Entries of 1-2 letters are mostly fragments, so groups default to words of 3+ letters.
- Throw `InputError` with a plain sentence for bad input; it is shown to the user.
- `.github/modernize/` belongs to a VS Code extension. It is not part of this project.
