"""Diskotik: kalau menuruti ajakan dugem Rani (pacar toxic). Malam berjalan 22.00 -> 03.00.
- OK pas dentuman = joget kompak (Rani senang). Meleset = salah langkah.
- Rani terus pesan minuman mahal ke tagihanmu. Saldo menipis = Rani manyun.
- BACK dua kali = pamit pulang duluan (Rani ngambek, tapi dompet & badan selamat).
Hasil ke done(r): {"tagihan", "pas", "salah", "pulang_awal", "jam", "habis"}."""
import math
import random

import pygame

from engine import SW, WHITE, YELLOW, GREY, CREAM, GREEN, RED, CONFIRM, BACK, text, rupiah
from scenes import Scene
import sprites as sp

DURASI = 60 * 50            # 50 detik = 22.00 -> 03.00
KETUKAN = 30                # 120 bpm
TOLERANSI = 7               # frame dari dentuman yang masih dihitung pas
NAMA_TEMPAT = "NEON 99"
PESANAN = [("Mocktail neon", 45000), ("Jus mahal pakai payung", 38000), ("Seporsi kentang & sosis", 55000),
           ("Minuman 'paket meja'", 85000), ("Air mineral (harganya kayak emas)", 25000)]
PESANAN_COWO = [("Rokok sebungkus (harga diskotik)", 60000), ("Liquid vape rasa mangga", 75000),
                ("Patungan meja anak-anak motor", 90000), ("Kentang & sosis buat tongkrongannya", 55000),
                ("Minuman 'paket meja'", 85000)]
WARNA = [(255, 60, 160), (60, 200, 255), (160, 90, 255), (255, 210, 60), (60, 255, 150)]


