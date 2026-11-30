"""Efek visual: tulisan komik (GEDEBUM!), debu, ledakan, asap, getar layar,
kabut, bayangan awan. Semua digambar di layar penuh (SW x SH)."""
import math
import random

import pygame

from engine import SW, SH, font

_parts = []          # partikel umum
_words = []          # tulisan komik
_rings = []          # gelombang kejut
_flash = [0]
_shake = [0]


def clear():
    _parts.clear()
    _words.clear()
    _rings.clear()
    _flash[0] = 0
    _shake[0] = 0


# ------------------------------------------------------------------ pemicu
WORDS = {"pukul": ["BUK!", "PLAK!", "DUG!"], "tendang": ["DUAK!", "BLETAK!", "DESH!"],
         "jurus": ["DUAAR!", "BLARR!"], "ko": ["GEDEBUM!", "GUBRAK!"], "jatuh": ["GEDEBUM!", "BRUK!"]}


def boom(x, y, kind="pukul", size=1.0, color=None):
    """Tulisan komik bergaya grafiti + ledakan bintang di belakangnya."""
    word = random.choice(WORDS.get(kind, [kind]))
    col = color or {"pukul": (255, 230, 80), "tendang": (255, 150, 60), "jurus": (255, 90, 120),
                    "ko": (255, 70, 60), "jatuh": (255, 200, 80)}.get(kind, (255, 230, 80))
    _words.append({"x": x, "y": y, "w": word, "c": col, "t": 0, "life": 46 if kind in ("ko", "jatuh") else 30,
                   "s": size, "rot": random.uniform(-14, 14)})
    for _ in range(int(8 * size)):
        a = random.uniform(0, math.tau)
        v = random.uniform(3, 8) * size
        _parts.append(["star", x, y, math.cos(a) * v, math.sin(a) * v, random.randint(10, 18), col, 4])


def dust(x, y, n=6, col=(200, 190, 170)):
    for _ in range(n):
        _parts.append(["puff", x + random.uniform(-10, 10), y + random.uniform(-4, 4),
                       random.uniform(-1.6, 1.6), random.uniform(-1.4, -0.2), random.randint(18, 32), col,
                       random.uniform(6, 12)])


def explode(x, y, big=1.0):
    """Ledakan: kilat putih, bola api, puing, asap, gelombang kejut, layar bergetar."""
    _flash[0] = max(_flash[0], int(10 * big))
    _shake[0] = max(_shake[0], int(14 * big))
    _rings.append([x, y, 10, int(26 * big), 26 * big])
    for _ in range(int(30 * big)):
        a = random.uniform(0, math.tau)
        v = random.uniform(2, 9) * big
        _parts.append(["fire", x, y, math.cos(a) * v, math.sin(a) * v - 1, random.randint(16, 30),
                       None, random.uniform(10, 22) * big])
    for _ in range(int(16 * big)):
        a = random.uniform(-math.pi, 0)
        v = random.uniform(4, 11) * big
        _parts.append(["debris", x, y, math.cos(a) * v, math.sin(a) * v, random.randint(30, 50),
                       random.choice([(70, 60, 50), (110, 90, 70), (40, 40, 44)]), random.uniform(3, 7)])
    smoke(x, y, int(14 * big), big)
    boom(x, y - 40 * big, "jurus", 1.3 * big, (255, 120, 40))


def smoke(x, y, n=10, big=1.0):
    for _ in range(n):
        _parts.append(["smoke", x + random.uniform(-30, 30) * big, y + random.uniform(-10, 10),
                       random.uniform(-0.6, 0.6), random.uniform(-1.8, -0.6), random.randint(50, 90),
                       random.choice([(70, 70, 76), (90, 88, 92), (56, 54, 60)]), random.uniform(14, 26) * big])


def splash(x, y, n=8):
    for _ in range(n):
        _parts.append(["drop", x + random.uniform(-14, 14), y, random.uniform(-2, 2), random.uniform(-6, -2),
                       random.randint(18, 28), (220, 240, 255), 3])


def shake(n):
    _shake[0] = max(_shake[0], n)


def shake_offset():
    if _shake[0] <= 0:
        return 0, 0
    k = _shake[0]
    return random.randint(-k, k) // 2, random.randint(-k, k) // 2


# ------------------------------------------------------------------ jalan & gambar
def update():
    if _shake[0] > 0:
        _shake[0] -= 1
    if _flash[0] > 0:
        _flash[0] -= 1
    for p in _parts:
        kind = p[0]
        p[1] += p[3]
        p[2] += p[4]
        if kind in ("debris", "drop"):
            p[4] += 0.45
        elif kind == "star":
            p[3] *= 0.86
            p[4] *= 0.86
        elif kind == "fire":
            p[3] *= 0.9
            p[4] = p[4] * 0.9 - 0.12
        elif kind in ("puff", "smoke"):
            p[3] *= 0.97
            p[7] += 0.35 if kind == "puff" else 0.45
        p[5] -= 1
    _parts[:] = [p for p in _parts if p[5] > 0][-600:]
    for w in _words:
        w["t"] += 1
    _words[:] = [w for w in _words if w["t"] < w["life"]]
    for r in _rings:
        r[2] += 9
        r[3] -= 1
    _rings[:] = [r for r in _rings if r[3] > 0]


