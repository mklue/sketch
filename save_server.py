#!/usr/bin/env python3
"""
Sketch save server.

Receives a POST from the sketch tool with {stamp, png(dataURL), json(obj)}
and writes both files into inbox/, then appends a line to index.jsonl so
Pixie can find new sketches without scanning.

Run detached:
  setsid nohup python3 save_server.py >>/tmp/sketch-save.log 2>&1 </dev/null &
"""
import base64
import json
import os
import re
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("SKETCH_PORT", "8791"))
# Bind host: default LOOPBACK. Behind the nginx proxy this is the only path in, and
# forgetting SKETCH_BIND then gives a closed port rather than an open one — a failure
# that is annoying instead of dangerous. Set SKETCH_BIND=0.0.0.0 only to serve LAN-wide.
HOST = os.environ.get("SKETCH_BIND", "127.0.0.1")
BASE = os.path.dirname(os.path.abspath(__file__))
INBOX = os.path.join(BASE, "inbox")
INDEX = os.path.join(INBOX, "index.jsonl")
MAX_BODY = 64 * 1024 * 1024  # 64 MB


def safe_stamp(s):
    s = re.sub(r"[^0-9A-Za-z._-]", "-", str(s))[:64]
    return s or time.strftime("%Y%m%d-%H%M%S")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self._cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, mime):
        try:
            with open(path, "rb") as f:
                body = f.read()
        except OSError:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self._cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    @staticmethod
    def _safe_name(name):
        # only ever serve files that actually exist in INBOX, never a path walk
        if not name or "/" in name or "\\" in name or name.startswith("."):
            return None
        base = os.path.basename(name)
        return base if base == name else None

    def _list_sketches(self):
        items = []
        if not os.path.isfile(INDEX):
            return items
        try:
            with open(INDEX, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        items.append(json.loads(line))
                    except ValueError:
                        continue        # skip a corrupt line, keep the rest
        except OSError:
            return items
        items.reverse()                 # newest first
        return items

    def do_GET(self):
        p = self.path.split("?")[0].rstrip("/") or "/"

        if p in ("/", "/health"):
            self._json({"ok": True, "port": PORT, "inbox": INBOX,
                        "sketches": len(self._list_sketches())})
            return

        # list every saved sketch, newest first
        if p == "/list":
            self._json({"ok": True, "items": self._list_sketches()})
            return

        # fetch one saved file: /file/<name>
        if p.startswith("/file/"):
            name = self._safe_name(p[len("/file/"):])
            if not name:
                self._json({"ok": False, "error": "bad name"}, 400)
                return
            full = os.path.join(INBOX, name)
            if not os.path.isfile(full):
                self._json({"ok": False, "error": "not found"}, 404)
                return
            mime = "image/png" if name.endswith(".png") else "application/json"
            self._send_file(full, mime)
            return

        self._json({"ok": False, "error": "not found"}, 404)

    def do_POST(self):
        if self.path.rstrip("/") != "/save":
            self.send_error(404)
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > MAX_BODY:
                raise ValueError("bad content length: %d" % n)
            payload = json.loads(self.rfile.read(n))

            stamp = safe_stamp(payload.get("stamp") or time.strftime("%Y%m%d-%H%M%S"))
            png = payload.get("png") or ""
            data = payload.get("json") or {}

            m = re.match(r"data:image/png;base64,(.*)$", png, re.S)
            if not m:
                raise ValueError("png is not a base64 data URL")
            raw = base64.b64decode(m.group(1))

            os.makedirs(INBOX, exist_ok=True)
            png_name = "sketch-%s.png" % stamp
            json_name = "sketch-%s.json" % stamp

            # never overwrite silently
            i = 1
            while os.path.exists(os.path.join(INBOX, png_name)):
                png_name = "sketch-%s-%d.png" % (stamp, i)
                json_name = "sketch-%s-%d.json" % (stamp, i)
                i += 1

            with open(os.path.join(INBOX, png_name), "wb") as f:
                f.write(raw)
            with open(os.path.join(INBOX, json_name), "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            rec = {
                "png": png_name,
                "json": json_name,
                "bytes": len(raw),
                "savedAt": time.strftime("%Y-%m-%dT%H:%M:%S"),
                "canvas": data.get("canvas"),
                "scale": data.get("scale"),
                "datum": data.get("datum"),
                "strokes": len(data.get("strokes") or []),
            }
            with open(INDEX, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")

            body = json.dumps({"ok": True, "png": png_name, "json": json_name}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self._cors()
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            self.log_message("saved %s (%d bytes)", png_name, len(raw))

        except Exception as e:
            body = json.dumps({"ok": False, "error": str(e)}).encode()
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self._cors()
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            self.log_message("ERROR %s", e)


if __name__ == "__main__":
    os.makedirs(INBOX, exist_ok=True)
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    sys.stderr.write("sketch save server on %s:%d -> %s\n" % (HOST, PORT, INBOX))
    srv.serve_forever()
