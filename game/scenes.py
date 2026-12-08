"""Scene dasar, menu, dialog, judul, bantuan, ending."""
import os
import math
import random
import pygame

from engine import (font, hp_teks, hilite, pill, W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, BLUE,
                    CONFIRM, BACK, UP, DOWN, LEFT, RIGHT, text, wrap, panel, rupiah, bar,
                    load_game, save_game, delete_save, new_state, list_profiles, DIFFS, PROFILES,
                    save_settings, wipe_all, DEFAULT_SETTINGS)
import sprites as sp
from updater import ANDROID as ANDROID_HP
import data


class Scene:
    def __init__(self, game):
        self.game = game
        self.t = 0

    @property
    def inp(self):
        return self.game.input

    @property
    def sfx(self):
        return self.game.sfx

    @property
    def st(self):
        return self.game.state

    def update(self):
        self.t += 1

    def track(self):
        """Lagu latar adegan ini (None = biarkan lagu sekarang)."""
        return "judul"

    def draw(self, low):
        low.fill(BLACK)

    def draw_ui(self, scr):
        pass


# ------------------------------------------------------------------ menu
class Menu:
    """Menu pilihan. options: list (label, value, enabled)."""

    def __init__(self, title, options, on_pick, on_cancel=None, info=None, width=760):
        self.title = title
        self.options = [o if len(o) == 3 else (o[0], o[1], True) for o in options]
        self.on_pick = on_pick
        self.on_cancel = on_cancel
        self.info = info or []
        self.width = width
        self.i = 0
        self.done = False
        for k, o in enumerate(self.options):
            if o[2]:
                self.i = k
                break

    def update(self, inp, sfx):
        n = len(self.options)
        if inp.p(UP):
            self.i = (self.i - 1) % n
            sfx.play("move")
        elif inp.p(DOWN):
            self.i = (self.i + 1) % n
            sfx.play("move")
        elif inp.p(CONFIRM):
            label, value, ok = self.options[self.i]
            if ok:
                sfx.play("select")
                self.done = True
                self.on_pick(value)
            else:
                sfx.play("bad")
        elif inp.p(BACK) and self.on_cancel is not None:
            sfx.play("back")
            self.done = True
            self.on_cancel()

    def draw(self, scr):
        lines = []
        for s in self.info:
            lines += wrap(s, 28, self.width - 60)
        n = len(self.options)
        muat = max(3, (SH - 70 - 90 - len(lines) * 26) // 40)      # pilihan yang muat di layar; sisanya digulir
        if n > muat:
            atas = getattr(self, "atas", 0)
            if self.i < atas:
                atas = self.i
            elif self.i >= atas + muat:
                atas = self.i - muat + 1
            self.atas = atas = max(0, min(atas, n - muat))
            tampil = range(atas, atas + muat)
        else:
            atas, tampil = 0, range(n)
        h = 90 + len(lines) * 26 + len(tampil) * 40
        x = (SW - self.width) // 2 + getattr(self, "geser", 0)
        y = getattr(self, "top", None) or (SH - h) // 2
        if getattr(self, "bottom", False):
            y = SH - h - 24
        panel(scr, (x, y, self.width, h))
        ts = 40
        while ts > 26 and font(ts).size(hp_teks(gender_tx(self.title)))[0] > self.width - 40:
            ts -= 2
        text(scr, self.title, x + self.width // 2, y + 20 + (40 - ts) // 2, ts, YELLOW, "center")
        pygame.draw.line(scr, (90, 84, 120), (x + 40, y + 60), (x + self.width - 40, y + 60), 2)
        yy = y + 72
        for s in lines:
            text(scr, s, x + 30, yy, 28, CREAM)
            yy += 26
        if lines:
            yy += 8
        y_opsi = yy
        for k in tampil:
            label, value, ok = self.options[k]
            sel = k == self.i
            col = ((30, 20, 30) if sel else WHITE) if ok else (110, 110, 120)
            if sel:
                pill(scr, (x + 18, yy - 4, self.width - 36, 36), (255, 196, 60) if ok else (90, 90, 110))
                if not ok:
                    col = (200, 200, 210)
                ay = yy + 14
                pygame.draw.polygon(scr, col, [(x + 32, ay - 7), (x + 44, ay), (x + 32, ay + 7)])
            badge = getattr(self, "badges", {}).get(k)
            ruang = self.width - 58 - 30 - (font(20).size(badge[0])[0] + 40 if badge else 0)
            ls = 32                                                   # pilihan kepanjangan: huruf mengecil
            lbl = hp_teks(gender_tx(label))
            while ls > 22 and font(ls).size(lbl)[0] > ruang:
                ls -= 2
            if font(ls).size(lbl)[0] > ruang:
                while len(lbl) > 4 and font(ls).size(lbl + "...")[0] > ruang:
                    lbl = lbl[:-1]
                lbl = lbl.rstrip() + "..."
            else:
                lbl = label                                           # teks asli (diubah sekali oleh text())
            text(scr, lbl, x + 58, yy + (32 - ls) // 2, ls, col, shadow=not sel)
            if badge:
                bt, bc = badge
                bw = font(20).size(bt)[0] + 26
                bx = x + self.width - 34 - bw
                pygame.draw.rect(scr, (12, 10, 20), (bx - 2, yy - 1, bw + 4, 32), border_radius=16)
                pygame.draw.rect(scr, bc, (bx, yy + 1, bw, 28), border_radius=14)
                pygame.draw.rect(scr, tuple(min(255, v + 60) for v in bc), (bx + 10, yy + 4, bw - 20, 4), border_radius=2)
                text(scr, bt, bx + bw // 2, yy + 6, 20, WHITE, "center", shadow=False)
            yy += 40
        pr = getattr(self, "pratinjau", None)                        # gambar tambahan di samping (mis. pratinjau baju)
        if pr and self.options:
            pr(scr, self.options[self.i][1], pygame.Rect(x, y, self.width, h))
        if n > len(tampil):                                          # penanda masih ada pilihan di atas/bawah
            cx = x + self.width - 50
            for naik, ada in ((True, atas > 0), (False, atas + len(tampil) < n)):
                if not ada:
                    continue
                if naik:
                    ujung, alas = y_opsi - 2, y_opsi + 14
                else:
                    ujung, alas = y_opsi + len(tampil) * 40 - 8, y_opsi + len(tampil) * 40 - 24
                pygame.draw.polygon(scr, (20, 16, 30), [(cx - 15, alas), (cx + 15, alas), (cx, ujung)])
                pygame.draw.polygon(scr, YELLOW, [(cx - 11, alas + (-1 if naik else 1)), (cx + 11, alas + (-1 if naik else 1)),
                                                  (cx, ujung + (3 if naik else -3))])


# ------------------------------------------------------------ latar cerita
def bg_sky(low, top, bottom):
    for y in range(H):
        k = y / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3))
        pygame.draw.line(low, c, (0, y), (W, y))


def bg_desa(low, t, people=True):
    import latar
    latar.desa(low, t)
    if not people:
        return
    sp.draw_person(low, data.LOOK_IBU, 140, 150, "idle", (t // 30) % 2, 1)
    sp.draw_person(low, data.PLAYER_LOOK, 165, 150, "idle", (t // 30) % 2, -1)


def bg_bus(low, t):
    bg_sky(low, (15, 15, 45), (60, 40, 90))
    for i in range(30):
        x = (i * 53) % W
        y = (i * 37) % 80
        low.set_at((x, y), (230, 230, 255))
    pygame.draw.circle(low, (240, 240, 210), (60, 30), 10)
    off = (t * 2) % 64
    for i in range(7):
        x = i * 64 - off
        pygame.draw.rect(low, (25, 50, 35), (x + 20, 100, 6, 30))
        pygame.draw.circle(low, (30, 70, 45), (x + 23, 96), 14)
    pygame.draw.rect(low, (40, 40, 40), (0, 130, W, 50))
    for i in range(8):
        x = i * 50 - (t * 4) % 50
        pygame.draw.rect(low, (220, 220, 120), (x, 152, 22, 2))
    # bus
    bx = 90
    by = 140 + (1 if (t // 6) % 2 else 0)
    pygame.draw.rect(low, (230, 120, 40), (bx, by - 44, 140, 38))
    pygame.draw.rect(low, (200, 90, 30), (bx, by - 14, 140, 8))
    for i in range(6):
        pygame.draw.rect(low, (255, 230, 150), (bx + 8 + i * 21, by - 38, 16, 12))
    pygame.draw.rect(low, (170, 210, 240), (bx + 126, by - 38, 12, 18))
    pygame.draw.circle(low, (20, 20, 20), (bx + 25, by - 5), 7)
    pygame.draw.circle(low, (20, 20, 20), (bx + 115, by - 5), 7)
    low.set_clip((bx + 50, by - 38, 16, 12))
    sp.draw_person(low, data.PLAYER_LOOK, bx + 57, by + 12, "idle", 0, 1)
    low.set_clip(None)


def skyline(low, offset, color, seed, base, minh, maxh):
    rng = random.Random(seed)
    x = -int(offset) % 400 - 400
    blocks = []
    while x < W + 60:
        w = rng.randint(18, 40)
        h = rng.randint(minh, maxh)
        blocks.append((x, w, h, rng.random()))
        x += w + rng.randint(0, 6)
    for bx, w, h, r in blocks:
        pygame.draw.rect(low, color, (bx, base - h, w, h))
    return blocks


def bg_kota(low, t, people=True):
    import latar
    latar.kota(low, t)
    if not people:
        return
    sp.draw_person(low, data.PLAYER_LOOK, 180, 146, "idle", (t // 30) % 2, -1)
    sp.draw_person(low, data.LOOK_RATNA, 205, 146, "idle", (t // 30) % 2, -1)


BACKGROUNDS = {"desa": bg_desa, "bus": bg_bus, "kota": bg_kota}


def _dim(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def _place(name):
    def draw(low, t, people=True):
        import latar
        getattr(latar, name)(low, t)
    return draw


for _n in ("kedai", "masjid", "kantor", "kos", "kapal", "gedung", "rumah_baru", "juragan", "kontrakan",
           "rs", "makam", "rusak", "penjara", "pasar", "gudang", "dapur", "kafe", "klinik", "balai", "warung"):
    BACKGROUNDS[_n] = _place(_n)

# ---- suasana adegan: ekspresi tokoh yang TIDAK sedang bicara ikut isi cerita
NARASI_SEDIH = ("utang", "penagih", "berlipat", "menangis", "tangis", "terisak", "dijual", "berhenti sekolah",
                "sendirian", "hancur", "jarang pulang", "cicilan", "malu", "tertunduk", "sepi", "kehilangan",
                "dipecat", "kardus", "halte", "tidak boleh", "sunyi", "meninggal", "tergeletak", "pecah", "roboh",
                "menyesal", "gerimis", "tanpa oleh-oleh", "paling murah", "kabar terakhir", "pabrik", "dingin")
NARASI_MARAH = ("membentak", "mendorong", "amarah", "teriak", "menggebrak", "bertengkar", "menggedor")
NARASI_TAKUT = ("sirene", "polisi", "gemetar", "panik")
NARASI_SENANG = ("selamat datang", "lulus", "cabang", "tertawa", "bahagia", "lahir sehat", "merapat", "semanis",
                 "beasiswa", "foto", "akad", "sah!")
EXPR_KE_MOOD = {"marah": "marah", "sedih": "sedih", "nangis": "sedih", "kaget": "takut", "takut": "takut"}
REAKSI = {"marah": "takut", "sedih": "sedih", "takut": "takut"}       # lawan bicara ikut bereaksi


def suasana_teks(t):
    t = (t or "").lower()
    for mood, words in (("senang", NARASI_SENANG), ("marah", NARASI_MARAH), ("takut", NARASI_TAKUT),
                        ("sedih", NARASI_SEDIH)):
        if any(w in t for w in words):
            return mood
    return None


def _over(name):
    def draw(scr, t):
        import latar
        getattr(latar, name)(scr, t)
    return draw


OVERLAYS = {"penjara": _over("penjara_over")}


# ------------------------------------------------------------------ dialog
def text_speed(game):
    return [1, 2, 4][getattr(game, "settings", {}).get("text_speed", 1)]


class DialogScene(Scene):
    BG_TRACK = {"rumah": "drama", "desa": "desa", "pantai": "pulau", "sawah": "desa", "rs": "drama", "makam": "drama", "layat": "drama", "rusak": "drama", "penjara": "drama", "ronda": "drama",
                "ronda_ribut": "drama", "ronda_sunyi": "drama"}

    def track(self):
        if getattr(self, "force_track", None):
            return self.force_track
        try:
            bg = self.lines[self.k][0]
        except (AttributeError, IndexError, TypeError):
            return None
        return self.BG_TRACK.get(bg, "kota")

    """Adegan cerita penuh layar. lines: (latar, pembicara, teks)."""

    def __init__(self, game, lines, on_done):
        super().__init__(game)
        name = (game.state or {}).get("name") or "Yudi"
        import gender
        import portrait
        self.lines = []
        for ln in lines:
            w = gender.tx(ln[1].replace("{N}", name))
            self.lines.append((ln[0], w, portrait.tagged(w, gender.tx(ln[2].replace("{N}", name)))))
        self.acts = [ln[3] if len(ln) > 3 else None for ln in lines]
        self.stage = None
        self.name = name
        self.k = 0
        self.chars = 0
        self.on_done = on_done
        self.finished = False
        self.nada = None            # "sedih" untuk ending buruk: tokoh yang diam ikut murung
        self.foto_mulai = None
        self._barisan = []
        self.enter_line()

    STAGES = ("rumah",)
    # latar -> (x lawan bicara | None, x kamu | None, y kaki). None = tidak hadir (mis. lewat telepon, sudah tiada)
    CAST_BG = {"desa": (140, 165, 150), "kota": (205, 180, 146), "kedai": (206, 128, 150),
               "masjid": (214, 108, 150), "kantor": (236, 98, 150), "kos": (None, 150, 150),
               "kapal": (None, 150, 150), "gedung": (184, 138, 152), "rumah_baru": (196, 128, 152),
               "juragan": (204, 134, 152), "kontrakan": (196, 140, 152), "rs": (218, None, 150),
               "makam": (226, None, 152), "rusak": (190, 150, 150), "penjara": (None, 168, 150),
               "pasar": (200, 142, 152), "gudang": (204, 140, 152), "dapur": (200, 140, 152),
               "kafe": (202, 140, 152), "klinik": (204, 140, 152), "balai": (200, 140, 152),
               "warung": (196, 136, 152)}
    DEFAULT_PARTNER = {"desa": "Ibu", "rs": "Ibu", "kantor": "HRD", "kontrakan": "Bu Wati", "rumah_baru": "Ibu"}
    EXTRAS = {"masjid": [("Pak Kades", 40, 1), ("Ustadz Hasan", 282, -1)],
              "makam": [("Ibu", 94, 1)], "rusak": [("Polisi", 118, 1)]}
    SAD_BG = ("makam", "rs", "rusak", "penjara")

    def partner(self, bg):
        """Lawan bicara yang berdiri di latar: pembicara terdekat (mundur dulu, lalu maju) yang bukan kamu/narator."""
        import world

        def ok(w):
            return w and w != self.name and w in world.LOOKS
        i = self.k
        while i >= 0 and self.lines[i][0] == bg:
            if ok(self.lines[i][1]):
                return self.lines[i][1]
            i -= 1
        i = self.k + 1
        while i < len(self.lines) and self.lines[i][0] == bg:
            if ok(self.lines[i][1]):
                return self.lines[i][1]
            i += 1
        return self.DEFAULT_PARTNER.get(bg)

    def adegan(self):
        """Pengaturan panggung (dict di elemen ke-4 baris) yang berlaku: baris ini atau baris sebelumnya
        di latar yang sama."""
        bg = self.lines[self.k][0]
        i = self.k
        while i >= 0 and self.lines[i][0] == bg:
            if isinstance(self.acts[i], dict):
                return self.acts[i]
            i -= 1
        return {}

    def mood_of(self, nm, adg):
        """Ekspresi tokoh nm di baris ini: pembicara ikut kalimatnya; yang lain bereaksi / ikut suasana."""
        import portrait
        bg, who, msg = self.lines[self.k]
        ex = portrait.auto_expr(who, msg) if who else None
        bicara = EXPR_KE_MOOD.get(ex)
        if nm == who:
            return bicara
        import gender
        md = {(k if k == "{N}" else gender.tx(k)): v for k, v in (adg.get("mood") or {}).items()}
        atur = md.get(nm) or (md.get("{N}") if nm == self.name else None)
        if atur:
            return None if atur == "senang" else atur
        if who and bicara:
            return REAKSI.get(bicara)
        m = suasana_teks(msg) if not who else None
        if not m:
            m = adg.get("suasana")
        if m:
            return None if m == "senang" else m
        if ex in ("ketawa", "senyum"):
            return None
        if self.nada == "sedih" or bg in self.SAD_BG:
            return "sedih"
        return None

    def draw_cast(self, low, bg):
        import world
        ox, px, y = self.CAST_BG[bg]
        adg = self.adegan()
        fr = (self.t // 30) % 2
        self._barisan = []
        if adg.get("tokoh"):                                   # barisan tokoh yang diatur adegan
            names = list(adg["tokoh"])
            if "{N}" not in names and adg.get("aku", True):
                names.insert(min(1, len(names)), "{N}")
            lebar = [20 if n in world.ANAK else 30 for n in names]
            x = adg.get("x", 160) - (sum(lebar) - lebar[0]) / 2
            for k, nm in enumerate(names):
                if k:
                    x += (lebar[k - 1] + lebar[k]) / 2
                import gender
                key = self.name if nm == "{N}" else gender.tx(nm)          # tokoh cewek: Laras -> jodohnya
                base = data.PLAYER_LOOK if nm == "{N}" else world.LOOKS.get(key)
                if base is None:
                    continue
                m = self.mood_of(key, adg)
                look = base | ({"mood": m} if m else {})
                face = 1 if x < adg.get("x", 160) else -1
                if adg.get("foto"):
                    face = 1 if k % 2 == 0 else -1
                anak = nm in world.ANAK
                sp.draw_person(low, look, x, y, "idle", fr, face, scale=1.35 if anak else 2)
                self._barisan.append((x, anak))
            return
        other = self.partner(bg) if ox is not None else None
        for nm, ex, d in self.EXTRAS.get(bg, ()):
            if nm != other and nm in world.LOOKS:
                m = self.mood_of(nm, adg)
                sp.draw_person(low, world.LOOKS[nm] | ({"mood": m} if m else {}), ex, y - 3, "idle", fr, d)
        if other:
            m = self.mood_of(other, adg)
            look = world.LOOKS[other] | ({"mood": m} if m else {})
            face = -1 if px is None or ox > px else 1
            sp.draw_person(low, look, ox, y, "idle", fr, face)
        if px is not None:
            m = self.mood_of(self.name, adg)
            me = data.PLAYER_LOOK | ({"mood": m} if m else {})
            face = 1 if (ox is None or ox > px) else -1
            sp.draw_person(low, me, px, y, "idle", fr, face)
            import aktivitas
            bau = aktivitas.level_bau(self.game.state) if self.game.state else 0
            if bau:
                aktivitas.draw_bau(low, px, y - 50, self.t, bau, 0.45)

    def enter_line(self):
        """Baris baru: jalankan aksi panggung, atau efek kata kunci biasa."""
        bg, who, msg = self.lines[self.k]
        act = self.acts[self.k]
        self.foto_mulai = self.t if isinstance(act, dict) and act.get("foto") else None
        import hadiah
        import portrait
        if msg in portrait.ITEM_OF:
            hadiah.show(portrait.ITEM_OF[msg])
            if self.game.state is not None:
                gal = self.game.state.setdefault("galeri", [])
                if portrait.ITEM_OF[msg] not in gal:
                    gal.append(portrait.ITEM_OF[msg])
        else:
            hadiah.fade()
        if bg in self.STAGES:
            if self.stage is None:
                import panggung
                self.stage = panggung.Stage(self.name)
            self.stage.on_line(who, msg, act if not isinstance(act, dict) else None)
        elif self.k:
            import fx
            fx.on_line(msg)

    def finish(self):
        if not self.finished:
            self.finished = True
            self.on_done()

    def update(self):
        super().update()
        bg, who, msg = self.lines[self.k]
        if self.stage is not None and bg in self.STAGES:
            self.stage.update(self.chars < len(msg))
        if self.chars < len(msg):
            self.chars += text_speed(self.game)
            if self.t % 4 == 0:
                self.sfx.play("blip")
        if self.inp.p(CONFIRM):
            if self.chars < len(msg):
                self.chars = len(msg)
            else:
                self.k += 1
                self.chars = 0
                if self.k >= len(self.lines):
                    self.k = len(self.lines) - 1
                    self.finish()
                else:
                    self.enter_line()
        elif self.inp.p(BACK):
            self.finish()

    def draw(self, low):
        bg = self.lines[self.k][0]
        if self.stage is not None and bg in self.STAGES:
            self.stage.draw(low, self.t)
        elif bg in self.CAST_BG:
            BACKGROUNDS[bg](low, self.t, people=False)
            self.draw_cast(low, bg)
        else:
            BACKGROUNDS.get(bg, bg_kota)(low, self.t)
        low.scroll(0, -30)
        sp.shift_queue(0, -30)
        low.fill(low.get_at((0, H - 31)), (0, H - 30, W, 30))

    def gambar_foto(self, scr):
        if self.foto_mulai is None or not self._barisan:
            return
        dt = self.t - self.foto_mulai
        xs = [x for x, a in self._barisan]
        y0, y1 = 236, 498
        r = pygame.Rect(int(min(xs) * S) - 80, y0, int((max(xs) - min(xs)) * S) + 160, y1 - y0)
        if dt > 10:                                            # bingkai foto (polaroid)
            pygame.draw.rect(scr, (250, 244, 228), r.inflate(28, 28), 14, border_radius=6)
            cap = pygame.Rect(r.x - 14, r.y - 58, r.w + 28, 44)
            pygame.draw.rect(scr, (250, 244, 228), cap, border_top_left_radius=6, border_top_right_radius=6)
            text(scr, f"Keluarga {self.name}  -  Desa Rejoso", cap.centerx, cap.y + 8, 26, (70, 50, 40), "center",
                 shadow=False)
            pygame.draw.rect(scr, (60, 50, 40), r.inflate(30, 30), 2, border_radius=6)
        if dt < 26:                                            # kilat kamera
            fl = pygame.Surface((SW, SH))
            fl.fill((255, 255, 255))
            fl.set_alpha(max(0, 255 - dt * 10))
            scr.blit(fl, (0, 0))
            if dt < 14:
                text(scr, "CEKREK!", SW // 2, 120, 64, (60, 50, 40), "center", shadow=False)

    def draw_ui(self, scr):
        bg, who, msg = self.lines[self.k]
        self.gambar_foto(scr)
        if self.stage is not None and bg in self.STAGES:
            self.stage.draw_over(scr)
        if bg in OVERLAYS:
            OVERLAYS[bg](scr, self.t)
        r = (40, SH - 210, SW - 80, 190)
        panel(scr, r)
        tx = r[0] + 30
        if who:
            import portrait
            import gender
            wt = gender.tx(who)                       # potret ikut nama yang tampil (tokoh cewek: pasangannya)
            w = portrait.draw_box(scr, r[0] + 18, r[1] + r[3] - 12, wt, portrait.auto_expr(who, msg), self.name)
            tx = r[0] + 18 + w + 24
        y = r[1] + 20
        if who:
            text(scr, who, tx, y, 36, YELLOW)
            y += 42
        for line in wrap(msg[: self.chars], 32, r[0] + r[2] - tx - 30):
            text(scr, line, tx, y, 32, WHITE)
            y += 33
        if self.chars >= len(msg) and (self.t // 20) % 2:
            text(scr, "Enter >", r[0] + r[2] - 30, r[1] + r[3] - 38, 26, CREAM, "right")
        text(scr, "Esc: lewati", SW - 20, 16, 24, GREY, "right")


# ------------------------------------------------------------------ hasil
class ResultScene(Scene):
    def track(self):
        return None

    def __init__(self, game, title, lines, on_done, good=True, place=None, night=None):
        super().__init__(game)
        self.title = title
        self.lines = lines
        self.on_done = on_done
        self.good = good
        st = game.state or {}
        self.place = place                       # jenis bangunan tempat kejadian (latar interior)
        self.city = st.get("city", "desa")
        self.night = (st.get("slot") == 3) if night is None else night
        if title.startswith("HARI KE-"):         # ringkasan bangun pagi
            self.night = False

    def update(self):
        super().update()
        if self.t > 30 and self.inp.p(CONFIRM):
            self.sfx.play("select")
            self.on_done()

    def draw(self, low):
        """Latar tempat kejadian (interior gedung / desa / kota), digelapkan agar kartu terbaca."""
        import interior
        import latar
        fn = interior.LATAR.get(self.place) if self.place else None
        if fn is not None:
            fn(low, self.t, self.night)
        elif self.city == "desa":
            latar.desa(low, self.t)
        else:
            latar.kota(low, self.t)
        if self.night and (fn is None or self.place not in interior.OWN_NIGHT):
            sh = pygame.Surface((W, H))
            sh.fill((120, 120, 170))
            low.blit(sh, (0, 0), special_flags=pygame.BLEND_MULT)
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((10, 8, 20, 110))
        low.blit(dim, (0, 0))

    def draw_ui(self, scr):
        accent = (255, 206, 90) if self.good else (236, 90, 80)
        maks = SH - 230
        for fs in (32, 28, 26, 24, 22, 20):              # huruf mengecil sampai semua baris muat di kartu
            lh = fs + 4
            body = []
            for s in self.lines:
                body += wrap(s, fs, 900 - 80) + [""]
            body = body[:-1] if body else body
            if 64 + sum(lh if ln else 12 for ln in body) <= maks:
                break
        h = min(maks, 64 + sum(lh if ln else 12 for ln in body))
        card = pygame.Rect(SW // 2 - 450, max(150, SH // 2 - h // 2 + 20), 900, h)
        # pita judul
        tw = font(48).size(self.title)[0] + 90
        rib = pygame.Rect(SW // 2 - tw // 2, card.y - 74, tw, 64)
        pygame.draw.rect(scr, (20, 16, 26), rib.inflate(8, 8), border_radius=16)
        pygame.draw.rect(scr, accent, rib, border_radius=14)
        pygame.draw.rect(scr, tuple(min(255, c + 30) for c in accent), (rib.x, rib.y, rib.w, 8), border_radius=14)
        text(scr, self.title, SW // 2, rib.y + 10, 48, (30, 22, 26), "center", shadow=False)
        panel(scr, card, color=(24, 22, 38), border=accent, alpha=232)
        y = card.y + 34
        for line in body:
            if y + lh > card.bottom - 10:
                break
            if line:
                pygame.draw.circle(scr, accent, (card.x + 42, y + lh // 2 - 1), 5)
                text(scr, line, card.x + 62, y, fs, WHITE)
                y += lh
            else:
                y += 12
        if self.t > 30:
            hint = "Tekan Enter untuk lanjut"
            hw = font(26).size(hint)[0] + 48
            hr = pygame.Rect(SW // 2 - hw // 2, SH - 66, hw, 42)
            a = 150 + int(80 * abs(math.sin(self.t / 25)))
            hs = pygame.Surface(hr.size, pygame.SRCALPHA)
            pygame.draw.rect(hs, (20, 18, 30, 210), hs.get_rect(), border_radius=21)
            pygame.draw.rect(hs, accent + (a,), hs.get_rect(), 2, border_radius=21)
            scr.blit(hs, hr)
            text(scr, hint, hr.centerx, hr.y + 8, 26, CREAM, "center", shadow=False)


# ------------------------------------------------------------------ transisi menuju ending
class TransisiEnding(Scene):
    """Jeda sinematik sebelum cerita ending: layar meredup, suasana & lagu berganti, lalu judul ending."""
    LAMA = 300

    def __init__(self, game, good, judul, lanjut):
        super().__init__(game)
        self.good = good
        self.judul = judul
        self.lanjut = lanjut
        self.pergi = False
        rng = random.Random(7)
        self.partikel = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.2, 0.7), rng.uniform(0, 6.3))
                         for _ in range(70)]

    def track(self):
        return "bahagia" if self.good else "duka"

    def update(self):
        super().update()
        if (self.t > self.LAMA or (self.t > 50 and self.inp.p(CONFIRM))) and not self.pergi:
            self.pergi = True
            self.lanjut()

    def draw(self, low):
        k = min(1.0, self.t / 80)
        if self.good:                                         # senja keemasan, cahaya naik
            top, bot = (40, 26, 60), (236, 150, 80)
        else:                                                 # malam kelam, gerimis
            top, bot = (6, 8, 18), (30, 36, 56)
        for y in range(H):
            f = y / H
            c = tuple(int((top[i] + (bot[i] - top[i]) * f) * k) for i in range(3))
            pygame.draw.line(low, c, (0, y), (W, y))
        for x, y, v, ph in self.partikel:
            if self.good:
                yy = (y - self.t * v) % H
                a = int(200 * k * (0.5 + 0.5 * math.sin(self.t / 15 + ph)))
                low.set_at((int(x), int(yy)), (255, 230, 150) if a > 120 else (200, 150, 90))
            else:
                yy = (y + self.t * (v * 6 + 2)) % H
                pygame.draw.line(low, (90, 110, 150), (int(x), int(yy)), (int(x) - 1, int(yy) + 4))

    def draw_ui(self, scr):
        a = max(0, min(255, (self.t - 40) * 6))
        if a <= 0:
            return
        sub = "Waktu terus berjalan..." if self.good else "Tidak semua perjalanan berakhir bahagia..."
        warna = (255, 226, 160) if self.good else (190, 200, 230)
        img = font(36).render(sub, True, warna)
        img.set_alpha(a)
        scr.blit(img, (SW // 2 - img.get_width() // 2, SH // 2 - 90))
        b = max(0, min(255, (self.t - 110) * 5))
        if b:
            judul = font(64).render(self.judul, True, (255, 214, 90) if self.good else (236, 110, 100))
            judul.set_alpha(b)
            scr.blit(judul, (SW // 2 - judul.get_width() // 2, SH // 2 - 30))
            pygame.draw.line(scr, warna, (SW // 2 - 200, SH // 2 + 50), (SW // 2 + 200, SH // 2 + 50), 2)
        if self.t > 60:
            text(scr, "Enter: lanjut", SW // 2, SH - 60, 24, (150, 150, 170), "center")


# ------------------------------------------------------------------ judul
class TitleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.menu = None
        self.walkers = [(random.uniform(0, W), random.choice([-1, 1]), sp.random_look(),
                         random.uniform(0.3, 0.6)) for _ in range(7)]
        self.make_menu()
        game.galeri_putar = False                  # sisa menonton ending dari galeri
        from updater import UPDATER, bisa_update
        if bisa_update() and not getattr(game, "update_checked", False):
            game.update_checked = True
            UPDATER.check()

    def make_menu(self):
        opts = [("Main Cerita (Profil)", "play"),
                ("Tata Cara Main", "help"),
                ("Pengaturan", "settings"),
                ("Galeri Ending", "gallery"),
                ("Sinkron HP - PC", "sinkron"),
                ("Cek Update", "update"),
                ("Keluar", "quit")]
        self.menu = Menu("MENU", opts, self.pick, width=560)
        self.menu.top = 205

    def pick(self, v):
        g = self.game
        if v == "play":
            g.change(ProfileScene(g))
        elif v == "vs":
            from fight import CharSelectScene
            g.change(CharSelectScene(g))
        elif v == "lan":
            from lan import LanMenuScene
            g.change(LanMenuScene(g))
        elif v == "help":
            g.change(HelpScene(g))
        elif v == "settings":
            g.change(SettingsScene(g))
        elif v == "update":
            g.change(UpdateScene(g))
        elif v == "gallery":
            g.change(GalleryScene(g))
        elif v == "sinkron":
            from sinkron import SyncScene
            g.change(SyncScene(g))
        elif v == "quit":
            g.running = False

    def update(self):
        super().update()
        from updater import UPDATER
        g = self.game
        if UPDATER.state == "available" and not getattr(g, "update_prompted", False):
            g.update_prompted = True
            self.popup = {"i": 0, "t": 0}
            self.sfx.play("st_judul")
        pop = getattr(self, "popup", None)
        if pop is not None:
            pop["t"] += 1
            inp = self.inp
            if inp.p(LEFT) or inp.p(RIGHT) or inp.p(UP) or inp.p(DOWN):
                pop["i"] = 1 - pop["i"]
                self.sfx.play("move")
            elif inp.p(CONFIRM) and pop["t"] > 15:
                self.popup = None
                if pop["i"] == 0:
                    self.sfx.play("select")
                    g.change(UpdateScene(g, auto=True))
                else:
                    self.sfx.play("back")
            elif inp.p(BACK):
                self.popup = None
                self.sfx.play("back")
            self.walk_people()
            return
        m = self.menu
        for c in self.inp.clicks:                     # sentuh / klik langsung pada pilihan menu
            for k, r in enumerate(getattr(self, "_rows", [])):
                if r.collidepoint(c):
                    m.i = k
                    self.inp.pressed.add(pygame.K_RETURN)
        m.update(self.inp, self.sfx)
        if m.done and self.menu is m:
            self.make_menu()
        self.walk_people()

    # ikon menu judul: (warna, jenis gambar)
    IKON = {"play": ((58, 158, 92), "main"), "help": ((58, 112, 196), "tanya"), "settings": ((110, 116, 150), "gir"),
            "gallery": ((214, 96, 150), "bintang"), "sinkron": ((132, 82, 186), "tukar"),
            "update": ((40, 150, 160), "unduh"), "quit": ((186, 66, 70), "silang"), "vs": ((214, 126, 44), "main"),
            "lan": ((214, 126, 44), "tukar")}

    def ikon_menu(self, scr, cx, cy, jenis, warna):
        pygame.draw.circle(scr, (0, 0, 0), (cx, cy + 3), 17)
        pygame.draw.circle(scr, warna, (cx, cy), 17)
        w = (255, 255, 255)
        if jenis == "main":
            pygame.draw.polygon(scr, w, [(cx - 5, cy - 8), (cx - 5, cy + 8), (cx + 8, cy)])
        elif jenis == "tanya":
            text(scr, "?", cx, cy - 13, 26, w, "center", shadow=False)
        elif jenis == "gir":
            pygame.draw.circle(scr, w, (cx, cy), 9, 4)
            for a in range(0, 360, 60):
                x = cx + math.cos(math.radians(a)) * 10
                y = cy + math.sin(math.radians(a)) * 10
                pygame.draw.circle(scr, w, (int(x), int(y)), 3)
        elif jenis == "bintang":
            pts = []
            for k in range(10):
                rr = 10 if k % 2 == 0 else 4
                a = math.radians(-90 + k * 36)
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
            pygame.draw.polygon(scr, w, pts)
        elif jenis == "tukar":
            pygame.draw.line(scr, w, (cx - 8, cy - 4), (cx + 8, cy - 4), 3)
            pygame.draw.polygon(scr, w, [(cx + 8, cy - 8), (cx + 8, cy), (cx + 12, cy - 4)])
            pygame.draw.line(scr, w, (cx - 8, cy + 4), (cx + 8, cy + 4), 3)
            pygame.draw.polygon(scr, w, [(cx - 8, cy), (cx - 8, cy + 8), (cx - 12, cy + 4)])
        elif jenis == "unduh":
            pygame.draw.line(scr, w, (cx, cy - 9), (cx, cy + 3), 4)
            pygame.draw.polygon(scr, w, [(cx - 7, cy), (cx + 7, cy), (cx, cy + 8)])
            pygame.draw.line(scr, w, (cx - 8, cy + 10), (cx + 8, cy + 10), 3)
        elif jenis == "silang":
            pygame.draw.line(scr, w, (cx - 7, cy - 7), (cx + 7, cy + 7), 4)
            pygame.draw.line(scr, w, (cx + 7, cy - 7), (cx - 7, cy + 7), 4)

    def gambar_menu(self, scr):
        m = self.menu
        n = len(m.options)
        rh = 52
        card = pygame.Rect(SW // 2 - 290, 196, 580, n * rh + 34)
        pygame.draw.rect(scr, (0, 0, 0), card.move(0, 6), border_radius=20)
        pygame.draw.rect(scr, (28, 30, 58), card, border_radius=20)
        pygame.draw.rect(scr, (255, 214, 90), card, 3, border_radius=20)
        self._rows = []
        y = card.y + 16
        for k, (label, v, ok) in enumerate(m.options):
            sel = k == m.i
            row = pygame.Rect(card.x + 16, y, card.w - 32, rh - 8)
            self._rows.append(row)
            if sel:
                bob = int(abs(math.sin(self.t / 9)) * 2)
                pygame.draw.rect(scr, (120, 70, 20), row.move(0, 4), border_radius=14)
                pygame.draw.rect(scr, (255, 200, 70), row.move(0, -bob), border_radius=14)
            else:
                pygame.draw.rect(scr, (40, 44, 80), row, border_radius=14)
                pygame.draw.rect(scr, (70, 78, 124), row, 2, border_radius=14)
            warna, jenis = self.IKON.get(v, ((90, 96, 120), "main"))
            dy = -int(abs(math.sin(self.t / 9)) * 2) if sel else 0
            self.ikon_menu(scr, row.x + 30, row.centery + dy, jenis, warna)
            col = (50, 30, 10) if sel else (WHITE if ok else GREY)
            text(scr, label, row.x + 60, row.centery - 15 + dy, 30, col, shadow=not sel)
            if sel:
                pygame.draw.polygon(scr, (50, 30, 10), [(row.right - 30, row.centery - 8 + dy),
                                                        (row.right - 30, row.centery + 8 + dy),
                                                        (row.right - 18, row.centery + dy)])
            y += rh

    def walk_people(self):
        nw = []
        for x, d, lk, spd in self.walkers:
            x += d * spd
            if x < -20:
                x = W + 20
            if x > W + 20:
                x = -20
            nw.append((x, d, lk, spd))
        self.walkers = nw

    def draw(self, low):
        bg_sky(low, (40, 30, 80), (250, 140, 90))
        pygame.draw.circle(low, (255, 200, 120), (230, 110), 26)
        skyline(low, self.t * 0.15, (90, 50, 90), 3, 150, 40, 110)
        skyline(low, self.t * 0.3, (60, 35, 70), 9, 150, 20, 70)
        pygame.draw.rect(low, (40, 30, 45), (0, 150, W, 30))
        pygame.draw.rect(low, (70, 60, 70), (0, 148, W, 3))
        for x, d, lk, spd in self.walkers:
            sp.draw_person(low, lk, x, 166, "walk", int(self.t * spd / 6) % 4, d)

    def draw_ui(self, scr):
        import intro
        if not hasattr(self, "_logo"):
            self._logo = pygame.Surface((intro.LW, intro.LH), pygame.SRCALPHA)
        self._logo.fill((0, 0, 0, 0))
        intro.draw_logo(self._logo, intro.LW // 2, intro.LH // 2, self.t)
        lw, lh = int(SW * 0.7), int(SH * 0.7)
        scr.blit(pygame.transform.scale(self._logo, (lw, lh)), ((SW - lw) // 2, 92 - lh // 2))
        self.gambar_menu(scr)
        text(scr, "F11 layar penuh  |  M musik", SW // 2, SH - 40, 26, GREY, "center")
        from updater import UPDATER, APP_VERSION
        text(scr, f"Versi {APP_VERSION}", 20, SH - 40, 24, GREY)
        if UPDATER.state == "available":
            text(scr, f"Update v{UPDATER.latest} tersedia! Pilih 'Cek Update'.", SW - 20, SH - 40, 26,
                 GREEN, "right")
        if getattr(self, "popup", None) is not None:
            self.draw_update_popup(scr)

    def draw_update_popup(self, scr):
        """Kartu ajakan update: versi lama -> baru, ringkasan isi, tombol Update sekarang / Nanti saja."""
        from updater import UPDATER, APP_VERSION
        pop = self.popup
        k = min(1.0, pop["t"] / 12)
        dim = pygame.Surface((SW, SH), pygame.SRCALPHA)
        dim.fill((0, 0, 0, int(150 * k)))
        scr.blit(dim, (0, 0))
        w, h = 640, 400
        x, y = SW // 2 - w // 2, SH // 2 - h // 2 + int((1 - k) * 40)
        panel(scr, (x, y, w, h), color=(26, 30, 52), border=(255, 206, 90), alpha=250)
        # ikon unduh di lingkaran
        cx, cy = x + 70, y + 74
        pygame.draw.circle(scr, (60, 190, 110), (cx, cy), 36)
        pygame.draw.circle(scr, (120, 230, 160), (cx, cy), 36, 3)
        pygame.draw.rect(scr, WHITE, (cx - 5, cy - 20, 10, 24), border_radius=3)
        pygame.draw.polygon(scr, WHITE, [(cx - 16, cy + 2), (cx + 16, cy + 2), (cx, cy + 18)])
        pygame.draw.rect(scr, WHITE, (cx - 20, cy + 20, 40, 5), border_radius=2)
        text(scr, "UPDATE TERSEDIA!", x + 126, y + 38, 44, YELLOW)
        text(scr, "Versi baru Manjing sudah keluar.", x + 128, y + 84, 26, CREAM, shadow=False)
        # chip versi lama -> baru
        cy2 = y + 132
        for label, ver, col, cx2 in (("Versimu", APP_VERSION, (150, 150, 170), x + 40),
                                     ("Terbaru", UPDATER.latest or "?", (90, 210, 130), x + 340)):
            pygame.draw.rect(scr, (40, 44, 70), (cx2, cy2, 260, 56), border_radius=16)
            pygame.draw.rect(scr, col, (cx2, cy2, 260, 56), 2, border_radius=16)
            text(scr, label, cx2 + 18, cy2 + 8, 20, (170, 174, 200), shadow=False)
            text(scr, "v" + ver, cx2 + 18, cy2 + 26, 28, col, shadow=False)
        pygame.draw.polygon(scr, (255, 206, 90), [(x + 306, cy2 + 18), (x + 326, cy2 + 28), (x + 306, cy2 + 38)])
        # ringkasan isi update (baris pertama catatan rilis)
        notes = [ln.strip("- ").strip() for ln in (UPDATER.notes or "").splitlines() if ln.strip()][:2]
        yy = y + 206
        for ln in notes:
            for k2, part in enumerate(wrap(ln, 22, w - 100)[:2]):
                text(scr, ("- " if k2 == 0 else "  ") + part, x + 44, yy, 22, (220, 222, 236), shadow=False)
                yy += 24
        # tombol
        for i, (lab, col) in enumerate((("Update sekarang", (60, 190, 110)), ("Nanti saja", (110, 116, 140)))):
            r = pygame.Rect(x + 40 + i * 290, y + h - 82, 270, 56)
            sel = pop["i"] == i
            if sel:
                pill(scr, r, col)
            else:
                pygame.draw.rect(scr, (44, 48, 74), r, border_radius=28)
                pygame.draw.rect(scr, col, r, 2, border_radius=28)
            text(scr, lab, r.centerx, r.y + 14, 30, WHITE if sel else (200, 204, 220), "center", shadow=False)
        text(scr, "Kiri/Kanan pilih   Enter konfirmasi   Esc nanti", SW // 2, y + h + 14, 22, GREY, "center")


# ------------------------------------------------------------------ profil
def profile_label(n, st):
    if st is None:
        return f"Profil {n}: (kosong) - buat baru"
    import world
    city = world.CITIES.get(st.get("city"), {}).get("name", "?")
    if st.get("done") or st.get("failed"):
        return f"Profil {n}: {st.get('name')}"
    return f"Profil {n}: {st.get('name')} - Hari {st['day']}, {city}, {rupiah(st['money'])}"


def ending_badge(st):
    """(teks, warna) badge TAMAT untuk profil yang sudah selesai, atau None."""
    if not st or not (st.get("done") or st.get("failed")):
        return None
    e = st.get("ending") or {}
    title = e.get("title") or ("Rumah Impian" if st.get("done") else "Pulang Kampung")
    eid = e.get("eid")
    col = (60, 170, 100) if (e.get("good") or st.get("done")) else (
        (120, 90, 200) if eid in ("pundak", "darah") else (200, 70, 70))
    return f"TAMAT: {title}", col


class ProfileScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.make()

    def make(self):
        self.profiles = list_profiles()
        opts = [(profile_label(n, st), n) for n, st in self.profiles.items()]
        opts.append(("Kembali", None))
        self.menu = Menu("PILIH PROFIL", opts, self.pick, lambda: self.game.change(TitleScene(self.game)),
                         ["Setiap profil punya nama dan save sendiri."], width=980)
        self.menu.badges = {k: ending_badge(st) for k, (n, st) in enumerate(self.profiles.items()) if ending_badge(st)}

    def pick(self, n):
        g = self.game
        if n is None:
            g.change(TitleScene(g))
            return
        st = self.profiles.get(n)
        if st is None:
            g.change(GenderScene(g, n))
            return
        opts = []
        tamat = st.get("done") or st.get("failed")
        if not tamat:
            opts.append(("Lanjutkan", "load"))
        else:
            opts.append(("Lihat ending (cerita sudah tamat)", "view"))
        import engine
        cps = engine.baca_checkpoint(n)
        if cps:
            opts.append((f"Lanjut dari checkpoint ({len(cps)} tersimpan)", "checkpoint"))
        opts += [("Mulai ulang dari awal (reset)", "reset"), ("Hapus profil", "delete"), ("Batal", "no")]

        def sub(v):
            if v == "checkpoint":
                self.menu_checkpoint(n, cps)
                return
            if v == "view":
                e = st.get("ending") or {}
                g.state = st
                g.change(EndingScene(g, bool(e.get("good") or st.get("done")),
                                     e.get("title") or ("Rumah Impian" if st.get("done") else "Pulang Kampung"),
                                     e.get("body") or "Cerita profil ini sudah tamat. Mulai ulang untuk mencoba jalan lain.",
                                     e.get("eid"), view=True))
                return
            if v == "load":
                from city import CityScene
                import senja
                g.state = st
                g.change(senja.SkyScene(g, lambda: g.change(CityScene(g)), "buka"))
            elif v == "reset":
                self.confirm(f"Reset profil {st.get('name')}? Semua progres hilang.",
                             lambda: start_new(g, n, st.get("name", "Raka"), st.get("gender", "l")))
            elif v == "delete":
                self.confirm(f"Hapus profil {st.get('name')} selamanya?", lambda: (delete_save(n), self.make()))
        self.menu = Menu(f"PROFIL {n}: {st.get('name')}", opts, sub, lambda: None,
                         [ending_badge(st)[0] if ending_badge(st) else profile_label(n, st)], width=900)

    def menu_checkpoint(self, n, cps):
        from engine import SLOTS
        g = self.game
        opts = [(f"Hari {c.get('day')} {SLOTS[c.get('slot', 0) % 4]}  -  {c.get('label', '')[:58]}", k)
                for k, c in reversed(list(enumerate(cps)))] + [("Batal", None)]

        def pick(k):
            if k is None:
                return
            mulai_dari_checkpoint(g, n, k)
        self.menu = Menu("PILIH CHECKPOINT", opts, pick, lambda: None,
                         ["Progres dikembalikan ke titik ini. Ending yang sudah didapat tetap ada di galeri."], width=1100)

    def confirm(self, question, yes):
        self.menu = Menu("YAKIN?", [("Tidak", "no"), ("Ya", "yes")],
                         lambda v: yes() if v == "yes" else None, lambda: None, [question], width=820)

    def update(self):
        super().update()
        m = self.menu
        m.update(self.inp, self.sfx)
        if m.done and self.menu is m:
            self.make()

    def draw(self, low):
        bg_kota(low, self.t)

    def draw_ui(self, scr):
        self.menu.draw(scr)


class GenderScene(Scene):
    """Pilih tokoh utama: cowok atau cewek. Ceritanya berbeda."""

    def __init__(self, game, n):
        super().__init__(game)
        self.n = n
        self.i = 0
        import gender
        from sprites import make_look
        self.looks = [make_look(**gender.LOOK_L), make_look(**gender.LOOK_P)]

    def update(self):
        super().update()
        inp = self.inp
        if inp.p(LEFT) or inp.p(RIGHT) or inp.p(UP) or inp.p(DOWN):
            self.i = 1 - self.i
            self.sfx.play("move")
        elif inp.p(CONFIRM):
            self.sfx.play("select")
            self.game.change(NameScene(self.game, self.n, gender="lp"[self.i]))
        elif inp.p(BACK):
            self.sfx.play("back")
            self.game.change(ProfileScene(self.game))

    def draw(self, low):
        bg_desa(low, self.t, people=False)
        for k, lk in enumerate(self.looks):
            x = 100 + k * 120
            sel = k == self.i
            bob = int(math.sin(self.t / 10) * 2) if sel else 0
            sp.draw_big(low, lk, x, 120 + bob, "idle", (self.t // 30) % 2 if sel else 0, 1 if k == 0 else -1)

    def draw_ui(self, scr):
        text(scr, "PILIH TOKOH UTAMA", SW // 2, 30, 56, YELLOW, "center")
        info = [("COWOK", "Anak laki-laki pertama. Bapak menuntutmu",
                 "menanggung utang keluarga. Pacar: Rani."),
                ("CEWEK", "Anak perempuan pertama. Bapak mau",
                 "menjodohkanmu demi utang. Pacar: Reza.")]
        for k, (title, a, b) in enumerate(info):
            sel = k == self.i
            r = pygame.Rect(110 + k * 550, SH - 230, 510, 160)
            panel(scr, r, color=(46, 40, 80) if sel else (24, 22, 40), border=YELLOW if sel else CREAM)
            text(scr, ("> " if sel else "") + title, r.x + 26, r.y + 18, 40, YELLOW if sel else WHITE)
            text(scr, a, r.x + 26, r.y + 74, 26, CREAM)
            text(scr, b, r.x + 26, r.y + 106, 26, CREAM)
        text(scr, "Kiri/Kanan pilih   Enter lanjut   Esc kembali", SW // 2, SH - 46, 24, GREY, "center")


class NameScene(Scene):
    text_input = True          # nama boleh mengandung huruf m
    def __init__(self, game, n, name="", gender="l"):
        super().__init__(game)
        self.n = n
        import gender as _g
        self.name = name or _g.DEFAULT_NAME.get(gender, "Yudi")     # nama saran, langsung terisi
        self.fresh = not name          # huruf pertama yang diketik menggantikan nama saran
        self.gender = gender

    def update(self):
        super().update()
        inp = self.inp
        for ch in inp.chars:
            if self.fresh and ch.isalpha():
                self.name = ""
                self.fresh = False
            if (ch.isalpha() or ch in " '-") and len(self.name) < 12:
                if not (ch == " " and (not self.name or self.name.endswith(" "))):
                    self.name += ch
        if inp.p(pygame.K_BACKSPACE) and self.fresh:
            self.name = ""
            self.fresh = False
        elif inp.p(pygame.K_BACKSPACE):
            self.name = self.name[:-1]
        if inp.p(BACK):
            self.sfx.play("back")
            self.game.change(ProfileScene(self.game))
        elif inp.p(pygame.K_RETURN, pygame.K_KP_ENTER):
            import gender
            nm = self.name.strip().title() or gender.DEFAULT_NAME[self.gender]
            self.sfx.play("start")
            start_new(self.game, self.n, nm, self.gender)

    def draw(self, low):
        bg_desa(low, self.t)

    def draw_ui(self, scr):
        panel(scr, (SW // 2 - 360, 120, 720, 300))
        text(scr, "SIAPA NAMA TOKOHMU?", SW // 2, 150, 44, YELLOW, "center")
        pygame.draw.rect(scr, (10, 10, 20), (SW // 2 - 240, 230, 480, 70), border_radius=16)
        pygame.draw.rect(scr, CREAM, (SW // 2 - 240, 230, 480, 70), 3, border_radius=16)
        cur = "_" if (self.t // 20) % 2 else " "
        text(scr, self.name + cur, SW // 2, 244, 48, GREEN, "center")
        import gender
        text(scr, f"Ketik nama lalu Enter (kosong = {gender.DEFAULT_NAME[self.gender]}).  Esc: kembali",
             SW // 2, 330, 26, GREY, "center")


def mulai_dari_checkpoint(game, n, k=-1):
    """Pulihkan profil ke checkpoint k lalu langsung main dari sana."""
    import engine
    st = engine.muat_checkpoint(n, k)
    if st is None:
        return False
    from city import CityScene
    import senja
    game.state = st
    game.galeri_putar = False
    game.change(senja.SkyScene(game, lambda: game.change(CityScene(game)), "buka"))
    return True


def start_new(game, n, name, gender="l"):
    """Profil baru langsung mulai cerita (tingkat kesulitan tetap Normal)."""
    from city import CityScene
    import story
    import gender as gmod
    import engine
    engine.hapus_checkpoint(n)
    game.state = new_state(name, 1, n)
    game.state["gender"] = gender
    if gender == "p":
        game.state["jodoh"] = random.choice(gmod.JODOH_P)
    gmod.apply(game.state)
    save_game(game.state)
    lines = story.INTRO[:1] + gmod.opening(game.state) + story.INTRO[1:]
    game.change(DialogScene(game, lines, lambda: game.change(CityScene(game, intro=True))))


# ------------------------------------------------------------------ pengaturan
class SettingsScene(Scene):
    @property
    def ROWS(self):
        from sentuh import AKTIF
        rows = list(self.BARIS)
        if AKTIF:
            rows.insert(rows.index(("hints", "Tampilkan petunjuk 'Tujuan'")) + 1, ("pad_ikut", "Tombol arah sentuh"))
            rows.insert(rows.index(("pad_ikut", "Tombol arah sentuh")) + 1, ("fps", "Tampilkan kecepatan (FPS)"))
        from engine import ANDROID
        if ANDROID:                                     # di HP selalu layar penuh
            rows = [r for r in rows if r[0] != "fullscreen"]
        return rows

    BARIS = [("music", "Volume musik"), ("lagu", "Lagu latar"), ("sfx", "Volume efek suara"),
            ("fullscreen", "Layar penuh"),
            ("text_speed", "Kecepatan teks"), ("shake", "Getar layar saat gelut"),
            ("hints", "Tampilkan petunjuk 'Tujuan'"), ("ayam_ikut", "Ayam jago ikut jalan"),
            ("reset", "Kembalikan ke awal"),
            ("wipe", "Hapus SEMUA data (profil & pengaturan)"), ("back", "Kembali")]

    def __init__(self, game, back=None):
        super().__init__(game)
        self.back = back or (lambda: game.change(TitleScene(game)))
        self.i = 0
        self.confirm_wipe = False
        self.msg = None

    @property
    def s(self):
        return self.game.settings

    def apply(self):
        self.game.apply_settings()
        save_settings(self.s)

    def update(self):
        super().update()
        inp = self.inp
        if inp.p(BACK):
            self.sfx.play("back")
            self.back()
            return
        if inp.p(UP):
            self.i = (self.i - 1) % len(self.ROWS)
            self.confirm_wipe = False
            self.sfx.play("move")
        elif inp.p(DOWN):
            self.i = (self.i + 1) % len(self.ROWS)
            self.confirm_wipe = False
            self.sfx.play("move")
        key = self.ROWS[self.i][0]
        d = (1 if inp.p(RIGHT) else 0) - (1 if inp.p(LEFT) else 0)
        ok = inp.p(CONFIRM)
        if key in ("music", "sfx") and d:
            self.s[key] = max(0, min(10, self.s[key] + d))
            self.apply()
            self.sfx.play("toggle")
        elif key == "lagu" and (d or ok):
            from engine import TRACKS
            opts = ["auto"] + [k for k, _ in TRACKS]
            cur = self.s.get("lagu", "auto")
            i = opts.index(cur) if cur in opts else 0
            self.s["lagu"] = opts[(i + (d or 1)) % len(opts)]
            self.apply()
            self.sfx.play("toggle")
        elif key == "text_speed" and (d or ok):
            self.s[key] = (self.s[key] + (d or 1)) % 3
            self.apply()
        elif key in ("fullscreen", "shake", "hints", "fps", "ayam_ikut") and (d or ok):
            self.s[key] = not self.s[key]
            self.apply()
            self.sfx.play("select")
        elif key == "pad_ikut" and (d or ok):
            self.s[key] = not self.s.get(key, False)
            self.apply()
            self.sfx.play("select")
        elif key == "reset" and ok:
            keep = list(self.s.get("endings", []))
            self.s.clear()
            self.s.update(DEFAULT_SETTINGS)
            self.s["endings"] = keep
            self.apply()
            self.msg = "Pengaturan dikembalikan ke awal."
        elif key == "wipe" and ok:
            if not self.confirm_wipe:
                self.confirm_wipe = True
                self.msg = "Tekan Enter sekali lagi untuk MENGHAPUS SEMUA profil & pengaturan."
                self.sfx.play("bad")
            else:
                wipe_all()
                self.s.clear()
                self.s.update(DEFAULT_SETTINGS)
                self.s["endings"] = []
                self.apply()
                self.confirm_wipe = False
                self.msg = "Semua data sudah dihapus."
        elif key == "back" and ok:
            self.back()

    def draw(self, low):
        bg_sky(low, (24, 26, 62), (92, 58, 108))
        for k in range(26):
            x, y = (k * 97) % 320, (k * 53) % 70
            if (self.t // 12 + k) % 5:
                low.set_at((x, y), (230, 230, 255))
        skyline(low, self.t * 0.12, (52, 40, 82), 4, 180, 30, 90)
        skyline(low, self.t * 0.25, (36, 28, 58), 12, 180, 16, 60)

    # ikon & warna per kategori
    IKON = {"music": ("M", (214, 126, 44)), "lagu": ("L", (214, 126, 44)), "sfx": ("S", (214, 126, 44)),
            "fullscreen": ("[]", (58, 112, 196)), "text_speed": ("T", (58, 112, 196)), "shake": ("~", (58, 112, 196)),
            "hints": ("!", (58, 112, 196)), "pad_ikut": ("+", (132, 82, 186)), "fps": ("#", (132, 82, 186)), "ayam_ikut": ("A", (214, 126, 44)), "reset": ("<", (110, 116, 140)),
            "wipe": ("X", (186, 66, 70)), "back": ("<-", (58, 158, 92))}

    def sakelar(self, scr, x, y, on, sel):
        r = pygame.Rect(x, y, 74, 34)
        pygame.draw.rect(scr, (58, 158, 92) if on else (70, 74, 96), r, border_radius=17)
        pygame.draw.rect(scr, (255, 255, 255, 0), r, 2, border_radius=17)
        kx = r.right - 17 if on else r.x + 17
        pygame.draw.circle(scr, (0, 0, 0), (kx, r.centery + 2), 13)
        pygame.draw.circle(scr, (250, 250, 250), (kx, r.centery), 13)
        text(scr, "Ya" if on else "Tidak", r.right + 14, y + 4, 26, GREEN if on else (200, 200, 210),
             shadow=not sel)

    def slider(self, scr, x, y, val, sel):
        w = 230
        track = pygame.Rect(x, y + 12, w, 12)
        pygame.draw.rect(scr, (20, 22, 40), track, border_radius=6)
        fill = pygame.Rect(x, y + 12, int(w * val / 10), 12)
        pygame.draw.rect(scr, (255, 196, 64) if sel else (86, 196, 120), fill, border_radius=6)
        kx = x + int(w * val / 10)
        pygame.draw.circle(scr, (0, 0, 0), (kx, y + 20), 13)
        pygame.draw.circle(scr, (250, 250, 250), (kx, y + 18), 13)
        text(scr, str(val), x + w + 22, y + 2, 28, (40, 26, 10) if sel else WHITE, shadow=not sel)

    def pil(self, scr, x, y, s, sel, warna=(48, 56, 90)):
        f = font(26)
        w = f.size(s)[0] + 64
        r = pygame.Rect(x, y, w, 34)
        pygame.draw.rect(scr, (255, 236, 180) if sel else warna, r, border_radius=17)
        pygame.draw.rect(scr, (255, 214, 90) if sel else (100, 110, 160), r, 2, border_radius=17)
        tc = (60, 36, 10) if sel else WHITE
        text(scr, "<", r.x + 14, y + 4, 26, tc, shadow=False)
        text(scr, ">", r.right - 26, y + 4, 26, tc, shadow=False)
        text(scr, s, r.centerx, y + 4, 26, tc, "center", shadow=False)

    def draw_ui(self, scr):
        text(scr, "PENGATURAN", SW // 2, 22, 56, YELLOW, "center")
        rows = self.ROWS
        rh = 46 if len(rows) > 10 else 50
        card = pygame.Rect(150, 92, SW - 300, len(rows) * rh + 28)
        pygame.draw.rect(scr, (0, 0, 0), card.move(0, 6), border_radius=18)
        pygame.draw.rect(scr, (30, 36, 64), card, border_radius=18)
        pygame.draw.rect(scr, (255, 214, 90), card, 3, border_radius=18)
        speeds = ["Lambat", "Normal", "Cepat"]
        y = card.y + 14
        vx = SW - 520
        for k, (key, label) in enumerate(rows):
            sel = k == self.i
            row = pygame.Rect(card.x + 12, y, card.w - 24, rh - 6)
            if sel:
                pygame.draw.rect(scr, (255, 200, 70), row, border_radius=12)
            elif k % 2:
                pygame.draw.rect(scr, (36, 42, 74), row, border_radius=12)
            glyph, warna = self.IKON.get(key, ("?", (90, 90, 110)))
            cy = row.centery
            pygame.draw.circle(scr, warna, (row.x + 26, cy), 16)
            text(scr, glyph, row.x + 26, cy - 11, 22, WHITE, "center", shadow=False)
            col = (40, 26, 10) if sel else WHITE
            if key == "wipe":
                col = (150, 20, 20) if sel else (240, 140, 140)
            text(scr, label, row.x + 54, cy - 14, 28, col, shadow=not sel)
            vy = cy - 17
            if key in ("music", "sfx"):
                self.slider(scr, vx, vy - 2, self.s[key], sel)
            elif key == "text_speed":
                self.pil(scr, vx, vy, speeds[self.s[key]], sel)
            elif key == "lagu":
                from engine import TRACK_TITLE
                v = self.s.get("lagu", "auto")
                self.pil(scr, vx, vy, TRACK_TITLE.get(v, "Otomatis (ikut tempat)"), sel)
            elif key in ("fullscreen", "shake", "hints", "fps", "ayam_ikut"):
                self.sakelar(scr, vx, vy, bool(self.s[key]), sel)
            elif key == "pad_ikut":
                self.pil(scr, vx, vy, "Ikut jari" if self.s.get(key, False) else "Tetap di pojok", sel)
            elif key in ("reset", "wipe", "back") and sel:
                text(scr, "OK: pilih", row.right - 20, cy - 13, 24, (60, 36, 10), "right", shadow=False)
            y += rh
        if self.msg:
            f = font(26)
            w = f.size(self.msg)[0] + 48
            r = pygame.Rect(SW // 2 - w // 2, SH - 92, w, 40)
            pygame.draw.rect(scr, (60, 30, 20), r, border_radius=20)
            pygame.draw.rect(scr, ORANGE, r, 2, border_radius=20)
            text(scr, self.msg, SW // 2, SH - 86, 26, ORANGE, "center")
        from engine import ANDROID
        hint = ("Tombol arah: pilih & ubah     OK: pilih     Kembali: keluar" if ANDROID else
                "Atas/Bawah pilih   Kiri/Kanan ubah   Enter pilih   Esc kembali")
        text(scr, hint, SW // 2, SH - 40, 24, (200, 200, 220), "center")


# ------------------------------------------------------------------ tata cara main
HELP_PAGES = [
    ("TUJUAN", (255, 200, 80), [
        "Kamu perantau dari Desa Rejoso. Panen gagal, dan Bapak terlilit utang judi online.",
        "Bab 1: kumpulkan ongkos Rp 200.000, naik kapal, lalu dapat kerja tetap sebelum hari ke-21.",
        "Bab 2-5: lunasi utang Bapak, hadapi Rani, dekati Laras, menikah, lalu bangun rumah.",
        "Ada 12 ending. Lihat Galeri Ending di menu utama untuk yang sudah terbuka.",
        "Bingung? Ikuti strip 'Tujuan' kuning di atas layar dan panah GPS.",
    ]),
    ("WAKTU & BADAN", (110, 200, 140), [
        "Sehari ada 4 waktu: Pagi, Siang, Sore, Malam. Kerja dan kursus memakan waktu.",
        "Energi pulih dengan tidur, kopi, klinik/rumah sakit, atau istirahat di masjid.",
        "Bar kesehatan (palang merah) turun kalau sering tidur dengan energi habis, lapar, tertabrak, atau kalah gelut.",
        "Kesehatan rendah? Berobat atau rawat inap di klinik/RS/puskesmas. Kalau 0%, tubuhmu menyerah.",
        "Mandi tiap hari di kos, rumah, atau masjid. Badan bau = Reputasi turun di kantor.",
        "Kos bayar per malam. Rumah sendiri, rumah Paman, dan serambi masjid gratis.",
    ]),
    ("PETA & JALAN", (90, 170, 250), [
        "Ada 4 pulau: Rejoso, Jawa (Jakarta, Bandung, Surabaya), Nusa Indah, dan Kalimantan.",
        "Jakarta, Bandung, Surabaya dipisah hutan & gunung: pindah kota naik kereta dari stasiun.",
        "Punya uang? Beli motor/mobil di Pangkalan Ojol. Tekan V untuk naik/turun, jauh lebih cepat.",
        "Pindah pulau naik kapal dari pelabuhan.",
        "P membuka peta besar dan bisa pasang tanda GPS. Radar di kanan bawah menunjukkan tujuan.",
        "E atau Enter untuk masuk bangunan dan mengobrol.",
    ]),
    ("KERJA", (240, 150, 60), [
        "Banyak kerja sampingan: warung, ojol, sawah, pelabuhan, tambang, sawit, bengkel, parkir, dll.",
        "Cetak CV dan ikut kursus (ada ujian ngetik) untuk menaikkan Skill.",
        "Pusat Karir buka Pagi & Siang. Setelah diterima, kerja di gedung perusahaanmu sendiri.",
        "Barista meracik kopi: tahan 1-5 sampai garis resep, lalu Enter untuk menyajikan.",
        "Gajian tiap 7 hari. Rajin kerja & jaga reputasi: naik jabatan sampai Direktur, gaji terus naik.",
        "Supervisor mengawasi tim, Manajer ke atas memimpin rapat: tiap jabatan tugasnya beda.",
    ]),
    ("HP & HUBUNGAN", (236, 90, 140), [
        "Tekan H atau klik ikon HP di pojok kiri bawah.",
        "Chat siapa saja, telepon, bayar utang & SPP di Dompet, lihat Misi, Galeri, dan Musik.",
        "Aplikasi Hubungan: meter hati calon pasangan dan keakraban keluarga & sahabat.",
        "Hati calon pasangan penuh = siap dilamar.",
        "Rani suka berulah. Berani bilang 'tidak' juga bagian dari cerita.",
    ]),
    ("GELUT", (230, 80, 80), [
        "A/D gerak, W lompat, S tangkis, F pukul, G tendang, H jurus.",
        "Serangan yang kena bisa disambung: pukul, pukul, tendang = COMBO.",
        "Bar 'Semangat' penuh = Jurus Kepepet (serangan dash kuat).",
        "Gelut muncul di cerita: copet, preman gang malam hari, dan debt collector.",
    ]),
    ("TOMBOL", (160, 150, 230), [
        "WASD/Panah jalan, Shift lari, E/Enter interaksi, TAB Buku Catatan, P Peta, H HP, Esc jeda.",
        "5 profil save. Game tersimpan otomatis saat tidur, pindah kota, dan selesai kerja.",
        "F11 atau Alt+Enter layar penuh, M musik. Pengaturan: volume, lagu latar, kecepatan teks.",
        "Ada versi baru? Popup update muncul di menu utama.",
        "Sebagian grafis: Kenney (kenney.nl), lisensi CC0. Terima kasih, Kenney!",
    ]),
]


class HelpScene(Scene):
    def __init__(self, game, back=None):
        super().__init__(game)
        self.back = back or (lambda: game.change(TitleScene(game)))
        self.page = 0
        self.anim = 0

    def update(self):
        super().update()
        self.anim = max(0, self.anim - 1)
        n = len(HELP_PAGES)
        if self.inp.p(LEFT) or self.inp.p(UP):
            self.page = (self.page - 1) % n
            self.anim = 10
            self.sfx.play("page")
        elif self.inp.p(RIGHT) or self.inp.p(DOWN) or self.inp.p(CONFIRM):
            if self.inp.p(CONFIRM) and self.page == n - 1:
                self.sfx.play("back")
                self.back()
                return
            self.page = (self.page + 1) % n
            self.anim = 10
            self.sfx.play("page")
        elif self.inp.p(BACK):
            self.sfx.play("back")
            self.back()

    def draw(self, low):
        bg_sky(low, (26, 22, 56), (70, 44, 80))
        skyline(low, self.t * 0.1, (50, 36, 70), 5, 150, 30, 90)
        pygame.draw.rect(low, (30, 24, 40), (0, 150, W, 30))
        for i in range(5):
            sp.draw_person(low, sp.random_look(random.Random(i + self.page * 7)), 40 + i * 60, 172,
                           "walk", (self.t // 8 + i) % 4, 1)

    def draw_ui(self, scr):
        head, col, lines = HELP_PAGES[self.page]
        text(scr, "TATA CARA MAIN", SW // 2, 18, 44, CREAM, "center")
        # daftar halaman (kiri)
        lx, ly = 60, 92
        panel(scr, (lx, ly, 250, 452), color=(22, 24, 44), alpha=235)
        for i, (h, c, _) in enumerate(HELP_PAGES):
            r = pygame.Rect(lx + 12, ly + 14 + i * 61, 226, 50)
            if i == self.page:
                pill(scr, r, c, glow=False)
                text(scr, h, r.x + 46, r.y + 13, 26, (20, 20, 30), shadow=False)
                pygame.draw.circle(scr, (20, 20, 30), (r.x + 24, r.centery), 12)
                text(scr, str(i + 1), r.x + 24, r.centery - 8, 22, c, "center", shadow=False)
            else:
                pygame.draw.circle(scr, c, (r.x + 24, r.centery), 12, 2)
                text(scr, str(i + 1), r.x + 24, r.centery - 8, 22, c, "center", shadow=False)
                text(scr, h, r.x + 46, r.y + 13, 26, (190, 190, 210), shadow=False)
        # kartu isi (kanan)
        cx, cy, cw, ch = 330, 92, SW - 390, 452
        slide = self.anim * 3
        panel(scr, (cx + slide, cy, cw, ch), color=(22, 24, 44), alpha=240)
        pygame.draw.circle(scr, col, (cx + slide + 46, cy + 46), 24)
        pygame.draw.circle(scr, (255, 255, 255), (cx + slide + 46, cy + 46), 24, 2)
        text(scr, str(self.page + 1), cx + slide + 46, cy + 35, 30, (20, 20, 30), "center", shadow=False)
        text(scr, head, cx + slide + 86, cy + 26, 40, col)
        pygame.draw.line(scr, (70, 74, 100), (cx + slide + 26, cy + 86), (cx + slide + cw - 26, cy + 86), 2)
        y = cy + 104
        room = ch - 104 - 14
        # ukuran huruf menyesuaikan supaya semua butir muat di kartu (tidak meluber)
        for fs, lh, pad, gap in ((26, 28, 20, 10), (24, 26, 16, 8), (22, 24, 14, 6), (20, 22, 12, 5)):
            wraps = [wrap(s, fs, cw - 110) for s in lines]
            if sum(pad + len(w) * lh + gap for w in wraps) - gap <= room:
                break
        for k, wl in enumerate(wraps):
            rh = pad + len(wl) * lh
            r = pygame.Rect(cx + slide + 22, y, cw - 44, rh)
            pygame.draw.rect(scr, (34, 38, 64), r, border_radius=14)
            pygame.draw.rect(scr, col, (r.x, r.y + 6, 5, rh - 12), border_radius=3)
            for j, ln in enumerate(wl):
                text(scr, ln, r.x + 22, r.y + pad // 2 + j * lh, fs, (236, 236, 246), shadow=False)
            y += rh + gap
        # titik halaman & petunjuk (di atas pita gelap supaya tidak tertimpa orang yang lewat)
        n = len(HELP_PAGES)
        band = pygame.Surface((SW, 74), pygame.SRCALPHA)
        band.fill((14, 12, 26, 200))
        scr.blit(band, (0, SH - 122))
        for i in range(n):
            x = SW // 2 - (n - 1) * 14 + i * 28
            pygame.draw.circle(scr, HELP_PAGES[i][1] if i == self.page else (90, 90, 110), (x, SH - 104), 7 if i == self.page else 5)
        text(scr, f"Halaman {self.page + 1}/{n}   |   Panah: ganti halaman   |   Esc: kembali", SW // 2, SH - 80, 24,
             (200, 200, 220), "center")


# ------------------------------------------------------------------ ending
class EndingScene(Scene):
    def __init__(self, game, good, title, body, eid=None, view=False):
        super().__init__(game)
        self.good = good
        self.title = title
        self.body = body
        self.eid = eid
        self.view = view
        if view:                                   # hanya melihat ending profil yang sudah tamat
            self.sfx.play("st_drama" if not good else "win")
            return
        st0 = game.state or {}
        if st0.get("profile"):
            st0["ending"] = {"eid": eid, "title": title, "body": body, "good": bool(good)}
        if eid:
            got = game.settings.setdefault("endings", [])
            if eid not in got:
                got.append(eid)
                save_settings(game.settings)
        st = game.state or {}
        if st.get("profile"):
            if good:
                st["done"] = True
                save_game(st)
            else:
                st["job"] = None
                st["failed"] = True
                save_game(st)
        self.sfx.play("win" if good else ("st_drama" if eid in ("pundak", "darah") else "bad"))

    def update(self):
        super().update()
        prof = (self.game.state or {}).get("profile")
        if self.t > 60 and prof and not getattr(self, "view", False) and self.inp.p(pygame.K_c):
            import engine
            if engine.baca_checkpoint(prof):
                self.sfx.play("select")
                mulai_dari_checkpoint(self.game, prof)
                return
        if self.t > 60 and self.inp.p(CONFIRM):
            if getattr(self.game, "galeri_putar", False):       # ditonton dari Galeri Ending
                self.game.galeri_putar = False
                self.game.change(GalleryScene(self.game))
                return
            self.game.change(ProfileScene(self.game) if getattr(self, "view", False) else TitleScene(self.game))

    def track(self):
        return "bahagia" if self.good else "duka"

    def draw(self, low):
        if self.eid == "pundak":
            import akhir
            akhir.bg_makam(low, self.t)
            ov = pygame.Surface((W, H))
            ov.fill((70, 80, 120))
            low.blit(ov, (0, 0), special_flags=pygame.BLEND_MULT)
            for k in range(3):                     # lilin kecil di depan nisan
                x = 140 + k * 20
                pygame.draw.rect(low, (240, 236, 220), (x, 112, 3, 8))
                fl = 2 + (self.t // 6 + k) % 2
                pygame.draw.circle(low, (255, 200, 90), (x + 1, 110 - fl // 2), fl)
            return
        import latar
        if self.eid == "darah":
            latar.penjara(low, self.t)
            return
        if self.good:
            latar.rumah_baru(low, self.t)
            for i in range(25):
                x = (i * 37 + self.t) % W
                y = (i * 23 + self.t * (1 + i % 3)) % H
                low.fill([(255, 90, 90), (255, 220, 80), (90, 200, 255)][i % 3], (x, y, 2, 3))
            sp.draw_person(low, data.PLAYER_LOOK, 32, 170, "jump" if (self.t // 20) % 2 else "idle", 0, 1)
            sp.draw_person(low, data.LOOK_IBU, 288, 170, "idle", (self.t // 30) % 2, -1)
        else:
            latar.kapal(low, self.t)                 # pulang kampung naik kapal
            sp.draw_person(low, data.PLAYER_LOOK | {"mood": "sedih"}, 292, 170, "idle", (self.t // 40) % 2, -1)
        sh = pygame.Surface((W, H), pygame.SRCALPHA)      # gelapkan sedikit agar kartu terbaca
        sh.fill((10, 8, 20, 70))
        low.blit(sh, (0, 0))

    def draw_ui(self, scr):
        if self.eid == "pundak":
            import akhir
            akhir.draw_memorial(scr, self)
            return
        st = self.st or {}
        import portrait
        accent = (255, 206, 90) if self.good else ((236, 90, 80) if self.eid == "darah" else (150, 176, 240))
        head = "SELAMAT!" if self.good else ("TAMAT." if self.eid == "darah" else "PULANG KAMPUNG...")
        text(scr, head, SW // 2, 22, 72, accent, "center")
        # pita judul ending
        tw = font(34).size(self.title)[0] + 80
        rib = pygame.Rect(SW // 2 - tw // 2, 104, tw, 50)
        for dx in (-1, 1):
            ex = rib.left if dx < 0 else rib.right
            pygame.draw.polygon(scr, _dim(accent, 0.55), [(ex, rib.y + 8), (ex + dx * 34, rib.y + 8),
                                                          (ex + dx * 22, rib.centery + 4), (ex + dx * 34, rib.bottom + 6),
                                                          (ex, rib.bottom + 6)])
        pygame.draw.rect(scr, accent, rib, border_radius=10)
        pygame.draw.rect(scr, _dim(accent, 1.25), (rib.x, rib.y, rib.w, 6), border_radius=10)
        text(scr, self.title, SW // 2, rib.y + 8, 34, (30, 24, 30), "center", shadow=False)
        # kartu cerita
        card = pygame.Rect(250, 176, SW - 500, 330)
        panel(scr, card, color=(26, 24, 40), border=accent, alpha=236)
        pygame.draw.rect(scr, accent, (card.x + 2, card.y + 2, card.w - 4, 8), border_top_left_radius=14,
                         border_top_right_radius=14)
        if self.view:
            b = pygame.Rect(card.right - 128, card.y - 18, 112, 36)
            pygame.draw.rect(scr, (200, 50, 60), b, border_radius=18)
            pygame.draw.rect(scr, WHITE, b, 2, border_radius=18)
            text(scr, "TAMAT", b.centerx, b.y + 5, 26, WHITE, "center", shadow=False)
        y = card.y + 30
        for line in wrap(self.body, 30, card.w - 64)[:5]:
            text(scr, line, card.x + 32, y, 30, WHITE)
            y += 34
        y = max(y + 10, card.y + 150)
        pygame.draw.line(scr, _dim(accent, 0.5), (card.x + 32, y), (card.right - 32, y), 2)
        stats = st.get("stats", {})
        chips = [("Hari", f"ke-{st.get('day', 1)}"), ("Uang", rupiah(st.get("money", 0))),
                 ("Skill", st.get("skill", 0)), ("Reputasi", st.get("rep", 0)),
                 ("Kerja", f"{stats.get('kerja', 0)}x"), ("Gelut menang", f"{stats.get('menang', 0)}x"),
                 ("Melamar", f"{stats.get('lamar', 0)}x"), ("Perjalanan", f"{stats.get('jalan', 0)}x")]
        cw = (card.w - 64 - 3 * 12) // 4
        for i, (lab, val) in enumerate(chips):
            cr = pygame.Rect(card.x + 32 + (i % 4) * (cw + 12), y + 18 + (i // 4) * 70, cw, 60)
            pygame.draw.rect(scr, (44, 40, 62), cr, border_radius=14)
            pygame.draw.rect(scr, (70, 64, 96), cr, 2, border_radius=14)
            text(scr, lab.upper(), cr.x + 14, cr.y + 7, 18, _dim(accent, 0.9), shadow=False)
            text(scr, str(val), cr.x + 14, cr.y + 27, 26, WHITE, shadow=False)
        # potret di kiri & kanan kartu
        pscale = 1.5
        portrait.draw_box(scr, 40, card.bottom, st.get("name") or "Yudi", "ketawa" if self.good else "sedih",
                          st.get("name") or "Yudi", scale=pscale)
        if self.good:
            portrait.draw_box(scr, SW - 40 - int(portrait.PW * pscale) - 12, card.bottom, "Ibu", "ketawa", scale=pscale,
                              flip=True, bg=((240, 190, 120), (255, 230, 180)))
        if self.t > 60:
            hint = "Enter: kembali ke profil" if self.view else "Enter: kembali ke menu"
            prof = (self.game.state or {}).get("profile")
            if prof and not self.view and not getattr(self.game, "galeri_putar", False):
                import engine
                if engine.baca_checkpoint(prof):
                    hint += "     C: ulang dari checkpoint"
            hw = font(26).size(hint)[0] + 48
            hr = pygame.Rect(SW // 2 - hw // 2, SH - 70, hw, 42)
            a = 150 + int(80 * abs(math.sin(self.t / 25)))
            hs = pygame.Surface(hr.size, pygame.SRCALPHA)
            pygame.draw.rect(hs, (20, 18, 30, 200), hs.get_rect(), border_radius=21)
            pygame.draw.rect(hs, accent + (a,), hs.get_rect(), 2, border_radius=21)
            scr.blit(hs, hr)
            text(scr, hint, hr.centerx, hr.y + 8, 26, CREAM, "center", shadow=False)


# ------------------------------------------------------------------ update
class UpdateScene(Scene):
    def __init__(self, game, auto=False):
        super().__init__(game)
        from updater import UPDATER, is_frozen
        self.u = UPDATER
        if self.u.state in ("idle", "latest", "error"):
            self.u.check()
        elif auto and self.u.state == "available" and (is_frozen() or ANDROID_HP):
            self.u.download()          # dari popup: langsung unduh (HP: APK diunduh di dalam game)
        self.dibuka = False

    def update(self):
        super().update()
        from updater import is_frozen
        u = self.u
        if self.inp.p(BACK) and u.state != "downloading":
            self.game.change(TitleScene(self.game))
            return
        if self.inp.p(CONFIRM):
            if u.state == "available":
                if ANDROID_HP or is_frozen():
                    u.download()
                else:
                    u.error = "Update otomatis hanya untuk versi .exe."
                    u.state = "error"
            elif u.state == "ready" and ANDROID_HP:
                self.game.change(TitleScene(self.game))
            elif u.state == "ready":
                if u.install_and_restart():
                    self.game.running = False
            elif u.state in ("latest", "error"):
                self.game.change(TitleScene(self.game))

    def draw(self, low):
        low.fill((22, 28, 48))
        for i in range(0, W, 16):
            pygame.draw.line(low, (30, 38, 62), (i + (self.t // 2) % 16, 0), (i + (self.t // 2) % 16 - 60, H))

    def draw_ui(self, scr):
        from updater import APP_VERSION
        u = self.u
        text(scr, "CEK UPDATE", SW // 2, 70, 64, YELLOW, "center")
        text(scr, f"Versi kamu: {APP_VERSION}", SW // 2, 160, 34, CREAM, "center")
        dots = "." * (1 + (self.t // 20) % 3)
        y = 240
        if u.state == "checking":
            text(scr, "Mengecek versi terbaru" + dots, SW // 2, y, 38, WHITE, "center")
        elif u.state == "latest":
            text(scr, "Game kamu sudah versi terbaru.", SW // 2, y, 40, GREEN, "center")
            text(scr, "Enter: kembali", SW // 2, SH - 70, 28, GREY, "center")
        elif u.state == "available":
            text(scr, f"Versi baru tersedia: {u.latest}", SW // 2, y, 42, GREEN, "center")
            yy = y + 60
            for line in [l for l in u.notes.splitlines() if l.strip()][:7]:
                for w in wrap(line.strip(), 28, SW - 300):
                    text(scr, w, 160, yy, 28, WHITE)
                    yy += 30
            aksi = "unduh APK baru" if ANDROID_HP else "unduh & pasang"
            text(scr, f"Ukuran {u.size / 1048576:.1f} MB.  Enter: {aksi}   Esc: nanti saja", SW // 2,
                 SH - 70, 28, CREAM, "center")
        elif u.state == "downloading":
            frac = u.got / u.size if u.size else 0
            ikon_unduh(scr, SW // 2, y + 40, self.t, frac)
            text(scr, "Mengunduh update" + dots, SW // 2, y + 130, 38, WHITE, "center")
            bar_jalan(scr, SW // 2 - 300, y + 190, 600, 30, frac, self.t)
            kec = getattr(self, "_kec", None)
            now = pygame.time.get_ticks()
            if kec is None or now - kec[0] >= 1000:
                self._kec = kec = (now, u.got, (u.got - kec[1]) / max(1, now - kec[0]) * 1000 if kec else 0)
            info = f"{u.got / 1048576:.1f} / {u.size / 1048576:.1f} MB  ({frac * 100:.0f}%)"
            if kec[2] > 0:
                info += f"  -  {kec[2] / 1048576:.1f} MB/detik"
            text(scr, info, SW // 2, y + 236, 28, CREAM, "center")
            text(scr, "Jangan tutup game sampai selesai.", SW // 2, SH - 70, 26, GREY, "center")
        elif u.state == "ready" and ANDROID_HP:
            ikon_unduh(scr, SW // 2, y + 30, self.t, 1.0, selesai=True)
            text(scr, "Unduhan selesai!", SW // 2, y + 110, 44, GREEN, "center")
            nama = os.path.basename(u.new_path or "Manjing.apk")
            for i, s in enumerate(("Cara pasang:",
                                   "1. Buka aplikasi File Saya (My Files) > Download",
                                   f"2. Sentuh {nama}",
                                   "3. Pilih Update / Pasang. Simpanan kamu aman.")):
                text(scr, s, SW // 2, y + 170 + i * 36, 30, YELLOW if i == 0 else WHITE, "center")
            text(scr, "OK: kembali ke menu", SW // 2, SH - 70, 28, CREAM, "center")
        elif u.state == "ready":
            text(scr, "Update siap dipasang!", SW // 2, y, 42, GREEN, "center")
            text(scr, "Game akan tertutup sebentar lalu terbuka lagi dengan versi baru.", SW // 2, y + 60, 30,
                 WHITE, "center")
            text(scr, "Save & pengaturan kamu aman.", SW // 2, y + 100, 30, WHITE, "center")
            text(scr, "Enter: pasang sekarang   Esc: nanti", SW // 2, SH - 70, 28, CREAM, "center")
        elif u.state == "error":
            text(scr, "Gagal cek/unduh update:", SW // 2, y, 36, RED, "center")
            text(scr, u.error, SW // 2, y + 50, 30, WHITE, "center")
            if ANDROID_HP:
                text(scr, "Bisa juga unduh manual: github.com/zhqnrf/manjing/releases", SW // 2, y + 100, 28,
                     CREAM, "center")
            text(scr, "Enter/Esc: kembali", SW // 2, SH - 70, 28, GREY, "center")


def ikon_unduh(scr, cx, cy, t, frac, selesai=False):
    """Ikon unduh beranimasi: panah memantul turun ke baki, baki terisi sesuai kemajuan."""
    import math
    lb = 150
    baki = pygame.Rect(0, 0, lb, 26)
    baki.midtop = (cx, cy + 44)
    isi = baki.inflate(-8, -8)
    pygame.draw.rect(scr, (40, 50, 80), baki, border_radius=8)
    if frac > 0:
        pygame.draw.rect(scr, (90, 210, 130), (isi.x, isi.y, max(4, int(isi.w * min(1, frac))), isi.h), border_radius=5)
    pygame.draw.rect(scr, (230, 236, 255), baki, 3, border_radius=8)
    if selesai:
        pygame.draw.circle(scr, (90, 210, 130), (cx, cy), 36)
        pygame.draw.lines(scr, (255, 255, 255), False, [(cx - 16, cy), (cx - 4, cy + 13), (cx + 18, cy - 12)], 6)
        return
    dy = int((t * 1.6) % 50) - 30
    a = max(0, min(255, 255 - abs(dy + 5) * 6))
    panah = pygame.Surface((60, 80), pygame.SRCALPHA)
    pygame.draw.rect(panah, (255, 214, 90, a), (21, 0, 18, 44), border_radius=4)
    pygame.draw.polygon(panah, (255, 214, 90, a), [(2, 40), (58, 40), (30, 74)])
    scr.blit(panah, (cx - 30, cy - 40 + dy))
    for i in range(3):                                        # titik-titik data jatuh
        fy = (t * 3 + i * 23) % 70
        pygame.draw.circle(scr, (150, 200, 255), (cx - 50 + i * 50, cy - 40 + int(fy)), 4)


def bar_jalan(scr, x, y, w, h, frac, t):
    """Bilah kemajuan dengan garis miring bergerak (tetap terlihat hidup walau unduhan lambat)."""
    pygame.draw.rect(scr, (30, 36, 60), (x, y, w, h), border_radius=h // 2)
    fw = max(h, int(w * max(0.0, min(1.0, frac))))
    isi = pygame.Surface((fw, h), pygame.SRCALPHA)
    isi.fill((70, 190, 110))
    for gx in range(-h * 2, fw + h, 24):
        ox = gx + (t * 2) % 24
        pygame.draw.polygon(isi, (110, 225, 150), [(ox, h), (ox + 12, h), (ox + 12 + h, 0), (ox + h, 0)])
    msk = pygame.Surface((fw, h), pygame.SRCALPHA)
    pygame.draw.rect(msk, (255, 255, 255, 255), (0, 0, fw, h), border_radius=h // 2)
    isi.blit(msk, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    scr.blit(isi, (x, y))
    pygame.draw.rect(scr, (230, 236, 255), (x, y, w, h), 2, border_radius=h // 2)


# ------------------------------------------------------------------ galeri ending
class GalleryScene(Scene):
    pilih = 0                     # diingat antar kunjungan (kembali dari menonton ke kartu yang sama)
    atas = 0                      # baris teratas yang tampil (daftar bisa digulir)
    BARIS = 6                     # baris kartu yang muat di layar

    def __init__(self, game):
        super().__init__(game)
        self.msg = None

    def update(self):
        super().update()
        import saga
        inp = self.inp
        n = len(saga.ENDINGS)
        i = GalleryScene.pilih
        if inp.p(BACK):
            self.sfx.play("back")
            self.game.change(TitleScene(self.game))
            return
        if inp.p(LEFT) or inp.p(RIGHT):
            i = i - 1 if i % 2 else min(n - 1, i + 1)
        elif inp.p(UP):
            i = (i - 2) % n
        elif inp.p(DOWN):
            i = (i + 2) % n
        if i != GalleryScene.pilih:
            GalleryScene.pilih = i
            self.msg = None
            self.sfx.play("move")
        if inp.p(CONFIRM):
            eid = saga.ENDINGS[i][0]
            if eid in self.game.settings.get("endings", []):
                self.sfx.play("select")
                saga.putar_ulang(self.game, eid)
            else:
                self.msg = "Ending ini belum terbuka. Tamatkan dulu lewat cerita."
                self.sfx.play("bad")

    def draw(self, low):
        low.fill((24, 22, 40))
        for i in range(0, W, 16):
            pygame.draw.line(low, (32, 30, 54), (i + (self.t // 3) % 16, 0), (i + (self.t // 3) % 16 - 60, H))

    def draw_ui(self, scr):
        import saga
        got = self.game.settings.get("endings", [])
        text(scr, "GALERI ENDING", SW // 2, 18, 56, YELLOW, "center")
        text(scr, f"Terbuka {sum(1 for e in saga.ENDINGS if e[0] in got)} dari {len(saga.ENDINGS)}", SW // 2, 78, 28,
             CREAM, "center")
        n = len(saga.ENDINGS)
        nbaris = (n + 1) // 2
        baris = GalleryScene.pilih // 2                    # gulir supaya kartu terpilih selalu terlihat
        if baris < GalleryScene.atas:
            GalleryScene.atas = baris
        elif baris >= GalleryScene.atas + self.BARIS:
            GalleryScene.atas = baris - self.BARIS + 1
        GalleryScene.atas = max(0, min(GalleryScene.atas, nbaris - self.BARIS))
        atas = GalleryScene.atas
        for i, (eid, title, desc) in enumerate(saga.ENDINGS):
            ok = eid in got
            b = i // 2 - atas
            if not 0 <= b < self.BARIS:
                continue
            x = 110 if i % 2 == 0 else SW // 2 + 20
            y = 122 + b * 80
            r = pygame.Rect(x, y, SW // 2 - 130, 68)
            sel = i == GalleryScene.pilih
            panel(scr, r, color=(70, 60, 30) if sel else ((40, 40, 70) if ok else (30, 30, 40)), alpha=240)
            if sel:
                pygame.draw.rect(scr, YELLOW, r.inflate(10, 10), 4, border_radius=14)
                if ok:
                    pill(scr, pygame.Rect(r.right - 150, r.y + 8, 136, 26), (58, 158, 92), False)
                    text(scr, "OK: tonton", r.right - 82, r.y + 11, 20, WHITE, "center", shadow=False)
            judul = f"{i + 1}. " + (title if ok else "? ? ?")
            maxw = r.w - 40 - (156 if sel and ok else 0)          # jangan menabrak tombol "OK: tonton"
            if font(27).size(judul)[0] > maxw:
                while len(judul) > 4 and font(27).size(judul + "...")[0] > maxw:
                    judul = judul[:-1]
                judul = judul.rstrip() + "..."
            text(scr, judul, r.x + 20, r.y + 6, 27, YELLOW if ok else GREY)
            ket = desc if ok else saga.CLUE.get(eid, "Belum terbuka. Coba pilihan lain dalam cerita.")
            for k, line in enumerate(wrap(ket, 20, r.w - 40)[:2]):
                text(scr, line, r.x + 20, r.y + 34 + k * 16, 17, WHITE if ok else (200, 190, 150))
        if nbaris > self.BARIS:                            # penanda gulir
            if atas > 0:
                pygame.draw.polygon(scr, YELLOW, [(SW // 2 - 12, 114), (SW // 2 + 12, 114), (SW // 2, 104)])
            if atas + self.BARIS < nbaris:
                yb = 122 + self.BARIS * 80 - 4
                pygame.draw.polygon(scr, YELLOW, [(SW // 2 - 14, yb), (SW // 2 + 14, yb), (SW // 2, yb + 12)])
            tinggi = self.BARIS * 80 - 12
            pygame.draw.rect(scr, (50, 50, 70), (SW - 70, 122, 8, tinggi), border_radius=4)
            th = max(30, tinggi * self.BARIS // nbaris)
            ty = 122 + (tinggi - th) * atas // max(1, nbaris - self.BARIS)
            pygame.draw.rect(scr, YELLOW, (SW - 70, ty, 8, th), border_radius=4)
        if self.msg:
            text(scr, self.msg, SW // 2, SH - 74, 24, ORANGE, "center")
        text(scr, "Panah: pilih & gulir   Enter: tonton lagi   Esc: kembali", SW // 2, SH - 40, 26, GREY, "center")


def gender_tx(s):
    import gender
    return gender.tx(s)
