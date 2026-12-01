"""Scene dasar, menu, dialog, judul, bantuan, ending."""
import math
import random
import pygame

from engine import (hilite, pill, W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, BLUE,
                    CONFIRM, BACK, UP, DOWN, LEFT, RIGHT, text, wrap, panel, rupiah, bar,
                    load_game, save_game, delete_save, new_state, list_profiles, DIFFS, PROFILES,
                    save_settings, wipe_all, DEFAULT_SETTINGS)
import sprites as sp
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
        h = 90 + len(lines) * 26 + len(self.options) * 40
        x = (SW - self.width) // 2
        y = getattr(self, "top", None) or (SH - h) // 2
        if getattr(self, "bottom", False):
            y = SH - h - 24
        panel(scr, (x, y, self.width, h))
        text(scr, self.title, SW // 2, y + 20, 40, YELLOW, "center")
        pygame.draw.line(scr, (90, 84, 120), (x + 40, y + 60), (x + self.width - 40, y + 60), 2)
        yy = y + 72
        for s in lines:
            text(scr, s, x + 30, yy, 28, CREAM)
            yy += 26
        if lines:
            yy += 8
        for k, (label, value, ok) in enumerate(self.options):
            sel = k == self.i
            col = ((30, 20, 30) if sel else WHITE) if ok else (110, 110, 120)
            if sel:
                pill(scr, (x + 18, yy - 4, self.width - 36, 36), (255, 196, 60) if ok else (90, 90, 110))
                if not ok:
                    col = (200, 200, 210)
                ay = yy + 14
                pygame.draw.polygon(scr, col, [(x + 32, ay - 7), (x + 44, ay), (x + 32, ay + 7)])
            text(scr, label, x + 58, yy, 32, col, shadow=not sel)
            yy += 40


# ------------------------------------------------------------ latar cerita
def bg_sky(low, top, bottom):
    for y in range(H):
        k = y / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3))
        pygame.draw.line(low, c, (0, y), (W, y))


def bg_desa(low, t, people=True):
    bg_sky(low, (120, 190, 250), (230, 240, 255))
    pygame.draw.circle(low, (255, 240, 170), (260, 35), 14)
    pygame.draw.polygon(low, (90, 140, 110), [(0, 110), (70, 50), (150, 110)])
    pygame.draw.polygon(low, (70, 120, 95), [(100, 110), (190, 40), (290, 110)])
    pygame.draw.polygon(low, (90, 140, 110), [(230, 110), (300, 65), (360, 110)])
    pygame.draw.rect(low, (110, 170, 70), (0, 110, W, 70))
    for i in range(8):
        pygame.draw.line(low, (90, 150, 55), (0, 116 + i * 8), (W, 116 + i * 8))
    # rumah
    pygame.draw.rect(low, (170, 120, 80), (30, 100, 60, 40))
    pygame.draw.polygon(low, (150, 60, 50), [(24, 100), (60, 78), (96, 100)])
    pygame.draw.rect(low, (90, 60, 40), (52, 116, 14, 24))
    pygame.draw.rect(low, (200, 230, 250), (36, 108, 10, 8))
    pygame.draw.rect(low, (200, 120, 70), (0, 140, W, 40))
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


