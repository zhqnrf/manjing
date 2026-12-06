"""Tombol sentuh di layar (versi Android), bergaya gamepad. Sentuhan jari diubah menjadi tombol keyboard
tiruan (KEYDOWN saat ditekan, KEYUP saat dilepas), jadi semua layar game tetap memakai kode keyboard yang sama.

Tiap layar punya tata letak sendiri (LAYOUT): tombol arah (silang), OK, Kembali, tombol tambahan, dan
"zona kartu" (kartu bernomor milik minigame bisa langsung disentuh). Di layar menu tombolnya kecil dan
menepi supaya tidak menutupi panel. Aktif otomatis di Android; di PC bisa dicoba dengan MANJING_SENTUH=1
(klik kiri mouse = jari)."""
import math
import os

import pygame

from engine import SW, SH, text

ANDROID = bool(os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE"))
AKTIF = ANDROID or os.environ.get("MANJING_SENTUH") == "1"

K = pygame
OK_KEYS = (K.K_RETURN, K.K_e, K.K_SPACE)
BACK_KEYS = (K.K_ESCAPE,)
NUM = [getattr(K, f"K_{i}") for i in range(1, 6)]

# warna tombol (isi RGBA)
HIJAU, MERAH, GELAP = (58, 158, 92, 200), (186, 66, 70, 195), (34, 40, 60, 190)
JINGGA, BIRU, UNGU = (214, 126, 44, 200), (58, 112, 196, 200), (132, 82, 186, 200)

# tata letak: pad = (x, y, jari-jari); ok/back = (x, y, r); tombol = [(id, x, y, r, label, keys, warna)]
MENU = {"pad": (96, 596, 74), "ok": (1196, 606, 50), "back": (1196, 488, 40)}
JALAN = {"pad": (178, 548, 104), "ok": (1184, 614, 66), "back": (1066, 660, 44),
         "atas": [("hp", "HP", (K.K_h,))], "lari": True, "ikut": True}
KARTU = {"pad": None, "ok": (1208, 170, 50), "back": None}
CERITA = {"pad": None, "ok": (1210, 650, 44), "back": None, "tap_ok": True, "ok_label": "Lanjut"}
LAYOUT = {
    "IslandScene": JALAN, "CityScene": JALAN,
    "WarungScene": dict(KARTU, zona=4), "SortirScene": dict(KARTU, zona=4),
    "SambalScene": dict(KARTU, zona=4, pad=(120, 330, 80)),
    "CoffeeScene": dict(KARTU, zona=5, ok=(1204, 440, 56), tombol=[("buang", 1204, 316, 42, "Buang", (K.K_x,), MERAH)]),
    "InterviewScene": dict(MENU, pad=(110, 300, 80), back=None),
    "OjolScene": {"pad": None, "ok": (1196, 650, 46), "back": None,
                  "tombol": [("naik_jalur", 1190, 300, 70, "Atas", (K.K_w,), GELAP),
                             ("turun_jalur", 1190, 476, 70, "Bawah", (K.K_s,), GELAP)]},
    "ParkirScene": {"pad": (150, 560, 96), "ok": (1150, 560, 76), "back": None, "ok_label": "Stop", "ikut": True},
    "RondaScene": {"pad": (170, 550, 100), "ok": (1150, 560, 72), "back": None, "ok_label": "Tangkap", "ikut": True},
    "FishingScene": {"pad": None, "ok": (1140, 560, 90), "back": None, "ok_label": "Tarik"},
    "TimingScene": {"pad": None, "ok": (1140, 560, 90), "back": None, "ok_label": "Tekan"},
    "TypingScene": {"pad": None, "ok": (1208, 170, 50), "back": None},
    "AwasiTimScene": dict(KARTU, zona=4, ok=(1220, 470, 46)),
    "RapatScene": dict(KARTU, zona=3, ok=(1220, 470, 46)),
    "FightScene": {"pad": (178, 548, 104), "ok": None, "back": (1214, 150, 40), "ikut": True,
                   "tombol": [("pukul", 1048, 604, 62, "Pukul", (K.K_f,), JINGGA),
                              ("tendang", 1188, 562, 62, "Tendang", (K.K_g,), BIRU),
                              ("jurus", 1088, 462, 52, "Jurus", (K.K_h,), UNGU),
                              ("lompat", 1212, 432, 48, "Lompat", (K.K_w,), GELAP)]},
    "AduAyamScene": {"pad": (178, 548, 104), "ok": (1214, 150, 40), "back": None, "ikut": True,
                     "tombol": [("patuk", 1060, 600, 64, "Patuk", (K.K_j,), JINGGA),
                                ("taji", 1190, 540, 62, "Taji", (K.K_k,), BIRU),
                                ("kepak", 1080, 460, 54, "Kepak", (K.K_l,), UNGU)]},
    "DialogScene": CERITA, "ResultScene": CERITA, "SkyScene": CERITA, "TransitScene": CERITA,
    "SplashScene": CERITA,
    "DakonScene": {"pad": (150, 600, 80), "ok": (1160, 600, 70), "back": None, "ok_label": "Sebar"},
    "DiskotikScene": {"pad": None, "ok": (1140, 600, 90), "back": None, "ok_label": "Joget",
                      "tombol": [("pulang", 140, 600, 62, "Pulang", (K.K_ESCAPE,), GELAP)]},
    "EndingScene": dict(CERITA, tombol=[("ulang", 1070, 650, 44, "Ulang", (K.K_c,), BIRU)]),
}


class Sentuh:
    def __init__(self):
        self.jari = {}               # id jari -> (x, y) layar game
        self.tahan = set()           # tombol keyboard tiruan yang sedang ditahan
        self.scene_name = ""
        self.ketik = False
        self.ikut = True             # tombol arah ikut jari (muncul di tempat menyentuh)
        self.st = None
        self.pad_jari = None         # jari yang sedang memegang tombol arah mengambang
        self.pad_pusat = None

    # ---------------------------------------------------------------- tata letak
    def layout(self):
        return LAYOUT.get(self.scene_name, MENU)

    def tombol(self):
        """Tombol bulat yang terlihat: (id, x, y, r, label, keys, warna)."""
        lay = self.layout()
        out = []
        if lay.get("ok"):
            x, y, r = lay["ok"]
            out.append(("ok", x, y, r, lay.get("ok_label", "OK"), OK_KEYS, HIJAU))
        if lay.get("back"):
            x, y, r = lay["back"]
            out.append(("kembali", x, y, r, "Kembali", BACK_KEYS, MERAH))
        for i, (bid, lab, keys) in enumerate(lay.get("atas", [])):     # pil kecil di kanan atas
            out.append((bid, SW - 66 - i * 108, 96, 40, lab, keys, GELAP))
        out += lay.get("tombol", [])
        return out

    @staticmethod
    def arah(dx, dy, pr):
        ks = set()
        mati = pr * 0.22
        if math.hypot(dx, dy) >= mati:
            if dx < -mati * 0.8:
                ks.add(K.K_a)
            elif dx > mati * 0.8:
                ks.add(K.K_d)
            if dy < -mati * 0.8:
                ks.add(K.K_w)
            elif dy > mati * 0.8:
                ks.add(K.K_s)
        return ks

    def arah_lari(self, dx, dy, pr):
        """Arah + lari otomatis kalau tombol arah digeser sampai ke tepi (layar jalan-jalan)."""
        ks = self.arah(dx, dy, pr)
        if ks and self.layout().get("lari") and math.hypot(dx, dy) > pr * 0.82:
            ks.add(K.K_LSHIFT)
        return ks

    def mengambang(self):
        """Tombol arah ikut jari hanya di layar bermain; di menu tetap di pojok (sentuhan = pilih menu)."""
        lay = self.layout()
        return self.ikut and bool(lay.get("pad")) and bool(lay.get("ikut"))

    def zona_pad(self, x, y):
        """Daerah tempat tombol arah mengambang boleh muncul: separuh kiri layar (di bawah HUD atas)."""
        return x < SW * 0.45 and y > 140 and not self.kena_tombol(x, y)

    def kena_tombol(self, x, y):
        return any((x - b[1]) ** 2 + (y - b[2]) ** 2 <= (b[3] * 1.25) ** 2 for b in self.tombol())

    def keys_at(self, x, y):
        """Tombol keyboard untuk titik sentuh (x, y) dan apakah titik itu mengenai kontrol."""
        lay = self.layout()
        if lay.get("pad"):
            if self.mengambang():
                if self.zona_pad(x, y):
                    return set(), True
            else:
                px, py, pr = lay["pad"]
                dx, dy = x - px, y - py
                if dx * dx + dy * dy <= (pr * 1.3) ** 2:
                    return self.arah_lari(dx, dy, pr), True
        for b in self.tombol():
            bx, by, r, keys = b[1], b[2], b[3], b[5]
            if (x - bx) ** 2 + (y - by) ** 2 <= (r * 1.25) ** 2:
                return set(keys), True
        n = lay.get("zona")
        if n and y >= 560:                                     # kartu bernomor di bawah layar minigame
            return {NUM[min(n - 1, int(x / (SW / n)))]}, True
        if lay.get("tap_ok"):                                  # layar cerita: sentuh di mana saja = lanjut
            return set(OK_KEYS), True
        return set(), False

    # ---------------------------------------------------------------- event
    def ke_layar(self, fx, fy):
        """Koordinat jari (0..1 dari jendela) -> koordinat layar game, memperhitungkan pita hitam di tepi."""
        try:
            ww, wh = pygame.display.get_window_size()
        except Exception:
            return fx * SW, fy * SH
        s = min(ww / SW, wh / SH)
        ox, oy = (ww - SW * s) / 2, (wh - SH * s) / 2
        return (fx * ww - ox) / s, (fy * wh - oy) / s

    def jari_turun(self, fid, pos):
        """Jari baru menyentuh: di mode mengambang, sentuhan di separuh kiri memunculkan tombol arah."""
        if self.mengambang() and self.pad_jari is None and self.zona_pad(*pos):
            self.pad_jari, self.pad_pusat = fid, pos

    def jari_naik(self, fid):
        self.jari.pop(fid, None)
        if fid == self.pad_jari:
            self.pad_jari = self.pad_pusat = None

    def proses(self, events, scene):
        name = type(scene).__name__ if scene is not None else ""
        if name != self.scene_name:
            self.pad_jari = self.pad_pusat = None
        self.scene_name = name
        g = getattr(scene, "game", None)
        self.st = getattr(g, "state", None)
        self.ikut = bool((getattr(g, "settings", None) or {}).get("pad_ikut", False))
        self.atur_keyboard(scene)
        keep = []
        for e in events:
            t = e.type
            if t in (K.FINGERDOWN, K.FINGERMOTION):
                pos = self.ke_layar(e.x, e.y)
                if t == K.FINGERDOWN:
                    self.jari_turun(e.finger_id, pos)
                self.jari[e.finger_id] = pos
                continue
            if t == K.FINGERUP:
                self.jari_naik(e.finger_id)
                continue
            if t in (K.MOUSEBUTTONDOWN, K.MOUSEBUTTONUP, K.MOUSEMOTION):
                if getattr(e, "touch", False):          # tiruan mouse dari sentuhan: buang bila kena kontrol
                    if self.keys_at(*e.pos)[1]:
                        continue
                elif not ANDROID:                       # uji di PC: klik kiri mouse = satu jari
                    if t == K.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1 and self.keys_at(*e.pos)[1]:
                        self.jari_turun("mouse", e.pos)
                        self.jari["mouse"] = e.pos
                        continue
                    if t == K.MOUSEMOTION and "mouse" in self.jari:
                        self.jari["mouse"] = e.pos
                        continue
                    if t == K.MOUSEBUTTONUP and getattr(e, "button", 1) == 1 and "mouse" in self.jari:
                        self.jari_naik("mouse")
                        continue
            keep.append(e)
        mau = set()
        for fid, (x, y) in self.jari.items():
            if fid == self.pad_jari and self.pad_pusat:
                pr = self.layout()["pad"][2]
                cx, cy = self.pad_pusat
                dx, dy = x - cx, y - cy
                jauh = math.hypot(dx, dy)
                if jauh > pr:                                   # jempol terlalu jauh: tombol arah ikut terseret
                    cx, cy = x - dx / jauh * pr, y - dy / jauh * pr
                    self.pad_pusat = (cx, cy)
                    dx, dy = x - cx, y - cy
                mau |= self.arah_lari(dx, dy, pr)
            else:
                mau |= self.keys_at(x, y)[0]
        for k in sorted(mau - self.tahan):
            keep.append(pygame.event.Event(K.KEYDOWN, key=k, mod=0, unicode="", scancode=0, virtual=True))
        for k in sorted(self.tahan - mau):
            keep.append(pygame.event.Event(K.KEYUP, key=k, mod=0, unicode="", scancode=0, virtual=True))
        self.tahan = mau
        return keep

    def atur_keyboard(self, scene):
        """Layar mengetik (nama, ujian ketik, IP sinkron): munculkan keyboard HP."""
        mau = bool(getattr(scene, "text_input", False))
        if mau == self.ketik:
            return
        self.ketik = mau
        try:
            (pygame.key.start_text_input if mau else pygame.key.stop_text_input)()
        except Exception:
            pass

    # ---------------------------------------------------------------- gambar
    def gambar_pad(self, surf, px, py, pr):
        aktif = self.tahan
        pygame.draw.circle(surf, (0, 0, 0, 55), (px, py + 5), int(pr * 1.08))           # bayangan lembut
        pygame.draw.circle(surf, (16, 20, 32, 120), (px, py), int(pr * 1.05))
        pygame.draw.circle(surf, (255, 255, 255, 40), (px, py), int(pr * 1.05), 2)
        lw, ll = int(pr * 0.62), int(pr * 0.96)                                          # lebar & panjang lengan
        for ang, k in ((-90, K.K_w), (90, K.K_s), (180, K.K_a), (0, K.K_d)):
            a = math.radians(ang)
            ux, uy = math.cos(a), math.sin(a)
            on = k in aktif
            cx, cy = px + ux * ll * 0.55, py + uy * ll * 0.55
            w, h = (lw, int(ll * 0.62)) if ux == 0 or abs(ux) < 0.5 else (int(ll * 0.62), lw)
            r = pygame.Rect(0, 0, w, h)
            r.center = (int(cx), int(cy + (3 if on else 0)))
            pygame.draw.rect(surf, (255, 196, 64, 215) if on else (44, 52, 74, 210), r, border_radius=10)
            pygame.draw.rect(surf, (255, 255, 255, 90 if on else 55), r, 2, border_radius=10)
            tx, ty = r.centerx + ux * 6, r.centery + uy * 6
            s = pr * 0.17
            pts = [(tx + ux * s, ty + uy * s), (tx - ux * s * 0.6 - uy * s, ty - uy * s * 0.6 + ux * s),
                   (tx - ux * s * 0.6 + uy * s, ty - uy * s * 0.6 - ux * s)]
            pygame.draw.polygon(surf, (40, 30, 10, 230) if on else (235, 238, 245, 210), pts)
        pygame.draw.circle(surf, (44, 52, 74, 220), (px, py), int(lw * 0.5))           # tengah silang
        pygame.draw.circle(surf, (255, 255, 255, 45), (px, py), int(lw * 0.5), 2)

    def gambar_tombol(self, surf, bx, by, r, warna, on, pil=False):
        dy = 3 if on else 0
        isi = tuple(min(255, c + 45) for c in warna[:3]) + (min(255, warna[3] + 30),) if on else warna
        if pil:                                                    # tombol pil (HP, Peta, ...)
            rect = pygame.Rect(0, 0, 96, 46)
            rect.center = (bx, by)
            pygame.draw.rect(surf, (0, 0, 0, 70), rect.move(0, 4), border_radius=23)
            pygame.draw.rect(surf, isi, rect.move(0, dy), border_radius=23)
            pygame.draw.rect(surf, (255, 255, 255, 70), rect.move(0, dy), 2, border_radius=23)
            return
        pygame.draw.circle(surf, (0, 0, 0, 80), (bx, by + 5), r)                         # bayangan
        pygame.draw.circle(surf, isi, (bx, by + dy), r)
        pygame.draw.circle(surf, (255, 255, 255, 46), (bx, by + dy - int(r * 0.18)), int(r * 0.78))  # kilau
        pygame.draw.circle(surf, isi, (bx, by + dy + int(r * 0.06)), int(r * 0.74))
        pygame.draw.circle(surf, (255, 255, 255, 95), (bx, by + dy), r, 3)

    def draw(self, scr):
        """Lapisan bentuk tombol di-cache: dibuat ulang hanya bila tampilannya berubah (tekan, geser
        joystick, ganti layout), lalu yang di-blit hanya kotak yang berisi tombol (bukan layar penuh)."""
        lay = self.layout()
        pp = self.pad_pusat
        kunci = repr((lay, self.tombol(), sorted(self.tahan), self.mengambang(),
                      (int(pp[0]), int(pp[1])) if pp else None))
        if kunci != getattr(self, "_kunci", None):
            surf = pygame.Surface((SW, SH), pygame.SRCALPHA)
            self.gambar_bentuk(surf, lay)
            r = surf.get_bounding_rect()
            self._lapis = (surf.subsurface(r).copy(), r.topleft) if r.w and r.h else None
            self._kunci = kunci
        if self._lapis is not None:
            scr.blit(*self._lapis)
        self.gambar_label(scr, lay)

    def gambar_bentuk(self, surf, lay):
        aktif = self.tahan
        if lay.get("pad"):
            px, py, pr = lay["pad"]
            if self.mengambang() and self.pad_pusat:
                self.gambar_pad(surf, int(self.pad_pusat[0]), int(self.pad_pusat[1]), pr)
            elif self.mengambang():                             # belum disentuh: penanda samar di pojok
                bayang = pygame.Surface((SW, SH), pygame.SRCALPHA)
                self.gambar_pad(bayang, px, py, pr)
                bayang.set_alpha(95)
                surf.blit(bayang, (0, 0))
            else:
                self.gambar_pad(surf, px, py, pr)
        atas = {b[0] for b in lay.get("atas", [])}
        for bid, bx, by, r, lab, keys, warna in self.tombol():
            on = any(k in aktif for k in keys)
            self.gambar_tombol(surf, bx, by, r, warna, on, pil=bid in atas)
            if bid == "hp":
                self.ikon_hp(surf, bx, by + (3 if on else 0))
        n = lay.get("zona")
        if n:                                                  # sorot kartu yang sedang disentuh
            w = SW / n
            for i in range(n):
                if NUM[i] in aktif:
                    pygame.draw.rect(surf, (255, 220, 90, 70), (int(i * w), 560, int(w), SH - 560), border_radius=12)

    @staticmethod
    def ikon_hp(surf, cx, cy):
        """Ikon ponsel kecil (pengganti tulisan HP)."""
        badan = pygame.Rect(0, 0, 22, 34)
        badan.center = (cx, cy)
        pygame.draw.rect(surf, (240, 242, 248, 240), badan, border_radius=5)
        layar = badan.inflate(-6, -12).move(0, -1)
        pygame.draw.rect(surf, (52, 108, 190, 255), layar, border_radius=2)
        pygame.draw.line(surf, (150, 200, 255, 255), (layar.left + 3, layar.top + 4), (layar.right - 4, layar.top + 4), 2)
        pygame.draw.line(surf, (150, 200, 255, 255), (layar.left + 3, layar.top + 9), (layar.right - 6, layar.top + 9), 2)
        pygame.draw.circle(surf, (52, 60, 80, 255), (cx, badan.bottom - 4), 2)
        pygame.draw.line(surf, (52, 60, 80, 255), (cx - 3, badan.top + 2), (cx + 3, badan.top + 2), 1)

    def gambar_label(self, scr, lay):
        aktif = self.tahan
        atas = {b[0] for b in lay.get("atas", [])}
        for bid, bx, by, r, lab, keys, warna in self.tombol():
            on = any(k in aktif for k in keys)
            besar = 30 if r >= 60 else (24 if r >= 44 or bid in atas else 20)
            if bid != "hp":                                            # HP: ikon, bukan tulisan
                text(scr, lab, bx, by - besar // 2 - 2 + (3 if on else 0), besar, (255, 255, 255), "center")
            if bid == "hp" and getattr(self, "st", None):             # lencana pesan belum dibaca
                try:
                    import phone
                    n = phone.unread(self.st)
                except Exception:
                    n = 0
                if n:
                    pygame.draw.circle(scr, (235, 60, 60), (bx + 40, by - 18), 14)
                    pygame.draw.circle(scr, (255, 255, 255), (bx + 40, by - 18), 14, 2)
                    text(scr, str(min(9, n)), bx + 40, by - 29, 22, (255, 255, 255), "center", shadow=False)


SENTUH = Sentuh() if AKTIF else None
