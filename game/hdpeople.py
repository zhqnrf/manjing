"""Tokoh HD berkerangka: dari 'look' (sprites.make_look) -> sprite 64x104 detail di pose apa pun.

Kaki di (32, 102), menghadap kanan. Lengan & kaki digambar sebagai kapsul antar sendi,
lalu diberi cahaya, warna bertingkat, garis pemisah, dan outline (mesin Canvas dari hdsprite).
"""
import math
import pygame

from hdsprite import Canvas, ramp

CW, CH = 64, 104
_cache = {}


def _key(lk):
    return tuple((k, tuple(v) if isinstance(v, (list, tuple)) else v) for k, v in sorted(lk.items()))


# ------------------------------------------------------------------ pose (titik sendi)
def rig(pose, frame):
    """Kembalikan dict titik sendi. Koordinat untuk tokoh menghadap kanan."""
    P = {"lean": 0, "bob": 0, "tilt": 0,
         "hipF": (28, 71), "kneeF": (27, 84), "ankF": (26, 96),
         "hipN": (37, 71), "kneeN": (37, 84), "ankN": (38, 96),
         "shF": (19, 45), "elF": (17, 59), "hdF": (18, 72),
         "shN": (45, 45), "elN": (48, 59), "hdN": (48, 72)}
    if pose == "idle":
        P["bob"] = 1 if frame % 2 else 0
    elif pose == "walk":
        sw = [0, 1, 0, -1][frame % 4]
        P["bob"] = -1 if sw else 0
        P["ankN"] = (38 + 9 * sw, 96 - (2 if sw < 0 else 0))
        P["kneeN"] = (38 + 5 * sw + (2 if sw < 0 else 0), 84)
        P["ankF"] = (26 - 9 * sw, 96 - (2 if sw > 0 else 0))
        P["kneeF"] = (27 - 5 * sw + (2 if sw > 0 else 0), 84)
        P["elN"] = (46 - 3 * sw, 57)
        P["hdN"] = (47 - 7 * sw, 69)
        P["elF"] = (20 + 3 * sw, 57)
        P["hdF"] = (21 + 7 * sw, 69)
    elif pose in ("punch", "special"):
        P["lean"] = 3
        P["shN"] = (46, 45)
        P["elN"] = (54, 45)
        P["hdN"] = (62, 45)
        P["elF"] = (26, 55)
        P["hdF"] = (33, 48)
        P["ankF"], P["kneeF"] = (19, 96), (23, 84)
        P["ankN"], P["kneeN"] = (45, 96), (43, 84)
    elif pose == "kick":
        P["lean"] = -3
        P["hipN"], P["kneeN"], P["ankN"] = (37, 71), (49, 72), (60, 70)
        P["ankF"], P["kneeF"] = (27, 96), (28, 84)
        P["elN"], P["hdN"] = (50, 52), (55, 58)
        P["elF"], P["hdF"] = (15, 53), (10, 58)
    elif pose == "block":
        P["bob"] = 2
        P["elN"], P["hdN"] = (51, 52), (49, 33)
        P["elF"], P["hdF"] = (40, 54), (43, 36)
        P["ankF"], P["kneeF"] = (22, 96), (25, 84)
        P["ankN"], P["kneeN"] = (42, 96), (41, 84)
    elif pose == "hurt":
        P["lean"], P["tilt"] = -4, -2
        P["elN"], P["hdN"] = (40, 52), (37, 40)
        P["elF"], P["hdF"] = (15, 50), (10, 42)
        P["ankN"], P["kneeN"] = (41, 96), (40, 84)
        P["ankF"], P["kneeF"] = (22, 96), (24, 84)
    elif pose == "jump":
        P["bob"] = -2
        P["kneeN"], P["ankN"] = (46, 79), (41, 90)
        P["kneeF"], P["ankF"] = (33, 81), (28, 91)
        P["elN"], P["hdN"] = (51, 46), (52, 34)
        P["elF"], P["hdF"] = (24, 44), (25, 33)
    elif pose == "ride":
        P["bob"] = 2
        P["kneeN"], P["ankN"] = (52, 74), (52, 92)
        P["kneeF"], P["ankF"] = (48, 74), (47, 92)
        P["elN"], P["hdN"] = (52, 56), (60, 57)
        P["elF"], P["hdF"] = (36, 56), (46, 56)
    return P