def bg_kota(low, t):
    bg_sky(low, (250, 170, 110), (255, 220, 160))
    skyline(low, t * 0.2, (190, 120, 110), 3, 140, 30, 90)
    skyline(low, t * 0.4, (150, 90, 90), 7, 140, 20, 60)
    pygame.draw.rect(low, (120, 120, 125), (0, 140, W, 10))
    pygame.draw.rect(low, (55, 55, 60), (0, 150, W, 30))
    # terminal
    pygame.draw.rect(low, (90, 130, 160), (20, 95, 120, 45))
    pygame.draw.rect(low, (60, 90, 120), (14, 90, 132, 6))
    pygame.draw.rect(low, (230, 230, 230), (40, 100, 80, 10))
    sp.draw_person(low, data.PLAYER_LOOK, 180, 146, "idle", (t // 30) % 2, -1)
    sp.draw_person(low, data.LOOK_RATNA, 205, 146, "idle", (t // 30) % 2, -1)


BACKGROUNDS = {"desa": bg_desa, "bus": bg_bus, "kota": bg_kota}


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
        self.enter_line()

    STAGES = ("rumah",)

    def enter_line(self):
        """Baris baru: jalankan aksi panggung, atau efek kata kunci biasa."""
        bg, who, msg = self.lines[self.k]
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
            self.stage.on_line(who, msg, self.acts[self.k])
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
        else:
            BACKGROUNDS.get(bg, bg_kota)(low, self.t)
        low.scroll(0, -30)
        sp.shift_queue(0, -30)
        low.fill(low.get_at((0, H - 31)), (0, H - 30, W, 30))

    def draw_ui(self, scr):
        bg, who, msg = self.lines[self.k]
        if self.stage is not None and bg in self.STAGES:
            self.stage.draw_over(scr)
        r = (40, SH - 210, SW - 80, 190)
        panel(scr, r)
        tx = r[0] + 30
        if who:
            import portrait
            w = portrait.draw_box(scr, r[0] + 18, r[1] + r[3] - 12, who, portrait.auto_expr(who, msg), self.name)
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

    def __init__(self, game, title, lines, on_done, good=True):
        super().__init__(game)
        self.title = title
        self.lines = lines
        self.on_done = on_done
        self.good = good

    def update(self):
        super().update()
        if self.t > 30 and self.inp.p(CONFIRM):
            self.sfx.play("select")
            self.on_done()

    def draw(self, low):
        low.fill((20, 25, 45) if self.good else (45, 20, 25))
        for i in range(0, W, 16):
            pygame.draw.line(low, (30, 35, 60) if self.good else (60, 30, 35),
                             (i + (self.t // 2) % 16, 0), (i + (self.t // 2) % 16 - 60, H))

    def draw_ui(self, scr):
        text(scr, self.title, SW // 2, 90, 64, YELLOW if self.good else RED, "center")
        y = 190
        for s in self.lines:
            for line in wrap(s, 34, SW - 260):
                text(scr, line, SW // 2, y, 34, WHITE, "center")
                y += 38
            y += 6
        if self.t > 30 and (self.t // 20) % 2:
            text(scr, "Tekan Enter untuk lanjut", SW // 2, SH - 70, 30, CREAM, "center")


# ------------------------------------------------------------------ judul
class TitleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.menu = None
        self.walkers = [(random.uniform(0, W), random.choice([-1, 1]), sp.random_look(),
                         random.uniform(0.3, 0.6)) for _ in range(7)]
        self.make_menu()
        from updater import UPDATER, is_frozen
        if is_frozen() and not getattr(game, "update_checked", False):
            game.update_checked = True
            UPDATER.check()

    def make_menu(self):
        opts = [("Main Cerita (Profil)", "play"),
                ("Tata Cara Main", "help"),
                ("Pengaturan", "settings"),
                ("Galeri Ending", "gallery"),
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
        m.update(self.inp, self.sfx)
        if m.done and self.menu is m:
            self.make_menu()
        self.walk_people()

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
        text(scr, "Cerita perantau mencari kerja di Pulau Jawa", SW // 2, 172, 30, CREAM, "center")
        self.menu.draw(scr)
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
    if st.get("done"):
        return f"Profil {n}: {st.get('name')} - TAMAT (Rumah Impian)"
    if st.get("failed"):
        return f"Profil {n}: {st.get('name')} - pulang kampung (mulai ulang)"
    return f"Profil {n}: {st.get('name')} - Hari {st['day']}, {city}, {rupiah(st['money'])}"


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
        if not st.get("done") and not st.get("failed"):
            opts.append(("Lanjutkan", "load"))
        opts += [("Mulai ulang dari awal (reset)", "reset"), ("Hapus profil", "delete"), ("Batal", "no")]

        def sub(v):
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
        self.menu = Menu(f"PROFIL {n}: {st.get('name')}", opts, sub, lambda: None, [profile_label(n, st)],
                         width=900)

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


def start_new(game, n, name, gender="l"):
    """Profil baru langsung mulai cerita (tingkat kesulitan tetap Normal)."""
    from city import CityScene
    import story
    import gender as gmod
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
    ROWS = [("music", "Volume musik"), ("lagu", "Lagu latar"), ("sfx", "Volume efek suara"),
            ("fullscreen", "Layar penuh"),
            ("text_speed", "Kecepatan teks"), ("shake", "Getar layar saat gelut"),
            ("hints", "Tampilkan petunjuk 'Tujuan'"), ("reset", "Kembalikan ke awal"),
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
        elif key in ("fullscreen", "shake", "hints") and (d or ok):
            self.s[key] = not self.s[key]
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
        low.fill((25, 30, 50))

    def draw_ui(self, scr):
        text(scr, "PENGATURAN", SW // 2, 40, 64, YELLOW, "center")
        y = 118
        speeds = ["Lambat", "Normal", "Cepat"]
        for k, (key, label) in enumerate(self.ROWS):
            sel = k == self.i
            if sel:
                hilite(scr, (150, y - 6, SW - 300, 44))
            col = YELLOW if sel else WHITE
            if key == "wipe":
                col = RED if sel else (230, 140, 140)
            text(scr, label, 180, y, 32, col)
            vx = SW - 480
            if key in ("music", "sfx"):
                bar(scr, vx, y + 6, 240, 22, self.s[key] / 10, GREEN)
                text(scr, str(self.s[key]), vx + 260, y, 32, WHITE)
            elif key == "text_speed":
                text(scr, f"< {speeds[self.s[key]]} >", vx, y, 32, WHITE)
            elif key == "lagu":
                from engine import TRACK_TITLE
                v = self.s.get("lagu", "auto")
                text(scr, f"< {TRACK_TITLE.get(v, 'Otomatis (ikut tempat)')} >", vx, y, 30,
                     WHITE if v in TRACK_TITLE else GREEN)
            elif key in ("fullscreen", "shake", "hints"):
                text(scr, "< YA >" if self.s[key] else "< TIDAK >", vx, y, 32, GREEN if self.s[key] else GREY)
            y += 48
        if self.msg:
            text(scr, self.msg, SW // 2, SH - 100, 28, ORANGE, "center")
        text(scr, "Atas/Bawah pilih   Kiri/Kanan ubah   Enter pilih   Esc kembali", SW // 2, SH - 50, 26,
             GREY, "center")


# ------------------------------------------------------------------ tata cara main
HELP_PAGES = [
    ("TUJUAN PERMAINAN", [
        "Kamu adalah perantau dari Desa Rejoso yang mencari kerja tetap.",
        "Batas waktu: 21 hari. Dapat kerja = tamat dengan ending sesuai posisi yang didapat.",
        "Ada 7 lowongan di 3 kota. Teller Bank Nusa Makmur di Jakarta = ending terbaik.",
        "Misi sampingan (kirim uang ke Ibu, kalahkan 3 preman, dll) menambah bintang ending.",
        "Bingung mau ngapain? Lihat tulisan 'Tujuan' kuning di atas layar, atau tekan TAB.",
    ]),
    ("WAKTU, ENERGI & UANG", [
        "Sehari ada 4 waktu: Pagi, Siang, Sore, Malam. Kerja, kursus & wawancara makan 1 waktu.",
        "Setiap kerja butuh energi. Energi pulih dengan tidur, istirahat di masjid, atau duduk di taman.",
        "Tidur di kos bayar per malam + makan Rp 15.000. Di rumah sendiri & rumah Paman gratis.",
        "Bokek? Tidur di serambi masjid (malam) gratis, tapi energi cuma 60.",
        "Malam hari kebanyakan tempat tutup, tapi preman muncul di gang.",
    ]),
    ("KOTA & PERJALANAN", [
        "Satu pulau besar (Pulau Manjing) dengan 4 daerah: Desa Rejoso, Bandung, Jakarta, Surabaya.",
        "Jalan kaki ke mana saja lewat jalan raya, atau naik bus/kereta di Terminal/Stasiun. Pindah pulau harus naik kapal dari Pelabuhan.",
        "Perjalanan butuh ongkos dan waktu. Lewat tengah malam = sampai besok pagi.",
        "Bayaran kerja beda tiap kota: Jakarta paling besar, desa paling kecil.",
        "Peta mini di bawah layar menunjukkan posisimu (titik biru) dan bangunan (kotak kuning).",
    ]),
    ("KERJA & MELAMAR", [
        "Warung: tekan 1-4 sesuai pesanan. Ojol: W/S pindah jalur, ambil paket, hindari lubang.",
        "Sawah & Pelabuhan: tekan SPASI saat penanda di zona hijau.",
        "Skill naik lewat kursus (Fotokopi Berkah, BLK Jakarta +2, Kursus Cak Har).",
        "Reputasi naik kalau kerja bagus, menang gelut, dan menyelesaikan misi.",
        "Melamar butuh CV. Pusat Karir buka Pagi & Siang. Wawancara: pilih jawaban yang jujur & sopan.",
    ]),
    ("GELUT", [
        "Kontrol: A/D gerak, W lompat, S tangkis, F pukul, G tendang, H jurus (bisa juga Panah + J/K/L).",

        "Serangan yang kena bisa disambung: pukul, pukul, tendang = COMBO.",
        "Bar 'Semangat' penuh = Jurus Kepepet (serangan dash kuat).",
        "Gelut terjadi di cerita: copet, preman di gang malam hari, dan debt collector.",
    ]),
    ("TOMBOL & AKUN", [
        "Di pulau: WASD/Panah jalan 8 arah, tahan Shift lari, E/Enter masuk & ngobrol, TAB Buku Catatan, P Peta, Esc jeda.",
        "Radar bundar (kanan bawah) & bintang kuning menunjukkan tujuan misi. Di Peta (P) bisa pasang tanda GPS.",
        "Buku Catatan: daftar misi, pesan HP, status, dan semua lowongan beserta syaratnya.",
        "Profil: 3 slot save. Bisa lanjut, reset dari awal, atau hapus lewat menu Main Cerita.",
        "Game tersimpan otomatis saat tidur, pindah kota, dan menyelesaikan kerja.",
        "F11 layar penuh, M musik on/off. Pengaturan: volume, kecepatan teks, getar layar, dll.",
        "Grafis pulau & orang: Kenney (www.kenney.nl), lisensi CC0. Terima kasih, Kenney!",
    ]),
]


class HelpScene(Scene):
    def __init__(self, game, back=None):
        super().__init__(game)
        self.back = back or (lambda: game.change(TitleScene(game)))
        self.page = 0

    def update(self):
        super().update()
        if self.inp.p(LEFT):
            self.page = (self.page - 1) % len(HELP_PAGES)
            self.sfx.play("page")
        elif self.inp.p(RIGHT) or self.inp.p(CONFIRM):
            if self.inp.p(CONFIRM) and self.page == len(HELP_PAGES) - 1:
                self.back()
                return
            self.page = (self.page + 1) % len(HELP_PAGES)
            self.sfx.play("page")
        elif self.inp.p(BACK):
            self.sfx.play("back")
            self.back()

    def draw(self, low):
        low.fill((25, 30, 50))
        for i in range(5):
            sp.draw_person(low, sp.random_look(random.Random(i + self.page * 7)), 40 + i * 60, 172,
                           "walk", (self.t // 8 + i) % 4, 1)

    def draw_ui(self, scr):
        head, lines = HELP_PAGES[self.page]
        text(scr, "TATA CARA MAIN", SW // 2, 24, 48, CREAM, "center")
        text(scr, head, SW // 2, 86, 56, YELLOW, "center")
        y = 170
        for s in lines:
            for k, line in enumerate(wrap(s, 32, SW - 220)):
                text(scr, ("- " if k == 0 else "  ") + line, 110, y, 32, WHITE)
                y += 36
            y += 10
        text(scr, f"Halaman {self.page + 1}/{len(HELP_PAGES)}    Kiri/Kanan ganti halaman    Esc kembali",
             SW // 2, SH - 40, 26, GREY, "center")


# ------------------------------------------------------------------ ending
class EndingScene(Scene):
    def __init__(self, game, good, title, body, eid=None):
        super().__init__(game)
        self.good = good
        self.title = title
        self.body = body
        self.eid = eid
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
        if self.t > 60 and self.inp.p(CONFIRM):
            self.game.change(TitleScene(self.game))

    def track(self):
        return "drama" if self.eid in ("pundak", "darah") else "judul"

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
        if self.eid == "darah":
            import akhir
            akhir.bg_penjara(low, self.t)
            return
        if self.good:
            bg_sky(low, (90, 160, 240), (250, 230, 170))
            for i in range(25):
                x = (i * 37 + self.t) % W
                y = (i * 23 + self.t * (1 + i % 3)) % H
                low.fill([(255, 90, 90), (255, 220, 80), (90, 200, 255)][i % 3], (x, y, 2, 3))
            sp.draw_person(low, data.PLAYER_LOOK, W // 2 - 20, 172, "jump" if (self.t // 20) % 2 else "idle", 0, 1)
            sp.draw_person(low, data.LOOK_IBU, W // 2 + 20, 172, "idle", (self.t // 30) % 2, -1)
        else:
            bg_bus(low, self.t)

    def draw_ui(self, scr):
        if self.eid == "pundak":
            import akhir
            akhir.draw_memorial(scr, self)
            return
        st = self.st or {}
        head = "SELAMAT!" if self.good else ("SELAMAT JALAN..." if self.eid == "pundak" else
                                             ("TAMAT." if self.eid == "darah" else "PULANG KAMPUNG..."))
        text(scr, head, SW // 2, 30, 80, YELLOW if self.good else ((210, 220, 255) if self.eid == "pundak" else RED),
             "center")
        import portrait
        portrait.draw_box(scr, 40, SH - 70, st.get("name") or "Yudi", "ketawa" if self.good else ("senyum" if self.eid == "pundak" else "sedih"),
                          st.get("name") or "Yudi", scale=1.6)
        if self.good:
            portrait.draw_box(scr, SW - 40 - int(portrait.PW * 1.6) - 12, SH - 70, "Ibu", "ketawa", scale=1.6,
                              flip=True, bg=((240, 190, 120), (255, 230, 180)))
        text(scr, self.title, SW // 2, 115, 36, WHITE, "center")
        panel(scr, (100, 170, SW - 200, 290))
        y = 190
        for line in wrap(self.body, 30, SW - 260):
            text(scr, line, 130, y, 30, WHITE)
            y += 32
        stats = st.get("stats", {})
        y += 14
        text(scr, f"Hari ke-{st.get('day', 1)}   Uang {rupiah(st.get('money', 0))}   "
                  f"Skill {st.get('skill', 0)}   Reputasi {st.get('rep', 0)}", 130, y, 26, CREAM)
        y += 28
        text(scr, f"Kerja {stats.get('kerja', 0)}x   Gelut menang {stats.get('menang', 0)}x   "
                  f"Melamar {stats.get('lamar', 0)}x   Perjalanan {stats.get('jalan', 0)}x", 130, y, 26, CREAM)
        if self.t > 60 and (self.t // 20) % 2:
            text(scr, "Enter: kembali ke menu", SW // 2, SH - 50, 30, CREAM, "center")


# ------------------------------------------------------------------ update
class UpdateScene(Scene):
    def __init__(self, game, auto=False):
        super().__init__(game)
        from updater import UPDATER, is_frozen
        self.u = UPDATER
        if self.u.state in ("idle", "latest", "error"):
            self.u.check()
        elif auto and self.u.state == "available" and is_frozen():
            self.u.download()          # dari popup: langsung unduh

    def update(self):
        super().update()
        from updater import is_frozen
        u = self.u
        if self.inp.p(BACK) and u.state != "downloading":
            self.game.change(TitleScene(self.game))
            return
        if self.inp.p(CONFIRM):
            if u.state == "available":
                if is_frozen():
                    u.download()
                else:
                    u.error = "Update otomatis hanya untuk versi .exe."
                    u.state = "error"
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
            text(scr, f"Ukuran {u.size / 1048576:.1f} MB.  Enter: unduh & pasang   Esc: nanti saja", SW // 2,
                 SH - 70, 28, CREAM, "center")
        elif u.state == "downloading":
            text(scr, "Mengunduh update" + dots, SW // 2, y, 38, WHITE, "center")
            frac = u.got / u.size if u.size else 0
            bar(scr, SW // 2 - 300, y + 70, 600, 30, frac, GREEN)
            text(scr, f"{u.got / 1048576:.1f} / {u.size / 1048576:.1f} MB", SW // 2, y + 120, 28, CREAM, "center")
        elif u.state == "ready":
            text(scr, "Update siap dipasang!", SW // 2, y, 42, GREEN, "center")
            text(scr, "Game akan tertutup sebentar lalu terbuka lagi dengan versi baru.", SW // 2, y + 60, 30,
                 WHITE, "center")
            text(scr, "Save & pengaturan kamu aman.", SW // 2, y + 100, 30, WHITE, "center")
            text(scr, "Enter: pasang sekarang   Esc: nanti", SW // 2, SH - 70, 28, CREAM, "center")
        elif u.state == "error":
            text(scr, "Gagal cek/unduh update:", SW // 2, y, 36, RED, "center")
            text(scr, u.error, SW // 2, y + 50, 30, WHITE, "center")
            text(scr, "Enter/Esc: kembali", SW // 2, SH - 70, 28, GREY, "center")


# ------------------------------------------------------------------ galeri ending
class GalleryScene(Scene):
    def update(self):
        super().update()
        if self.inp.p(BACK) or self.inp.p(CONFIRM):
            self.sfx.play("back")
            self.game.change(TitleScene(self.game))

    def draw(self, low):
        low.fill((24, 22, 40))
        for i in range(0, W, 16):
            pygame.draw.line(low, (32, 30, 54), (i + (self.t // 3) % 16, 0), (i + (self.t // 3) % 16 - 60, H))

    def draw_ui(self, scr):
        import saga
        got = self.game.settings.get("endings", [])
        text(scr, "GALERI ENDING", SW // 2, 30, 60, YELLOW, "center")
        text(scr, f"Terbuka {sum(1 for e in saga.ENDINGS if e[0] in got)} dari {len(saga.ENDINGS)}", SW // 2, 96, 30,
             CREAM, "center")
        y = 150
        for i, (eid, title, desc) in enumerate(saga.ENDINGS):
            ok = eid in got
            x = 110 if i % 2 == 0 else SW // 2 + 20
            if i % 2 == 0 and i:
                y += 82
            r = pygame.Rect(x, y, SW // 2 - 130, 76)
            panel(scr, r, color=(40, 40, 70) if ok else (30, 30, 40), alpha=240)
            text(scr, f"{i + 1}. " + (title if ok else "? ? ?"), r.x + 20, r.y + 8, 28, YELLOW if ok else GREY)
            for k, line in enumerate(wrap(desc if ok else "Belum terbuka. Coba pilihan lain dalam cerita.", 20,
                                          r.w - 40)[:2]):
                text(scr, line, r.x + 20, r.y + 38 + k * 18, 18, WHITE if ok else GREY)
        text(scr, "Enter/Esc: kembali", SW // 2, SH - 40, 26, GREY, "center")
