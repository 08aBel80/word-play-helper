import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import test from "node:test";
import { marked, spansOf } from "../src/core.js";
import { Lexicon, WordFiles } from "../src/lexicon.js";
import { TOOLS } from "../src/tools/index.js";

test("highlighting", () => {
  assert.equal(marked({ words: ["back"], spans: [[0, 3]] }), "[bac]k");
  assert.equal(marked({ words: ["is", "now", "mandatory"], spans: [[1, 8]] }), "i[s now man]datory");
  assert.equal(marked({ words: ["snow", "man"], spans: [[0, 4]] }), "[snow] man");
  assert.equal(marked({ words: ["ab", "cd"], spans: [[0, 1], [2, 3]] }), "[a]b [c]d");
  assert.deepEqual(spansOf([4, 0, 1]), [[0, 2], [4, 5]]);
});

test("every tool is complete", () => {
  for (const tool of TOOLS) {
    assert.ok(tool.name && tool.title && tool.help && tool.example && tool.search, tool.name);
    assert.ok(!tool.options.some(o => o.name === "text"), "the page uses the name text");
  }
  assert.equal(new Set(TOOLS.map(t => t.name)).size, TOOLS.length);
});

test("word order", () => {
  const lexicon = new Lexicon(["bb", " a", "", "ccc", "bb", "a-b", "ab"]);
  assert.deepEqual(lexicon.words, ["a", "ab", "bb", "a-b", "ccc"]);
  assert.deepEqual(lexicon.lettersOnly(2), ["ab", "bb", "ccc"]);
});

test("word files are combined, and a bad one does no harm", async () => {
  const contents = { "a.txt": "bb\na\n\nbb\n", "b.txt": "\ufeffccc\r\na\r\n", "bad.txt": new Uint8Array([0xc0, 0xff]) };
  const files = new WordFiles(async n => (typeof contents[n] === "string" ? new TextEncoder().encode(contents[n]) : contents[n]));
  assert.deepEqual((await files.lexicon(["a.txt", "b.txt", "bad.txt"])).words, ["a", "bb", "ccc"]);
  assert.deepEqual((await files.lexicon(["b.txt"])).words, ["a", "ccc"]);
  assert.deepEqual((await files.lexicon([])).words, []);
  const list = await files.list(["a.txt", "bad.txt"]);
  assert.equal(list[0].words, 2);
  assert.match(list[1].error, /UTF-8/);
});

test("data/files.json is up to date (python3 scripts/serve.py --list-only)", () => {
  const data = new URL("../data/", import.meta.url);
  const names = readdirSync(data).filter(n => n.endsWith(".txt") && !n.startsWith("."));
  assert.deepEqual(JSON.parse(readFileSync(new URL("files.json", data), "utf8")).sort(), names.sort());
});
