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

    def render(self, mats, outline_dark=0.26):
        s = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        tone = [[None] * self.w for _ in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                m = self.mat[y][x]
                if m is None:
                    continue
                nx, ny, nz = self.nrm[y][x]
                inten = max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) * 0.8 + 0.3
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




# ====================================================================== tokoh
def _eye(c, x, y, w, iris, big=True):
    white = (250, 250, 246)
    h = 3 if big else 2
    for i in range(w):
        for j in range(h):
            c.dot(x + i, y + j, white)
    for j in range(h + (1 if big else 0)):
        c.dot(x + w - 2, y + j - (1 if big else 0), iris)
        if w > 2:
            c.dot(x + w - 1, y + j - (1 if big else 0), iris)
    if big:
        c.dot(x + w - 2, y + 1, (24, 16, 18))
        c.dot(x + w - 1, y + 1, (24, 16, 18))
        c.dot(x + w - 2, y - 1, (255, 255, 255))
    c.line([(x - 1, y - 1), (x + w, y - 2)], (34, 22, 26))
    c.dot(x + w, y - 1, (34, 22, 26))


def perantau(frame=0, skin=(218, 160, 112), hair=(48, 36, 44), shirt=(240, 238, 230),
             pants=(62, 90, 146), bag=True):
    """Tokoh utama: kemeja putih, jeans, ransel merah. Kanvas 64x104, kaki di y=102."""
    c = Canvas(64, 104)
    mats = {"skin": ramp(skin), "hair": ramp(hair), "shirt": ramp(shirt),
            "jeans": ramp(pants), "shoe": ramp((64, 60, 66)), "sole": ramp((235, 235, 230)),
            "bag": ramp((190, 60, 52)), "strap": ramp((74, 54, 48)), "belt": ramp((96, 64, 42)),
            "ear": ramp(skin), "hand": ramp(skin)}
    bob = 1 if frame % 2 else 0
    if bag:
        c.rbox(16, 56 + bob, 8, 13, "bag", 1, "bag")
        c.rbox(13, 64 + bob, 4, 5, "bag", 1.4, "bagpocket")
    c.capsule(27, 71, 26, 95, 5.2, "jeans", 2, "legfar", r2=4.6)
    c.ellipse(27, 99, 6.5, 3.6, "shoe", 2.2, "shoefar")
    c.capsule(37, 71, 38, 95, 5.6, "jeans", 3, "legnear", r2=5)
    c.ellipse(40, 99, 7.5, 3.8, "shoe", 3.2, "shoenear")
    c.capsule(21, 45 + bob, 20, 60 + bob, 4.3, "shirt", 2.5, "armfar")
    c.capsule(20, 60 + bob, 21, 69 + bob, 3.4, "skin", 2.4, "forefar")
    c.ellipse(21, 72 + bob, 3.6, 3.8, "hand", 2.45, "handfar")
    c.rbox(32, 73 + bob, 12, 5, "jeans", 3.5, "hip")
    c.rbox(32, 57 + bob, 13, 15, "shirt", 4, "torso", p=3.2)
    c.rbox(32, 70 + bob, 12, 2, "belt", 4.6, "belt")
    if bag:
        c.capsule(37, 43 + bob, 34, 64 + bob, 1.7, "strap", 5, "strap")
    c.capsule(31, 35 + bob, 32, 43 + bob, 4.2, "skin", 4.8, "neck")
    hx, hy = 34, 21 + bob
    c.ellipse(hx, hy, 14, 15, "skin", 6, "head")
    c.ellipse(hx - 10, hy + 2, 3.2, 4.2, "ear", 6.6, "ear")
    # rambut tebal bervolume + poni berhelai
    c.ellipse(hx - 1, hy - 7, 15.5, 10.5, "hair", 7, "hair", clip=lambda x, y: y < hy - 4 or x < hx - 8)
    c.ellipse(hx - 9, hy - 1, 6.5, 10, "hair", 6.9, "hair", clip=lambda x, y: x < hx - 7 and y < hy + 5)
    for px, tip in ((hx - 5, 4), (hx, 6), (hx + 5, 5), (hx + 10, 7)):
        c.poly([(px - 4, hy - 9), (px + 5, hy - 9), (px + 3, hy - 9 + tip)], "hair", 7.3, "hair",
               n=(0.15, -0.5, 0.85))
    c.capsule(hx - 6, hy - 2, hx - 6, hy + 4, 1.4, "hair", 7.1, "hair")      # cambang
    c.capsule(44, 45 + bob, 46, 58 + bob, 4.7, "shirt", 8, "armnear")
    c.capsule(46, 58 + bob, 47, 68 + bob, 3.7, "skin", 8.2, "forenear")
    c.ellipse(47.5, 71.5 + bob, 4.4, 4.6, "hand", 8.4, "hand")

    # ---- wajah ----
    ey = hy + 1
    _eye(c, 37, ey, 4, (92, 58, 40))
    _eye(c, 44, ey, 2, (92, 58, 40))
    brow = (40, 28, 32)
    c.line([(36, ey - 5), (38, ey - 6), (41, ey - 6)], brow)
    c.line([(37, ey - 5), (41, ey - 5)], brow)
    c.line([(44, ey - 6), (46, ey - 5)], brow)
    c.dot(47, ey + 3, mats["skin"][3])
    c.dot(48, ey + 4, mats["skin"][2])
    c.dot(47, ey + 5, mats["skin"][1])
    c.line([(39, ey + 8), (40, ey + 9), (44, ey + 9), (45, ey + 8)], (120, 50, 52))
    c.line([(41, ey + 8), (43, ey + 8)], (250, 246, 240))
    c.line([(41, ey + 10), (43, ey + 10)], mats["skin"][2])
    c.dot(37, ey + 5, (232, 148, 122))
    c.dot(38, ey + 5, (232, 148, 122))
    c.dot(hx - 10, hy + 2, mats["skin"][1])
    c.dot(hx - 10, hy + 3, mats["skin"][1])
    # kilau rambut
    for i, (x, y) in enumerate([(hx - 8, hy - 12), (hx - 6, hy - 14), (hx - 4, hy - 15), (hx - 2, hy - 16),
                                (hx, hy - 16), (hx + 2, hy - 16)]):
        c.dot(x, y, mats["hair"][4])
    # ---- baju ----
    tb = 42 + bob
    c.line([(29, tb), (32, tb + 4), (36, tb)], mats["shirt"][1])
    c.line([(28, tb - 1), (31, tb + 3)], mats["shirt"][4])
    c.line([(36, tb - 1), (34, tb + 3)], mats["shirt"][4])
    c.dot(32, tb + 4, mats["skin"][1])
    for yy in range(tb + 7, tb + 26, 5):
        c.dot(32, yy, mats["shirt"][1])
        c.dot(33, yy, mats["shirt"][4])
    c.line([(35, tb + 8), (39, tb + 8), (39, tb + 12), (35, tb + 12), (35, tb + 8)], mats["shirt"][2])
    c.line([(25, tb + 21), (28, tb + 25)], mats["shirt"][2])
    c.line([(37, tb + 19), (40, tb + 23)], mats["shirt"][2])
    c.line([(42, 57 + bob), (50, 58 + bob)], mats["shirt"][1])                 # ujung lengan baju
    c.line([(46, 73 + bob), (50, 73 + bob)], mats["skin"][1])                  # jari
    c.dot(33, 70 + bob, (226, 196, 96))
    c.dot(34, 70 + bob, (226, 196, 96))
    c.line([(37, 79), (38, 92)], mats["jeans"][2])
    c.line([(26, 81), (26, 90)], mats["jeans"][1])
    c.line([(33, 74), (35, 78)], mats["jeans"][1])
    for xx in range(34, 48):
        c.dot(xx, 101, mats["sole"][3])
    for xx in range(21, 34):
        c.dot(xx, 101, mats["sole"][2])
    c.dot(41, 97, (240, 240, 240))
    c.dot(43, 97, (240, 240, 240))
    if bag:
        c.line([(10, 51 + bob), (21, 51 + bob)], mats["bag"][1])
        c.dot(21, 52 + bob, (230, 200, 90))
    return c.render(mats)


