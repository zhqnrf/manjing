"""Gambar pixel art dibuat dari kode (tanpa file aset).

Orang digambar di kanvas 32x48 dengan bayangan, highlight, wajah 3/4, berbagai gaya
rambut & baju, lalu diberi outline gelap otomatis supaya rapi seperti pixel art game.
Kaki berada di (16, 47).
"""
import random
import pygame

_cache = {}
OUT = (30, 22, 28)
CW, CH = 32, 48


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def make_look(skin=(224, 172, 125), hair=(30, 25, 25), shirt=(70, 120, 200),
              pants=(50, 50, 70), shoe=(35, 30, 30), hat=None, hatc=(40, 150, 80),
              scar=False, apron=False, style="pendek", top="kaos", glasses=False,
              mustache=False, skirt=False):
    return {"skin": skin, "hair": hair, "shirt": shirt, "pants": pants, "shoe": shoe,
            "hat": hat, "hatc": hatc, "scar": scar, "apron": apron, "style": style,
            "top": top, "glasses": glasses, "mustache": mustache, "skirt": skirt}


def look_key(lk):
    return tuple((k, tuple(v) if isinstance(v, (list, tuple)) else v) for k, v in sorted(lk.items()))


SKINS = [(240, 196, 152), (226, 176, 128), (204, 148, 102), (176, 120, 80), (146, 98, 64)]
SHIRTS = [(205, 62, 62), (62, 130, 205), (240, 200, 62), (90, 172, 92), (232, 232, 228),
          (150, 92, 182), (240, 142, 62), (66, 66, 72), (112, 200, 200), (200, 120, 150)]
PANTS = [(42, 44, 66), (62, 66, 96), (96, 74, 52), (34, 34, 38), (72, 94, 126), (110, 100, 80)]
HAIRS = [(32, 26, 26), (22, 22, 26), (74, 48, 32), (52, 36, 28)]
HATS = [None, None, None, None, "peci", "hijab", "topi", "helm"]
STYLES = ["pendek", "pendek", "rapi", "jabrik", "keriting", "gondrong"]
TOPS = ["kaos", "kaos", "kemeja", "jaket", "batik", "belang"]


_POOL = []


def look_pool():
    if not _POOL:
        r = random.Random(2024)
        for _ in range(16):
            _POOL.append(_gen_look(r))
    return _POOL


def random_look(rng=random):
    return rng.choice(look_pool())


def _gen_look(rng):
    hat = rng.choice(HATS)
    female = hat == "hijab" or rng.random() < 0.3
    style = rng.choice(["kuncir", "gondrong"]) if female and hat != "hijab" else rng.choice(STYLES)
    return make_look(skin=rng.choice(SKINS), shirt=rng.choice(SHIRTS), pants=rng.choice(PANTS),
                     hat=hat, hatc=rng.choice(SHIRTS), hair=rng.choice(HAIRS), style=style,
                     top=rng.choice(TOPS), glasses=rng.random() < 0.12,
                     mustache=(not female) and rng.random() < 0.15,
                     skirt=female and rng.random() < 0.5)


def outline(s, col=OUT):
    m = pygame.mask.from_surface(s, 1)
    ms = m.to_surface(setcolor=(*col, 255), unsetcolor=(0, 0, 0, 0))
    out = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out.blit(ms, (dx, dy))
    out.blit(s, (0, 0))
    return out


class _Pen:
    def __init__(self, s):
        self.s = s
        self.ox = 0
        self.oy = 0

    def r(self, c, x, y, w=1, h=1):
        pygame.draw.rect(self.s, c, (x + self.ox, y + self.oy, w, h))

    def clear(self, x, y):
        xx, yy = x + self.ox, y + self.oy
        if 0 <= xx < CW and 0 <= yy < CH:
            self.s.set_at((xx, yy), (0, 0, 0, 0))


