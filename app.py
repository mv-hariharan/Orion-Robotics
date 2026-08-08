import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

PORT = int(os.environ.get("PORT", "8001"))
DATA_FILE = Path(__file__).with_name("submissions.json")


def ensure_data_file() -> None:
    if not DATA_FILE.exists():
        DATA_FILE.write_text("[]\n", encoding="utf-8")


def read_submissions():
    ensure_data_file()
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def write_submissions(entries) -> None:
    ensure_data_file()
    DATA_FILE.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/subscribe":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        try:
            payload = json.loads(body or "{}")
        except json.JSONDecodeError:
            self._send_json(400, {"ok": False, "error": "Invalid JSON payload."})
            return

        if not payload.get("name") or not payload.get("email"):
            self._send_json(400, {"ok": False, "error": "Name and email are required."})
            return

        submissions = read_submissions()
        submissions.append({**payload, "createdAt": __import__("datetime").datetime.utcnow().isoformat() + "Z"})
        write_submissions(submissions)
        self._send_json(200, {"ok": True, "saved": True})

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/submissions":
            self._send_json(200, {"ok": True, "submissions": read_submissions()})
            return
        self._send_json(404, {"ok": False, "error": "Not found"})

    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"ORION ROBOTICS signup server listening on http://127.0.0.1:{PORT}")
    print(f"Retrieve submissions at http://127.0.0.1:{PORT}/api/submissions")
    server.serve_forever()
