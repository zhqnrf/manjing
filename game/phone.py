"""HP sungguhan: layar beranda dengan aplikasi (Chat, Telepon, Dompet, Misi, Peta, Galeri, Musik, Setelan).

Dibuka dengan H di dunia terbuka sejak awal permainan. Phone(scene) adalah lapisan di atas dunia:
update(inp, sfx) -> True kalau HP ditutup; draw(scr)."""
import random

import pygame

from engine import SW, SH, WHITE, GREY, CREAM, YELLOW, GREEN, RED, wrap, rupiah, font
from engine import text as _text


def text(s, msg, x, y, size, col, align="left", shadow=None):
    """Teks di layar HP: tulisan gelap di latar terang tanpa bayangan (supaya tajam)."""
    if shadow is None:
        shadow = sum(col[:3]) > 640
    return _text(s, msg, x, y, size, col, align, shadow=shadow)

PW, PH = 400, 690
X0, Y0 = SW - PW - 24, (SH - PH) // 2          # di pojok kanan, seperti dipegang
SX, SY, SWD, SHT = X0 + 14, Y0 + 14, PW - 28, PH - 28        # layar
OUT = (12, 12, 18)

APPS = [  # id, label, warna, glyph
    ("chat", "Chat", (40, 190, 100), "chat"), ("telp", "Telepon", (60, 140, 240), "telp"),
    ("dompet", "Dompet", (250, 150, 40), "dompet"), ("misi", "Misi", (150, 100, 230), "misi"),
    ("peta", "Peta", (230, 70, 80), "peta"), ("galeri", "Galeri", (240, 110, 170), "galeri"),
    ("musik", "Musik", (30, 30, 40), "musik"), ("setelan", "Setelan", (120, 130, 150), "setelan"),
]
CLOCK = {0: "07:15", 1: "12:30", 2: "16:45", 3: "21:10"}
WALL = {0: ((120, 190, 250), (250, 220, 170)), 1: ((70, 150, 240), (170, 220, 250)),
        2: ((120, 70, 150), (250, 150, 90)), 3: ((14, 18, 50), (60, 50, 110))}

# ------------------------------------------------------------------ obrolan per kontak
CHAT = {
    "Ibu": [("Bu, aku sudah makan kok.", ["Alhamdulillah. Jangan telat makan ya, Nak. Lambungmu itu lemah.",
                                         "Makan apa? Jangan mi instan terus. Ibu tahu kamu.",
                                         "Syukurlah. Ibu tadi masak lodeh, keingat kamu."]),
            ("Kangen masakan Ibu.", ["Nanti kalau pulang Ibu masakin sambal teri yang banyak.",
                                     "Ibu juga kangen. Rumah sepi nggak ada yang rebutan tempe.",
                                     "Sabar ya, Nak. Doa Ibu nggak pernah putus."]),
            ("Doain aku ya, Bu.", ["Tiap habis salat Ibu sebut namamu, Nak. Tiap kali.",
                                   "Ibu doakan dimudahkan. Yang penting jujur, ya.",
                                   "Pasti, Nak. Kamu anak baik. Allah tahu itu."])],
    "Dinda": [("Gimana sekolahmu, Din?", ["Dapat 95 di ulangan IPA, Kak! Hehe.",
                                          "Capek, Kak. Tapi Dinda semangat kok!",
                                          "Bu guru nanya Kakak kerja di mana. Dinda bilang di kota besar!"]),
              ("Jagain Ibu, ya.", ["Siap, Kak! Dinda bantuin Ibu jualan tiap pulang sekolah.",
                                   "Ibu sering lihatin foto Kakak, terus senyum sendiri.",
                                   "Iya Kak. Kakak juga jaga diri ya."]),
              ("Mau oleh-oleh apa?", ["Gantungan kunci Monas! Eh, apa aja deh, Kak.",
                                      "Buku gambar sama pensil warna yang 24 warna, Kak!",
                                      "Kakak pulang aja udah jadi oleh-oleh. Eaaa."])],
    "Bayu": [("Bay, lagi apa?", ["Benerin perahu Pak Darmo. Mesinnya ngambek lagi.",
                                 "Nganter Mamak ke puskesmas. Gula darahnya turun, alhamdulillah.",
                                 "Mancing. Dapat wader tiga. Kamu nggak dapat apa-apa. Hahaha."]),
             ("Kangen kampung.", ["Pulang lah sesekali. Kursi di warung Mbok Darmi masih kosong satu.",
                                  "Sini aku kirimin suara jangkrik. Krik krik.",
                                  "Kampung juga kangen kamu, bro."]),
             ("Bakso nanti ya.", ["INGAT. Mangkok gede. Dua porsi.", "Aku tagih sampai akhirat.",
                                  "Tambah es teh. Jangan pelit."])],
    "Dimas": [("Mas, ada info kerja?", ["Cek Pusat Karir pagi-pagi, sebelum ramai. HRD suka yang datang awal.",
                                        "Bawa CV yang rapi. Fotokopi Berkah bisa bikinin.",
                                        "Kursus dulu biar skill naik. Banyak lowongan minta skill 3 ke atas."]),
              ("Makasih bantuannya, Mas.", ["Santai, bro. Dulu aku juga dibantu orang.",
                                            "Nanti kalau sukses, bantu anak kampung lain ya.",
                                            "Traktir kopi aja kapan-kapan."])],
}
GENERIC = [("Halo, apa kabar?", ["Baik! Kamu gimana di sana?", "Alhamdulillah sehat. Tumben chat, hehe.",
                                 "Baik-baik. Lagi santai nih."]),
           ("Lagi sibuk?", ["Lumayan, tapi buat kamu selalu ada waktu.", "Barusan selesai kerja. Kenapa?",
                            "Nggak kok. Ada apa?"]),
           ("Makasih ya.", ["Sama-sama!", "Santai aja.", "Iya, semangat terus ya!"])]
