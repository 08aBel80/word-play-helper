// The word files in data/, and the words of those that are switched on.

export class Lexicon {
  /** `words` has every entry once, shortest first, then alphabetical. */
  constructor(words) {
    const unique = new Set();
    for (const word of words) unique.add(word.trim());
    unique.delete("");
    this.words = [...unique].sort((a, b) => a.length - b.length || (a < b ? -1 : a > b ? 1 : 0));
  }

  /** Words without hyphens and the like. Use these when words get joined. */
  lettersOnly(minLen = 1) {
    return this.words.filter(w => w.length >= minLen && /^\p{L}+$/u.test(w));
  }
}

export class WordFiles {
  /** `read(name)` returns the bytes of a file in data/. */
  constructor(read) {
    this.read = read;
    this.loaded = new Map(); // name -> promise of { name, words, error }
    this.cached = { key: null, lexicon: null };
  }

  load(name) {
    if (!this.loaded.has(name)) {
      const file = this.read(name).then(bytes => {
        try {
          const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
          return { name, words: new Lexicon(text.split(/\r\n|\r|\n/)).words, error: "" };
        } catch {
          return { name, words: [], error: "Not UTF-8 text, so it can't be used. Save it again as UTF-8." };
        }
      });
      file.catch(() => this.loaded.delete(name)); // so that a lost connection can be retried
      this.loaded.set(name, file);
    }
    return this.loaded.get(name);
  }

  async list(names) {
    const files = await Promise.all(names.map(name => this.load(name)));
    return files.map(({ name, words, error }) => ({ name, words: words.length, error }));
  }

  /** All words of these files, without duplicates. */
  async lexicon(names) {
    const key = JSON.stringify(names);
    if (this.cached.key !== key) {
      const files = await Promise.all(names.map(name => this.load(name)));
      const lexicon = new Lexicon(files.flatMap(file => file.words));
      this.cached = { key, lexicon };
    }
    return this.cached.lexicon;
  }
}
