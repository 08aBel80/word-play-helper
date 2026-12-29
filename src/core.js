// What every tool shares: options, input checks, and matches with highlighting.
//
// A match is one answer: { words, spans }. `spans` are the highlighted parts, as
// sorted [start, end] pairs counted over the joined letters without spaces, so
// ["is", "now", "mandatory"] hiding "snowman" has the span [1, 8].

export const MAX_SAVED = 1_000_000; // a download stops here to spare the browser's memory

/** The user's input is wrong. The message is shown to them as it is. */
export class InputError extends Error {}

/** The words with highlighted letters in []: i[s now man]datory */
export function marked({ words, spans }) {
  const text = words.join(" ");
  const borders = [];
  let length = 0;
  for (const word of words) borders.push((length += word.length));
  // Each border before a letter adds one space in front of it.
  const place = letter => {
    let spaces = 0;
    while (spaces < borders.length && borders[spaces] <= letter) spaces++;
    return letter + spaces;
  };
  let result = "", done = 0;
  for (const [start, end] of spans) {
    const a = place(start), b = place(end - 1) + 1;
    result += `${text.slice(done, a)}[${text.slice(a, b)}]`;
    done = b;
  }
  return result + text.slice(done);
}

/** Merge letter positions into spans: [0, 1, 4] -> [[0, 2], [4, 5]] */
export function spansOf(positions) {
  const spans = [];
  for (const p of [...new Set(positions)].sort((a, b) => a - b)) {
    const last = spans.at(-1);
    if (last && last[1] === p) last[1]++;
    else spans.push([p, p + 1]);
  }
  return spans;
}

/** Up to `limit` items of a list or generator. */
export function* take(items, limit) {
  if (limit <= 0) return;
  let count = 0;
  for (const item of items) {
    yield item;
    if (++count >= limit) return;
  }
}

/** Up to `limit` different matches from `pick`, which makes one random match. */
export function* sample(pick, limit) {
  const seen = new Set();
  for (let tries = limit * 20; tries > 0 && seen.size < limit; tries--) {
    const match = pick();
    const key = JSON.stringify(match);
    if (!seen.has(key)) {
      seen.add(key);
      yield match;
    }
  }
}

export const randomItem = list => list[Math.floor(Math.random() * list.length)];

function parseOption(option, value) {
  if (option.min === undefined) return value === "1"; // a yes/no option
  if (value === undefined || value === "") return option.default;
  const number = Number(value);
  if (!Number.isInteger(number) || number < option.min || number > option.max)
    throw new InputError(`${option.label}: use a number from ${option.min} to ${option.max}.`);
  return number;
}

/** Check the input, then search. `limit` caps the matches; Infinity means all. */
export function runTool(tool, lexicon, text, limit = Infinity, rawOptions = {}) {
  text = text.replace(/\s+/g, "");
  if (!text) throw new InputError("Type something first.");
  if (text.length < tool.minLetters || text.length > tool.maxLetters)
    throw new InputError(`Use ${tool.minLetters} to ${tool.maxLetters} letters.`);
  if (!lexicon.words.length)
    throw new InputError("No words to search. Switch on a word file in Settings.");
  const options = {};
  for (const option of tool.options) options[option.name] = parseOption(option, rawOptions[option.name]);
  return tool.search(lexicon, text, limit, options);
}

/** One line of a downloaded file. */
export const fileLine = match => `${match.words.join(" ")} ${marked(match)}`;
