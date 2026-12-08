"""Dakon (congklak) melawan sahabat kampung: papan 2 x 7 lubang + 2 lumbung, 7 biji per lubang.

Aturan (yang umum dimainkan di kampung):
- Pilih lubang di barismu yang berisi biji, ambil semua, sebarkan satu-satu berlawanan arah jarum jam
  (barismu ke kanan, lumbungmu, baris lawan ke kiri). Lumbung lawan dilewati.
- Biji terakhir jatuh di lumbung sendiri: main lagi.
- Jatuh di lubang yang ada isinya: ambil semua isinya, lanjut menyebar (berantai).
- Jatuh di lubang kosong milik sendiri: "nembak", isi lubang seberang + biji itu masuk lumbungmu. Giliran habis.
- Jatuh di lubang kosong milik lawan: giliran habis.
- Permainan selesai bila yang mendapat giliran tidak punya biji; sisa biji masuk lumbung pemilik barisnya.
Indeks papan: 0-6 lubang pemain (kiri ke kanan), 7 lumbung pemain (kanan), 8-14 lubang lawan (kanan ke kiri),
15 lumbung lawan (kiri)."""
import math
import random

import pygame

from engine import SW, SH, WHITE, YELLOW, GREY, CREAM, GREEN, RED, CONFIRM, LEFT, RIGHT, text
from scenes import Scene

N = 7
LUMBUNG_P, LUMBUNG_L = 7, 15
JEDA = 5                       # frame per biji saat menyebar


def awal():
    papan = [N] * 16
    papan[LUMBUNG_P] = papan[LUMBUNG_L] = 0
    return papan


def milik(i):
    return "p" if 0 <= i <= 7 else "l"


def lubang(siapa):
    return range(0, 7) if siapa == "p" else range(8, 15)


def lumbung(siapa):
    return LUMBUNG_P if siapa == "p" else LUMBUNG_L


def seberang(i):
    return 14 - i


def langkah(papan, i, siapa):
    """Jalankan satu giliran dari lubang i. Hasil: (papan baru, main_lagi, daftar indeks yang dilewati)."""
    p = list(papan)
    jejak = []
    lewat = LUMBUNG_L if siapa == "p" else LUMBUNG_P
    biji, p[i] = p[i], 0
    pos = i
    for _ in range(60):                                         # batas putaran berantai
        while biji:
            pos = (pos + 1) % 16
            if pos == lewat:
                continue
            p[pos] += 1
            biji -= 1
            jejak.append(pos)
        if pos == lumbung(siapa):
            return p, True, jejak
        if p[pos] > 1:                                          # lubang berisi: ambil, sebar lagi
            biji, p[pos] = p[pos], 0
            jejak.append(-1 - pos)                              # penanda "ambil" (untuk animasi)
            continue
        if milik(pos) == siapa and p[seberang(pos)] > 0:        # nembak
            p[lumbung(siapa)] += p[pos] + p[seberang(pos)]
            p[pos] = p[seberang(pos)] = 0
            jejak.append(-100)
        return p, False, jejak
    return p, False, jejak


def habis(papan, siapa):
    return all(papan[i] == 0 for i in lubang(siapa))


def tutup(papan):
    p = list(papan)
    for s in ("p", "l"):
        for i in lubang(s):
            p[lumbung(s)] += p[i]
            p[i] = 0
    return p


def pilih_ai(papan, pintar=0.7):
    """Lawan komputer: sering memilih langkah terbaik (selisih lumbung), kadang asal pilih."""
    sah = [i for i in lubang("l") if papan[i]]
    if not sah:
        return None
    if random.random() > pintar:
        return random.choice(sah)
    def nilai(i):
        p, lagi, _ = langkah(papan, i, "l")
        return p[LUMBUNG_L] - p[LUMBUNG_P] + (4 if lagi else 0)
    return max(sah, key=lambda i: (nilai(i), random.random()))


