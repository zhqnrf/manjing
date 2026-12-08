"""Pulau Manjing: dunia terbuka dilihat dari atas (tile Kenney), 4 daerah dalam satu pulau.

Logika tempat (kerja, kos, gelut, wawancara, misi) memakai ulang CityScene dari city.py.
"""
import math
import random
import pygame

from engine import (font, hp_teks, W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, BLUE,
                    CONFIRM, BACK, LEFT, RIGHT, UP, DOWN, text, wrap, panel, bar, rupiah, SLOTS, save_game)
import kenney as K
import world
import story
import city as citymod

T = 16
MW, MH = 420, 180
HITBOX = ((-5, -3), (5, -3), (-5, 2), (5, 2))      # sudut badan pemain dari titik kaki (px)

# pulau: (pusat x, pusat y, jari-jari x, jari-jari y)
ISLANDS = {
    "rejoso": (46, 140, 36, 27),
    "jawa": (160, 74, 100, 56),
    "nusa": (236, 152, 24, 16),
    "borneo": (346, 98, 72, 80),
    "tanjung": (122, 152, 24, 18),
    "sulawesi": (180, 156, 24, 18),
}
ISLETS = [(128, 156, 8, 5), (20, 44, 9, 7), (255, 22, 7, 5), (98, 168, 6, 4), (186, 164, 7, 4), (40, 92, 5, 4),
          (12, 170, 5, 3)]
ISLAND_NAME = {"rejoso": "Pulau Rejoso", "jawa": "Pulau Jawa", "nusa": "Pulau Nusa Indah",
               "borneo": "Pulau Kalimantan", "tanjung": "Pulau Tanjung", "sulawesi": "Pulau Sulawesi"}
ISLAND_OF = {"desa": "rejoso", "bandung": "jawa", "jakarta": "jawa", "surabaya": "jawa", "nusa": "nusa",
             "balikpapan": "borneo", "samarinda": "borneo", "tanjung": "tanjung", "makassar": "sulawesi"}

# daerah: (x, y, lebar, tinggi) dalam tile
DISTRICTS = {
    "desa": (20, 120, 48, 30),
    "jakarta": (78, 42, 38, 72),
    "bandung": (122, 34, 40, 56),
    "surabaya": (170, 44, 44, 50),
    "nusa": (220, 142, 32, 14),
    "samarinda": (322, 34, 50, 40),
    "balikpapan": (296, 96, 56, 46),
    "tanjung": (106, 140, 32, 24),
    "makassar": (166, 142, 28, 24),
}
LINKS = [("samarinda", "balikpapan")]
# hutan & pegunungan lebat di antara kota-kota Jawa: tidak bisa dilewati, wajib naik kereta
BARRIERS = [("jakarta", "bandung"), ("bandung", "surabaya")]
AREA_TYPES = ("sawah", "taman", "kavling", "tambang", "sawit")
PORT_TYPES = ("pelabuhan", "kapal", "nelayan")
# bangunan berpintu yang bisa dimasuki (ada animasi masuk & interior)
ENTERABLE = ("rumah", "warung", "kos", "kursus", "karir", "kantorpos", "masjid", "mall", "pasar",
             "kedai", "balai", "terminal", "stasiun", "ojol", "ronda", "bengkel", "klinik", "teman", "kantor")
ROOF = {  # 9-slice atap: (TL, T, TR, L, C, R, BL, B, BR)
    "merah": (17, 18, 19, 71, 72, 73, 98, 99, 100),
    "oranye": (125, 126, 127, 179, 180, 181, 206, 207, 208),
    "abu": (8, 9, 10, 35, 36, 37, 62, 63, 64),
    "krem": (89, 90, 91, 116, 117, 118, 143, 144, 145),
}
ROOF_OF = {"pasar": "merah", "kedai": "oranye", "rumah": "merah", "warung": "merah", "balai": "merah", "kos": "oranye", "terminal": "abu",
           "stasiun": "krem", "masjid": "krem", "ronda": "merah", "ojol": "abu", "kursus": "abu",
           "karir": "abu", "kantorpos": "oranye", "mall": "krem", "gang": "abu", "bengkel": "abu", "teman": "oranye", "kantor": "abu",
           "klinik": "krem"}
HEIGHT = {"kantor": 6, "klinik": 6, "karir": 7, "mall": 7, "kos": 6, "stasiun": 6, "terminal": 5, "masjid": 6, "balai": 5,
          "ronda": 3, "gang": 5}
GRASS = (0, 1, 2, 27, 28, 29, 54, 55, 56)

# jenis tile tanah
WATER, LAND, ROAD, WALK, DIRT, FIELD, DOCK, PARK, ALLEY = range(9)
SOLID_KINDS = {WATER}


def rng_noise(x, y):
    return (math.sin(x * 0.27) * 0.06 + math.cos(y * 0.33) * 0.05 + math.sin((x + y) * 0.13) * 0.05)