RANI_LINES = ["Aku lihat cincin di mal, 8 juta. Kode keras, ya.",
              "Kamu tuh baik. Tapi baik aja nggak cukup buat nikah, Sayang.",
              "Aku juga capek, tahu. Tiap hari Mama bandingin aku sama sepupuku yang udah nikah."]


def contacts(st):
    f = st["flags"]
    mq = st.get("mq", 0)
    out = ["Ibu", "Dinda"]
    if f.get("bayu_met"):
        out.append("Bayu")
    if mq >= 3:
        out.append("Dimas")
    if mq in (9, 10) or any(m[1] == "Rani" for m in st.get("phone", [])):
        out.append("Rani")
    if mq >= 12:
        out.append("Laras")
    for m in st.get("phone", []):                     # pengirim pesan lain
        if m[1] not in out:
            out.append(m[1])
    return out


def thread(st, who):
    """Pesan masuk (st['phone']) + obrolan dua arah (st['chat']) untuk satu kontak, urut waktu."""
    items = [(m[0], i * 2, False, m[2]) for i, m in enumerate(st.get("phone", [])) if m[1] == who]
    for j, (day, mine, txt) in enumerate(st.get("chat", {}).get(who, [])):
        items.append((day, 10000 + j, mine, txt))
    items.sort(key=lambda it: (it[0], it[1]))
    return [(mine, txt, day) for day, _, mine, txt in items]


def unread(st):
    return max(0, len(st.get("phone", [])) - st.get("phone_seen", 0))


# ------------------------------------------------------------------ ikon aplikasi
def glyph(s, kind, r):
    c = (255, 255, 255)
    cx, cy = r.center
    if kind == "chat":
        pygame.draw.ellipse(s, c, (cx - 18, cy - 14, 36, 26))
        pygame.draw.polygon(s, c, [(cx - 10, cy + 8), (cx - 16, cy + 18), (cx - 2, cy + 10)])
    elif kind == "telp":
        pygame.draw.arc(s, c, (cx - 16, cy - 18, 32, 36), 2.2, 4.9, 8)
        pygame.draw.circle(s, c, (cx - 6, cy - 15), 6)
        pygame.draw.circle(s, c, (cx + 3, cy + 15), 6)
    elif kind == "dompet":
        pygame.draw.rect(s, c, (cx - 18, cy - 12, 36, 26), border_radius=6)
        pygame.draw.rect(s, (250, 150, 40), (cx + 4, cy - 4, 14, 10), border_radius=4)
        pygame.draw.circle(s, c, (cx + 10, cy + 1), 2)
    elif kind == "misi":
        pygame.draw.rect(s, c, (cx - 15, cy - 18, 30, 36), border_radius=5)
        for k in range(3):
            pygame.draw.line(s, (150, 100, 230), (cx - 8, cy - 8 + k * 9), (cx + 9, cy - 8 + k * 9), 3)
    elif kind == "peta":
        pygame.draw.circle(s, c, (cx, cy - 6), 12)
        pygame.draw.polygon(s, c, [(cx - 11, cy - 1), (cx + 11, cy - 1), (cx, cy + 18)])
        pygame.draw.circle(s, (230, 70, 80), (cx, cy - 6), 5)
    elif kind == "galeri":
        pygame.draw.rect(s, c, (cx - 18, cy - 14, 36, 28), border_radius=5)
        pygame.draw.polygon(s, (240, 110, 170), [(cx - 14, cy + 10), (cx - 3, cy - 4), (cx + 5, cy + 6),
                                                 (cx + 9, cy + 1), (cx + 15, cy + 10)])
        pygame.draw.circle(s, (250, 210, 90), (cx + 8, cy - 6), 4)
    elif kind == "musik":
        pygame.draw.ellipse(s, (255, 90, 120), (cx - 14, cy + 4, 12, 10))
        pygame.draw.ellipse(s, (90, 200, 255), (cx + 4, cy + 1, 12, 10))
        pygame.draw.line(s, c, (cx - 3, cy + 9), (cx - 3, cy - 14), 3)
        pygame.draw.line(s, c, (cx + 15, cy + 6), (cx + 15, cy - 17), 3)
        pygame.draw.line(s, c, (cx - 3, cy - 14), (cx + 15, cy - 17), 5)
    elif kind == "setelan":
        pygame.draw.circle(s, c, (cx, cy), 15)
        for k in range(8):
            import math
            a = k * math.pi / 4
            pygame.draw.circle(s, c, (int(cx + math.cos(a) * 16), int(cy + math.sin(a) * 16)), 5)
        pygame.draw.circle(s, (120, 130, 150), (cx, cy), 7)


