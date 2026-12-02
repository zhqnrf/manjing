"""Pergantian hari: matahari terbenam di balik gunung -> malam berbintang -> matahari terbit.

SkyScene(game, then, mode):
  mode "tidur" : senja -> malam -> pagi (setelah tidur), lalu then()
  mode "buka"  : langsung pemandangan sesuai waktu simpanan (pagi = matahari terbit) saat profil dibuka
Gambar resolusi rendah 320x180 (gaya piksel), teks di layar penuh. Enter: percepat / lewati."""
import math
import random

import pygame

from engine import W, H, SW, SH, WHITE, YELLOW, CREAM, text
from scenes import Scene
import world

SUNSET_END, NIGHT_END, RISE_END = 170, 280, 450


def lerp(a, b, k):
    return a + (b - a) * k


def mixc(c1, c2, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(lerp(c1[i], c2[i], k)) for i in range(3))


# warna langit (atas, cakrawala) di titik-titik waktu: 0 siang, 1 senja, 2 malam, 3 fajar, 4 pagi
SKY = [((96, 168, 236), (190, 226, 250)), ((70, 60, 130), (250, 140, 80)), ((10, 14, 40), (30, 34, 74)),
       ((40, 50, 110), (246, 170, 120)), ((110, 180, 240), (236, 230, 200))]
# warna gunung (jauh, tengah, dekat) & sawah per titik waktu
MTN = [((120, 150, 190), (80, 130, 120), (60, 110, 70), (90, 160, 70)),
       ((140, 90, 130), (100, 64, 100), (60, 40, 66), (80, 70, 50)),
       ((30, 34, 64), (22, 26, 50), (14, 18, 36), (18, 26, 30)),
       ((120, 100, 150), (80, 74, 110), (50, 56, 70), (60, 90, 60)),
       ((130, 160, 200), (86, 136, 126), (64, 116, 76), (96, 168, 76))]


def blend(table, ph):
    """ph 0..4 kontinu -> campuran dua titik terdekat."""
    i = int(min(3, max(0, math.floor(ph))))
    k = ph - i
    a, b = table[i], table[i + 1]
    return tuple(mixc(a[j], b[j], k) for j in range(len(a)))


def ridge(seed, base, amp, x):
    return base - (math.sin(x * 0.021 + seed) * amp + math.sin(x * 0.047 + seed * 2.3) * amp * 0.45
                   + math.sin(x * 0.11 + seed * 0.7) * amp * 0.15)