class Island:
    """Peta pulau: tanah, bangunan, rintangan, gambar statis & peta mini."""

    def __init__(self):
        self.g = [[WATER] * MW for _ in range(MH)]
        self.block = [[False] * MW for _ in range(MH)]
        self.buildings = []          # dict: b (data world), city, x, y, w, h, door(x,y)
        self.fillers = []            # rumah warga (tanpa interaksi)
        self.cars_parked = []
        self.lamps = []
        self.deco = []               # (jenis, x, y)
        self.roads = []
        rng = random.Random(7)
        for cx_, cy_, rx, ry in list(ISLANDS.values()) + ISLETS:
            for y in range(max(0, cy_ - ry - 4), min(MH, cy_ + ry + 5)):
                for x in range(max(0, cx_ - rx - 4), min(MW, cx_ + rx + 5)):
                    d = ((x - cx_) / rx) ** 2 + ((y - cy_) / ry) ** 2
                    if d < 1 + rng_noise(x, y):
                        self.g[y][x] = LAND
        self.hubs = {}
        for cid, rect in DISTRICTS.items():
            self.layout_district(cid, rect, rng)
        self.connect()
        self.barriers()
        for y in range(MH):
            for x in range(MW):
                if self.g[y][x] == WATER:
                    self.block[y][x] = True
        self.trees(rng)
        self.render_minimap()

    # ------------------------------------------------------------ tata letak
    def fill(self, x, y, w, h, kind):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                if 0 <= xx < MW and 0 <= yy < MH:
                    self.g[yy][xx] = kind

    def layout_district(self, cid, rect, rng):
        x0, y0, dw, dh = rect
        rural = cid == "desa"
        bs = [b for b in world.CITIES[cid]["buildings"] if b["type"] not in PORT_TYPES]
        port = [b for b in world.CITIES[cid]["buildings"] if b["type"] in PORT_TYPES]
        rows = []
        cur, used = [], 0
        for b in bs:
            bw = self.bwidth(b)
            if used + bw + 2 > dw - 2 and cur:
                rows.append(cur)
                cur, used = [], 0
            cur.append(b)
            used += bw + 2
        if cur:
            rows.append(cur)
        y = y0 + 1
        first_road = None
        for row in rows:
            hb = max(self.bheight(b) for b in row)
            x = x0 + 2
            for b in row:
                bw, bh = self.bwidth(b), self.bheight(b)
                by = y + hb - bh
                self.place(cid, b, x, by, bw, bh, rural)
                x += bw + 2
            while x + 4 <= x0 + dw - 1:                      # rumah warga pengisi
                fw = min(rng.randint(4, 6), x0 + dw - 1 - x)
                if fw < 4:
                    break
                fh = rng.randint(3, 4)
                fy = y + hb - fh
                f = {"type": "warga", "x": x, "y": fy, "w": fw, "h": fh, "door": (x + fw // 2, fy + fh - 1),
                     "roof": rng.choice(["merah", "oranye", "krem"])}
                for yy in range(fy, fy + fh):
                    for xx in range(x, x + fw):
                        self.block[yy][xx] = True
                self.fillers.append(f)
                x += fw + 1
            walk_y = y + hb
            road_y = walk_y + 1
            if not rural:
                for lx in range(x0 + 3, x0 + dw - 1, 7):
                    self.lamps.append((lx, road_y + 2))
                    self.block[road_y + 2][lx] = True
                for px in range(x0 + 6, x0 + dw - 2, 7):
                    kind = rng.choice(["bench", "trash", "flower", "hydrant", None])
                    if kind:
                        self.deco.append((kind, px, road_y + 2))
                        self.block[road_y + 2][px] = True
                for cx in range(x0 + 4, x0 + dw - 3, rng.randint(9, 14)):
                    if rng.random() < 0.5:
                        self.cars_parked.append((cx, road_y, 474))
                        self.block[road_y][cx] = True
                        self.block[road_y][cx + 1] = True
            self.fill(x0, walk_y, dw, 1, DIRT if rural else WALK)
            self.fill(x0, road_y, dw, 2, DIRT if rural else ROAD)
            self.fill(x0, road_y + 2, dw, 1, LAND if rural else WALK)
            self.roads.append(("h", x0, road_y, dw))
            if first_road is None:
                first_road = road_y
            y = road_y + 4
        for k, b in enumerate(port):
            px = x0 + dw - 14 - k * 16
            self.place(cid, b, px, y - 1, 10, 4, rural)
            # gali selat sampai bertemu laut
            for yy in range(y + 3, MH):
                hit = all(self.g[yy][xx] == WATER for xx in range(px - 4, px + 14) if 0 <= xx < MW)
                for xx in range(px - 4, px + 14):
                    if 0 <= xx < MW:
                        self.g[yy][xx] = WATER
                if hit and yy > y + 6:
                    break
        self.hubs[cid] = (x0, x0 + dw - 1, first_road, y - 2)

    def bwidth(self, b):
        t = b["type"]
        if t in ("sawah", "tambang", "sawit") + PORT_TYPES:
            return 10
        if t == "kavling":
            return 8
        if t == "taman":
            return 9
        if t == "ronda":
            return 3
        return max(4, min(9, round(b["w"] / 18) + 1))

    def bheight(self, b):
        t = b["type"]
        if t in AREA_TYPES + PORT_TYPES:
            return 5
        return HEIGHT.get(t, 5)

    def place(self, cid, b, x, y, w, h, rural):
        t = b["type"]
        door = (x + w // 2, y + h - 1)
        info = {"b": b, "city": cid, "x": x, "y": y, "w": w, "h": h, "door": door, "type": t}
        if t == "kavling":
            self.fill(x, y, w, h, DIRT)
        elif t == "sawah":
            self.fill(x, y, w, h, FIELD)
            info["door"] = (x + w // 2, y + h - 1)
        elif t == "tambang":
            self.fill(x, y, w, h, DIRT)
            info["door"] = (x + w // 2, y + h - 1)
            for k in (x + 1, x + 2, x + 3):                 # ekskavator & tumpukan batu bara
                for yy in (y + 1, y + 2):
                    self.block[yy][k] = True
        elif t == "sawit":
            self.fill(x, y, w, h, PARK)
            info["door"] = (x + w // 2, y + h - 1)
            for yy in (y, y + 2):
                for k in range(x, x + w, 3):
                    if abs(k - info["door"][0]) > 1:
                        self.deco.append(("palm", k, yy))
                        self.block[yy + 1][k] = True
        elif t == "taman":
            self.fill(x, y, w, h, PARK)
            for k in (x + 1, x + w - 2):
                self.deco.append(("tree", k, y + 1))
                self.block[y + 1][k] = True
        elif t in PORT_TYPES:
            self.fill(x, y, w, h, DOCK)
            for k in range(3):
                self.deco.append(("crate", x + 1 + k, y + 1))
                self.block[y + 1][x + 1 + k] = True
        elif t == "gang":
            self.fill(x, y, w, h, ALLEY)
            for yy in range(y, y + h - 1):
                self.block[yy][x] = True
                self.block[yy][x + w - 1] = True
            for xx in range(x, x + w):
                self.block[y][xx] = True
        else:
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    self.block[yy][xx] = True
            self.fill(x, y, w, h, DIRT if rural else WALK)
        self.buildings.append(info)

    def connect(self):
        """Jalan raya antar daerah di pulau yang sama, lewat sela-sela daerah."""

        def hroad(x1, x2, y):
            a, z = sorted((x1, x2))
            for x in range(a, z + 1):
                for yy in (y, y + 1):
                    if self.g[yy][x] not in (ROAD,):
                        self.g[yy][x] = ROAD
                    self.block[yy][x] = False

        def vroad(x, y1, y2):
            a, z = sorted((y1, y2))
            for y in range(a, z + 2):
                for xx in (x, x + 1):
                    self.g[y][xx] = ROAD
                    self.block[y][xx] = False
        for a, b in LINKS:
            ha, hb = self.hubs[a], self.hubs[b]
            if ha[1] >= hb[0]:                       # bertumpuk: memutar lewat sisi timur
                ex = max(ha[1], hb[1]) + 2
                hroad(ha[1], ex, ha[2])
                vroad(ex, ha[2], hb[2])
                hroad(hb[1], ex, hb[2])
                continue
            mid = (ha[1] + hb[0]) // 2
            hroad(ha[1], mid, ha[2])
            vroad(mid, ha[2], hb[2])
            hroad(mid, hb[0], hb[2])

    def barriers(self):
        """Pita hutan lebat di sela kota-kota Jawa (seluruh lebar pulau)."""
        self.wild = set()
        for a, b in BARRIERS:
            ax, ay, aw, ah = DISTRICTS[a]
            bx = DISTRICTS[b][0]
            jcx, jcy, jrx, jry = ISLANDS["jawa"]
            for x in range(ax + aw, bx):
                for y in range(MH):
                    if y > jcy + jry + 4:                   # hanya Pulau Jawa, bukan pulau di selatannya
                        continue
                    if self.g[y][x] != WATER and not self.in_district(x, y, margin=0):
                        self.g[y][x] = LAND
                        self.block[y][x] = True
                        self.wild.add((x, y))
                        if (x + y) % 2 == 0:
                            self.deco.append(("tree", x, y))

    def trees(self, rng):
        for _ in range(520):
            x, y = rng.randrange(2, MW - 2), rng.randrange(2, MH - 3)
            if self.g[y][x] == LAND and self.g[y + 1][x] == LAND and not self.block[y][x] \
                    and not self.in_district(x, y):
                self.deco.append(("tree", x, y))
                self.block[y + 1][x] = True

    def in_district(self, x, y, margin=1):
        for cid, (x0, y0, w, h) in DISTRICTS.items():
            if x0 - margin <= x < x0 + w + margin and y0 - margin <= y < y0 + h + margin:
                return cid
        return None

    # ------------------------------------------------------------ gambar statis
    def ground_tile(self, x, y):
        k = self.g[y][x]
        if k == WATER:
            return K.R(0)
        if k == ROAD:
            return K.U(460)
        if k == WALK:
            return K.U(36)
        if k == DIRT:
            return K.R(6)
        if k == FIELD:
            return K.R(6)
        if k == DOCK:
            return K.R(119)
        if k == PARK:
            return K.U(28)
        if k == ALLEY:
            return K.U(466)
        return self.grass_tile(x, y)

    def is_land(self, x, y):
        return 0 <= x < MW and 0 <= y < MH and self.g[y][x] != WATER

    def grass_tile(self, x, y):
        n = not self.is_land(x, y - 1)
        s = not self.is_land(x, y + 1)
        w = not self.is_land(x - 1, y)
        e = not self.is_land(x + 1, y)
        idx = 4
        if n and w:
            idx = 0
        elif n and e:
            idx = 2
        elif s and w:
            idx = 6
        elif s and e:
            idx = 8
        elif n:
            idx = 1
        elif s:
            idx = 7
        elif w:
            idx = 3
        elif e:
            idx = 5
        return K.U(GRASS[idx])

    def render_static(self):
        self.base = pygame.Surface((MW * T, MH * T))
        self.over = pygame.Surface((MW * T, MH * T), pygame.SRCALPHA)
        for y in range(MH):
            for x in range(MW):
                self.base.blit(self.ground_tile(x, y), (x * T, y * T))
                k = self.g[y][x]
                if k == WATER and self.is_land(x, y - 1):
                    pygame.draw.line(self.base, (230, 245, 250), (x * T, y * T), (x * T + T, y * T), 2)
                if k == FIELD:
                    for r in range(3):
                        for c in range(4):
                            px, py = x * T + 2 + c * 4, y * T + 2 + r * 5
                            pygame.draw.line(self.base, (110, 170, 60), (px, py + 3), (px, py), 1)
                            pygame.draw.line(self.base, (220, 200, 80), (px, py), (px + 1, py - 1), 1)
                if k == DOCK:
                    pygame.draw.line(self.base, (90, 60, 40), (x * T, y * T + 7), (x * T + T, y * T + 7))
        # garis tengah jalan
        for y in range(MH - 1):
            for x in range(MW):
                if self.g[y][x] == ROAD and self.g[y + 1][x] == ROAD and (y == 0 or self.g[y - 1][x] != ROAD) \
                        and (x // 1) % 2 == 0:
                    pygame.draw.line(self.base, (236, 226, 140), (x * T + 3, y * T + T), (x * T + 11, y * T + T), 2)
        for b in self.buildings:
            self.draw_building(b)
        for f in self.fillers:
            self.draw_building(f)
        for kind, x, y in self.deco:
            if kind == "tree":
                self.base.blit(K.U(259), (x * T, (y + 1) * T))
                self.over.blit(K.U(232), (x * T, y * T))
            elif kind == "crate":
                self.base.blit(K.U(273), (x * T, y * T))
            elif kind == "bench":
                self.base.blit(K.U(250), (x * T, y * T))
            elif kind == "trash":
                self.base.blit(K.U(279), (x * T, y * T))
            elif kind == "flower":
                self.base.blit(K.U(277), (x * T, y * T))
            elif kind == "hydrant":
                self.base.blit(K.U(251), (x * T, y * T))
        for lx, ly in self.lamps:
            self.base.blit(K.U(196), (lx * T, ly * T))
            self.over.blit(K.U(169), (lx * T, (ly - 1) * T))
        for cx, cy, idx in self.cars_parked:
            self.base.blit(K.U(idx), (cx * T, cy * T))
            self.base.blit(K.U(idx + 1), ((cx + 1) * T, cy * T))
        # bunga & rumput liar
        r2 = random.Random(11)
        for y in range(MH):
            for x in range(MW):
                if self.g[y][x] in (LAND, PARK) and not self.block[y][x] and r2.random() < 0.07:
                    px, py = x * T + r2.randint(2, 12), y * T + r2.randint(2, 12)
                    c = r2.choice([(250, 240, 120), (250, 150, 170), (255, 255, 255), (40, 150, 110)])
                    if c == (40, 150, 110):
                        pygame.draw.line(self.base, c, (px, py), (px - 1, py - 3))
                        pygame.draw.line(self.base, c, (px + 2, py), (px + 3, py - 3))
                    else:
                        self.base.fill(c, (px, py, 2, 2))
                        self.base.fill((40, 140, 90), (px, py + 2, 1, 2))

    def draw_building(self, b):
        t = b["type"]
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        if t in ("sawah", "taman", "pelabuhan"):
            if t == "taman":
                cx, cy = (x + w // 2) * T, (y + 2) * T
                pygame.draw.circle(self.base, (180, 180, 190), (cx, cy), 18)
                pygame.draw.circle(self.base, (110, 180, 230), (cx, cy), 14)
                pygame.draw.circle(self.base, (220, 240, 255), (cx, cy - 2), 4)
                self.base.blit(K.U(250), ((x + 2) * T, (y + 3) * T))
                self.base.blit(K.U(250), ((x + w - 3) * T, (y + 3) * T))
            if t == "pelabuhan":
                for k in range(2):
                    self.base.blit(K.U(426 + k), ((x + 5 + k) * T, (y + h + 1) * T))
            return
        if t == "gang":
            for yy in range(y, y + h):
                self.base.blit(K.U(36), (x * T, yy * T))
                self.base.blit(K.U(36), ((x + w - 1) * T, yy * T))
            pygame.draw.rect(self.base, (40, 36, 44), ((x + 1) * T, y * T, (w - 2) * T, (h - 1) * T))
            pygame.draw.rect(self.base, (200, 60, 120), ((x + 1) * T + 4, (y + 1) * T, 20, 3))
            return
        roof = ROOF[b.get("roof") or ROOF_OF.get(t, "merah")]
        rh = h - 1
        for yy in range(rh):
            for xx in range(w):
                col = 0 if xx == 0 else (2 if xx == w - 1 else 1)
                row = 0 if yy == 0 else (2 if yy == rh - 1 else 1)
                self.base.blit(K.U(roof[row * 3 + col]), ((x + xx) * T, (y + yy) * T))
        # dinding depan: jendela + pintu di tengah
        wy = y + h - 1
        shop = t in ("warung", "kursus", "mall", "karir", "ojol", "kantorpos")
        if t == "warga":
            shop = False
        for xx in range(w):
            if x + xx == b["door"][0]:
                idx = 284 if w >= 7 else 283
            elif shop:
                idx = 256 if xx % 2 else 257
            else:
                idx = 281 if xx % 2 else 285
            self.base.blit(K.U(idx), ((x + xx) * T, wy * T))
        if t == "masjid":
            cx, cy = (x + w // 2) * T + 8, (y + 1) * T + 6
            pygame.draw.circle(self.base, (40, 30, 36), (cx, cy), 13)
            pygame.draw.circle(self.base, (70, 170, 110), (cx, cy), 12)
            pygame.draw.circle(self.base, (130, 210, 150), (cx - 4, cy - 4), 4)
            pygame.draw.line(self.base, (230, 200, 80), (cx, cy - 12), (cx, cy - 18), 2)
        if t == "ojol":
            for k in range(2):
                self.base.blit(K.U(469), ((x + 1 + k * 2) * T, (y + h) * T))

    def render_minimap(self):
        cols = {WATER: (56, 120, 190), LAND: (96, 170, 96), ROAD: (60, 60, 68), WALK: (170, 170, 176),
                DIRT: (170, 130, 90), FIELD: (190, 190, 90), DOCK: (130, 100, 70), PARK: (80, 160, 80),
                ALLEY: (50, 46, 56)}
        m = pygame.Surface((MW, MH))
        for y in range(MH):
            for x in range(MW):
                m.set_at((x, y), cols[self.g[y][x]])
        for b in self.buildings:
            if b["type"] not in ("sawah", "taman", "pelabuhan", "gang", "tambang", "sawit") + PORT_TYPES:
                c = {"merah": (190, 80, 70), "oranye": (200, 120, 60), "abu": (150, 150, 165),
                     "krem": (200, 190, 150)}[ROOF_OF.get(b["type"], "merah")]
                pygame.draw.rect(m, c, (b["x"], b["y"], b["w"], b["h"]))
        for _, x, y in self.deco:
            m.set_at((x, y), (50, 120, 60))
        for b in self.buildings:
            if b["type"] == "tambang":
                pygame.draw.rect(m, (60, 56, 60), (b["x"] + 1, b["y"] + 1, 3, 2))
        self.mini = m

    # ------------------------------------------------------------ util
    def muat_px(self, px, py):
        """Badan pemain (kotak HITBOX di sekitar titik kaki) muat di sini, tidak menempel tembok/air."""
        return not any(self.solid_px(px + ox, py + oy) for ox, oy in HITBOX)

    def free_near(self, px, py):
        """Titik terdekat yang bisa diinjak SELURUH badan (bukan cuma titik tengah: kalau sisi badan menancap
        di tembok, pemain tidak bisa bergerak ke mana pun)."""
        if self.muat_px(px, py):
            return px, py
        tx, ty = int(px // T), int(py // T)
        for r in range(1, 30):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if max(abs(dx), abs(dy)) != r:
                        continue
                    x, y = (tx + dx) * T + 8, (ty + dy) * T + 8
                    if self.muat_px(x, y):
                        return x, y
        return px, py

    def solid_px(self, px, py):
        tx, ty = int(px // T), int(py // T)
        if not (0 <= tx < MW and 0 <= ty < MH):
            return True
        return self.block[ty][tx]

    def building_by_id(self, bid):
        for b in self.buildings:
            if b["b"]["id"] == bid:
                return b
        return None

    def spawn_for(self, cid, prefer=None):
        prefer = prefer or (("rumah",) if cid == "desa" else ("kapal", "terminal", "stasiun"))
        for t in tuple(prefer) + ("kapal", "terminal", "stasiun", "kos"):
            for b in self.buildings:
                if b["city"] == cid and b["type"] == t:
                    if t in PORT_TYPES:           # di atas dermaga, bukan di laut
                        return self.free_near((b["x"] + b["w"] // 2) * T + 8, (b["y"] + 2) * T + 8)
                    dx, dy = b["door"]
                    return self.free_near(dx * T + 8, (dy + 1) * T + 10)
        x0, y0, w, h = DISTRICTS[cid]
        return (x0 + w // 2) * T, (y0 + h // 2) * T


_ISLAND = None
_SH = None
_HDS = None
_HDG = {}


def _hd_shadow():
    global _HDS
    if _HDS is None:
        _HDS = pygame.Surface((32, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(_HDS, (0, 0, 0, 70), (0, 0, 32, 10))
    return _HDS


def _hd_glow(r, col):
    key = (r, col)
    if key not in _HDG:
        g = pygame.Surface((r * 2, r * 2))
        g.fill((0, 0, 0))
        for rr in range(r, 0, -2):
            k = (1 - rr / r) ** 1.4
            pygame.draw.circle(g, tuple(int(v * k) for v in col), (r, r), rr)
        _HDG[key] = g
    return _HDG[key]
_GL = None


def _glow():
    global _GL
    if _GL is None:
        _GL = pygame.Surface((68, 68))
        _GL.fill((0, 0, 0))
        for r in range(34, 0, -1):
            k = (1 - r / 34) ** 1.5
            pygame.draw.circle(_GL, (int(150 * k), int(118 * k), int(60 * k)), (34, 34), r)
    return _GL


def _shadow():
    global _SH
    if _SH is None:
        _SH = pygame.Surface((10, 4), pygame.SRCALPHA)
        pygame.draw.ellipse(_SH, (0, 0, 0, 70), (0, 0, 10, 4))
    return _SH


def get_island():
    global _ISLAND
    if _ISLAND is None:
        _ISLAND = Island()
        for cid, (x0, y0, w, h) in DISTRICTS.items():   # titik kota di peta halte
            world.MAP_POS[cid] = (int(40 + (x0 + w / 2) * 240 / MW), int(10 + (y0 + h / 2) * 160 / MH))
    return _ISLAND


# ====================================================================== scene
class IslandScene(citymod.StreetScene):
    """Dunia terbuka. Mewarisi semua aksi tempat dari StreetScene."""

    def __init__(self, game, intro=False, arrived=False):
        self.isl = get_island()
        if not hasattr(self.isl, "traffic"):
            import lalin
            self.isl.traffic = lalin.Traffic(self.isl, seed=11)
        st = game.state
        cid = st.get("city", "desa")
        if st.get("pos"):                         # posisi tersimpan harus berada di kota yang sama
            tx, ty = int(st["pos"][0] // T), int(st["pos"][1] // T)
            here = self.isl.in_district(tx, ty, margin=2)
            if (tx, ty) in getattr(self.isl, "wild", ()) or (here and here != cid) or \
                    ISLAND_OF.get(here or cid) != ISLAND_OF.get(cid):
                st["pos"] = None
        if not st.get("pos"):
            # tiba sesuai kendaraan: kereta -> stasiun, bus -> terminal, kapal -> pelabuhan penumpang
            prefer = None
            if arrived:
                prefer = {"Kereta": ("stasiun", "terminal"), "Bus": ("terminal", "stasiun"),
                          "Kapal": ("kapal",)}.get(st.get("last_veh"))
            st["pos"] = list(self.isl.spawn_for(cid, prefer))
        st["pos"] = list(self.isl.free_near(float(st["pos"][0]), float(st["pos"][1])))
        self.x, self.y = float(st["pos"][0]), float(st["pos"][1])
        self.phone = None     # HP terbuka (phone.Phone)
        self.extras = []      # tokoh adegan sementara (mis. keluarga saat pamit di dermaga)
        self.entering = None
        self.inside = None
        self.inside_b = None
        self.inside_t = 0
        self.fade_in = 0
        self.dir = "bawah"
        self.anim = 0
        self._ready = False
        super().__init__(game, intro=False, arrived=False)
        self._ready = True
        self.city = world.CITIES[st["city"]]
        rng = random.Random()
        self.walkers = []
        for _ in range(34):
            for _try in range(30):
                x, y = rng.randrange(MW), rng.randrange(MH)
                if self.isl.g[y][x] in (WALK, ROAD, DIRT, PARK) and not self.isl.block[y][x]:
                    import sprites as _sp
                    self.walkers.append({"x": x * T + 8.0, "y": y * T + 10.0, "kind": rng.randrange(1, 6),
                                         "lk": rng.choice(_sp.look_pool()),
                                         "dir": rng.choice(list(K.DIRS)), "t": rng.randrange(30, 120),
                                         "move": False})
                    break
        if intro:
            self.toast("WASD / Panah: jalan ke segala arah.  Shift: lari.  E: masuk/ngobrol.")
            self.toast("TAB: Buku Catatan.  P: Peta pulau.  H: buka HP.  Ikuti bintang kuning di radar!")
        if arrived:
            self.arrival()
        self.check_quests()
        if st.get("events") and not self.talk:
            import saga
            saga.run_event(self, st["events"].pop(0))

    # px dipakai beberapa aksi lama (mis. kabur dari preman)
    @property
    def px(self):
        return self.x

    @px.setter
    def px(self, v):
        if getattr(self, "_ready", False):
            nx = float(v)
            if not self.isl.solid_px(nx, self.y):
                self.x = nx

    @property
    def face(self):
        return 1 if self.dir != "kiri" else -1

    @face.setter
    def face(self, v):
        pass

    def near(self):
        tx, ty = int(self.x // T), int(self.y // T)
        for b in self.isl.buildings:
            dx, dy = b["door"]
            if b["type"] in ("sawah", "taman", "gang", "kavling") + PORT_TYPES:
                if b["x"] - 1 <= tx <= b["x"] + b["w"] and b["y"] <= ty <= b["y"] + b["h"]:
                    return b["b"]
            elif abs(tx - dx) <= 1 and dy + 1 <= ty <= dy + 2:
                return b["b"]
        return None

    def cam(self):
        return int(max(0, min(MW * T - W, self.x - W / 2))), int(max(0, min(MH * T - H, self.y - H / 2)))

    # ---- mode HD (gambar buatan sendiri)
    def hd_cam(self):
        """Kamera mengikuti pemain dengan sedikit jeda (halus), tidak kaku."""
        import hdworld as hw
        tx = self.x * hw.F - hw.VW / 2
        ty = self.y * hw.F - hw.VH / 2 - 30
        cam = getattr(self, "_cam", None)
        if cam is None or abs(cam[0] - tx) > 400 or abs(cam[1] - ty) > 400 or getattr(self, "_cam_t", -1) == self.t:
            cam = [tx, ty] if cam is None or abs(cam[0] - tx) > 400 or abs(cam[1] - ty) > 400 else cam
        else:
            cam[0] += (tx - cam[0]) * 0.16
            cam[1] += (ty - cam[1]) * 0.16
        self._cam = cam
        self._cam_t = self.t
        return int(max(0, min(MW * hw.TS - hw.VW, round(cam[0])))), int(max(0, min(MH * hw.TS - hw.VH, round(cam[1]))))

    def update_entering(self):
        """Animasi masuk: jalan ke pintu, pintu terbuka & menyala, masuk, layar gelap, tampil interior."""
        e = self.entering
        e["t"] += 1
        b = e["b"]
        ddx, ddy = b["door"]
        tx, ty = ddx * T + 8, (ddy + 1) * T + 2
        self.dir = "atas"
        self.anim += 1
        if e["t"] <= 24:
            self.x += (tx - self.x) * 0.2
            self.y += (ty - self.y) * 0.2
        else:
            self.y -= 0.6
        if e["t"] == 12:
            self.sfx.play("blip")
        if e["t"] >= 40:
            self.entering = None
            self.inside = b
            self.inside_b = b
            self.inside_t = 0
            st = self.st
            st["pos"] = [round(self.x, 1), round(self.y, 1)]
            getattr(self, "at_" + e["wb"]["type"])(e["wb"])

    def to_screen(self, px, py):
        """Titik logika pulau -> koordinat layar."""
        import hdworld as hw
        cx, cy = self.hd_cam()
        return (px * hw.F - cx) * 2, (py * hw.F - cy) * 2

    def draw_job_chip(self, scr):
        """Status pekerjaan: jabatan, kantor, dan kapan harus masuk."""
        st = self.st
        job = st.get("job")
        if not job or st["flags"].get("resign"):
            return
        c = world.COMPANIES[job]
        worked = st["flags"].get("work_day") == st["day"]
        if worked:
            status, col = "Sudah masuk kerja hari ini", (120, 220, 140)
        elif st["slot"] < 2:
            status, col = f"MASUK KERJA SEKARANG di {c['name']}, {world.CITIES[c['city']]['name']}", (255, 200, 80)
        else:
            status, col = "Kantor tutup. Besok pagi masuk kerja.", (200, 200, 220)
        pay = st.get("salary_day")
        import jabatan
        label = f"{jabatan.nama(st, c['pos'])} - {c['name']}   |   {status}" + (f"   |   Gajian hari ke-{pay}" if pay else "")
        w = font(24).size(label)[0] + 64
        chip = pygame.Surface((w, 34), pygame.SRCALPHA)
        pygame.draw.rect(chip, (10, 10, 30, 200), (0, 0, w, 34), border_radius=17)
        pygame.draw.rect(chip, (*col, 170), (0, 0, w, 34), 2, border_radius=17)
        scr.blit(chip, (16, 124))
        # ikon tas kerja
        pygame.draw.rect(scr, col, (32, 136, 22, 16), border_radius=3)
        pygame.draw.rect(scr, col, (38, 131, 10, 6), 2, border_radius=2)
        text(scr, label, 64, 130, 24, col)

    def talk_mood(self):
        """(pembicara, suasana wajah) dari kalimat yang sedang tampil. mood None = senyum biasa."""
        tk = self.talk
        if not tk or tk["i"] >= len(tk["lines"]):
            return None, None
        import portrait
        who, msg = tk["lines"][tk["i"]]
        e = portrait.auto_expr(who, msg)
        return who, {"marah": "marah", "sedih": "sedih", "kaget": "takut"}.get(e)

    def update_extras(self):
        """Gerakkan tokoh adegan: muncul mulai baris ke-'at', jalan ke (tx, ty)."""
        i = self.talk["i"] if self.talk else 999
        for e in self.extras:
            e["on"] = i >= e.get("at", 0)
            if not e["on"]:
                continue
            dx, dy = e["tx"] - e["x"], e["ty"] - e["y"]
            dist = (dx * dx + dy * dy) ** 0.5
            e["move"] = dist > 1.2
            if e["move"]:
                sp = min(dist, 1.5)
                e["x"] += dx / dist * sp
                e["y"] += dy / dist * sp
                e["dir"] = "kanan" if dx > 0 else "kiri"
                e["anim"] = e.get("anim", 0) + 1
            else:
                e["dir"] = e.get("face", e["dir"])
            e["waving"] = i >= e.get("wave", 9999)

    def update(self):
        st = self.st
        if self.phone is not None:
            self.t += 1
            if self.phone.update(self.inp, self.sfx):
                self.phone = None
            return
        if self.extras:
            self.update_extras()
        if self.talk or self.journal is not None or self.menu or self.bigmap is not None:
            return super().update()
        self.t += 1
        if self.t % 30 == 0:
            self.check_quests()
        for tm in self.toasts:
            tm[1] -= 1
        self.toasts = [t for t in self.toasts if t[1] > 0][-3:]
        if self.inp.p(BACK):
            self.pause_menu()
            return
        if self.inp.p(pygame.K_TAB, pygame.K_q):
            self.journal = 0
            return
        import aktivitas
        aktivitas.update_dirt()
        if self.entering:
            self.update_entering()
            return
        if self.inside is not None:
            self.inside = None
            self.fade_in = 16
            if self.st.pop("naik_lagi", False) and self.st.get("kendaraan"):
                self.st["naik"] = True
            b = self.inside_b
            if b:
                ddx, ddy = b["door"]
                self.x, self.y = self.isl.free_near(ddx * T + 8, (ddy + 1) * T + 10)
                self.dir = "bawah"
        if self.fade_in:
            self.fade_in -= 1
        if self.inp.p(pygame.K_p):
            self.bigmap = BigIslandMap(self)
            self.sfx.play("select")
            return
        import hud
        if self.inp.p(pygame.K_h) or any(hud.PHONE_BTN.collidepoint(c) for c in self.inp.clicks):
            import phone
            self.phone = phone.Phone(self)
            return
        if self.inp.p(pygame.K_v):
            self.toggle_ride()
        if self.inp.p(pygame.K_g) and st.get("waypoint"):
            st["waypoint"] = None
            self.toast("Tanda GPS dimatikan.")
        dx = (1 if self.inp.h(RIGHT) else 0) - (1 if self.inp.h(LEFT) else 0)
        dy = (1 if self.inp.h(DOWN) else 0) - (1 if self.inp.h(UP) else 0)
        run = self.inp.h(pygame.K_LSHIFT, pygame.K_RSHIFT)
        spd = 2.0 if run else 1.25
        kd = world.KENDARAAN.get(st.get("kendaraan") or "") if st.get("naik") else None
        if kd:
            import modif
            ontel = st.get("city") == "desa" and not modif.boleh_di_desa(st)
            spd = (2.2 if ontel else kd["speed"] + modif.bonus_cepat(st)) + (0.5 if run else 0)   # desa: sepeda ontel
            if dx or dy:
                st["flags"]["naik_hari"] = True
        if dx and dy:
            spd *= 0.72
        # percepatan & perlambatan halus (tidak langsung jalan/berhenti mendadak)
        tvx, tvy = dx * spd, dy * spd
        k = 0.28 if (dx or dy) else 0.35
        self.vx = getattr(self, "vx", 0.0) + (tvx - getattr(self, "vx", 0.0)) * k
        self.vy = getattr(self, "vy", 0.0) + (tvy - getattr(self, "vy", 0.0)) * k
        if abs(self.vx) < 0.03:
            self.vx = 0.0
        if abs(self.vy) < 0.03:
            self.vy = 0.0
        self.walking = bool(dx or dy) or abs(self.vx) + abs(self.vy) > 0.4
        if self.walking:
            if dx or dy:
                self.dir = "kanan" if dx > 0 else "kiri" if dx < 0 else ("bawah" if dy > 0 else "atas")
            self.anim += 1
            ox, oy = self.x, self.y
            self.try_move(self.vx, 0)
            if self.x == ox:
                self.vx = 0.0
            self.try_move(0, self.vy)
            if self.y == oy:
                self.vy = 0.0
            if run and self.anim % 7 == 0:
                import fx
                sx, sy = self.to_screen(self.x, self.y)
                fx.dust(sx, sy + 4, 2, (210, 200, 180))
        # pengaman: menekan arah tapi sama sekali tidak bisa bergerak ke mana pun -> pindah ke tempat terbuka
        if dx or dy:
            muat = self.isl.muat_px
            terkurung = not muat(self.x, self.y) or not any(muat(self.x + ax, self.y + ay)
                                                            for ax, ay in ((2, 0), (-2, 0), (0, 2), (0, -2)))
            self._macet = getattr(self, "_macet", 0) + 1 if terkurung else 0
            if self._macet > 45:
                self._macet = 0
                x, y = self.isl.free_near(self.x, self.y)
                if (x, y) == (self.x, self.y) or not muat(x, y):
                    x, y = self.isl.spawn_for(st["city"])
                self.x, self.y = x, y
                self.toast("Posisimu tersangkut, dipindahkan ke tempat terbuka.")
        st["pos"] = [round(self.x, 1), round(self.y, 1)]
        self.update_district()
        self.update_traffic()
        if self.inp.p(CONFIRM):
            b = self.near()
            if b:
                self.sfx.play("select")
                ib = self.isl.building_by_id(b["id"])
                if ib is not None and b["type"] in ENTERABLE:
                    from sentuh import AKTIF
                    if AKTIF and st.get("naik"):
                        st["naik_lagi"] = True                # HP: keluar gedung nanti otomatis naik lagi
                    st["naik"] = False                        # parkir kendaraan sebelum masuk
                    self.entering = {"b": ib, "wb": b, "t": 0}
                    self.walking = False
                else:
                    getattr(self, "at_" + b["type"])(b)
        self.update_walkers()

    def try_move(self, dx, dy):
        nx, ny = self.x + dx, self.y + dy
        isl = self.isl
        if isl.muat_px(nx, ny):
            self.x, self.y = nx, ny
            return
        # badan sudah menempel tembok (mis. habis terpental): boleh bergerak asal tidak makin menancap
        nempel = sum(isl.solid_px(self.x + ox, self.y + oy) for ox, oy in HITBOX)
        if nempel and not isl.solid_px(nx, ny) and sum(isl.solid_px(nx + ox, ny + oy) for ox, oy in HITBOX) <= nempel:
            self.x, self.y = nx, ny

    def update_traffic(self):
        """Gerakkan lalu lintas; tangani pemain yang tertabrak / menabrak."""
        st = self.st
        tr = self.isl.traffic
        busy = bool(self.talk or self.menu or self.inside or self.entering or self.phone)
        hit = tr.update(self.t, self.x, self.y, player_ok=not busy)
        if hit is None:
            return
        f = st["flags"]
        if f.get("tabrak_day") != st["day"]:
            f["tabrak_day"], f["tabrak_hari"] = st["day"], 0
        if f["tabrak_hari"] >= 2:                             # batas 2 kejadian per hari: sisanya cuma nyaris
            self.toast("Nyaris keserempet motor! Hati-hati menyeberang.")
            return
        f["tabrak_hari"] += 1
        import fx
        lane_y = hit["lane"]["y"]
        sx, sy = self.to_screen(self.x, self.y)
        fx.boom(sx, sy - 80, "BRAK!", 1.1, (255, 120, 80))
        fx.shake(10)
        self.sfx.play("bad")
        # terpental ke trotoar terdekat
        ny = lane_y - 26 if self.y < lane_y else lane_y + 26
        self.x, self.y = self.isl.free_near(self.x + hit["lane"]["dir"] * 10, ny)
        st["pos"] = [round(self.x, 1), round(self.y, 1)]
        f["tabrak_n"] = f.get("tabrak_n", 0) + 1
        ride = st.get("kendaraan") if st.get("naik") else None
        if ride:                                              # kendaraanmu diserempet: yang salah si pengebut
            st["energy"] = max(0, st["energy"] - 5)
            self.toast("Motor ugal-ugalan menyerempet kendaraanmu! Untung cuma lecet. Energi -5.")
        else:
            st["energy"] = max(0, st["energy"] - 10)
            import akhir
            sebelum = akhir.sehat(st)
            akhir.cedera(st)
            turun = sebelum - akhir.sehat(st)
            self.toast("Motor ngebut menyerempetmu! Energi -10" + (f", kesehatan -{turun}%." if turun else ".")
                       + " Lihat kiri-kanan sebelum menyeberang!")
            if random.random() < 0.6:
                bonus = 25000
                st["money"] += bonus
                self.toast(f"Pengendaranya minta maaf dan kasih uang berobat {rupiah(bonus)}.")

    def toggle_ride(self):
        """V: naik/turun motor atau mobil milik sendiri."""
        st = self.st
        kd = world.KENDARAAN.get(st.get("kendaraan") or "")
        if not kd:
            self.toast("Belum punya kendaraan. Beli motor/mobil di Pangkalan Ojol.")
            self.sfx.play("bad")
            return
        st["naik"] = not st.get("naik")
        self.toast(("Naik " if st["naik"] else "Turun dari ") + kd["name"].lower() + ".")
        self.sfx.play("select")

    def update_district(self):
        st = self.st
        cid = self.isl.in_district(int(self.x // T), int(self.y // T), margin=2)
        if not cid or cid == st["city"]:
            return
        st["city"] = cid
        self.city = world.CITIES[cid]
        self.toast(f"Memasuki {self.city['name']}")
        self.sfx.play("select")
        self.arrival()

    def update_walkers(self):
        for w in self.walkers:
            if abs(w["x"] - self.x) > 500 or abs(w["y"] - self.y) > 400:
                continue
            w["t"] -= 1
            if w["t"] <= 0:
                w["move"] = random.random() < 0.7
                w["dir"] = random.choice(list(K.DIRS))
                w["t"] = random.randint(40, 160)
            if w["move"]:
                vx, vy = {"kiri": (-0.6, 0), "kanan": (0.6, 0), "atas": (0, -0.6), "bawah": (0, 0.6)}[w["dir"]]
                nx, ny = w["x"] + vx, w["y"] + vy
                tx, ty = int(nx // T), int(ny // T)
                if 0 <= tx < MW and 0 <= ty < MH and not self.isl.block[ty][tx] \
                        and self.isl.g[ty][tx] not in (WATER,):
                    w["x"], w["y"] = nx, ny
                else:
                    w["t"] = 0

    # ------------------------------------------------------------ gambar HD
    def draw(self, low):
        low.fill((0, 0, 0))

    def draw_world(self, scr):
        import hdworld as hw
        import hdpeople
        import data
        st = self.st
        hw.STATE = st
        if not hasattr(self.isl, "hd"):
            self.isl.hd = hw.HDWorld(self.isl)
        hd = self.isl.hd
        view = getattr(self, "_view", None)
        if view is None:
            view = self._view = pygame.Surface((hw.VW, hw.VH))
        cx, cy = self.hd_cam()
        cs = hw.CH * hw.TS
        for gy in range(cy // cs, (cy + hw.VH) // cs + 1):
            for gx in range(cx // cs, (cx + hw.VW) // cs + 1):
                view.blit(hd.chunk(gx, gy), (gx * cs - cx, gy * cs - cy))
        # siapkan chunk di sekitar layar lebih dulu: saat pertama tampil sekaligus (cincin 1),
        # sesudahnya 1 chunk per frame, sehingga berjalan ke area baru tidak tersendat
        hd.siapkan_sekitar(cx, cy, 1 if getattr(self, "_chunk_siap", False) else 24)
        self._chunk_siap = True
        self.isl.traffic.draw_road_marks(view, cx, cy, hw.F, hw.VW, hw.VH)
        items = []
        for spr in hd.sprites:
            bottom, kind, obj, x0, x1 = spr
            if x1 < cx - 40 or x0 > cx + hw.VW + 40 or bottom < cy - 10 or bottom > cy + hw.VH + 360:
                continue
            items.append((bottom, 0, kind, obj))
        F = hw.F
        for w in self.walkers:
            wx, wy = w["x"] * F, w["y"] * F
            if cx - 60 < wx < cx + hw.VW + 60 and cy - 20 < wy < cy + hw.VH + 120:
                items.append((wy, 1, "person", (w["lk"], wx, wy, w["dir"], (self.t // 9) % 4, w["move"])))
        import aktivitas
        spk, smood = self.talk_mood()
        for b in self.isl.buildings:
            who = citymod.stand_npc(st, b["b"])
            if who:
                lk = data.fighter(who[1:])["look"] if who.startswith("@") else world.LOOKS.get(who)
                if lk:
                    if spk and spk == who and smood:
                        lk = lk | {"mood": smood}
                    wx, wy, d, fr, mv, act = aktivitas.plan(b, who, self.t)
                    if cx - 80 < wx < cx + hw.VW + 80 and cy - 40 < wy < cy + hw.VH + 140:
                        items.append((wy, 1, "npc", (lk, wx, wy, d, fr, mv, act)))
        spk, smood = self.talk_mood()
        for e in self.extras:
            if e.get("on"):
                wx, wy = e["x"] * F, e["y"] * F
                fr = (e.get("anim", 0) // 7) % 4 if e.get("move") else (self.t // 30) % 2
                m = smood if (spk and spk == e.get("name")) else e.get("mood")
                lk = e["lk"] | {"mood": m} if m else e["lk"]
                items.append((wy, 1, "extra", (lk, wx, wy, e["dir"], fr, e.get("move", False),
                                               e.get("waving", False))))
        ent = self.entering
        if not (ent and ent["t"] > 24):
            plk = data.PLAYER_LOOK
            if spk and spk == st.get("name") and smood:
                plk = plk | {"mood": smood}
            items.append((self.y * F, 1, "player", (plk, self.x * F, self.y * F, self.dir,
                                                    (self.anim // 7) % 4 if (self.walking or ent) else (self.t // 30) % 2,
                                                    self.walking or bool(ent))))
        items += self.isl.traffic.items(cx, cy, hw.F, hw.VW, hw.VH)
        import ayam
        ek = ayam.ikut(self, view, cx, cy, F) if not (ent and ent["t"] > 24) else None
        if ek:
            items.append((ek[0], 1, "ayam", ek[1]))
        for hy, hf in ayam.hiasan(self, view, cx, cy, F):      # kandang rumah Rejoso & ayam khas tiap kota
            items.append((hy, 1, "ayam", hf))
        items.sort(key=lambda it: (it[0], it[1]))
        if ent and ent["t"] > 6:
            b = ent["b"]
            ddx, ddy = b["door"]
            ox, oy = (ddx + 0.5) * hw.TS - cx, (ddy + 1) * hw.TS - cy
            op = min(1.0, (ent["t"] - 6) / 10)
            glow = pygame.Surface((44, 70), pygame.SRCALPHA)
            pygame.draw.rect(glow, (255, 214, 140, int(230 * op)), (0, 0, 44, 70), border_top_left_radius=20,
                             border_top_right_radius=20)
            view.blit(glow, (ox - 22, oy - 70))
        for bottom, _, kind, obj in items:
            if kind in ("person", "player"):
                me = kind == "player"                         # efek kendaraan & bau hanya untuk pemain
                lk, wx, wy, d, fr, mv = obj
                img = hdpeople.person_view(lk, d, fr, mv)
                ride = st.get("kendaraan") if (me and st.get("naik")) else None
                import modif
                if ride and st.get("city") == "desa" and not modif.boleh_di_desa(st):
                    ride = "ontel"                            # di Desa Rejoso naik sepeda ontel (kecuali kendaraan dikirim pulang)
                gaya = modif.gaya(st) if ride in ("motor", "mobil") else None
                fy = wy                                       # titik kaki asli (untuk kendaraan)
                if ride:
                    import hdworld as hwk
                    side = d in ("kiri", "kanan")
                    if side or ride == "mobil":
                        hwk.draw_ride(view, ride, wx - cx, fy - cy, d, self.t, mv, gaya)
                    if ride == "mobil":
                        continue                              # pemain di dalam mobil
                    img = hdpeople.person_view(lk, d, 0, False)
                    wy -= 10                                  # duduk di jok motor
                bau = aktivitas.level_bau(st) if me else 0
                if bau:                                       # badan bau: baju lusuh bernoda
                    img = aktivitas.baju_lusuh(img, lk, bau)
                if not ride:
                    view.blit(_hd_shadow(), (wx - cx - 16, wy - cy - 6))
                view.blit(img, (wx - cx - 32, wy - cy - 102))
                if ride in ("motor", "ontel") and d not in ("kiri", "kanan"):
                    hwk.draw_ride(view, ride, wx - cx, fy - cy, d, self.t, mv, gaya)   # motor di depan kaki (tampak depan/belakang)
                if bau:                                       # ...dan lalat + uap bau
                    aktivitas.draw_bau(view, wx - cx, wy - cy - 100, self.t, bau)
            elif kind == "ayam":
                obj()
            elif kind == "lalin_car":
                self.isl.traffic.draw_car(view, obj, cx, cy, hw.F, self.t)
            elif kind == "lalin_sign":
                self.isl.traffic.draw_sign(view, obj, cx, cy, hw.F, self.t)
            elif kind == "extra":
                lk, wx, wy, d, fr, mv, wav = obj
                img = hdpeople.person_view(lk, d, fr, mv)
                view.blit(_hd_shadow(), (wx - cx - 16, wy - cy - 6))
                view.blit(img, (wx - cx - 32, wy - cy - 102))
                if wav:     # lambaian: lengan terangkat di samping badan
                    side = 1 if d == "kanan" else -1
                    sx_, sy_ = wx - cx + 10 * side, wy - cy - 64          # bahu
                    ex_, ey_ = sx_ + 14 * side, sy_ - 14                    # siku
                    sw_ = math.sin(self.t / 6) * 5
                    hx_, hy_ = ex_ + (4 + sw_) * side, ey_ - 18             # telapak
                    shirt = lk.get("shirt", (200, 200, 200))
                    pygame.draw.line(view, (30, 22, 28), (sx_, sy_), (ex_, ey_), 10)
                    pygame.draw.line(view, (30, 22, 28), (ex_, ey_), (hx_, hy_), 8)
                    pygame.draw.line(view, shirt, (sx_, sy_), (ex_, ey_), 7)
                    pygame.draw.line(view, lk["skin"], (ex_, ey_), (hx_, hy_), 5)
                    pygame.draw.ellipse(view, (30, 22, 28), (hx_ - 6, hy_ - 9, 12, 14))
                    pygame.draw.ellipse(view, lk["skin"], (hx_ - 4, hy_ - 7, 8, 10))
            elif kind == "npc":
                lk, wx, wy, d, fr, mv, act = obj
                img = hdpeople.person_view(lk, d, fr, mv)
                view.blit(_hd_shadow(), (wx - cx - 16, wy - cy - 6))
                if act == "cangkul":
                    bob = 3 if self.t % 70 >= 40 else 0
                    view.blit(img, (wx - cx - 32, wy - cy - 102 + bob))
                else:
                    view.blit(img, (wx - cx - 32, wy - cy - 102))
                aktivitas.draw_prop(view, act, int(wx - cx), int(wy - cy), d, self.t, wx, wy)
            else:
                hd.draw_sprite(view, kind, obj, cx, cy, self.t)
        aktivitas.draw_dirt(view, cx, cy)
        slot = st["slot"]
        if slot == 2:
            ov = pygame.Surface((hw.VW, hw.VH))
            ov.fill((255, 222, 196))
            view.blit(ov, (0, 0), special_flags=pygame.BLEND_MULT)
        elif slot == 3:
            lmap = pygame.Surface((hw.VW, hw.VH))
            lmap.fill((86, 90, 140))
            lamps = [((lx + 0.5) * hw.TS - cx, (ly + 1) * hw.TS - 80 - cy) for lx, ly in self.isl.lamps]
            doors = [((b["door"][0] + 0.5) * hw.TS - cx, (b["door"][1] + 1) * hw.TS - cy) for b in self.isl.buildings]
            for gx, gy in lamps:
                if -150 < gx < hw.VW + 150 and -150 < gy < hw.VH + 250:
                    lmap.blit(_hd_glow(130, (170, 140, 80)), (gx - 130, gy + 60 - 130), special_flags=pygame.BLEND_ADD)
            for gx, gy in doors:
                if -100 < gx < hw.VW + 100 and -100 < gy < hw.VH + 100:
                    lmap.blit(_hd_glow(70, (150, 120, 70)), (gx - 70, gy - 70), special_flags=pygame.BLEND_ADD)
            view.blit(lmap, (0, 0), special_flags=pygame.BLEND_MULT)
            bloom = pygame.Surface((hw.VW, hw.VH))
            bloom.fill((0, 0, 0))
            for gx, gy in lamps:
                if -40 < gx < hw.VW + 40 and -40 < gy < hw.VH + 40:
                    bloom.blit(_hd_glow(22, (120, 96, 40)), (gx - 22, gy + 8 - 22), special_flags=pygame.BLEND_ADD)
            view.blit(bloom, (0, 0), special_flags=pygame.BLEND_ADD)
        pygame.transform.scale(view, (SW, SH), scr)

    # ------------------------------------------------------------ gambar Kenney (lama, tidak dipakai)
    def draw_kenney(self, low):
        st = self.st
        cx, cy = self.cam()
        low.blit(self.isl.base, (0, 0), (cx, cy, W, H))
        people = []
        for w in self.walkers:
            people.append((w["y"], w["kind"], w["x"], w["dir"], (self.t // 10) % 2 + 1 if w["move"] else 0))
        for b in self.isl.buildings:
            who = citymod.stand_npc(st, b["b"])
            if who:
                dx, dy = b["door"]
                kind = 4 if who.startswith("@") else (sum(map(ord, who)) % 4) + 1
                people.append(((dy + 1) * T + 10, kind, (dx + 1) * T + 6, "bawah", 0))
        fr = ((self.anim // 8) % 2 + 1) if self.walking else 0
        people.append((self.y, 0, self.x, self.dir, fr))
        for y, kind, x, d, f in sorted(people, key=lambda p: p[0]):
            sx, sy = int(x - cx) - 8, int(y - cy) - 14
            if -16 < sx < W and -16 < sy < H:
                low.blit(_shadow(), (sx + 3, sy + 12))
                low.blit(K.person(kind, d, f), (sx, sy))
        low.blit(self.isl.over, (0, 0), (cx, cy, W, H))
        slot = st["slot"]
        tint = {2: (255, 214, 180), 3: (96, 100, 160)}.get(slot)
        if tint:
            ov = pygame.Surface((W, H))
            ov.fill(tint)
            low.blit(ov, (0, 0), special_flags=pygame.BLEND_MULT)
            if slot == 3:
                glow = pygame.Surface((W, H))
                glow.fill((0, 0, 0))
                pts = [(b["door"][0] * T + 8, (b["door"][1] + 1) * T) for b in self.isl.buildings]
                pts += [(lx * T + 8, ly * T - 6) for lx, ly in self.isl.lamps]
                for wx, wy in pts:
                    gx, gy = wx - cx, wy - cy
                    if -50 < gx < W + 50 and -50 < gy < H + 50:
                        glow.blit(_glow(), (gx - 34, gy - 34), special_flags=pygame.BLEND_ADD)
                low.blit(glow, (0, 0), special_flags=pygame.BLEND_ADD)

    def draw_ui(self, scr):
        st = self.st
        if self.inside is not None:
            import interior
            self.inside_t += 1
            interior.draw(scr, self, self.inside, self.t, min(255, self.inside_t * 24))
        else:
            self.draw_world(scr)
            import fx
            fx.ambient(scr, self)
        ent = self.entering
        dark = 0
        if ent and ent["t"] > 26:
            dark = min(255, (ent["t"] - 26) * 20)
        elif self.fade_in:
            dark = self.fade_in * 15
        if dark:
            sh = pygame.Surface((SW, SH))
            sh.fill((0, 0, 0))
            sh.set_alpha(dark)
            scr.blit(sh, (0, 0))
        import hud
        import engine as _eng
        n0 = len(_eng.TEKS_FRAME)
        hud.draw(scr, self)
        tutup = [r.inflate(36, 24) for r in _eng.TEKS_FRAME[n0:]]       # daerah chip HUD
        # nama tempat di atas gedung (tidak ditampilkan kalau tertutup HUD)
        for b in self.isl.buildings:
            sx, sy = self.to_screen((b["x"] + b["w"] / 2) * T, b["y"] * T)
            if -200 < sx < SW + 200 and -40 < sy < SH:
                nm = b["b"]["name"]
                lw, lh = font(26).size(nm)
                if pygame.Rect(sx - lw // 2, max(4, sy - 8), lw, lh).collidelist(tutup) >= 0:
                    continue
                text(scr, nm, sx, max(4, sy - 8), 26, YELLOW, "center")
        if not (self.talk or self.menu or self.journal is not None or self.bigmap is not None
                or self.phone is not None):
            hud.draw_phone_button(scr, self)
        quiet = (self.talk or self.menu or self.journal is not None or self.bigmap is not None
                 or self.inside is not None or self.entering or self.phone is not None)
        if not quiet:
            draw_gps(scr, self)
            draw_radar(scr, self)
            b = self.near()
            if b:
                px, py = self.to_screen(self.x, self.y)
                text(scr, f"[E] {b['name']}", px, py - 240, 30, WHITE, "center")
        # pesan singkat: di antara tombol HP (kiri bawah) dan radar (kanan bawah), dibungkus kalau kepanjangan
        x_kiri, x_kanan = 112, SW - 280
        cx_t, maxw = (x_kiri + x_kanan) // 2, x_kanan - x_kiri - 28
        y = SH - 70
        for msg, tm in reversed(self.toasts):
            import gender
            sz = 28 if font(28).size(hp_teks(gender.tx(msg)))[0] <= maxw else 24
            baris = wrap(gender.tx(msg), sz, maxw)
            for ln in reversed(baris):
                lw, lh = font(sz).size(ln)
                bgs = pygame.Surface((lw + 28, lh + 12), pygame.SRCALPHA)
                pygame.draw.rect(bgs, (0, 0, 0, 185), (0, 0, lw + 28, lh + 12), border_radius=(lh + 12) // 2)
                scr.blit(bgs, (cx_t - lw // 2 - 14, y - 6))
                text(scr, ln, cx_t, y, sz, WHITE, "center", shadow=False)
                y -= lh + 10
            y -= 4
        if self.talk:
            self.draw_talk(scr)
        if self.journal is not None:
            self.draw_journal(scr)
        if self.menu:
            self.menu.bottom = self.inside is not None
            self.menu.draw(scr)
        if self.bigmap is not None:
            self.bigmap.draw(scr)
        if self.phone is not None:
            self.phone.draw(scr)


# ====================================================================== peta & radar
import gamemap as gm


def target_info(scene):
    st = scene.st
    isl = scene.isl
    wp = st.get("waypoint")
    if wp:
        b = isl.building_by_id(wp[1])
        if b and b["city"] == st["city"]:
            px, py = door_px(b)
            if math.hypot(px - scene.x, py - scene.y) < 70:      # sudah sampai: tanda GPS selesai
                st["waypoint"] = None
                if hasattr(scene, "toast"):
                    scene.toast("Sampai di " + b["b"]["name"] + ". Tanda GPS selesai.")
                b = None
        if b:
            return route_step(isl, st["city"], b, "Tanda GPS: " + b["b"]["name"] + "  [G] matikan")
        if not b:
            st["waypoint"] = None
    if st["flags"].get("lelah", 0) >= 7:                 # sakit parah: arahkan ke klinik/RS terdekat
        kl = [b for b in isl.buildings if b["type"] == "klinik"]
        if kl:
            near = min(kl, key=lambda b: (b["city"] != st["city"], math.hypot(door_px(b)[0] - scene.x,
                                                                              door_px(b)[1] - scene.y)))
            return route_step(isl, st["city"], near, "Berobat ke " + near["b"]["name"])
    if st["slot"] >= 3 or st["energy"] < 20:             # malam / energi habis: tempat kerja menolak, tidur dulu
        beds = [b for b in isl.buildings if b["city"] == st["city"] and b["type"] in ("rumah", "masjid")]
        if not beds or (st["money"] >= 60000 and st["slot"] >= 3):
            beds += [b for b in isl.buildings if b["city"] == st["city"] and b["type"] == "kos"]
        if beds:
            near = min(beds, key=lambda b: math.hypot(door_px(b)[0] - scene.x, door_px(b)[1] - scene.y))
            lab = "Sudah malam: tidur di " if st["slot"] >= 3 else f"Energi tinggal {st['energy']}: istirahat di "
            return near, lab + near["b"]["name"]
    t = story.target(st, open_world=True)
    if t and t[1]:
        b = isl.building_by_id(t[1])
        if b:
            stn, lab = route_step(isl, st["city"], b, t[2])
            stn, lab = need_fare(scene, stn, lab, b)
            stn, lab = need_course_money(scene, stn, lab)
            stn, lab = while_closed(scene, stn, lab)
            stn, lab = need_bath(scene, stn, lab)
            return need_energy(scene, stn, lab)
    return None, None


# energi minimum untuk kegiatan utama di tiap jenis tempat
ENERGY_NEED = {"ojol": 25, "warung": 20, "sawah": 20, "pelabuhan": 20, "kantorpos": 15, "mall": 15,
               "kursus": 15, "karir": 10, "kantor": 35, "kedai": 20, "tambang": 25, "sawit": 25}


def need_energy(scene, b, label):
    """Energi tidak cukup untuk kegiatan di tujuan: istirahat dulu (masjid gratis, lalu rumah/kos)."""
    st = scene.st
    if b is None or b["city"] != st["city"]:
        return b, label
    need = ENERGY_NEED.get(b["type"])
    if need is None or st["energy"] >= need:
        return b, label
    rest = [r for r in scene.isl.buildings if r["city"] == st["city"] and r["type"] in ("masjid", "rumah")] or \
        [r for r in scene.isl.buildings if r["city"] == st["city"] and r["type"] == "kos"]
    if not rest:
        return b, label
    near = min(rest, key=lambda r: math.hypot(door_px(r)[0] - scene.x, door_px(r)[1] - scene.y))
    return near, f"Energi kurang ({st['energy']}/{need}): istirahat dulu di {near['b']['name']}"


def need_bath(scene, b, label):
    """Mau melamar kerja tapi badan bau: HRD pasti menolak, jadi mandi dulu (kos/rumah/masjid terdekat)."""
    st = scene.st
    if b is None or b["city"] != st["city"] or st.get("job") or st.get("bersih", 100) >= 35:
        return b, label
    lamar = b["type"] == "karir" or (b["type"] == "mall" and "job fair" in label.lower())
    if not lamar:
        return b, label
    mandi = [r for r in scene.isl.buildings if r["city"] == st["city"] and r["type"] in ("rumah", "kos", "masjid")]
    if not mandi:
        return b, label
    near = min(mandi, key=lambda r: math.hypot(door_px(r)[0] - scene.x, door_px(r)[1] - scene.y))
    return near, f"Badan bau, HRD bakal menolak: mandi dulu di {near['b']['name']}"


def need_course_money(scene, b, label):
    """Tujuan kursus tapi uang tidak cukup untuk CV/kursus: kerja dulu."""
    st = scene.st
    if b is None or b["type"] != "kursus" or b["city"] != st["city"]:
        return b, label
    cost = b["b"].get("cost", 25000)
    butuh = 10000 if not st.get("cv") else cost
    if st["money"] >= butuh or st.get("skill", 0) >= 10:
        return b, label
    jobs = [j for j in scene.isl.buildings if j["city"] == st["city"] and j["type"] in WORK_TYPES]
    if not jobs:
        return b, label
    near = min(jobs, key=lambda j: math.hypot(door_px(j)[0] - scene.x, door_px(j)[1] - scene.y))
    apa = "cetak CV" if not st.get("cv") else "kursus"
    return near, f"Uang kurang {rupiah(butuh - st['money'])} untuk {apa}: kerja dulu di {near['b']['name']}"


def while_closed(scene, b, label):
    """Tujuan sedang tutup (Pusat Karir & Job Fair hanya Pagi/Siang): arahkan ke kerja sampingan dulu."""
    st = scene.st
    if b is None or b["city"] != st["city"] or st["slot"] < 2:
        return b, label
    tutup = b["type"] == "karir" or (b["type"] == "mall" and "job fair" in label.lower())
    if not tutup:
        return b, label
    jobs = [j for j in scene.isl.buildings if j["city"] == st["city"] and j["type"] in WORK_TYPES]
    nama = "Job Fair" if b["type"] == "mall" else b["b"]["name"]
    if not jobs:
        return b, label
    near = min(jobs, key=lambda j: math.hypot(door_px(j)[0] - scene.x, door_px(j)[1] - scene.y))
    return near, f"{nama} tutup (buka Pagi/Siang). Sambil menunggu: kerja di {near['b']['name']}"


WORK_TYPES = ("warung", "ojol", "pelabuhan", "sawah", "kantorpos", "mall")


def need_fare(scene, stn, label, goal):
    """Tiket ke langkah berikutnya tidak terbeli -> arahkan ke tempat kerja terdekat dulu."""
    st = scene.st
    here = st["city"]
    if stn is None or stn["city"] != here or stn["type"] not in ("stasiun", "terminal", "kapal") or goal["city"] == here:
        return stn, label
    hop = story.first_hop(here, goal["city"])
    if hop is None or hop[0] == "jalan":
        return stn, label
    r = world.route(here, hop[1], hop[0] == "kapal")
    if not r:
        return stn, label
    fare = r[0] + (world.BEKAL if (here == "desa" and not st["flags"].get("merantau")) else 0)
    if st["money"] >= fare:
        return stn, label
    jobs = [b for b in scene.isl.buildings if b["city"] == here and b["type"] in WORK_TYPES]
    if not jobs:
        return stn, label
    near = min(jobs, key=lambda b: math.hypot(door_px(b)[0] - scene.x, door_px(b)[1] - scene.y))
    return near, f"Uang kurang {rupiah(fare - st['money'])} untuk tiket: kerja dulu di {near['b']['name']}"


def route_step(isl, here, b, label):
    """Kalau tujuan di kota lain yang tidak bisa dijalani kaki, tunjuk langkah pertama (stasiun/pelabuhan)."""
    there = b["city"]
    if there == here:
        return b, label
    hop = story.first_hop(here, there)
    if hop is None:
        return b, label
    mode, nxt = hop
    via_city = here
    while mode == "jalan" and nxt != there:            # jalan kaki ke kota tetangga dulu, lalu naik kendaraan
        via_city = nxt
        hop = story.first_hop(via_city, there)
        if hop is None:
            return b, label
        mode, nxt = hop
    if mode == "jalan":
        return b, label
    types = ("stasiun", "terminal") if mode == "kereta" else ("kapal",)
    stn = next((p for t in types for p in isl.buildings if p["city"] == via_city and p["type"] == t), None)
    if stn is None:
        return b, label
    nama = world.CITIES[nxt]["name"]
    akhir = world.CITIES[there]["name"]
    via = "" if nxt == there else f", lalu ke {akhir}"
    return stn, (f"Naik kereta ke {nama}" if mode == "kereta" else f"Naik kapal ke {nama}") + via


def door_px(b):
    dx, dy = b["door"]
    return dx * T + 8, (dy + 1) * T + 4


RAD = 118
RSC = 3          # px layar per tile di radar
_mask = None


def draw_radar(scr, scene):
    from sentuh import AKTIF
    if AKTIF:                     # HP: tanpa peta kecil (layar sempit); peta lengkap lewat tombol Peta
        return
    global _mask
    isl = scene.isl
    cxs, cys = SW - RAD - 22, SH - RAD - 22
    d = RAD * 2
    surf = pygame.Surface((d, d), pygame.SRCALPHA)
    surf.fill((40, 90, 150, 255))
    tx, ty = scene.x / T, scene.y / T
    span = d / RSC
    sx0, sy0 = tx - span / 2, ty - span / 2
    big = pygame.transform.scale(isl.mini, (MW * RSC, MH * RSC))
    surf.blit(big, (-sx0 * RSC, -sy0 * RSC))
    for b in isl.buildings:
        px, py = door_px(b)
        x, y = (px / T - sx0) * RSC, (py / T - sy0) * RSC - 8
        if -10 < x < d + 10 and -10 < y < d + 10:
            gm.icon(surf, x, y, b["type"], 8)
    if scene.st["slot"] == 3:
        for b in isl.buildings:
            if b["type"] == "gang":
                px, py = door_px(b)
                pygame.draw.circle(surf, (255, 60, 60), (int((px / T - sx0) * RSC), int((py / T - sy0) * RSC)), 5)
    tb, label = target_info(scene)
    if tb:
        px, py = door_px(tb)
        x, y = (px / T - sx0) * RSC, (py / T - sy0) * RSC - 20
        if 6 < x < d - 6 and 6 < y < d - 6:
            gm.star(surf, x, y, 11 + (scene.t // 15) % 2)
    ang = {"kanan": 0, "bawah": math.pi / 2, "kiri": math.pi, "atas": -math.pi / 2}[scene.dir]
    gm.arrow(surf, RAD, RAD, ang, 12, (90, 200, 255))
    if _mask is None:
        _mask = pygame.Surface((d, d), pygame.SRCALPHA)
        pygame.draw.circle(_mask, (255, 255, 255, 255), (RAD, RAD), RAD)
    surf.blit(_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    scr.blit(surf, (cxs - RAD, cys - RAD))
    pygame.draw.circle(scr, BLACK, (cxs, cys), RAD + 5, 5)
    pygame.draw.circle(scr, (240, 230, 200), (cxs, cys), RAD + 2, 3)
    if tb:
        px, py = door_px(tb)
        vx, vy = px - scene.x, py - scene.y
        if math.hypot(vx, vy) / T * RSC > RAD - 12:
            a = math.atan2(vy, vx)
            gm.arrow(scr, cxs + math.cos(a) * (RAD - 6), cys + math.sin(a) * (RAD - 6), a, 14, (255, 220, 60))
    lbl = gm.font(24).render(hp_teks(scene.city["name"] + "   [P] Peta"), True, WHITE)
    bgs = pygame.Surface((lbl.get_width() + 14, lbl.get_height() + 6), pygame.SRCALPHA)
    bgs.fill((0, 0, 0, 170))
    scr.blit(bgs, (cxs - bgs.get_width() // 2, cys + RAD + 2 - bgs.get_height()))
    scr.blit(lbl, (cxs - lbl.get_width() // 2, cys + RAD + 5 - bgs.get_height()))


def draw_gps(scr, scene):
    tb, label = target_info(scene)
    if not tb:
        return
    px, py = door_px(tb)
    sx, sy = scene.to_screen(px, py)
    dist = int(math.hypot(px - scene.x, py - scene.y) / 4)
    if 0 < sx < SW and 100 < sy < SH:
        bob = int(math.sin(scene.t / 10) * 6)
        gm.star(scr, sx, sy - 150 + bob, 18)
        tl = gm.font(26).render(label, True, YELLOW)
        scr.blit(tl, tl.get_rect(center=(sx, sy - 120 + bob)))
        return
    a = math.atan2(py - scene.y, px - scene.x)
    ex = SW / 2 + math.cos(a) * (SW / 2 - 50)
    ey = SH / 2 + math.sin(a) * (SH / 2 - 60)
    ey = max(200, min(SH - 60, ey))       # di bawah deretan chip HUD
    gm.arrow(scr, ex, ey, a, 26 + (scene.t // 15) % 2 * 3, (255, 220, 60))
    import hud as _hud
    tl = gm.font(26).render(hp_teks(_hud.fit(f"{label}", 26, 560) + f"  {dist} m"), True, YELLOW)
    r = tl.get_rect(center=(ex - math.cos(a) * 120, ey - math.sin(a) * 40))
    r.x = max(16, min(SW - 16 - r.w, r.x))
    radar = pygame.Rect(SW - 280, SH - 280, 280, 280)          # radar & tombol HP di pojok bawah
    if r.colliderect(radar):
        r.right = radar.left - 10
    if r.colliderect(pygame.Rect(0, SH - 120, 110, 120)):
        r.left = 120
    bgs = pygame.Surface((r.w + 12, r.h + 6), pygame.SRCALPHA)
    bgs.fill((0, 0, 0, 170))
    scr.blit(bgs, (r.x - 6, r.y - 3))
    scr.blit(tl, r)


class BigIslandMap:
    def label_kota(self, mx, my, k):
        """Posisi nama kota di peta besar: huruf mengecil / bergeser naik supaya tidak saling menabrak."""
        out, kotak = [], []
        for cid, (x0, y0, w, h) in DISTRICTS.items():
            nm = world.CITIES[cid]["name"]
            lx = mx + (x0 + w / 2) * k
            for fs in (26, 22, 20):
                tw = font(fs).size(nm)[0] + 16
                for dy in (0, -26, 26, -52):
                    ly_ = my + y0 * k - fs + dy
                    rr = pygame.Rect(lx - tw // 2, ly_ - 2, tw, fs + 4)
                    if rr.collidelist(kotak) < 0:
                        break
                else:
                    continue
                break
            kotak.append(rr)
            out.append((nm, lx, ly_, fs, tw))
        return out

    def __init__(self, scene):
        self.scene = scene
        self.list = sorted(scene.isl.buildings, key=lambda b: (world.CITY_ORDER.index(b["city"]), b["x"]))
        here = min(range(len(self.list)), key=lambda i: math.hypot(door_px(self.list[i])[0] - scene.x,
                                                                    door_px(self.list[i])[1] - scene.y))
        wp = scene.st.get("waypoint")
        if wp:                                            # ada tanda GPS: kursor langsung di situ, Enter = matikan
            here = next((i for i, b in enumerate(self.list) if b["b"]["id"] == wp[1]), here)
        self.i = here

    def update(self, inp, sfx):
        st = self.scene.st
        if inp.p(pygame.K_a, pygame.K_LEFT, pygame.K_w, pygame.K_UP):
            self.i = (self.i - 1) % len(self.list)
            sfx.play("move")
        elif inp.p(pygame.K_d, pygame.K_RIGHT, pygame.K_s, pygame.K_DOWN):
            self.i = (self.i + 1) % len(self.list)
            sfx.play("move")
        elif inp.p(pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
            b = self.list[self.i]
            wp = st.get("waypoint")
            st["waypoint"] = None if (wp and wp[1] == b["b"]["id"]) else [b["city"], b["b"]["id"]]
            sfx.play("select")
        elif inp.p(pygame.K_BACKSPACE, pygame.K_g, pygame.K_DELETE):
            st["waypoint"] = None
            sfx.play("select")
        elif inp.p(pygame.K_p, pygame.K_ESCAPE, pygame.K_TAB):
            return True
        return False

    def draw(self, scr):
        sc = self.scene
        st = sc.st
        isl = sc.isl
        r = pygame.Rect(30, 20, SW - 60, SH - 40)
        panel(scr, r, color=(18, 28, 46), alpha=248)
        info_h = 176                                      # info & legenda di bawah peta
        k = min((r.w - 40) / MW, (r.h - 60 - info_h) / MH)
        mw, mh = int(MW * k), int(MH * k)
        mx, my = r.x + (r.w - mw) // 2, r.y + 50
        scr.blit(pygame.transform.scale(isl.mini, (mw, mh)), (mx, my))
        pygame.draw.rect(scr, (230, 220, 190), (mx - 2, my - 2, mw + 4, mh + 4), 3, border_radius=8)
        text(scr, "PETA KEPULAUAN", r.x + 20, r.y + 12, 36, YELLOW)
        dipakai = [pygame.Rect(lx - tw // 2, ly_ - 2, tw, fs + 4)      # nama pulau tidak boleh menabrak nama kota
                   for nm, lx, ly_, fs, tw in self.label_kota(mx, my, k)]
        for iid, (icx, icy, irx, iry) in ISLANDS.items():
            nm = ISLAND_NAME[iid]
            tw, th = font(24).size(nm)
            calon = [(mx + (icx + dx * irx) * k, yy) for yy in
                     (my + (icy + iry) * k - 6, my + (icy + iry) * k + 8, my + (icy - iry) * k - 30,
                      my + (icy - iry) * k - 6, my + (icy + iry) * k - 30) for dx in (0, 0.5, -0.5)]
            pos = next(((cx_, yy) for cx_, yy in calon if my - 4 <= yy and yy + th <= my + mh + 2 and
                        mx <= cx_ - tw // 2 and cx_ + tw // 2 <= mx + mw and
                        pygame.Rect(cx_ - tw // 2 - 4, yy, tw + 8, th).collidelist(dipakai) < 0), None)
            if pos is None:                                 # tidak ada tempat kosong: nama kota sudah cukup
                continue
            cx_, ly = pos
            dipakai.append(pygame.Rect(cx_ - tw // 2 - 4, ly, tw + 8, th))
            text(scr, nm, cx_, ly, 24, (200, 230, 255), "center")
        tb, label = target_info(sc)
        wp = st.get("waypoint")
        for i, b in enumerate(self.list):
            px, py = door_px(b)
            x, y = mx + px / T * k, my + py / T * k
            gm.icon(scr, x, y, b["type"], 9, glow=(i == self.i))
            if tb is b:
                gm.star(scr, x, y - 18, 11)
            if wp and wp[1] == b["b"]["id"]:
                pygame.draw.circle(scr, (255, 80, 200), (int(x + 12), int(y - 12)), 6)
        for nm, lx, ly_, fs, tw in self.label_kota(mx, my, k):   # nama kota di atas ikon, berlatar gelap
            bg = pygame.Surface((tw, fs + 4), pygame.SRCALPHA)
            pygame.draw.rect(bg, (10, 14, 26, 200), bg.get_rect(), border_radius=10)
            scr.blit(bg, (lx - tw // 2, ly_ - 2))
            text(scr, nm, lx, ly_, fs, WHITE, "center", shadow=False)
        ang = {"kanan": 0, "bawah": math.pi / 2, "kiri": math.pi, "atas": -math.pi / 2}[sc.dir]
        gm.arrow(scr, mx + sc.x / T * k, my + sc.y / T * k, ang, 13, (90, 200, 255))
        # info di bawah peta: tempat terpilih | tujuan | legenda (2 kolom)
        b = self.list[self.i]
        iy = my + mh + 14
        ix = r.x + 24
        text(scr, b["b"]["name"], ix, iy, 30, WHITE)
        px, py = door_px(b)
        text(scr, f"{world.CITIES[b['city']]['name']}  |  Jarak {int(math.hypot(px - sc.x, py - sc.y) / 4)} m",
             ix, iy + 34, 24, CREAM)
        if wp:
            wb = isl.building_by_id(wp[1])
            text(scr, "Tanda GPS: " + (wb["b"]["name"] if wb else "-"), ix, iy + 64, 24, (255, 120, 220))
        tx = r.x + 420
        text(scr, "Tujuan sekarang:", tx, iy, 24, YELLOW)
        for k2, line in enumerate(wrap(label or "-", 24, (r.right - 470) - tx - 24)[:4]):
            text(scr, line, tx, iy + 28 + k2 * 26, 24, YELLOW)
        lx0 = r.right - 470
        for n, (ch, name) in enumerate(gm.LEGEND):
            t_ = next((t for t, (c, _) in gm.ICON.items() if c == ch), "ronda")
            col_x = lx0 + (n // 5) * 230
            row_y = iy + (n % 5) * 26
            gm.icon(scr, col_x + 10, row_y + 10, t_, 10)
            text(scr, name, col_x + 28, row_y, 22, CREAM)
        text(scr, "Pilih tempat: Panah/WASD   Enter: pasang/hapus GPS   G/Backspace: matikan GPS   P/Esc: tutup",
             r.x + 20, r.bottom - 34, 24, GREY)