class DiskotikScene(Scene):
    def track(self):
        return "gelut"

    def __init__(self, game, done, pasangan="Rani", look=None, saldo=0, masuk=150000, player_look=None, pesanan=None):
        super().__init__(game)
        self.done = done
        self.pasangan = pasangan
        self.look = look
        self.pl = player_look
        self.saldo = saldo
        self.menu_pesan = pesanan or PESANAN
        self.tagihan = min(masuk, saldo)
        self.pas = 0
        self.salah = 0
        self.kombo = 0
        self.senang = 50
        self.habis = False
        self.f = 0
        self.pulang_tanya = 0
        self.selesai = None
        self.over = 0
        self.pesan = (f"Tiket masuk + minuman pertama {rupiah(self.tagihan)}. Tekan OK pas dentuman!", 180)
        self.pesanan_berikut = 60 * random.randint(5, 8)
        self.efek = []                       # [x, y, teks, warna, umur]
        self.denyut = 0
        rng = random.Random(7)
        self.kerumunan = [(rng.randint(0, 320), rng.randint(96, 116), rng.choice(WARNA), rng.random() * 6)
                          for _ in range(26)]

    # ------------------------------------------------------------ logika
    def jam(self):
        return 22 * 60 + 300 * min(self.f, DURASI) // DURASI          # menit sejak tengah malam kemarin

    def jam_teks(self):
        m = self.jam() % (24 * 60)
        return f"{m // 60:02d}.{m % 60:02d}"

    def akhiri(self, pulang_awal):
        self.selesai = {"tagihan": self.tagihan, "pas": self.pas, "salah": self.salah, "pulang_awal": pulang_awal,
                        "jam": self.jam_teks(), "habis": self.habis, "senang": self.senang}
        self.sfx.play("back" if pulang_awal else "coin")

    def update(self):
        super().update()
        if self.pesan and self.pesan[1] > 0:
            self.pesan = (self.pesan[0], self.pesan[1] - 1)
        for e in self.efek:
            e[1] -= 0.6
            e[4] -= 1
        self.efek = [e for e in self.efek if e[4] > 0]
        if self.selesai:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done(dict(self.selesai))
            return
        self.f += 1
        fase = self.f % KETUKAN
        if fase == 0:
            self.denyut = 8
        elif self.denyut:
            self.denyut -= 1
        if self.pulang_tanya:
            self.pulang_tanya -= 1
        if self.f >= DURASI:
            self.pesan = ("Jam tiga pagi. Lampu dinyalakan, musik berhenti.", 200)
            self.akhiri(False)
            return
        # Rani pesan lagi
        self.pesanan_berikut -= 1
        if self.pesanan_berikut <= 0:
            self.pesanan_berikut = 60 * random.randint(5, 9)
            nama, harga = random.choice(self.menu_pesan)
            if self.saldo - self.tagihan >= harga:
                self.tagihan += harga
                self.pesan = (f"{self.pasangan}: \"Pesen {nama} ya, Sayang!\" (+{rupiah(harga)})", 150)
                self.efek.append([295, 70, f"+{rupiah(harga)}", RED, 70])
                self.sfx.play("coin")
            elif not self.habis:
                self.habis = True
                self.senang = max(0, self.senang - 20)
                self.pesan = (f"Saldomu habis. {self.pasangan} manyun: \"Ih, kok miskin sih?\"", 200)
                self.sfx.play("back")
        inp = self.inp
        if inp.p(BACK):
            if self.pulang_tanya:
                self.pesan = (f"Kamu pamit pulang duluan. {self.pasangan} ngambek.", 200)
                self.akhiri(True)
            else:
                self.pulang_tanya = 120
                self.pesan = ("Pulang duluan? Tekan Pulang sekali lagi.", 120)
                self.sfx.play("move")
            return
        if inp.p(CONFIRM):
            jarak = min(fase, KETUKAN - fase)
            if jarak <= TOLERANSI:
                self.pas += 1
                self.kombo += 1
                self.senang = min(100, self.senang + 2)
                self.efek.append([160 + random.randint(-20, 20), 120, "PAS!" if self.kombo < 5 else f"x{self.kombo}",
                                  random.choice(WARNA), 40])
                self.sfx.play("select")
            else:
                self.salah += 1
                self.kombo = 0
                self.senang = max(0, self.senang - 1)
                self.efek.append([160, 120, "meleset", GREY, 30])

    # ------------------------------------------------------------ gambar
    def draw(self, low):
        t = self.f
        w, h = low.get_size()
        low.fill((14, 8, 24))
        pygame.draw.rect(low, (24, 12, 40), (0, 0, w, 96))
        # panggung DJ
        pygame.draw.rect(low, (40, 24, 60), (124, 62, 72, 30))
        pygame.draw.rect(low, (70, 40, 100), (124, 62, 72, 4))
        for i in range(8):
            tinggi = 3 + int(6 * abs(math.sin(t / 6 + i)))
            pygame.draw.rect(low, WARNA[i % 5], (130 + i * 8, 86 - tinggi, 5, tinggi))
        # bola disko
        pygame.draw.line(low, (120, 120, 140), (160, 0), (160, 14))
        pygame.draw.circle(low, (200, 200, 220), (160, 22), 9)
        for i in range(6):
            a = t / 20 + i
            pygame.draw.circle(low, WHITE, (160 + int(math.cos(a) * 6), 22 + int(math.sin(a * 1.3) * 5)), 1)
        # sorot lampu
        sorot = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(4):
            a = math.sin(t / 50 + i * 1.7) * 0.9
            x2 = 160 + math.sin(a) * 260
            c = WARNA[(i + t // 120) % 5]
            pygame.draw.polygon(sorot, (*c, 40), [(160, 22), (x2 - 22, h), (x2 + 22, h)])
        low.blit(sorot, (0, 0))
        # kerumunan (siluet bergoyang)
        for x, y, c, fz in self.kerumunan:
            dy = int(2 * abs(math.sin(t / 7.5 + fz)))
            pygame.draw.rect(low, (30, 20, 44), (x - 4, y - 14 - dy, 8, 18))
            pygame.draw.circle(low, (30, 20, 44), (x, y - 17 - dy), 4)
            pygame.draw.rect(low, tuple(v // 3 for v in c), (x - 4, y - 12 - dy, 8, 2))
        # lantai dansa
        for gx in range(0, w, 20):
            for gy in range(118, h, 10):
                k = (gx // 20 + gy // 10 + t // KETUKAN) % 5
                c = WARNA[k] if (gx // 20 + gy // 10 + t // KETUKAN) % 3 == 0 else (40, 26, 60)
                if self.denyut and c != (40, 26, 60):
                    c = tuple(min(255, v + 40) for v in c)
                pygame.draw.rect(low, c, (gx + 1, gy + 1, 18, 8))
        # tokoh
        ketuk = (t // KETUKAN) % 4
        pose = ("idle", "jump", "idle", "punch")[ketuk]
        if self.look:
            sp.draw_person(low, self.look, 186, 150, "idle" if self.habis else pose, ketuk, -1)
        if self.pl:
            sp.draw_person(low, self.pl, 140, 150, ("punch", "idle", "jump", "idle")[ketuk] if self.kombo else "idle",
                           ketuk, 1)

    def draw_ui(self, scr):
        neon = WARNA[(self.f // 20) % 5]
        text(scr, NAMA_TEMPAT, SW // 2, 30, 50, neon, "center")
        text(scr, self.jam_teks(), 40, 30, 40, CREAM)
        text(scr, f"Tagihan: {rupiah(self.tagihan)}", SW - 40, 30, 32, (255, 150, 150), "right")
        text(scr, f"Sisa saldo: {rupiah(self.saldo - self.tagihan)}", SW - 40, 66, 24, GREY, "right")
        text(scr, f"{self.pasangan} senang", 40, 80, 24, (255, 190, 220))
        pygame.draw.rect(scr, (60, 30, 60), (40, 108, 220, 14))
        pygame.draw.rect(scr, (255, 90, 170), (40, 108, int(220 * self.senang / 100), 14))
        for x, y, s, c, umur in self.efek:
            text(scr, s, int(x * 4), int(y * 4), 30, c, "center")
        if self.selesai:
            s = self.selesai
            text(scr, "PULANG DULUAN" if s["pulang_awal"] else "PESTA SELESAI", SW // 2, 250, 54,
                 YELLOW if s["pulang_awal"] else RED, "center")
            text(scr, f"Tagihan malam ini: {rupiah(s['tagihan'])}", SW // 2, 320, 34, WHITE, "center")
            if self.over > 40:
                text(scr, "OK: lanjut", SW // 2, 380, 28, CREAM, "center")
            return
        # penanda ketukan: lingkaran mengecil ke dentuman
        fase = self.f % KETUKAN
        r = 30 + int(70 * (KETUKAN - fase) / KETUKAN)
        pas = min(fase, KETUKAN - fase) <= TOLERANSI
        cx, cy = SW // 2, 640
        pygame.draw.circle(scr, GREEN if pas else (120, 90, 160), (cx, cy), 30, 4)
        pygame.draw.circle(scr, neon, (cx, cy), r, 3)
        text(scr, f"Joget pas: {self.pas}", cx + 130, cy - 14, 26, CREAM)
        if self.pesan and self.pesan[1] > 0:
            text(scr, self.pesan[0], SW // 2, 140, 28, WHITE, "center")
        text(scr, "OK pas dentuman = joget.  Pulang 2x = pulang duluan.", SW // 2, 690, 22, GREY, "center")