def _legs(p, lk, pose, frame):
    pants, pa_d, pa_l = lk["pants"], shade(lk["pants"], -28), shade(lk["pants"], 18)
    shoe, shoe_l = lk["shoe"], shade(lk["shoe"], 45)

    def leg(x, top, ln, near=True, lift=0):
        c = pants if near else pa_d
        p.r(c, x, top, 4, ln - lift)
        p.r(pa_d if near else shade(pants, -45), x, top, 1, ln - lift)
        if near:
            p.r(pa_l, x + 2, top + 1, 1, ln - 3 - lift)
        sy = top + ln - lift
        p.r(shoe, x, sy, 5, 2)
        p.r(shoe_l, x + 1, sy, 3, 1)

    if pose == "walk":
        f = frame % 4
        if f == 0:
            leg(13, 35, 10, False)
            leg(15, 35, 10)
        elif f == 1:
            leg(10, 35, 10, False, 1)
            leg(18, 35, 10)
        elif f == 2:
            leg(15, 35, 10, False)
            leg(13, 35, 10)
        else:
            leg(18, 35, 10, False)
            leg(10, 35, 10, True, 1)
    elif pose in ("punch", "special"):
        leg(10, 35, 10, False)
        leg(19, 35, 10)
    elif pose == "kick":
        leg(12, 35, 10, False)
        p.r(pants, 16, 34, 6, 4)
        p.r(pants, 21, 33, 8, 4)
        p.r(pa_d, 16, 37, 13, 1)
        p.r(shoe, 28, 31, 3, 7)
        p.r(shoe_l, 29, 32, 1, 4)
    elif pose == "jump":
        leg(12, 34, 8, False)
        p.r(pants, 16, 34, 5, 4)
        p.r(pants, 19, 37, 4, 5)
        p.r(pa_d, 19, 37, 1, 5)
        p.r(shoe, 19, 42, 5, 2)
    elif pose == "ride":
        p.r(pants, 13, 35, 10, 4)
        p.r(pa_d, 13, 38, 10, 1)
        p.r(pants, 20, 38, 4, 6)
        p.r(shoe, 20, 44, 6, 2)
    else:
        leg(12, 35, 10, False)
        leg(16, 35, 10)
    if lk.get("skirt") and pose not in ("kick", "ride"):
        sk = lk["pants"]
        p.r(sk, 10, 33, 12, 7)
        p.r(shade(sk, -30), 10, 39, 12, 1)
        p.r(shade(sk, 20), 18, 34, 1, 5)


def _back_arm(p, lk, pose, frame):
    sh_d = shade(lk["shirt"], -45)
    sk_d = shade(lk["skin"], -40)
    if pose in ("block", "ride", "hurt", "kick"):
        return
    sw = 0
    if pose == "walk":
        sw = [0, -2, 0, 2][frame % 4]
    if pose in ("punch", "special"):
        p.r(sh_d, 10, 24, 3, 4)
        p.r(sk_d, 12, 27, 4, 2)
        return
    if pose == "jump":
        p.r(sh_d, 10, 23, 2, 4)
        p.r(sk_d, 8, 20, 2, 4)
        return
    p.r(sh_d, 9 + sw, 24, 3, 4)
    p.r(sk_d, 9 + sw, 28, 3, 4)
    p.r(shade(lk["skin"], -55), 9 + sw, 32, 3, 1)


def _torso(p, lk, pose):
    shirt = lk["shirt"]
    sh_d, sh_l, sh_dd = shade(shirt, -38), shade(shirt, 28), shade(shirt, -60)
    p.r(shirt, 11, 23, 10, 12)
    p.clear(11, 23)
    p.clear(20, 23)
    p.r(sh_d, 11, 24, 2, 11)
    p.r(sh_d, 11, 33, 10, 2)
    p.r(sh_l, 18, 25, 1, 7)
    top = lk.get("top", "kaos")
    skin = lk["skin"]
    if top == "kaos":
        p.r(shade(skin, -20), 15, 23, 4, 1)
    elif top == "kemeja":
        p.r(shade(shirt, 45), 14, 23, 2, 2)
        p.r(shade(shirt, 45), 18, 23, 2, 2)
        p.r(skin, 16, 23, 2, 1)
        for y in range(25, 33, 2):
            p.r(sh_dd, 17, y)
    elif top == "jaket":
        p.r(sh_dd, 13, 23, 7, 1)
        p.r((210, 210, 210), 17, 24, 1, 10)
        p.r(sh_dd, 14, 28, 2, 1)
    elif top == "seragam":
        p.r(sh_dd, 18, 26, 2, 2)
        p.r((240, 210, 80), 13, 26, 1, 2)
        p.r(sh_dd, 11, 23, 3, 1)
        p.r(sh_dd, 18, 23, 3, 1)
        p.r((30, 30, 30), 11, 32, 10, 1)
    elif top == "batik":
        for y in range(24, 33):
            for x in range(12, 21):
                if (x * 3 + y * 2) % 5 == 0:
                    p.r(sh_dd, x, y)
                elif (x + y * 3) % 7 == 0:
                    p.r(shade(shirt, 50), x, y)
    elif top == "belang":
        for y in range(25, 33, 3):
            p.r(shade(shirt, 55), 12, y, 9, 1)
    if lk.get("apron"):
        p.r((242, 242, 238), 13, 26, 7, 12)
        p.r((205, 205, 200), 13, 37, 7, 1)
        p.r((242, 242, 238), 14, 23, 1, 3)
        p.r((242, 242, 238), 18, 23, 1, 3)


