"""Manjing: cek & pasang update dari GitHub Releases.

Alur: cek rilis terbaru lewat API GitHub -> unduh .exe baru di samping .exe lama ->
jalankan skrip kecil yang menunggu game tertutup, mengganti file, lalu membuka game lagi.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from urllib.parse import urlparse

APP_VERSION = "3.37.0"
REPO = "zhqnrf/manjing"
ANDROID = bool(os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE"))
ASSET = "Manjing.apk" if ANDROID else "Manjing.exe"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
UA = {"User-Agent": "Manjing-Updater", "Accept": "application/vnd.github+json"}
ALLOWED_HOSTS = ("github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com")


def vtuple(v):
    out = []
    for part in str(v).lstrip("vV").split("."):
        num = "".join(ch for ch in part if ch.isdigit())
        out.append(int(num) if num else 0)
    return tuple(out + [0] * (3 - len(out)))


def is_frozen():
    return bool(getattr(sys, "frozen", False))


def bisa_update():
    """Versi .exe (PC) dan APK (Android) bisa cek update; versi kode sumber tidak."""
    return is_frozen() or ANDROID


def _ssl_ctx():
    """Python di Android tidak membaca sertifikat sistem: pakai bundel certifi kalau ada."""
    try:
        import ssl
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return None


def buka_url(url):
    """Buka alamat di browser HP (SDL_OpenURL) atau browser PC. True kalau berhasil."""
    if ANDROID:
        try:
            import ctypes
            sdl = ctypes.CDLL("libSDL2.so")
            sdl.SDL_OpenURL.argtypes = [ctypes.c_char_p]
            return sdl.SDL_OpenURL(url.encode("utf-8")) == 0
        except Exception:
            return False
    try:
        import webbrowser
        return bool(webbrowser.open(url))
    except Exception:
        return False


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
        if is_frozen():
            self._cleanup()                       # sisa exe lama / unduhan dari update sebelumnya
        try:
            req = urllib.request.Request(API, headers=UA)
            with urllib.request.urlopen(req, timeout=10, context=_ssl_ctx()) as r:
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

    @staticmethod
    def _cache_dir():
        base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
        d = os.path.join(base, "Manjing", "update")
        os.makedirs(d, exist_ok=True)
        return d

    def _cleanup(self):
        """Hapus sisa file update lama (bisa tertinggal & terkunci dari percobaan sebelumnya)."""
        me = os.path.abspath(sys.executable).lower()
        for d in {self._target_dir(), self._cache_dir()}:
            try:
                names = os.listdir(d)
            except OSError:
                continue
            for n in names:
                p = os.path.join(d, n)
                if n.lower().startswith(("manjing.update", "manjing.old")) and n.lower().endswith(".exe") and p.lower() != me:
                    try:
                        os.remove(p)
                    except OSError:
                        pass

    def _open_target(self):
        """Buka file tujuan unduhan: folder game dulu; kalau tidak boleh ditulis, pakai folder data pengguna."""
        name = f"Manjing.update-{os.getpid()}-{int(time.time())}.exe"
        last = None
        for d in (self._target_dir(), self._cache_dir()):
            path = os.path.join(d, name)
            try:
                return path, open(path, "wb")
            except OSError as e:
                last = e
        raise last

    def _apk_target(self):
        """HP: simpan APK di folder Download (bisa dibuka lewat File Saya lalu Pasang). Kalau nama itu sudah
        dipakai file lain yang tidak boleh ditimpa (misal dari pemasangan lama), pakai nama lain."""
        pub = "/storage/emulated/0/Download"
        last = None
        for i in range(20):
            name = "Manjing-%s%s.apk" % (self.latest or "baru", "" if i == 0 else "-%d" % i)
            path = os.path.join(pub, name)
            try:
                return path, open(path, "wb")
            except OSError as e:
                last = e
        raise last

    def _download(self):
        try:
            if ANDROID:
                path, f = self._apk_target()
            else:
                self._cleanup()
                path, f = self._open_target()
            f.close()
            req = urllib.request.Request(self.url, headers={"User-Agent": UA["User-Agent"]})
            with urllib.request.urlopen(req, timeout=30, context=_ssl_ctx()) as r, open(path, "wb") as f:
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
                if f.read(2) != (b"PK" if ANDROID else b"MZ"):
                    raise ValueError("file unduhan rusak, coba lagi")
            self.new_path = path
            self.state = "ready"
        except Exception as e:
            self.error = self._nice(e)
            self.state = "error"

    def _swap_in_place(self, exe):
        """Ganti exe yang sedang berjalan: Windows mengizinkan exe yang berjalan diganti NAMA-nya.
        exe lama -> Manjing.old-*.exe (dihapus saat game berikutnya jalan), versi baru -> nama asli, lalu
        jalankan langsung dari proses ini supaya jendela baru mendapat fokus keyboard."""
        import shutil
        d = os.path.dirname(exe)
        old = os.path.join(d, f"Manjing.old-{os.getpid()}.exe")
        try:
            os.replace(exe, old)
        except OSError:
            return False
        try:
            try:
                os.replace(self.new_path, exe)               # satu drive: instan
            except OSError:
                shutil.copy2(self.new_path, exe)             # beda drive (unduhan di folder data pengguna)
                try:
                    os.remove(self.new_path)
                except OSError:
                    pass
        except OSError:
            try:
                os.replace(old, exe)                         # gagal: kembalikan exe lama
            except OSError:
                pass
            return False
        try:
            subprocess.Popen([exe], cwd=d, close_fds=True, creationflags=0x00000008 | 0x00000200,
                             env=self.env_bersih())
        except OSError:
            return False
        return True

    @staticmethod
    def env_bersih():
        """Lingkungan untuk membuka exe baru. Tanpa ini exe baru mewarisi _PYI_* dari game lama, mengira dirinya
        proses anak, lalu memuat python314.dll dari folder _MEI milik game lama yang sudah dihapus
        ('Failed to load Python DLL')."""
        env = {k: v for k, v in os.environ.items()
               if not (k.upper().startswith("_PYI_") or k.upper().startswith("_MEIPASS"))}
        env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
        return env

    def install_and_restart(self):
        """Hanya untuk .exe: ganti file lalu buka ulang. Mengembalikan True kalau game harus keluar."""
        if self.state != "ready" or not is_frozen():
            return False
        exe = os.path.abspath(sys.executable)
        if self._swap_in_place(exe):
            return True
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
            "if %n% geq 30 goto gagal\r\n"
            "timeout /t 1 /nobreak >nul\r\n"
            "goto mv\r\n"
            ":gagal\r\n"
            f'copy /Y "{self.new_path}" "{exe}" >nul 2>&1\r\n'
            "if not errorlevel 1 goto ok\r\n"
            f'start "" "{self.new_path}"\r\n'          # folder game terkunci: tetap jalankan versi baru
            'del "%~f0"\r\n'
            "exit /b\r\n"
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
                                 stderr=subprocess.DEVNULL, env=self.env_bersih())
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
        if "Errno 13" in s or "Permission denied" in s:
            return ("Folder game tidak boleh ditulis. Tutup game lain/antivirus yang mengunci file, "
                    "atau pindahkan folder game ke Documents.")
        return s[:120]


UPDATER = Updater()
