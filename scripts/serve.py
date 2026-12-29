#!/usr/bin/env python3
"""Try the site on this computer: python3 scripts/serve.py [port]

Also updates data/files.json, the list of word files. A website can't look
inside a folder, so run this (or add --list-only) after adding a file to data/.
"""
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def update_list():
    names = sorted(p.name for p in (ROOT / "data").glob("*.txt") if not p.name.startswith("."))
    text = json.dumps(names, ensure_ascii=False, indent=2) + "\n"
    (ROOT / "data" / "files.json").write_text(text, encoding="utf-8")
    print(f"Word files: {', '.join(names)}")


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    update_list()
    args = sys.argv[1:]
    if "--list-only" not in args:
        port = int(args[0]) if args else 8000
        server = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))
        print(f"Open http://localhost:{port}  (Ctrl+C to stop)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print()