def _head(p, lk, pose, frame):
    skin = lk["skin"]
    sk_d, sk_dd, sk_l = shade(skin, -30), shade(skin, -60), shade(skin, 20)
    # bentuk kepala bulat
    p.r(skin, 11, 9, 10, 1)
    p.r(skin, 10, 10, 12, 10)
    p.r(skin, 11, 20, 10, 1)
    p.r(sk_d, 10, 11, 2, 9)
    p.r(sk_d, 12, 20, 8, 1)
    p.r(sk_l, 19, 17, 1, 1)
    p.r(sk_d, 15, 21, 3, 2)           # leher
    p.r(sk_d, 13, 14, 2, 3)           # telinga
    p.r(sk_dd, 13, 15, 1, 1)
    white, pupil = (245, 245, 240), (28, 24, 34)
    brow = shade(lk["hair"], 10) if lk.get("hat") != "botak" else sk_dd
    mouth = (150, 70, 70)
    if pose == "hurt" or pose == "ko":
        p.r(pupil, 16, 14)
        p.r(pupil, 17, 15)
        p.r(pupil, 16, 16)
        p.r(pupil, 20, 14)
        p.r(pupil, 21, 15)
        p.r((110, 40, 40), 17, 18, 3, 2)
    else:
        blink = pose == "idle" and frame == 3
        if blink:
            p.r(pupil, 16, 15, 2, 1)
            p.r(pupil, 20, 15, 2, 1)
        else:
            p.r(white, 16, 14, 1, 2)
            p.r(pupil, 17, 14, 1, 2)
            p.r(white, 20, 14, 1, 2)
            p.r(pupil, 21, 14, 1, 2)
        angry = pose in ("punch", "kick", "special", "block")
        if angry:
            p.r(brow, 16, 12)
            p.r(brow, 17, 13)
            p.r(brow, 21, 12)
            p.r(brow, 20, 13)
            p.r(mouth, 17, 18, 3, 1)
        else:
            p.r(brow, 16, 12, 2, 1)
            p.r(brow, 20, 12, 2, 1)
            p.r(mouth, 18, 18, 2, 1)
            p.r(sk_dd, 17, 18)
    p.r(sk_d, 19, 16, 1, 1)           # hidung
    if lk.get("mustache"):
        p.r(lk["hair"], 17, 17, 4, 1)
    if lk.get("scar"):
        p.r((170, 60, 60), 19, 10, 1, 5)
        p.r((170, 60, 60), 18, 12, 3, 1)
    if lk.get("glasses"):
        g = (40, 40, 50)
        p.r(g, 15, 13, 4, 1)
        p.r(g, 15, 16, 4, 1)
        p.r(g, 19, 13, 3, 1)
        p.r(g, 19, 16, 3, 1)
        p.r(g, 14, 14, 1, 2)