class DakonScene(Scene):
    def track(self):
        return "desa"

    def __init__(self, game, done, lawan="Wulan", look=None, judul="MAIN DAKON"):
        super().__init__(game)
        self.done = done
        self.lawan = lawan
        self.look = look
        self.judul = judul
        self.papan = awal()
        self.giliran = "p"
        self.pilih = 3
        self.anim = None             # [papan_tujuan, jejak, langkah_ke, timer, main_lagi, siapa]
        self.tampil = list(self.papan)
        self.tangan = None           # posisi tangan saat menyebar (indeks)
        self.pesan = ("Giliranmu! Pilih lubang di barismu.", 200)
        self.tunggu_ai = 0
        self.selesai = None
        self.over = 0

    # ------------------------------------------------------------ logika
    def mulai_langkah(self, i, siapa):
        p, lagi, jejak = langkah(self.papan, i, siapa)
        self.tampil = list(self.papan)
        self.tampil[i] = 0
        self.anim = [p, jejak, 0, JEDA, lagi, siapa]
        self.tangan = i
        self.sfx.play("select")

    def akhir_langkah(self):
        p, _, _, _, lagi, siapa = self.anim
        self.papan = p
        self.tampil = list(p)
        self.anim = None
        self.tangan = None
        lain = "l" if siapa == "p" else "p"
        nama = "Kamu" if siapa == "p" else self.lawan
        if lagi and not habis(self.papan, siapa):
            self.giliran = siapa
            self.pesan = (f"{nama} masuk lumbung: main lagi!", 120)
        else:
            self.giliran = lain
            self.pesan = ("Giliranmu!" if lain == "p" else f"Giliran {self.lawan}...", 90)
        if habis(self.papan, self.giliran):
            self.papan = self.tampil = tutup(self.papan)
            a, b = self.papan[LUMBUNG_P], self.papan[LUMBUNG_L]
            self.selesai = {"menang": a > b, "seri": a == b, "skor": (a, b)}
            self.sfx.play("coin" if a >= b else "back")
        elif self.giliran == "l":
            self.tunggu_ai = 40

    def update(self):
        super().update()
        if self.pesan and self.pesan[1] > 0:
            self.pesan = (self.pesan[0], self.pesan[1] - 1)
        if self.selesai:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done(dict(self.selesai))
            return
        if self.anim:
            cepat = self.inp.h(CONFIRM)
            self.anim[3] -= 3 if cepat else 1
            while self.anim and self.anim[3] <= 0:
                p, jejak, k, _, lagi, siapa = self.anim
                if k >= len(jejak):
                    self.akhir_langkah()
                    return
                pos = jejak[k]
                if pos == -100:                                  # nembak
                    self.tampil = list(p)
                    self.pesan = ("Nembak! Biji seberang diambil." if siapa == "p" else f"{self.lawan} nembak!", 90)
                    self.sfx.play("coin")
                elif pos < 0:                                    # ambil isi lubang, lanjut berantai
                    self.tampil[-1 - pos] = 0
                    self.tangan = -1 - pos
                else:
                    self.tampil[pos] += 1
                    self.tangan = pos
                self.anim[2] = k + 1
                self.anim[3] += JEDA
            return
        if self.giliran == "l":
            self.tunggu_ai -= 1
            if self.tunggu_ai <= 0:
                i = pilih_ai(self.papan)
                if i is not None:
                    self.mulai_langkah(i, "l")
            return
        inp = self.inp
        for k, kk in enumerate((pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7)):
            if inp.p(kk):
                self.pilih = k
        if inp.p(LEFT):
            self.pilih = (self.pilih - 1) % N
            self.sfx.play("move")
        elif inp.p(RIGHT):
            self.pilih = (self.pilih + 1) % N
            self.sfx.play("move")
        elif inp.p(CONFIRM):
            if self.papan[self.pilih]:
                self.mulai_langkah(self.pilih, "p")
            else:
                self.pesan = ("Lubang itu kosong. Pilih yang ada bijinya.", 90)
                self.sfx.play("back")

    # ------------------------------------------------------------ gambar
    @staticmethod
    def pos_lubang(i):
        """Titik tengah lubang / lumbung di layar besar."""
        if i == LUMBUNG_P:
            return 1098, 400
        if i == LUMBUNG_L:
            return 182, 400
        if i < 7:
            return 290 + i * 117, 470
        return 290 + (14 - i) * 117, 330

    def draw(self, low):
        low.fill((92, 62, 40))
        for y in range(0, low.get_height(), 6):                   # lantai papan kayu
            pygame.draw.line(low, (84, 56, 36), (0, y), (low.get_width(), y))

    def biji(self, scr, cx, cy, n, r):
        rng = random.Random(cx * 31 + cy)
        for k in range(min(n, 24)):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(0, r * 0.62) if n > 1 else 0
            x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
            pygame.draw.circle(scr, (58, 40, 30), (int(x) + 1, int(y) + 2), 6)
            pygame.draw.circle(scr, (236, 222, 196), (int(x), int(y)), 6)
            pygame.draw.circle(scr, (255, 250, 236), (int(x) - 2, int(y) - 2), 2)
        text(scr, str(n), cx, cy + r + 4, 24, CREAM, "center")

    def draw_ui(self, scr):
        text(scr, self.judul, SW // 2, 36, 44, YELLOW, "center")
        papan = pygame.Rect(110, 250, SW - 220, 300)
        pygame.draw.rect(scr, (60, 36, 22), papan.move(0, 10), border_radius=150)
        pygame.draw.rect(scr, (150, 96, 54), papan, border_radius=150)
        pygame.draw.rect(scr, (186, 128, 76), papan.inflate(-16, -16), 4, border_radius=142)
        for i in range(16):
            cx, cy = self.pos_lubang(i)
            besar = i in (LUMBUNG_P, LUMBUNG_L)
            r = 62 if besar else 44
            rect = pygame.Rect(0, 0, r * 2 - (20 if besar else 0), r * (3 if besar else 2) - (40 if besar else 0))
            rect.center = (cx, cy)
            pygame.draw.ellipse(scr, (84, 50, 28), rect)
            pygame.draw.ellipse(scr, (110, 70, 40), rect.inflate(-8, -8))
            if self.tangan == i:
                pygame.draw.ellipse(scr, (255, 220, 120), rect.inflate(6, 6), 4)
            if i < 7 and i == self.pilih and self.giliran == "p" and not self.anim and not self.selesai:
                k = 3 + int(2 * math.sin(self.t / 6))
                pygame.draw.ellipse(scr, YELLOW, rect.inflate(10 + k, 10 + k), 5)
                text(scr, "v", cx, cy - 104, 34, YELLOW, "center")
            self.biji(scr, cx, cy - 6, self.tampil[i], r - 10)
        a, b = self.tampil[LUMBUNG_P], self.tampil[LUMBUNG_L]
        text(scr, f"{self.lawan}: {b}", 182, 196, 32, (255, 200, 200), "center")
        text(scr, f"Kamu: {a}", 1098, 196, 32, (200, 255, 200), "center")
        text(scr, f"Baris {self.lawan} (atas)", SW // 2, 226, 22, GREY, "center")
        text(scr, "Barismu (bawah)", SW // 2, 566, 22, GREY, "center")
        if self.selesai:
            s = self.selesai
            judul = "KAMU MENANG!" if s["menang"] else ("SERI!" if s["seri"] else f"{self.lawan.upper()} MENANG!")
            text(scr, judul, SW // 2, 600, 46, GREEN if s["menang"] else (YELLOW if s["seri"] else RED), "center")
            if self.over > 40:
                text(scr, "OK: lanjut", SW // 2, 660, 28, CREAM, "center")
            return
        if self.pesan and self.pesan[1] > 0:
            text(scr, self.pesan[0], SW // 2, 96, 32, WHITE, "center")
        text(scr, "Kiri/Kanan pilih lubang, OK sebar biji (tahan OK = cepat). Masuk lumbung = main lagi.",
             SW // 2, 640, 24, CREAM, "center")