class SkyScene(Scene):
    def __init__(self, game, then, mode="tidur"):
        super().__init__(game)
        self.then = then
        self.mode = mode
        st = self.st
        self.city = world.CITIES.get(st.get("city"), {}).get("name", "")
        self.cid = st.get("city") or "desa"
        crng = random.Random(sum(map(ord, self.cid)))
        self.blocks = []                       # gedung kota: (x, w, h, lapis, acak)
        for lay, base_h in enumerate((60, 34)):
            x = -10
            while x < W + 10:
                w = crng.randint(16, 30) if lay == 0 else crng.randint(20, 38)
                self.blocks.append((x, w, crng.randint(base_h - 18, base_h + 14), lay, crng.random()))
                x += w + crng.randint(0, 4)
        self.day = st.get("day", 1)
        slot = st.get("slot", 0)
        if mode == "buka":
            # pagi: matahari terbit; siang: cerah; sore: senja; malam: berbintang
            self.t = {0: NIGHT_END, 1: RISE_END, 2: 60, 3: 230}.get(slot, NIGHT_END)
            self.end = self.t + (170 if slot == 0 else 120)
        else:
            self.end = RISE_END + 90
        self.slot = slot
        rng = random.Random(self.day * 7 + 3)
        self.stars = [(rng.randrange(W), rng.randrange(0, 100), rng.random()) for _ in range(90)]
        self.birds = [(rng.uniform(-60, 40), rng.uniform(30, 70), rng.uniform(0.5, 0.9)) for _ in range(5)]
        self.flies = [[rng.uniform(0, W), rng.uniform(130, 170), rng.random() * 6] for _ in range(14)]
        self.played = set()

    def track(self):
        return None

    # ------------------------------------------------------------ waktu
    def phase(self):
        """0 siang .. 1 senja .. 2 malam .. 3 fajar .. 4 pagi"""
        t = self.t
        if self.mode == "buka" and self.slot == 1:
            return 0.0 if t >= RISE_END else 4.0
        if t < SUNSET_END:
            return lerp(0.3, 1.6, t / SUNSET_END)
        if t < NIGHT_END:
            return lerp(1.6, 2.0, (t - SUNSET_END) / (NIGHT_END - SUNSET_END) * 2) if t < (SUNSET_END + NIGHT_END) / 2 \
                else 2.0 + (t - (SUNSET_END + NIGHT_END) / 2) / (NIGHT_END - SUNSET_END) * 0.8
        if t < RISE_END:
            return lerp(2.4, 3.9, (t - NIGHT_END) / (RISE_END - NIGHT_END))
        return min(4.0, 3.9 + (t - RISE_END) / 100)

    def update(self):
        super().update()
        t = self.t
        snd = self.sfx
        if 200 <= t < NIGHT_END and t % 45 == 0:
            snd.play("jangkrik")
        if t == NIGHT_END + 70 and "kokok" not in self.played:
            self.played.add("kokok")
            snd.play("kokok")
        if t == RISE_END - 20:
            snd.play("st_judul")
        for f in self.flies:
            f[0] += math.sin((t + f[2] * 40) / 30) * 0.3
            f[1] += math.cos((t + f[2] * 50) / 25) * 0.2
        if self.t > 15 and self.inp.p(pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_ESCAPE):
            if self.mode == "tidur" and self.t < NIGHT_END:
                self.t = NIGHT_END + 60          # langsung ke fajar
                snd.play("move")
            else:
                self.finish()
                return
        if self.t >= self.end:
            self.finish()

    def finish(self):
        if self.then:
            then, self.then = self.then, None
            then()

    # ------------------------------------------------------------ gambar
    def sun_pos(self):
        t = self.t
        if t < NIGHT_END:                         # terbenam: turun ke kanan
            k = min(1.0, t / (SUNSET_END + 10))
            return lerp(210, 250, k), lerp(52, 128, k ** 1.3)
        k = min(1.0, (t - NIGHT_END) / (RISE_END - NIGHT_END + 40))
        return lerp(70, 100, k), lerp(130, 48, 1 - (1 - k) ** 1.6)

    def draw(self, low):
        ph = self.phase()
        top, hor = blend(SKY, ph)
        for y in range(0, 132):
            k = (y / 132) ** 1.3
            pygame.draw.line(low, mixc(top, hor, k), (0, y), (W, y))
        night = max(0.0, 1 - abs(ph - 2.1) / 0.75)
        # bintang & bulan
        if night > 0.02:
            for x, y, tw in self.stars:
                b = int(255 * night * (0.5 + 0.5 * math.sin(self.t / 14 + tw * 9)))
                if b > 30:
                    low.set_at((x, y), (b, b, min(255, b + 20)))
            mx, my = 236, 30
            moon = pygame.Surface((26, 26), pygame.SRCALPHA)
            pygame.draw.circle(moon, (250, 246, 220, int(255 * night)), (13, 13), 10)
            pygame.draw.circle(moon, (0, 0, 0, 0), (17, 10), 9)
            low.blit(moon, (mx - 13, my - 13))
        # matahari + pendar
        sx, sy = self.sun_pos()
        if ph < 1.95 or ph > 2.5:
            warm = mixc((255, 240, 160), (255, 120, 60), 1 - abs(ph - (1.0 if ph < 2 else 3.0)) if ph < 3.6 else 0)
            glow = pygame.Surface((90, 90), pygame.SRCALPHA)
            for r in range(44, 10, -4):
                pygame.draw.circle(glow, (*warm, int(16 * (1 - r / 46) * 4)), (45, 45), r)
            low.blit(glow, (sx - 45, sy - 45))
            pygame.draw.circle(low, warm, (int(sx), int(sy)), 10)
            pygame.draw.circle(low, mixc(warm, (255, 255, 230), 0.6), (int(sx) - 2, int(sy) - 2), 5)
        # burung pulang sarang (senja)
        if 0.6 < ph < 1.8:
            for bx, by, sp_ in self.birds:
                x = (bx + self.t * sp_) % (W + 80) - 40
                y = by + math.sin(self.t / 20 + bx) * 3
                wing = 2 if (self.t // 8 + int(bx)) % 2 else -1
                pygame.draw.line(low, (40, 30, 40), (x - 4, y + wing), (x, y), 1)
                pygame.draw.line(low, (40, 30, 40), (x, y), (x + 4, y + wing), 1)
        # gunung tiga lapis
        far, mid, near, field = blend(MTN, ph)
        for col, seed, base, amp in ((far, 1.3, 96, 26), (mid, 4.1, 116, 20), (near, 7.7, 134, 12)):
            pts = [(0, H)] + [(x, ridge(seed, base, amp, x)) for x in range(0, W + 8, 6)] + [(W, H)]
            pygame.draw.polygon(low, col, pts)
            if col is far and ph < 2.6:            # salju/kilau di puncak jauh saat terang
                pass
        # kabut lembah saat fajar
        mist = max(0.0, 1 - abs(ph - 3.3) / 0.7)
        if mist > 0:
            m = pygame.Surface((W, 30), pygame.SRCALPHA)
            for k in range(6):
                pygame.draw.ellipse(m, (240, 236, 246, int(70 * mist)),
                                    ((k * 64 + self.t * 0.2) % (W + 80) - 80, 6 + (k % 2) * 6, 120, 16))
            low.blit(m, (0, 118))
        if self.cid != "desa":
            self.draw_city(low, ph, night)
            return
        # sawah & pematang
        pygame.draw.rect(low, field, (0, 140, W, 40))
        for y in range(144, H, 7):
            pygame.draw.line(low, mixc(field, (0, 0, 0), 0.18), (0, y), (W, y + 2))
        # rumah kecil + lampu jendela
        hx, hy = 52, 136
        wall = mixc((200, 170, 120), (30, 28, 40), night)
        roof = mixc((170, 70, 50), (24, 20, 30), night)
        pygame.draw.rect(low, wall, (hx - 14, hy - 12, 28, 14))
        pygame.draw.polygon(low, roof, [(hx - 18, hy - 11), (hx, hy - 24), (hx + 18, hy - 11)])
        lamp = (255, 210, 120) if ph > 1.3 and ph < 3.4 else mixc((90, 120, 150), (40, 40, 60), night)
        pygame.draw.rect(low, lamp, (hx - 9, hy - 8, 5, 5))
        pygame.draw.rect(low, mixc((110, 80, 50), (20, 16, 20), night), (hx + 3, hy - 8, 6, 10))
        if lamp[0] == 255:
            g = pygame.Surface((20, 16), pygame.SRCALPHA)
            for r, al in ((8, 18), (6, 26), (4, 34)):
                pygame.draw.ellipse(g, (255, 200, 120, al), (10 - r, 8 - r * 0.7, r * 2, r * 1.4))
            low.blit(g, (hx - 16, hy - 13))
        # pohon kelapa di kanan
        tx, ty = 276, 150
        trunk = mixc((110, 84, 56), (16, 16, 24), night)
        leaf = mixc((50, 130, 60), (14, 22, 26), night)
        pygame.draw.line(low, trunk, (tx, ty), (tx - 6, ty - 38), 3)
        cx_, cy_ = tx - 6, ty - 38
        sway = math.sin(self.t / 40) * 1.5
        for side, ln in ((-1, 20), (1, 20), (-1, 14), (1, 15), (-0.3, 11), (0.4, 12)):
            pts = []
            for k in range(7):
                u = k / 6
                pts.append((cx_ + side * ln * u + sway * u, cy_ - 4 * math.sin(u * 2.4) + 10 * u * u * abs(side) + 2 * u))
            pygame.draw.lines(low, leaf, False, pts, 2)
        pygame.draw.circle(low, mixc((90, 70, 40), (14, 14, 20), night), (int(cx_), int(cy_ + 2)), 2)
        # kunang-kunang malam
        if night > 0.3:
            for x, y, s in self.flies:
                if (self.t + int(s * 30)) % 50 < 34:
                    low.set_at((int(x), int(y)), (220, 255, 120))

    def draw_city(self, low, ph, night):
        """Kota: siluet gedung, jendela menyala saat gelap, jalan & lampu jalan."""
        far, mid, near, field = blend(MTN, ph)
        lit = 1.2 < ph < 3.5
        for x, w, h, lay, r in self.blocks:
            base = 150 if lay == 0 else 156
            col = mixc(mid if lay == 0 else near, (12, 12, 22), 0.25 + 0.15 * lay)
            pygame.draw.rect(low, col, (x, base - h, w, h))
            pygame.draw.rect(low, mixc(col, (255, 255, 255), 0.08), (x, base - h, w, 2))
            if r > 0.6:
                pygame.draw.rect(low, col, (x + w // 2 - 1, base - h - 8, 2, 8))
                if lit and (self.t // 20) % 2:
                    low.set_at((x + w // 2, base - h - 9), (255, 60, 60))
            for wy in range(base - h + 5, base - 4, 6):
                for wx in range(x + 3, x + w - 3, 5):
                    on = ((wx * 7 + wy * 13 + int(r * 100)) % 5) < (3 if lit else 0)
                    c = (255, 214, 120) if on else mixc(col, (150, 180, 210), 0.25 * (1 - night))
                    pygame.draw.rect(low, c, (wx, wy, 2, 3))
        road = mixc((70, 70, 76), (20, 20, 28), night)
        pygame.draw.rect(low, mixc((160, 156, 150), (40, 40, 50), night), (0, 156, W, 4))
        pygame.draw.rect(low, road, (0, 160, W, 20))
        for x in range(-(self.t // 2) % 30, W, 30):
            pygame.draw.rect(low, mixc((230, 230, 210), (90, 90, 90), night), (x, 169, 14, 2))
        for lx in range(20, W, 90):
            pygame.draw.rect(low, (40, 40, 46), (lx, 132, 2, 26))
            pygame.draw.rect(low, (40, 40, 46), (lx, 132, 8, 2))
            if lit:
                g = pygame.Surface((30, 30), pygame.SRCALPHA)
                for r_, al in ((14, 20), (9, 34), (5, 60)):
                    pygame.draw.circle(g, (255, 220, 140, al), (15, 15), r_)
                low.blit(g, (lx - 8, 120))
                pygame.draw.rect(low, (255, 236, 170), (lx + 5, 133, 3, 2))
        cx = (self.t * 1.3) % (W + 60) - 30                                # mobil lewat
        pygame.draw.rect(low, mixc((60, 120, 200), (20, 30, 50), night), (int(cx), 162, 22, 7), border_radius=2)
        if lit:
            pygame.draw.rect(low, (255, 250, 200), (int(cx) + 21, 164, 2, 2))
            pygame.draw.rect(low, (240, 60, 60), (int(cx), 164, 1, 2))

    def draw_ui(self, scr):
        ph = self.phase()
        t = self.t
        if self.mode == "tidur" and t < NIGHT_END:
            a = min(1.0, t / 40) * min(1.0, (NIGHT_END - t) / 40)
            msg = "Matahari terbenam di balik gunung..." if t < SUNSET_END else "Malam yang sunyi. Selamat tidur."
            _txt(scr, msg, SW // 2, 70, 40, CREAM, a)
        else:
            a = min(1.0, max(0.0, (t - NIGHT_END - 20) / 40)) if self.mode == "tidur" else min(1.0, (self.t - self.end + 170) / 30 + 1)
            label = {0: "Pagi", 1: "Siang", 2: "Sore", 3: "Malam"}.get(self.slot if self.mode == "buka" else 0, "Pagi")
            _txt(scr, f"HARI KE-{self.day}", SW // 2, 60, 80, YELLOW, a)
            _txt(scr, f"{label} di {self.city}" if self.city else label, SW // 2, 150, 36, WHITE, a)
        if t > 15:
            _txt(scr, "Enter: lanjut", SW - 120, SH - 40, 24, (220, 220, 230), 0.7)


def _txt(scr, s, x, y, size, col, alpha):
    if alpha <= 0.02:
        return
    tmp = pygame.Surface((SW, size * 2), pygame.SRCALPHA)
    text(tmp, s, x, size // 3, size, col, "center")
    tmp.set_alpha(int(255 * max(0.0, min(1.0, alpha))))
    scr.blit(tmp, (0, y - size // 3))


def after_sleep(scene, title, lines):
    """Dipanggil setelah tidur: pemandangan pergantian hari, lalu ringkasan hari baru."""
    from scenes import ResultScene
    from engine import save_game
    scene.check_quests(silent=True)
    save_game(scene.st)
    g = scene.game
    place = scene.place_type() if hasattr(scene, "place_type") else None
    g.change(SkyScene(g, lambda: g.change(ResultScene(g, title, lines, scene.back_to_city, True, place=place)), "tidur"))