def _hair(p, lk):
    hat = lk.get("hat")
    hair = lk["hair"]
    ha_d, ha_l = shade(hair, -22), shade(hair, 40)
    hatc = lk.get("hatc", (40, 150, 80))
    hc_d, hc_l = shade(hatc, -40), shade(hatc, 35)
    if hat == "hijab":
        p.r(hatc, 10, 7, 12, 5)
        p.r(hatc, 9, 9, 6, 14)
        p.r(hatc, 21, 10, 2, 11)
        p.r(hatc, 10, 20, 13, 3)
        p.clear(10, 7)
        p.clear(21, 7)
        p.r(hc_l, 14, 8, 5, 1)
        p.r(hc_d, 9, 12, 1, 10)
        p.r(hc_d, 12, 14, 1, 7)
        p.r(hatc, 15, 11, 6, 1)
        return
    if hat == "botak":
        p.r(shade(lk["skin"], 30), 14, 10, 3, 1)
        return
    if hat == "helm":
        p.r(hatc, 9, 5, 14, 9)
        p.clear(9, 5)
        p.clear(22, 5)
        p.r(hc_d, 9, 11, 14, 2)
        p.r((235, 235, 235), 11, 7, 8, 1)
        p.r((45, 55, 75), 18, 9, 5, 4)
        p.r((160, 190, 220), 20, 10, 2, 1)
        p.r((40, 40, 40), 13, 14, 1, 6)
        return
    style = lk.get("style", "pendek")
    if style == "keriting":
        p.r(hair, 9, 5, 14, 7)
        for x in (9, 12, 15, 18, 21):
            p.r(hair, x, 4, 2, 1)
        p.r(hair, 8, 8, 5, 8)
        p.r(ha_l, 12, 6, 2, 1)
        p.r(ha_l, 17, 5, 2, 1)
        p.r(ha_d, 9, 11, 3, 5)
    else:
        p.r(hair, 11, 7, 10, 3)
        p.r(hair, 10, 8, 12, 3)
        p.r(hair, 10, 11, 4, 5)
        p.r(hair, 14, 10, 8, 2)
        p.clear(16 - 0, 11)
        p.r(ha_l, 13, 8, 5, 1)
        p.r(ha_d, 10, 13, 2, 3)
        if style == "rapi":
            p.r(ha_d, 15, 7, 1, 3)
            p.r(hair, 19, 11, 3, 1)
        elif style == "jabrik":
            for x, y in ((11, 6), (12, 5), (14, 6), (15, 4), (17, 6), (18, 5), (20, 6), (21, 7)):
                p.r(hair, x, y)
        elif style == "gondrong":
            p.r(hair, 9, 11, 5, 13)
            p.r(ha_d, 9, 14, 2, 10)
        elif style == "kuncir":
            p.r(hair, 9, 11, 4, 3)
            p.r(hair, 6, 12, 4, 8)
            p.r(ha_d, 6, 15, 2, 5)
            p.r(shade(lk["shirt"], 40), 9, 12, 1, 2)
    if hat == "peci":
        p.r((32, 32, 38), 11, 5, 10, 4)
        p.r((70, 70, 80), 12, 5, 8, 1)
        p.r((200, 170, 60), 11, 8, 10, 1)
    elif hat == "topi":
        p.r(hatc, 10, 6, 12, 4)
        p.clear(10, 6)
        p.r(hc_l, 12, 6, 5, 1)
        p.r(hc_d, 19, 9, 6, 2)
        p.r(hc_d, 15, 5, 2, 1)