_icons = {}


def icon(kind, col):
    key = (kind, col)
    if key not in _icons:
        s = pygame.Surface((64, 64), pygame.SRCALPHA)
        top = tuple(min(255, v + 40) for v in col)
        for y in range(64):
            k = y / 63
            pygame.draw.line(s, tuple(int(top[i] + (col[i] - top[i]) * k) for i in range(3)), (0, y), (63, y))
        m = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), (0, 0, 64, 64), border_radius=16)
        s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        glyph(s, kind, pygame.Rect(0, 0, 64, 64))
        _icons[key] = s
    return _icons[key]


_av = {}


def avatar(name, size=44):
    key = (name, size)
    if key not in _av:
        import portrait
        img = portrait.get(name, "senyum")
        img = pygame.transform.smoothscale(img, (size, size))
        m = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(m, (255, 255, 255, 255), (size // 2, size // 2), size // 2)
        out = img.convert_alpha() if pygame.display.get_surface() else img
        out = out.copy()
        out.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        _av[key] = out
    return _av[key]


# ------------------------------------------------------------------ HP
class Phone:
    def __init__(self, scene):
        self.scene = scene
        self.st = scene.st
        self.app = None           # None = beranda
        self.i = 0                # pilihan di beranda / daftar
        self.t = 0
        self.open_t = 0
        self.closing = 0
        self.who = None           # kontak chat yang dibuka
        self.compose = None       # indeks pilihan balasan (None = tidak sedang menulis)
        self.typing = 0           # hitung mundur "sedang mengetik..."
        self.pending = None       # (kontak, balasan)
        self.after = None         # aksi setelah HP ditutup
        self.toast = None
        scene.sfx.play("page")

    # ------------------------------------------------------------ aksi
    def close(self, after=None):
        if not self.closing:
            self.closing = 1
            self.after = after
            self.scene.sfx.play("back")

    def items(self):
        """Isi daftar aplikasi yang sedang dibuka: list (label, nilai, aktif)."""
        st = self.st
        if self.app == "chat" and self.who is None:
            return [(c, c, True) for c in contacts(st)]
        if self.app == "telp":
            out = [("Ibu", "Ibu", True), ("Dinda", "Dinda", True)]
            if st["flags"].get("bayu_met"):
                out.append(("Bayu", "Bayu", True))
            return out
        if self.app == "dompet":
            import saga
            m = saga.hp_menu(self.scene)
            self._dompet_menu = m
            return [(lab, v, en) for lab, v, en in m.options if v not in ("telepon", "rani", "laras", "no")]
        if self.app == "musik":
            from engine import TRACKS
            return [("Otomatis (ikut tempat)", "auto", True)] + [(t, k, True) for k, t in TRACKS]
        return []

    def update(self, inp, sfx):
        self.t += 1
        self.open_t = min(14, self.open_t + 1)
        if self.toast:
            self.toast[1] -= 1
            if self.toast[1] <= 0:
                self.toast = None
        if self.closing:
            self.closing += 1
            if self.closing > 10:
                if self.after:
                    self.after()
                return True
            return False
        if self.typing:
            self.typing -= 1
            if self.typing == 0 and self.pending:
                who, rep = self.pending
                self.pending = None
                self.st.setdefault("chat", {}).setdefault(who, []).append([self.st["day"], False, rep])
                sfx.play("blip")
        up = inp.p(pygame.K_UP, pygame.K_w)
        down = inp.p(pygame.K_DOWN, pygame.K_s)
        left = inp.p(pygame.K_LEFT, pygame.K_a)
        right = inp.p(pygame.K_RIGHT, pygame.K_d)
        ok = inp.p(pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_KP_ENTER)
        back = inp.p(pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_q)
        if inp.p(pygame.K_h):
            self.close()
            return False
        # ---- beranda
        if self.app is None:
            n = len(APPS)
            if left or right or up or down:
                self.i = (self.i + (1 if right else -1 if left else 4 if down else -4)) % n
                sfx.play("move")
            elif ok:
                self.open_app(APPS[self.i][0])
            elif back:
                self.close()
            return False
        # ---- obrolan terbuka
        if self.app == "chat" and self.who is not None:
            opts = self.reply_opts()
            if self.compose is not None:
                if up or down:
                    self.compose = (self.compose + (1 if down else -1)) % len(opts)
                    sfx.play("move")
                elif ok and opts:
                    self.send(opts[self.compose])
                    self.compose = None
                elif back:
                    self.compose = None
                    sfx.play("back")
                return False
            if ok and not self.typing:
                if opts:
                    self.compose = 0
                    sfx.play("select")
                else:
                    sfx.play("bad")
                    self.toast = ["Belum ada yang bisa dibalas.", 90]
            elif back:
                self.who = None
                sfx.play("back")
            return False
        # ---- aplikasi berupa daftar
        rows = self.items()
        if rows:
            if up or down:
                self.i = (self.i + (1 if down else -1)) % len(rows)
                sfx.play("move")
            elif ok:
                lab, v, en = rows[self.i]
                if not en:
                    sfx.play("bad")
                else:
                    self.pick(v)
                    return False
        if back:
            self.app = None
            self.i = [a[0] for a in APPS].index(self._last_app) if getattr(self, "_last_app", None) else 0
            sfx.play("back")
        return False

    def open_app(self, app):
        sc = self.scene
        sfx = sc.sfx
        sfx.play("select")
        self._last_app = app
        if app == "peta":
            import island
            self.close(lambda: setattr(sc, "bigmap", island.BigIslandMap(sc)))
            return
        if app == "setelan":
            from scenes import SettingsScene
            from city import CityScene
            from engine import save_game
            save_game(self.st)
            g = sc.game
            self.close(lambda: g.change(SettingsScene(g, back=lambda: g.change(CityScene(g)))))
            return
        self.app = app
        self.i = 0
        self.who = None
        if app == "chat":
            self.st["phone_seen"] = len(self.st.get("phone", []))

    def pick(self, v):
        sc = self.scene
        st = self.st
        if self.app == "chat":
            self.who = v
            self.compose = None
            sc.sfx.play("select")
        elif self.app == "telp":
            self.close(lambda: self.call(v))
        elif self.app == "dompet":
            m = self._dompet_menu
            self.close(lambda: m.on_pick(v))
        elif self.app == "musik":
            sc.game.settings["lagu"] = v
            sc.game.apply_settings()
            from engine import save_settings
            save_settings(sc.game.settings)
            sc.sfx.play("toggle")

    def call(self, who):
        sc = self.scene
        st = self.st
        ring = [("", "Tuut... tuut...")]
        if who == "Ibu":
            import ibu
            sc.say(ring + [("Ibu", "Halo? Assalamualaikum, Nak?")] + ibu.talk(st))
        elif who == "Bayu":
            import teman
            sc.say(ring + [("Bayu", "[ketawa]Halo! Tumben nelpon. Kangen ya?")] + teman.talk(st))
        else:
            sc.say(ring + [("Dinda", "[ketawa]Kakaaak! Dinda lagi belajar nih. Kakak kapan pulang?"),
                           ("{N}", "[senyum]Secepatnya, Din. Rajin belajar, ya."),
                           ("Dinda", "[senyum]Siap! Dinda sayang Kakak!")])

    def reply_opts(self):
        st = self.st
        f = st["flags"]
        who = self.who
        day = str(st["day"])
        if who in CHAT:
            return [a for a, _ in CHAT[who]]
        if who == "Rani" and st.get("mq", 0) in (9, 10) and not f.get("chat_rani_" + day):
            return ["Lagi apa, Sayang?", "Aku kangen kamu."] + [a for a, _ in GENERIC]
        if who == "Laras" and st.get("mq", 0) >= 12 and not f.get("chat_laras_" + day):
            return ["Kedai ramai hari ini?", "Semangat ya, Laras."] + [a for a, _ in GENERIC]
        return [a for a, _ in GENERIC]          # siapa pun bisa diajak ngobrol duluan

    def send(self, msg):
        st = self.st
        f = st["flags"]
        who = self.who
        day = str(st["day"])
        st.setdefault("chat", {}).setdefault(who, []).append([st["day"], True, msg])
        self.scene.sfx.play("select")
        reply = None
        generic = dict(GENERIC)
        if who not in CHAT and msg in generic:
            reply = random.choice(generic[msg])
        elif who in CHAT:
            pool = dict(CHAT[who])[msg]
            reply = random.choice(pool)
            if who in ("Ibu", "Dinda") and f.get("chat_energi") != day:
                f["chat_energi"] = day
                st["energy"] = min(100, st["energy"] + 5)
                self.toast = ["Hati hangat. Energi +5", 120]
        elif who == "Rani":
            import saga
            f["chat_rani_" + day] = True
            r_ = saga.rel(st)
            r_["rani"] = r_.get("rani", 45) + 2
            reply = random.choice(RANI_LINES)
        elif who == "Laras":
            import saga
            f["chat_laras_" + day] = True
            k = f.get("laras_chat_n", 0)
            f["laras_chat_n"] = k + 1
            r_ = saga.rel(st)
            r_["laras"] = min(100, r_.get("laras", 0) + 6)
            reply = saga.LARAS_CHAT[k] if k < len(saga.LARAS_CHAT) else random.choice([
                "Hari ini kedai ramai! Ada pesanan 50 kotak buat arisan.",
                "Aku baca pesanmu sambil senyum-senyum sendiri, lho.",
                "Nggak apa-apa nggak punya banyak uang. Yang penting jujur dan mau berjuang."])
            self.toast = ["Hati Laras +6", 120]
            sc = self.scene
            self.after = lambda: saga.check_progress(sc)
        if reply:
            self.pending = (who, reply)
            self.typing = 70

    # ------------------------------------------------------------ gambar
    def draw(self, scr):
        k = self.open_t / 14
        if self.closing:
            k = max(0.0, 1 - self.closing / 10)
        ease = 1 - (1 - k) ** 3
        dy = int((1 - ease) * (PH + 40))
        dim = pygame.Surface((SW, SH), pygame.SRCALPHA)
        dim.fill((0, 0, 0, int(70 * ease)))
        scr.blit(dim, (0, 0))
        surf = pygame.Surface((PW, PH), pygame.SRCALPHA)
        self.draw_body(surf)
        scr.blit(surf, (X0, Y0 + dy))

    def draw_body(self, s):
        # bodi & bingkai
        pygame.draw.rect(s, (0, 0, 0, 90), (8, 12, PW - 8, PH - 8), border_radius=52)
        pygame.draw.rect(s, (40, 42, 52), (0, 0, PW - 6, PH - 6), border_radius=52)
        pygame.draw.rect(s, (90, 94, 110), (0, 0, PW - 6, PH - 6), 3, border_radius=52)
        pygame.draw.rect(s, (40, 42, 52), (PW - 8, 140, 6, 70), border_radius=3)        # tombol samping
        pygame.draw.rect(s, (40, 42, 52), (PW - 8, 230, 6, 40), border_radius=3)
        scr = pygame.Surface((SWD - 6, SHT - 6), pygame.SRCALPHA)
        self.draw_screen(scr)
        m = pygame.Surface(scr.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), (0, 0, *scr.get_size()), border_radius=40)
        scr.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        s.blit(scr, (14, 14))
        # kamera berlubang
        pygame.draw.circle(s, (8, 8, 12), ((PW - 6) // 2, 34), 8)
        pygame.draw.circle(s, (40, 50, 80), ((PW - 6) // 2 - 2, 32), 3)

    def draw_screen(self, s):
        st = self.st
        w, h = s.get_size()
        slot = st.get("slot", 0)
        top, bot = WALL.get(slot, WALL[0])
        if self.app is None:
            for y in range(h):
                kk = y / h
                pygame.draw.line(s, tuple(int(top[i] + (bot[i] - top[i]) * kk) for i in range(3)), (0, y), (w, y))
            # bukit kecil di wallpaper
            pygame.draw.ellipse(s, tuple(max(0, v - 60) for v in bot), (-80, h - 260, 300, 200))
            pygame.draw.ellipse(s, tuple(max(0, v - 90) for v in bot), (120, h - 240, 340, 220))
        else:
            s.fill((244, 245, 250))
        self.status_bar(s, light=self.app is None or slot == 3)
        if self.app is None:
            self.home(s)
        elif self.app == "chat":
            self.chat(s)
        else:
            self.list_app(s)
        # garis beranda
        pygame.draw.rect(s, (255, 255, 255) if self.app is None else (60, 60, 70), (w // 2 - 60, h - 14, 120, 5),
                         border_radius=3)
        if self.toast:
            tw = font(22).size(self.toast[0])[0] + 30
            pygame.draw.rect(s, (30, 30, 40), (w // 2 - tw // 2, h - 80, tw, 36), border_radius=18)
            text(s, self.toast[0], w // 2, h - 74, 22, WHITE, "center")

    def status_bar(self, s, light=True):
        st = self.st
        col = (255, 255, 255) if light and self.app is None else (30, 30, 40)
        w = s.get_width()
        text(s, CLOCK.get(st.get("slot", 0), "07:15"), 26, 14, 22, col)
        for k in range(4):                         # sinyal
            hgt = 4 + k * 3
            pygame.draw.rect(s, col, (w - 104 + k * 6, 30 - hgt, 4, hgt))
        e = st.get("energy", 100)
        pygame.draw.rect(s, col, (w - 70, 18, 32, 14), 2, border_radius=4)
        pygame.draw.rect(s, col, (w - 37, 22, 3, 6))
        fill = (90, 220, 110) if e > 30 else (240, 80, 70)
        pygame.draw.rect(s, fill, (w - 67, 21, int(26 * e / 100), 8), border_radius=2)

    def home(self, s):
        st = self.st
        w, h = s.get_size()
        import world
        text(s, CLOCK.get(st.get("slot", 0), "07:15"), w // 2, 70, 80, WHITE, "center")
        city = world.CITIES.get(st.get("city"), {}).get("name", "")
        text(s, f"Hari ke-{st.get('day', 1)}  |  {city}", w // 2, 156, 24, (240, 240, 250), "center")
        # kartu ringkas: uang & tujuan
        card = pygame.Surface((w - 40, 84), pygame.SRCALPHA)
        pygame.draw.rect(card, (255, 255, 255, 70), (0, 0, w - 40, 84), border_radius=18)
        s.blit(card, (20, 196))
        text(s, f"Saldo  {rupiah(st['money'])}", 38, 208, 24, WHITE)
        import story
        try:
            goal = story.objective(st)
        except Exception:
            goal = ""
        goal = goal if isinstance(goal, str) else (goal[2] if goal and len(goal) > 2 else "")
        for k, line in enumerate(wrap(goal or "-", 20, w - 80)[:2]):
            text(s, line, 38, 238 + k * 20, 20, (250, 246, 220))
        # ikon aplikasi
        gx, gy = 22, h - 300
        cell = (w - 44) // 4
        badge = unread(st)
        for idx, (aid, label, col, gl) in enumerate(APPS):
            cx = gx + (idx % 4) * cell + cell // 2
            cy = gy + (idx // 4) * 110
            sel = idx == self.i
            ic = icon(gl, col)
            if sel:
                bob = int(abs(((self.t // 2) % 12) - 6) / 2)
                pygame.draw.rect(s, (255, 255, 255), (cx - 38, cy - 6 - bob, 76, 76), 3, border_radius=20)
                s.blit(ic, (cx - 32, cy - bob))
            else:
                s.blit(ic, (cx - 32, cy))
            text(s, label, cx, cy + 70, 20, WHITE, "center")
            if aid == "chat" and badge:
                pygame.draw.circle(s, (240, 60, 60), (cx + 28, cy + 4), 12)
                text(s, str(min(9, badge)), cx + 28, cy - 5, 20, WHITE, "center")
        text(s, "Panah: pilih   Enter: buka   Esc/H: tutup", w // 2, h - 40, 18, (240, 240, 250), "center")

    def header(self, s, title, col):
        w = s.get_width()
        pygame.draw.rect(s, col, (0, 0, w, 96))
        self.status_bar(s, light=True)
        text(s, "<", 24, 50, 34, WHITE)
        text(s, title, 54, 52, 30, WHITE)

    def list_app(self, s):
        st = self.st
        w, h = s.get_size()
        meta = {a[0]: a for a in APPS}[self.app]
        self.header(s, meta[1], meta[2])
        y = 110
        if self.app == "dompet":
            debt = st.get("debt", 0)
            pygame.draw.rect(s, (255, 255, 255), (16, y, w - 32, 96), border_radius=16)
            text(s, "Saldo", 32, y + 10, 22, (120, 120, 130))
            text(s, rupiah(st["money"]), 32, y + 34, 40, (30, 30, 40))
            text(s, f"Utang pinjol {rupiah(debt)}" if debt else "Tidak ada utang pinjol", 32, y + 70, 20,
                 (220, 70, 60) if debt else (60, 160, 90))
            y += 112
        if self.app == "misi":
            import saga
            mq = st.get("mq", 0)
            steps = saga.all_main(st)
            text(s, "CERITA UTAMA", 24, y, 22, (150, 100, 230))
            y += 28
            for i, (title, desc) in enumerate(steps):
                if i < mq - 2 or i > mq:
                    continue
                done = i < mq
                text(s, ("v " if done else "> ") + title, 24, y, 22, (150, 150, 160) if done else (30, 30, 40))
                y += 24
                if not done:
                    for line in wrap(desc, 18, w - 60)[:4]:
                        text(s, line, 40, y, 18, (80, 80, 90))
                        y += 20
            y += 10
            text(s, "MISI SAMPINGAN", 24, y, 22, (150, 100, 230))
            y += 28
            import story
            for title, desc, done in story.side_quests(st)[:6]:
                text(s, ("v " if done else "- ") + title, 24, y, 20, (150, 150, 160) if done else (30, 30, 40))
                y += 24
            return
        if self.app == "galeri":
            import hadiah
            got = st.get("galeri", [])
            if not got:
                text(s, "Belum ada foto.", w // 2, 200, 24, (120, 120, 130), "center")
                text(s, "Barang pemberian orang-orang", w // 2, 232, 20, (150, 150, 160), "center")
                text(s, "tersayang akan tersimpan di sini.", w // 2, 254, 20, (150, 150, 160), "center")
                return
            for n, kind in enumerate(got):
                cx = 20 + (n % 2) * ((w - 40) // 2)
                cy = y + (n // 2) * 170
                pygame.draw.rect(s, (255, 255, 255), (cx, cy, (w - 40) // 2 - 10, 160), border_radius=14)
                if kind in hadiah.ART:
                    if kind not in hadiah._cache:
                        hadiah._cache[kind] = hadiah.ART[kind]()
                    img = pygame.transform.smoothscale(hadiah._cache[kind], (150, 110))
                    s.blit(img, (cx + 8, cy + 6))
                for k, line in enumerate(wrap(hadiah.NAMES.get(kind, kind), 16, (w - 40) // 2 - 20)[:2]):
                    text(s, line, cx + ((w - 40) // 2 - 10) // 2, cy + 116 + k * 18, 16, (40, 40, 50), "center")
            return
        rows = self.items()
        if self.app == "musik":
            cur = st and self.scene.game.settings.get("lagu", "auto")
        if self.app == "dompet":
            self.wallet_rows(s, rows, y)
            return
        for n, (lab, v, en) in enumerate(rows):
            sel = n == self.i
            if sel:
                pygame.draw.rect(s, (255, 236, 180), (10, y - 4, w - 20, 52), border_radius=14)
            if self.app == "telp":
                s.blit(avatar(v), (22, y))
                text(s, lab, 80, y + 10, 24, (30, 30, 40))
                pygame.draw.circle(s, (60, 190, 100), (w - 44, y + 22), 16)
                glyph(s, "telp", pygame.Rect(w - 64, y + 2, 40, 40))
            elif self.app == "musik":
                playing = (v == cur)
                text(s, ("> " if playing else "") + lab, 26, y + 12, 22, (230, 60, 110) if playing else (30, 30, 40))
            else:
                lines = wrap(lab, 18, w - 52)[:2]
                for k, line in enumerate(lines):
                    text(s, line, 26, y + (12 if len(lines) == 1 else 4) + k * 21, 18,
                         (30, 30, 40) if en else (170, 170, 180))
            y += 58
        if self.app == "dompet" and not rows:
            text(s, "Belum ada tagihan.", w // 2, y + 20, 22, (120, 120, 130), "center")

    WALLET = {"debt200": ((230, 80, 70), "Rp", "Bayar"), "debtall": ((60, 170, 100), "ok", "Lunasi"),
              "spp": ((70, 130, 230), "buku", "Bayar"), "ibu": ((240, 110, 160), "hati", "Kirim")}

    def wallet_rows(self, s, rows, y):
        w = s.get_width()
        text(s, "TRANSAKSI", 22, y, 18, (130, 130, 145))
        y += 26
        for n, (lab, v, en) in enumerate(rows):
            col, gl, verb = self.WALLET.get(v, ((150, 150, 160), "Rp", "Pilih"))
            title, sub_ = (lab.split(" (", 1) + [""])[:2]
            sub_ = sub_.rstrip(")")
            r = pygame.Rect(14, y, w - 28, 72)
            sel = n == self.i
            pygame.draw.rect(s, (255, 255, 255), r, border_radius=16)
            pygame.draw.rect(s, (255, 196, 80) if sel else (226, 228, 236), r, 3 if sel else 1, border_radius=16)
            cx, cy = r.x + 34, r.centery
            pygame.draw.circle(s, col if en else (200, 200, 208), (cx, cy), 20)
            if gl == "Rp":
                text(s, "Rp", cx, cy - 10, 18, WHITE, "center", shadow=False)
            elif gl == "ok":
                pygame.draw.lines(s, WHITE, False, [(cx - 8, cy), (cx - 2, cy + 6), (cx + 9, cy - 6)], 4)
            elif gl == "buku":
                pygame.draw.rect(s, WHITE, (cx - 10, cy - 8, 9, 16), border_radius=2)
                pygame.draw.rect(s, WHITE, (cx + 1, cy - 8, 9, 16), border_radius=2)
            else:
                pygame.draw.circle(s, WHITE, (cx - 4, cy - 2), 5)
                pygame.draw.circle(s, WHITE, (cx + 4, cy - 2), 5)
                pygame.draw.polygon(s, WHITE, [(cx - 9, cy), (cx + 9, cy), (cx, cy + 9)])
            tl = wrap(title, 18, r.w - 170)[:2]
            for k, line in enumerate(tl):
                text(s, line, r.x + 64, r.y + (14 if sub_ else 22) + k * 20 - (8 if len(tl) > 1 else 0), 18,
                     (30, 30, 40) if en else (150, 150, 160))
            if sub_:
                text(s, sub_, r.x + 64, r.y + 44, 15, (130, 130, 145))
            chip = verb if en else "Saldo kurang"
            cw = font(16).size(chip)[0] + 20
            pygame.draw.rect(s, col if en else (236, 236, 242), (r.right - cw - 12, r.centery - 13, cw, 26),
                             border_radius=13)
            text(s, chip, r.right - cw // 2 - 12, r.centery - 10, 16, WHITE if en else (150, 150, 160), "center",
                 shadow=False)
            y += 82
        if not rows:
            text(s, "Belum ada tagihan.", w // 2, y + 20, 22, (120, 120, 130), "center")

    def chat(self, s):
        st = self.st
        w, h = s.get_size()
        if self.who is None:
            self.header(s, "Chat", (40, 190, 100))
            y = 110
            rows = contacts(st)
            for n, who in enumerate(rows):
                sel = n == self.i
                if sel:
                    pygame.draw.rect(s, (220, 245, 228), (10, y - 4, w - 20, 64), border_radius=14)
                s.blit(avatar(who), (22, y + 2))
                text(s, who, 80, y + 2, 24, (30, 30, 40))
                th = thread(st, who)
                last = th[-1][1] if th else "Ketuk untuk mengobrol"
                last = last if len(last) < 30 else last[:28] + "..."
                text(s, last, 80, y + 30, 18, (120, 120, 130))
                y += 70
            return
        # obrolan
        pygame.draw.rect(s, (236, 229, 221), (0, 0, w, h))
        for yy in range(100, h, 26):                                   # motif latar halus
            for xx in range((yy // 26) % 2 * 20, w, 40):
                pygame.draw.circle(s, (226, 218, 208), (xx, yy), 2)
        pygame.draw.rect(s, (32, 150, 84), (0, 0, w, 114))
        pygame.draw.rect(s, (24, 128, 70), (0, 112, w, 3))
        self.status_bar(s, light=True)
        pygame.draw.lines(s, WHITE, False, [(32, 64), (22, 76), (32, 88)], 4)            # panah kembali
        pygame.draw.circle(s, (255, 255, 255), (68, 76), 25)
        s.blit(avatar(self.who, 46), (45, 53))
        text(s, self.who, 104, 56, 28, WHITE)
        if self.typing:
            dots = "." * (1 + (self.t // 12) % 3)
            text(s, "sedang mengetik" + dots, 104, 86, 18, (200, 250, 214))
        else:
            pygame.draw.circle(s, (120, 240, 140), (110, 96), 5)
            text(s, "online", 120, 86, 18, (200, 250, 214))
        # gelembung dari bawah ke atas
        bottom = h - 86
        bubbles = []
        for mine, txt, day in thread(st, self.who)[-12:]:
            lines = wrap(txt, 20, w - 140)
            bubbles.append((mine, lines))
        if self.typing:
            bubbles.append((False, ["..."]))
        y = bottom
        for mine, lines in reversed(bubbles):
            bh = len(lines) * 24 + 16
            bw = max(font(20).size(l)[0] for l in lines) + 28
            y -= bh + 10
            if y < 124:
                break
            bx = w - bw - 14 if mine else 14
            pygame.draw.rect(s, (215, 250, 200) if mine else (255, 255, 255), (bx, y, bw, bh), border_radius=14)
            for k, l in enumerate(lines):
                text(s, l, bx + 14, y + 8 + k * 24, 20, (30, 30, 40))
        # kotak tulis
        pygame.draw.rect(s, (255, 255, 255), (12, h - 70, w - 24, 46), border_radius=23)
        opts = self.reply_opts()
        hint = "Enter: tulis pesan" if opts else "Tidak bisa membalas sekarang"
        text(s, hint, 30, h - 58, 20, (140, 140, 150))
        pygame.draw.circle(s, (40, 160, 90), (w - 38, h - 47), 18)
        pygame.draw.polygon(s, WHITE, [(w - 46, h - 56), (w - 28, h - 47), (w - 46, h - 38)])
        if self.compose is not None and opts:
            ph = len(opts) * 48 + 20
            pygame.draw.rect(s, (255, 255, 255), (12, h - 80 - ph, w - 24, ph), border_radius=16)
            pygame.draw.rect(s, (200, 200, 210), (12, h - 80 - ph, w - 24, ph), 2, border_radius=16)
            for n, o in enumerate(opts):
                yy = h - 70 - ph + n * 48
                if n == self.compose:
                    pygame.draw.rect(s, (220, 245, 228), (20, yy, w - 40, 42), border_radius=12)
                text(s, o, 34, yy + 10, 20, (30, 30, 40))
