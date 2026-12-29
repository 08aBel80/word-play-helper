import { randomItem, sample, take } from "../core.js";

/**
 * Every way to cut `text` over 2 or more words, fewest words first.
 *
 * A pattern is { first, choices }: `first` is how many letters the first word
 * supplies, and `choices` lists the candidates for each word. The first word ends
 * with the first piece, the last word starts with the last piece, and the words
 * between them are used whole.
 */
function findPatterns(words, text, minLen, count) {
  const known = new Set(words);
  const ending = [], starting = [];
  for (let i = 1; i < text.length; i++) {
    ending[i] = words.filter(w => w.endsWith(text.slice(0, i)));
    starting[i] = words.filter(w => w.startsWith(text.slice(i)));
  }
  const patterns = [];

  function extend(first, pos, middle) {
    if (starting[pos].length && (count === null || count === middle.length + 2))
      patterns.push({ first, choices: [ending[first], ...middle.map(w => [w]), starting[pos]] });
    for (let end = pos + minLen; end < text.length; end++) {
      const piece = text.slice(pos, end);
      if (known.has(piece)) extend(first, end, [...middle, piece]);
    }
  }
  for (let first = 1; first < text.length; first++) if (ending[first].length) extend(first, first, []);
  return patterns.sort((a, b) => a.choices.length - b.choices.length);
}

function* combine(choices, i = 0) {
  if (i === choices.length) yield [];
  else for (const word of choices[i]) for (const rest of combine(choices, i + 1)) yield [word, ...rest];
}

function toMatch(words, first, length) {
  const start = words[0].length - first;
  return { words, spans: [[start, start + length]] };
}

function* allMatches(patterns, length) {
  for (const { first, choices } of patterns)
    for (const words of combine(choices)) yield toMatch(words, first, length);
}

export default {
  name: "hidden",
  title: "Hidden word",
  help: "Finds words that hide your word across their borders when joined, like i[s now man]datory for snowman.",
  example: "საქართველო",
  minLetters: 2,
  maxLetters: 30,
  options: [
    { name: "words", label: "Words in a group", default: null, min: 2, max: 10 },
    { name: "minLen", label: "Shortest word", default: 3, min: 2, max: 6 }, // 1 would allow too many cuts
  ],

  search(lexicon, text, limit, { words, minLen }) {
    const patterns = findPatterns(lexicon.lettersOnly(minLen), text, minLen, words);
    let total = 0n;
    for (const { choices } of patterns) total += choices.reduce((n, c) => n * BigInt(c.length), 1n);
    if (limit >= total) return { total, matches: allMatches(patterns, text.length) };
    if (limit > 10_000) return { total, matches: take(allMatches(patterns, text.length), limit) };
    // Picking the pattern first mixes all the ways to cut the text.
    const pick = () => {
      const { first, choices } = randomItem(patterns);
      return toMatch(choices.map(randomItem), first, text.length);
    };
    return { total, matches: sample(pick, limit), sampled: true };
  },
};
