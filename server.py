import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


HOST = "0.0.0.0"
PORT = 8080
STAFF_USER = "admin_mesob"
STAFF_PASS = "Mesob#Staff2026!"
FLAG_FILES = ("/flag", "/app/flag.txt")
INDEX_FILE = Path(__file__).with_name("index.html")


def load_flag():
    for name in ("FLAG", "ADWA_FLAG", "CHALLENGE_FLAG"):
        value = os.environ.get(name)
        if value:
            return value

    for filename in FLAG_FILES:
        try:
            value = Path(filename).read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            continue
        if value:
            return value

    raise RuntimeError("No dynamic flag was provided by the platform")


class ChallengeHandler(BaseHTTPRequestHandler):
    server_version = "MesobChallenge/1.0"

    def log_message(self, format, *args):
        return

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return

        body = INDEX_FILE.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/login":
            self.send_error(404)
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length > 4096:
                self.send_json(413, {"error": "Request too large"})
                return
            request = json.loads(self.rfile.read(content_length))
            username = request.get("username")
            password = request.get("password")
        except (AttributeError, json.JSONDecodeError, TypeError, ValueError):
            self.send_json(400, {"error": "Invalid request"})
            return

        if username != STAFF_USER or password != STAFF_PASS:
            self.send_json(401, {"error": "Incorrect username or password"})
            return

        self.send_json(200, {"flag": self.server.dynamic_flag})


def main():
    dynamic_flag = load_flag()
    server = ThreadingHTTPServer((HOST, PORT), ChallengeHandler)
    server.dynamic_flag = dynamic_flag
    server.serve_forever()


if __name__ == "__main__":
    main()
