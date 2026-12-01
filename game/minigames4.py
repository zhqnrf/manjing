"""Minigame barista: racik kopi sesuai resep.

Pelanggan memesan minuman. Tahan tombol 1-5 untuk menuang bahan ke gelas (espresso, susu, air, gula aren, es)
sampai garis takaran resep, lalu Enter untuk menyajikan. Ketepatan takaran & urutan menentukan nilai."""
import math
import random

import pygame

from engine import (W, H, S, SW, SH, WHITE, YELLOW, GREEN, RED, CREAM, ORANGE, CONFIRM, text, panel, rupiah, font)
from scenes import Scene
import sprites as sp
import data

BAHAN = [("Espresso", (70, 40, 26)), ("Susu", (246, 238, 222)), ("Air", (196, 226, 240)),
         ("Gula Aren", (176, 104, 40)), ("Es Batu", (220, 240, 250))]
KEYS = [(pygame.K_1, pygame.K_KP1), (pygame.K_2, pygame.K_KP2), (pygame.K_3, pygame.K_KP3),
        (pygame.K_4, pygame.K_KP4), (pygame.K_5, pygame.K_KP5)]
# resep: daftar (bahan, takaran 0..1 dari tinggi gelas), urut dari bawah
MENU = [
    ("Espresso", [(0, 0.30)]),
    ("Americano", [(0, 0.25), (2, 0.55)]),
    ("Kopi Susu Gula Aren", [(3, 0.15), (0, 0.25), (1, 0.45)]),
    ("Caffe Latte", [(0, 0.25), (1, 0.60)]),
    ("Es Kopi Susu", [(4, 0.25), (0, 0.25), (1, 0.40)]),
]
RATE = 0.006          # isi gelas per frame saat tombol ditahan


