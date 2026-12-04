"""Sinkron simpanan antara HP (Android) dan PC lewat Wi-Fi yang sama.

Alur: satu perangkat jadi tuan rumah, yang lain mencarinya (atau mengetik IP). Keduanya bertukar manifest
(daftar profil: waktu simpan, hari, misi, sidik isi). Tuan rumah menyusun rencana yang sama untuk kedua sisi:
tiap slot profil diambil dari simpanan yang PALING BARU disimpan. Setelah dikonfirmasi, tiap sisi mengirim
profil miliknya yang lebih baru; simpanan yang tertimpa dicadangkan dulu (profilN.json.bak). Galeri ending
kedua perangkat digabung."""
import hashlib
import json
import math
import os
import socket

import pygame

import engine
import net
from engine import SW, SH, WHITE, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, CONFIRM, BACK, UP, DOWN, text, panel
from scenes import Scene

SYNC_VER = "1"
TCP_PORT = 50508
BEACON_PORT = 50507
MAGIC = "MANJING-SINKRON"


# ================================================================== logika (tanpa layar)
def nama_perangkat():
    if engine.ANDROID:
        return "HP Android"
    try:
        return ("PC " + socket.gethostname())[:24]
    except OSError:
        return "PC"


def meta_profil(n):
    """Ringkasan satu slot profil, atau None kalau kosong/rusak."""
    p = engine.slot_path(n)
    try:
        raw = open(p, "rb").read()
        return meta_teks(raw, os.path.getmtime(p))
    except OSError:
        return None


def meta_teks(raw, cadangan_waktu=0.0):
    """Ringkasan isi simpanan (bytes)."""
    try:
        data = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(data, dict) or "day" not in data:
        return None
    end = data.get("ending") or {}
    return {"saved_at": float(data.get("saved_at") or cadangan_waktu), "day": data.get("day", 1),
            "name": str(data.get("name", "?"))[:20], "mq": data.get("mq", 0),
            "selesai": bool(data.get("done") or data.get("failed")), "ending": str(end.get("title", ""))[:40],
            "sidik": hashlib.md5(raw).hexdigest()}


def manifest(settings):
    return {"dev": nama_perangkat(), "v": SYNC_VER,
            "profil": {str(n): meta_profil(n) for n in range(1, engine.PROFILES + 1)},
            "ending": list(settings.get("endings", []))}


def rencana(man_host, man_tamu):
    """Untuk tiap slot: dari mana diambil. Hasil sama dipakai kedua sisi (disusun tuan rumah)."""
    out = []
    for n in range(1, engine.PROFILES + 1):
        a = man_host["profil"].get(str(n))
        b = man_tamu["profil"].get(str(n))
        if not a and not b:
            continue
        if a and b and a["sidik"] == b["sidik"]:
            out.append({"n": n, "dari": None, "meta": a})
            continue
        if a and b:
            kunci = lambda m: (m["saved_at"], m["day"])
            dari = "host" if kunci(a) >= kunci(b) else "tamu"
        else:
            dari = "host" if a else "tamu"
        out.append({"n": n, "dari": dari, "meta": a if dari == "host" else b, "lama": b if dari == "host" else a})
    return out


def baca_file(n):
    with open(engine.slot_path(n), "r", encoding="utf-8") as f:
        return f.read()


def tulis_file(n, isi):
    """Pasang profil kiriman perangkat lain; yang lama dicadangkan dulu. Kembalikan True kalau berhasil."""
    try:
        data = json.loads(isi)
    except ValueError:
        return False
    if not isinstance(data, dict) or "day" not in data:
        return False
    p = engine.slot_path(n)
    try:
        if os.path.exists(p):
            with open(p, "rb") as src, open(p + ".bak", "wb") as dst:
                dst.write(src.read())
        data["profile"] = n
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f)
        os.replace(tmp, p)
        return True
    except OSError:
        return False


def gabung_ending(settings, lain):
    got = settings.setdefault("endings", [])
    baru = [e for e in lain if e not in got]
    got.extend(baru)
    if baru:
        engine.save_settings(settings)
    return len(baru)


