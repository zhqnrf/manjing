"""Minigame cerita:
  FishingScene - mancing: tunggu umpan dimakan, sentak tepat waktu, jaga tegangan senar saat menarik.
  SambalScene  - masak sambal teri bareng Ibu: ingat urutan bahan, lalu ulek kiri-kanan berirama.
  TypingScene  - ujian kursus: ketik kata-kata secepat & setepat mungkin.
  RondaScene   - ronda malam: sorot senter, tangkap maling jemuran (jangan kucing / warga!).
Semua memanggil done(dict) dengan kunci perfect/good/miss/money (+ data khusus)."""
import math
import random

import pygame

from engine import (W, H, S, SW, SH, WHITE, YELLOW, GREEN, RED, CREAM, ORANGE, GREY, CONFIRM, text, panel,
                    rupiah, font)
from scenes import Scene
import sprites as sp
import data


def finish_box(scr, title, line, over):
    panel(scr, (SW // 2 - 340, SH // 2 - 110, 680, 230))
    text(scr, title, SW // 2, SH // 2 - 90, 52, YELLOW, "center")
    text(scr, line, SW // 2, SH // 2 - 20, 34, GREEN, "center")
    if over > 40:
        text(scr, "Enter: lanjut", SW // 2, SH // 2 + 50, 30, CREAM, "center")


def intro_box(scr, lines):
    panel(scr, (SW // 2 - 400, 230, 800, 60 + 40 * len(lines)))
    for k, (s, c) in enumerate(lines):
        text(scr, s, SW // 2, 252 + k * 40, 30, c, "center")


def hud(scr, title, mid, money):
    panel(scr, (12, 12, SW - 24, 64), alpha=210)
    text(scr, title, 30, 28, 36, YELLOW)
    text(scr, mid, max(440, 30 + font(36).size(title)[0] + 40), 32, 28, CREAM)
    if money is not None:
        text(scr, rupiah(money), SW - 40, 28, 36, GREEN, "right")


# ====================================================================== MANCING
FISH = [("Wader", 1500, 0.8), ("Nila", 3000, 1.0), ("Lele", 3500, 1.2), ("Patin", 5500, 1.5), ("Gabus", 4500, 1.35)]


class FishingScene(Scene):
    CASTS = 5

    def track(self):
        return "kerja"

    def __init__(self, game, done, pay=1.0, title="MANCING", buddy=None):
        super().__init__(game)
        self.done = done
        self.pay = pay
        self.title = title
        self.buddy = buddy
        self.n = 0
        self.count = 120
        self.over = 0
        self.money = 0
        self.caught = []
        self.miss = 0
        self.msg = None
        self.new_cast()

    def new_cast(self):
        self.state = "wait"
        self.timer = random.randint(80, 220)
        self.nibbles = [random.randint(20, self.timer - 10) for _ in range(random.randint(0, 3))] if self.timer > 40 else []
        self.fish = random.choices(FISH, weights=[5, 4, 3, 1, 2])[0]
        self.tension = 0.5
        self.progress = 0.0
        self.slack = 0
        self.pull = 0.0
        self.dip = 0

    def end_cast(self, msg, col, got=False):
        self.state = "after"
        self.timer = 90
        self.msg = (msg, col)
        if got:
            name, val, _ = self.fish
            v = int(val * self.pay)
            self.money += v
            self.caught.append(name)
            self.sfx.play("coin")
        else:
            self.miss += 1
            self.sfx.play("bad")

    def update(self):
        super().update()
        if self.count > 0:
            self.count -= 1
            return
        if self.n >= self.CASTS:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"perfect": len(self.caught), "good": 0, "miss": self.miss, "money": self.money,
                           "fish": self.caught})
            return
        press = self.inp.p(pygame.K_SPACE, pygame.K_RETURN, pygame.K_e)
        hold = self.inp.h(pygame.K_SPACE, pygame.K_RETURN, pygame.K_e)
        if self.dip:
            self.dip -= 1
        if self.state == "wait":
            self.timer -= 1
            if self.timer in self.nibbles:
                self.dip = 8                       # cuma mencicipi umpan
            if press:
                self.end_cast("Kecepetan! Ikannya kaget dan kabur.", ORANGE)
            elif self.timer <= 0:
                self.state = "bite"
                self.timer = 34
                self.dip = 34
                self.sfx.play("whoosh")
        elif self.state == "bite":
            self.timer -= 1
            if press:
                self.state = "reel"
                self.sfx.play("select")
            elif self.timer <= 0:
                self.end_cast("Telat nyentak... umpannya habis dimakan.", ORANGE)
        elif self.state == "reel":
            strength = self.fish[2]
            if random.random() < 0.04:
                self.pull = random.uniform(0.4, 1.0) * strength
            self.pull *= 0.97
            self.tension += (0.022 if hold else -0.018) + self.pull * 0.012
            self.tension = max(0.0, self.tension)
            if 0.35 <= self.tension <= 0.75:
                self.progress += 0.0065 / strength
            if self.tension > 1.0:
                self.end_cast("TAS! Senarnya putus...", RED)
            elif self.tension < 0.08:
                self.slack += 1
                if self.slack > 70:
                    self.end_cast("Senar kendur, ikannya lepas.", ORANGE)
            else:
                self.slack = 0
            if self.progress >= 1.0:
                self.end_cast(f"DAPAT! {self.fish[0]} (+{rupiah(int(self.fish[1] * self.pay))})", GREEN, True)
        elif self.state == "after":
            self.timer -= 1
            if self.timer <= 0:
                self.n += 1
                self.msg = None
                if self.n < self.CASTS:
                    self.new_cast()

    def draw(self, low):
        for y in range(0, 70):
            k = y / 70
            pygame.draw.line(low, (int(150 + 60 * k), int(200 + 30 * k), 240), (0, y), (W, y))
        pygame.draw.polygon(low, (90, 140, 100), [(0, 70), (60, 50), (130, 66), (210, 48), (320, 64), (320, 74), (0, 74)])
        pygame.draw.rect(low, (60, 130, 160), (0, 74, W, H - 74))
        for k in range(14):
            x = (k * 37 + self.t // 2) % (W + 20) - 10
            pygame.draw.line(low, (110, 180, 200), (x, 90 + (k * 13) % 70), (x + 8, 90 + (k * 13) % 70))
        pygame.draw.polygon(low, (120, 90, 60), [(0, 120), (70, 128), (90, 180), (0, 180)])          # tepian
        pygame.draw.polygon(low, (80, 150, 70), [(0, 116), (72, 124), (60, 130), (0, 124)])
        if self.buddy:
            sp.draw_person(low, self.buddy, 24, 150, "idle", (self.t // 30) % 2, 1)
        sp.draw_person(low, data.PLAYER_LOOK | {"hat": "topi", "hatc": (200, 180, 120)}, 50, 152,
                       "punch" if self.state == "reel" and self.t % 20 < 10 else "idle", 0, 1)
        # joran & senar
        tip = (96, 96 - (6 if self.state == "reel" else 0))
        pygame.draw.line(low, (90, 60, 30), (62, 128), tip, 2)
        bx, by = 200, 100 + math.sin(self.t / 18) * 1.5
        if self.dip:
            by += 4 if self.state != "wait" else 2
        if self.state == "reel":
            bx = 200 - self.progress * 90 + math.sin(self.t / 4) * 4
            by = 104
        pygame.draw.line(low, (230, 230, 230), tip, (bx, by - 3), 1)
        pygame.draw.circle(low, (240, 60, 60), (int(bx), int(by)), 3)
        pygame.draw.circle(low, WHITE, (int(bx), int(by) - 2), 2)
        if self.dip and self.state != "reel":
            for r in (6, 10):
                pygame.draw.ellipse(low, (180, 220, 235), (bx - r, by - 1, r * 2, 4), 1)

    def draw_ui(self, scr):
        hud(scr, self.title, f"Lempar {min(self.n + 1, self.CASTS)}/{self.CASTS}   Dapat {len(self.caught)} ekor",
            self.money)
        if self.state == "bite" and self.n < self.CASTS:
            text(scr, "!", 200 * S, 60 * S, 120, RED, "center")
            text(scr, "SENTAK! (Spasi)", SW // 2, SH - 90, 40, YELLOW, "center")
        elif self.state == "wait" and self.count <= 0 and self.n < self.CASTS:
            text(scr, "Sabar... tunggu pelampung tenggelam.", SW // 2, SH - 90, 32, WHITE, "center")
        elif self.state == "reel":
            bx, by, bw, bh = SW - 110, 140, 46, 360
            pygame.draw.rect(scr, (20, 20, 30), (bx - 4, by - 4, bw + 8, bh + 8), border_radius=12)
            pygame.draw.rect(scr, (180, 60, 60), (bx, by, bw, bh), border_radius=10)
            gz = (by + bh - int(bh * 0.75), int(bh * 0.40))
            pygame.draw.rect(scr, (70, 190, 100), (bx, gz[0], bw, gz[1]))
            ty = by + bh - int(bh * min(1.0, self.tension))
            pygame.draw.rect(scr, WHITE, (bx - 10, ty - 4, bw + 20, 8), border_radius=4)
            text(scr, "TEGANGAN", bx + bw // 2, by - 40, 22, CREAM, "center")
            pygame.draw.rect(scr, (30, 30, 40), (200, SH - 70, SW - 420, 22), border_radius=11)
            pygame.draw.rect(scr, (90, 200, 255), (200, SH - 70, int((SW - 420) * min(1, self.progress)), 22), border_radius=11)
            text(scr, "Tahan Spasi = tarik, lepas = kendurkan. Jaga di zona hijau!", SW // 2, SH - 120, 28, YELLOW, "center")
        if self.msg:
            text(scr, self.msg[0], SW // 2, 240, 38, self.msg[1], "center")
        if self.count > 0:
            intro_box(scr, [("Tunggu pelampung tenggelam & tanda !, lalu SENTAK (Spasi).", WHITE),
                            ("Jangan kecepetan: ikan suka mencicipi umpan dulu.", CREAM),
                            ("Saat menarik: tahan/lepas Spasi, jaga tegangan di zona hijau.", YELLOW)])
        if self.n >= self.CASTS:
            finish_box(scr, "SELESAI MANCING!", f"{len(self.caught)} ekor, {rupiah(self.money)}", self.over)


# ====================================================================== SAMBAL
BAHAN = [("Cabai", (220, 50, 40)), ("Bawang Merah", (170, 70, 110)), ("Bawang Putih", (240, 236, 220)),
         ("Teri Goreng", (220, 190, 120))]


class SambalScene(Scene):
    def track(self):
        return "desa"

    def __init__(self, game, done):
        super().__init__(game)
        self.done = done
        self.phase = "intro"
        self.round = 0
        self.orders = [random.sample(range(4), 3), random.sample(range(4), 4)]
        self.show = 0
        self.got = []
        self.right = 0
        self.wrong = 0
        self.ulek = 0.0
        self.last = None
        self.ulek_t = 0
        self.pos = 0
        self.over = 0
        self.msg = None
        self.count = 150
        self.added = []

    def update(self):
        super().update()
        if self.count > 0:
            self.count -= 1
            if self.count == 0:
                self.phase = "show"
                self.show = 150
            return
        if self.phase == "show":
            self.show -= 1
            if self.show <= 0:
                self.phase = "pick"
                self.got = []
        elif self.phase == "pick":
            for k in range(4):
                if self.inp.p((pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)[k]):
                    order = self.orders[self.round]
                    want = order[len(self.got)]
                    self.got.append(k)
                    self.added.append(k)
                    if k == want:
                        self.right += 1
                        self.sfx.play("toggle")
                    else:
                        self.wrong += 1
                        self.sfx.play("bad")
                        self.msg = ("Ibu: Eh, bukan itu dulu, Nak.", ORANGE)
                    if len(self.got) == len(order):
                        self.round += 1
                        if self.round < len(self.orders):
                            self.phase = "show"
                            self.show = 150
                            self.msg = None
                        else:
                            self.phase = "ulek"
                            self.ulek_t = 60 * 9
                            self.msg = None
                    break
        elif self.phase == "ulek":
            self.ulek_t -= 1
            for key, side in ((pygame.K_LEFT, -1), (pygame.K_RIGHT, 1), (pygame.K_a, -1), (pygame.K_d, 1)):
                if self.inp.p(key):
                    if self.last != side:
                        self.ulek = min(1.0, self.ulek + 0.028)
                        self.sfx.play("move")
                    else:
                        self.ulek = max(0.0, self.ulek - 0.01)
                    self.last = side
                    self.pos = side
            if self.ulek_t <= 0 or self.ulek >= 1.0:
                self.phase = "end"
                self.sfx.play("win")
        elif self.phase == "end":
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"perfect": self.right, "good": int(self.ulek * 10), "miss": self.wrong, "money": 0,
                           "score": self.score()})

    def score(self):
        mem = self.right / 7
        return round((mem * 0.5 + self.ulek * 0.5) * 100)

    def draw(self, low):
        low.fill((150, 110, 76))
        pygame.draw.rect(low, (120, 86, 58), (0, 0, W, 70))
        for x in range(0, W, 40):
            pygame.draw.line(low, (106, 76, 52), (x, 0), (x, 70))
        pygame.draw.rect(low, (176, 130, 90), (0, 110, W, 70))                # meja dapur
        pygame.draw.rect(low, (140, 100, 70), (0, 110, W, 4))
        # cobek & ulekan
        cx, cy = 160, 128
        pygame.draw.ellipse(low, (40, 40, 44), (cx - 46, cy - 8, 92, 30))
        pygame.draw.ellipse(low, (80, 80, 86), (cx - 44, cy - 10, 88, 26))
        fill = min(1.0, len(self.added) / 7)
        sambal = (int(200 + 30 * self.ulek), int(60 + 10 * self.ulek), 40)
        if self.added:
            pygame.draw.ellipse(low, sambal, (cx - 34, cy - 6, 68, 16))
            if self.ulek < 0.6:
                for k, b in enumerate(self.added[-8:]):
                    pygame.draw.circle(low, BAHAN[b][1], (cx - 24 + (k * 9) % 48, cy + (k % 3) * 3 - 2), 3)
        px = cx + self.pos * 16 if self.phase == "ulek" else cx + 30
        ang = self.pos * 0.4 if self.phase == "ulek" else 0.6
        ex, ey = px + math.sin(ang) * 30, cy - 4 - math.cos(ang) * 30
        pygame.draw.line(low, (30, 30, 34), (px, cy - 2), (ex, ey), 7)
        pygame.draw.line(low, (110, 110, 118), (px, cy - 2), (ex, ey), 5)
        # Ibu di samping
        sp.draw_person(low, __import__("world").LOOKS["Ibu"], 52, 134, "idle", (self.t // 30) % 2, 1)

    def draw_ui(self, scr):
        hud(scr, "MASAK SAMBAL TERI BARENG IBU", f"Bahan benar {self.right}/7", None)
        # kartu bahan
        for k, (name, col) in enumerate(BAHAN):
            r = pygame.Rect(150 + k * 250, SH - 150, 220, 110)
            pygame.draw.rect(scr, (20, 14, 12), r.inflate(6, 6), border_radius=18)
            pygame.draw.rect(scr, (255, 246, 226), r, border_radius=16)
            pygame.draw.circle(scr, col, (r.x + 50, r.y + 50), 26)
            pygame.draw.circle(scr, (40, 30, 30), (r.x + 50, r.y + 50), 26, 3)
            text(scr, name, r.x + 88, r.y + 36, 26, (60, 40, 30), shadow=False)
            pygame.draw.circle(scr, (250, 196, 60), (r.x + 12, r.y + 12), 18)
            text(scr, str(k + 1), r.x + 12, r.y - 1, 26, (60, 40, 20), "center", shadow=False)
        if self.phase == "show":
            order = self.orders[self.round]
            panel(scr, (SW // 2 - 360, 110, 720, 110))
            text(scr, "Ibu: \"Urutannya begini, Nak. Hafalkan!\"", SW // 2, 124, 30, CREAM, "center")
            text(scr, "  ->  ".join(BAHAN[k][0] for k in order), SW // 2, 168, 32, YELLOW, "center")
        elif self.phase == "pick":
            text(scr, f"Masukkan bahan sesuai urutan Ibu (1-4): {len(self.got)}/{len(self.orders[self.round])}",
                 SW // 2, 130, 32, WHITE, "center")
        elif self.phase == "ulek":
            text(scr, "ULEK! Tekan Kiri, Kanan, Kiri, Kanan... berganti-ganti!", SW // 2, 120, 32, YELLOW, "center")
            pygame.draw.rect(scr, (30, 30, 40), (240, 170, SW - 480, 26), border_radius=13)
            pygame.draw.rect(scr, (230, 70, 50), (240, 170, int((SW - 480) * self.ulek), 26), border_radius=13)
            text(scr, f"{self.ulek_t // 60} dtk", SW - 220, 166, 30, WHITE)
        if self.msg:
            text(scr, self.msg[0], SW // 2, 220, 30, self.msg[1], "center")
        if self.count > 0:
            intro_box(scr, [("Ibu: \"Sambal teri itu diulek pakai sabar.\"", CREAM),
                            ("Hafalkan urutan bahan, masukkan pakai tombol 1-4.", WHITE),
                            ("Lalu ulek: Kiri-Kanan bergantian secepatnya!", YELLOW)])
        if self.phase == "end":
            sc = self.score()
            rasa = "MANTAP! Kayak buatan Ibu" if sc >= 80 else ("Lumayan, agak kasar" if sc >= 50 else "Kepedesan, hehe")
            finish_box(scr, "SAMBAL JADI!", f"Nilai {sc}: {rasa}", self.over)


# ====================================================================== NGETIK
WORDS = ["laporan", "anggaran", "pelanggan", "jadwal", "rapat", "faktur", "gudang", "kwitansi", "tabel", "rumus",
         "surat", "arsip", "data", "kantor", "jujur", "tepat", "waktu", "kerja", "sopan", "rapi", "stok", "kirim",
         "email", "layanan", "pesanan", "harga", "diskon", "kasir", "absen", "lembur", "gaji", "target", "presentasi"]


class TypingScene(Scene):
    TIME = 60 * 35
    text_input = True          # tombol M = huruf, bukan matikan musik

    def track(self):
        return "kerja"

    def __init__(self, game, done, course="Kursus"):
        super().__init__(game)
        self.done = done
        self.course = course
        self.time = self.TIME
        self.count = 150
        self.over = 0
        self.words = random.sample(WORDS, len(WORDS))
        self.i = 0
        self.typed = ""
        self.ok_keys = 0
        self.bad_keys = 0
        self.done_words = 0
        self.flash = 0

    def word(self):
        return self.words[self.i % len(self.words)]

    def acc(self):
        tot = self.ok_keys + self.bad_keys
        return 1.0 if tot == 0 else self.ok_keys / tot

    def update(self):
        super().update()
        if self.flash:
            self.flash -= 1
        if self.count > 0:
            self.count -= 1
            return
        if self.time <= 0:
            self.over += 1
            if self.over > 40 and self.inp.p(pygame.K_RETURN):
                self.sfx.play("select")
                self.done({"perfect": self.done_words, "good": 0, "miss": self.bad_keys, "money": 0,
                           "words": self.done_words, "acc": self.acc()})
            return
        self.time -= 1
        w = self.word()
        for ch in self.inp.chars:
            ch = ch.lower()
            if not ch.isalpha():
                continue
            if len(self.typed) < len(w) and ch == w[len(self.typed)]:
                self.typed += ch
                self.ok_keys += 1
                self.sfx.play("blip")
                if self.typed == w:
                    self.done_words += 1
                    self.i += 1
                    self.typed = ""
                    self.sfx.play("coin")
            else:
                self.bad_keys += 1
                self.flash = 10
                self.sfx.play("bad")

    def draw(self, low):
        low.fill((214, 220, 228))
        pygame.draw.rect(low, (190, 198, 210), (0, 0, W, 30))
        pygame.draw.rect(low, (160, 120, 86), (0, 132, W, 48))                       # meja
        pygame.draw.rect(low, (30, 32, 40), (80, 30, 160, 96), border_radius=4)       # monitor
        pygame.draw.rect(low, (240, 244, 250) if not self.flash else (255, 200, 200), (86, 36, 148, 80))
        pygame.draw.rect(low, (30, 32, 40), (150, 126, 20, 8))
        pygame.draw.rect(low, (60, 62, 70), (100, 140, 120, 18), border_radius=3)    # papan ketik
        for r in range(3):
            for c in range(12):
                lit = (self.t // 3 + r * 7 + c) % 23 == 0 and self.count <= 0 and self.time > 0
                pygame.draw.rect(low, (230, 230, 236) if lit else (150, 152, 160), (104 + c * 9, 142 + r * 5, 7, 4))

    def draw_ui(self, scr):
        hud(scr, f"UJIAN {self.course.upper()}", f"Kata {self.done_words}   Akurasi {int(self.acc() * 100)}%", None)
        secs = max(0, self.time // 60)
        text(scr, f"{secs} dtk", SW - 40, 28, 36, RED if secs < 8 else WHITE, "right")
        if self.count <= 0 and self.time > 0:
            w = self.word()
            cx, cy = 160 * S, 64 * S
            done_s = self.typed
            rest = w[len(done_s):]
            f = font(72)
            tw = f.size(w)[0]
            x0 = cx - tw // 2
            text(scr, done_s, x0, cy, 72, (40, 160, 80), shadow=False)
            text(scr, rest, x0 + f.size(done_s)[0], cy, 72, (40, 44, 60), shadow=False)
            nxt = self.words[(self.i + 1) % len(self.words)]
            text(scr, f"berikutnya: {nxt}", cx, cy + 90, 26, (110, 116, 130), "center", shadow=False)
        if self.count > 0:
            intro_box(scr, [("Instruktur: \"Kita tes kecepatan mengetik, ya.\"", CREAM),
                            ("Ketik kata di layar pakai keyboard. Salah huruf = akurasi turun.", WHITE),
                            ("35 detik. Makin banyak & makin tepat, makin bagus nilainya!", YELLOW)])
        if self.time <= 0:
            finish_box(scr, "WAKTU HABIS!", f"{self.done_words} kata, akurasi {int(self.acc() * 100)}%", self.over)


# ====================================================================== RONDA
class RondaScene(Scene):
    TIME = 60 * 40
    MAX_MALING = 7          # paling banyak 7 maling semalam
    PAY = 5000

    def track(self):
        return "drama"

    def __init__(self, game, done):
        super().__init__(game)
        self.done = done
        self.time = self.TIME
        self.count = 150
        self.over = 0
        self.lx, self.ly = 160.0, 100.0
        self.things = []        # [x, y, jenis, umur]
        self.spawn = 60
        self.caught = 0
        self.spawned = 0
        self.wrong = 0
        self.escaped = 0
        self.pops = []
        self.spots = [(40, 120), (90, 96), (150, 124), (210, 100), (262, 122), (300, 98), (120, 140), (240, 146)]
        self.thief = {"skin": (170, 120, 80), "hair": (20, 20, 20), "shirt": (30, 30, 36), "pants": (24, 24, 30),
                      "shoe": (20, 20, 20), "hat": "topi", "hatc": (24, 24, 30), "scar": False, "apron": False,
                      "style": "pendek", "top": "jaket", "glasses": False, "mustache": True, "skirt": False}
        self.warga = __import__("world").LOOKS.get("Pak RT") or data.PLAYER_LOOK

    def update(self):
        super().update()
        for p in self.pops:
            p[2] -= 1
            p[1] -= 0.3
        self.pops = [p for p in self.pops if p[2] > 0]
        if self.count > 0:
            self.count -= 1
            return
        if self.time <= 0:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"perfect": self.caught, "good": 0, "miss": self.wrong + self.escaped,
                           "money": self.caught * self.PAY})
            return
        self.time -= 1
        sp_ = 2.4
        self.lx = max(10, min(W - 10, self.lx + ((1 if self.inp.h(pygame.K_RIGHT, pygame.K_d) else 0)
                                                 - (1 if self.inp.h(pygame.K_LEFT, pygame.K_a) else 0)) * sp_))
        self.ly = max(40, min(H - 10, self.ly + ((1 if self.inp.h(pygame.K_DOWN, pygame.K_s) else 0)
                                                 - (1 if self.inp.h(pygame.K_UP, pygame.K_w) else 0)) * sp_))
        self.spawn -= 1
        if self.spawn <= 0 and len(self.things) < 3:
            free = [s for s in self.spots if all(abs(s[0] - t[0]) > 10 for t in self.things)]
            if free:
                x, y = random.choice(free)
                kind = random.choices(["maling", "kucing", "warga"], weights=[5, 3, 1])[0]
                if kind == "maling" and self.spawned >= self.MAX_MALING:
                    kind = random.choice(["kucing", "warga"])
                if kind == "maling":
                    self.spawned += 1
                self.things.append([x, y, kind, 0])
            self.spawn = random.randint(50, 110)
        for t in self.things:
            t[3] += 1
        for t in [t for t in self.things if t[3] > 200]:
            self.things.remove(t)
            if t[2] == "maling":
                self.escaped += 1
                self.pops.append([t[0], t[1] - 30, 50, "Malingnya kabur!", ORANGE])
        if self.inp.p(pygame.K_SPACE, pygame.K_RETURN, pygame.K_e):
            hit = next((t for t in self.things if math.hypot(t[0] - self.lx, t[1] - 12 - self.ly) < 20), None)
            if hit is None:
                self.sfx.play("whoosh")
            else:
                self.things.remove(hit)
                if hit[2] == "maling":
                    self.caught += 1
                    self.pops.append([hit[0], hit[1] - 30, 50, "TERTANGKAP!", GREEN])
                    self.sfx.play("coin")
                    import fx
                    fx.boom(hit[0] * S, (hit[1] - 20) * S, "HAP!", 0.9, (255, 220, 90))
                elif hit[2] == "kucing":
                    self.wrong += 1
                    self.pops.append([hit[0], hit[1] - 30, 50, "Meong! Cuma kucing.", CREAM])
                    self.sfx.play("bad")
                else:
                    self.wrong += 1
                    self.pops.append([hit[0], hit[1] - 30, 50, "Lho, ini Pak Haji pulang ngaji!", ORANGE])
                    self.sfx.play("bad")

    def draw(self, low):
        low.fill((24, 28, 50))
        for x in range(0, W, 50):                                       # rumah-rumah
            pygame.draw.rect(low, (50, 46, 60), (x, 40, 44, 50))
            pygame.draw.polygon(low, (70, 40, 46), [(x - 4, 42), (x + 22, 26), (x + 48, 42)])
            pygame.draw.rect(low, (90, 80, 50), (x + 8, 54, 10, 10))
        pygame.draw.rect(low, (44, 48, 44), (0, 90, W, H - 90))
        pygame.draw.line(low, (90, 90, 96), (0, 108), (W, 102), 1)      # tali jemuran
        for k in range(9):
            x = 14 + k * 34
            pygame.draw.rect(low, [(180, 60, 60), (60, 110, 180), (200, 200, 200)][k % 3], (x, 104 - k % 2 * 2, 12, 14))
        for x, y in self.spots:                                          # semak
            shake = 0
            for t in self.things:
                if (t[0], t[1]) == (x, y) and t[3] < 40:
                    shake = random.randint(-1, 1)
            pygame.draw.ellipse(low, (30, 70, 44), (x - 14 + shake, y - 10, 28, 16))
        for x, y, kind, age in self.things:
            if kind == "maling":
                sp.draw_person(low, self.thief, x, y + 4, "walk", (self.t // 8) % 4, 1 if (age // 60) % 2 else -1)
                pygame.draw.circle(low, (150, 130, 90), (x + 8, y - 16), 6)         # karung
            elif kind == "kucing":
                pygame.draw.ellipse(low, (90, 80, 70), (x - 8, y - 6, 16, 10))
                pygame.draw.circle(low, (90, 80, 70), (x + 7, y - 8), 5)
                pygame.draw.line(low, (90, 80, 70), (x - 8, y - 4), (x - 13, y - 10), 2)
            else:
                sp.draw_person(low, self.warga, x, y + 4, "idle", 0, 1)

    def draw_ui(self, scr):
        # gelap + lingkaran senter
        dark = pygame.Surface((SW, SH), pygame.SRCALPHA)
        dark.fill((0, 0, 10, 236))
        lx, ly = int(self.lx * S), int(self.ly * S)
        for r, a in ((150, 170), (125, 110), (100, 50), (80, 0)):
            pygame.draw.circle(dark, (0, 0, 10, a), (lx, ly), r)
        scr.blit(dark, (0, 0))
        for x, y, kind, age in self.things:                               # mata menyala di gelap
            if kind != "warga" and (age // 20) % 3:
                pygame.draw.circle(scr, (250, 240, 120), (x * S - 4, (y - 14) * S), 3)
                pygame.draw.circle(scr, (250, 240, 120), (x * S + 6, (y - 14) * S), 3)
        for x, y, tm, s_, c in self.pops:
            text(scr, s_, x * S, y * S, 30, c, "center")
        hud(scr, "RONDA MALAM", f"Tertangkap {self.caught}   Salah {self.wrong}   Kabur {self.escaped}",
            self.caught * self.PAY)
        secs = max(0, self.time // 60)
        text(scr, f"{secs} dtk", SW - 240, 28, 36, RED if secs < 8 else WHITE, "right")
        if self.count > 0:
            intro_box(scr, [("Pak RT: \"Jemuran warga hilang terus. Kita sergap malam ini!\"", CREAM),
                            ("Arahkan senter (panah), semak yang bergoyang = ada sesuatu.", WHITE),
                            ("Spasi untuk menyergap. Jangan sampai salah tangkap kucing / warga!", YELLOW)])
        if self.time <= 0:
            finish_box(scr, "RONDA SELESAI", f"{self.caught} maling tertangkap", self.over)
