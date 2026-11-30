"""Prototipe karakter HD-pixel: bentuk 3D sederhana -> shading bertingkat -> pixel art.

Setiap bagian tubuh adalah bentuk (elips/kapsul/kotak bulat) yang punya arah permukaan (normal).
Cahaya dihitung per pixel lalu dibulatkan ke 5 warna (hue-shift: bayangan kebiruan, terang kekuningan),
ditambah cahaya pinggir, garis pemisah antar bagian, dan outline berwarna.
"""
import colorsys
import math
import pygame

LIGHT = (0.5, -0.6, 0.62)
_l = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _l for v in LIGHT)


def ramp(base, n=5):
    """5 warna dari gelap ke terang dengan hue shift."""
    r, g, b = [v / 255 for v in base]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    out = []
    for i, k in enumerate((0.42, 0.62, 0.8, 1.0, 1.14)):
        # gelap -> geser ke ungu kebiruan, terang -> geser ke kuning hangat
        target = 0.75 if i < 3 else 0.13
        amt = (0.05, 0.03, 0.012, 0.0, 0.02)[i]
        diff = ((target - h + 0.5) % 1.0) - 0.5
        hh = (h + diff * amt * 2.2) % 1.0 if s > 0.08 else h
        ss = min(1.0, s * (1.15 if i < 3 else 0.85) + (0.06 if i < 2 else 0))
        vv = min(1.0, v * k + (0.04 if i == 4 else 0))
        rr, gg, bb = colorsys.hsv_to_rgb(hh, ss, vv)
        if s <= 0.08 and i < 3:              # warna netral (putih/abu): bayangan agak kebiruan
            bb = min(1.0, bb + 0.05)
        out.append((int(rr * 255), int(gg * 255), int(bb * 255)))
    return out


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.z = [[-1e9] * w for _ in range(h)]
        self.mat = [[None] * w for _ in range(h)]
        self.nrm = [[None] * w for _ in range(h)]
        self.grp = [[None] * w for _ in range(h)]
        self.decal = {}

    def _put(self, x, y, z, mat, n, grp):
        if 0 <= x < self.w and 0 <= y < self.h and z >= self.z[y][x]:
            self.z[y][x] = z
            self.mat[y][x] = mat
            self.nrm[y][x] = n
            self.grp[y][x] = grp

    def ellipse(self, cx, cy, rx, ry, mat, z, grp=None, clip=None):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                u = (x + 0.5 - cx) / rx
                v = (y + 0.5 - cy) / ry
                d = u * u + v * v
                if d <= 1 and (clip is None or clip(x, y)):
                    self._put(x, y, z + (1 - d) * 0.5, mat, (u, v, math.sqrt(max(0, 1 - d))), grp or mat)

    def capsule(self, x1, y1, x2, y2, r1, mat, z, grp=None, r2=None):
        r2 = r1 if r2 is None else r2
        dx, dy = x2 - x1, y2 - y1
        ln2 = dx * dx + dy * dy or 1
        rr = max(r1, r2)
        for y in range(int(min(y1, y2) - rr) - 1, int(max(y1, y2) + rr) + 2):
            for x in range(int(min(x1, x2) - rr) - 1, int(max(x1, x2) + rr) + 2):
                px, py = x + 0.5 - x1, y + 0.5 - y1
                t = max(0, min(1, (px * dx + py * dy) / ln2))
                r = r1 + (r2 - r1) * t
                ex, ey = px - dx * t, py - dy * t
                d = math.sqrt(ex * ex + ey * ey) / r
                if d <= 1:
                    self._put(x, y, z + (1 - d) * 0.5, mat, (ex / r, ey / r, math.sqrt(max(0, 1 - d * d))),
                              grp or mat)

    def rbox(self, cx, cy, rx, ry, mat, z, grp=None, p=4, clip=None):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                u = (x + 0.5 - cx) / rx
                v = (y + 0.5 - cy) / ry
                d = abs(u) ** p + abs(v) ** p
                if d <= 1 and (clip is None or clip(x, y)):
                    nx = math.copysign(abs(u) ** (p - 1), u)
                    ny = math.copysign(abs(v) ** (p - 1), v)
                    nz = math.sqrt(max(0.05, 1 - min(1, nx * nx + ny * ny)))
                    self._put(x, y, z + (1 - d) * 0.3, mat, (nx, ny, nz), grp or mat)

    def poly(self, pts, mat, z, grp=None, n=(0, 0, 1)):
        surf = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        pygame.draw.polygon(surf, (255, 255, 255), pts)
        for y in range(self.h):
            for x in range(self.w):
                if surf.get_at((x, y))[3]:
                    self._put(x, y, z, mat, n, grp or mat)

    def dot(self, x, y, color):
        self.decal[(int(x), int(y))] = color

    def line(self, pts, color):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
            for i in range(steps + 1):
                t = i / max(1, steps)
                self.dot(round(x1 + (x2 - x1) * t), round(y1 + (y2 - y1) * t), color)

    def render(self, mats, outline_dark=0.35):
        s = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        tone = [[None] * self.w for _ in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                m = self.mat[y][x]
                if m is None:
                    continue
                nx, ny, nz = self.nrm[y][x]
                inten = max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) * 0.85 + 0.2
                t = 0 if inten < 0.38 else 1 if inten < 0.58 else 2 if inten < 0.78 else 3 if inten < 0.95 else 4
                # garis pemisah: bagian yang tertutup bagian lain di sebelahnya jadi lebih gelap
                for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    qx, qy = x + ddx, y + ddy
                    if 0 <= qx < self.w and 0 <= qy < self.h and self.grp[qy][qx] not in (None, self.grp[y][x]):
                        if self.z[qy][qx] > self.z[y][x] + 0.6:
                            t = max(0, min(t, 1) - 1) if t > 1 else 0
                            break
                tone[y][x] = t
        for y in range(self.h):
            for x in range(self.w):
                t = tone[y][x]
                if t is None:
                    continue
                pal = mats[self.mat[y][x]]
                c = pal[t]
                # cahaya pinggir dari kiri-belakang
                nx, ny, nz = self.nrm[y][x]
                edge = x - 1 < 0 or self.mat[y][x - 1] is None
                if edge and nx < -0.55 and t <= 2:
                    c = pal[3]
                s.set_at((x, y), c)
        for (x, y), c in self.decal.items():
            if 0 <= x < self.w and 0 <= y < self.h:
                s.set_at((x, y), c)
        # outline berwarna (gelap dari warna tetangga)
        out = s.copy()
        for y in range(self.h):
            for x in range(self.w):
                if s.get_at((x, y))[3]:
                    continue
                for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    qx, qy = x + ddx, y + ddy
                    if 0 <= qx < self.w and 0 <= qy < self.h:
                        c = s.get_at((qx, qy))
                        if c[3]:
                            out.set_at((x, y), (int(c[0] * outline_dark) + 8, int(c[1] * outline_dark) + 4,
                                                int(c[2] * outline_dark) + 14))
                            break
        return out


