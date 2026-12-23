"""StudyAI — Personalized Learning & Assessment Platform Server.

Run with:
    python server.py
"""
import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from backend.config import FRONTEND_DIR, GEMINI_API_KEY, HOST, OPENAI_API_KEY, PORT
from backend.database import get_db, init_db
from backend.handlers import handle_api
from backend.seed_data import seed_database

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")


class StudyAIHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args):
        # Clean concise request logs
        sys.stdout.write(f"[StudyAI] {self.address_string()} - {fmt % args}\n")

    def _send_security_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")

    def _send_json(self, status: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        self._send_security_headers()
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length") or "0")
        if length == 0:
            return {}
        if length > 2 * 1024 * 1024:
            raise ValueError("Payload too large")
        raw = self.rfile.read(length).decode("utf-8")
        if not raw.strip():
            return {}
        return json.loads(raw)

    def _serve_static(self, req_path: str):
        clean_path = unquote(req_path).lstrip("/")
        if not clean_path or clean_path == "index.html":
            target = FRONTEND_DIR / "index.html"
        else:
            candidate = (FRONTEND_DIR / clean_path).resolve()
            # Prevent path traversal outside frontend/
            if not str(candidate).startswith(str(FRONTEND_DIR.resolve())):
                self._send_json(403, {"error": "Forbidden"})
                return
            target = candidate if candidate.is_file() else (FRONTEND_DIR / "index.html")

        if not target.is_file():
            self._send_json(404, {"error": "Static file not found"})
            return

        data = target.read_bytes()
        ctype, _ = mimetypes.guess_type(str(target))
        if not ctype:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype = f"{ctype}; charset=utf-8"

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        cache = "no-cache" if target.name == "index.html" else "public, max-age=300"
        self.send_header("Cache-Control", cache)
        self._send_security_headers()
        self.end_headers()
        self.wfile.write(data)

    def _dispatch_request(self, method: str):
        parsed = urlparse(self.path)
        req_path = parsed.path

        if req_path.startswith("/api/"):
            query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            try:
                body = self._read_json_body() if method in ("POST", "PUT", "PATCH") else {}
            except (ValueError, json.JSONDecodeError):
                self._send_json(400, {"error": "Invalid JSON request body."})
                return
            try:
                status, payload = handle_api(method, req_path, query, body, self.headers)
            except Exception as exc:
                sys.stderr.write(f"[StudyAI ERROR] {method} {req_path}: {exc}\n")
                status, payload = 500, {"error": "Internal server error. Please try again."}
            self._send_json(status, payload)
        elif method == "GET":
            self._serve_static(req_path)
        else:
            self._send_json(405, {"error": "Method not allowed"})

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.end_headers()

    def do_GET(self):
        self._dispatch_request("GET")

    def do_POST(self):
        self._dispatch_request("POST")

    def do_PUT(self):
        self._dispatch_request("PUT")

    def do_DELETE(self):
        self._dispatch_request("DELETE")


def main():
    init_db()
    with get_db() as conn:
        seed_database(conn)

    ai_mode = (
        "Gemini Live API" if GEMINI_API_KEY else
        "OpenAI Live API" if OPENAI_API_KEY else
        "Built-in Hybrid Tutor (Offline + RAG + Math Solver)"
    )
    server = ThreadingHTTPServer((HOST, PORT), StudyAIHandler)
    print("=" * 60)
    print("  StudyAI — Personalized Learning & Assessment Platform")
    print("=" * 60)
    print(f"  Server URL   : http://{HOST}:{PORT}")
    print(f"  AI Engine    : {ai_mode}")
    print("  Demo Student : student@studyai.edu / Student@123")
    print("  Demo Admin   : admin@studyai.edu   / Admin@123")
    print("=" * 60)
    print("  Press Ctrl+C to stop the server.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[StudyAI] Shutting down gracefully...")
        server.server_close()


if __name__ == "__main__":
    main()
