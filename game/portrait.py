"""Potret karakter besar (dada ke atas) bergaya pixel cel-shading, untuk dialog & adegan cerita.

Bentuk dasar memakai mesin Canvas dari hdsprite (bentuk 3D -> cahaya), tapi diwarnai cel:
hanya bayangan, warna dasar, dan sorotan. Wajah digambar besar dengan ekspresi yang jelas.
"""
import pygame

from hdsprite import Canvas, ramp

PW, PH = 96, 100
OUTC = 0.22


def cel_render(c, mats):
    """Render cel: 3 tingkat warna (bayangan, dasar, sorotan) + outline gelap."""
    s = pygame.Surface((c.w, c.h), pygame.SRCALPHA)
    L = (0.32, -0.42, 0.85)
    for y in range(c.h):
        for x in range(c.w):
            m = c.mat[y][x]
            if m is None:
                continue
            nx, ny, nz = c.nrm[y][x]
            i = nx * L[0] + ny * L[1] + nz * L[2]
            pal = mats[m]
            t = 1 if i < 0.3 else (3 if i < 0.93 else 4)
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                qx, qy = x + ddx, y + ddy
                if 0 <= qx < c.w and 0 <= qy < c.h and c.grp[qy][qx] not in (None, c.grp[y][x]) \
                        and c.z[qy][qx] > c.z[y][x] + 0.6:
                    t = 0
                    break
            s.set_at((x, y), pal[t])
    for (x, y), col in c.decal.items():
        if 0 <= x < c.w and 0 <= y < c.h and col is not None:
            s.set_at((x, y), col)
    out = s.copy()
    for y in range(c.h):
        for x in range(c.w):
            if s.get_at((x, y))[3]:
                continue
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                qx, qy = x + ddx, y + ddy
                if 0 <= qx < c.w and 0 <= qy < c.h and s.get_at((qx, qy))[3]:
                    q = s.get_at((qx, qy))
                    out.set_at((x, y), (int(q[0] * OUTC) + 10, int(q[1] * OUTC) + 6, int(q[2] * OUTC) + 16))
                    break
    return out


def fill_rect(c, x, y, w, h, col):
    for yy in range(int(y), int(y + h)):
        for xx in range(int(x), int(x + w)):
            c.dot(xx, yy, col)