def _front_arm(p, lk, pose, frame):
    shirt, skin = lk["shirt"], lk["skin"]
    sh_d = shade(shirt, -35)
    sk_d = shade(skin, -28)
    if pose in ("punch", "special"):
        p.r(shirt, 18, 24, 4, 3)
        p.r(sh_d, 18, 26, 4, 1)
        p.r(skin, 22, 24, 5, 3)
        p.r(sk_d, 22, 26, 5, 1)
        p.r(skin, 26, 23, 4, 5)
        p.r(sk_d, 26, 27, 4, 1)
        p.r(sk_d, 29, 24, 1, 3)
        if pose == "special":
            p.r((255, 230, 90), 30, 22, 2, 7)
            p.r((255, 250, 200), 31, 24, 1, 3)
        return
    if pose == "block":
        p.r(shirt, 16, 23, 3, 3)
        p.r(skin, 19, 13, 3, 11)
        p.r(sk_d, 19, 13, 1, 11)
        p.r(skin, 19, 10, 4, 4)
        p.r(sk_d, 19, 12, 4, 1)
        return
    if pose == "hurt":
        p.r(shirt, 13, 22, 3, 3)
        p.r(skin, 12, 17, 3, 5)
        p.r(sk_d, 12, 17, 1, 5)
        return
    if pose == "kick":
        p.r(shirt, 16, 24, 4, 3)
        p.r(skin, 20, 25, 4, 2)
        p.r(skin, 23, 24, 2, 3)
        return
    if pose == "jump":
        p.r(shirt, 16, 22, 3, 4)
        p.r(skin, 18, 18, 3, 4)
        p.r(skin, 18, 16, 3, 2)
        return
    if pose == "ride":
        p.r(shirt, 16, 25, 4, 3)
        p.r(skin, 20, 27, 5, 2)
        p.r(sk_d, 24, 26, 2, 3)
        return
    sw = [0, 2, 0, -2][frame % 4] if pose == "walk" else 0
    ax = 18 + sw
    p.r(OUT, ax - 1, 25, 1, 3)
    p.r(shirt, ax, 24, 3, 4)
    p.r(sh_d, ax, 27, 3, 1)
    p.r(skin, ax, 28, 3, 4)
    p.r(sk_d, ax, 28, 1, 4)
    p.r(sk_d, ax, 32, 3, 1)


def _render(lk, pose, frame):
    s = pygame.Surface((CW, CH), pygame.SRCALPHA)
    p = _Pen(s)
    _legs(p, lk, pose, frame)
    ux = {"punch": 2, "special": 2, "kick": -1, "hurt": -2, "ride": 1}.get(pose, 0)
    uy = 0
    if pose == "idle" and frame % 2:
        uy = 1
    elif pose == "walk" and frame % 2:
        uy = -1
    elif pose == "hurt":
        uy = 1
    elif pose == "ride":
        uy = 1
    elif pose == "jump":
        uy = -1
    p.ox, p.oy = ux, uy
    _back_arm(p, lk, pose, frame)
    _torso(p, lk, pose)
    hx = -1 if pose == "hurt" else 0
    p.ox += hx
    _head(p, lk, pose, frame)
    _hair(p, lk)
    p.ox -= hx
    _front_arm(p, lk, pose, frame)
    return outline(s)


def person(lk, pose="idle", frame=0, facing=1):
    """Surface 32x48; kaki di (16, 47). Pose: idle walk punch kick special block hurt jump ride ko."""
    key = (look_key(lk), pose, frame, facing)
    got = _cache.get(key)
    if got is not None:
        return got
    if pose == "ko":
        s = pygame.transform.rotate(_render(lk, "hurt", 0), 90)
    else:
        s = _render(lk, pose, frame)
    if facing < 0:
        s = pygame.transform.flip(s, True, False)
    _cache[key] = s
    return s


def portrait(lk, size=3):
    """Wajah & bahu untuk kotak dialog."""
    key = ("portrait", look_key(lk), size)
    got = _cache.get(key)
    if got is None:
        base = person(lk, "idle", 0, 1)
        crop = base.subsurface((4, 2, 24, 30)).copy()
        got = pygame.transform.scale(crop, (24 * size, 30 * size))
        _cache[key] = got
    return got


_big = {}


def big(lk, pose="idle", frame=0, facing=1, scale=2):
    key = (look_key(lk), pose, frame, facing, scale)
    img = _big.get(key)
    if img is None:
        base = person(lk, pose, frame, facing)
        img = pygame.transform.scale(base, (base.get_width() * scale, base.get_height() * scale))
        _big[key] = img
    return img


# ------------------------------------------------------------------ tokoh HD (digambar di layar)
LOW = None          # surface dunia 320x180 (diset Game)
TINT = None         # warna pengali untuk tokoh (mis. malam hari)
_queue = []
_scaled = {}


def begin_frame(low):
    global LOW, TINT
    LOW = low
    TINT = None
    _queue.clear()


def shift_queue(dx, dy):
    for q in _queue:
        q["x"] += dx
        q["y"] += dy


