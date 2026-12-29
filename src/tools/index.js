// Every tool, in the order of the tabs. Add a new one here.
import anagram from "./anagram.js";
import contains from "./contains.js";
import hidden from "./hidden.js";

const defaults = {
  options: [],
  minLetters: 1,
  maxLetters: 100,
};

export const TOOLS = [anagram, contains, hidden].map(tool => ({ ...defaults, ...tool }));
