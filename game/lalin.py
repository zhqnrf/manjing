"""Lalu lintas di dunia terbuka: mobil & motor berjalan di jalan satu arah, lampu lalu lintas, rambu,
klakson, dan tabrakan dengan pemain. Koordinat logika pulau (T=16 px per petak)."""
import math
import random

import pygame

T = 16
CYCLE = 600                      # lampu: hijau 0-299, kuning 300-359, merah 360-599
CAR_COLS = 4


def light_state(t, x):
    ph = (t + int(x * 3)) % CYCLE
    return "hijau" if ph < 300 else ("kuning" if ph < 360 else "merah")


class Traffic:
    def __init__(self, isl, seed=None):
        import island as I
        rng = random.Random(seed)
        self.isl = isl
        self.lanes = []
        self.cars = []
        self.signs = []              # (jenis, x_petak, y_petak, arah)
        self.hit_cd = 0
        for k, (kind, x0, ry, dw) in enumerate(isl.roads):
            if kind != "h" or dw < 10:
                continue
            cid = isl.in_district(x0 + 1, ry, margin=0)
            rural = cid == "desa"
            d = 1 if k % 2 == 0 else -1
            lane = {"x0": x0 * T, "x1": (x0 + dw) * T, "y": (ry + 1) * T + 8, "dir": d, "rural": rural,
                    "light": None, "ry": ry}
            if not rural and dw >= 22:
                lx = (x0 + dw // 2) * T
                lane["light"] = lx
                self.signs.append(("lampu", x0 + dw // 2, ry - 1, d))
            if not rural:
                sx = x0 + 1 if d > 0 else x0 + dw - 2
                self.signs.append(("satu_arah", sx, ry - 1, d))
                if dw >= 16 and rng.random() < 0.7:
                    self.signs.append(("dilarang_parkir", x0 + dw // 3, ry - 1, d))
            self.lanes.append(lane)
            n = max(1, dw // (16 if rural else 11))
            for i in range(n):
                car = rng.random() < (0.0 if rural else 0.45)
                self.cars.append({
                    "lane": lane, "x": lane["x0"] + (i + rng.random() * 0.6) * (lane["x1"] - lane["x0"]) / n,
                    "v": 0.0, "max": rng.uniform(1.4, 2.0) if car else rng.uniform(1.8, 2.6),
                    "kind": "mobil" if car else "motor", "col": rng.randrange(CAR_COLS),
                    "nekat": (not car) and rng.random() < 0.12, "honk": 0,
                    "rider": None})
        for kind, sx, sy, d in self.signs:          # tiang rambu tidak bisa ditembus
            if 0 <= sy < I.MH and 0 <= sx < I.MW:
                self.isl.block[sy][sx] = True

    # ------------------------------------------------------------ gerak
    def update(self, t, px, py, player_ok=True):
        """Gerakkan kendaraan. Kembalikan kendaraan yang menabrak pemain (atau None)."""
        if self.hit_cd:
            self.hit_cd -= 1
        hit = None
        by_lane = {}
        for c in self.cars:
            by_lane.setdefault(id(c["lane"]), []).append(c)
        for cars in by_lane.values():
            ln = cars[0]["lane"]
            d = ln["dir"]
            cars.sort(key=lambda c: c["x"] * d)
            span = ln["x1"] - ln["x0"]
            for i, c in enumerate(cars):
                target = c["max"]
                # jaga jarak dengan kendaraan di depan (melingkar)
                ahead = cars[(i + 1) % len(cars)] if len(cars) > 1 else None
                if ahead is not None:
                    gap = (ahead["x"] - c["x"]) * d
                    if gap < 0:
                        gap += span
                    need = 34 if c["kind"] == "mobil" else 24
                    if gap < need:
                        target = min(target, max(0.0, (gap - need * 0.6) * 0.08))
                # lampu merah/kuning
                if ln["light"] is not None:
                    stop = ln["light"] - d * 22
                    dist = (stop - c["x"]) * d
                    if -2 < dist < 90 and light_state(t, ln["light"]) != "hijau":
                        target = min(target, max(0.0, (dist - 3) * 0.035))
                # pemain di jalur
                if player_ok and abs(py - ln["y"]) < 11:
                    dist = (px - c["x"]) * d
                    if 0 < dist < 70:
                        reach = 20 if c["kind"] == "mobil" else 14
                        if dist < reach and c["nekat"] and abs(c["v"]) > 1.2 and not self.hit_cd:
                            hit = c                         # hanya motor ugal-ugalan yang ngebut bisa menyerempet
                        elif dist < reach:
                            c["v"] = 0.0                    # pengemudi biasa: rem mendadak + klakson
                            target = 0.0
                            if c["honk"] <= 0:
                                c["honk"] = 120
                        elif not c["nekat"] or dist > 40:
                            target = min(target, max(0.0, (dist - reach - 6) * 0.06))
                            if dist < 50 and c["honk"] <= 0 and c["v"] < 0.5:
                                c["honk"] = 120
                c["v"] += (target - c["v"]) * (0.25 if target < c["v"] else 0.03)
                c["x"] += c["v"] * d
                if c["honk"] > 0:
                    c["honk"] -= 1
                if d > 0 and c["x"] > ln["x1"] + 12:
                    c["x"] = ln["x0"] - 12
                elif d < 0 and c["x"] < ln["x0"] - 12:
                    c["x"] = ln["x1"] + 12
        if hit is not None:
            self.hit_cd = 900                    # 15 detik sebelum bisa tertabrak lagi
            hit["v"] = 0.0
        return hit

    # ------------------------------------------------------------ gambar (dunia HD)
    def items(self, cx, cy, F, vw, vh):
        out = []
        for c in self.cars:
            wx, wy = c["x"] * F, c["lane"]["y"] * F + 12
            if cx - 120 < wx < cx + vw + 120 and cy - 40 < wy < cy + vh + 120:
                out.append((wy, 1, "lalin_car", c))
        for s in self.signs:
            kind, x, y, d = s
            wx, wy = (x + 0.5) * T * F, (y + 1) * T * F
            if cx - 60 < wx < cx + vw + 60 and cy - 20 < wy < cy + vh + 160:
                out.append((wy - 4, 0, "lalin_sign", s))
        return out

    def draw_road_marks(self, view, cx, cy, F, vw, vh):
        """Zebra cross & garis berhenti di depan lampu (di atas aspal, di bawah tokoh)."""
        for ln in self.lanes:
            if ln["light"] is None:
                continue
            x = ln["light"] * F - cx
            if not -60 < x < vw + 60:
                continue
            y0 = ln["ry"] * T * F - cy
            h = 2 * T * F
            if not -h < y0 < vh + 10:
                continue
            for k in range(0, int(h) - 4, 10):
                pygame.draw.rect(view, (236, 236, 230), (x - 14, y0 + k + 3, 28, 5))
            sx = x - ln["dir"] * 22 * F
            pygame.draw.rect(view, (250, 250, 250), (sx - 2, y0 + 2, 4, h - 4))

    def draw_car(self, view, c, cx, cy, F, t):
        import hdworld as hw
        import hdpeople
        d = c["lane"]["dir"]
        wx, wy = c["x"] * F - cx, c["lane"]["y"] * F + 12 - cy
        moving = c["v"] > 0.2
        if c["kind"] == "mobil":
            img = hw.car_img(c["col"])
            if d < 0:
                img = pygame.transform.flip(img, True, False)
            view.blit(img, (int(wx - 40), int(wy - 50)))
            if c["v"] < 0.3 and (t // 10) % 2:                # lampu rem
                bx = wx - 38 if d > 0 else wx + 34
                pygame.draw.rect(view, (255, 60, 50), (int(bx), int(wy - 26), 5, 5))
        else:
            if c["rider"] is None:
                import sprites
                c["rider"] = random.Random(id(c)).choice(sprites.look_pool()) | {"hat": "helm",
                                                                                   "hatc": random.choice([(40, 160, 90), (200, 60, 60), (40, 40, 46), (240, 200, 60)])}
            dirn = "kanan" if d > 0 else "kiri"
            hw.draw_ride(view, "motor", wx, wy, dirn, t, moving)
            img = hdpeople.person_view(c["rider"], dirn, 0, False)
            view.blit(img, (int(wx - 32), int(wy - 112)))
        if c["honk"] > 90:
            f = pygame.font.Font(None, 22)
            tl = f.render("TIN! TIN!", True, (255, 236, 90))
            view.blit(tl, (int(wx - tl.get_width() // 2), int(wy - 120)))

    def draw_sign(self, view, s, cx, cy, F, t):
        kind, x, y, d = s
        bx = (x + 0.5) * T * F - cx
        by = (y + 1) * T * F - cy
        pygame.draw.rect(view, (70, 70, 76), (int(bx - 2), int(by - 70), 4, 66))
        pygame.draw.ellipse(view, (0, 0, 0), (int(bx - 8), int(by - 6), 16, 6))
        if kind == "lampu":
            pygame.draw.rect(view, (40, 40, 44), (int(bx - 8), int(by - 104), 16, 38), border_radius=4)
            stt = light_state(t, x * T)
            for i, (nm, col) in enumerate((("merah", (240, 60, 50)), ("kuning", (250, 200, 50)), ("hijau", (60, 210, 90)))):
                on = stt == nm
                c = col if on else tuple(v // 4 for v in col)
                pygame.draw.circle(view, c, (int(bx), int(by - 98 + i * 12)), 5)
                if on:
                    g = pygame.Surface((24, 24), pygame.SRCALPHA)
                    pygame.draw.circle(g, col + (70,), (12, 12), 11)
                    view.blit(g, (int(bx - 12), int(by - 110 + i * 12)))
        elif kind == "satu_arah":
            pygame.draw.rect(view, (40, 90, 190), (int(bx - 16), int(by - 92), 32, 22), border_radius=3)
            pygame.draw.rect(view, (250, 250, 250), (int(bx - 16), int(by - 92), 32, 22), 2, border_radius=3)
            ax = int(bx)
            pygame.draw.line(view, (250, 250, 250), (ax - 9 * d, int(by - 81)), (ax + 7 * d, int(by - 81)), 3)
            pygame.draw.polygon(view, (250, 250, 250), [(ax + 10 * d, int(by - 81)), (ax + 3 * d, int(by - 87)),
                                                         (ax + 3 * d, int(by - 75))])
        elif kind == "dilarang_parkir":
            pygame.draw.circle(view, (40, 90, 190), (int(bx), int(by - 84)), 13)
            pygame.draw.circle(view, (220, 40, 40), (int(bx), int(by - 84)), 13, 3)
            f = pygame.font.Font(None, 22)
            tl = f.render("P", True, (250, 250, 250))
            view.blit(tl, (int(bx - tl.get_width() // 2), int(by - 92)))
            pygame.draw.line(view, (220, 40, 40), (int(bx - 9), int(by - 93)), (int(bx + 9), int(by - 75)), 3)
