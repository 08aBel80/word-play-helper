import { spansOf, take } from "../core.js";

/** Where `text` begins inside `word`, given the start/end conditions. */
function findPlaces(word, text, start, end) {
  if ((start && !word.startsWith(text)) || (end && !word.endsWith(text))) return [];
  if (start || end) return [...(start ? [0] : []), ...(end ? [word.length - text.length] : [])];
  const places = [];
  for (let i = word.indexOf(text); i >= 0; i = word.indexOf(text, i + 1)) places.push(i);
  return places;
}

export default {
  name: "contains",
  title: "Contains",
  help: "Finds words that contain your word as it is written.",
  example: "დედა",
  options: [
    { name: "start", label: "Starts with it" },
    { name: "end", label: "Ends with it" },
  ],

  search(lexicon, text, limit, { start, end }) {
    const found = [];
    for (const word of lexicon.words) {
      const places = findPlaces(word, text, start, end);
      if (places.length) {
        const letters = places.flatMap(p => [...text].map((_, i) => p + i));
        found.push({ words: [word], spans: spansOf(letters) });
      }
    }
    return { total: BigInt(found.length), matches: take(found, limit) };
  },
};
