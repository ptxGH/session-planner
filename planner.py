"""Локальный планировщик учебных сессий. Python 3.9+."""
import io
import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import secrets
import sqlite3
import sys
import threading
import webbrowser
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "vendor"))
APP_DIR = Path(sys.executable).parent if getattr(sys, "frozen", False) else ROOT
DESKTOP = sys.platform == "darwin" and "--mac-app" in sys.argv
DATA_DIR = Path.home() / "Library/Application Support/SessionPlanner" if DESKTOP else APP_DIR / "data"
DB = DATA_DIR / "planner.sqlite3"
TOKEN = secrets.token_urlsafe(24)
INITIAL = {"years": [], "sessions": []}
LIMIT = 16 * 1024 * 1024


def extract(raw, kind):
    stream = io.BytesIO(raw)
    if kind == "docx":
        with ZipFile(stream) as archive:
            part = archive.getinfo("word/document.xml")
            if part.file_size > LIMIT:
                raise ValueError("Слишком большой документ.")
            root = ET.fromstring(archive.read(part))
        ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        lines = ["".join(n.text or "" for n in p.iter(ns + "t"))
                 for p in root.iter(ns + "p")]
    elif kind == "pdf":
        from pypdf import PdfReader
        pdf = PdfReader(stream)
        if pdf.is_encrypted:
            raise ValueError("Сохраните копию PDF без пароля.")
        lines = [line for page in pdf.pages for line in (page.extract_text() or "").splitlines()]
    else:
        raise ValueError("Выберите PDF или DOCX.")
    lines = [line.strip() for line in lines if line.strip()]
    if not lines:
        raise ValueError("Текст не найден. Для скана сначала выполните распознавание текста (OCR).")
    header = re.compile(r"^(?:экзаменационный\s+)?(?:билет|(?:exam\s+)?ticket)\s*(?:№|#)?\s*\d+\b", re.I)
    numbered = re.compile(r"^\d{1,4}[.)]\s+")
    marker = header if any(header.match(x) for x in lines) else numbered
    tickets = []
    if any(marker.match(x) for x in lines):
        for line in lines:
            if marker.match(line):
                tickets.append(line)
            elif tickets:
                tickets[-1] += "\n" + line
    else:
        tickets = lines
    return tickets


def validate(state):
    def require(ok):
        if not ok:
            raise ValueError("Проверьте структуру данных и допустимые значения.")
    def integer(v, lo, hi):
        require(type(v) is int and lo <= v <= hi)
    def title(v):
        require(isinstance(v, str) and bool(v.strip()))
    def day(v):
        require(isinstance(v, str) and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)))
        date.fromisoformat(v)
    ids = set()
    def identify(obj):
        uid = obj["id"]
        require(isinstance(uid, str) and bool(re.fullmatch(r"[a-zA-Z0-9-]{1,80}", uid)) and uid not in ids)
        ids.add(uid)
    require(state.get("language", "ru") in ("ru", "en"))
    years = {}
    require(isinstance(state["years"], list) and isinstance(state["sessions"], list))
    for y in state["years"]:
        integer(y["year"], 1900, 2200)
        integer(y["periods"], 1, 24)
        require(y["year"] not in years)
        years[y["year"]] = y["periods"]
    for s in state["sessions"]:
        identify(s)
        title(s["name"])
        start, end = s.get("start", ""), s.get("end", "")
        if start or end:
            day(start)
            day(end)
            require(start <= end)
        require(s["year"] in years)
        years[s["year"]] -= 1
        require(years[s["year"]] >= 0 and isinstance(s["courses"], list))
        for c in s["courses"]:
            identify(c)
            title(c["name"])
            day(c["exam"])
            if c.get("retake"):
                day(c["retake"])
                require(c["exam"] <= date.today().isoformat() and c["exam"] < c["retake"])
            require(isinstance(c["tickets"], list))
            for t in c["tickets"]:
                identify(t)
                title(t["text"])
                require(type(t.get("reviewed", False)) is bool)
                require(type(t["done"]) is bool)


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, mime="application/json"):
        if mime == "application/json":
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authorized(self):
        return self.headers.get("Host") == self.server.address and self.path.startswith("/" + TOKEN + "/")

    def do_GET(self):
        if not self.authorized():
            return self.reply(404, {})
        action = self.path.split("/")[-1]
        if not action:
            return self.reply(200, (ROOT / "index.html").read_bytes(), "text/html")
        if action == "state":
            with sqlite3.connect(DB) as db:
                rev, body = db.execute("SELECT rev, body FROM plan WHERE id=1").fetchone()
            return self.reply(200, {"rev": rev, "state": json.loads(body)})
        self.reply(404, {})

    def do_POST(self):
        if not self.authorized() or self.headers.get("Origin") != "http://" + self.server.address:
            return self.reply(403, {})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= LIMIT:
                raise ValueError("Допустимый размер файла или плана — до 16 МиБ.")
            raw = self.rfile.read(size)
            action = self.path.split("/")[-1]
            if action in ("docx", "pdf"):
                try:
                    tickets = extract(raw, action)
                except ValueError:
                    raise
                except Exception:
                    raise ValueError("Не удалось прочитать файл. Проверьте формат и целостность документа.")
                return self.reply(200, {"tickets": tickets})
            if action != "state":
                return self.reply(404, {})
            data = json.loads(raw)
            validate(data["state"])
            with sqlite3.connect(DB) as db:
                cursor = db.execute("UPDATE plan SET rev=rev+1, body=? WHERE id=1 AND rev=?",
                                    (json.dumps(data["state"], ensure_ascii=False), data["rev"]))
                if not cursor.rowcount:
                    return self.reply(409, {"error": "План изменён в другой вкладке. Обновите страницу."})
            self.reply(200, {"rev": data["rev"] + 1})
        except (ValueError, KeyError, TypeError) as exc:
            self.reply(400, {"error": str(exc)})
        except sqlite3.Error:
            self.reply(503, {"error": "Ошибка записи. Проверьте свободное место и права на папку data."})

    def log_message(self, *args):
        pass


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as db:
        db.execute("CREATE TABLE IF NOT EXISTS plan(id INTEGER PRIMARY KEY, rev INTEGER, body TEXT)")
        db.execute("INSERT OR IGNORE INTO plan VALUES(1, 0, ?)", (json.dumps(INITIAL),))
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.address = "127.0.0.1:" + str(server.server_port)
        url = "http://" + server.address + "/" + TOKEN + "/"
        print("Open in browser / Откройте в браузере:", url, "\nPress Ctrl+C to exit / Для завершения нажмите Ctrl+C.", flush=True)
        if DESKTOP:
            # The native window owns the pipe. EOF also stops the server if it crashes.
            def watch_window():
                sys.stdin.buffer.read()
                server.shutdown()

            threading.Thread(target=watch_window, daemon=True).start()
        elif not os.environ.get("PLANNER_NO_BROWSER"):
            threading.Timer(0.3, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
