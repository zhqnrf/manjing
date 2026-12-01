import math
"""Minigame: narik ojol, jaga warung, wawancara kerja."""
import random
import pygame

from engine import (hilite, W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE,
                    CONFIRM, UP, DOWN, text, wrap, panel, bar, rupiah)
from scenes import Scene, bg_sky, skyline
import sprites as sp
import data


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


# ====================================================================== OJOL
LANES = [122, 142, 162]
OJOL_TIME = 40 * 60


class OjolScene(Scene):
    def track(self):
        return "kerja"

    def __init__(self, game, done, pay=1.0):
        super().__init__(game)
        self.done = done
        self.order_val = int(3000 * pay) // 500 * 500
        self.lane = 1
        self.y = float(LANES[1])
        self.time = OJOL_TIME
        self.speed = 2.0
        self.objs = []
        self.spawn = 50
        self.orders = 0
        self.hits = 0
        self.money = 0
        self.inv = 0
        self.scroll = 0.0
        self.count = 150
        self.over = 0
        self.pops = []

    def lane_free(self, lane, x):
        return all(not (o["lane"] == lane and abs(o["x"] - x) < 50) for o in self.objs)

    def spawn_obj(self):
        x = W + 30
        lanes = [0, 1, 2]
        random.shuffle(lanes)
        n = 2 if random.random() < 0.4 else 1
        placed = 0
        for ln in lanes:
            if placed >= n:
                break
            if not self.lane_free(ln, x):
                continue
            r = random.random()
            kind = "order" if r < 0.45 else ("lubang" if r < 0.75 else "mobil")
            if placed == 1 and kind != "order" and random.random() < 0.5:
                kind = "order"
            self.objs.append({"x": x + random.randint(0, 20), "lane": ln, "k": kind,
                              "c": random.choice([(200, 60, 60), (60, 120, 200), (230, 230, 230),
                                                  (240, 200, 60)])})
            placed += 1

    def player_rect(self):
        return (48, self.y - 9, 26, 9)

    def obj_rect(self, o):
        y = LANES[o["lane"]]
        if o["k"] == "order":
            return (o["x"] - 6, y - 15, 12, 15)
        if o["k"] == "lubang":
            return (o["x"] - 7, y - 5, 14, 5)
        return (o["x"] + 2, y - 13, 36, 12)

    def update(self):
        super().update()
        for p in self.pops:
            p[2] -= 1
            p[1] -= 0.4
        self.pops = [p for p in self.pops if p[2] > 0]
        if self.count > 0:
            self.count -= 1
            self.scroll += 0.5
            return
        if self.time <= 0:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"orders": self.orders, "hits": self.hits, "money": max(0, self.money)})
            return
        self.time -= 1
        prog = 1 - self.time / OJOL_TIME
        self.speed = 2.0 + prog * 2.3
        self.scroll += self.speed

        if self.inp.p(UP) and self.lane > 0:
            self.lane -= 1
            self.sfx.play("move")
        if self.inp.p(DOWN) and self.lane < 2:
            self.lane += 1
            self.sfx.play("move")
        ty = LANES[self.lane]
        if abs(self.y - ty) <= 3:
            self.y = ty
        else:
            self.y += 3 if ty > self.y else -3

        self.spawn -= 1
        if self.spawn <= 0:
            self.spawn_obj()
            self.spawn = random.randint(max(26, int(55 - prog * 25)), max(40, int(85 - prog * 35)))

        if self.inv > 0:
            self.inv -= 1
        pr = self.player_rect()
        keep = []
        for o in self.objs:
            o["x"] -= self.speed * (0.55 if o["k"] == "mobil" else 1.0)
            hit = overlap(pr, self.obj_rect(o)) and abs(LANES[o["lane"]] - self.y) < 10
            if hit and o["k"] == "order":
                self.orders += 1
                self.money += self.order_val
                self.sfx.play("coin")
                rb = f"+{self.order_val / 1000:g}rb".replace(".", ",")
                self.pops.append([o["x"], LANES[o["lane"]] - 20, 50, rb, GREEN])
                continue
            if hit and self.inv == 0:
                self.hits += 1
                self.money -= 4000
                self.inv = 70
                self.sfx.play("bad")
                self.pops.append([60, self.y - 26, 60, "-4rb", RED])
                if o["k"] == "lubang":
                    continue
            if o["x"] > -60:
                keep.append(o)
        self.objs = keep

    def draw(self, low):
        bg_sky(low, (120, 190, 250), (220, 240, 255))
        skyline(low, self.scroll * 0.15, (130, 150, 180), 21, 108, 30, 80)
        skyline(low, self.scroll * 0.4, (100, 120, 150), 8, 108, 20, 55)
        pygame.draw.rect(low, (150, 150, 150), (0, 104, W, 8))
        for x in range(-int(self.scroll) % 16, W, 16):
            pygame.draw.line(low, (125, 125, 125), (x, 104), (x, 111))
        pygame.draw.rect(low, (60, 60, 65), (0, 112, W, 60))
        pygame.draw.rect(low, (150, 150, 150), (0, 172, W, 8))
        for ly in (132, 152):
            for x in range(-int(self.scroll) % 30, W, 30):
                pygame.draw.rect(low, (220, 220, 200), (x, ly, 14, 2))
        for o in sorted(self.objs, key=lambda q: q["lane"]):
            y = LANES[o["lane"]]
            x = int(o["x"])
            if o["k"] == "order":
                bob = int((self.t // 8) % 2)
                sp.package(low, x, y - 2 - bob)
            elif o["k"] == "lubang":
                pygame.draw.ellipse(low, (25, 25, 25), (x - 8, y - 6, 16, 6))
                pygame.draw.ellipse(low, (45, 45, 50), (x - 6, y - 5, 12, 3))
            else:
                sp.car(low, x, y + 1, o["c"], 40)
        if not (self.inv > 0 and (self.t // 4) % 2):
            sp.motor(low, 62, self.y + 1, (30, 160, 80), 1)
            sp.draw_person(low, data.PLAYER_LOOK | {"hat": "helm", "hatc": (30, 160, 80)},
                           55, self.y - 2, "ride", 0, 1)

    def draw_ui(self, scr):
        panel(scr, (12, 12, SW - 24, 60), alpha=200)
        secs = max(0, self.time // 60)
        text(scr, f"Waktu {secs}", 30, 28, 36, YELLOW if secs > 10 else RED)
        text(scr, f"Orderan {self.orders}", 250, 28, 36, WHITE)
        text(scr, f"Tabrakan {self.hits}", 480, 28, 36, WHITE)
        text(scr, rupiah(max(0, self.money)), SW - 40, 28, 36, GREEN, "right")
        for x, y, tm, s, c in self.pops:
            text(scr, s, x * S, y * S, 34, c, "center")
        if self.count > 0:
            msg = "W/S atau Atas/Bawah: pindah jalur" if self.count > 60 else "GAS!"
            text(scr, msg, SW // 2, SH // 2 - 60, 56, YELLOW, "center")
            text(scr, "Ambil paket, hindari lubang & mobil", SW // 2, SH // 2, 34, WHITE, "center")
        if self.time <= 0:
            panel(scr, (SW // 2 - 330, SH // 2 - 120, 660, 240))
            text(scr, "WAKTU HABIS!", SW // 2, SH // 2 - 95, 56, YELLOW, "center")
            text(scr, f"{self.orders} orderan, {self.hits} tabrakan", SW // 2, SH // 2 - 25, 36, WHITE, "center")
            text(scr, f"Dapat {rupiah(max(0, self.money))}", SW // 2, SH // 2 + 20, 40, GREEN, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 75, 30, CREAM, "center")


# ==================================================================== WARUNG
SPOTS = [70, 160, 250]
WARUNG_TIME = 45 * 60
ITEMS = ["Kopi", "Es Teh", "Mie Rebus", "Gorengan"]
ITEMS_SAYUR = ["Bayam", "Tomat", "Cabai", "Wortel"]


def icon_sayur(surf, k, x, y):
    """Ikon sayur 12x12 berpusat (x, y)."""
    x, y = int(x) - 6, int(y) - 6
    r = lambda c, a, b, w, h: pygame.draw.rect(surf, c, (x + a, y + b, w, h))
    if k == 0:      # seikat bayam
        for a, b in ((2, 1), (6, 0), (9, 2), (4, 3), (8, 4)):
            r((60, 150, 60), a, b, 3, 4)
        r((90, 180, 80), 5, 1, 2, 3)
        r((150, 200, 110), 5, 6, 2, 5)
        r((200, 60, 60), 4, 7, 4, 1)
    elif k == 1:    # tomat
        r((210, 50, 40), 2, 3, 9, 8)
        r((230, 80, 60), 1, 4, 11, 6)
        r((250, 150, 130), 3, 4, 2, 2)
        r((60, 140, 60), 4, 1, 5, 2)
        r((60, 140, 60), 6, 0, 1, 2)
    elif k == 2:    # cabai
        for i, (a, b) in enumerate(((1, 3), (5, 2), (8, 4))):
            r((220, 40, 40), a, b + 2, 3, 7)
            r((240, 80, 70), a, b + 2, 1, 5)
            r((70, 150, 60), a, b, 3, 2)
    else:           # wortel
        for a in (2, 6):
            pygame.draw.polygon(surf, (240, 130, 40), [(x + a, y + 4), (x + a + 4, y + 4), (x + a + 2, y + 12)])
            r((80, 170, 70), a, 0, 1, 4)
            r((80, 170, 70), a + 2, 1, 1, 3)
            r((80, 170, 70), a + 3, 0, 1, 4)
ITEM_KEYS = [
    (pygame.K_1, pygame.K_KP1, pygame.K_j),
    (pygame.K_2, pygame.K_KP2, pygame.K_k),
    (pygame.K_3, pygame.K_KP3, pygame.K_l),
    (pygame.K_4, pygame.K_KP4, pygame.K_SEMICOLON),
]


class WarungScene(Scene):
    def track(self):
        return "kerja"

    def __init__(self, game, done, pay=1.0, mode="warung", menu=None):
        super().__init__(game)
        self.done = done
        self.pay = pay
        self.mode = mode
        self.items = ITEMS_SAYUR if mode == "sayur" else ITEMS
        import menu_warung
        self.menu = menu_warung.menu_for(menu) if mode == "warung" else None
        self.menu_key = menu
        if self.menu:
            self.items = [it[0] for it in self.menu[2]]
        self.fly = []            # barang yang melayang ke pembeli
        self.press = [0, 0, 0, 0]
        self.scale_t = 0         # jarum timbangan bergoyang
        self.coins = []
        self.cust = [None, None, None]
        self.delay = [20, 70, 130]
        self.time = WARUNG_TIME
        self.count = 150
        self.over = 0
        self.served = 0
        self.angry = 0
        self.wrong = 0
        self.money = 0
        self.leaving = []
        self.pops = []
        self.flash = 0

    def max_pat(self):
        prog = 1 - self.time / WARUNG_TIME
        return int(560 - prog * 220)

    def update(self):
        super().update()
        self.press = [max(0, p - 1) for p in self.press]
        for f in self.fly:
            f[5] += 1
        self.fly = [f for f in self.fly if f[5] < 22]
        for c in self.coins:
            c[0] += c[2]
            c[1] += c[3]
            c[3] += 0.6
            c[4] -= 1
        self.coins = [c for c in self.coins if c[4] > 0]
        if self.scale_t:
            self.scale_t -= 1
        for c in self.leaving:
            if c.get("hop"):
                c["hop"] -= 1
        for p in self.pops:
            p[2] -= 1
            p[1] -= 0.4
        self.pops = [p for p in self.pops if p[2] > 0]
        for c in self.leaving:
            c["x"] += c["d"] * 1.4
        self.leaving = [c for c in self.leaving if -20 < c["x"] < W + 20]
        if self.flash:
            self.flash -= 1
        if self.count > 0:
            self.count -= 1
            return
        if self.time <= 0:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"served": self.served, "angry": self.angry, "wrong": self.wrong,
                           "money": self.money})
            return
        self.time -= 1

        for i in range(3):
            c = self.cust[i]
            if c is None:
                self.delay[i] -= 1
                if self.delay[i] <= 0:
                    mp = self.max_pat()
                    side = -1 if i == 0 else (1 if i == 2 else random.choice([-1, 1]))
                    lk = sp.random_look()
                    if self.mode == "sayur" and random.random() < 0.75:
                        lk = dict(lk, hat="hijab", hatc=random.choice([(200, 120, 160), (120, 160, 200), (220, 200, 150),
                                                                         (150, 200, 150)]), skirt=True)
                    self.cust[i] = {"want": random.randrange(4), "pat": mp, "max": mp,
                                    "lk": lk, "x": -16 if side < 0 else W + 16,
                                    "arrived": False, "hop": 0}
                continue
            tx = SPOTS[i]
            if not c["arrived"]:
                c["x"] += 1.0 if tx > c["x"] else -1.0
                if abs(c["x"] - tx) < 1.5:
                    c["x"] = tx
                    c["arrived"] = True
                continue
            c["pat"] -= 1
            if c["pat"] <= 0:
                self.angry += 1
                self.sfx.play("bad")
                self.pops.append([tx, 28, 60, "Lama banget!", RED])
                self.release(i, c, -1 if i < 2 else 1)

        for k, keys in enumerate(ITEM_KEYS):
            if self.inp.p(keys):
                self.press[k] = 10
                self.serve(k)

    def release(self, i, c, d):
        c["d"] = d
        self.leaving.append(c)
        self.cust[i] = None
        self.delay[i] = random.randint(60, 150)

    def serve(self, k):
        best = None
        for i, c in enumerate(self.cust):
            if c and c["arrived"] and c["want"] == k:
                if best is None or c["pat"] < self.cust[best]["pat"]:
                    best = i
        if best is None:
            self.wrong += 1
            self.flash = 20
            self.sfx.play("bad")
            self.pops.append([160, 90, 50, "Salah pesanan!", RED])
            for c in self.cust:
                if c and c["arrived"]:
                    c["pat"] = max(1, c["pat"] - 60)
            return
        c = self.cust[best]
        sx, sy = (40 + k * 80) * S, 600
        self.fly.append([k, sx, sy, SPOTS[best] * S + 100, 210, 0])
        self.scale_t = 40 if self.mode == "sayur" else 0
        for _ in range(8):
            self.coins.append([SPOTS[best] * S, 300, random.uniform(-4, 4), random.uniform(-9, -5), 30])
        c["hop"] = 16
        gain = int((1500 + 1000 * c["pat"] / c["max"]) * self.pay) // 500 * 500
        self.money += gain
        self.served += 1
        self.sfx.play("coin")
        self.pops.append([SPOTS[best], 28, 50, f"+{gain // 1000},{(gain % 1000) // 100}rb", GREEN])
        self.release(best, c, 1 if best > 0 else -1)

    def draw(self, low):
        # langit & kota di belakang (lembut, membulat)
        bg_sky(low, (120, 190, 245), (236, 244, 255))
        for k, (x, w, h, c) in enumerate(((10, 40, 70, (170, 186, 214)), (56, 34, 52, (186, 200, 224)),
                                          (96, 50, 84, (160, 178, 208)), (152, 38, 60, (186, 200, 224)),
                                          (196, 56, 92, (164, 180, 210)), (258, 44, 66, (182, 196, 222)))):
            pygame.draw.rect(low, c, (x, 120 - h, w, h + 4), border_top_left_radius=6, border_top_right_radius=6)
            for wy in range(120 - h + 8, 112, 10):
                for wx in range(x + 6, x + w - 6, 9):
                    pygame.draw.rect(low, (214, 226, 242), (wx, wy, 4, 5), border_radius=1)
        for i in range(3):
            cx = (i * 120 + self.t // 6) % (W + 80) - 40
            for dx, r in ((0, 9), (10, 12), (22, 8)):
                pygame.draw.circle(low, (250, 252, 255), (cx + dx, 26 + i * 9), r)
        pygame.draw.rect(low, (176, 172, 166), (0, 104, W, 24))
        for k in range(0, W, 20):
            pygame.draw.line(low, (160, 156, 150), (k, 104), (k, 128))
        low.set_clip((0, 0, W, 125))
        for c in self.leaving + [c for c in self.cust if c]:
            walking = not c.get("arrived") or c in self.leaving
            d = c.get("d", 1 if c["x"] < 160 else -1) if walking else (1 if c["x"] < 160 else -1)
            hop = c.get("hop", 0)
            yy = 152 - (int(abs(math.sin(hop / 16 * math.pi)) * 6) if hop else 0)
            sp.draw_big(low, c["lk"], c["x"], yy, "jump" if hop > 8 else ("walk" if walking else "idle"),
                        (self.t // 7) % 4 if walking else (self.t // 30) % 2, d)
        low.set_clip(None)

    _icons = {}

    def icon_img(self, k, size):
        key = (self.mode, self.menu_key, k, size)
        img = WarungScene._icons.get(key)
        if img is None:
            base = pygame.Surface((14, 14), pygame.SRCALPHA)
            if self.mode == "sayur":
                icon_sayur(base, k, 7, 7)
            elif self.menu:
                import menu_warung
                menu_warung.draw_item(base, self.menu[2][k], 7, 7)
            else:
                sp.icon(base, k, 7, 7)
            out = pygame.Surface((14, 14), pygame.SRCALPHA)
            m = pygame.mask.from_surface(base).to_surface(setcolor=(40, 24, 20, 255), unsetcolor=(0, 0, 0, 0))
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                out.blit(m, (dx, dy))
            out.blit(base, (0, 0))
            img = WarungScene._icons[key] = pygame.transform.scale(out, (size, size))
        return img

    def draw_ui(self, scr):
        # tiang kayu & tenda bergelombang
        for x in (0, SW - 34):
            pygame.draw.rect(scr, (60, 36, 22), (x, 0, 34, SH), border_radius=10)
            pygame.draw.rect(scr, (124, 82, 50), (x + 4, 0, 26, SH), border_radius=8)
            pygame.draw.rect(scr, (150, 104, 66), (x + 8, 0, 6, SH), border_radius=3)
        pygame.draw.rect(scr, (30, 16, 20), (0, 0, SW, 70))
        tent = (60, 150, 80) if self.mode == "sayur" else (self.menu[1] if self.menu else (214, 52, 60))
        for k, x in enumerate(range(-20, SW + 80, 80)):
            col = tent if k % 2 == 0 else (250, 240, 226)
            pygame.draw.rect(scr, col, (x, 0, 80, 64))
            pygame.draw.circle(scr, (30, 16, 20), (x + 40, 66), 42)
            pygame.draw.circle(scr, col, (x + 40, 62), 40)
            pygame.draw.rect(scr, (255, 255, 255, 60) if k % 2 else tuple(min(255, c + 24) for c in tent), (x + 6, 6, 68, 8),
                             border_radius=4)
        pygame.draw.rect(scr, (30, 16, 20), (0, 0, SW, 4))
        # meja kayu membulat
        top = 488
        pygame.draw.rect(scr, (40, 22, 16), (-20, top - 6, SW + 40, SH - top + 30), border_radius=28)
        pygame.draw.rect(scr, (176, 114, 64), (-20, top, SW + 40, 40), border_radius=22)
        pygame.draw.rect(scr, (206, 146, 90), (0, top + 6, SW, 8), border_radius=4)
        pygame.draw.rect(scr, (128, 80, 46), (-20, top + 34, SW + 40, SH - top), border_radius=18)
        for k in range(14):
            y = top + 60 + (k * 37) % 170
            x0 = (k * 173) % SW
            pygame.draw.line(scr, (112, 68, 38), (x0, y), (x0 + 160, y + 4), 3)
        if self.mode == "sayur":
            # tumpukan sayur di atas meja
            for k in range(4):
                cx = (40 + k * 80) * S
                pygame.draw.ellipse(scr, (90, 60, 36), (cx - 80, top - 26, 160, 40))
                pygame.draw.ellipse(scr, (176, 130, 80), (cx - 76, top - 24, 152, 34))
                img = self.icon_img(k, 44)
                for j in range(5):
                    scr.blit(img, (cx - 70 + j * 26, top - 46 + (j % 2) * 10))
            # timbangan gantung
            sx_, sy_ = SW - 210, 150
            pygame.draw.line(scr, (60, 50, 40), (sx_, 70), (sx_, sy_ - 30), 4)
            pygame.draw.circle(scr, (30, 24, 20), (sx_, sy_), 40)
            pygame.draw.circle(scr, (240, 236, 226), (sx_, sy_), 36)
            ang = -math.pi / 2 + (math.sin(self.scale_t / 3) * 0.6 * self.scale_t / 40 if self.scale_t else 0) + 0.4
            pygame.draw.line(scr, (200, 50, 50), (sx_, sy_), (sx_ + math.cos(ang) * 30, sy_ + math.sin(ang) * 30), 4)
            pygame.draw.circle(scr, (30, 24, 20), (sx_, sy_), 5)
            pygame.draw.line(scr, (60, 50, 40), (sx_, sy_ + 40), (sx_, sy_ + 70 + (6 if self.scale_t else 0)), 3)
            pygame.draw.ellipse(scr, (190, 190, 196), (sx_ - 40, sy_ + 66 + (6 if self.scale_t else 0), 80, 22))
            # Ibu berseru menawarkan dagangan (gelembung bicara di bawah timbangan)
            msg = ["Ibu: Sayur, sayur! Seger-seger!", "Ibu: Murah, Bu! Baru metik tadi subuh!",
                   "Ibu: Bayamnya bagus, Bu!", "Ibu: Cabainya pedes, dijamin!"][(self.t // 150) % 4]
            w = text(scr, msg, 0, -100, 26, WHITE).w
            bx_ = SW - 250 - w
            pygame.draw.rect(scr, (30, 20, 20), (bx_ - 4, 116, w + 40, 46), border_radius=23)
            pygame.draw.rect(scr, (60, 150, 80), (bx_, 120, w + 32, 38), border_radius=19)
            pygame.draw.polygon(scr, (60, 150, 80), [(SW - 220, 128), (SW - 196, 140), (SW - 220, 150)])
            text(scr, msg, bx_ + 16, 126, 26, WHITE)
        # kartu menu 1-4
        for k in range(4):
            cx = (40 + k * 80) * S
            r = pygame.Rect(cx - 86, 560 + (6 if self.press[k] else 0), 172, 140)
            sh = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            pygame.draw.rect(sh, (0, 0, 0, 70), (0, 0, r.w, r.h), border_radius=24)
            scr.blit(sh, (r.x + 4, r.y + 8))
            pygame.draw.rect(scr, (30, 18, 14), r.inflate(6, 6), border_radius=26)
            pygame.draw.rect(scr, (255, 244, 224), r, border_radius=24)
            pygame.draw.rect(scr, (255, 255, 255), (r.x + 12, r.y + 8, r.w - 24, 10), border_radius=5)
            img = self.icon_img(k, 70)
            scr.blit(img, img.get_rect(center=(cx, r.y + 56)))
            text(scr, self.items[k], cx, r.y + 100, 28, (70, 40, 30), "center", shadow=False)
            hot = (self.menu[2][k][1] in ("cangkir", "mangkok")) if self.menu else k in (0, 2)
            if self.mode == "warung" and hot:
                for j in range(3):
                    ph = (self.t + j * 14) % 42
                    sx2 = cx - 12 + j * 12 + math.sin((self.t + j * 20) / 8) * 4
                    s2 = pygame.Surface((10, 10), pygame.SRCALPHA)
                    pygame.draw.circle(s2, (255, 255, 255, max(0, 160 - ph * 4)), (5, 5), 4)
                    scr.blit(s2, (sx2, r.y + 10 - ph))
            pygame.draw.circle(scr, (30, 18, 14), (r.x + 16, r.y + 16), 24)
            pygame.draw.circle(scr, (255, 196, 60), (r.x + 16, r.y + 16), 21)
            text(scr, str(k + 1), r.x + 16, r.y + 2, 32, (60, 30, 20), "center", shadow=False)
        # gelembung pesanan
        for i, c in enumerate(self.cust):
            if c and c["arrived"]:
                x = SPOTS[i] * S + 40
                y = 150
                r = pygame.Rect(x, y, 120, 104)
                pygame.draw.rect(scr, (30, 18, 24), r.inflate(8, 8), border_radius=30)
                pygame.draw.polygon(scr, (30, 18, 24), [(x + 10, y + 80), (x - 22, y + 128), (x + 44, y + 96)])
                pygame.draw.rect(scr, (255, 255, 255), r, border_radius=28)
                pygame.draw.polygon(scr, (255, 255, 255), [(x + 14, y + 80), (x - 12, y + 118), (x + 42, y + 92)])
                pygame.draw.circle(scr, (255, 236, 200), (r.centerx, r.y + 42), 34)
                img = self.icon_img(c["want"], 64)
                scr.blit(img, img.get_rect(center=(r.centerx, r.y + 42)))
                f = c["pat"] / c["max"]
                col = (90, 210, 110) if f > 0.5 else ((250, 170, 60) if f > 0.25 else (235, 70, 70))
                bar_r = pygame.Rect(r.x + 14, r.bottom - 22, r.w - 28, 12)
                pygame.draw.rect(scr, (220, 220, 226), bar_r, border_radius=6)
                pygame.draw.rect(scr, col, (bar_r.x, bar_r.y, max(12, int(bar_r.w * f)), bar_r.h), border_radius=6)
        # HUD: kapsul-kapsul
        secs = max(0, self.time // 60)
        chips = [(f"Waktu {secs}", YELLOW if secs > 10 else RED, 24, 210),
                 (f"Dilayani {self.served}", WHITE, 250, 230),
                 (f"Kesal {self.angry}", (255, 150, 150) if self.angry else WHITE, 496, 190),
                 (rupiah(self.money), GREEN, SW - 264, 240)]
        for label, col, x, w in chips:
            r = pygame.Rect(x, 14, w, 52)
            pygame.draw.rect(scr, (12, 10, 20), r.inflate(6, 6), border_radius=29)
            pygame.draw.rect(scr, (34, 30, 54), r, border_radius=26)
            text(scr, label, r.centerx, r.y + 8, 32, col, "center")
        for k, x0, y0, x1, y1, ft in self.fly:
            a = ft / 22
            fx_ = x0 + (x1 - x0) * a
            fy_ = y0 + (y1 - y0) * a - math.sin(a * math.pi) * 160
            if self.mode == "sayur":
                pygame.draw.rect(scr, (30, 20, 20), (fx_ - 26, fy_ - 24, 52, 52), border_radius=14)
                pygame.draw.rect(scr, (250, 250, 246), (fx_ - 23, fy_ - 21, 46, 46), border_radius=12)
                pygame.draw.line(scr, (30, 20, 20), (fx_ - 12, fy_ - 21), (fx_ - 6, fy_ - 32), 3)
                pygame.draw.line(scr, (30, 20, 20), (fx_ + 12, fy_ - 21), (fx_ + 6, fy_ - 32), 3)
            img = self.icon_img(k, 40)
            scr.blit(img, img.get_rect(center=(int(fx_), int(fy_))))
        for x, y, vx, vy, life in self.coins:
            pygame.draw.circle(scr, (60, 40, 10), (int(x), int(y)), 10)
            pygame.draw.circle(scr, (250, 210, 70), (int(x), int(y)), 8)
            pygame.draw.circle(scr, (255, 245, 180), (int(x) - 2, int(y) - 2), 3)
        for x, y, tm, s_, c in self.pops:
            text(scr, s_, x * S, y * S + 60, 34, c, "center")
        if self.flash:
            fl = pygame.Surface((SW, SH), pygame.SRCALPHA)
            fl.fill((255, 0, 0, 40))
            scr.blit(fl, (0, 0))
        if self.count > 0:
            panel(scr, (SW // 2 - 380, SH // 2 - 140, 760, 170))
            text(scr, ("Tekan 1-4 sesuai pesanan!" if self.count > 60 else
                       ("LAPAK IBU BUKA!" if self.mode == "sayur" else
                        ((self.menu[0].upper() + " BUKA!") if self.menu else "BUKA!"))),
                 SW // 2, SH // 2 - 116, 52, YELLOW, "center")
            text(scr, "Bar merah = pembeli hampir pergi. Layani duluan!", SW // 2, SH // 2 - 46,
                 30, WHITE, "center")
        if self.time <= 0:
            panel(scr, (SW // 2 - 330, SH // 2 - 140, 660, 240))
            text(scr, "DAGANGAN HABIS!" if self.mode == "sayur" else "WARUNG TUTUP!", SW // 2, SH // 2 - 115, 56,
                 YELLOW, "center")
            text(scr, f"{self.served} dilayani, {self.angry} kesal, {self.wrong} salah", SW // 2,
                 SH // 2 - 45, 36, WHITE, "center")
            text(scr, f"Dapat {rupiah(self.money)}", SW // 2, SH // 2, 40, GREEN, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 55, 30, CREAM, "center")


# ================================================================ WAWANCARA
GOOD_REACT = ["Hmm, jawaban yang bagus.", "Oke, saya suka itu.", "Menarik. Saya catat ya.",
              "Bagus, bagus."]
BAD_REACT = ["...Oke. (HRD mencatat sesuatu)", "Hmm. (HRD menahan tawa)", "Baik... lanjut ya.",
             "(HRD membetulkan kacamata dengan pelan)"]


class InterviewScene(Scene):
    def track(self):
        return "kerja"

    def __init__(self, game, company, done):
        super().__init__(game)
        self.c = company
        self.done = done
        self.qs = []
        for q, opts, right in random.sample(data.QUESTIONS, 3):
            order = list(range(len(opts)))
            random.shuffle(order)
            self.qs.append((q, [opts[k] for k in order], order.index(right)))
        self.k = -1          # -1 = salam pembuka
        self.sel = 0
        self.score = 0
        self.react = None
        self.react_t = 0
        self.finished = False

    def update(self):
        super().update()
        if self.finished:
            if self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done(self.c, self.score >= self.c["need"], self.score)
            return
        if self.react:
            self.react_t -= 1
            if self.react_t <= 0 or (self.react_t < 70 and self.inp.p(CONFIRM)):
                self.react = None
                self.k += 1
                self.sel = 0
                if self.k >= len(self.qs):
                    self.finished = True
                    self.sfx.play("win" if self.score >= self.c["need"] else "bad")
            return
        if self.k == -1:
            if self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.k = 0
            return
        q, opts, right = self.qs[self.k]
        if self.inp.p(UP):
            self.sel = (self.sel - 1) % len(opts)
            self.sfx.play("move")
        elif self.inp.p(DOWN):
            self.sel = (self.sel + 1) % len(opts)
            self.sfx.play("move")
        elif self.inp.p(CONFIRM):
            if self.sel == right:
                self.score += 1
                self.react = random.choice(GOOD_REACT)
                self.react_good = True
                self.sfx.play("coin")
            else:
                self.react = random.choice(BAD_REACT)
                self.react_good = False
                self.sfx.play("bad")
            self.react_t = 90

    def draw(self, low):
        low.fill((200, 195, 180))
        pygame.draw.rect(low, (170, 165, 150), (0, 0, W, 12))
        pygame.draw.rect(low, (120, 170, 210), (120, 16, 80, 30))
        for k in range(4):
            pygame.draw.rect(low, (90, 120, 160), (126 + k * 18, 30 - (k * 7) % 12, 12, 16 + (k * 7) % 12))
        pygame.draw.rect(low, (240, 240, 240), (120, 16, 80, 30), 2)
        pygame.draw.rect(low, (140, 110, 80), (0, 102, W, 78))
        pygame.draw.rect(low, (230, 230, 220), (250, 18, 40, 30))
        for y in (24, 30, 36):
            pygame.draw.line(low, (150, 150, 150), (255, y), (283, y))
        pygame.draw.rect(low, (60, 120, 70), (30, 60, 14, 42))
        pygame.draw.circle(low, (70, 150, 80), (37, 56), 10)
        low.set_clip((0, 0, W, 76))
        sp.draw_big(low, data.LOOK_HRD, 218, 112, "idle", (self.t // 40) % 2, -1)
        sp.draw_big(low, data.PLAYER_LOOK, 102, 112, "idle", (self.t // 35) % 2, 1)
        low.set_clip(None)
        pygame.draw.rect(low, (110, 75, 50), (128, 70, 64, 8))
        pygame.draw.rect(low, (90, 60, 40), (132, 78, 56, 26))
        pygame.draw.rect(low, (240, 240, 240), (150, 66, 14, 4))

    def draw_ui(self, scr):
        text(scr, f"Wawancara: {self.c['pos']} - {self.c['name']}", SW // 2, 20, 34, BLACK, "center",
             shadow=False)
        r = (40, SH - 300, SW - 80, 270)
        import portrait
        if self.finished:
            hx = "ketawa" if self.score >= self.c["need"] else "sedih"
        elif self.react:
            hx = "senyum" if getattr(self, "react_good", False) else "kaget"
        else:
            hx = "normal" if self.k >= 0 else "senyum"
        portrait.draw_box(scr, SW - 270, r[1] + 16, "HRD", hx, scale=2.0,
                          bg=((200, 196, 184), (236, 232, 222)))
        panel(scr, r)
        x, y = r[0] + 30, r[1] + 22
        if self.finished:
            ok = self.score >= self.c["need"]
            text(scr, "HRD", x, y, 34, YELLOW)
            msg = ("Selamat! Kamu kami terima. Bisa mulai Senin depan?" if ok
                   else "Terima kasih sudah datang. Nanti kami kabari, ya.")
            text(scr, msg, x, y + 50, 34, GREEN if ok else WHITE)
            text(scr, f"Jawaban bagus: {self.score} dari 3", x, y + 100, 30, CREAM)
            text(scr, "Enter >", r[0] + r[2] - 30, r[1] + r[3] - 44, 28, CREAM, "right")
            return
        if self.k == -1:
            text(scr, "HRD", x, y, 34, YELLOW)
            text(scr, "Silakan duduk. Kita mulai wawancaranya, ya. Santai saja.", x, y + 50, 34, WHITE)
            text(scr, f"(Butuh {self.c['need']} jawaban bagus dari 3 pertanyaan)", x, y + 100, 28, CREAM)
            text(scr, "Enter >", r[0] + r[2] - 30, r[1] + r[3] - 44, 28, CREAM, "right")
            return
        q, opts, right = self.qs[self.k]
        text(scr, f"HRD  (pertanyaan {self.k + 1}/3)", x, y, 30, YELLOW)
        text(scr, q, x, y + 36, 36, WHITE)
        if self.react:
            text(scr, self.react, x, y + 110, 34, CREAM)
            return
        yy = y + 90
        for i, o in enumerate(opts):
            sel = i == self.sel
            if sel:
                hilite(scr, (x - 10, yy - 4, r[2] - 40, 40))
            text(scr, ("> " if sel else "  ") + o, x, yy, 32, YELLOW if sel else WHITE)
            yy += 46


# ================================================================ TIMING (sawah / pelabuhan)
class TimingScene(Scene):
    def track(self):
        return "kerja"

    """Tekan SPASI saat penanda berada di zona hijau. 12 kali."""
    ROUNDS = 12

    def __init__(self, game, title, hint, kind, unit, done):
        super().__init__(game)
        self.title = title
        self.hint = hint
        self.kind = kind
        self.unit = unit
        self.done = done
        self.k = 0
        self.pos = 0.0
        self.dir = 1
        self.perfect = self.good = self.miss = 0
        self.money = 0
        self.count = 120
        self.over = 0
        self.flash = None
        self.anim = 0
        self.new_zone()

    def new_zone(self):
        self.zone = random.uniform(0.2, 0.8)
        self.width = max(0.07, 0.16 - self.k * 0.007)
        self.speed = 0.012 + self.k * 0.0016

    def update(self):
        super().update()
        if self.flash:
            self.flash[1] -= 1
            if self.flash[1] <= 0:
                self.flash = None
        if self.anim:
            self.anim -= 1
        if self.count > 0:
            self.count -= 1
            return
        if self.k >= self.ROUNDS:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"perfect": self.perfect, "good": self.good, "miss": self.miss, "money": self.money})
            return
        self.pos += self.speed * self.dir
        if self.pos >= 1:
            self.pos, self.dir = 1, -1
        elif self.pos <= 0:
            self.pos, self.dir = 0, 1
        if self.inp.p(pygame.K_SPACE, pygame.K_RETURN, pygame.K_e, pygame.K_f, pygame.K_j):
            d = abs(self.pos - self.zone)
            if d <= self.width / 2:
                self.perfect += 1
                self.money += self.unit
                self.flash = ["SEMPURNA!", 40, GREEN]
                self.sfx.play("coin")
                self.anim = 20
            elif d <= self.width:
                self.good += 1
                self.money += self.unit // 2
                self.flash = ["Bagus", 40, YELLOW]
                self.sfx.play("blip")
                self.anim = 20
            else:
                self.miss += 1
                self.flash = ["Meleset!", 40, RED]
                self.sfx.play("bad")
            self.k += 1
            self.new_zone()

    def draw(self, low):
        if self.kind == "sawah":
            bg_sky(low, (140, 200, 250), (235, 245, 255))
            pygame.draw.polygon(low, (90, 140, 110), [(0, 100), (80, 50), (170, 100)])
            pygame.draw.polygon(low, (70, 120, 95), [(120, 100), (220, 40), (320, 100)])
            pygame.draw.rect(low, (110, 170, 70), (0, 100, W, 80))
            for row in range(6):
                for x in range(-10 + row * 3, W, 12):
                    cut = x < 140 and row >= 2 and (x // 12) < self.perfect + self.good
                    h = 4 if cut else 14
                    pygame.draw.rect(low, (200, 180, 70) if not cut else (150, 140, 60), (x, 150 - row * 9 - h, 3, h))
            pose = "punch" if self.anim > 10 else "idle"
            sp.draw_big(low, data.PLAYER_LOOK | {"hat": "topi", "hatc": (210, 190, 120)}, 90, 172, pose, 0, 1)
        elif self.kind == "tambang":
            bg_sky(low, (200, 170, 130), (240, 220, 190))
            pygame.draw.polygon(low, (150, 110, 74), [(0, 80), (90, 60), (200, 76), (320, 58), (320, 180), (0, 180)])
            for k in range(3):
                pygame.draw.ellipse(low, (120 - k * 25, 88 - k * 20, 60 - k * 12), (130 + k * 14, 96 + k * 12, 190 - k * 28, 70 - k * 18))
            pygame.draw.rect(low, (110, 80, 54), (0, 150, W, 30))
            pygame.draw.rect(low, (40, 40, 46), (40, 150, 56, 4))       # truk
            pygame.draw.rect(low, (220, 80, 50), (36, 128, 50, 22))
            pygame.draw.rect(low, (240, 240, 236), (86, 134, 18, 16))
            pygame.draw.circle(low, (40, 40, 46), (48, 152), 6)
            pygame.draw.circle(low, (40, 40, 46), (94, 152), 6)
            fill = min(1.0, (self.perfect + self.good) / 10)
            hgt = int(18 * fill)
            if hgt:
                pygame.draw.polygon(low, (34, 34, 40), [(38, 128), (84, 128), (70, 128 - hgt), (50, 128 - hgt)])
            pose = "punch" if self.anim > 10 else "idle"
            sp.draw_big(low, data.PLAYER_LOOK | {"hat": "helm", "hatc": (250, 220, 60)}, 150, 172, pose, 0, -1)
            if self.anim:
                for k in range(4):
                    pygame.draw.circle(low, (40, 40, 46), (124 - k * 8 + self.anim, 118 - (k % 2) * 5), 2)
        elif self.kind == "sawit":
            bg_sky(low, (130, 200, 240), (230, 245, 250))
            pygame.draw.rect(low, (80, 150, 70), (0, 120, W, 60))
            for k, x in enumerate(range(10, W, 60)):
                pygame.draw.rect(low, (110, 84, 56), (x + 18, 50, 7, 80))
                for a in range(7):
                    ang = math.radians(-180 + a * 30)
                    pygame.draw.line(low, (40, 130, 60) if a % 2 else (60, 160, 70), (x + 21, 50),
                                     (x + 21 + math.cos(ang) * 26, 56 + math.sin(ang) * 16), 3)
                if (k + self.k) % 2 == 0:
                    pygame.draw.circle(low, (220, 100, 40), (x + 21, 60), 5)
            got = self.perfect + self.good
            for i in range(min(got, 12)):
                pygame.draw.circle(low, (220, 100, 40), (196 + (i % 6) * 9, 160 - (i // 6) * 7), 4)
                pygame.draw.circle(low, (150, 60, 30), (196 + (i % 6) * 9, 160 - (i // 6) * 7), 4, 1)
            pose = "punch" if self.anim > 10 else "idle"
            sp.draw_big(low, data.PLAYER_LOOK | {"hat": "topi", "hatc": (200, 180, 120)}, 120, 172, pose, 0, 1)
            pygame.draw.line(low, (200, 200, 210), (132, 120), (150, 40 + (10 if self.anim > 10 else 0)), 2)
        elif self.kind == "bengkel":
            low.fill((150, 156, 166))
            pygame.draw.rect(low, (120, 124, 134), (0, 0, W, 20))
            for k in range(4):
                pygame.draw.rect(low, (90, 94, 104), (20 + k * 80, 30, 56, 40), border_radius=3)
                for j in range(3):
                    pygame.draw.circle(low, (60, 60, 66), (32 + k * 80 + j * 16, 50), 6, 2)
            pygame.draw.rect(low, (100, 100, 106), (0, 140, W, 40))
            mx, my = 190, 146                                        # motor
            pygame.draw.circle(low, (30, 30, 34), (mx - 30, my), 14)
            pygame.draw.circle(low, (30, 30, 34), (mx + 32, my), 14)
            pygame.draw.circle(low, (150, 150, 156), (mx - 30, my), 6)
            pygame.draw.circle(low, (150, 150, 156), (mx + 32, my), 6)
            pygame.draw.polygon(low, (200, 50, 50), [(mx - 26, my - 14), (mx + 20, my - 22), (mx + 34, my - 10), (mx - 10, my - 6)])
            pygame.draw.rect(low, (30, 30, 34), (mx - 18, my - 26, 30, 6), border_radius=2)
            done = self.perfect + self.good
            for i in range(min(done, 12)):
                pygame.draw.circle(low, (230, 200, 80), (20 + i * 7, 166), 2)
            pose = "punch" if self.anim > 10 else "idle"
            sp.draw_big(low, data.PLAYER_LOOK, 120, 172, pose, 0, 1)
            if self.anim > 10:
                pygame.draw.line(low, (220, 220, 226), (140, 128), (160, 136), 3)
        elif self.kind == "kantor":
            low.fill((214, 208, 196))
            pygame.draw.rect(low, (190, 184, 172), (0, 0, W, 14))
            for k in range(3):
                pygame.draw.rect(low, (150, 196, 226), (30 + k * 100, 26, 70, 44), border_radius=4)
                pygame.draw.rect(low, (240, 240, 240), (30 + k * 100, 26, 70, 44), 2, border_radius=4)
            pygame.draw.rect(low, (150, 120, 90), (0, 132, W, 48))
            pygame.draw.rect(low, (120, 86, 60), (110, 112, 160, 10), border_radius=3)
            pygame.draw.rect(low, (100, 70, 50), (116, 122, 148, 30))
            pygame.draw.rect(low, (40, 40, 48), (170, 80, 56, 34), border_radius=3)
            pygame.draw.rect(low, (110, 190, 240) if self.anim else (80, 150, 210), (174, 84, 48, 26))
            for k in range(min(8, self.perfect + self.good)):
                pygame.draw.rect(low, (250, 250, 250), (232 + (k % 4) * 8, 104 - (k // 4) * 3, 7, 3))
            sp.draw_big(low, data.PLAYER_LOOK, 90, 172, "punch" if self.anim > 10 else "idle", 0, 1)
        else:
            bg_sky(low, (120, 180, 230), (220, 235, 250))
            pygame.draw.rect(low, (60, 110, 160), (0, 110, W, 70))
            pygame.draw.polygon(low, (180, 50, 50), [(150, 120), (320, 120), (320, 150), (165, 150)])
            pygame.draw.rect(low, (240, 240, 240), (230, 92, 60, 28))
            pygame.draw.rect(low, (130, 110, 90), (0, 150, 200, 30))
            stack = self.perfect + self.good
            for i in range(stack):
                pygame.draw.rect(low, (210, 190, 140), (175 + (i % 6) * 12, 112 - (i // 6) * 7, 11, 7))
                pygame.draw.rect(low, (120, 100, 70), (175 + (i % 6) * 12, 112 - (i // 6) * 7, 11, 7), 1)
            pose = "block" if self.anim > 0 else "idle"
            sp.draw_big(low, data.PLAYER_LOOK, 90, 172, pose, 0, 1)
            if self.anim:
                pygame.draw.rect(low, (210, 190, 140), (92, 70, 22, 14))

    def draw_ui(self, scr):
        panel(scr, (12, 12, SW - 24, 60), alpha=200)
        text(scr, self.title, 30, 28, 36, YELLOW)
        text(scr, f"Ke-{min(self.k + 1, self.ROUNDS)}/{self.ROUNDS}", 420, 28, 36, WHITE)
        text(scr, f"Sempurna {self.perfect}  Bagus {self.good}  Meleset {self.miss}", 620, 32, 28, CREAM)
        text(scr, rupiah(self.money), SW - 40, 28, 36, GREEN, "right")
        bx, by, bw, bh = 240, 120, SW - 480, 46
        pygame.draw.rect(scr, (30, 30, 40), (bx - 6, by - 6, bw + 12, bh + 12))
        pygame.draw.rect(scr, (200, 70, 60), (bx, by, bw, bh))
        zw = int(bw * self.width * 2)
        zx = bx + int(bw * self.zone) - zw // 2
        pygame.draw.rect(scr, (230, 200, 70), (zx, by, zw, bh))
        pw = int(bw * self.width)
        pygame.draw.rect(scr, (80, 200, 100), (zx + (zw - pw) // 2, by, pw, bh))
        mx = bx + int(bw * self.pos)
        pygame.draw.rect(scr, WHITE, (mx - 4, by - 12, 8, bh + 24))
        pygame.draw.rect(scr, BLACK, (mx - 4, by - 12, 8, bh + 24), 2)
        if self.flash:
            text(scr, self.flash[0], SW // 2, 190, 48, self.flash[2], "center")
        if self.count > 0:
            text(scr, self.hint, SW // 2, 260, 34, WHITE, "center")
        if self.k >= self.ROUNDS:
            panel(scr, (SW // 2 - 330, SH // 2 - 100, 660, 220))
            text(scr, "SELESAI!", SW // 2, SH // 2 - 80, 56, YELLOW, "center")
            text(scr, f"Dapat {rupiah(self.money)}", SW // 2, SH // 2 - 10, 40, GREEN, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 55, 30, CREAM, "center")