def make(spec, expr="normal"):
    """spec: dict ciri tokoh. expr: normal, senyum, ketawa, marah, sedih, kaget."""
    c = Canvas(PW, PH)
    skin = spec.get("skin", (214, 160, 116))
    hair = spec.get("hair", (40, 30, 34))
    cloth = spec.get("cloth", (80, 120, 180))
    mats = {"skin": ramp(skin), "ear": ramp(skin), "neck": ramp(skin), "hair": ramp(hair),
            "hairback": ramp(hair), "cloth": ramp(cloth), "collar": ramp(spec.get("collar", (236, 234, 226))),
            "hat": ramp(spec.get("hatc", (40, 40, 46))), "acc": ramp(spec.get("acc", (200, 60, 60)))}
    cx, cy = 48, 44
    fw = spec.get("face_w", 20)
    style = spec.get("hairstyle", "pendek")
    hat = spec.get("hat")

    # ---- belakang: rambut panjang / hijab
    if style in ("gondrong", "kuncir") and hat != "hijab":
        c.rbox(cx - 2, cy + 8, fw + 9, 34, "hairback", 1, "hairback", p=2.2)
    if hat == "hijab":
        c.ellipse(cx, cy - 2, fw + 8, 33, "hat", 2, "hijabback")
    # ---- badan & leher
    c.rbox(cx, 96, 44, 22, "cloth", 3, "body", p=2.6)
    c.capsule(cx, cy + 22, cx, cy + 36, 9, "neck", 3.5, "neck")
    top = spec.get("top", "kaos")
    if top == "kemeja":
        c.poly([(cx - 14, 76), (cx, 88), (cx - 2, 76)], "collar", 4.2, "collar_l", n=(-0.3, -0.4, 0.86))
        c.poly([(cx + 14, 76), (cx, 88), (cx + 2, 76)], "collar", 4.2, "collar_r", n=(0.3, -0.4, 0.86))
    # ---- kepala
    c.ellipse(cx - fw - 1, cy + 3, 4.5, 6.5, "ear", 4.6, "earl")
    c.ellipse(cx + fw + 1, cy + 3, 4.5, 6.5, "ear", 4.6, "earr")
    c.rbox(cx, cy, fw, 25, "skin", 5, "head", p=spec.get("jaw", 2.3))
    # ---- rambut / tutup kepala depan
    hy = cy - 14
    if hat == "hijab":
        c.ellipse(cx, cy - 1, fw + 9, 31, "hat", 6, "hijabfront",
                  clip=lambda x, y: ((x - cx) / (fw - 1)) ** 2 + ((y - cy - 3) / 22) ** 2 > 1)
        c.rbox(cx, cy + 46, fw + 16, 30, "hat", 4.8, "drape", p=2.0, clip=lambda x, y: y > cy + 12)
        for k in range(3):
            c.line([(cx - 14 + k * 12, cy + 34), (cx - 18 + k * 14, PH - 2)], mats["hat"][1])
    elif style == "botak":
        pass
    elif style == "keriting":
        for dx in range(-fw - 4, fw + 6, 7):
            for dy in (-16, -24, -30):
                if dx * dx / (fw + 6) ** 2 + (dy + 18) ** 2 / 20 ** 2 < 1.3:
                    c.ellipse(cx + dx, cy + dy, 6, 6, "hair", 6 + (dy + 30) * 0.01, "hair")
    else:
        c.ellipse(cx, hy - 2, fw + 4, 16, "hair", 6, "hair", clip=lambda x, y: y < hy + 2)
        c.rbox(cx - fw - 1, cy - 4, 4, 11, "hair", 5.9, "hair")
        c.rbox(cx + fw + 1, cy - 4, 4, 11, "hair", 5.9, "hair")
        if style in ("pendek", "gondrong", "kuncir", "rapi"):
            for i, px in enumerate(range(cx - fw + 2, cx + fw - 2, 7)):
                tip = 7 + (i * 5) % 5
                c.poly([(px - 2, hy), (px + 8, hy), (px + 4 + (i % 2) * 2, hy + tip)], "hair", 6.2, "hair",
                       n=(0.1, -0.3, 0.95))
        if style == "jabrik":
            for i, px in enumerate(range(cx - fw - 2, cx + fw + 4, 8)):
                c.poly([(px - 4, hy - 4), (px + 4, hy - 4), (px + 1, hy - 20 - (i % 2) * 5)], "hair", 6.3,
                       "hair", n=(0.1, -0.7, 0.7))
        if style == "rapi":
            c.line([(cx - 4, hy - 14), (cx - 2, hy - 2)], mats["hair"][1])
    if hat == "peci":
        c.rbox(cx, cy - 24, fw + 1, 8, "hat", 7, "peci", p=6)
    elif hat == "topi":
        c.ellipse(cx, cy - 20, fw + 3, 11, "hat", 7, "cap", clip=lambda x, y: y < cy - 14)
        c.rbox(cx + 10, cy - 15, fw - 2, 3, "hat", 7.2, "brim", p=3)
    elif hat == "helm":
        c.ellipse(cx, cy - 12, fw + 8, 24, "hat", 7, "helm", clip=lambda x, y: y < cy - 2)
    elif hat == "ikat":
        c.rbox(cx, cy - 16, fw + 1, 3, "acc", 7, "band", p=6)
    elif hat == "caping":
        c.poly([(cx - 42, cy - 12), (cx, cy - 34), (cx + 42, cy - 12)], "hat", 7, "caping", n=(0.1, -0.6, 0.8))

    # ---- wajah (decal)
    D = (34, 22, 28)
    sk = mats["skin"]
    ey = cy + 1
    iris = spec.get("iris", (70, 44, 34))
    brow = spec.get("brow", hair if style != "botak" else (60, 40, 36))
    thick = spec.get("brow_w", 2)
    for side in (-1, 1):
        ex = cx + side * 10
        if expr == "ketawa":
            c.line([(ex - 4, ey + 1), (ex - 2, ey - 1), (ex + 2, ey - 1), (ex + 4, ey + 1)], D)
        elif expr == "sedih":
            fill_rect(c, ex - 3, ey, 7, 2, (250, 250, 246))
            fill_rect(c, ex - 1, ey, 2, 2, iris)
            c.line([(ex - 4, ey - 1), (ex + 4, ey - 1)], D)
        else:
            h = 5 if expr == "kaget" else (3 if expr == "marah" else 4)
            fill_rect(c, ex - 4, ey - 1, 9, h, (250, 250, 246))
            fill_rect(c, ex - 1, ey - 1, 4, h, iris)
            fill_rect(c, ex, ey, 2, 2, (20, 14, 16))
            c.dot(ex - 1, ey - 1, (255, 255, 255))
            c.dot(ex + 2, ey + h - 2, (255, 255, 255))
            c.line([(ex - 5, ey - 2), (ex + 5, ey - 2)], D)
            c.line([(ex - 4, ey - 3), (ex + 4, ey - 3)], D)
            c.dot(ex + side * 6, ey - 3, D)
            c.line([(ex - 3, ey + h - 1), (ex + 3, ey + h - 1)], mats["skin"][1])
            if expr == "marah":                     # kelopak berat, miring turun ke arah hidung
                for k in range(5):
                    xx = ex - side * 5 + side * k * 2
                    for yy in range(ey - 3, ey + (1 if k < 2 else 0)):
                        c.dot(xx, yy, sk[2])
                        c.dot(xx + side, yy, sk[2])
                c.line([(ex - side * 5, ey), (ex + side * 5, ey - 2)], D)
        # alis
        if expr == "marah":
            pts = [(ex - side * 5, ey - 3), (ex + side * 5, ey - 10)]
        elif expr in ("sedih",):
            pts = [(ex - side * 5, ey - 9), (ex + side * 5, ey - 5)]
        elif expr == "kaget":
            pts = [(ex - 5, ey - 8), (ex, ey - 9), (ex + 5, ey - 8)]
        else:
            pts = [(ex - 5, ey - 7), (ex, ey - 8), (ex + 5, ey - 7)]
        for k in range(thick + (1 if expr == "marah" else 0)):
            c.line([(x, y + k) for x, y in pts], brow)
    # hidung (3/4 sedikit)
    c.line([(cx + 2, ey + 3), (cx + 3, ey + 9)], sk[1])
    c.dot(cx + 1, ey + 10, sk[0])
    c.dot(cx - 2, ey + 10, sk[1])
    c.dot(cx + 4, ey + 10, sk[1])
    # pipi kemerahan
    if spec.get("blush", True):
        for side in (-1, 1):
            for dx in range(-2, 3):
                c.dot(cx + side * 12 + dx, ey + 7, (236, 140, 138))
                if abs(dx) < 2:
                    c.dot(cx + side * 12 + dx, ey + 8, (236, 140, 138))
    # kumis & jenggot
    my = ey + 15
    if spec.get("stubble"):
        for y in range(ey + 10, cy + 25):
            for x in range(cx - fw + 3, cx + fw - 2):
                if (x + y) % 2 == 0 and c.mat[y][x] == "skin" and abs(x - cx) > 3 - (y - ey - 10) // 3:
                    c.dot(x, y, sk[1])
    if spec.get("beard"):
        for y in range(my + 2, cy + 26):
            for x in range(cx - fw + 2, cx + fw - 1):
                if c.mat[y][x] == "skin" and (y > my + 4 or abs(x - cx) > 6):
                    c.dot(x, y, mats["hair"][3] if (x * 3 + y) % 7 else mats["hair"][4])
    # mulut
    mc = (120, 44, 52)
    if expr == "ketawa":
        fill_rect(c, cx - 7, my - 1, 15, 8, (90, 24, 34))
        fill_rect(c, cx - 6, my - 1, 13, 2, (250, 248, 240))
        fill_rect(c, cx - 3, my + 4, 7, 3, (224, 104, 110))
        c.line([(cx - 8, my - 2), (cx + 8, my - 2)], D)
    elif expr == "senyum":
        c.line([(cx - 6, my), (cx - 4, my + 2), (cx + 4, my + 2), (cx + 6, my)], mc)
        fill_rect(c, cx - 3, my + 1, 7, 1, (250, 248, 240))
    elif expr == "marah":
        fill_rect(c, cx - 7, my, 15, 5, (90, 24, 34))
        fill_rect(c, cx - 5, my + 1, 11, 3, (250, 248, 240))
        c.line([(cx - 5, my + 2), (cx + 5, my + 2)], (160, 150, 150))
        c.line([(cx - 8, my + 3), (cx - 6, my), (cx + 6, my), (cx + 8, my + 3)], D)
        c.line([(cx - 6, my + 5), (cx + 6, my + 5)], D)
        c.line([(cx - 1, ey - 8), (cx - 1, ey - 5)], sk[1])           # kerutan di antara alis
        c.line([(cx + 1, ey - 8), (cx + 1, ey - 5)], sk[1])
        vx, vy = cx + 13, ey - 14                                      # tanda urat kesal
        for a, b in (((vx - 3, vy - 1), (vx - 1, vy - 1)), ((vx + 1, vy - 1), (vx + 3, vy - 1)),
                     ((vx - 3, vy + 1), (vx - 1, vy + 1)), ((vx + 1, vy + 1), (vx + 3, vy + 1)),
                     ((vx - 1, vy - 3), (vx - 1, vy - 2)), ((vx + 1, vy - 3), (vx + 1, vy - 2)),
                     ((vx - 1, vy + 2), (vx - 1, vy + 3)), ((vx + 1, vy + 2), (vx + 1, vy + 3))):
            c.line([a, b], (220, 40, 40))
    elif expr == "kaget":
        fill_rect(c, cx - 3, my - 1, 6, 6, (90, 24, 34))
        c.line([(cx - 3, my - 2), (cx + 2, my - 2)], D)
    elif expr == "sedih":
        c.line([(cx - 5, my + 2), (cx - 3, my), (cx + 3, my), (cx + 5, my + 2)], mc)
        for side in (-1, 1):
            tx = cx + side * 11
            for k in range(9):
                c.dot(tx + (k // 4) * side, ey + 2 + k, (150, 210, 255))
                c.dot(tx + 1 + (k // 4) * side, ey + 2 + k, (210, 236, 255) if k % 3 else (150, 210, 255))
    else:
        c.line([(cx - 5, my), (cx + 5, my)], mc)
        c.line([(cx - 3, my + 1), (cx + 3, my + 1)], sk[1])
    if spec.get("mustache"):
        fill_rect(c, cx - 8, my - 4, 17, 3, mats["hair"][3])
        c.line([(cx - 8, my - 2), (cx - 10, my)], mats["hair"][3])
        c.line([(cx + 8, my - 2), (cx + 10, my)], mats["hair"][3])
        c.line([(cx - 6, my - 4), (cx + 6, my - 4)], mats["hair"][4])
    if spec.get("scar"):
        for k in range(12):
            c.dot(cx + 12 + k // 4, ey - 8 + k, (176, 70, 70))
        for k in range(-3, 4):
            c.dot(cx + 13 + k, ey - 2, (176, 70, 70))
    if spec.get("glasses") == "hitam":
        for side in (-1, 1):
            ex = cx + side * 10
            fill_rect(c, ex - 5, ey - 3, 11, 6, (24, 24, 30))
            c.line([(ex - 3, ey - 2), (ex - 1, ey - 2)], (160, 170, 190))
        c.line([(cx - 4, ey - 2), (cx + 4, ey - 2)], (24, 24, 30))
    elif spec.get("glasses"):
        for side in (-1, 1):
            ex = cx + side * 10
            c.line([(ex - 5, ey - 3), (ex + 5, ey - 3), (ex + 5, ey + 3), (ex - 5, ey + 3), (ex - 5, ey - 3)],
                   (40, 40, 48))
        c.line([(cx - 4, ey - 2), (cx + 4, ey - 2)], (40, 40, 48))
    if hat == "helm":
        fill_rect(c, cx - fw - 6, cy - 6, fw * 2 + 12, 3, mats["hat"][1])
        fill_rect(c, cx - 6, cy - 30, 12, 3, (240, 240, 240))
    if hat == "hijab":
        c.dot(cx + 6, cy + 24, (236, 210, 110))
        c.dot(cx + 7, cy + 24, (236, 210, 110))
    # detail baju
    if top == "kaos":
        c.line([(cx - 10, 79), (cx, 84), (cx + 10, 79)], mats["cloth"][1])
    if top == "batik":
        for y in range(80, PH, 5):
            for x in range(6 + (y // 5) % 2 * 3, PW - 4, 7):
                if c.mat[y][x] == "cloth":
                    c.dot(x, y, mats["cloth"][4])
                    c.dot(x + 1, y + 1, (226, 180, 90))
    if top == "jaket":
        c.line([(cx, 80), (cx, PH)], (210, 210, 214))
        c.line([(cx - 16, 76), (cx - 6, 92)], mats["cloth"][1])
        c.line([(cx + 16, 76), (cx + 6, 92)], mats["cloth"][1])
    if top == "seragam":
        fill_rect(c, cx + 12, 86, 8, 6, mats["cloth"][1])
        fill_rect(c, cx - 20, 86, 5, 4, (236, 200, 80))
    if spec.get("necklace"):
        c.line([(cx - 9, cy + 30), (cx, cy + 34), (cx + 9, cy + 30)], (230, 200, 90))
    return cel_render(c, mats)


# ------------------------------------------------------------------ daftar tokoh
SPECS = {
    "Raka": {"skin": (218, 160, 112), "hair": (44, 32, 38), "cloth": (240, 238, 230), "top": "kemeja",
             "hairstyle": "pendek"},
    "Ibu": {"skin": (206, 150, 106), "hat": "hijab", "hatc": (214, 196, 150), "cloth": (140, 84, 58),
            "top": "batik", "face_w": 18},
    "Bang Codet": {"skin": (168, 112, 74), "hairstyle": "botak", "cloth": (30, 30, 34), "scar": True,
                   "stubble": True, "brow_w": 3, "jaw": 3.2, "face_w": 22, "necklace": True, "blush": False},
    "Bu Siti": {"skin": (208, 156, 110), "hat": "hijab", "hatc": (70, 150, 100), "cloth": (240, 170, 60),
                "face_w": 19},
    "Dimas": {"skin": (214, 164, 118), "hair": (50, 34, 26), "hairstyle": "jabrik", "cloth": (60, 90, 160),
              "top": "jaket"},
    "Pak Kades": {"skin": (190, 138, 96), "hair": (210, 210, 210), "hat": "peci", "hatc": (34, 34, 40),
                  "cloth": (170, 120, 60), "top": "batik", "mustache": True, "glasses": True, "jaw": 2.8},
    "Bang Jali": {"skin": (182, 126, 86), "hat": "helm", "hatc": (40, 160, 90), "cloth": (40, 160, 90),
                  "top": "jaket", "stubble": True},
    "Sari": {"skin": (236, 190, 146), "hat": "hijab", "hatc": (80, 110, 210), "cloth": (220, 60, 60),
             "top": "seragam", "face_w": 18},
    "Cak Bogel": {"skin": (152, 102, 66), "hair": (26, 22, 20), "hairstyle": "jabrik", "cloth": (60, 100, 60),
                  "mustache": True, "beard": True, "hat": "ikat", "acc": (200, 40, 40), "jaw": 3, "face_w": 22,
                  "brow_w": 3, "blush": False},
    "Paman Darto": {"skin": (164, 110, 72), "hair": (130, 130, 130), "cloth": (70, 100, 140), "top": "kemeja",
                    "mustache": True, "glasses": "hitam", "hat": "caping", "hatc": (210, 180, 110)},
}

SPECS.update({
    "Pak Darmo": {"skin": (172, 116, 76), "hair": (60, 50, 44), "hat": "caping", "hatc": (214, 186, 110),
                  "cloth": (90, 110, 80), "mustache": True, "stubble": True, "jaw": 2.8},
    "Mbok Darmi": {"skin": (184, 132, 92), "hat": "hijab", "hatc": (120, 86, 62), "cloth": (160, 92, 72),
                   "face_w": 19},
    "Ustadz Hasan": {"skin": (200, 150, 106), "hair": (30, 26, 28), "hat": "peci", "hatc": (240, 240, 236),
                     "cloth": (240, 240, 236), "top": "kemeja", "beard": True, "collar": (250, 250, 248)},
    "Bu Ratna": {"skin": (222, 172, 128), "hat": "hijab", "hatc": (130, 62, 104), "cloth": (170, 80, 140),
                 "face_w": 19, "glasses": True},
    "Pak RT": {"skin": (192, 140, 100), "hair": (214, 214, 214), "hat": "peci", "cloth": (120, 92, 62),
               "top": "kemeja", "glasses": True, "mustache": True},
    "Mas Joko": {"skin": (192, 136, 92), "hair": (30, 26, 28), "hat": "topi", "hatc": (200, 60, 60),
                 "cloth": (236, 236, 236), "mustache": True},
    "Pak Haji Mamat": {"skin": (198, 148, 102), "hair": (214, 214, 214), "hat": "peci",
                       "hatc": (240, 240, 236), "cloth": (240, 240, 236), "top": "kemeja", "glasses": True,
                       "beard": True},
    "Mas Bowo": {"skin": (200, 146, 100), "hair": (30, 26, 28), "hat": "topi", "hatc": (30, 40, 80),
                 "cloth": (40, 60, 110), "top": "seragam", "mustache": True, "jaw": 3},
    "Cak Mat": {"skin": (176, 120, 80), "hair": (30, 26, 28), "hat": "peci", "cloth": (240, 240, 240),
                "stubble": True},
    "Cak Kirun": {"skin": (168, 112, 74), "hair": (30, 24, 24), "hairstyle": "keriting",
                  "cloth": (200, 100, 60), "mustache": True},
    "HRD": {"skin": (230, 186, 142), "hair": (44, 32, 30), "hairstyle": "rapi", "cloth": (60, 70, 90),
            "top": "kemeja", "glasses": True},
    "Petugas": {"skin": (200, 150, 106), "hair": (30, 26, 28), "hat": "topi", "hatc": (40, 60, 110),
                "cloth": (70, 110, 170), "top": "seragam"},
    "Copet Terminal": {"skin": (186, 130, 90), "hair": (40, 30, 26), "hat": "topi", "hatc": (60, 60, 64),
                       "cloth": (90, 90, 96), "top": "jaket", "stubble": True, "blush": False},
    "Bapak": {"skin": (176, 124, 84), "hair": (70, 66, 66), "hairstyle": "rapi", "cloth": (150, 130, 100),
              "top": "kemeja", "mustache": True, "stubble": True, "jaw": 2.8, "blush": False},
    "Arya": {"skin": (196, 146, 100), "hair": (26, 22, 22), "hairstyle": "rapi", "cloth": (70, 110, 180),
             "top": "kemeja", "glasses": True},
    "Fajar": {"skin": (176, 124, 84), "hair": (30, 24, 22), "hairstyle": "jabrik", "cloth": (220, 120, 60),
              "top": "kaos"},
    "Rizky": {"skin": (214, 166, 120), "hair": (50, 34, 26), "hairstyle": "keriting", "cloth": (60, 150, 110),
              "top": "jaket"},
    "Bayu": {"skin": (184, 132, 90), "hair": (30, 24, 22), "hairstyle": "jabrik", "cloth": (230, 90, 60),
             "top": "kaos"},
    "Wulan": {"skin": (204, 152, 108), "hat": "hijab", "hatc": (90, 150, 200), "cloth": (240, 170, 60),
              "face_w": 18},
    "Dinda": {"skin": (218, 166, 120), "hat": "hijab", "hatc": (245, 245, 245), "cloth": (240, 240, 240),
              "top": "seragam", "face_w": 18},
    "Mbak Ayu": {"skin": (196, 140, 96), "hair": (40, 30, 26), "hairstyle": "gondrong", "cloth": (90, 190, 200),
                 "face_w": 18},
    "Rani": {"skin": (232, 186, 142), "hair": (70, 40, 30), "hairstyle": "gondrong", "cloth": (220, 80, 140),
             "face_w": 18},
    "Laras": {"skin": (222, 172, 126), "hat": "hijab", "hatc": (236, 140, 160), "cloth": (250, 196, 120),
              "face_w": 18},
    "Debt Collector": {"skin": (170, 116, 78), "hair": (20, 20, 22), "hairstyle": "pendek", "cloth": (36, 34, 36),
                       "top": "jaket", "mustache": True, "glasses": "hitam", "jaw": 3.1, "blush": False},
    "Pak Sarip": {"skin": (168, 112, 74), "hair": (200, 200, 200), "hat": "caping", "hatc": (214, 186, 110),
                  "cloth": (120, 140, 110), "mustache": True, "stubble": True, "jaw": 2.8},
    "Yusuf": {"skin": (190, 138, 96), "hair": (30, 24, 22), "hairstyle": "pendek", "cloth": (230, 120, 40)},
    "Reza": {"skin": (226, 178, 132), "hair": (30, 24, 24), "hairstyle": "rapi", "cloth": (40, 50, 70),
             "top": "jaket", "face_w": 19},
    "Bagas": {"skin": (206, 152, 106), "hair": (40, 30, 26), "hairstyle": "keriting", "cloth": (250, 196, 120),
              "top": "kaos", "stubble": True},
    "Juragan Harto": {"skin": (190, 140, 100), "hair": (220, 220, 220), "hat": "peci", "hatc": (30, 30, 34),
                      "cloth": (160, 120, 40), "top": "batik", "mustache": True, "jaw": 3.0},
    "Bu Wati": {"skin": (210, 160, 116), "hat": "hijab", "hatc": (200, 180, 210), "cloth": (150, 110, 160),
                "top": "batik", "face_w": 19},
    "Polisi": {"skin": (196, 144, 100), "hair": (24, 20, 20), "hairstyle": "rapi", "hat": "topi",
               "hatc": (60, 46, 34), "cloth": (150, 112, 70), "top": "seragam", "mustache": True, "jaw": 2.9,
               "blush": False},
    "Kang Ujang": {"skin": (196, 140, 96), "hair": (30, 24, 22), "hairstyle": "gondrong",
                   "cloth": (120, 40, 40), "top": "jaket", "mustache": True, "brow_w": 3, "blush": False},
})

FIGHTER_NAMES = {"raka": "Raka", "jali": "Bang Jali", "bowo": "Mas Bowo", "sari": "Sari", "dimas": "Dimas",
                 "ujang": "Kang Ujang", "codet": "Bang Codet", "bogel": "Cak Bogel", "copet": "Copet Terminal", "dc": "Debt Collector"}
VILLAINS = {"Bang Codet", "Kang Ujang", "Cak Bogel", "Copet Terminal", "Debt Collector"}

_cache = {}


def spec_for(name):
    if name in SPECS:
        return SPECS[name]
    import random
    rng = random.Random(name)
    return {"skin": rng.choice([(226, 176, 128), (204, 150, 104), (178, 122, 82)]),
            "hair": rng.choice([(36, 28, 30), (60, 40, 30)]),
            "hairstyle": rng.choice(["pendek", "rapi", "jabrik", "keriting"]),
            "cloth": rng.choice([(200, 70, 70), (70, 120, 200), (90, 160, 100), (220, 180, 70)]),
            "top": rng.choice(["kaos", "kemeja", "jaket"])}


PLAYER_KEY = "Raka"


def set_player_spec(spec):
    """spec None = Raka (cowok); selain itu potret pemain cewek."""
    global PLAYER_KEY
    if spec:
        SPECS["Pemain Cewek"] = spec
        PLAYER_KEY = "Pemain Cewek"
    else:
        PLAYER_KEY = "Raka"


def get(name, expr="normal", scale=1.0, player=None):
    """Potret siap pakai (di-cache). player: nama tokoh pemain (dipetakan ke spesifikasi pemain)."""
    key = (PLAYER_KEY if (player and name == player) else name, expr, scale)
    img = _cache.get(key)
    if img is None:
        base = make(spec_for(key[0]), expr)
        if scale != 1.0:
            base = pygame.transform.scale(base, (int(PW * scale), int(PH * scale)))
        _cache[key] = img = base
    return img


def has(name, player=None):
    return bool(name) and (name == player or name in SPECS or name.startswith("Copet") or True)


_MOOD = [
    ("ketawa", ("hahaha", "hehehe", "hehe", "wkwk", "alhamdulillah", "selamat!", "akhirnya", "wih", "!!")),
    ("marah", ("woi", "angkat kaki", "telat?", "kudu", "rek! mlaku", "uang keamanan", "jangan pulang")),
    ("sedih", ("menangis", "tersedu", "terisak", "nangis", "ampun", "maaf", "dicopet", "gagal", "nggak kuat",
               "belum bisa", "kesulitan", "lapar", "malu")),
    ("kaget", ("hei!", "lho", "copeeet", "?!", "ya ampun", "dompetku")),
    ("senyum", ("terima kasih", "makasih", "bagus", "senang", "bangga", "semangat", "tenang", "selamat datang",
                "doakan", "boleh", "nak", "bro")),
]


import re as _re

_TAG = _re.compile(r"^\s*\[(\w+)(?::(\w+))?\]\s*")
EXPR_OF = {}       # (pembicara, kalimat bersih) -> ekspresi
ITEM_OF = {}       # kalimat bersih -> jenis barang yang diberikan
_EXPR_NAMES = {"senyum": "senyum", "ketawa": "ketawa", "marah": "marah", "sedih": "sedih", "nangis": "sedih",
               "kaget": "kaget", "normal": "normal", "takut": "kaget"}


def tagged(who, msg):
    """Buang tanda di awal kalimat ([senyum], [item:gelang], ...) dan ingat artinya. Kembalikan kalimat bersih."""
    expr = item = None
    while True:
        m = _TAG.match(msg)
        if not m:
            break
        if m.group(1) == "item":
            item = m.group(2)
        elif m.group(1) in _EXPR_NAMES:
            expr = _EXPR_NAMES[m.group(1)]
        msg = msg[m.end():]
    if expr:
        EXPR_OF[(who, msg)] = expr
    if item:
        ITEM_OF[msg] = item
    return msg


ANGRY_WORDS = ("kurang ajar", "durhaka", "diam!", "diam kamu", "jangan ngaku", "numpang", "egois", "tidak tahu diri",
               "menggebrak", "menendang", "utang bapak", "penagih", "kewajibanmu", "harusnya nurut", "terserah!",
               "dipermalukan", "mana uang")


NEUTRAL = ("HRD", "Petugas", "Mandor Herman", "Pak RT", "Mas Bowo", "Cak Kirun", "Mas Teguh", "Dokter Rina",
           "Pak Kades", "Ustadz Hasan", "Copet Terminal")
_NEG = ("jangan ", "nggak ", "ngga ", "gak ", "tidak ", "tak ", "bukan ", "tanpa ", "jgn ")


def _found(t, w):
    """Kata w ada di t dan TIDAK didahului kata penyangkal (jangan malu, nggak gagal, ...)."""
    i = t.find(w)
    while i >= 0:
        before = t[max(0, i - 8):i]
        if not any(before.endswith(n) for n in _NEG):
            return True
        i = t.find(w, i + 1)
    return False


def auto_expr(name, text):
    got = EXPR_OF.get((name, text))
    if got:
        return got
    t = text.lower()
    if any(w in t for w in ANGRY_WORDS):
        return "marah"
    if name in ("Bapak", "Juragan Harto") and "!" in t and "maaf" not in t:
        return "marah"
    for expr, words in _MOOD:
        if expr in ("sedih", "kaget", "marah") and name in NEUTRAL:
            continue
        if any(_found(t, w) for w in words):
            return expr
    if name in VILLAINS:
        return "marah"
    return "normal"


_bg = {}


def frame_bg(w, h, top=(110, 200, 240), bot=(190, 236, 250)):
    key = (w, h, top, bot)
    if key not in _bg:
        s = pygame.Surface((w, h))
        for y in range(h):
            k = y / max(1, h - 1)
            pygame.draw.line(s, tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)), (0, y), (w, y))
        _bg[key] = s
    return _bg[key]


def draw_box(scr, x, bottom, name, expr="normal", player=None, scale=2.0, flip=False,
             bg=((110, 200, 240), (190, 236, 250))):
    """Potret berbingkai; sisi bawah di 'bottom'. Mengembalikan lebar kotak."""
    img = get(name, expr, scale, player)
    if flip:
        img = pygame.transform.flip(img, True, False)
    w, h = img.get_width() + 12, img.get_height() + 8
    y = bottom - h
    pygame.draw.rect(scr, (0, 0, 0), (x - 3, y - 3, w + 6, h + 6), border_radius=10)
    scr.blit(frame_bg(w, h, *bg), (x, y))
    scr.blit(img, (x + 6, y + 8))
    pygame.draw.rect(scr, (250, 240, 215), (x - 1, y - 1, w + 2, h + 2), 4, border_radius=8)
    return w