def perantau(frame=0):
    """Tokoh utama: kemeja putih, jeans, ransel merah. Kanvas 64x104, kaki di y=102."""
    c = Canvas(64, 104)
    skin = (214, 158, 112)
    mats = {"skin": ramp(skin), "hair": ramp((44, 34, 40)), "shirt": ramp((236, 234, 226)),
            "jeans": ramp((58, 82, 130)), "shoe": ramp((60, 56, 60)), "sole": ramp((235, 235, 230)),
            "bag": ramp((178, 58, 52)), "strap": ramp((70, 52, 46)), "belt": ramp((90, 60, 40)),
            "ear": ramp(skin), "hand": ramp(skin)}
    bob = 1 if frame % 2 else 0
    # ransel (di belakang)
    c.rbox(17, 55 + bob, 8, 13, "bag", 1, "bag")
    c.rbox(14, 63 + bob, 4, 5, "bag", 1.4, "bagpocket")
    # kaki
    c.capsule(27, 70, 26, 95, 5.2, "jeans", 2, "legfar", r2=4.6)
    c.ellipse(27, 99, 6.5, 3.6, "shoe", 2.2, "shoefar")
    c.capsule(37, 70, 38, 95, 5.6, "jeans", 3, "legnear", r2=5)
    c.ellipse(40, 99, 7.5, 3.8, "shoe", 3.2, "shoenear")
    # lengan belakang
    c.capsule(22, 44 + bob, 21, 60 + bob, 4.2, "shirt", 2.5, "armfar")
    c.capsule(21, 60 + bob, 22, 70 + bob, 3.3, "skin", 2.4, "forefar")
    # badan
    c.rbox(32, 72 + bob, 12, 5, "jeans", 3.5, "hip")
    c.rbox(32, 55 + bob, 13, 15, "shirt", 4, "torso", p=3.2)
    c.rbox(32, 69 + bob, 12, 2, "belt", 4.6, "belt")
    # tali ransel di depan
    c.capsule(37, 41 + bob, 34, 63 + bob, 1.6, "strap", 5, "strap")
    # leher & kepala
    c.capsule(31, 34 + bob, 32, 41 + bob, 4, "skin", 4.8, "neck")
    hx, hy = 33, 22 + bob
    c.ellipse(hx, hy, 12.5, 14, "skin", 6, "head")
    c.ellipse(hx - 9, hy + 2, 3, 4, "ear", 6.6, "ear")
    # rambut: tebal di atas & belakang, poni ke kanan
    c.ellipse(hx - 1, hy - 6, 14, 10, "hair", 7, "hair", clip=lambda x, y: y < hy - 4 or x < hx - 7)
    c.ellipse(hx - 8, hy, 6, 10, "hair", 6.9, "hair", clip=lambda x, y: x < hx - 6 and y < hy + 6)
    c.poly([(hx - 4, hy - 9), (hx + 13, hy - 10), (hx + 11, hy - 4), (hx + 6, hy - 6), (hx + 3, hy - 3),
            (hx, hy - 6)], "hair", 7.2, "hair", n=(0.2, -0.6, 0.75))
    # lengan depan
    c.capsule(42, 44 + bob, 45, 57 + bob, 4.6, "shirt", 8, "armnear")
    c.capsule(45, 57 + bob, 46, 68 + bob, 3.6, "skin", 8.2, "forenear")
    c.ellipse(46.5, 71 + bob, 3.6, 3.8, "hand", 8.4, "hand")

    # ---- detail (decal) ----
    out = (40, 26, 30)
    # mata (3/4 ke kanan)
    ey = hy + 1
    for ex, w in ((36, 3), (42, 2)):
        for i in range(w):
            c.dot(ex + i, ey, (250, 250, 246))
            c.dot(ex + i, ey + 1, (250, 250, 246))
        c.dot(ex + w - 1, ey, (52, 34, 30))
        c.dot(ex + w - 1, ey + 1, (52, 34, 30))
        c.dot(ex + w - 2 if w > 2 else ex, ey + 1, (84, 56, 44))
        c.line([(ex - 1, ey - 1), (ex + w, ey - 1)], out)
    c.dot(38, ey, (255, 255, 255))
    # alis tebal
    c.line([(35, ey - 4), (39, ey - 4)], (40, 30, 34))
    c.line([(36, ey - 3), (38, ey - 3)], (40, 30, 34))
    c.line([(42, ey - 4), (44, ey - 4)], (40, 30, 34))
    # hidung & mulut
    c.dot(45, ey + 3, mats["skin"][3])
    c.dot(45, ey + 4, mats["skin"][1])
    c.dot(44, ey + 5, mats["skin"][1])
    c.line([(38, ey + 8), (42, ey + 8)], (130, 62, 60))
    c.dot(43, ey + 7, (130, 62, 60))
    c.line([(39, ey + 9), (41, ey + 9)], mats["skin"][2])
    # pipi
    c.dot(36, ey + 5, (226, 150, 120))
    c.dot(37, ey + 5, (226, 150, 120))
    # telinga dalam
    c.dot(hx - 9, hy + 2, mats["skin"][1])
    c.dot(hx - 9, hy + 3, mats["skin"][1])
    # kemeja: kerah, kancing, saku, lipatan
    tb = 41 + bob
    c.line([(29, tb), (32, tb + 4), (35, tb)], mats["shirt"][1])
    c.line([(28, tb - 1), (31, tb + 3)], mats["shirt"][4])
    c.dot(32, tb + 4, mats["skin"][1])
    for yy in range(tb + 7, tb + 26, 5):
        c.dot(32, yy, mats["shirt"][1])
    c.line([(35, tb + 8), (38, tb + 8), (38, tb + 11), (35, tb + 11)], mats["shirt"][2])
    c.line([(26, tb + 22), (28, tb + 24)], mats["shirt"][2])
    c.dot(33, 69 + bob, (220, 190, 90))
    c.dot(34, 69 + bob, (220, 190, 90))
    # jeans: jahitan & lipatan
    c.line([(37, 78), (38, 92)], mats["jeans"][2])
    c.line([(26, 80), (26, 90)], mats["jeans"][1])
    # sepatu: sol putih & tali
    for xx in range(34, 48):
        c.dot(xx, 101, mats["sole"][3])
    for xx in range(21, 34):
        c.dot(xx, 101, mats["sole"][2])
    c.dot(41, 97, (240, 240, 240))
    c.dot(43, 97, (240, 240, 240))
    # ransel: resleting
    c.line([(12, 50 + bob), (21, 50 + bob)], mats["bag"][1])
    c.dot(21, 51 + bob, (230, 200, 90))
    return c.render(mats)