def _mv(p, dx, dy):
    return (p[0] + dx, p[1] + dy)


# ------------------------------------------------------------------ gambar
def render(lk, pose="idle", frame=0):
    c = Canvas(CW, CH)
    skin = lk["skin"]
    hat = lk.get("hat")
    top = lk.get("top", "kaos")
    female = hat == "hijab" or lk.get("style") in ("kuncir",) or lk.get("skirt")
    mats = {"skin": ramp(skin), "hand": ramp(skin), "ear": ramp(skin), "neck": ramp(skin),
            "hair": ramp(lk["hair"]), "shirt": ramp(lk["shirt"]), "sleeve": ramp(lk["shirt"]),
            "pants": ramp(lk["pants"]), "shoe": ramp(lk.get("shoe", (40, 36, 40))),
            "hat": ramp(lk.get("hatc", (40, 150, 80))), "apron": ramp((242, 242, 236)),
            "black": ramp((40, 40, 46)), "visor": ramp((50, 60, 84))}
    P = rig(pose, frame)
    lean, bob = P["lean"], P["bob"]
    up = lambda p: _mv(p, lean, bob)          # badan atas ikut condong & naik-turun
    long_sleeve = top in ("jaket", "seragam", "batik") or hat == "hijab"

    # ---- kaki (jauh dulu)
    skirt = lk.get("skirt") and pose not in ("kick", "ride")
    for side, z in (("F", 2), ("N", 3)):
        hip, knee, ank = P["hip" + side], P["knee" + side], P["ank" + side]
        mat = "pants"
        c.capsule(hip[0], hip[1], knee[0], knee[1], 5.4, mat, z, "thigh" + side, r2=5.0)
        c.capsule(knee[0], knee[1], ank[0], ank[1], 5.0, mat, z + 0.1, "shin" + side, r2=4.4)
        fx = ank[0] + (3 if pose != "kick" or side == "F" else 2)
        if pose == "kick" and side == "N":
            c.ellipse(ank[0] + 2, ank[1], 3.6, 6, "shoe", z + 0.2, "shoe" + side)
        else:
            c.ellipse(fx, ank[1] + 3, 6.8, 3.6, "shoe", z + 0.2, "shoe" + side)
    # ---- lengan jauh
    sh, el, hd = up(P["shF"]), up(P["elF"]), up(P["hdF"])
    c.capsule(sh[0], sh[1], el[0], el[1], 5.0, "sleeve", 2.5, "uarmF", r2=4.4)
    c.capsule(el[0], el[1], hd[0], hd[1], 4.0, "sleeve" if long_sleeve else "skin", 2.4, "farmF", r2=3.6)
    c.ellipse(hd[0], hd[1] + 1, 4.4, 4.6, "hand", 2.45, "handF")
    # ---- badan
    cx = 32 + lean
    c.rbox(cx, 73 + bob, 12, 5, "pants", 3.5, "hip")
    if skirt:
        long = hat == "hijab"
        bot = 99 if long else 88
        c.poly([(cx - 12, 64 + bob), (cx + 12, 64 + bob), (cx + 16, bot), (cx - 16, bot)], "pants", 3.6,
               "skirt", n=(0.1, 0.1, 0.99))
    c.rbox(cx, 57 + bob, 14.5, 15, "shirt", 4, "torso", p=3.0)
    if lk.get("apron"):
        c.rbox(cx + 3, 66 + bob, 9, 12, "apron", 4.3, "apron", p=4)
    c.capsule(cx - 1, 35 + bob, cx, 43 + bob, 4.2, "neck", 4.8, "neck")
    # ---- kepala
    hx, hy = 34 + lean + (P["tilt"]), 21 + bob
    if hat == "hijab":
        c.ellipse(hx - 1, hy, 16, 17, "hat", 5.5, "hijab")
        c.rbox(cx - 1, 44 + bob, 16, 8, "hat", 6.5, "drape", p=2.4)
        c.ellipse(hx + 2, hy + 1, 10.5, 12, "skin", 6, "head", clip=lambda x, y: x > hx - 6 and y > hy - 9)
    else:
        if lk.get("style") in ("gondrong", "kuncir") and hat != "botak":
            c.rbox(hx - 8, hy + 8, 8, 16, "hair", 4.9, "hairback", p=2.4)
        c.ellipse(hx, hy, 14, 15, "skin", 6, "head")
        c.ellipse(hx - 10, hy + 2, 3.2, 4.2, "ear", 6.6, "ear")
        _hair(c, lk, hx, hy)
    _headwear(c, lk, hx, hy)
    # ---- lengan dekat
    sh, el, hd = up(P["shN"]), up(P["elN"]), up(P["hdN"])
    c.capsule(sh[0], sh[1], el[0], el[1], 5.3, "sleeve", 8, "uarmN", r2=4.6)
    c.capsule(el[0], el[1], hd[0], hd[1], 4.2, "sleeve" if long_sleeve else "skin", 8.2, "farmN", r2=3.8)
    fist = 5.4 if pose in ("punch", "special", "block") else 4.7
    c.ellipse(hd[0], hd[1] + 1, fist, fist + 0.2, "hand", 8.4, "handN")

    _face(c, lk, mats, hx, hy, pose, frame)
    _clothes(c, lk, mats, cx, bob, top)
    if pose == "special":
        for k in range(-5, 6):
            c.dot(int(hd[0]) + 6, int(hd[1]) + k, (255, 236, 120))
            c.dot(int(hd[0]) + 7, int(hd[1]) + k // 2, (255, 250, 210))
    from portrait import cel_render
    return cel_render(c, mats)


def _hair(c, lk, hx, hy):
    hat = lk.get("hat")
    if hat == "botak":
        return
    style = lk.get("style", "pendek")
    if style == "keriting":
        for dx in range(-14, 12, 5):
            for dy in (-14, -9, -5):
                if dx * dx / 220 + (dy + 9) ** 2 / 80 < 1.4:
                    c.ellipse(hx + dx, hy + dy, 5, 5, "hair", 7 + dy * 0.01, "hair")
        return
    c.ellipse(hx - 1, hy - 7, 15.5, 10.5, "hair", 7, "hair", clip=lambda x, y: y < hy - 4 or x < hx - 8)
    c.ellipse(hx - 9, hy - 1, 6.5, 10, "hair", 6.9, "hair", clip=lambda x, y: x < hx - 7 and y < hy + 5)
    if style == "jabrik":
        for i, px in enumerate(range(hx - 12, hx + 12, 6)):
            c.poly([(px - 3, hy - 13), (px + 4, hy - 13), (px, hy - 22 - (i % 2) * 3)], "hair", 7.2, "hair",
                   n=(0.1, -0.7, 0.7))
    if style == "kuncir":
        c.ellipse(hx - 16, hy + 2, 4, 8, "hair", 5, "pony")
    if style == "rapi":
        c.line([(hx - 3, hy - 16), (hx - 1, hy - 9)], ramp(lk["hair"])[1])
    for px, tip in ((hx - 5, 4), (hx, 6), (hx + 5, 5), (hx + 10, 6)):
        c.poly([(px - 4, hy - 9), (px + 5, hy - 9), (px + 3, hy - 9 + tip)], "hair", 7.3, "hair",
               n=(0.15, -0.5, 0.85))


def _headwear(c, lk, hx, hy):
    hat = lk.get("hat")
    if hat == "peci":
        c.rbox(hx - 1, hy - 14, 12, 5, "black", 7.6, "peci", p=6)
    elif hat == "topi":
        c.ellipse(hx - 1, hy - 9, 15, 9, "hat", 7.6, "cap", clip=lambda x, y: y < hy - 6)
        c.rbox(hx + 12, hy - 7, 7, 2, "hat", 7.8, "brim", p=3)
    elif hat == "helm":
        c.ellipse(hx - 1, hy - 4, 17, 15, "hat", 7.6, "helm", clip=lambda x, y: y < hy + 2)
        c.rbox(hx + 11, hy, 5, 4, "visor", 7.9, "visor", p=3)


def _face(c, lk, mats, hx, hy, pose, frame):
    sk = mats["skin"]
    D = (34, 22, 26)
    ey = hy + 1
    iris = (84, 54, 38)
    hijab = lk.get("hat") == "hijab"
    ex1, ex2 = hx + 3, hx + 10
    if pose in ("hurt", "ko"):
        for ex in (ex1, ex2 - 1):
            c.line([(ex, ey - 1), (ex + 2, ey + 1)], D)
            c.line([(ex, ey + 1), (ex + 2, ey - 1)], D)
        for x in range(hx + 5, hx + 10):
            c.dot(x, ey + 8, (110, 40, 48))
            c.dot(x, ey + 9, (110, 40, 48))
    else:
        blink = pose == "idle" and frame % 4 == 3
        for ex, w in ((ex1, 5), (ex2, 3)):
            if blink:
                c.line([(ex, ey + 1), (ex + w - 1, ey + 1)], D)
                continue
            for i in range(w):
                for j in range(3):
                    c.dot(ex + i, ey - 1 + j, (250, 250, 246))
            for j in range(3):
                c.dot(ex + w - 2, ey - 1 + j, iris)
                c.dot(ex + w - 1, ey - 1 + j, iris)
            c.dot(ex + w - 1, ey, (20, 12, 14))
            c.dot(ex + w - 2, ey + 1, (20, 12, 14))
            c.dot(ex + w - 2, ey - 1, (255, 255, 255))
            c.line([(ex - 1, ey - 2), (ex + w, ey - 2)], D)
            c.line([(ex, ey - 3), (ex + w - 1, ey - 3)], D)
        brow = ramp(lk["hair"])[1] if lk.get("hat") != "botak" else sk[0]
        mood = lk.get("mood")
        angry = pose in ("punch", "kick", "special", "block") or mood == "marah"
        lip = (110, 40, 48)
        if mood == "marah":
            for k in range(2):                       # alis tebal menukik, mata melotot, mulut membentak
                c.line([(ex1 - 2, ey - 5 + k), (ex1 + 5, ey - 2 + k)], D)
                c.line([(ex2 - 1, ey - 2 + k), (ex2 + 3, ey - 5 + k)], D)
            for x in range(hx + 4, hx + 11):
                for y in range(ey + 8, ey + 12):
                    c.dot(x, y, (70, 20, 26))
            for x in range(hx + 5, hx + 10):
                c.dot(x, ey + 8, (250, 250, 246))
            for dx in range(3):
                c.dot(hx + 2 + dx, ey + 5, (220, 90, 80))
                c.dot(hx + 2 + dx, ey + 6, (220, 90, 80))
        elif mood == "sedih":
            for k in range(2):                       # alis bagian dalam naik, mulut turun
                c.line([(ex1 - 1, ey - 4 + k), (ex1 + 4, ey - 7 + k)], brow)
                c.line([(ex2, ey - 7 + k), (ex2 + 3, ey - 4 + k)], brow)
            c.line([(hx + 5, ey + 10), (hx + 6, ey + 9), (hx + 9, ey + 9), (hx + 10, ey + 10)], lip)
        elif mood == "takut":
            for k in range(2):
                c.line([(ex1 - 1, ey - 7 + k), (ex1 + 4, ey - 7 + k)], brow)
                c.line([(ex2, ey - 7 + k), (ex2 + 3, ey - 7 + k)], brow)
            for x in range(hx + 6, hx + 9):
                for y in range(ey + 8, ey + 11):
                    c.dot(x, y, (90, 30, 36))
        elif angry:
            c.line([(ex1 - 1, ey - 5), (ex1 + 3, ey - 3)], brow)
            c.line([(ex2, ey - 3), (ex2 + 2, ey - 5)], brow)
            c.line([(hx + 5, ey + 8), (hx + 9, ey + 8)], (110, 40, 48))
        else:
            for k in range(2):
                c.line([(ex1 - 1, ey - 5 + k), (ex1 + 1, ey - 6 + k), (ex1 + 5, ey - 6 + k)], brow)
                c.line([(ex2, ey - 6 + k), (ex2 + 3, ey - 5 + k)], brow)
            c.line([(hx + 4, ey + 8), (hx + 5, ey + 9), (hx + 10, ey + 9), (hx + 11, ey + 8)], (120, 50, 52))
            c.line([(hx + 6, ey + 10), (hx + 9, ey + 10)], (226, 120, 120))
    c.dot(hx + 13, ey + 3, sk[3])
    c.dot(hx + 14, ey + 4, sk[2])
    c.dot(hx + 13, ey + 5, sk[1])
    c.dot(hx + 3, ey + 5, (232, 148, 122))
    c.dot(hx + 4, ey + 5, (232, 148, 122))
    if not hijab:
        c.dot(hx - 10, hy + 2, sk[1])
        c.dot(hx - 10, hy + 3, sk[1])
    if lk.get("mustache"):
        c.line([(hx + 4, ey + 7), (hx + 11, ey + 7)], mats["hair"][1])
    if lk.get("scar"):
        for k in range(6):
            c.dot(hx + 9, ey - 5 + k, (170, 64, 64))
        c.line([(hx + 7, ey - 3), (hx + 11, ey - 3)], (170, 64, 64))
    if lk.get("glasses"):
        g = (36, 36, 44)
        c.line([(ex1 - 2, ey - 2), (ex1 + 4, ey - 2), (ex1 + 4, ey + 2), (ex1 - 2, ey + 2), (ex1 - 2, ey - 2)], g)
        c.line([(ex1 + 4, ey - 1), (ex2 + 2, ey - 1)], g)
        c.line([(hx - 9, ey - 1), (ex1 - 2, ey - 1)], g)


def _clothes(c, lk, mats, cx, bob, top):
    sh = mats["shirt"]
    tb = 42 + bob
    if top in ("kemeja", "seragam"):
        c.line([(cx - 3, tb), (cx, tb + 4), (cx + 4, tb)], sh[1])
        c.line([(cx - 4, tb - 1), (cx - 1, tb + 3)], sh[4])
        for yy in range(tb + 7, tb + 26, 5):
            c.dot(cx, yy, sh[1])
    elif top == "kaos":
        c.line([(cx - 3, tb), (cx + 1, tb + 2), (cx + 4, tb)], sh[1])
    elif top == "jaket":
        c.line([(cx + 1, tb + 2), (cx + 1, tb + 27)], (214, 214, 218))
        c.line([(cx - 4, tb), (cx + 1, tb + 6)], sh[1])
    elif top == "batik":
        for y in range(tb + 3, tb + 28, 4):
            for x in range(cx - 11 + (y // 4) % 2 * 2, cx + 12, 4):
                if c.mat[y][x] == "shirt":
                    c.dot(x, y, sh[4])
                    c.dot(x + 1, y + 1, (220, 176, 90))
    elif top == "belang":
        for y in range(tb + 4, tb + 26, 4):
            for x in range(cx - 12, cx + 13):
                if c.mat[y][x] == "shirt":
                    c.dot(x, y, sh[4])
    if top == "seragam":
        c.line([(cx + 4, tb + 8), (cx + 8, tb + 8), (cx + 8, tb + 11), (cx + 4, tb + 11)], sh[1])
        c.dot(cx - 7, tb + 8, (236, 200, 80))
        c.dot(cx - 6, tb + 8, (236, 200, 80))
    c.dot(cx + 1, 70 + bob, (226, 196, 96))


def person(lk, pose="idle", frame=0, facing=1):
    if pose == "walk":
        frame %= 4
    elif pose == "idle":
        frame %= 4
    else:
        frame = 0
    key = (_key(lk), pose, frame, facing)
    img = _cache.get(key)
    if img is None:
        if facing < 0:
            img = pygame.transform.flip(person(lk, pose, frame, 1), True, False)
        elif pose == "ko":
            img = pygame.transform.rotate(render(lk, "hurt", 0), 90)
        else:
            import cachegambar                            # HP: pakai gambar yang sudah dibuat sebelumnya
            img = cachegambar.ambil_atau(key, lambda: render(lk, pose, frame))
        _cache[key] = img
    return img


# ====================================================================== tampak depan & belakang
def render_fb(lk, view="front", frame=0, walking=False):
    """Tokoh menghadap kamera (front) atau membelakangi (back). Kaki di (32, 102)."""
    c = Canvas(CW, CH)
    skin = lk["skin"]
    hat = lk.get("hat")
    top = lk.get("top", "kaos")
    mats = {"skin": ramp(skin), "hand": ramp(skin), "ear": ramp(skin), "neck": ramp(skin),
            "hair": ramp(lk["hair"]), "shirt": ramp(lk["shirt"]), "sleeve": ramp(lk["shirt"]),
            "pants": ramp(lk["pants"]), "shoe": ramp(lk.get("shoe", (40, 36, 40))),
            "hat": ramp(lk.get("hatc", (40, 150, 80))), "apron": ramp((242, 242, 236)),
            "black": ramp((40, 40, 46)), "visor": ramp((50, 60, 84))}
    long_sleeve = top in ("jaket", "seragam", "batik") or hat == "hijab"
    sw = [0, 1, 0, -1][frame % 4] if walking else 0
    bob = -1 if sw else (1 if (not walking and frame % 2) else 0)
    back = view == "back"
    for side, x in ((-1, 27), (1, 37)):
        lift = 3 if (sw == side) else 0
        c.capsule(x, 71, x, 84 - lift, 5.4, "pants", 2, "thigh%d" % side, r2=5.0)
        c.capsule(x, 84 - lift, x + side * 0.5, 96 - lift, 5.0, "pants", 2.1, "shin%d" % side, r2=4.4)
        c.ellipse(x + side * 0.5, 99 - lift, 5.6, 3.6, "shoe", 2.3, "shoe%d" % side)
    if lk.get("skirt"):
        bot = 99 if hat == "hijab" else 88
        c.poly([(20, 64 + bob), (44, 64 + bob), (48, bot), (16, bot)], "pants", 3.6, "skirt", n=(0, 0.1, 0.99))
    c.rbox(32, 73 + bob, 12, 5, "pants", 3.5, "hip")
    c.rbox(32, 57 + bob, 14.5, 15, "shirt", 4, "torso", p=3.0)
    if lk.get("apron") and not back:
        c.rbox(32, 66 + bob, 10, 12, "apron", 4.3, "apron", p=4)
    for side, sx in ((-1, 18), (1, 46)):
        swing = -sw * side * 3
        el = (sx + side * 1.5, 59 + bob)
        hd = (sx + side * 1.0, 71 + bob + swing)
        c.capsule(sx, 46 + bob, el[0], el[1], 5.0, "sleeve", 4.5, "uarm%d" % side, r2=4.4)
        c.capsule(el[0], el[1], hd[0], hd[1], 4.0, "sleeve" if long_sleeve else "skin", 4.6, "farm%d" % side,
                  r2=3.6)
        c.ellipse(hd[0], hd[1] + 1, 4.4, 4.6, "hand", 4.7, "hand%d" % side)
    c.capsule(32, 35 + bob, 32, 43 + bob, 4.2, "neck", 4.8, "neck")
    hx, hy = 32, 21 + bob
    if hat == "hijab":
        c.ellipse(hx, hy, 17, 18, "hat", 5.5, "hijab")
        c.rbox(32, 44 + bob, 18, 8, "hat", 6.5, "drape", p=2.4)
        if not back:
            c.ellipse(hx, hy + 2, 10.5, 12, "skin", 6, "head", clip=lambda x, y: y > hy - 9)
    else:
        c.ellipse(hx - 14, hy + 2, 3.2, 4.4, "ear", 5.8, "earL")
        c.ellipse(hx + 14, hy + 2, 3.2, 4.4, "ear", 5.8, "earR")
        c.ellipse(hx, hy, 14, 15, "skin", 6, "head")
        if hat != "botak":
            style = lk.get("style", "pendek")
            if back:
                c.ellipse(hx, hy - 2, 15.5, 15, "hair", 7, "hair", clip=lambda x, y: y < hy + 8)
                if style in ("gondrong", "kuncir"):
                    c.rbox(hx, hy + 12, 11, 12, "hair", 7.1, "hair", p=2.4)
            else:
                c.ellipse(hx, hy - 7, 15.5, 10.5, "hair", 7, "hair", clip=lambda x, y: y < hy - 3)
                c.rbox(hx - 13, hy - 1, 3, 7, "hair", 6.9, "hair", p=3)
                c.rbox(hx + 13, hy - 1, 3, 7, "hair", 6.9, "hair", p=3)
                if style in ("gondrong", "kuncir"):
                    c.rbox(hx - 14, hy + 8, 3.5, 12, "hair", 5.9, "hairL", p=2.4)
                    c.rbox(hx + 14, hy + 8, 3.5, 12, "hair", 5.9, "hairR", p=2.4)
                for px, tip in ((hx - 10, 5), (hx - 4, 7), (hx + 2, 6), (hx + 8, 5)):
                    c.poly([(px - 3, hy - 9), (px + 6, hy - 9), (px + 2, hy - 9 + tip)], "hair", 7.3, "hair",
                           n=(0, -0.5, 0.86))
            if style == "jabrik":
                for i, px in enumerate(range(hx - 12, hx + 14, 6)):
                    c.poly([(px - 3, hy - 13), (px + 4, hy - 13), (px, hy - 22 - (i % 2) * 3)], "hair", 7.2,
                           "hair", n=(0, -0.7, 0.7))
    if hat == "peci":
        c.rbox(hx, hy - 14, 13, 5, "black", 7.6, "peci", p=6)
    elif hat == "topi":
        c.ellipse(hx, hy - 9, 15.5, 9, "hat", 7.6, "cap", clip=lambda x, y: y < hy - 6)
        if not back:
            c.rbox(hx, hy - 5, 13, 2.5, "hat", 7.8, "brim", p=3)
    elif hat == "helm":
        c.ellipse(hx, hy - 4, 17.5, 15, "hat", 7.6, "helm", clip=lambda x, y: y < hy + 2)
        if not back:
            c.rbox(hx, hy - 1, 11, 3.5, "visor", 7.9, "visor", p=3)
    if not back:
        D = (34, 22, 26)
        ey = hy + 1
        iris = (84, 54, 38)
        blink = (not walking) and frame % 4 == 3
        for ex in (hx - 8, hx + 4):
            if blink:
                c.line([(ex, ey + 1), (ex + 4, ey + 1)], D)
                continue
            for i in range(5):
                for j in range(3):
                    c.dot(ex + i, ey - 1 + j, (250, 250, 246))
            for i in (1, 2, 3):
                for j in range(3):
                    c.dot(ex + i, ey - 1 + j, iris)
            c.dot(ex + 2, ey, (20, 12, 14))
            c.dot(ex + 2, ey + 1, (20, 12, 14))
            c.dot(ex + 1, ey - 1, (255, 255, 255))
            c.line([(ex - 1, ey - 2), (ex + 5, ey - 2)], D)
            brow = ramp(lk["hair"])[1] if hat != "botak" else mats["skin"][0]
            mood = lk.get("mood")
            inner_right = ex < hx               # mata kiri: ujung dalam di kanan
            for k in range(2):
                if mood in ("marah", "sedih"):
                    hi, lo = (ey - 7 + k, ey - 4 + k) if mood == "sedih" else (ey - 6 + k, ey - 2 + k)
                    if (mood == "marah") == inner_right:
                        c.line([(ex - 1, hi), (ex + 5, lo)], brow)
                    else:
                        c.line([(ex - 1, lo), (ex + 5, hi)], brow)
                elif mood == "takut":
                    c.line([(ex - 1, ey - 7 + k), (ex + 5, ey - 7 + k)], brow)
                else:
                    c.line([(ex - 1, ey - 5 + k), (ex + 5, ey - 5 + k)], brow)
        sk = mats["skin"]
        c.dot(hx, ey + 4, sk[1])
        c.dot(hx, ey + 5, sk[1])
        c.dot(hx + 1, ey + 5, sk[0])
        mood = lk.get("mood")
        if mood == "marah":
            for x in range(hx - 3, hx + 4):
                for y in range(ey + 8, ey + 12):
                    c.dot(x, y, (70, 20, 26))
            for x in range(hx - 2, hx + 3):
                c.dot(x, ey + 8, (250, 250, 246))
        elif mood == "sedih":
            c.line([(hx - 2, ey + 10), (hx - 1, ey + 9), (hx + 1, ey + 9), (hx + 2, ey + 10)], (110, 40, 48))
        elif mood == "takut":
            for x in range(hx - 1, hx + 2):
                for y in range(ey + 8, ey + 11):
                    c.dot(x, y, (90, 30, 36))
        else:
            c.line([(hx - 3, ey + 8), (hx - 2, ey + 9), (hx + 2, ey + 9), (hx + 3, ey + 8)], (120, 50, 52))
        if mood == "marah":
            for bx in (hx - 9, hx + 7):
                for d in range(3):
                    c.dot(bx + d - 1, ey + 6, (220, 90, 80))
        for bx in (hx - 9, hx + 7):
            c.dot(bx, ey + 5, (232, 148, 122))
            c.dot(bx + 1, ey + 5, (232, 148, 122))
        if lk.get("mustache"):
            c.line([(hx - 4, ey + 7), (hx + 4, ey + 7)], mats["hair"][1])
        if lk.get("glasses"):
            g = (36, 36, 44)
            for ex in (hx - 8, hx + 4):
                c.line([(ex - 1, ey - 2), (ex + 5, ey - 2), (ex + 5, ey + 2), (ex - 1, ey + 2), (ex - 1, ey - 2)], g)
        _clothes(c, lk, mats, 32, bob, top)
    from portrait import cel_render
    return cel_render(c, mats)


def person_view(lk, direction, frame, walking):
    """direction: atas/bawah/kiri/kanan (untuk dunia terbuka)."""
    if direction in ("kiri", "kanan"):
        return person(lk, "walk" if walking else "idle", frame, 1 if direction == "kanan" else -1)
    view = "back" if direction == "atas" else "front"
    f = frame % 4
    key = (_key(lk), "fb", view, f, walking)
    img = _cache.get(key)
    if img is None:
        import cachegambar
        img = cachegambar.ambil_atau(key, lambda: render_fb(lk, view, f, walking))
        _cache[key] = img
    return img
