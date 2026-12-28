from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json, time, threading, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
rooms = {}
lock = threading.Lock()

class H(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/sync":
            self.send_error(404)
            return
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 8192)
            d = json.loads(self.rfile.read(length))
            room, uid, now = str(d["room"])[:20], str(d["id"])[:50], time.time()
            player = {"x": max(0.0, min(20.0, float(d["x"]))),
                      "y": max(0.0, min(16.0, float(d.get("z", d.get("y", 0))))),
                      "a": float(d.get("a", 0)), "time": now}
            with lock:
                r = rooms.setdefault(room, {"players": {}, "items": []})
                r["players"] = {k: v for k, v in r["players"].items() if now-v["time"] < 12}
                r["players"][uid] = player
                if "item" in d:
                    item = int(d["item"])
                    if item in (0, 1, 2) and item not in r["items"]: r["items"].append(item)
                out = json.dumps({"players": r["players"], "items": r["items"]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers(); self.wfile.write(out)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            self.send_error(400, "Invalid sync payload")

ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), H).serve_forever()
