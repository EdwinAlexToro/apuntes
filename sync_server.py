#!/usr/bin/env python3
"""Servidor local de sincronización para la PWA Apuntes (Tailscale + Windows).

Uso:
  python sync_server.py            -> sirve la PWA y el JSON en 127.0.0.1:8123
  python sync_server.py pedir      -> pide al móvil que sincronice
  python sync_server.py estado     -> muestra el estado del servidor
  python sync_server.py pin        -> muestra el PIN

Los datos se guardan en apuntes-sync/apuntes.json (con copia .bak).
El PIN se genera automáticamente en sync-config.json y NO se publica.
"""
import functools
import hmac
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONFIG = BASE / "sync-config.json"
DATA_DIR = BASE / "apuntes-sync"
DATA_FILE = DATA_DIR / "apuntes.json"
BAK_FILE = DATA_DIR / "apuntes.json.bak"
FLAG_FILE = DATA_DIR / "pedido.json"
PORT = 8123
MAX_BODY = 8 * 1024 * 1024
EMPTY = {"version": 1, "ideas": {}, "deleted": {}}

# Solo estos archivos se sirven como estáticos: nunca el PIN ni los apuntes del PC.
ALLOWED = {
    "", "/", "/index.html", "/sw.js", "/manifest.webmanifest",
    "/icons/icon-192.png", "/icons/icon-512.png",
    "/icons/icon-maskable-512.png", "/icons/apple-touch-icon.png",
}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def now_ms():
    return int(time.time() * 1000)


def read_json(path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, path)


def get_pin():
    cfg = read_json(CONFIG, {})
    pin = cfg.get("pin")
    if not isinstance(pin, str) or not pin:
        pin = secrets.token_hex(3).upper()
        write_json(CONFIG, {"pin": pin})
    return pin


def get_flag():
    f = read_json(FLAG_FILE, {})
    return {"pedido": bool(f.get("pedido")), "pedidoAt": f.get("pedidoAt")}


def get_stats():
    d = read_json(DATA_FILE, EMPTY)
    ideas = d.get("ideas", {}) if isinstance(d, dict) else {}
    return {
        "updated": max((int(v.get("updated", 0)) for v in ideas.values() if isinstance(v, dict)), default=0),
        "count": len(ideas),
    }


def tailscale_url():
    try:
        out = subprocess.check_output(
            ["tailscale", "status", "--json"],
            timeout=3, text=True, stderr=subprocess.DEVNULL,
        )
        dns = json.loads(out).get("Self", {}).get("DNSName", "").rstrip(".")
        if dns:
            return "https://" + dns + "/"
    except Exception:
        pass
    return "(no se pudo leer el nombre de Tailscale; revísalo en la app de Tailscale)"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE), **kwargs)

    def log_message(self, fmt, *args):
        if self.path.startswith("/api/"):
            print(fmt % args, flush=True)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, PUT, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "X-PIN, Content-Type")
        if self.path.startswith("/api/") or self.path in ("/sw.js", "/index.html", "/manifest.webmanifest"):
            self.send_header("Cache-Control", "no-store" if self.path.startswith("/api/") else "no-cache")
        super().end_headers()

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def auth(self):
        if hmac.compare_digest(self.headers.get("X-PIN", ""), get_pin()):
            return True
        self.send_json(401, {"error": "PIN incorrecto"})
        return False

    def body_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length < 0 or length > MAX_BODY:
            return None
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Max-Age", "600")
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/estado":
            if not self.auth():
                return
            flag = get_flag()
            stats = get_stats()
            self.send_json(200, {
                "ok": True, "serverTime": now_ms(),
                "pedido": flag["pedido"], "pedidoAt": flag["pedidoAt"],
                "updated": stats["updated"], "count": stats["count"],
            })
            return
        if path == "/api/apuntes":
            if not self.auth():
                return
            self.send_json(200, read_json(DATA_FILE, EMPTY))
            return
        if path not in ALLOWED:
            self.send_error(404)
            return
        super().do_GET()

    def do_PUT(self):
        path = self.path.split("?", 1)[0]
        if path != "/api/apuntes" or not self.auth():
            return
        obj = self.body_json()
        if not isinstance(obj, dict) or not isinstance(obj.get("ideas"), dict):
            self.send_json(400, {"error": "Formato de datos no válido"})
            return
        clean = {
            "version": 1,
            "ideas": obj["ideas"],
            "deleted": obj.get("deleted", {}) if isinstance(obj.get("deleted"), dict) else {},
        }
        if DATA_FILE.exists():
            BAK_FILE.write_bytes(DATA_FILE.read_bytes())
        write_json(DATA_FILE, clean)
        write_json(FLAG_FILE, {"pedido": False, "pedidoAt": None})
        stats = get_stats()
        self.send_json(200, {"ok": True, "count": stats["count"], "updated": stats["updated"]})

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path != "/api/pedir" or not self.auth():
            return
        write_json(FLAG_FILE, {"pedido": True, "pedidoAt": now_ms()})
        self.send_json(200, {"ok": True, "pedido": True})


def local_call(method, path):
    pin = get_pin()
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}{path}", method=method, headers={"X-PIN": pin}
    )
    with urllib.request.urlopen(req, timeout=3) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    pin = get_pin()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "serve"
    if cmd == "pin":
        print(pin)
        return
    if cmd == "pedir":
        try:
            local_call("POST", "/api/pedir")
            print("Petición enviada. Si la app está abierta en el móvil, se sincronizará en ~10 s; si no, al abrirla.")
        except Exception:
            print("El servidor no está corriendo en este PC. Abre «Iniciar Apuntes.bat» primero.")
        return
    if cmd == "estado":
        try:
            st = local_call("GET", "/api/estado")
            print(f"Servidor activo · {st['count']} ideas · petición pendiente: {'sí' if st['pedido'] else 'no'}")
            print("URL:", tailscale_url())
            print("PIN:", pin)
        except Exception:
            print("El servidor no está corriendo en este PC.")
        return
    if cmd != "serve":
        print("Comandos: serve | pedir | estado | pin")
        return

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print("=" * 58)
    print("  APUNTES · sincronización bajo petición")
    print("  URL en el móvil:", tailscale_url())
    print("  PIN:", pin)
    print(f"  Datos: {DATA_FILE}")
    print("  En el PC: doble clic en «Pedir sincronización.bat»")
    print("  Ctrl+C para detener")
    print("=" * 58, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
