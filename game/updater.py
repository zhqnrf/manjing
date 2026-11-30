"""Cek & pasang update dari GitHub Releases.

Alur: cek rilis terbaru lewat API GitHub -> unduh .exe baru di samping .exe lama ->
jalankan skrip kecil yang menunggu game tertutup, mengganti file, lalu membuka game lagi.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import urllib.request
from urllib.parse import urlparse

APP_VERSION = "2.0.0"
REPO = "zhqnrf/merantau-simulator-wni"
ASSET = "Merantau-SimulatorWNI.exe"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
UA = {"User-Agent": "Merantau-Updater", "Accept": "application/vnd.github+json"}
ALLOWED_HOSTS = ("github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com")


def vtuple(v):
    out = []
    for part in str(v).lstrip("vV").split("."):
        num = "".join(ch for ch in part if ch.isdigit())
        out.append(int(num) if num else 0)
    return tuple(out + [0] * (3 - len(out)))


def is_frozen():
    return bool(getattr(sys, "frozen", False))


class Updater:
    """Semua kerja jaringan di thread terpisah supaya game tidak macet."""

    def __init__(self):
        self.state = "idle"     # idle checking latest available downloading ready error
        self.latest = None
        self.notes = ""
        self.url = None
        self.size = 0
        self.got = 0
        self.error = ""
        self.new_path = None
        self._lock = threading.Lock()

    def check(self):
        if self.state in ("checking", "downloading"):
            return
        self.state = "checking"
        threading.Thread(target=self._check, daemon=True).start()

    def _check(self):
        try:
            req = urllib.request.Request(API, headers=UA)
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.load(r)
            tag = data.get("tag_name", "")
            asset = next((a for a in data.get("assets", []) if a.get("name") == ASSET), None)
            self.latest = tag.lstrip("vV")
            self.notes = (data.get("body") or "").strip()
            if asset is None:
                self.state = "latest"
                return
            url = asset.get("browser_download_url", "")
            if urlparse(url).hostname not in ALLOWED_HOSTS:
                raise ValueError("alamat unduhan tidak dikenal")
            self.url = url
            self.size = int(asset.get("size") or 0)
            self.state = "available" if vtuple(tag) > vtuple(APP_VERSION) else "latest"
        except Exception as e:
            self.error = self._nice(e)
            self.state = "error"

    def download(self):
        if self.state != "available":
            return
        self.state = "downloading"
        self.got = 0
        threading.Thread(target=self._download, daemon=True).start()

    def _target_dir(self):
        if is_frozen():
            return os.path.dirname(os.path.abspath(sys.executable))
        return tempfile.gettempdir()

    def _download(self):
        try:
            path = os.path.join(self._target_dir(), "Merantau-SimulatorWNI.update.exe")
            req = urllib.request.Request(self.url, headers={"User-Agent": UA["User-Agent"]})
            with urllib.request.urlopen(req, timeout=30) as r, open(path, "wb") as f:
                final = urlparse(r.geturl()).hostname
                if final not in ALLOWED_HOSTS:
                    raise ValueError("unduhan dialihkan ke alamat tidak dikenal")
                while True:
                    chunk = r.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    self.got += len(chunk)
            if self.size and os.path.getsize(path) != self.size:
                raise ValueError("ukuran file tidak cocok, coba lagi")
            with open(path, "rb") as f:
                if f.read(2) != b"MZ":
                    raise ValueError("file unduhan bukan program Windows")
            self.new_path = path
            self.state = "ready"
        except Exception as e:
            self.error = self._nice(e)
            self.state = "error"

    def install_and_restart(self):
        """Hanya untuk .exe: ganti file lalu buka ulang. Mengembalikan True kalau game harus keluar."""
        if self.state != "ready" or not is_frozen():
            return False
        exe = os.path.abspath(sys.executable)
        bat = os.path.join(tempfile.gettempdir(), "merantau_update.bat")
        pid = os.getpid()
        script = (
            "@echo off\r\n"
            ":wait\r\n"
            f'tasklist /FI "PID eq {pid}" 2>nul | find "{pid}" >nul\r\n'
            "if not errorlevel 1 (timeout /t 1 /nobreak >nul & goto wait)\r\n"
            "set n=0\r\n"
            ":mv\r\n"
            f'move /Y "{self.new_path}" "{exe}" >nul 2>&1\r\n'
            "if not errorlevel 1 goto ok\r\n"
            "set /a n+=1\r\n"
            "if %n% geq 30 goto ok\r\n"
            "timeout /t 1 /nobreak >nul\r\n"
            "goto mv\r\n"
            ":ok\r\n"
            f'start "" "{exe}"\r\n'
            'del "%~f0"\r\n'
        )
        with open(bat, "w", encoding="ascii", errors="replace", newline="") as f:
            f.write(script)
        base = 0x08000000 | 0x00000200   # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
        for flags in (base | 0x01000000, base):   # coba lepas dari job object dulu
            try:
                subprocess.Popen(["cmd", "/c", bat], creationflags=flags, close_fds=True,
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
                return True
            except OSError:
                continue
        return False

    @staticmethod
    def _nice(e):
        s = str(e)
        if "404" in s:
            return "Belum ada rilis di GitHub."
        if "timed out" in s or "getaddrinfo" in s or "urlopen error" in s:
            return "Tidak bisa terhubung ke internet."
        return s[:120]


UPDATER = Updater()