# ------------------------------------------------------------------ simpan / muat lewat file
FILE_AWAL = "Manjing-simpanan"


def _android_files():
    """Folder khusus aplikasi di penyimpanan HP (Android/data/<paket>/files): bisa dibuka dari PC lewat USB."""
    try:
        import ctypes
        sdl = ctypes.CDLL("libSDL2.so")
        sdl.SDL_AndroidGetExternalStoragePath.restype = ctypes.c_char_p
        p = sdl.SDL_AndroidGetExternalStoragePath()
        return p.decode("utf-8") if p else None
    except Exception:
        return None


def folder_ekspor():
    """Folder tujuan simpan-ke-file, urut dari yang paling mudah dijangkau pemain."""
    if engine.ANDROID:
        out = [_android_files(), "/storage/emulated/0/Download/Manjing"]
    else:
        home = os.path.expanduser("~")
        out = [os.path.join(home, "Downloads", "Manjing"), os.path.join(home, "Documents", "Manjing")]
    out.append(os.path.join(engine.data_dir(), "ekspor"))
    return [d for d in out if d]


def folder_impor():
    out = folder_ekspor()
    if engine.ANDROID:
        out += ["/storage/emulated/0/Download", "/storage/emulated/0/Documents"]
    else:
        out.append(os.path.join(os.path.expanduser("~"), "Downloads"))
        out.append(os.path.join(os.path.expanduser("~"), "Desktop"))
    return out


def ekspor(settings):
    """Bungkus semua profil & galeri ending jadi satu file. Kembalikan daftar path yang berhasil ditulis."""
    import time
    data = {"manjing_simpanan": 1, "dev": nama_perangkat(), "waktu": time.time(),
            "profil": {}, "ending": list(settings.get("endings", []))}
    for n in range(1, engine.PROFILES + 1):
        if meta_profil(n):
            data["profil"][str(n)] = baca_file(n)
    nama = time.strftime(FILE_AWAL + "-%Y%m%d-%H%M.json")
    hasil = []
    for d in folder_ekspor():
        try:
            os.makedirs(d, exist_ok=True)
            p = os.path.join(d, nama)
            with open(p + ".tmp", "w", encoding="utf-8") as f:
                json.dump(data, f)
            os.replace(p + ".tmp", p)
            hasil.append(p)
            if len(hasil) >= 2:
                break
        except OSError:
            continue
    return hasil


