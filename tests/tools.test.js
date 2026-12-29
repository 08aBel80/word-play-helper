// Each tool against a tiny word list, so the expected answers can be read by eye.
import assert from "node:assert/strict";
import test from "node:test";
import { InputError, marked, runTool } from "../src/core.js";
import { Lexicon } from "../src/lexicon.js";
import { TOOLS } from "../src/tools/index.js";

const run = (name, words, text, options, limit) =>
  runTool(TOOLS.find(t => t.name === name), new Lexicon(words), text, limit, options);
const find = (...args) => Array.from(run(...args).matches, marked);

/** Every group of `n` items. */
const groups = (items, n) => (n ? groups(items, n - 1).flatMap(g => items.map(i => [...g, i])) : [[]]);

test("anagram", () => {
  assert.deepEqual(find("anagram", ["back", "cab", "ab", "abdc"], "abc"), ["[cab]", "[ab]d[c]", "[bac]k"]);
  assert.deepEqual(find("anagram", ["aba", "ab"], "aa"), ["[a]b[a]"]);
});

test("contains", () => {
  const words = ["man", "mandate", "snowman", "humans", "men"];
  assert.deepEqual(find("contains", words, "man"), ["[man]", "hu[man]s", "[man]date", "snow[man]"]);
  assert.deepEqual(find("contains", words, "man", { start: "1" }), ["[man]", "[man]date"]);
  assert.deepEqual(find("contains", words, "man", { end: "1" }), ["[man]", "snow[man]"]);
  assert.deepEqual(find("contains", words, "man", { start: "1", end: "1" }), ["[man]"]);
  assert.deepEqual(find("contains", ["xaaa"], "aa"), ["x[aaa]"]);
});

test("hidden", () => {
  const words = ["is", "now", "mandatory", "snow", "snowman"];
  assert.deepEqual(find("hidden", words, "snowman", { minLen: "2" }), ["[snow man]datory", "i[s now man]datory"]);
  assert.deepEqual(find("hidden", words, "snowman", { minLen: "2", words: "3" }), ["i[s now man]datory"]);
});

test("a limit gives different, valid answers", () => {
  const words = groups(["a", "b"], 3).map(g => g.join(""));
  const all = new Set(find("hidden", words, "abab"));
  const some = new Set(find("hidden", words, "abab", {}, 3));
  assert.equal(some.size, 3);
  for (const line of some) assert.ok(all.has(line));
});

test("bad input", () => {
  for (const [name, words, text, options] of [
    ["anagram", ["abc"], "  "],
    ["hidden", ["abc"], "a"],
    ["hidden", ["abc"], "a".repeat(31)],
    ["hidden", ["abc"], "abc", { minLen: "1" }],
    ["contains", [], "a"],
  ])
    assert.throws(() => run(name, words, text, options), InputError);
});
