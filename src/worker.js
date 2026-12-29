// Runs the searches away from the page, so that it never freezes.
// Each message { id, type, ... } gets one reply { id, data } or { id, error }.
import { fileLine, InputError, marked, MAX_SAVED, runTool } from "./core.js";
import { WordFiles } from "./lexicon.js";
import { TOOLS } from "./tools/index.js";

const SHOW = 500; // answers shown on the page; the download has the rest
const DATA = new URL("../data/", import.meta.url);

async function read(name) {
  let response;
  try {
    response = await fetch(new URL(encodeURIComponent(name), DATA), { cache: "no-cache" });
  } catch {
    throw new InputError(`Couldn't load ${name}. Check your connection and try again.`);
  }
  if (!response.ok) throw new InputError(`Couldn't load ${name} (error ${response.status}).`);
  return response.arrayBuffer();
}

const files = new WordFiles(read);
let names; // the word files that exist, from data/files.json

async function included(excluded) {
  names ??= JSON.parse(new TextDecoder().decode(await read("files.json")));
  return names.filter(name => !excluded.includes(name));
}

async function run({ tool: name, text, options, excluded }, limit) {
  const tool = TOOLS.find(t => t.name === name);
  const lexicon = await files.lexicon(await included(excluded));
  return runTool(tool, lexicon, text, limit, options);
}

const handlers = {
  async files({ excluded }) {
    const used = await included(excluded);
    const list = await files.list(names);
    return {
      files: list.map(file => ({ ...file, included: used.includes(file.name) })),
      total: (await files.lexicon(used)).words.length,
    };
  },

  async search(message) {
    const result = await run(message, SHOW);
    const lines = Array.from(result.matches, marked);
    return {
      lines,
      total: result.total,
      sampled: !!result.sampled,
      saved: result.total > MAX_SAVED ? MAX_SAVED : Number(result.total),
    };
  },

  async download(message) {
    const result = await run(message, MAX_SAVED);
    const parts = [];
    let chunk = [];
    for (const match of result.matches) {
      chunk.push(fileLine(match) + "\n");
      if (chunk.length === 20_000) {
        parts.push(new Blob([chunk.join("")]));
        chunk = [];
      }
    }
    parts.push(chunk.join(""));
    return new Blob(parts, { type: "text/plain;charset=utf-8" });
  },
};

onmessage = async ({ data: message }) => {
  try {
    postMessage({ id: message.id, data: await handlers[message.type](message) });
  } catch (error) {
    if (!(error instanceof InputError)) console.error(error);
    postMessage({ id: message.id, error: error instanceof InputError ? error.message : `Something went wrong: ${error.message}` });
  }
};
