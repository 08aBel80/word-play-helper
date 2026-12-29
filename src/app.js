// The page. Tabs and options come from the tools, so a new tool needs no change here.
import { TOOLS } from "./tools/index.js";

const $ = id => document.getElementById(id);
const tabs = document.querySelector("[role=tablist]");
let tool;
let latest = 0; // goes up with every action, so late answers to older ones are ignored

// --- talking to the worker

const worker = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
const waiting = new Map();
let lastId = 0;

function ask(type, message) {
  return new Promise((resolve, reject) => {
    waiting.set(++lastId, { resolve, reject });
    worker.postMessage({ id: lastId, type, ...message });
  });
}
worker.onmessage = ({ data: { id, data, error } }) => {
  const { resolve, reject } = waiting.get(id);
  waiting.delete(id);
  if (error) reject(new Error(error));
  else resolve(data);
};
worker.onerror = () => {
  for (const { reject } of waiting.values()) reject(new Error("The search program couldn't start. Reload the page."));
  waiting.clear();
};

// --- the choice of word files, kept in this browser

const KEY = "excluded_files";

function getExcluded() {
  try {
    const names = JSON.parse(localStorage.getItem(KEY));
    return Array.isArray(names) ? names : [];
  } catch {
    return [];
  }
}

// --- shared bits of the page

function say(text, bad = false) {
  $("status").textContent = text;
  $("status").className = bad ? "bad" : "";
}
function clear() {
  latest++;
  $("list").replaceChildren();
  $("download").hidden = true;
  $("go").disabled = false;
  say("");
}
function make(tag, properties, ...children) {
  const element = Object.assign(document.createElement(tag), properties);
  element.append(...children);
  return element;
}
function show(tab, settings) {
  for (const t of tabs.children) t.setAttribute("aria-selected", t === tab);
  $("form").hidden = settings;
  $("files").hidden = !settings;
  clear();
}
const count = n => n.toLocaleString("en-US");

// --- searching

function control(option) {
  if (option.min === undefined)
    return make("label", {}, make("input", { type: "checkbox", name: option.name, value: "1" }), " " + option.label);
  const select = make("select", { name: option.name });
  if (option.default === null) select.add(new Option("any", ""));
  for (let n = option.min; n <= option.max; n++) select.add(new Option(n, n, n === option.default, n === option.default));
  return make("label", {}, option.label + ": ", select);
}
function openTool(t, tab) {
  tool = t;
  show(tab, false);
  $("help").textContent = t.help;
  $("text").placeholder = t.example;
  $("opts").replaceChildren(...t.options.map(control));
  $("text").focus();
}
function resultRow(line) {
  const parts = line.split(/(\[[^\]]*\])/);
  return make("li", {}, ...parts.map(p => (p.startsWith("[") ? make("mark", { textContent: p.slice(1, -1) }) : p)));
}
$("form").onsubmit = async event => {
  event.preventDefault();
  clear();
  const me = latest;
  const { text, ...options } = Object.fromEntries(new FormData($("form")));
  const query = { tool: tool.name, text, options, excluded: getExcluded() };
  say("Searching…");
  $("go").disabled = true;
  try {
    const result = await ask("search", query);
    if (me !== latest) return;
    const shown = result.lines.length;
    $("list").replaceChildren(...result.lines.map(resultRow));
    if (!shown) return say("Nothing found.");
    const more = result.total > shown ? `. Showing ${shown}${result.sampled ? " at random" : ""}.` : "";
    say(`${count(result.total)} found${more}`);
    $("download").textContent = result.total > result.saved ? `Download first ${count(result.saved)}` : "Download all";
    $("download").onclick = () => download(query);
    $("download").hidden = false;
  } catch (error) {
    if (me === latest) say(error.message, true);
  } finally {
    if (me === latest) $("go").disabled = false;
  }
};
async function download(query) {
  const me = latest;
  const label = $("download").textContent;
  $("download").textContent = "Preparing…";
  $("download").disabled = true;
  try {
    const url = URL.createObjectURL(await ask("download", query));
    const name = `${query.tool}-${query.text.replace(/\s+/g, "").slice(0, 40)}.txt`;
    make("a", { href: url, download: name }).click();
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  } catch (error) {
    if (me === latest) say(error.message, true);
  } finally {
    $("download").disabled = false;
    if (me === latest) $("download").textContent = label;
  }
}

// --- settings

function fileRow(file) {
  const box = make("input", { type: "checkbox", value: file.name, checked: file.included && !file.error, disabled: !!file.error });
  const info = make("span", { className: file.error ? "bad" : "count", textContent: file.error || `${count(file.words)} words` });
  return make("li", {}, make("label", {}, box, file.name, info));
}
async function showFiles(saved) {
  const me = ++latest;
  if (!saved) say("Loading…");
  try {
    const { files, total } = await ask("files", { excluded: getExcluded() });
    if (me !== latest) return;
    if (!saved) $("files").replaceChildren(...files.map(fileRow));
    say(`${saved ? "Saved. " : ""}Searches use ${count(total)} different words.`);
  } catch (error) {
    if (me === latest) say(error.message, true);
  }
}
function openSettings(tab) {
  show(tab, true);
  $("help").textContent = "Choose which word files the tools search. Your choice is kept in this browser.";
  $("files").replaceChildren();
  showFiles(false);
}
$("files").onchange = () => {
  // Files that can't be read stay on, so they work as soon as they are fixed.
  const off = [...$("files").querySelectorAll("input")].filter(box => !box.checked && !box.disabled);
  try {
    localStorage.setItem(KEY, JSON.stringify(off.map(box => box.value)));
  } catch {
    say("This browser doesn't allow saving settings.", true);
    return;
  }
  showFiles(true);
};

// --- start

function addTab(title, open) {
  const tab = make("button", { textContent: title, onclick: () => open(tab) });
  tab.setAttribute("role", "tab");
  tabs.append(tab);
  return tab;
}
for (const t of TOOLS) addTab(t.title, tab => openTool(t, tab));
addTab("Settings", openSettings).id = "settings-tab";
tabs.firstChild.click();
ask("files", { excluded: getExcluded() }).catch(() => {}); // load the words early; a search reports any problem
