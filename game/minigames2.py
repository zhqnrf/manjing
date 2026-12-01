"""Minigame tambahan:
  SortirScene  - Kantor Pos: sortir paket di ban berjalan ke keranjang kota yang benar (tombol 1-4).
  ParkirScene  - Mal: jadi tukang parkir, arahkan mobil mundur ke petak (kiri/kanan) lalu PRIIT! (Spasi)."""
import math
import random

import pygame

from engine import (W, H, S, SW, SH, WHITE, YELLOW, GREEN, RED, CREAM, ORANGE, CONFIRM, text, panel, rupiah, font)
from scenes import Scene

BINS = [("Jakarta", (220, 70, 70)), ("Bandung", (70, 130, 230)), ("Surabaya", (70, 180, 100)),
        ("Desa Rejoso", (240, 190, 50))]
KEYS = [(pygame.K_1, pygame.K_KP1, pygame.K_j), (pygame.K_2, pygame.K_KP2, pygame.K_k),
        (pygame.K_3, pygame.K_KP3, pygame.K_l), (pygame.K_4, pygame.K_KP4, pygame.K_SEMICOLON)]


class SortirScene(Scene):
    TIME = 60 * 45

    def track(self):
        return "kerja"

    def __init__(self, game, done, pay=1.0):
        super().__init__(game)
        self.done = done
        self.pay = pay
        self.time = self.TIME
        self.count = 150
        self.over = 0
        self.boxes = []          # [x, tujuan, ukuran]
        self.spawn = 30
        self.flying = []         # [x, y, vx, vy, tujuan, ukuran, benar]
        self.ok = self.bad = self.miss = 0
        self.money = 0
        self.pops = []
        self.belt = 0.0
        self.shake = 0

    def speed(self):
        return 0.55 + (1 - self.time / self.TIME) * 0.75

    def update(self):
        super().update()
        for p in self.pops:
            p[2] -= 1
            p[1] -= 0.3
        self.pops = [p for p in self.pops if p[2] > 0]
        for f in self.flying:
            f[0] += f[2]
            f[1] += f[3]
            f[3] += 0.35
        self.flying = [f for f in self.flying if f[1] < H + 20]
        if self.shake:
            self.shake -= 1
        if self.count > 0:
            self.count -= 1
            return
        if self.time <= 0:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"perfect": self.ok, "good": 0, "miss": self.bad + self.miss, "money": self.money})
            return
        self.time -= 1
        sp_ = self.speed()
        self.belt = (self.belt + sp_) % 12
        for b in self.boxes:
            b[0] += sp_
        self.spawn -= 1
        if self.spawn <= 0:
            self.boxes.append([-16.0, random.randrange(4), random.choice((12, 14, 16))])
            self.spawn = int(random.uniform(48, 80) / (0.7 + (1 - self.time / self.TIME)))
        # paket jatuh di ujung ban
        for b in [b for b in self.boxes if b[0] > 246]:
            self.boxes.remove(b)
            self.miss += 1
            self.flying.append([b[0], 74.0, 1.2, -1.0, b[1], b[2], False])
            self.pops.append([250, 60, 40, "Jatuh!", RED])
            self.sfx.play("bad")
        # kirim paket terdepan
        for k in range(4):
            if self.inp.p(*KEYS[k]) and self.boxes:
                front = max(self.boxes, key=lambda b: b[0])
                self.boxes.remove(front)
                bx = 40 + k * 66 + 22
                vx = (bx - front[0]) / 26
                right = front[1] == k
                self.flying.append([front[0], 74.0, vx, -4.2, front[1], front[2], right])
                if right:
                    self.ok += 1
                    self.money += int(1000 * self.pay)
                    self.pops.append([bx, 110, 40, f"+{rupiah(int(1000 * self.pay))}", GREEN])
                    self.sfx.play("coin")
                else:
                    self.bad += 1
                    self.shake = 10
                    self.pops.append([bx, 110, 40, "Salah alamat!", RED])
                    self.sfx.play("bad")
                break

    def draw(self, low):
        low.fill((200, 196, 184))
        pygame.draw.rect(low, (176, 170, 158), (0, 0, W, 40))
        for x in range(0, W, 40):                               # rak paket di dinding
            pygame.draw.rect(low, (140, 100, 60), (x + 4, 8, 32, 26))
            for k in range(3):
                pygame.draw.rect(low, (210, 170, 110), (x + 7 + k * 10, 12 + (k % 2) * 8, 8, 8))
        # ban berjalan
        pygame.draw.rect(low, (40, 40, 46), (0, 78, 252, 12))
        for x in range(-12, 252, 12):
            pygame.draw.line(low, (80, 80, 90), (x + self.belt, 79), (x + self.belt, 88))
        pygame.draw.rect(low, (110, 110, 120), (0, 76, 252, 3))
        for x in (6, 240):
            pygame.draw.circle(low, (70, 70, 80), (x, 90), 6)
        for x, dest, size in self.boxes:
            self.box(low, x, 78 - size, size, dest)
        # keranjang tujuan
        for k, (name, col) in enumerate(BINS):
            bx = 40 + k * 66
            pygame.draw.rect(low, (60, 44, 30), (bx - 2, 128, 48, 40))
            pygame.draw.rect(low, col, (bx, 130, 44, 36))
            pygame.draw.rect(low, tuple(max(0, c - 50) for c in col), (bx, 158, 44, 8))
            for j in range(3):
                pygame.draw.line(low, tuple(min(255, c + 40) for c in col), (bx + 8 + j * 14, 132), (bx + 8 + j * 14, 156))
        for x, y, vx, vy, dest, size, ok in self.flying:
            self.box(low, x, y - size, size, dest)

    def box(self, low, x, y, size, dest):
        col = BINS[dest][1]
        pygame.draw.rect(low, (40, 30, 24), (int(x) - 1, int(y) - 1, size + 2, size + 2))
        pygame.draw.rect(low, (210, 170, 110), (int(x), int(y), size, size))
        pygame.draw.rect(low, (180, 140, 90), (int(x) + size // 2 - 1, int(y), 2, size))
        pygame.draw.rect(low, col, (int(x) + 2, int(y) + size - 6, size - 4, 4))       # stiker kota

    def draw_ui(self, scr):
        panel(scr, (12, 12, SW - 24, 64), alpha=210)
        text(scr, "SORTIR PAKET", 30, 28, 36, YELLOW)
        text(scr, f"Benar {self.ok}   Salah {self.bad}   Jatuh {self.miss}", 380, 32, 28, CREAM)
        text(scr, rupiah(self.money), SW - 220, 28, 36, GREEN, "right")
        secs = max(0, self.time // 60)
        text(scr, f"{secs} dtk", SW - 40, 28, 36, RED if secs < 10 else WHITE, "right")
        for k, (name, col) in enumerate(BINS):
            bx = (40 + k * 66) * S + 88
            pygame.draw.circle(scr, (20, 20, 30), (bx, 128 * S - 26), 22)
            pygame.draw.circle(scr, col, (bx, 128 * S - 26), 19)
            text(scr, str(k + 1), bx, 128 * S - 41, 30, WHITE, "center")
            text(scr, name, bx, 168 * S + 6, 26, (40, 30, 30), "center", shadow=False)
        if self.boxes:
            front = max(self.boxes, key=lambda b: b[0])
            fx = int(front[0] * S + front[2] * S / 2)
            pygame.draw.polygon(scr, YELLOW, [(fx - 12, 200), (fx + 12, 200), (fx, 218)])
        for x, y, tm, s_, c in self.pops:
            text(scr, s_, x * S, y * S, 30, c, "center")
        if self.count > 0:
            panel(scr, (SW // 2 - 360, 250, 720, 170))
            text(scr, "Lihat stiker warna di paket terdepan (panah kuning).", SW // 2, 272, 30, WHITE, "center")
            text(scr, "Tekan 1-4 untuk melempar ke keranjang kota yang sama!", SW // 2, 312, 30, YELLOW, "center")
            text(scr, "Paket yang sampai ujung ban akan jatuh.", SW // 2, 352, 26, CREAM, "center")
        if self.time <= 0:
            panel(scr, (SW // 2 - 330, SH // 2 - 100, 660, 220))
            text(scr, "SHIFT SELESAI!", SW // 2, SH // 2 - 80, 56, YELLOW, "center")
            text(scr, f"Dapat {rupiah(self.money)}", SW // 2, SH // 2 - 10, 40, GREEN, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 55, 30, CREAM, "center")


class ParkirScene(Scene):
    CARS = 6
    LINE = 46            # garis berhenti (y, layar rendah)

    def track(self):
        return "kerja"

    def __init__(self, game, done, pay=1.0):
        super().__init__(game)
        self.done = done
        self.pay = pay
        self.n = 0
        self.count = 140
        self.over = 0
        self.money = 0
        self.perfect = self.good = self.crash = 0
        self.msg = None
        self.wait = 0
        self.new_car()

    def new_car(self):
        self.car = {"x": random.uniform(120, 200), "y": 170.0, "vx": 0.0, "drift": random.uniform(-0.18, 0.18),
                    "col": random.choice([(220, 60, 60), (60, 110, 220), (240, 240, 240), (40, 40, 46),
                                          (240, 180, 40), (70, 160, 90)]),
                    "moving": True, "crash": 0}
        self.slot_x = random.choice([100, 160, 220])

    def update(self):
        super().update()
        if self.count > 0:
            self.count -= 1
            return
        if self.n >= self.CARS:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"perfect": self.perfect, "good": self.good, "miss": self.crash, "money": self.money})
            return
        c = self.car
        if self.wait:
            self.wait -= 1
            if self.wait == 0:
                self.n += 1
                if self.n < self.CARS:
                    self.new_car()
                self.msg = None
            return
        if c["moving"]:
            steer = (1 if self.inp.h(pygame.K_RIGHT, pygame.K_d) else 0) - (1 if self.inp.h(pygame.K_LEFT, pygame.K_a) else 0)
            c["vx"] = c["vx"] * 0.85 + (c["drift"] + steer * 0.55) * 0.15 * 4
            c["x"] = max(40, min(280, c["x"] + c["vx"]))
            c["y"] -= 0.55 + self.n * 0.07
            if self.inp.p(pygame.K_SPACE, pygame.K_RETURN, pygame.K_e):
                c["moving"] = False
                self.sfx.play("whoosh")
                self.judge()
            elif c["y"] - 22 < self.LINE - 10:                # menabrak tembok
                c["moving"] = False
                c["crash"] = 20
                self.crash += 1
                self.msg = ("BRAK! Mobil nabrak tembok!", RED)
                self.sfx.play("bad")
                self.wait = 90
                import fx
                fx.boom(c["x"] * S, (c["y"] - 26) * S, "BRAK!", 1.0, (255, 120, 80))
                fx.shake(10)

    def judge(self):
        c = self.car
        gap = (c["y"] - 22) - self.LINE                         # jarak bemper ke garis
        off = abs(c["x"] - self.slot_x)
        if gap < 6 and off < 7:
            tip, label, col = 4000, "PAS BANGET! Tips gede", GREEN
            self.perfect += 1
        elif gap < 14 and off < 14:
            tip, label, col = 2500, "Rapi. Makasih, Mas!", YELLOW
            self.good += 1
        else:
            tip, label, col = 800, "Miring... ya sudah lah.", ORANGE
        tip = int(tip * self.pay)
        self.money += tip
        self.msg = (f"PRIIIT! {label}  +{rupiah(tip)}", col)
        self.sfx.play("coin")
        self.wait = 80

    def draw(self, low):
        low.fill((70, 72, 80))
        pygame.draw.rect(low, (150, 140, 130), (0, 0, W, self.LINE - 10))                 # tembok mal
        for x in range(0, W, 24):
            pygame.draw.rect(low, (130, 120, 110), (x, 0, 22, self.LINE - 12))
        pygame.draw.rect(low, (240, 200, 60), (0, self.LINE - 12, W, 3))
        for sx in (100, 160, 220):                                                         # petak parkir
            col = (250, 250, 250) if sx == self.slot_x else (160, 160, 168)
            pygame.draw.line(low, col, (sx - 22, self.LINE - 8), (sx - 22, self.LINE + 48), 2)
            pygame.draw.line(low, col, (sx + 22, self.LINE - 8), (sx + 22, self.LINE + 48), 2)
        pygame.draw.line(low, (255, 255, 255), (self.slot_x - 20, self.LINE), (self.slot_x + 20, self.LINE), 2)
        pygame.draw.rect(low, (255, 220, 80), (self.slot_x - 4, self.LINE + 50, 8, 8))     # tanda petak kosong
        # mobil-mobil lain di petak sebelah
        for sx in (100, 160, 220):
            if sx != self.slot_x:
                self.car_img(low, sx, self.LINE + 22, (120, 120, 130))
        if self.n < self.CARS:
            c = self.car
            sh = random.randint(-1, 1) if c["crash"] else 0
            self.car_img(low, c["x"] + sh, c["y"], c["col"])
            if c["crash"]:
                c["crash"] -= 1
        # tukang parkir (pemain) di samping
        import sprites as sp
        import data
        wave = (self.t // 10) % 2
        sp.draw_person(low, data.PLAYER_LOOK | {"hat": "topi", "hatc": (240, 140, 40)}, 26, 168, "punch" if wave else "idle",
                       0, 1)

    def car_img(self, low, x, y, col):
        x, y = int(x), int(y)
        pygame.draw.rect(low, (20, 20, 24), (x - 15, y - 25, 30, 52))
        pygame.draw.rect(low, col, (x - 14, y - 24, 28, 50))
        pygame.draw.rect(low, (140, 190, 220), (x - 11, y - 18, 22, 9))                    # kaca belakang (atas)
        pygame.draw.rect(low, (140, 190, 220), (x - 11, y + 12, 22, 8))
        pygame.draw.rect(low, tuple(max(0, v - 40) for v in col), (x - 11, y - 8, 22, 20))
        pygame.draw.rect(low, (240, 80, 70), (x - 13, y - 25, 5, 2))                        # lampu rem
        pygame.draw.rect(low, (240, 80, 70), (x + 8, y - 25, 5, 2))

    def draw_ui(self, scr):
        panel(scr, (12, 12, SW - 24, 64), alpha=210)
        text(scr, "TUKANG PARKIR", 30, 28, 36, YELLOW)
        text(scr, f"Mobil {min(self.n + 1, self.CARS)}/{self.CARS}", 400, 28, 34, WHITE)
        text(scr, f"Pas {self.perfect}  Rapi {self.good}  Nabrak {self.crash}", 620, 32, 28, CREAM)
        text(scr, rupiah(self.money), SW - 40, 28, 36, GREEN, "right")
        if self.n < self.CARS and self.car["moving"] and self.count <= 0:
            c = self.car
            gap = (c["y"] - 22) - self.LINE
            hint = "Terus... terus..." if gap > 24 else ("Pelan... pelan..." if gap > 10 else "STOP SEKARANG!")
            side = c["x"] - self.slot_x
            if abs(side) > 6:
                hint += "  Kanan dikit!" if side < 0 else "  Kiri dikit!"
            text(scr, hint, SW // 2, SH - 70, 36, YELLOW if gap > 10 else RED, "center")
        if self.msg:
            text(scr, self.msg[0], SW // 2, 260, 40, self.msg[1], "center")
        if self.count > 0:
            panel(scr, (SW // 2 - 380, 250, 760, 170))
            text(scr, "Arahkan mobil yang mundur ke petak bertanda kuning.", SW // 2, 272, 30, WHITE, "center")
            text(scr, "Kiri/Kanan: arahkan     Spasi: PRIIIT! (suruh berhenti)", SW // 2, 312, 30, YELLOW, "center")
            text(scr, "Makin dekat garis putih tanpa nabrak, makin gede tipsnya.", SW // 2, 352, 26, CREAM, "center")
        if self.n >= self.CARS:
            panel(scr, (SW // 2 - 330, SH // 2 - 100, 660, 220))
            text(scr, "SHIFT SELESAI!", SW // 2, SH // 2 - 80, 56, YELLOW, "center")
            text(scr, f"Dapat {rupiah(self.money)}", SW // 2, SH // 2 - 10, 40, GREEN, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 55, 30, CREAM, "center")