def ibu(frame=0):
    """Ibu berhijab, gamis batik. Kanvas 64x104, kaki di y=102."""
    c = Canvas(64, 104)
    skin = (216, 162, 118)
    mats = {"skin": ramp(skin), "hijab": ramp((214, 196, 150)), "dress": ramp((138, 82, 58)),
            "sandal": ramp((90, 60, 44)), "hand": ramp(skin)}
    bob = 1 if frame % 2 else 0
    c.ellipse(27, 100, 5.5, 2.8, "sandal", 1, "sf")
    c.ellipse(39, 100, 6, 2.8, "sandal", 1.2, "sn")
    c.poly([(19, 66), (45, 66), (49, 99), (15, 99)], "dress", 2, "skirt", n=(0.05, 0.1, 0.99))
    c.capsule(20, 48 + bob, 19, 66 + bob, 4.4, "dress", 2.5, "armfar")
    c.rbox(32, 57 + bob, 13, 13, "dress", 3, "torso", p=3)
    hx, hy = 33, 26 + bob
    c.ellipse(hx - 1, hy - 1, 15, 16, "hijab", 4, "hijab")
    c.rbox(31, 45 + bob, 16, 9, "hijab", 6.5, "drape", p=2.4)
    c.ellipse(hx + 2, hy + 1, 10, 11.5, "skin", 6, "face",
              clip=lambda x, y: x > hx - 6 and y > hy - 9)
    c.capsule(43, 48 + bob, 41, 62 + bob, 4.4, "dress", 7, "armnear")
    c.ellipse(37, 65 + bob, 5, 4.2, "hand", 7.4, "hands")
    # wajah ramah, mata senyum
    ey = hy + 1
    dark = (52, 32, 30)
    c.line([(36, ey), (37, ey - 1), (38, ey - 1), (39, ey)], dark)
    c.line([(42, ey), (43, ey - 1), (44, ey)], dark)
    c.line([(36, ey - 4), (39, ey - 4)], (92, 62, 50))
    c.line([(42, ey - 4), (44, ey - 4)], (92, 62, 50))
    c.dot(45, ey + 3, mats["skin"][2])
    c.dot(44, ey + 4, mats["skin"][1])
    c.line([(38, ey + 7), (39, ey + 8), (42, ey + 8), (43, ey + 7)], (130, 60, 58))
    c.dot(36, ey + 4, (214, 132, 108))
    c.dot(37, ey + 4, (214, 132, 108))
    c.line([(35, ey + 2), (36, ey + 3)], mats["skin"][1])                     # kerutan senyum
    # lipatan hijab & peniti
    c.line([(20, 40 + bob), (25, 50 + bob)], mats["hijab"][1])
    c.line([(40, 42 + bob), (44, 50 + bob)], mats["hijab"][2])
    c.dot(37, 38 + bob, (230, 210, 120))
    # motif batik
    for y in range(58, 98, 6):
        for x in range(17 + (y // 6) % 2 * 3, 48, 6):
            if c.mat[y][x] in ("dress",):
                c.dot(x, y, mats["dress"][4])
                c.dot(x + 1, y + 1, (214, 170, 90))
                c.dot(x - 1, y + 1, mats["dress"][1])
    return c.render(mats)