def baca_ekspor(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    if not isinstance(data, dict) or data.get("manjing_simpanan") != 1 or not isinstance(data.get("profil"), dict):
        return None
    return data


def cari_file():
    """File simpanan di folder-folder yang dikenal, terbaru dulu: [(path, data)]."""
    seen, out = set(), []
    for d in folder_impor():
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for nm in names:
            if not (nm.startswith(FILE_AWAL) and nm.endswith(".json")):
                continue
            p = os.path.join(d, nm)
            key = (nm, os.path.getsize(p) if os.path.exists(p) else 0)
            if key in seen:
                continue
            data = baca_ekspor(p)
            if data:
                seen.add(key)
                out.append((p, data))
    out.sort(key=lambda x: -float(x[1].get("waktu", 0)))
    return out[:6]


def manifest_file(data):
    w = float(data.get("waktu", 0))
    return {"dev": data.get("dev", "file"), "v": SYNC_VER,
            "profil": {str(n): meta_teks(data["profil"][str(n)].encode("utf-8"), w) if str(n) in data["profil"] else None
                       for n in range(1, engine.PROFILES + 1)},
            "ending": list(data.get("ending", []))}


def ket_meta(m):
    if not m:
        return "kosong"
    if m.get("selesai"):
        return f"{m['name']}, tamat: {m['ending'] or 'selesai'}"
    return f"{m['name']}, Hari {m['day']}"


# ================================================================== layar
class SyncScene(Scene):
    """mode: menu | host | cari | ketik | sambung | rencana | kirim | beres | gagal"""

    def __init__(self, game):
        super().__init__(game)
        self.mode = "menu"
        self.i = 0
        self.host = None
        self.finder = None
        self.ct = None
        self.conn = None
        self.peran = None
        self.ip = ""
        self.items = []
        self.man_lain = None
        self.plan = []
        self.pesan = ""
        self.hasil = []
        self.terkirim = False
        self.lain_beres = False
        self.wait = 0
        self.files = []
        self.file_data = None
        self.ekspor_path = []

    @property
    def text_input(self):                       # keyboard HP muncul saat mengetik IP
        return self.mode == "ketik"

    # ------------------------------------------------------------ bantu
    def tutup(self):
        for o in (self.host, self.finder, self.ct, self.conn):
            if o is not None:
                try:
                    o.close()
                except Exception:
                    pass
        self.host = self.finder = self.ct = self.conn = None

    def keluar(self):
        self.tutup()
        from scenes import TitleScene
        self.game.change(TitleScene(self.game))

    def gagal(self, why):
        self.tutup()
        self.mode = "gagal"
        self.pesan = why
        self.sfx.play("bad")

    def menu_items(self):
        if self.mode == "menu":
            return [("Wi-Fi: jadi tuan rumah", "host"), ("Wi-Fi: cari perangkat lain", "cari"),
                    ("Simpan progres ke file (ekspor)", "ekspor"), ("Muat progres dari file (impor)", "impor"),
                    ("Kembali", "back")]
        if self.mode == "pilih_file":
            import time as _t
            return [(f"{_t.strftime('%d/%m %H:%M', _t.localtime(float(d.get('waktu', 0))))}  dari {d.get('dev', '?')}"
                     f"  ({len(d['profil'])} profil)", k) for k, (p, d) in enumerate(self.files)] + [("Kembali", "back")]
        if self.mode == "cari":
            rooms = self.finder.poll() if self.finder else {}
            return [(f"{nm}  ({ip})", ip) for ip, (nm, umur) in sorted(rooms.items())] + \
                [("Ketik IP manual", "ketik"), ("Kembali", "back")]
        return []

    def pilih(self, items):
        inp = self.inp
        if not items:
            return None
        self.i = min(self.i, len(items) - 1)
        if inp.p(UP):
            self.i = (self.i - 1) % len(items)
            self.sfx.play("move")
        elif inp.p(DOWN):
            self.i = (self.i + 1) % len(items)
            self.sfx.play("move")
        elif inp.p(CONFIRM):
            self.sfx.play("select")
            return items[self.i][1]
        return None

    def mulai_sambung(self, ip):
        self.ct = net.Connector(ip.strip(), TCP_PORT)
        self.mode = "sambung"
        self.wait = 0

    def kirim_milikku(self):
        aku = self.peran
        for r in self.plan:
            if r["dari"] == aku:
                try:
                    self.conn.send({"t": "file", "n": r["n"], "isi": baca_file(r["n"])})
                except OSError:
                    pass
        self.conn.send({"t": "selesai_kirim", "ending": list(self.game.settings.get("endings", []))})
        self.conn.flush()
        self.terkirim = True

    # ------------------------------------------------------------ jalan
    def update(self):
        super().update()
        g = self.game
        inp = self.inp
        m = self.mode
        if m == "ekspor":
            if inp.p(BACK) or inp.p(CONFIRM):
                self.mode = "menu"
            return
        if m == "pilih_file":
            v = self.pilih(self.menu_items())
            if inp.p(BACK) or v == "back":
                self.mode = "menu"
                self.i = 2
            elif v is not None:
                self.file_data = self.files[v][1]
                self.man_lain = manifest_file(self.file_data)
                self.peran = "tamu"                      # file = "tuan rumah" yang mengirim
                self.plan = rencana(self.man_lain, manifest(g.settings))
                self.mode = "rencana_file"
            return
        if m == "rencana_file":
            if inp.p(BACK):
                self.mode = "menu"
                return
            if inp.p(CONFIRM):
                self.hasil = []
                for r in self.plan:
                    if r["dari"] == "host":
                        ok = tulis_file(r["n"], self.file_data["profil"][str(r["n"])])
                        self.hasil.append(f"Profil {r['n']}: dimuat ({ket_meta(r['meta'])})" if ok else
                                          f"Profil {r['n']}: GAGAL dimuat")
                baru = gabung_ending(g.settings, self.file_data.get("ending", []))
                if baru:
                    self.hasil.append(f"Galeri ending: +{baru} ending")
                if not self.hasil:
                    self.hasil.append("Simpanan di perangkat ini sudah sama atau lebih baru. Tidak ada yang diganti.")
                self.mode = "beres"
                self.sfx.play("win")
            return
        if m in ("menu", "beres", "gagal"):
            if inp.p(BACK):
                self.keluar()
                return
            if m != "menu":
                if inp.p(CONFIRM):
                    self.keluar()
                return
            v = self.pilih(self.menu_items())
            if v == "back":
                self.keluar()
            elif v == "ekspor":
                self.ekspor_path = ekspor(g.settings)
                if not self.ekspor_path:
                    self.gagal("File tidak bisa ditulis. Cek ruang penyimpanan.")
                    return
                self.mode = "ekspor"
                self.sfx.play("win")
                if not engine.ANDROID:
                    try:
                        os.startfile(os.path.dirname(self.ekspor_path[0]))      # buka folder di Explorer
                    except (AttributeError, OSError):
                        pass
            elif v == "impor":
                self.files = cari_file()
                if not self.files:
                    self.gagal("Belum ada file " + FILE_AWAL + "-....json di folder Manjing / Download.")
                    return
                self.mode = "pilih_file"
                self.i = 0
            elif v == "host":
                self.host = net.Host(nama_perangkat(), TCP_PORT, BEACON_PORT, MAGIC, SYNC_VER)
                self.peran = "host"
                self.mode = "host"
                if self.host.error:
                    self.gagal(self.host.error)
            elif v == "cari":
                self.finder = net.Finder(BEACON_PORT, MAGIC, SYNC_VER)
                self.peran = "tamu"
                self.mode = "cari"
                self.i = 0
            return
        if inp.p(BACK) and m not in ("kirim",):
            self.tutup()
            self.mode = "menu"
            self.i = 0
            return
        if m == "host":
            conn = self.host.poll()
            if self.host.error:
                self.gagal(self.host.error)
                return
            if conn:
                self.conn = conn
                for msg in conn.recv():
                    if msg.get("t") == "halo":
                        if msg.get("v") != SYNC_VER:
                            self.gagal("Versi fitur sinkron di perangkat lain beda. Perbarui keduanya.")
                            return
                        self.man_lain = msg["man"]
                        man_aku = manifest(g.settings)
                        self.plan = rencana(man_aku, self.man_lain)
                        conn.send({"t": "rencana", "plan": self.plan, "man": man_aku})
                        conn.flush()
                        self.mode = "rencana"
                if conn.closed and self.mode == "host":
                    self.gagal("Perangkat lain memutus sambungan.")
        elif m == "cari":
            v = self.pilih(self.menu_items())
            if v == "back":
                self.tutup()
                self.mode = "menu"
            elif v == "ketik":
                self.mode = "ketik"
            elif v:
                self.mulai_sambung(v)
        elif m == "ketik":
            for ch in inp.chars:
                if (ch.isdigit() or ch == ".") and len(self.ip) < 15:
                    self.ip += ch
            if inp.p(pygame.K_BACKSPACE):
                self.ip = self.ip[:-1]
            if inp.p(pygame.K_RETURN, pygame.K_KP_ENTER) and self.ip.count(".") == 3:
                self.mulai_sambung(self.ip)
        elif m == "sambung":
            conn = self.ct.poll()
            if self.ct.error:
                self.gagal(self.ct.error)
                return
            if conn:
                self.conn = conn
                if self.wait == 0:
                    conn.send({"t": "halo", "v": SYNC_VER, "man": manifest(g.settings)})
                conn.flush()
                self.wait += 1
                for msg in conn.recv():
                    if msg.get("t") == "rencana":
                        self.plan = msg["plan"]
                        self.man_lain = msg["man"]
                        self.mode = "rencana"
                if conn.closed and self.mode == "sambung":
                    self.gagal("Tuan rumah memutus sambungan.")
                elif self.wait > 60 * 8 and self.mode == "sambung":
                    self.gagal("Tuan rumah tidak membalas.")
        elif m in ("rencana", "kirim"):
            conn = self.conn
            if m == "rencana" and self.peran == "host" and inp.p(CONFIRM):
                conn.send({"t": "mulai"})
                self.mode = "kirim"
                self.kirim_milikku()
            for msg in conn.recv():
                t = msg.get("t")
                if t == "mulai" and not self.terkirim:
                    self.mode = "kirim"
                    self.kirim_milikku()
                elif t == "file":
                    n = int(msg.get("n", 0))
                    r = next((r for r in self.plan if r["n"] == n), None)
                    if r and r["dari"] and r["dari"] != self.peran:
                        ok = tulis_file(n, msg.get("isi", ""))
                        self.hasil.append(f"Profil {n}: diterima ({ket_meta(r['meta'])})" if ok else
                                          f"Profil {n}: GAGAL disimpan")
                elif t == "selesai_kirim":
                    baru = gabung_ending(g.settings, msg.get("ending", []))
                    if baru:
                        self.hasil.append(f"Galeri ending: +{baru} ending dari {self.man_lain['dev']}")
                    self.lain_beres = True
            conn.flush()
            if self.mode == "kirim" and self.terkirim and self.lain_beres:
                for r in self.plan:
                    if r["dari"] == self.peran:
                        self.hasil.append(f"Profil {r['n']}: dikirim ({ket_meta(r['meta'])})")
                if not self.hasil:
                    self.hasil.append("Semua simpanan sudah sama. Tidak ada yang perlu dipindah.")
                self.tutup()
                self.mode = "beres"
                self.sfx.play("win")
            elif conn.closed:
                self.gagal("Sambungan terputus sebelum selesai. Simpanan yang sudah diterima tetap aman.")

    # ------------------------------------------------------------ gambar
    def draw(self, low):
        from scenes import bg_sky, skyline
        bg_sky(low, (22, 24, 58), (96, 62, 110))
        for k in range(26):                                        # bintang berkelip
            x, y = (k * 97) % 320, (k * 53) % 70
            if (self.t // 12 + k) % 5:
                low.set_at((x, y), (230, 230, 255))
        skyline(low, self.t * 0.12, (52, 40, 82), 5, 180, 30, 90)
        skyline(low, self.t * 0.25, (36, 28, 58), 11, 180, 16, 60)

    # --- ilustrasi perangkat
    def gambar_hp(self, scr, cx, cy, nyala):
        pygame.draw.rect(scr, (0, 0, 0), (cx - 40, cy - 70 + 6, 80, 140), border_radius=14)
        pygame.draw.rect(scr, (30, 34, 48), (cx - 40, cy - 70, 80, 140), border_radius=14)
        pygame.draw.rect(scr, (120, 200, 255) if nyala else (60, 80, 110), (cx - 32, cy - 58, 64, 108), border_radius=6)
        pygame.draw.rect(scr, (255, 214, 90), (cx - 14, cy - 30, 28, 34), border_radius=4)     # ikon M kecil
        text(scr, "M", cx, cy - 30, 30, (120, 40, 40), "center", shadow=False)
        pygame.draw.circle(scr, (90, 96, 120), (cx, cy + 60), 4)

    def gambar_pc(self, scr, cx, cy, nyala):
        pygame.draw.rect(scr, (0, 0, 0), (cx - 74, cy - 60 + 6, 148, 100), border_radius=10)
        pygame.draw.rect(scr, (30, 34, 48), (cx - 74, cy - 60, 148, 100), border_radius=10)
        pygame.draw.rect(scr, (120, 200, 255) if nyala else (60, 80, 110), (cx - 64, cy - 51, 128, 80), border_radius=4)
        pygame.draw.rect(scr, (255, 214, 90), (cx - 16, cy - 30, 32, 36), border_radius=4)
        text(scr, "M", cx, cy - 28, 32, (120, 40, 40), "center", shadow=False)
        pygame.draw.rect(scr, (44, 48, 64), (cx - 12, cy + 40, 24, 18))
        pygame.draw.rect(scr, (44, 48, 64), (cx - 46, cy + 56, 92, 10), border_radius=4)

    def gambar_gelombang(self, scr, x0, x1, y, arah, hidup):
        """Titik-titik bergerak di antara dua perangkat (arah: 1 ke kanan, -1 ke kiri, 0 dua arah)."""
        pygame.draw.line(scr, (80, 90, 130), (x0, y), (x1, y), 3)
        if not hidup:
            return
        n = 6
        for k in range(n):
            f = ((self.t * 0.012) + k / n) % 1.0
            for d in ((1, -1) if arah == 0 else (arah,)):
                fx = f if d == 1 else 1 - f
                x = x0 + (x1 - x0) * fx
                pygame.draw.circle(scr, (255, 214, 90) if d == 1 else (120, 220, 160), (int(x), y + (0 if arah else (-6 if d == 1 else 6))), 7)

    def kartu(self, scr, rect, warna=(36, 42, 70)):
        pygame.draw.rect(scr, (0, 0, 0), rect.move(0, 5), border_radius=16)
        pygame.draw.rect(scr, warna, rect, border_radius=16)
        pygame.draw.rect(scr, (255, 214, 90), rect, 3, border_radius=16)

    def lencana(self, scr, x, y, s, warna):
        w = max(90, len(s) * 11 + 26)
        r = pygame.Rect(x, y, w, 34)
        pygame.draw.rect(scr, warna, r, border_radius=17)
        text(scr, s, r.centerx, y + 6, 22, WHITE, "center")
        return r

    def daftar(self, scr, items, y, x0=330, w=620, jarak=58):
        for k, (label, v) in enumerate(items):
            sel = k == self.i
            r = pygame.Rect(x0, y - 6, w, 46)
            pygame.draw.rect(scr, (255, 200, 70) if sel else (48, 56, 90), r, border_radius=12)
            if not sel:
                pygame.draw.rect(scr, (90, 100, 150), r, 2, border_radius=12)
            text(scr, label, r.x + 20, y + 2, 28, (40, 26, 10) if sel else WHITE, shadow=not sel)
            y += jarak

    def draw_ui(self, scr):
        m = self.mode
        text(scr, "SINKRON SIMPANAN", SW // 2, 22, 54, YELLOW, "center")
        aku_hp = engine.ANDROID
        lain = (self.man_lain or {}).get("dev", "Perangkat lain")
        nyambung = m in ("rencana", "kirim", "beres")
        # perangkat: kiri = perangkat ini, kanan = perangkat lain
        (self.gambar_hp if aku_hp else self.gambar_pc)(scr, 190, 190, True)
        text(scr, "Perangkat ini", 190, 272, 24, CREAM, "center")
        kanan_hp = "HP" in lain or (not nyambung and not aku_hp)
        (self.gambar_hp if kanan_hp else self.gambar_pc)(scr, SW - 190, 190, nyambung or m in ("host", "cari", "sambung"))
        text(scr, lain if nyambung else ("HP" if not aku_hp else "PC"), SW - 190, 272, 24, CREAM, "center")
        arah = 0
        if m == "kirim":
            dari = {r["dari"] for r in self.plan if r["dari"]}
            arah = 0 if len(dari) != 1 else (1 if self.peran in dari else -1)
        self.gambar_gelombang(scr, 300, SW - 300, 190, arah, m in ("host", "sambung", "kirim", "cari"))
        status = {"menu": "Pilih cara", "ekspor": "Tersimpan!", "pilih_file": "Pilih file",
                  "rencana_file": "Dari file", "host": "Menunggu" + "." * (1 + (self.t // 20) % 3),
                  "cari": "Mencari...", "ketik": "Ketik IP", "sambung": "Menyambung...", "rencana": "Tersambung",
                  "kirim": "Memindahkan...", "beres": "Selesai!", "gagal": "Gagal"}[m]
        col = {"beres": GREEN, "gagal": RED, "rencana": GREEN}.get(m, CREAM)
        text(scr, status, SW // 2, 150, 32, col, "center")
        box = pygame.Rect(150, 300, SW - 300, 380)
        self.kartu(scr, box)
        cx = SW // 2
        if m == "menu":
            text(scr, "Pindahkan progres HP <-> PC lewat Wi-Fi, atau lewat file.", cx, 316, 26, WHITE, "center")
            text(scr, "Tiap profil diambil dari simpanan yang paling baru. Yang tertimpa dicadangkan.", cx, 346, 22,
                 GREY, "center")
            self.daftar(scr, self.menu_items(), 388, jarak=54)
        elif m == "ekspor":
            text(scr, "Progres disimpan ke file:", cx, 322, 28, WHITE, "center")
            y = 366
            for pth in self.ekspor_path[:2]:
                for ln in engine.wrap(pth, 24, SW - 380)[:2]:
                    text(scr, ln, cx, y, 24, GREEN, "center")
                    y += 30
                y += 8
            if engine.ANDROID:
                tips = ["Ke PC: sambung HP pakai kabel USB, buka folder di atas, salin file-nya,",
                        "lalu di PC pilih  Muat progres dari file.  Bisa juga kirim lewat WA/Drive."]
            else:
                tips = ["Ke HP: salin file ini ke HP (kabel USB ke folder Android/data/io.github.zhqnrf.manjing/files",
                        "atau ke Download/Manjing), lalu di HP pilih  Muat progres dari file."]
            for k, ln in enumerate(tips):
                text(scr, ln, cx, 540 + k * 30, 22, CREAM, "center")
            text(scr, "OK: kembali", cx, 634, 26, YELLOW, "center")
        elif m == "pilih_file":
            text(scr, "Pilih file progres yang mau dimuat (terbaru di atas):", cx, 322, 26, WHITE, "center")
            self.daftar(scr, self.menu_items(), 372, x0=210, w=SW - 420, jarak=50)
        elif m == "host":
            text(scr, "Di perangkat lain pilih  Cari perangkat lain,  atau ketik IP ini:", cx, 330, 26, WHITE, "center")
            y = 380
            for ip in net.local_ips()[:3]:
                r = pygame.Rect(cx - 170, y, 340, 52)
                pygame.draw.rect(scr, (18, 22, 40), r, border_radius=12)
                pygame.draw.rect(scr, GREEN, r, 2, border_radius=12)
                text(scr, ip, cx, y + 8, 40, GREEN, "center")
                y += 64
            if not engine.ANDROID:
                text(scr, "Kalau Windows minta izin firewall, centang 'Private network' lalu Allow.", cx, 640, 22,
                     GREY, "center")
        elif m == "cari":
            items = self.menu_items()
            found = len(items) - 2
            text(scr, f"Ditemukan {found} perangkat" if found else "Mencari tuan rumah di Wi-Fi ini...", cx, 322, 28,
                 CREAM, "center")
            self.daftar(scr, items, 380)
        elif m == "ketik":
            text(scr, "Ketik IP yang tampil di layar tuan rumah, lalu Enter:", cx, 340, 28, WHITE, "center")
            r = pygame.Rect(cx - 230, 400, 460, 76)
            pygame.draw.rect(scr, (10, 12, 24), r, border_radius=14)
            pygame.draw.rect(scr, YELLOW, r, 3, border_radius=14)
            text(scr, self.ip + ("_" if (self.t // 20) % 2 else " "), cx, 414, 50, GREEN, "center")
            text(scr, "Contoh: 192.168.1.5", cx, 500, 24, GREY, "center")
        elif m == "sambung":
            text(scr, "Menyambung ke tuan rumah" + "." * (1 + (self.t // 20) % 3), cx, 460, 36, WHITE, "center")
        elif m == "rencana_file":
            y = 320
            for r in self.plan:
                row = pygame.Rect(180, y, SW - 360, 58)
                pygame.draw.rect(scr, (28, 32, 56), row, border_radius=12)
                pygame.draw.circle(scr, (255, 214, 90), (row.x + 32, row.centery), 20)
                text(scr, str(r["n"]), row.x + 32, row.centery - 14, 30, (60, 30, 10), "center", shadow=False)
                text(scr, ket_meta(r["meta"]), row.x + 66, row.y + 15, 28, WHITE)
                if r["dari"] == "host":
                    self.lencana(scr, row.right - 262, row.y + 12, "<<  dimuat dari file", (58, 158, 92))
                elif r["dari"] is None:
                    self.lencana(scr, row.right - 262, row.y + 12, "sudah sama", (80, 84, 104))
                else:
                    self.lencana(scr, row.right - 262, row.y + 12, "punyamu lebih baru", (110, 116, 140))
                y += 70
            if not self.plan:
                text(scr, "File ini tidak berisi profil.", cx, 420, 30, WHITE, "center")
            text(scr, "OK: muat sekarang      Kembali: batal", cx, 626, 28, YELLOW, "center")
        elif m in ("rencana", "kirim"):
            y = 320
            if not self.plan:
                text(scr, "Kedua perangkat belum punya simpanan.", cx, 420, 30, WHITE, "center")
            for r in self.plan:
                row = pygame.Rect(180, y, SW - 360, 58)
                pygame.draw.rect(scr, (28, 32, 56), row, border_radius=12)
                pygame.draw.circle(scr, (255, 214, 90), (row.x + 32, row.centery), 20)
                text(scr, str(r["n"]), row.x + 32, row.centery - 14, 30, (60, 30, 10), "center", shadow=False)
                text(scr, ket_meta(r["meta"]), row.x + 66, row.y + 15, 28, WHITE)
                if r["dari"] is None:
                    self.lencana(scr, row.right - 200, row.y + 12, "sudah sama", (80, 84, 104))
                elif r["dari"] == self.peran:
                    self.lencana(scr, row.right - 200, row.y + 12, "kirim  >>", (58, 112, 196))
                else:
                    self.lencana(scr, row.right - 200, row.y + 12, "<<  terima", (58, 158, 92))
                y += 70
            text(scr, "Galeri ending kedua perangkat ikut digabung.", 190, y + 4, 22, CREAM)
            if m == "kirim":
                bar = pygame.Rect(cx - 240, 620, 480, 22)
                pygame.draw.rect(scr, (20, 22, 40), bar, border_radius=11)
                w = int(bar.w * (0.35 + 0.3 * math.sin(self.t * 0.08)))
                pygame.draw.rect(scr, YELLOW, (bar.x, bar.y, w, bar.h), border_radius=11)
            elif self.peran == "host":
                text(scr, "OK: sinkronkan sekarang      Kembali: batal", cx, 626, 28, YELLOW, "center")
            else:
                text(scr, "Menunggu tuan rumah menekan OK...      Kembali: batal", cx, 626, 26, YELLOW, "center")
        elif m == "beres":
            pygame.draw.circle(scr, (58, 158, 92), (cx, 360), 34)
            pygame.draw.lines(scr, WHITE, False, [(cx - 16, 360), (cx - 4, 374), (cx + 18, 346)], 6)
            y = 412
            for s in self.hasil[:5]:
                text(scr, s, cx, y, 26, WHITE, "center")
                y += 36
            text(scr, "OK: kembali ke menu", cx, 630, 26, CREAM, "center")
        elif m == "gagal":
            pygame.draw.circle(scr, (186, 66, 70), (cx, 360), 34)
            pygame.draw.line(scr, WHITE, (cx - 14, 346), (cx + 14, 374), 6)
            pygame.draw.line(scr, WHITE, (cx + 14, 346), (cx - 14, 374), 6)
            for k, ln in enumerate(engine.wrap(self.pesan, 28, SW - 420)[:2]):
                text(scr, ln, cx, 412 + k * 36, 28, WHITE, "center")
            text(scr, "Pastikan HP dan PC di Wi-Fi yang sama, lalu coba lagi.", cx, 500, 24, ORANGE, "center")
            text(scr, "OK: kembali", cx, 630, 26, CREAM, "center")
