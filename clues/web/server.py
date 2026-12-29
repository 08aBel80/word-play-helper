"""Web page. Only reachable from this computer. Built from the tools."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import islice
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

from clues.core import MAX_SAVED, InputError
from clues.lexicon import WordFiles
from clues.tools import TOOLS

PAGE = Path(__file__).resolve().parent / "index.html"
SHOW = 500  # answers shown on the page; the download has the rest


FILES = WordFiles()


def describe_files():
    return {"files": FILES.list(), "total": len(FILES.lexicon().words)}


def describe_tools():
    return [
        {
            "name": t.name, "title": t.title, "help": t.help, "example": t.example, "saves": t.saves,
            "options": [
                {"name": o.name, "label": o.label, "number": o.is_number, "default": o.default, "min": o.min, "max": o.max}
                for o in t.options
            ],
        }
        for t in TOOLS.values()
    ]


def run_tool(query, limit):
    tool = TOOLS.get(query.get("tool"))
    if not tool:
        raise InputError("Unknown tool.")
    lexicon = FILES.lexicon()
    if tool.saves and not lexicon.words:  # tools that save nothing don't search the words
        raise InputError("No words to search. Switch on a word file in Settings.")
    return tool, tool.run(lexicon, query.get("text", ""), limit, query)


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def reply_json(self, data, status=200):
        self.reply(status, "application/json; charset=utf-8", json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        url = urlsplit(self.path)
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        try:
            if url.path == "/":
                self.reply(200, "text/html; charset=utf-8", PAGE.read_bytes())
            elif url.path == "/api/tools":
                self.reply_json(describe_tools())
            elif url.path == "/api/files":
                self.reply_json(describe_files())
            elif url.path == "/api/search":
                self.search(query)
            elif url.path == "/download":
                self.download(query)
            else:
                self.reply_json({"error": "Not found."}, 404)
        except InputError as e:
            self.reply_json({"error": str(e)}, 400)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the browser went away, e.g. a cancelled download

    def do_POST(self):
        # Asking for JSON also stops other websites from changing the settings.
        if self.path != "/api/files" or self.headers.get("Content-Type") != "application/json":
            self.reply_json({"error": "Not found."}, 404)
            return
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            names = data["included"]
            if not isinstance(names, list):
                raise TypeError
        except (ValueError, KeyError, TypeError):
            self.reply_json({"error": "Bad request."}, 400)
            return
        try:
            FILES.include_only(names)
        except OSError as e:
            self.reply_json({"error": f"Couldn't save the settings: {e.strerror}"}, 500)
            return
        self.reply_json(describe_files())

    def search(self, query):
        _, result = run_tool(query, SHOW)
        lines = [m.marked for m in result.matches]
        self.reply_json({
            "total": f"{result.total:,}", "shown": len(lines), "note": result.note,
            "sampled": result.sampled, "more": result.total > len(lines),
            "download": min(result.total, MAX_SAVED), "all": result.total <= MAX_SAVED, "lines": lines,
        })

    def download(self, query):
        tool, result = run_tool(query, None)
        name = quote(f"{tool.name}-{''.join(query['text'].split())[:40]}.txt")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{name}")
        self.end_headers()
        lines = islice(tool.lines(result), MAX_SAVED)
        while True:
            chunk = list(islice(lines, 5000))
            if not chunk:
                break
            self.wfile.write(("\n".join(chunk) + "\n").encode())

    def log_message(self, *args):
        pass


def serve(port):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    print(f"Open http://localhost:{port}  (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