def _push(surf, lk, x, y, pose, frame, facing, scale, flash=False):
    clip = surf.get_clip()
    full = clip == surf.get_rect()
    _queue.append({"lk": lk, "x": x, "y": y, "pose": pose, "frame": frame, "facing": facing, "scale": scale,
                   "clip": None if full else clip, "tint": TINT, "flash": flash})


def _hd(q):
    import hdpeople
    key = (look_key(q["lk"]), q["pose"], q["frame"], q["facing"], q["scale"], q["tint"], q["flash"])
    img = _scaled.get(key)
    if img is None:
        base = hdpeople.person(q["lk"], q["pose"], q["frame"], q["facing"])
        img = pygame.transform.scale(base, (int(base.get_width() * q["scale"]), int(base.get_height() * q["scale"])))
        if q["tint"]:
            img = img.copy()
            img.fill((*q["tint"], 255), special_flags=pygame.BLEND_RGBA_MULT)
        if q["flash"]:
            img = img.copy()
            img.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
        if len(_scaled) > 3000:
            _scaled.clear()
        _scaled[key] = img
    return img


def flush(screen, S, ox=0, oy=0):
    """Gambar semua tokoh yang diantre ke layar (dipanggil Game setelah dunia dibesarkan)."""
    import toon
    use_toon = toon.available()
    for q in _queue:
        sc = q["scale"]
        if use_toon:
            img = toon.get(q["lk"], q["pose"], q["frame"], q["facing"], sc * 0.8, q["tint"], q["flash"])
            pos = (int(q["x"] * S) - img.get_width() // 2 + ox, int(q["y"] * S) - img.get_height() + oy)
        else:
            img = _hd(q)
            if q["pose"] == "ko":
                pos = (int(q["x"] * S) - 52 * sc + ox, int(q["y"] * S) - 46 * sc + oy)
            else:
                pos = (int(q["x"] * S - 32 * sc + ox), int(q["y"] * S - 102 * sc + oy))
        if q["clip"]:
            cx, cy, cw, ch = q["clip"]
            screen.set_clip(pygame.Rect(cx * S + ox, cy * S + oy, cw * S, ch * S))
        screen.blit(img, pos)
        if q["clip"]:
            screen.set_clip(None)
    _queue.clear()


def draw_big(surf, lk, x, y, pose="idle", frame=0, facing=1, scale=4, flash=False):
    """Tokoh besar (minigame/gelut), kaki di (x, y)."""
    if surf is LOW:
        _push(surf, lk, x, y, pose, frame, facing, scale, flash)
        return
    if pose == "ko":
        surf.blit(big(lk, pose, frame, facing), (int(x) - 48, int(y) - 46))
    else:
        surf.blit(big(lk, pose, frame, facing), (int(x) - 32, int(y) - 94))


def draw_person(surf, lk, x, y, pose="idle", frame=0, facing=1, scale=2):
    if surf is LOW:
        _push(surf, lk, x, y, pose, frame, facing, scale)
        return
    img = person(lk, pose, frame, facing)
    if pose == "ko":
        surf.blit(img, (int(x) - 24, int(y) - 23))
    else:
        surf.blit(img, (int(x) - 16, int(y) - 47))


def shadow(surf, x, y, w=16):
    sh = pygame.Surface((w, 5), pygame.SRCALPHA)
    pygame.draw.ellipse(sh, (0, 0, 0, 80), (0, 0, w, 5))
    surf.blit(sh, (int(x) - w // 2, int(y) - 2))


def _r(s, c, x, y, w, h):
    pygame.draw.rect(s, c, (x, y, w, h))


_veh = {}


def motor(surf, x, y, color=(30, 160, 80), facing=1):
    """Motor bebek, roda bawah di y."""
    key = ("motor", tuple(color), facing)
    img = _veh.get(key)
    if img is None:
        s = pygame.Surface((40, 22), pygame.SRCALPHA)
        for wx in (8, 31):
            pygame.draw.circle(s, (28, 28, 30), (wx, 15), 6)
            pygame.draw.circle(s, (150, 150, 155), (wx, 15), 3)
            pygame.draw.circle(s, (90, 90, 95), (wx, 15), 1)
        _r(s, color, 6, 7, 26, 6)
        _r(s, shade(color, 35), 8, 7, 18, 1)
        _r(s, shade(color, -45), 6, 12, 26, 1)
        _r(s, (35, 35, 40), 9, 4, 13, 3)
        _r(s, (60, 60, 65), 27, 2, 2, 7)
        _r(s, (40, 40, 45), 25, 1, 6, 1)
        _r(s, (255, 240, 160), 32, 7, 3, 3)
        _r(s, (200, 60, 50), 4, 8, 2, 2)
        _r(s, (90, 90, 95), 14, 13, 12, 2)
        img = outline(s)
        if facing < 0:
            img = pygame.transform.flip(img, True, False)
        _veh[key] = img
    surf.blit(img, (int(x) - 20, int(y) - 21))


def car(surf, x, y, color=(200, 60, 60), w=40):
    key = ("car", tuple(color), w)
    img = _veh.get(key)
    if img is None:
        s = pygame.Surface((w + 2, 26), pygame.SRCALPHA)
        _r(s, color, 1, 9, w, 11)
        _r(s, shade(color, 30), 1, 9, w, 1)
        _r(s, shade(color, -40), 1, 18, w, 2)
        _r(s, shade(color, -20), 9, 2, w - 18, 8)
        _r(s, (170, 210, 240), 11, 4, w // 2 - 12, 5)
        _r(s, (170, 210, 240), w // 2 + 1, 4, w // 2 - 12, 5)
        _r(s, (230, 245, 255), 12, 4, 2, 2)
        _r(s, shade(color, -50), w // 2, 10, 1, 8)
        _r(s, (255, 240, 160), w - 2, 11, 3, 3)
        _r(s, (220, 60, 50), 1, 11, 2, 3)
        for wx in (9, w - 8):
            pygame.draw.circle(s, (28, 28, 30), (wx, 20), 5)
            pygame.draw.circle(s, (150, 150, 155), (wx, 20), 2)
        img = outline(s)
        _veh[key] = img
    surf.blit(img, (int(x) - 1, int(y) - 25))


def icon(surf, kind, x, y):
    """Ikon pesanan warung 12x12 dengan pusat (x, y)."""
    x, y = int(x) - 6, int(y) - 6
    if kind == 0:   # kopi hitam
        _r(surf, (240, 240, 240), x + 2, y + 3, 7, 8)
        _r(surf, (70, 40, 20), x + 3, y + 3, 5, 2)
        _r(surf, (240, 240, 240), x + 9, y + 5, 2, 3)
        _r(surf, (200, 200, 200), x + 2, y + 2, 1, 1)
        _r(surf, (200, 200, 200), x + 5, y, 1, 2)
    elif kind == 1:  # es teh
        _r(surf, (200, 230, 255), x + 3, y + 1, 6, 10)
        _r(surf, (230, 130, 40), x + 4, y + 3, 4, 7)
        _r(surf, (255, 255, 255), x + 4, y + 4, 2, 2)
        _r(surf, (60, 200, 90), x + 7, y - 1, 1, 4)
    elif kind == 2:  # mie rebus
        _r(surf, (220, 60, 60), x + 1, y + 6, 10, 4)
        _r(surf, (180, 40, 40), x + 3, y + 10, 6, 1)
        _r(surf, (250, 215, 90), x + 2, y + 4, 8, 2)
        _r(surf, (250, 250, 250), x + 4, y + 3, 3, 2)
        _r(surf, (120, 80, 40), x + 8, y, 1, 6)
    else:            # gorengan
        _r(surf, (220, 160, 60), x + 1, y + 6, 5, 4)
        _r(surf, (200, 130, 40), x + 6, y + 5, 5, 5)
        _r(surf, (240, 190, 90), x + 3, y + 2, 5, 4)
        _r(surf, (60, 160, 60), x + 9, y + 2, 1, 3)


def package(surf, x, y):
    x, y = int(x), int(y)
    _r(surf, OUT, x - 6, y - 10, 12, 11)
    _r(surf, (210, 160, 100), x - 5, y - 9, 10, 9)
    _r(surf, (160, 110, 70), x - 1, y - 9, 2, 9)
    _r(surf, (40, 200, 90), x - 3, y - 14, 6, 4)
