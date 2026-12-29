"""The word files in data/. The only place that reads them, or the choice of which to use."""
import json
import os
from pathlib import Path
from threading import Lock

ROOT = Path(__file__).resolve().parent.parent


class Lexicon:
    """`words` has every entry, shortest first, then alphabetical."""

    def __init__(self, words):
        self.words = sorted({w.strip() for w in words} - {""}, key=lambda w: (len(w), w))

    def letters_only(self, min_len=1):
        """Words without hyphens and the like. Use these when words get joined."""
        return [w for w in self.words if len(w) >= min_len and w.isalpha()]


class WordFiles:
    """The .txt files in a folder, and which of them are switched on.

    Only the switched-off names are stored, so a newly added file is used
    straight away. Added, changed and removed files are noticed by themselves.
    """

    def __init__(self, folder=ROOT / "data", settings=ROOT / "settings.json"):
        self.folder = Path(folder)
        self.settings = Path(settings)
        self._lock = Lock()
        self._read = {}  # path -> (stamp, words, error)
        self._lexicon = (None, None)

    def _excluded(self):
        try:
            return set(json.loads(self.settings.read_text(encoding="utf-8"))["excluded_files"])
        except (OSError, ValueError, KeyError, TypeError):
            return set()

    def _load(self, path):
        """(stamp, words, error) of one file, read again only if it changed."""
        try:
            info = path.stat()
            stamp = (path.name, info.st_mtime_ns, info.st_size)
            if self._read.get(path, (None,))[0] != stamp:
                try:
                    lines = path.read_text(encoding="utf-8-sig").splitlines()
                    self._read[path] = (stamp, {w.strip() for w in lines} - {""}, "")
                except UnicodeDecodeError:
                    self._read[path] = (stamp, set(), "Not UTF-8 text, so it can't be used. Save it again as UTF-8.")
            return self._read[path]
        except OSError as e:
            return (path.name,), set(), f"Can't be read: {e.strerror}"

    def _files(self):
        paths = sorted(p for p in self.folder.glob("*.txt") if not p.name.startswith("."))
        return [(p.name, *self._load(p)) for p in paths]

    def list(self):
        with self._lock:
            excluded = self._excluded()
            return [
                {"name": name, "words": len(words), "included": name not in excluded, "error": error}
                for name, _, words, error in self._files()
            ]

    def include_only(self, names):
        """Switch on exactly these files."""
        with self._lock:
            excluded = [name for name, *_ in self._files() if name not in names]
            temp = self.settings.with_suffix(".tmp")
            temp.write_text(json.dumps({"excluded_files": excluded}, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(temp, self.settings)

    def lexicon(self):
        """All words of the switched-on files, without duplicates."""
        with self._lock:
            excluded = self._excluded()
            files = [f for f in self._files() if f[0] not in excluded]
            stamps = [stamp for _, stamp, _, _ in files]
            if self._lexicon[0] != stamps:
                self._lexicon = (stamps, Lexicon(set().union(*(words for _, _, words, _ in files))))
            return self._lexicon[1]
