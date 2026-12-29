import { spansOf, take } from "../core.js";

/** Positions in `word` that supply `letters`, or null if any is missing. */
function findLetters(word, letters) {
  if (word.length < letters.length) return null;
  const left = [...letters];
  const used = [];
  for (let i = 0; i < word.length && left.length; i++) {
    const at = left.indexOf(word[i]);
    if (at >= 0) {
      left.splice(at, 1);
      used.push(i);
    }
  }
  return left.length ? null : used;
}

export default {
  name: "anagram",
  title: "Anagram",
  help: "Finds words that contain all the letters of your word, in any order.",
  example: "დედა",

  search(lexicon, text, limit) {
    const found = [];
    for (const word of lexicon.words) {
      const used = findLetters(word, text);
      if (used) found.push({ words: [word], spans: spansOf(used) });
    }
    return { total: BigInt(found.length), matches: take(found, limit) };
  },
};