_word_cache = {}


def _word_img(word, col, size):
    key = (word, col, size)
    img = _word_cache.get(key)
    if img is not None:
        return img
    f = font(size)
    core = f.render(word, False, col)
    w, h = core.get_size()
    img = pygame.Surface((w + 16, h + 16), pygame.SRCALPHA)
    dark = f.render(word, False, (20, 12, 24))
    white = f.render(word, False, (255, 255, 255))
    for dx in range(-6, 7, 2):
        for dy in range(-6, 7, 2):
            if dx * dx + dy * dy <= 40:
                img.blit(dark, (8 + dx, 8 + dy + 3))
    for dx in (-3, 0, 3):
        for dy in (-3, 0, 3):
            img.blit(white, (8 + dx, 8 + dy))
    img.blit(core, (8, 8))
    hi = f.render(word, False, (255, 255, 255))
    hi.set_alpha(90)
    img.blit(hi, (8, 6), (0, 0, w, h // 3))
    if len(_word_cache) > 60:
        _word_cache.clear()
    _word_cache[key] = img
    return img


def _burst(scr, x, y, r, col, rot):
    pts = []
    for i in range(16):
        a = math.radians(rot * 3 + i * 22.5)
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    pygame.draw.polygon(scr, (20, 12, 24), [(px + 3, py + 4) for px, py in pts])
    pygame.draw.polygon(scr, (255, 255, 255), pts)
    inner = [(x + (px - x) * 0.78, y + (py - y) * 0.78) for px, py in pts]
    pygame.draw.polygon(scr, col, inner)


def draw(scr):
    if not (_parts or _words or _rings or _flash[0]):
        return
    add = None
    for p in _parts:
        kind, x, y = p[0], p[1], p[2]
        life = p[5]
        if kind == "star":
            pygame.draw.circle(scr, p[6], (int(x), int(y)), max(1, int(p[7] * life / 18)))
        elif kind == "debris":
            pygame.draw.rect(scr, p[6], (int(x), int(y), int(p[7]), int(p[7])))
        elif kind == "drop":
            pygame.draw.circle(scr, p[6], (int(x), int(y)), 3)
        elif kind in ("puff", "smoke"):
            r = int(p[7])
            a = min(160, life * 5) if kind == "puff" else min(150, life * 3)
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p[6], a), (r, r), r)
            scr.blit(s, (int(x) - r, int(y) - r))
        elif kind == "fire":
            if add is None:
                add = pygame.Surface((SW, SH), pygame.SRCALPHA)
            r = max(2, int(p[7] * life / 30))
            k = life / 30
            col = (255, int(120 + 120 * k), int(40 + 160 * max(0, k - 0.6)))
            pygame.draw.circle(add, (*col, 200), (int(x), int(y)), r)
            pygame.draw.circle(add, (255, 250, 220, 220), (int(x), int(y)), max(1, r // 2))
    if add is not None:
        scr.blit(add, (0, 0))
    for x, y, r, life, big in _rings:
        pygame.draw.circle(scr, (255, 240, 200), (int(x), int(y)), int(r), max(1, int(life / 4)))
    for w in _words:
        t = w["t"]
        pop = min(1.0, t / 5) * (1.25 - 0.25 * min(1.0, t / 10))
        size = int(64 * w["s"] * pop) // 4 * 4
        if size < 12:
            continue
        x = w["x"] + (random.randint(-2, 2) if t < 8 else 0)
        y = w["y"] - t * 0.7
        _burst(scr, x, y, size * 1.3, w["c"], w["rot"] + t)
        img = _word_img(w["w"], w["c"], size)
        if w["rot"]:
            img = pygame.transform.rotate(img, w["rot"] * 0.5)
        if t > w["life"] - 10:
            img = img.copy()
            img.set_alpha(int(255 * (w["life"] - t) / 10))
        scr.blit(img, img.get_rect(center=(int(x), int(y))))
    if _flash[0]:
        fl = pygame.Surface((SW, SH))
        fl.fill((255, 250, 235))
        fl.set_alpha(min(150, _flash[0] * 11))
        scr.blit(fl, (0, 0))


# ------------------------------------------------------------------ suasana
_fog = None
_cloud = None


def _fog_tex():
    global _fog
    if _fog is None:
        rng = random.Random(5)
        _fog = pygame.Surface((SW, SH), pygame.SRCALPHA)
        for _ in range(26):
            r = rng.randint(120, 260)
            x, y = rng.randint(0, SW), rng.randint(0, SH)
            blob = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            for k in range(8, 0, -1):
                pygame.draw.circle(blob, (235, 238, 245, 7), (r, r), int(r * k / 8))
            for ox in (-SW, 0, SW):
                _fog.blit(blob, (x - r + ox, y - r))
    return _fog


def fog(scr, t, strength=1.0, color=None):
    """Kabut bergerak pelan (dua lapis berlawanan arah)."""
    tex = _fog_tex()
    a = int(255 * max(0.0, min(1.0, strength)))
    for k, (spd, off) in enumerate(((0.35, 0), (-0.22, 140))):
        x = int((t * spd + off) % SW)
        layer = tex.copy() if (a < 255 or color) else tex
        if color:
            layer.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MULT)
        if a < 255:
            layer.set_alpha(a)
        scr.blit(layer, (x - SW, k * 30))
        scr.blit(layer, (x, k * 30))


def _cloud_tex():
    global _cloud
    if _cloud is None:
        _cloud = pygame.Surface((520, 280), pygame.SRCALPHA)
        rng = random.Random(9)
        for _ in range(9):
            r = rng.randint(60, 120)
            x, y = rng.randint(r, 520 - r), rng.randint(r // 2 + 40, 240 - r // 2)
            for k in range(6, 0, -1):
                pygame.draw.ellipse(_cloud, (10, 20, 40, 9), (x - r * k / 6, y - r * k / 12, r * 2 * k / 6, r * k / 6))
    return _cloud


def cloud_shadows(scr, t, camx, camy):
    """Bayangan awan yang melintas di atas pulau (ikut bergeser dengan kamera)."""
    tex = _cloud_tex()
    period_x, period_y = 1700, 1100
    for i in range(4):
        wx = (i * 610 + t * 0.6) % period_x - 300
        wy = (i * 370 + t * 0.15) % period_y - 200
        sx = (wx - camx * 0.9) % period_x - 300
        sy = (wy - camy * 0.9) % period_y - 200
        scr.blit(tex, (int(sx), int(sy)))


def ambient(scr, scene):
    """Suasana untuk pulau: bayangan awan siang, kabut pagi & malam, kabut laut di Nusa Indah."""
    st = scene.st
    slot = st.get("slot", 0)
    t = scene.t
    try:
        cx, cy = scene.hd_cam()
    except Exception:
        cx = cy = 0
    if slot in (1, 2):
        cloud_shadows(scr, t, cx * 2, cy * 2)
    if slot == 0:
        fog(scr, t, 0.85)
    elif slot == 3:
        fog(scr, t, 0.45, (150, 160, 210))
    elif st.get("city") == "nusa":
        fog(scr, t, 0.25)


# ------------------------------------------------------------------ dari teks dialog
LINE_FX = [
    (("menggebrak", "gebrak"), ("BRAK!", "pukul")),
    (("dibanting", "membanting", "banting"), ("BLAM!", "tendang")),
    (("menendang", "ambrol", "ambruk", "pingsan", "terjatuh"), ("GEDEBUM!", "jatuh")),
    (("gelas pecah", "pecahan"), ("PRANG!", "pukul")),
    (("terbakar", "kebakaran", "kebakar", "meledak", "ledakan", "api!"), ("DUAAR!", "ledak")),
    (("SAH!",), ("SAH!", "sah")),
    (("klakson",), ("TUUUT!", "pukul")),
]


def on_line(msg, x=SW // 2, y=SH // 3):
    """Panggil sekali saat baris dialog baru muncul; beri efek bila ada kata kuncinya."""
    low = msg.lower()
    for keys, (word, kind) in LINE_FX:
        if any(k.lower() in low for k in keys):
            if kind == "ledak":
                explode(x, y + 60, 1.1)
                smoke(x, y + 120, 18, 1.4)
            elif kind == "sah":
                for _ in range(40):
                    a = random.uniform(0, math.tau)
                    v = random.uniform(3, 9)
                    _parts.append(["star", x + random.uniform(-200, 200), y, math.cos(a) * v, math.sin(a) * v - 3,
                                   random.randint(30, 50),
                                   random.choice([(255, 220, 80), (255, 120, 160), (120, 220, 255), (140, 240, 140)]), 5])
                _words.append({"x": x, "y": y, "w": word, "c": (255, 220, 80), "t": 0, "life": 50, "s": 1.3, "rot": -6})
            else:
                _words.append({"x": x + random.randint(-120, 120), "y": y, "w": word,
                               "c": {"pukul": (255, 230, 80), "tendang": (255, 150, 60), "jatuh": (255, 90, 80)}[kind],
                               "t": 0, "life": 40, "s": 1.2, "rot": random.uniform(-14, 14)})
                shake(10 if kind == "jatuh" else 7)
                if kind == "jatuh":
                    dust(x, y + 160, 14)
            return