class CoffeeScene(Scene):
    TIME = 60 * 70

    def track(self):
        return "kerja"

    def __init__(self, game, done, pay=1.0):
        super().__init__(game)
        self.done = done
        self.pay = pay
        self.time = self.TIME
        self.count = 160
        self.over = 0
        self.scores = []
        self.money = 0
        self.msg = None
        self.steam = []
        self.new_order()

    def new_order(self):
        self.order = random.choice(MENU)
        self.layers = []          # [bahan, jumlah]
        self.pouring = None
        self.serve_t = 0
        self.cust = data.PLAYER_LOOK if False else random.choice(sp.look_pool())

    def filled(self):
        return sum(a for _, a in self.layers)

    def grade(self):
        """Nilai 0..1: kesamaan takaran per bahan + urutan lapisan."""
        recipe = self.order[1]
        want = {}
        for k, a in recipe:
            want[k] = want.get(k, 0) + a
        got = {}
        for k, a in self.layers:
            got[k] = got.get(k, 0) + a
        keys = set(want) | set(got)
        err = sum(abs(want.get(k, 0) - got.get(k, 0)) for k in keys)
        amt = max(0.0, 1 - err / max(0.25, sum(want.values())))
        order_ok = [k for k, _ in recipe] == [k for k, a in self.layers if a > 0.02][:len(recipe)]
        return amt * (1.0 if order_ok else 0.8)

    def update(self):
        super().update()
        for s in self.steam:
            s[1] -= 0.5
            s[2] -= 1
        self.steam = [s for s in self.steam if s[2] > 0]
        if self.msg:
            self.msg[2] -= 1
            if self.msg[2] <= 0:
                self.msg = None
        if self.count > 0:
            self.count -= 1
            return
        if self.time <= 0:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                n = len(self.scores)
                avg = sum(self.scores) / n if n else 0
                self.done({"perfect": sum(1 for s in self.scores if s >= 0.9),
                           "good": sum(1 for s in self.scores if 0.6 <= s < 0.9),
                           "miss": sum(1 for s in self.scores if s < 0.6), "money": self.money,
                           "frac": avg * min(1.0, n / 6), "drinks": n})
            return
        self.time -= 1
        if self.serve_t:
            self.serve_t -= 1
            if self.serve_t == 0:
                self.new_order()
            return
        pour = None
        for k in range(5):
            if self.inp.h(*KEYS[k]):
                pour = k
                break
        if pour is not None and self.filled() < 1.0:
            if not self.layers or self.layers[-1][0] != pour:
                self.layers.append([pour, 0.0])
            self.layers[-1][1] = min(self.layers[-1][1] + RATE, self.layers[-1][1] + 1.0 - self.filled())
            if pour == 0 and self.t % 4 == 0:
                self.steam.append([150 + random.uniform(-6, 6), 96, 40])
            if self.t % 9 == 0:
                self.sfx.play("blip")
        self.pouring = pour
        if self.inp.p(pygame.K_BACKSPACE, pygame.K_x) and self.layers:
            self.layers = []
            self.sfx.play("back")
            self.msg = ["Gelas dibuang, ulangi.", ORANGE, 60]
        if self.inp.p(pygame.K_RETURN, pygame.K_SPACE) and self.layers:
            g = self.grade()
            self.scores.append(g)
            tip = int((4000 * g + (2000 if g >= 0.9 else 0)) * self.pay)
            self.money += tip
            if g >= 0.9:
                self.msg = [f"Enak banget! +{rupiah(tip)}", GREEN, 80]
                self.sfx.play("coin")
            elif g >= 0.6:
                self.msg = [f"Lumayan. +{rupiah(tip)}", YELLOW, 80]
                self.sfx.play("select")
            else:
                self.msg = [f"Hmm, rasanya aneh... +{rupiah(tip)}", RED, 80]
                self.sfx.play("bad")
            self.serve_t = 50

    # ------------------------------------------------------------ gambar
    def draw(self, low):
        low.fill((92, 64, 46))
        pygame.draw.rect(low, (120, 86, 60), (0, 0, W, 70))
        for x in range(0, W, 26):                                   # papan kayu dinding
            pygame.draw.line(low, (104, 74, 52), (x, 0), (x, 70))
        pygame.draw.rect(low, (40, 30, 26), (190, 10, 110, 44))     # papan menu kapur
        for k in range(4):
            pygame.draw.line(low, (220, 220, 210), (198, 18 + k * 9), (260 - (k % 2) * 14, 18 + k * 9))
        # pelanggan di balik meja
        sp.draw_person(low, self.cust, 250, 128, "idle", (self.t // 30) % 2, -1)
        pygame.draw.rect(low, (60, 40, 30), (0, 110, W, 70))         # meja bar
        pygame.draw.rect(low, (150, 106, 70), (0, 108, W, 6))
        # mesin espresso
        mx = 110
        pygame.draw.rect(low, (30, 30, 34), (mx - 2, 54, 84, 58), border_radius=4)
        pygame.draw.rect(low, (190, 196, 204), (mx, 56, 80, 54), border_radius=4)
        pygame.draw.rect(low, (150, 156, 166), (mx, 56, 80, 10), border_radius=4)
        pygame.draw.circle(low, (40, 40, 46), (mx + 14, 76), 6)
        pygame.draw.circle(low, (240, 80, 70) if self.pouring == 0 else (120, 40, 40), (mx + 14, 76), 3)
        pygame.draw.rect(low, (40, 40, 46), (mx + 30, 86, 22, 6))   # portafilter
        pygame.draw.rect(low, (40, 40, 46), (mx + 38, 92, 6, 6))
        if self.pouring == 0:
            pygame.draw.line(low, (70, 40, 26), (mx + 41, 98), (mx + 41, 106), 2)
        for x, y, life in self.steam:
            pygame.draw.circle(low, (236, 236, 240), (int(x), int(y)), 2 if life > 20 else 1)
        sp.draw_person(low, data.PLAYER_LOOK | {"apron": True}, 70, 128, "punch" if self.pouring is not None else "idle",
                       0, 1)

    def draw_ui(self, scr):
        panel(scr, (12, 12, SW - 24, 64), alpha=210)
        text(scr, "RACIK KOPI", 30, 28, 36, YELLOW)
        n = len(self.scores)
        text(scr, f"Tersaji {n}   Sempurna {sum(1 for s in self.scores if s >= 0.9)}", 330, 32, 28, CREAM)
        text(scr, rupiah(self.money), SW - 230, 28, 36, GREEN, "right")
        secs = max(0, self.time // 60)
        text(scr, f"{secs} dtk", SW - 40, 28, 36, RED if secs < 10 else WHITE, "right")
        # kartu pesanan
        name, recipe = self.order
        panel(scr, (SW - 420, 96, 390, 110 + 34 * len(recipe)))
        text(scr, "PESANAN", SW - 400, 112, 22, (190, 190, 210))
        text(scr, name, SW - 400, 136, 34, YELLOW)
        for k, (bi, amt) in enumerate(recipe):
            bn, col = BAHAN[bi]
            y = 180 + k * 34
            pygame.draw.circle(scr, (20, 20, 24), (SW - 388, y + 12), 11)
            pygame.draw.circle(scr, col, (SW - 388, y + 12), 9)
            text(scr, f"{k + 1}. {bn}  ({int(amt * 100)}%)", SW - 368, y, 26, WHITE)
        # gelas besar
        gx, gy, gw, gh = SW // 2 - 80, 170, 160, 300
        pygame.draw.rect(scr, (20, 20, 26), (gx - 6, gy - 6, gw + 12, gh + 12), border_radius=14)
        pygame.draw.rect(scr, (230, 240, 246), (gx, gy, gw, gh), border_radius=10)
        y = gy + gh
        for bi, amt in self.layers:
            hgt = int(gh * amt)
            col = BAHAN[bi][1]
            if bi == 4:
                pygame.draw.rect(scr, (200, 226, 240), (gx + 4, y - hgt, gw - 8, hgt))
                for k in range(max(1, hgt // 26)):
                    pygame.draw.rect(scr, (250, 252, 255), (gx + 14 + (k % 3) * 44, y - 22 - k * 24, 30, 22), border_radius=5)
            else:
                pygame.draw.rect(scr, col, (gx + 4, y - hgt, gw - 8, hgt))
            y -= hgt
        # garis takaran resep (kumulatif)
        acc = 0.0
        for k, (bi, amt) in enumerate(recipe):
            acc += amt
            ly = gy + gh - int(gh * acc)
            for x in range(gx + 4, gx + gw - 4, 14):
                pygame.draw.line(scr, (240, 70, 70), (x, ly), (x + 8, ly), 3)
            text(scr, BAHAN[bi][0], gx + gw + 14, ly - 12, 22, (240, 200, 200))
        pygame.draw.rect(scr, (255, 255, 255), (gx + 10, gy + 10, 10, gh - 20), border_radius=5)      # kilau kaca
        # tombol bahan
        for k, (bn, col) in enumerate(BAHAN):
            r = pygame.Rect(70 + k * 230, SH - 88, 210, 64)
            held = self.pouring == k
            pygame.draw.rect(scr, (20, 14, 12), r.inflate(6, 6), border_radius=16)
            pygame.draw.rect(scr, (255, 236, 190) if held else (255, 248, 232), r.move(0, 3 if held else 0), border_radius=14)
            pygame.draw.circle(scr, col, (r.x + 34, r.centery + (3 if held else 0)), 18)
            pygame.draw.circle(scr, (40, 30, 30), (r.x + 34, r.centery + (3 if held else 0)), 18, 2)
            text(scr, bn, r.x + 62, r.y + 18 + (3 if held else 0), 26, (60, 40, 30), shadow=False)
            pygame.draw.circle(scr, (250, 196, 60), (r.x + 8, r.y + 8), 15)
            text(scr, str(k + 1), r.x + 8, r.y - 3, 22, (60, 40, 20), "center", shadow=False)
        text(scr, "Tahan 1-5: tuang   Enter: sajikan   Backspace: buang", 60, 96, 24, CREAM)
        if self.msg:
            text(scr, self.msg[0], SW // 2, 128, 36, self.msg[1], "center")
        if self.count > 0:
            panel(scr, (SW // 2 - 420, 240, 840, 190))
            text(scr, "Kopi Senja Selamanya buka!", SW // 2, 260, 36, YELLOW, "center")
            text(scr, "Tahan tombol bahan sampai cairan menyentuh garis merah resep, urut dari bawah.", SW // 2, 312, 26,
                 WHITE, "center")
            text(scr, "Enter untuk menyajikan. Makin pas takarannya, makin besar tipnya.", SW // 2, 350, 26, CREAM,
                 "center")
        if self.time <= 0:
            panel(scr, (SW // 2 - 330, SH // 2 - 100, 660, 220))
            text(scr, "SHIFT SELESAI!", SW // 2, SH // 2 - 80, 56, YELLOW, "center")
            text(scr, f"{len(self.scores)} minuman, tip {rupiah(self.money)}", SW // 2, SH // 2 - 10, 36, GREEN, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 55, 30, CREAM, "center")



# ====================================================================== MANDI
class MandiScene(Scene):
    """Mandi pakai gayung: byur! Badan bersih lagi."""
    LEN = 170

    def track(self):
        return None

    def __init__(self, game, then):
        super().__init__(game)
        self.then = then
        self.drops = []

    def update(self):
        super().update()
        t = self.t
        if t in (30, 75, 120):
            self.sfx.play("st_pulau")
            import fx
            fx.boom(SW // 2 + 60, 250, "BYUR!", 1.0, (120, 200, 255))
        if t % 45 > 28 and t % 45 < 40:
            for _ in range(4):
                self.drops.append([172 + random.uniform(-6, 6), 104.0, random.uniform(-1.0, 1.0), random.uniform(0, 1), 34])
        for d in self.drops:
            d[0] += d[2]
            d[1] += 2.2 + d[3]
            d[4] -= 1
        self.drops = [d for d in self.drops if d[4] > 0 and d[1] < 172]
        if t > self.LEN or (t > 25 and self.inp.p(CONFIRM)):
            then, self.then = self.then, None
            if then:
                then()

    def draw(self, low):
        low.fill((170, 206, 214))
        for y in range(0, H, 12):                                       # keramik dinding
            pygame.draw.line(low, (150, 190, 200), (0, y), (W, y))
        for x in range(0, W, 12):
            pygame.draw.line(low, (150, 190, 200), (x, 0), (x, 120))
        pygame.draw.rect(low, (110, 140, 150), (0, 120, W, 60))
        pygame.draw.rect(low, (70, 140, 180), (210, 92, 80, 40))        # bak mandi
        pygame.draw.rect(low, (120, 190, 220), (214, 96, 72, 10))
        pygame.draw.rect(low, (40, 90, 120), (210, 92, 80, 40), 2)
        sp.draw_person(low, data.PLAYER_LOOK | {"shirt": (236, 236, 236), "top": "kaos"}, 168, 160, "idle",
                       (self.t // 20) % 2, 1)
        # gayung di atas kepala
        ph = self.t % 45
        pour = ph >= 28
        gx, gy = (176, 98) if pour else (196, 112)          # gayung diangkat ke atas kepala lalu diguyur
        pygame.draw.ellipse(low, (30, 20, 16), (gx - 8, gy - 5, 16, 11))
        pygame.draw.ellipse(low, (240, 120, 60), (gx - 7, gy - 4, 14, 9))
        hx, hy = (gx + 10, gy - 4) if pour else (gx + 9, gy + 4)
        pygame.draw.line(low, (240, 120, 60), (gx + 5, gy), (hx, hy), 3)
        if pour:
            pygame.draw.line(low, (190, 230, 250), (gx - 2, gy + 4), (gx - 4, gy + 12), 3)
        for x, y, vx, vy, life in self.drops:
            pygame.draw.line(low, (220, 240, 255), (int(x), int(y)), (int(x), int(y) + 3))
        for k in range(10):                                             # uap tipis
            x = (k * 37 + self.t // 2) % W
            y = 20 + (k * 13 + self.t // 4) % 40
            low.set_at((x, y), (200, 226, 232))
            low.set_at((x + 1, y), (200, 226, 232))

    def draw_ui(self, scr):
        text(scr, "Mandi dulu biar segar...", SW // 2, 40, 40, WHITE, "center")
        if self.t > 25:
            text(scr, "Enter: selesai", SW // 2, SH - 50, 26, CREAM, "center")
