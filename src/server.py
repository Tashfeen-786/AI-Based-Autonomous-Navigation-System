"""Local portfolio-demo web server; Python standard library only."""
from __future__ import annotations
import hashlib
import json
import os
import secrets
import sqlite3
import sys
from contextlib import contextmanager
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "frontend"
DB_PATH = Path(os.environ.get("NAV_DB_PATH", str(ROOT / "data" / "navigation.db")))
sys.path.insert(0, str(ROOT / "src"))
from navigation.planner import astar
from navigation.perception import analyze_image


@contextmanager
def connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def initialize_db():
    with connection() as db:
        db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, display_name TEXT NOT NULL, email TEXT NOT NULL UNIQUE, salt BLOB NOT NULL, password_hash BLOB NOT NULL, settings_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)")
        db.execute("CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, user_id INTEGER, display_name TEXT NOT NULL, email TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id))")


def password_hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class Handler(SimpleHTTPRequestHandler):
    server_version = "NavigationDemo/1.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def json_response(self, status, value, cookie=None, clear_cookie=False):
        payload = json.dumps(value, separators=(",", ":")).encode()
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            if cookie:
                self.send_header("Set-Cookie", f"nav_session={cookie}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800")
            if clear_cookie:
                self.send_header("Set-Cookie", "nav_session=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0")
            self.end_headers()
            self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # A browser, health probe, or reverse proxy may close the socket
            # before the response is written. This is a disconnected client,
            # not an application failure; close this connection quietly.
            self.close_connection = True

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 10_000_000:
            raise ValueError("Request body is too large.")
        raw = self.rfile.read(length)
        try:
            return json.loads(raw or b"{}")
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError("Request must contain valid JSON.") from exc

    def session(self):
        jar = SimpleCookie()
        try:
            jar.load(self.headers.get("Cookie", ""))
        except Exception:
            return None
        morsel = jar.get("nav_session")
        if not morsel:
            return None
        with connection() as db:
            row = db.execute("SELECT s.user_id,s.display_name,s.email,u.settings_json FROM sessions s LEFT JOIN users u ON u.id=s.user_id WHERE s.token_hash=?", (token_digest(morsel.value),)).fetchone()
        return dict(row) if row else None

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.json_response(200, {"ok": True, "service": "AI-Based Autonomous Navigation System", "vision": vision_available()})
        if path == "/api/me":
            user = self.session()
            if not user:
                return self.json_response(401, {"error": "Sign in or continue as guest to access the workspace."})
            return self.json_response(200, {"user": user})
        if path == "/" or not Path(path.lstrip("/")).suffix:
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = self.read_json()
            if not isinstance(body, dict):
                raise ValueError("JSON body must be an object.")
            if path == "/api/guest":
                token = secrets.token_urlsafe(32)
                with connection() as db:
                    db.execute("INSERT INTO sessions(token_hash,user_id,display_name,email) VALUES(?,NULL,?,NULL)", (token_digest(token), "Mohammad Tashfeen"))
                return self.json_response(200, {"user": {"display_name": "Mohammad Tashfeen", "email": None, "is_guest": True}}, cookie=token)
            if path == "/api/signup":
                name, email, password = (str(body.get(k, "")).strip() for k in ("display_name", "email", "password"))
                if len(name) < 2 or len(name) > 60 or "@" not in email or len(email) > 254:
                    return self.json_response(400, {"error": "Enter a display name and a valid email address."})
                if len(password) < 8 or len(password) > 256:
                    return self.json_response(400, {"error": "Password must contain 8–256 characters."})
                salt = secrets.token_bytes(16)
                try:
                    with connection() as db:
                        cur = db.execute("INSERT INTO users(display_name,email,salt,password_hash) VALUES(?,?,?,?)", (name, email.lower(), salt, password_hash(password, salt)))
                        user_id = cur.lastrowid
                except sqlite3.IntegrityError:
                    return self.json_response(409, {"error": "An account with that email already exists."})
                return self.issue_session(user_id, name, email.lower(), {"message": "Account created. Email verification is not configured in this local demo."})
            if path == "/api/login":
                email, password = str(body.get("email", "")).strip().lower(), str(body.get("password", ""))
                with connection() as db:
                    user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
                if not user or not secrets.compare_digest(password_hash(password, user["salt"]), user["password_hash"]):
                    return self.json_response(401, {"error": "Email or password is incorrect."})
                return self.issue_session(user["id"], user["display_name"], user["email"], {"message": "Welcome back."})
            if path == "/api/logout":
                current = self.session()
                if current:
                    jar = SimpleCookie(); jar.load(self.headers.get("Cookie", ""))
                    with connection() as db:
                        db.execute("DELETE FROM sessions WHERE token_hash=?", (token_digest(jar["nav_session"].value),))
                return self.json_response(200, {"ok": True}, clear_cookie=True)
            user = self.session()
            if not user:
                return self.json_response(401, {"error": "Your session expired. Please continue as guest or sign in again."})
            if path == "/api/plan":
                width, height = body.get("width"), body.get("height")
                result = astar(width, height, body.get("start"), body.get("goal"), body.get("obstacles", []))
                return self.json_response(200, result.as_dict())
            if path == "/api/profile":
                if user["user_id"] is None:
                    return self.json_response(403, {"error": "Guest profiles are temporary. Create an account to save profile changes."})
                name = str(body.get("display_name", "")).strip()
                if not 2 <= len(name) <= 60:
                    return self.json_response(400, {"error": "Display name must contain 2–60 characters."})
                with connection() as db:
                    db.execute("UPDATE users SET display_name=? WHERE id=?", (name, user["user_id"]))
                    db.execute("UPDATE sessions SET display_name=? WHERE user_id=?", (name, user["user_id"]))
                return self.json_response(200, {"ok": True, "display_name": name})
            if path == "/api/settings":
                if user["user_id"] is None:
                    return self.json_response(403, {"error": "Settings can be saved to registered accounts only."})
                settings = body.get("settings", {})
                if not isinstance(settings, dict):
                    return self.json_response(400, {"error": "Settings must be an object."})
                safe = {key: bool(settings.get(key, False)) for key in ("sound", "reduce_motion", "show_explored")}
                with connection() as db:
                    db.execute("UPDATE users SET settings_json=? WHERE id=?", (json.dumps(safe), user["user_id"]))
                return self.json_response(200, {"ok": True, "settings": safe})
            if path == "/api/vision/analyze":
                return self.json_response(200, analyze_image(body.get("image", ""), body.get("threshold", 105)))
            return self.json_response(404, {"error": "API route not found."})
        except ValueError as exc:
            return self.json_response(400, {"error": str(exc)})
        except Exception as exc:
            print("Request failure:", type(exc).__name__, str(exc))
            return self.json_response(500, {"error": "The server could not complete that request. Check the server log."})

    def issue_session(self, user_id, name, email, response):
        token = secrets.token_urlsafe(32)
        with connection() as db:
            db.execute("INSERT INTO sessions(token_hash,user_id,display_name,email) VALUES(?,?,?,?)", (token_digest(token), user_id, name, email))
        return self.json_response(200, {**response, "user": {"display_name": name, "email": email, "is_guest": False}}, cookie=token)


def vision_available():
    try:
        import cv2  # noqa: F401
        return True
    except ImportError:
        return False


def main():
    initialize_db()
    host = os.environ.get("NAV_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", os.environ.get("NAV_PORT", "8000")))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"AI-Based Autonomous Navigation System running at http://127.0.0.1:{port}")
    print("Local demo authentication enabled; OAuth and email delivery are not configured.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping navigation server…")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
