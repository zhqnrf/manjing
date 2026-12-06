"""Penggambar Pulau Manjing bergaya HD 3/4 (buatan sendiri, bentuk membulat).

Satuan logika pulau: 16 px per tile (island.T). Di sini 1 tile = TS px dunia HD,
dunia HD digambar ke permukaan 640x360 lalu dibesarkan 2x ke layar.
"""
import math
import random
import pygame

import island as I

TS = 40
F = TS / I.T                 # faktor logika -> dunia HD
VW, VH = 640, 360
CH = 8                       # tile per chunk
OUT = (30, 22, 28)


def sh(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


GRASS = [(108, 178, 86), (100, 170, 80), (114, 184, 92), (96, 164, 78)]
SAND = (232, 214, 160)
WATER = (64, 148, 206)
ASPHALT = (74, 74, 84)
PAVE = [(178, 168, 156), (170, 160, 148), (186, 176, 162), (164, 154, 144)]
DIRT = (176, 134, 92)


class HDWorld:
    def __init__(self, isl):
        self.isl = isl
        self.chunks = {}
        self.bsurf = {}
        self.sprites = self.collect_sprites()

    # ------------------------------------------------------------ tanah (chunk)
    MAKS_CHUNK = 140           # ~55 MB; yang paling lama tidak dipakai dibuang satu per satu (bukan semua sekaligus)

    def chunk(self, cx, cy):
        key = (cx, cy)
        s = self.chunks.pop(key, None)
        if s is None:
            s = pygame.Surface((CH * TS, CH * TS))
            for ty in range(CH):
                for tx in range(CH):
                    self.ground(s, cx * CH + tx, cy * CH + ty, tx * TS, ty * TS)
            while len(self.chunks) >= self.MAKS_CHUNK:
                del self.chunks[next(iter(self.chunks))]       # dict terurut: kunci pertama = paling lama
        self.chunks[key] = s                                    # taruh di akhir = baru dipakai
        return s

    def siapkan_sekitar(self, cx, cy, maks=1):
        """Buat (paling banyak `maks`) chunk yang belum ada di sekitar kamera, sebelum pemain sampai.
        Dipanggil tiap frame: bebannya tersebar rata, tidak menumpuk saat masuk area baru."""
        cs = CH * TS
        gx0, gy0 = cx // cs, cy // cs
        gx1, gy1 = (cx + VW) // cs, (cy + VH) // cs
        dibuat = 0
        for r in (1, 2):                                        # cincin 1 dulu, lalu cincin 2
            for gy in range(gy0 - r, gy1 + r + 1):
                for gx in range(gx0 - r, gx1 + r + 1):
                    if (gx, gy) in self.chunks or gx < 0 or gy < 0 \
                            or gx * CH >= I.MW or gy * CH >= I.MH:
                        continue
                    self.chunk(gx, gy)
                    dibuat += 1
                    if dibuat >= maks:
                        return dibuat
        return dibuat

    def kind(self, x, y):
        if 0 <= x < I.MW and 0 <= y < I.MH:
            return self.isl.g[y][x]
        return I.WATER

    def ground(self, s, x, y, px, py):
        k = self.kind(x, y)
        rng = random.Random(x * 7919 + y * 104729)
        if k == I.WATER:
            self.water(s, x, y, px, py, rng)
        elif k in (I.LAND, I.PARK):
            self.grass(s, x, y, px, py, rng, park=(k == I.PARK))
        elif k == I.ROAD:
            self.road(s, x, y, px, py, rng)
        elif k == I.WALK:
            self.pave(s, x, y, px, py, rng)
        elif k == I.DIRT:
            self.dirt(s, px, py, rng)
        elif k == I.FIELD:
            self.field(s, px, py, rng)
        elif k == I.DOCK:
            self.dock(s, px, py, rng)
        elif k == I.ALLEY:
            pygame.draw.rect(s, (58, 52, 60), (px, py, TS, TS))
            for _ in range(5):
                pygame.draw.circle(s, (70, 64, 72), (px + rng.randint(3, TS - 3), py + rng.randint(3, TS - 3)), 3)

    def water(self, s, x, y, px, py, rng):
        pygame.draw.rect(s, WATER, (px, py, TS, TS))
        for _ in range(2):
            wx, wy = px + rng.randint(4, TS - 14), py + rng.randint(6, TS - 6)
            pygame.draw.arc(s, (120, 190, 230), (wx, wy, 10, 6), 0, math.pi, 2)
        # air dangkal & garis buih tipis di dekat daratan
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            if self.kind(x + dx, y + dy) != I.WATER:
                if dy:
                    band = pygame.Rect(px - 2, py + (0 if dy < 0 else TS - 12), TS + 4, 12)
                    wave = [(px + i * 4, band.centery + (2 if dy > 0 else -2) + int(math.sin((x * TS + i * 4) * 0.25) * 2))
                            for i in range(TS // 4 + 1)]
                else:
                    band = pygame.Rect(px + (0 if dx < 0 else TS - 12), py - 2, 12, TS + 4)
                    wave = [(band.centerx + (2 if dx > 0 else -2) + int(math.sin((y * TS + i * 4) * 0.25) * 2), py + i * 4)
                            for i in range(TS // 4 + 1)]
                pygame.draw.rect(s, (104, 180, 222), band, border_radius=6)
                pygame.draw.lines(s, (226, 244, 252), False, wave, 2)

    def grass(self, s, x, y, px, py, rng, park=False):
        base = GRASS[0] if not park else (96, 176, 90)
        pygame.draw.rect(s, base, (px, py, TS, TS))
        # bercak halus dari "noise" dunia (bersambung antar tile, tidak kotak-kotak)
        for k in range(4):
            wx, wy = x * TS + rng.randint(0, TS), y * TS + rng.randint(0, TS)
            v = math.sin(wx * 0.021) + math.cos(wy * 0.027) + math.sin((wx + wy) * 0.013)
            pygame.draw.circle(s, sh(base, int(v * 5)), (wx - x * TS + px, wy - y * TS + py), rng.randint(6, 11))
        for _ in range(5):
            gx, gy = px + rng.randint(2, TS - 3), py + rng.randint(4, TS - 2)
            pygame.draw.line(s, sh(base, -30), (gx, gy), (gx - 2, gy - 5), 2)
            pygame.draw.line(s, sh(base, -22), (gx + 2, gy), (gx + 4, gy - 4), 2)
        if rng.random() < 0.14:
            fx, fy = px + rng.randint(6, TS - 6), py + rng.randint(6, TS - 6)
            col = rng.choice([(250, 230, 110), (250, 150, 170), (255, 255, 255), (190, 140, 240)])
            for a in range(5):
                pygame.draw.circle(s, col, (fx + int(math.cos(a * 1.26) * 3), fy + int(math.sin(a * 1.26) * 3)), 2)
            pygame.draw.circle(s, (250, 200, 60), (fx, fy), 1)
        # pantai pasir melengkung
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            if self.kind(x + dx, y + dy) == I.WATER:
                cx, cy = px + TS // 2 + dx * TS // 2, py + TS // 2 + dy * TS // 2
                pygame.draw.circle(s, SAND, (cx, cy), TS // 2 - 2)
                pygame.draw.circle(s, sh(SAND, -18), (cx, cy), TS // 2 - 2, 2)

    def road(self, s, x, y, px, py, rng):
        pygame.draw.rect(s, ASPHALT, (px, py, TS, TS))
        for _ in range(10):
            s.set_at((px + rng.randrange(TS), py + rng.randrange(TS)), sh(ASPHALT, rng.choice((-10, 12))))
        n, so, w, e = (self.kind(x, y - 1) == I.ROAD, self.kind(x, y + 1) == I.ROAD,
                       self.kind(x - 1, y) == I.ROAD, self.kind(x + 1, y) == I.ROAD)
        curb = (200, 196, 186)
        if not n:
            pygame.draw.rect(s, curb, (px, py, TS, 4))
        if not so:
            pygame.draw.rect(s, sh(curb, -40), (px, py + TS - 4, TS, 4))
        if not w:
            pygame.draw.rect(s, curb, (px, py, 4, TS))
        if not e:
            pygame.draw.rect(s, curb, (px + TS - 4, py, 4, TS))
        # garis tengah
        if so and not n and x % 2 == 0:
            pygame.draw.rect(s, (240, 226, 130), (px + 8, py + TS - 2, 20, 4), border_radius=2)
        if e and not w and y % 2 == 0:
            pygame.draw.rect(s, (240, 226, 130), (px + TS - 2, py + 8, 4, 20), border_radius=2)

    def pave(self, s, x, y, px, py, rng):
        pygame.draw.rect(s, (130, 122, 114), (px, py, TS, TS))
        bh = 10
        for r in range(TS // bh):
            off = (10 if (y * 4 + r) % 2 else 0)
            for c in range(-1, TS // 20 + 1):
                bx = px + c * 20 + off
                col = PAVE[(x * 13 + y * 7 + r * 3 + c) % 4]
                rect = pygame.Rect(bx + 1, py + r * bh + 1, 18, bh - 2)
                rect = rect.clip(pygame.Rect(px, py, TS, TS))
                if rect.w > 0:
                    pygame.draw.rect(s, col, rect, border_radius=2)
                    pygame.draw.line(s, sh(col, 16), rect.topleft, (rect.right - 1, rect.top))

    def dirt(self, s, px, py, rng):
        pygame.draw.rect(s, DIRT, (px, py, TS, TS))
        for _ in range(6):
            pygame.draw.circle(s, sh(DIRT, rng.choice((-16, 14))), (px + rng.randint(2, TS - 2),
                                                                     py + rng.randint(2, TS - 2)), rng.randint(1, 3))

    def field(self, s, px, py, rng):
        pygame.draw.rect(s, (126, 110, 70), (px, py, TS, TS))
        for r in range(4):
            for c in range(5):
                bx, by = px + 4 + c * 8, py + 8 + r * 10
                pygame.draw.line(s, (90, 160, 70), (bx, by), (bx - 2, by - 8), 2)
                pygame.draw.line(s, (110, 176, 80), (bx, by), (bx + 2, by - 7), 2)
                pygame.draw.circle(s, (232, 206, 96), (bx - 2, by - 8), 2)

    def dock(self, s, px, py, rng):
        for r in range(4):
            col = (150, 104, 66) if r % 2 else (140, 96, 60)
            pygame.draw.rect(s, col, (px, py + r * 10, TS, 9))
            pygame.draw.line(s, sh(col, 20), (px, py + r * 10), (px + TS, py + r * 10))
            pygame.draw.line(s, (90, 60, 40), (px, py + r * 10 + 9), (px + TS, py + r * 10 + 9))

    # ------------------------------------------------------------ objek berdiri (diurutkan y)
    def collect_sprites(self):
        out = []
        for b in self.isl.buildings + self.isl.fillers:
            bx0, bx1 = b["x"] * TS - 20, (b["x"] + b["w"]) * TS + 20
            if b["type"] == "kavling":
                out.append(((b["y"] + b["h"]) * TS, "kavling", b, bx0, bx1))
                continue
            if b["type"] == "tambang":
                out.append(((b["y"] + 3) * TS, "tambang", b, bx0, bx1))
                continue
            if b["type"] == "stasiun":
                out.append(((b["y"] + b["h"]) * TS + 1, "stasiun_kereta", b, bx0, bx1))
            if b["type"] == "sawit":
                continue
            if b["type"] in ("sawah", "taman", "pelabuhan", "kapal", "nelayan"):
                if b["type"] == "taman":
                    out.append(((b["y"] + 3) * TS, "fountain", b, bx0, bx1))
                if b["type"] == "pelabuhan":
                    out.append(((b["y"] + b["h"] + 2) * TS, "boat", b, bx0, bx1 + 120))
                if b["type"] == "kapal":
                    out.append(((b["y"] + b["h"] + 3) * TS, "ferry", b, bx0, bx1 + 160))
                if b["type"] == "nelayan":
                    out.append(((b["y"] + b["h"] + 2) * TS, "fishboats", b, bx0, bx1 + 60))
                continue
            out.append(((b["y"] + b["h"]) * TS, "building", b, bx0, bx1))
        for kind, x, y in self.isl.deco:
            if kind == "tree":
                out.append(((y + 2) * TS - 6, "tree", (x, y), x * TS - 30, (x + 1) * TS + 30))
            elif kind == "palm":
                out.append(((y + 2) * TS - 6, "palm", (x, y), x * TS - 40, (x + 1) * TS + 40))
            else:
                out.append(((y + 1) * TS - 4, kind, (x, y), x * TS, (x + 1) * TS))
        for lx, ly in self.isl.lamps:
            out.append(((ly + 1) * TS - 6, "lamp", (lx, ly), lx * TS, (lx + 1) * TS))
        for cx, cy, _ in self.isl.cars_parked:
            out.append(((cy + 1) * TS, "car", (cx, cy), cx * TS, (cx + 2) * TS))
        return out

    def building_img(self, b):
        key = id(b)
        got = self.bsurf.get(key)
        if got is None:
            got = draw_building(b)
            self.bsurf[key] = got
        return got

    def draw_sprite(self, view, kind, obj, cx, cy, t):
        if kind == "building":
            img, ox, oy, _ = self.building_img(obj)
            view.blit(img, (obj["x"] * TS - ox - cx, obj["y"] * TS - oy - cy))
        elif kind == "kavling":
            b = obj
            fl = STATE.get("flags", {})
            if fl.get("rumah_jadi") or fl.get("rumah_bangun"):
                house = dict(b)
                house["type"] = "rumah"
                house["roof"] = "merah"
                key = ("rumahku", id(b))
                if key not in self.bsurf:
                    self.bsurf[key] = draw_building(house)
                img, ox, oy, _ = self.bsurf[key]
                x0, y0 = b["x"] * TS - ox - cx, b["y"] * TS - oy - cy
                k = 5 if fl.get("rumah_jadi") else min(5, fl.get("rumah_tahap", 0))
                if k >= 5:
                    view.blit(img, (x0, y0))
                else:                                   # sedang dibangun: naik dari bawah + perancah bambu
                    isi = img.get_bounding_rect()       # bagian bergambar (tanpa ruang transparan)
                    w, bawah = img.get_width(), isi.bottom
                    tinggi = int(isi.height * (0.05, 0.12, 0.3, 0.62, 1.0)[k])   # fondasi, dinding, atap, cat
                    view.blit(img, (x0, y0 + bawah - tinggi), (0, bawah - tinggi, w, tinggi))
                    bambu = (176, 140, 80)
                    xa, xb = x0 + isi.left, x0 + isi.right
                    for bx in range(xa + 6, xb - 4, max(24, isi.width // 5)):
                        pygame.draw.line(view, bambu, (bx, y0 + bawah), (bx, y0 + bawah - tinggi - 18), 3)
                    for by in range(y0 + bawah - 14, y0 + bawah - tinggi - 18, -26):
                        pygame.draw.line(view, bambu, (xa + 4, by), (xb - 4, by), 2)
                    for i in range(6):                  # tumpukan bata
                        pygame.draw.rect(view, (178, 70, 50), (xa - 30 + (i % 3) * 9, y0 + bawah - 8 - (i // 3) * 6, 8, 5))
            else:
                sx, sy = (b["x"] + b["w"] / 2) * TS - cx, (b["y"] + 2) * TS - cy
                pygame.draw.rect(view, (120, 84, 54), (sx - 3, sy, 6, 46))
                pygame.draw.rect(view, OUT, (sx - 44, sy - 26, 88, 34), border_radius=6)
                pygame.draw.rect(view, (250, 244, 220), (sx - 42, sy - 24, 84, 30), border_radius=5)
                pygame.draw.line(view, (200, 60, 60), (sx - 32, sy - 14), (sx + 32, sy - 14), 3)
                pygame.draw.line(view, (120, 120, 120), (sx - 32, sy - 4), (sx + 24, sy - 4), 2)
        elif kind == "tree":
            x, y = obj
            view.blit(tree_img((x * 31 + y) % 3), (x * TS + TS // 2 - 34 - cx, (y + 2) * TS - 96 - cy))
        elif kind == "palm":
            x, y = obj
            view.blit(palm_img((x + y) % 2), (x * TS + TS // 2 - 40 - cx, (y + 2) * TS - 110 - cy))
        elif kind == "tambang":
            draw_tambang(view, obj, cx, cy, t)
        elif kind == "stasiun_kereta":
            draw_station_train(view, obj, cx, cy, t)
        elif kind == "lamp":
            x, y = obj
            view.blit(lamp_img(), (x * TS + TS // 2 - 10 - cx, (y + 1) * TS - 86 - cy))
        elif kind == "car":
            x, y = obj
            view.blit(car_img((x + y) % 4), (x * TS - cx, y * TS - 14 - cy))
        elif kind in ("bench", "trash", "flower", "hydrant", "crate"):
            x, y = obj
            view.blit(prop_img(kind), (x * TS - cx, y * TS - 8 - cy))
        elif kind == "fountain":
            b = obj
            fx, fy = (b["x"] + b["w"] / 2) * TS - cx, (b["y"] + 2.4) * TS - cy
            pygame.draw.ellipse(view, OUT, (fx - 46, fy - 22, 92, 44))
            pygame.draw.ellipse(view, (196, 196, 206), (fx - 44, fy - 21, 88, 40))
            pygame.draw.ellipse(view, (90, 170, 226), (fx - 36, fy - 16, 72, 28))
            for k in range(5):
                a = t / 8 + k * 1.25
                pygame.draw.circle(view, (210, 240, 255), (int(fx + math.cos(a) * 10), int(fy - 18 + math.sin(a) * 4)), 3)
            pygame.draw.rect(view, (180, 180, 192), (fx - 5, fy - 30, 10, 20), border_radius=4)
        elif kind == "ferry":
            b = obj
            bx, by = b["x"] * TS - cx - 10, (b["y"] + b["h"] + 1) * TS - cy
            bob = int(math.sin(t / 20) * 2)
            by += bob
            pygame.draw.ellipse(view, (40, 100, 160), (bx - 6, by + 52, 360, 24))
            hull = [(bx, by + 14), (bx + 340, by + 14), (bx + 316, by + 64), (bx + 22, by + 64)]
            pygame.draw.polygon(view, OUT, [(x - 2, y + 2) for x, y in hull])
            pygame.draw.polygon(view, (244, 244, 240), hull)
            pygame.draw.rect(view, (40, 110, 190), (bx + 10, by + 44, 316, 8))
            pygame.draw.rect(view, (210, 60, 60), (bx + 14, by + 54, 300, 5))
            pygame.draw.rect(view, OUT, (bx + 58, by - 40, 214, 58), border_radius=10)
            pygame.draw.rect(view, (236, 236, 232), (bx + 60, by - 38, 210, 54), border_radius=9)
            for k in range(9):
                pygame.draw.rect(view, (90, 160, 220), (bx + 70 + k * 22, by - 28, 14, 12), border_radius=4)
                pygame.draw.rect(view, (90, 160, 220), (bx + 70 + k * 22, by - 6, 14, 12), border_radius=4)
            pygame.draw.rect(view, OUT, (bx + 222, by - 74, 28, 38), border_radius=4)
            pygame.draw.rect(view, (220, 70, 60), (bx + 224, by - 72, 24, 34), border_radius=3)
            pygame.draw.rect(view, (250, 250, 250), (bx + 224, by - 62, 24, 8))
        elif kind == "fishboats":
            b = obj
            for k in range(3):
                bx, by = b["x"] * TS - cx + k * 120, (b["y"] + b["h"] + 1) * TS - cy + (k % 2) * 30
                by += int(math.sin(t / 15 + k) * 2)
                col = [(70, 150, 220), (220, 160, 60), (90, 180, 110)][k]
                pygame.draw.polygon(view, OUT, [(bx - 2, by + 8), (bx + 92, by + 8), (bx + 78, by + 32), (bx + 12, by + 32)])
                pygame.draw.polygon(view, col, [(bx, by + 10), (bx + 90, by + 10), (bx + 76, by + 30), (bx + 14, by + 30)])
                pygame.draw.rect(view, (240, 240, 236), (bx + 2, by + 10, 86, 4))
                pygame.draw.line(view, (120, 84, 54), (bx + 44, by + 10), (bx + 44, by - 30), 3)
                pygame.draw.polygon(view, (246, 240, 220), [(bx + 46, by - 28), (bx + 76, by + 4), (bx + 46, by + 4)])
        elif kind == "boat":
            b = obj
            bx, by = (b["x"] + 1) * TS - cx, (b["y"] + b["h"] + 1) * TS - cy
            pygame.draw.ellipse(view, OUT, (bx - 2, by + 18, 244, 44))
            pygame.draw.polygon(view, (196, 60, 60), [(bx, by + 20), (bx + 240, by + 20), (bx + 220, by + 56),
                                                      (bx + 20, by + 56)])
            pygame.draw.rect(view, (240, 240, 236), (bx + 140, by - 16, 70, 38), border_radius=8)
            for k in range(4):
                pygame.draw.rect(view, (100, 160, 210), (bx + 148 + k * 15, by - 8, 10, 10), border_radius=3)
            for k, col in enumerate([(226, 130, 50), (70, 130, 210), (90, 180, 100)]):
                pygame.draw.rect(view, col, (bx + 20 + k * 38, by - 6, 34, 26), border_radius=4)
                pygame.draw.rect(view, OUT, (bx + 20 + k * 38, by - 6, 34, 26), 2, border_radius=4)


# ====================================================================== gambar-gambar
_cache = {}


def _outline(s):
    m = pygame.mask.from_surface(s, 1)
    ms = m.to_surface(setcolor=(*OUT, 255), unsetcolor=(0, 0, 0, 0))
    o = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        o.blit(ms, (dx, dy))
    o.blit(s, (0, 0))
    return o


def tree_img(v):
    key = ("tree", v)
    if key in _cache:
        return _cache[key]
    s = pygame.Surface((68, 100), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (0, 0, 0, 60), (12, 88, 44, 12))
    pygame.draw.rect(s, (120, 84, 54), (28, 56, 12, 38), border_radius=5)
    pygame.draw.rect(s, (150, 108, 70), (30, 58, 4, 34), border_radius=2)
    greens = [((60, 130, 70), (84, 160, 84), (126, 196, 106)), ((52, 120, 80), (74, 150, 96), (118, 190, 120)),
              ((70, 136, 60), (98, 168, 74), (150, 206, 98))][v]
    blobs = [(34, 40, 26), (18, 46, 16), (50, 46, 16), (26, 24, 18), (44, 26, 16)]
    for x, y, r in blobs:
        pygame.draw.circle(s, greens[0], (x, y), r)
    for x, y, r in blobs:
        pygame.draw.circle(s, greens[1], (x - 2, y - 3), r - 4)
    for x, y, r in blobs[3:]:
        pygame.draw.circle(s, greens[2], (x - 4, y - 6), r - 9)
    _cache[key] = s = _outline(s)
    return s


def lamp_img():
    if "lamp" in _cache:
        return _cache["lamp"]
    s = pygame.Surface((20, 92), pygame.SRCALPHA)
    pygame.draw.rect(s, (46, 110, 80), (8, 14, 5, 74), border_radius=2)
    pygame.draw.rect(s, (70, 150, 110), (9, 16, 2, 70))
    pygame.draw.rect(s, (46, 110, 80), (4, 84, 13, 6), border_radius=3)
    pygame.draw.ellipse(s, (46, 110, 80), (2, 4, 17, 12))
    pygame.draw.ellipse(s, (255, 236, 170), (5, 10, 11, 6))
    _cache["lamp"] = s = _outline(s)
    return s


def car_img(v, col=None, velg=False, stiker=False):
    key = ("car", v, col, velg, stiker)
    if key in _cache:
        return _cache[key]
    col = col or [(206, 64, 64), (64, 120, 206), (236, 236, 236), (240, 196, 60)][v]
    s = pygame.Surface((80, 56), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (0, 0, 0, 70), (4, 40, 74, 14))
    pygame.draw.rect(s, sh(col, -50), (4, 22, 72, 22), border_radius=10)
    pygame.draw.rect(s, col, (4, 16, 72, 24), border_radius=10)
    pygame.draw.rect(s, sh(col, 30), (8, 18, 64, 4), border_radius=3)
    pygame.draw.rect(s, sh(col, -20), (16, 4, 46, 20), border_radius=9)
    pygame.draw.rect(s, (170, 214, 240), (20, 7, 18, 12), border_radius=5)
    pygame.draw.rect(s, (170, 214, 240), (42, 7, 16, 12), border_radius=5)
    if stiker:
        pygame.draw.rect(s, (250, 250, 250), (6, 30, 68, 3))
        pygame.draw.rect(s, (30, 30, 34), (6, 34, 68, 2))
    for wx in (16, 62):
        pygame.draw.circle(s, (36, 36, 40), (wx, 44), 8)
        pygame.draw.circle(s, (236, 190, 60) if velg else (150, 150, 158), (wx, 44), 5 if velg else 3)
    pygame.draw.rect(s, (255, 240, 170), (70, 26, 6, 5), border_radius=2)
    _cache[key] = s = _outline(s)
    return s


def prop_img(kind):
    key = ("prop", kind)
    if key in _cache:
        return _cache[key]
    s = pygame.Surface((TS, TS + 8), pygame.SRCALPHA)
    if kind == "bench":
        pygame.draw.rect(s, (150, 100, 60), (4, 14, 32, 6), border_radius=3)
        pygame.draw.rect(s, (170, 118, 74), (4, 22, 32, 6), border_radius=3)
        pygame.draw.rect(s, (60, 60, 66), (7, 28, 3, 12))
        pygame.draw.rect(s, (60, 60, 66), (30, 28, 3, 12))
    elif kind == "trash":
        pygame.draw.rect(s, (70, 130, 90), (11, 14, 18, 28), border_radius=5)
        pygame.draw.rect(s, (90, 160, 110), (9, 10, 22, 7), border_radius=3)
    elif kind == "flower":
        pygame.draw.rect(s, (160, 100, 64), (6, 26, 28, 14), border_radius=4)
        for k in range(5):
            fx = 10 + k * 5
            pygame.draw.circle(s, (70, 150, 80), (fx, 24), 5)
            pygame.draw.circle(s, [(250, 120, 140), (250, 230, 110), (255, 255, 255)][k % 3], (fx, 20), 3)
    elif kind == "hydrant":
        pygame.draw.rect(s, (210, 60, 60), (14, 16, 12, 24), border_radius=5)
        pygame.draw.rect(s, (230, 90, 90), (10, 24, 20, 6), border_radius=3)
        pygame.draw.circle(s, (210, 60, 60), (20, 15), 6)
    elif kind == "crate":
        pygame.draw.rect(s, (190, 140, 84), (4, 10, 32, 30), border_radius=4)
        pygame.draw.line(s, (140, 100, 60), (4, 25), (36, 25), 3)
        pygame.draw.line(s, (140, 100, 60), (20, 10), (20, 40), 3)
    _cache[key] = s = _outline(s)
    return s


STATE = {}
WALL = {"teman": (226, 204, 160), "bengkel": (190, 196, 204), "klinik": (246, 248, 250), "pasar": (236, 220, 180), "kedai": (252, 232, 226), "rumah": (236, 214, 170), "warung": (240, 228, 196), "balai": (240, 236, 222), "kos": (226, 196, 158),
        "terminal": (196, 214, 230), "stasiun": (220, 150, 120), "masjid": (244, 244, 236),
        "ronda": (200, 160, 110), "ojol": (210, 230, 216), "kursus": (200, 220, 240), "karir": (176, 196, 220),
        "kantorpos": (250, 180, 110), "mall": (226, 226, 236), "warga": (230, 210, 180), "gang": (150, 120, 110)}
ROOFC = {"merah": (196, 82, 64), "oranye": (220, 132, 64), "abu": (130, 136, 150), "krem": (190, 170, 130)}
FACADE = {"klinik": 2.4, "karir": 3.0, "mall": 2.6, "kos": 2.4, "stasiun": 2.4, "masjid": 2.2, "terminal": 2.0}


def draw_building(b):
    """Gedung 3/4: atap membulat di atas, dinding depan berjendela & pintu. Kembalikan (img, ox, oy, lit)."""
    t = b["type"]
    w, h = b["w"] * TS, b["h"] * TS
    fh = int(FACADE.get(t, 1.8) * TS)
    over = 14
    top_extra = 40 if t in ("masjid", "balai") else 8
    s = pygame.Surface((w + over * 2, h + top_extra + 10), pygame.SRCALPHA)
    ox, oy = over, top_extra
    wall = WALL.get(t, (230, 210, 180))
    style = (b.get("b") or {}).get("style") if t == "kantor" else None
    if style:
        wall = {"kafe": (120, 84, 60), "bank": (226, 232, 240), "gudang": (176, 160, 140), "hotel": (240, 226, 200),
                "pabrik": (170, 176, 186), "kantor": (206, 220, 236)}.get(style, wall)
    roof = ROOFC[b.get("roof") or I.ROOF_OF.get(t, "merah")]
    if t == "gang":
        pygame.draw.rect(s, (150, 112, 100), (ox, oy, 26, h), border_radius=6)
        pygame.draw.rect(s, (140, 120, 110), (ox + w - 26, oy + 10, 26, h - 10), border_radius=6)
        pygame.draw.rect(s, (36, 30, 38), (ox + 26, oy + 20, w - 52, h - 20))
        pygame.draw.rect(s, (220, 60, 140), (ox + 4, oy + 50, 16, 5), border_radius=2)
        pygame.draw.rect(s, (60, 190, 230), (ox + 6, oy + 60, 12, 5), border_radius=2)
        return _outline(s), ox, oy, []
    # bayangan bangunan
    pygame.draw.rect(s, (0, 0, 0, 50), (ox + 8, oy + h - 6, w, 14), border_radius=8)
    # dinding depan
    fy = oy + h - fh
    pygame.draw.rect(s, wall, (ox, fy, w, fh), border_radius=8)
    pygame.draw.rect(s, sh(wall, -26), (ox, oy + h - 10, w, 10), border_bottom_left_radius=8,
                     border_bottom_right_radius=8)
    for k in range(ox + 12, ox + w - 8, 18):
        pygame.draw.line(s, sh(wall, -10), (k, fy + 6), (k, oy + h - 12))
    lit = []
    # jendela
    door_x = (b["door"][0] - b["x"]) * TS + TS // 2 + ox
    floors = max(1, int(fh // 46))
    for f in range(floors):
        wy = fy + 14 + f * 46
        for wx in range(ox + 10, ox + w - 28, 34):
            if abs(wx + 12 - door_x) < 30 and f == floors - 1:
                continue
            r = pygame.Rect(wx, wy, 24, 24 if t != "masjid" else 30)
            pygame.draw.rect(s, OUT, r.inflate(4, 4), border_radius=7 if t != "masjid" else 12)
            pygame.draw.rect(s, (150, 200, 230), r, border_radius=6 if t != "masjid" else 11)
            pygame.draw.rect(s, (220, 240, 255), (r.x + 3, r.y + 3, 6, 6), border_radius=2)
            if t not in ("mall", "karir"):
                pygame.draw.rect(s, (200, 90, 90) if (wx // 34) % 2 else (90, 130, 210), (r.x, r.y, 5, r.h),
                                 border_radius=3)
            lit.append(r.copy())
    # pintu
    dr = pygame.Rect(door_x - 16, oy + h - 46, 32, 40)
    pygame.draw.rect(s, OUT, dr.inflate(4, 4), border_top_left_radius=14, border_top_right_radius=14)
    pygame.draw.rect(s, (150, 96, 60) if t not in ("mall", "karir") else (150, 200, 230), dr,
                     border_top_left_radius=12, border_top_right_radius=12)
    pygame.draw.circle(s, (236, 206, 90), (dr.right - 7, dr.centery + 4), 2)
    # tenda/kanopi toko (bergelombang)
    if t in ("warung", "kursus", "ojol", "kantorpos", "mall", "pasar", "kedai", "bengkel") or style == "kafe":
        t_aw = "kafe" if style == "kafe" else t
        aw = {"kafe": ((40, 120, 80), (250, 240, 220)),"bengkel": ((60, 64, 76), (250, 200, 50)),"pasar": ((240, 170, 40), (255, 250, 235)), "kedai": ((236, 120, 160), (255, 240, 246)),
              "warung": ((220, 60, 60), (250, 250, 246)), "ojol": ((40, 170, 90), (230, 250, 236)),
              "kursus": ((60, 120, 210), (240, 246, 255)), "kantorpos": ((240, 140, 40), (255, 240, 210)),
              "mall": ((200, 60, 120), (255, 230, 240))}[t_aw]
        ay = fy - 4
        for i, x in enumerate(range(ox - 4, ox + w + 4, 20)):
            pygame.draw.rect(s, aw[i % 2], (x, ay, 20, 16))
            pygame.draw.circle(s, aw[i % 2], (x + 10, ay + 16), 10)
        pygame.draw.line(s, OUT, (ox - 4, ay), (ox + w + 4, ay), 2)
    # atap (membulat)
    rh = h - fh
    if rh > 6:
        rr = pygame.Rect(ox - 8, oy - 4, w + 16, rh + 10)
        pygame.draw.rect(s, sh(roof, -40), rr.move(0, 6), border_radius=18)
        pygame.draw.rect(s, roof, rr, border_radius=18)
        for k, yy in enumerate(range(rr.y + 10, rr.bottom - 6, 10)):
            pygame.draw.line(s, sh(roof, -20), (rr.x + 10, yy), (rr.right - 10, yy), 2)
            for xx in range(rr.x + 14 + (k % 2) * 9, rr.right - 12, 18):
                pygame.draw.line(s, sh(roof, -14), (xx, yy - 9), (xx, yy - 1))
        pygame.draw.rect(s, sh(roof, 34), (rr.x + 10, rr.y + 4, rr.w - 20, 4), border_radius=2)
    if t == "masjid":
        cx = ox + w // 2
        pygame.draw.circle(s, (60, 160, 100), (cx, oy + 18), 30)
        pygame.draw.circle(s, (110, 200, 140), (cx - 9, oy + 8), 9)
        pygame.draw.rect(s, (230, 196, 80), (cx - 2, oy - 26, 4, 16))
        pygame.draw.circle(s, (230, 196, 80), (cx, oy - 28), 5)
    if t == "balai":
        pygame.draw.rect(s, (210, 210, 210), (ox + w - 10, oy - 36, 4, 60))
        pygame.draw.rect(s, (220, 40, 40), (ox + w - 6, oy - 34, 22, 8))
        pygame.draw.rect(s, (250, 250, 250), (ox + w - 6, oy - 26, 22, 8))
    if t == "bengkel":            # tumpukan ban & papan nama
        for k in range(3):
            pygame.draw.ellipse(s, OUT, (ox + w - 40, oy + h - 18 - k * 11, 30, 14))
            pygame.draw.ellipse(s, (40, 40, 46), (ox + w - 38, oy + h - 17 - k * 11, 26, 11))
            pygame.draw.ellipse(s, (110, 110, 118), (ox + w - 30, oy + h - 14 - k * 11, 10, 5))
        pygame.draw.rect(s, OUT, (ox + 6, oy + h - 40, 34, 32), border_radius=4)
        pygame.draw.rect(s, (250, 200, 50), (ox + 8, oy + h - 38, 30, 28), border_radius=3)
        pygame.draw.circle(s, (60, 64, 76), (ox + 23, oy + h - 24), 9, 4)
    if style:                     # papan nama perusahaan
        import pygame.font as _pf
        if not _pf.get_init():
            _pf.init()
        nm = ((b.get("b") or {}).get("name") or "")
        short = {"kafe": "KOPI SENJA", "bank": "BANK", "hotel": "HOTEL", "gudang": "GUDANG", "pabrik": "PT",
                 "kantor": "KANTOR"}.get(style, "")
        sign = pygame.Rect(ox + w // 2 - 70, oy + h - FACADE.get(t, 1.8) * TS - 4, 140, 26)
        pygame.draw.rect(s, OUT, sign.inflate(4, 4), border_radius=8)
        pygame.draw.rect(s, {"kafe": (40, 120, 80), "bank": (30, 80, 160), "hotel": (170, 120, 40),
                             "gudang": (200, 120, 40), "pabrik": (90, 96, 110), "kantor": (60, 110, 170)}[style], sign,
                         border_radius=6)
        f = _pf.Font(None, 22)
        img = f.render(short, True, (255, 255, 255))
        s.blit(img, img.get_rect(center=sign.center))
        if style == "kafe":       # cangkir di papan
            pygame.draw.rect(s, (250, 240, 220), (sign.right - 20, sign.y + 7, 10, 12), border_radius=2)
        if style == "bank":
            for k in range(4):
                pygame.draw.rect(s, (236, 240, 246), (ox + 16 + k * 22, oy + h - 66, 10, 54))
        if style in ("gudang", "pabrik"):
            pygame.draw.rect(s, OUT, (ox + w - 70, oy + h - 54, 56, 48), border_radius=4)
            pygame.draw.rect(s, (150, 150, 158), (ox + w - 68, oy + h - 52, 52, 44), border_radius=3)
            for k in range(5):
                pygame.draw.line(s, (120, 120, 128), (ox + w - 66, oy + h - 46 + k * 8), (ox + w - 18, oy + h - 46 + k * 8), 2)
    if t == "klinik":             # palang merah
        cx_ = ox + w // 2
        pygame.draw.circle(s, OUT, (cx_, oy + 18), 17)
        pygame.draw.circle(s, (250, 250, 250), (cx_, oy + 18), 15)
        pygame.draw.rect(s, (220, 50, 50), (cx_ - 4, oy + 8, 8, 20))
        pygame.draw.rect(s, (220, 50, 50), (cx_ - 10, oy + 14, 20, 8))
    if t == "terminal":
        pygame.draw.rect(s, (230, 130, 50), (ox + 10, oy + h - 40, 90, 34), border_radius=10)
        for k in range(4):
            pygame.draw.rect(s, (170, 210, 240), (ox + 18 + k * 20, oy + h - 34, 14, 12), border_radius=3)
    return _outline(s), ox, oy, lit



def palm_img(v):
    """Pohon sawit: batang bersisik, pelepah menjuntai, tandan buah oranye."""
    key = ("palm", v)
    if key in _cache:
        return _cache[key]
    s = pygame.Surface((80, 116), pygame.SRCALPHA)
    pygame.draw.rect(s, OUT, (34, 44, 14, 70), border_radius=5)
    pygame.draw.rect(s, (120, 90, 60), (36, 46, 10, 66), border_radius=4)
    for yy in range(50, 108, 8):
        pygame.draw.line(s, (90, 66, 44), (37, yy), (45, yy + 4), 2)
    import math as _m
    for k in range(9):
        a = _m.radians(-180 + k * 22.5 + v * 8)
        ex, ey = 41 + _m.cos(a) * 38, 40 + _m.sin(a) * 22 + 14
        pygame.draw.line(s, OUT, (41, 40), (ex, ey), 9)
    for k in range(9):
        a = _m.radians(-180 + k * 22.5 + v * 8)
        ex, ey = 41 + _m.cos(a) * 36, 40 + _m.sin(a) * 21 + 14
        pygame.draw.line(s, (40, 130, 60) if k % 2 else (60, 160, 70), (41, 40), (ex, ey), 6)
    for k in range(3):
        pygame.draw.circle(s, OUT, (35 + k * 6, 50), 6)
        pygame.draw.circle(s, (220, 100, 40), (35 + k * 6, 50), 5)
    _cache[key] = s
    return s


def draw_tambang(view, b, cx, cy, t):
    """Tambang: tumpukan batu bara + ekskavator yang mengayun + truk."""
    x0, y0 = b["x"] * TS - cx, b["y"] * TS - cy
    # lubang galian bertingkat
    for k in range(3):
        r = pygame.Rect(x0 + 150 + k * 18, y0 + 20 + k * 14, 200 - k * 36, 110 - k * 28)
        pygame.draw.ellipse(view, (120 - k * 22, 92 - k * 18, 64 - k * 12), r)
    # tumpukan batu bara
    for k, (px, py) in enumerate(((x0 + 70, y0 + 150), (x0 + 110, y0 + 162))):
        pygame.draw.polygon(view, OUT, [(px - 40, py + 2), (px, py - 34), (px + 40, py + 2)])
        pygame.draw.polygon(view, (40, 40, 46), [(px - 36, py), (px, py - 30), (px + 36, py)])
        pygame.draw.polygon(view, (70, 70, 80), [(px - 8, py - 22), (px, py - 30), (px + 10, py - 18)])
    # ekskavator
    ex, ey = x0 + 60, y0 + 92
    pygame.draw.rect(view, OUT, (ex - 4, ey + 26, 88, 22), border_radius=10)
    pygame.draw.rect(view, (60, 60, 66), (ex - 2, ey + 28, 84, 18), border_radius=9)
    for k in range(5):
        pygame.draw.circle(view, (110, 110, 118), (ex + 8 + k * 17, ey + 37), 5)
    pygame.draw.rect(view, OUT, (ex + 4, ey - 4, 66, 34), border_radius=6)
    pygame.draw.rect(view, (246, 190, 40), (ex + 6, ey - 2, 62, 30), border_radius=5)
    pygame.draw.rect(view, (150, 210, 240), (ex + 10, ey + 2, 20, 14), border_radius=3)
    sw = math.sin(t / 30)
    jx, jy = ex + 66, ey + 4
    kx, ky = jx + 40, jy - 34 + sw * 10
    bx_, by_ = kx + 26, ky + 40 + sw * 16
    for (a1, a2) in (((jx, jy), (kx, ky)), ((kx, ky), (bx_, by_))):
        pygame.draw.line(view, OUT, a1, a2, 12)
        pygame.draw.line(view, (246, 190, 40), a1, a2, 8)
    pygame.draw.polygon(view, OUT, [(bx_ - 12, by_ - 4), (bx_ + 14, by_ - 4), (bx_ + 8, by_ + 16), (bx_ - 8, by_ + 14)])
    pygame.draw.polygon(view, (90, 90, 96), [(bx_ - 10, by_ - 2), (bx_ + 12, by_ - 2), (bx_ + 6, by_ + 13),
                                             (bx_ - 6, by_ + 12)])
    # truk tambang
    tx = x0 + 270 + int(math.sin(t / 90) * 40)
    ty = y0 + 140
    pygame.draw.rect(view, OUT, (tx - 2, ty - 2, 90, 34), border_radius=6)
    pygame.draw.rect(view, (230, 80, 50), (tx, ty, 60, 30), border_radius=5)
    pygame.draw.rect(view, (40, 40, 46), (tx + 4, ty - 6, 52, 10), border_radius=3)
    pygame.draw.rect(view, (240, 240, 236), (tx + 60, ty + 4, 26, 26), border_radius=5)
    pygame.draw.rect(view, (150, 210, 240), (tx + 66, ty + 8, 14, 10), border_radius=2)
    for wx in (tx + 14, tx + 72):
        pygame.draw.circle(view, OUT, (wx, ty + 32), 10)
        pygame.draw.circle(view, (60, 60, 66), (wx, ty + 32), 7)



def draw_station_train(view, b, cx, cy, t):
    """Peron terbuka di sisi kiri stasiun: kereta datang, berhenti, lalu berangkat (siklus 900 frame)."""
    x0 = b["x"] * TS - cx + 8
    w = int(b["w"] * TS * 0.48)
    y1 = (b["y"] + b["h"]) * TS - cy - 6
    r = pygame.Rect(x0, y1 - 70, w, 64)
    pygame.draw.rect(view, OUT, r.inflate(6, 6), border_radius=12)
    pygame.draw.rect(view, (60, 64, 74), r, border_radius=10)                     # lorong peron gelap
    pygame.draw.rect(view, (150, 140, 120), (r.x, r.bottom - 12, r.w, 12))
    pygame.draw.line(view, (190, 190, 196), (r.x, r.bottom - 8), (r.right, r.bottom - 8), 2)
    ph = t % 900
    if ph < 120:
        pos = 1 - (ph / 120)          # datang dari kanan
        off = int((pos ** 2) * (w + 200))
    elif ph < 420:
        off = 0
    elif ph < 540:
        k = (ph - 420) / 120
        off = -int((k ** 2) * (w + 300))
    else:
        return
    clip = view.get_clip()
    view.set_clip(r)
    for car in range(-1, 4):
        cxx = r.x + 10 + off + car * 92
        pygame.draw.rect(view, OUT, (cxx - 2, r.y + 8, 92, 46), border_radius=8)
        pygame.draw.rect(view, (238, 240, 244), (cxx, r.y + 10, 88, 42), border_radius=7)
        pygame.draw.rect(view, (220, 60, 50), (cxx, r.y + 38, 88, 5))
        for j in range(3):
            pygame.draw.rect(view, (130, 180, 220), (cxx + 8 + j * 26, r.y + 16, 18, 14), border_radius=3)
    view.set_clip(clip)


# ------------------------------------------------------------------ kendaraan pribadi pemain
def ride_img(kind, d, gaya=None):
    """Motor/mobil milik pemain dilihat dari samping (kiri/kanan) atau depan/belakang (atas/bawah).
    gaya = (warna, velg, stiker) hasil modif di bengkel (modif.gaya)."""
    side = d in ("kiri", "kanan")
    key = ("ride", kind, d, gaya)
    warna, velg, stiker = gaya or (None, False, False)
    if key in _cache:
        return _cache[key]
    if kind == "mobil":
        if side:
            s = car_img(0, warna, velg, stiker).copy()
            if d == "kiri":
                s = pygame.transform.flip(s, True, False)
        else:
            s = pygame.Surface((60, 56), pygame.SRCALPHA)
            col = warna or (206, 64, 64)
            pygame.draw.ellipse(s, (0, 0, 0, 70), (4, 44, 52, 10))
            pygame.draw.rect(s, sh(col, -40), (6, 26, 48, 22), border_radius=8)
            pygame.draw.rect(s, col, (6, 20, 48, 22), border_radius=8)
            pygame.draw.rect(s, sh(col, -20), (12, 4, 36, 20), border_radius=8)
            pygame.draw.rect(s, (170, 214, 240), (15, 8, 30, 12), border_radius=4)
            if d == "bawah":
                for lx in (12, 42):
                    pygame.draw.rect(s, (255, 240, 170), (lx, 30, 6, 5), border_radius=2)
                pygame.draw.rect(s, (60, 60, 66), (22, 32, 16, 6), border_radius=2)
            else:
                for lx in (12, 42):
                    pygame.draw.rect(s, (240, 70, 60), (lx, 30, 6, 4), border_radius=2)
                pygame.draw.rect(s, (250, 250, 250), (22, 34, 16, 5), border_radius=1)
            for wx in (8, 46):
                pygame.draw.rect(s, (36, 36, 40), (wx, 42, 7, 10), border_radius=3)
            s = _outline(s)
    else:
        col = warna or (60, 110, 200)
        if side:
            s = pygame.Surface((64, 44), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (0, 0, 0, 70), (6, 36, 54, 8))
            for wx in (14, 50):
                pygame.draw.circle(s, (34, 34, 38), (wx, 32), 9)
                pygame.draw.circle(s, (236, 190, 60) if velg else (160, 160, 168), (wx, 32), 6 if velg else 4)
            pygame.draw.polygon(s, col, [(12, 26), (26, 16), (46, 16), (56, 24), (52, 30), (18, 30)])
            if stiker:
                pygame.draw.line(s, (250, 250, 250), (18, 26), (52, 22), 2)
            pygame.draw.polygon(s, sh(col, 40), [(26, 16), (46, 16), (44, 20), (28, 20)])
            pygame.draw.rect(s, (30, 30, 34), (22, 12, 22, 5), border_radius=2)            # jok
            pygame.draw.line(s, (90, 90, 96), (50, 18), (54, 6), 3)                          # setang
            pygame.draw.line(s, (30, 30, 34), (50, 6), (58, 6), 3)
            pygame.draw.rect(s, (255, 240, 170), (56, 18, 5, 4), border_radius=1)
            pygame.draw.line(s, (150, 150, 158), (8, 30), (24, 30), 2)                       # knalpot
            if d == "kiri":
                s = pygame.transform.flip(s, True, False)
        else:
            s = pygame.Surface((30, 46), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (0, 0, 0, 70), (4, 38, 22, 8))
            pygame.draw.rect(s, (34, 34, 38), (11, 26, 8, 16), border_radius=3)
            pygame.draw.rect(s, col, (7, 14, 16, 16), border_radius=5)
            pygame.draw.line(s, (30, 30, 34), (2, 8), (28, 8), 3)
            pygame.draw.rect(s, (255, 240, 170) if d == "bawah" else (240, 70, 60), (12, 16, 6, 4), border_radius=2)
        s = _outline(s)
    _cache[key] = s
    return s


def draw_ride(view, kind, x, y, d, t, moving, gaya=None):
    """Gambar kendaraan di bawah kaki pemain (x, y = titik kaki di layar tampilan)."""
    if kind == "ontel":
        import lalin
        lalin.gambar_ontel(view, x, y + 10, d, t, moving)
        return
    img = ride_img(kind, d, gaya)
    bob = 1 if moving and (t // 3) % 2 else 0
    w, h = img.get_size()
    view.blit(img, (int(x - w // 2), int(y - h + 8 + bob)))
    if moving and (t // 4) % 2:                                            # asap knalpot
        back = {"kanan": -1, "kiri": 1}.get(d, 0)
        if back:
            pygame.draw.circle(view, (200, 200, 206), (int(x + back * (w // 2 + 4)), int(y)), 3)
