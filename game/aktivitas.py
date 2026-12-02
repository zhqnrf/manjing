"""Tokoh di luar bangunan beraktivitas alami: nyangkul, menyapu, menyiram tanaman, mengelap meja,
main HP di motor, merokok di gang, jalan-jalan di taman. Digambar di dunia HD (640x360)."""
import math
import random

import pygame

import hdworld as hw

_dirt = []        # partikel tanah/debu/air: [x, y, vx, vy, life, color]  (koordinat dunia HD)


# aktivitas per jenis bangunan (bisa ditimpa per nama tokoh)
BY_TYPE = {"sawah": "cangkul", "rumah": "sapu", "masjid": "sapu", "kos": "siram", "balai": "siram",
           "warung": "lap", "kedai": "sapu", "pasar": "tata", "ojol": "hp", "taman": "jalan", "mall": "jalan",
           "gang": "rokok", "ronda": "jaga", "bengkel": "lap", "teman": "siram", "sawit": "cangkul", "tambang": "jaga"}


def plan(b, who, t):
    """Posisi & gerak tokoh (dunia HD). Kembali: (wx, wy, dir, frame, walking, kind)."""
    bb = b
    kind = BY_TYPE.get(bb["type"], "jalan")
    if who == "Bapak":
        kind = "rokok"
    seed = (sum(map(ord, who)) * 37) % 360
    TS = hw.TS
    dx, dy = bb["door"]
    if kind == "cangkul":
        wx = (bb["x"] + bb["w"] * 0.62) * TS
        wy = (bb["y"] + bb["h"] - 0.6) * TS
        return wx, wy, "kanan", 0, False, kind
    if kind in ("sapu", "jalan"):
        span = 1.4 if kind == "sapu" else 2.6
        speed = 120.0 if kind == "sapu" else 200.0
        ph = (t + seed) / speed
        base_x = (dx + (2.6 if kind == "sapu" else 0.5)) * TS
        wx = base_x + math.sin(ph) * span * TS
        wy = (dy + 1.9 + (0.0 if kind == "sapu" else 0.8 + 0.4 * math.sin(ph * 0.7))) * TS
        moving = abs(math.cos(ph)) > 0.25
        d = "kanan" if math.cos(ph) > 0 else "kiri"
        if kind == "sapu" and not moving:
            d = "bawah"
        return wx, wy, d, (t // 9) % 4 if moving else (t // 30) % 2, moving, kind
    if kind == "siram":
        wx = (dx + 2.8) * TS
        wy = (dy + 1.7) * TS
        return wx, wy, "kiri", 0, False, kind
    if kind == "lap":
        wx = (dx + 2.4) * TS
        wy = (dy + 2.0) * TS
        return wx, wy, "bawah", (t // 20) % 2, False, kind
    if kind == "tata":
        wx = (dx - 1.6) * TS
        wy = (dy + 1.9) * TS
        return wx, wy, "kanan" if (t // 120) % 2 else "bawah", 0, False, kind
    if kind == "hp":
        wx = (dx + 2.2) * TS
        wy = (dy + 2.0) * TS
        return wx, wy, "bawah", 0, False, kind
    if kind == "rokok":
        wx = (dx + 1.8) * TS
        wy = (dy + 1.9) * TS
        return wx, wy, "kiri", (t // 40) % 2, False, kind
    # jaga
    wx = (dx + 1.6) * TS
    wy = (dy + 1.8) * TS
    return wx, wy, "bawah", (t // 30) % 2, False, kind


def draw_prop(view, kind, sx, sy, d, t, wx, wy):
    """Alat yang dipegang. (sx, sy) = kaki tokoh di layar view."""
    face = 1 if d == "kanan" else (-1 if d == "kiri" else 1)
    hx, hy = sx + 14 * face, sy - 46           # kira-kira tangan
    if kind == "cangkul":
        cyc = t % 70
        if cyc < 40:
            ang = math.radians(250 - cyc * 2.2)          # mengangkat
        elif cyc < 46:
            ang = math.radians(162 + (cyc - 40) * 20)    # mengayun turun cepat
        else:
            ang = math.radians(282)
        if cyc == 45:
            for _ in range(8):
                _dirt.append([wx + 34, wy - 2, random.uniform(-1.6, 1.6), random.uniform(-3, -1), 26,
                              random.choice([(110, 80, 50), (140, 100, 64), (90, 66, 40)])])
        ex = hx + math.cos(ang) * -34 * -1
        ey = hy - math.sin(ang) * 34
        ex = hx + math.cos(ang) * 34
        pygame.draw.line(view, (40, 26, 16), (hx, hy), (ex, ey), 6)
        pygame.draw.line(view, (150, 104, 60), (hx, hy), (ex, ey), 3)
        bx, by = ex + math.cos(ang + 1.57) * 8, ey - math.sin(ang + 1.57) * 8
        pygame.draw.polygon(view, (40, 40, 46), [(ex, ey), (bx, by), (bx + 8, by + 6), (ex + 6, ey + 6)])
        pygame.draw.polygon(view, (170, 176, 186), [(ex + 1, ey + 1), (bx + 1, by + 1), (bx + 6, by + 5), (ex + 5, ey + 5)])
    elif kind == "sapu":
        sw = math.sin(t / 6) * 10
        top = (sx + 10 * face, sy - 54)
        bot = (sx + 22 * face + sw, sy - 2)
        pygame.draw.line(view, (40, 26, 16), top, bot, 5)
        pygame.draw.line(view, (190, 150, 90), top, bot, 3)
        pygame.draw.polygon(view, (40, 26, 16), [(bot[0] - 10, bot[1] + 2), (bot[0] + 10, bot[1] + 2), (bot[0] + 4, bot[1] - 8),
                                                  (bot[0] - 4, bot[1] - 8)])
        pygame.draw.polygon(view, (214, 184, 110), [(bot[0] - 8, bot[1]), (bot[0] + 8, bot[1]), (bot[0] + 3, bot[1] - 6),
                                                     (bot[0] - 3, bot[1] - 6)])
        if t % 14 == 0:
            _dirt.append([wx + (22 * face) + sw, wy, random.uniform(-1, 1), random.uniform(-1.2, -0.4), 22, (200, 186, 150)])
    elif kind == "siram":
        tilt = 10 + math.sin(t / 20) * 6
        pygame.draw.rect(view, (30, 30, 36), (hx - 16, hy - 4, 22, 18), border_radius=5)
        pygame.draw.rect(view, (70, 150, 110), (hx - 14, hy - 2, 18, 14), border_radius=4)
        sx2, sy2 = hx - 14, hy + 2
        tip = (sx2 - 16, sy2 - tilt * 0.3)
        pygame.draw.line(view, (70, 150, 110), (sx2, sy2), tip, 4)
        for k in range(4):
            ph = (t * 2 + k * 9) % 36
            pygame.draw.circle(view, (140, 200, 250), (int(tip[0] - 2 - k), int(tip[1] + ph)), 2)
        px, py = tip[0] - 8, sy - 4
        pygame.draw.ellipse(view, (40, 26, 20), (px - 16, py - 6, 32, 12))
        pygame.draw.rect(view, (170, 90, 60), (px - 12, py - 20, 24, 16), border_radius=4)
        for k in range(3):
            pygame.draw.circle(view, (70, 160, 80), (int(px - 8 + k * 8), int(py - 24)), 7)
    elif kind == "lap":
        rub = math.sin(t / 5) * 8
        pygame.draw.rect(view, (40, 26, 16), (sx - 34, sy - 36, 68, 10), border_radius=4)
        pygame.draw.rect(view, (170, 120, 76), (sx - 32, sy - 35, 64, 7), border_radius=3)
        pygame.draw.rect(view, (240, 240, 236), (sx - 6 + rub, sy - 40, 14, 6), border_radius=2)
    elif kind == "tata":
        for k, col in enumerate(((220, 60, 50), (90, 170, 70), (240, 180, 60), (150, 90, 160))):
            bx = sx + 22 + (k % 2) * 22
            by = sy - 30 - (k // 2) * 16
            pygame.draw.ellipse(view, (60, 40, 24), (bx - 12, by - 2, 24, 14))
            for j in range(3):
                pygame.draw.circle(view, col, (bx - 6 + j * 6, by + 2 - (j % 2) * 3), 5)
    elif kind == "hp":
        pygame.draw.rect(view, (20, 20, 26), (sx - 6, sy - 58, 12, 18), border_radius=3)
        pygame.draw.rect(view, (120, 200, 255) if (t // 40) % 2 else (180, 230, 255), (sx - 4, sy - 56, 8, 13))
        mx, my = sx + 40, sy
        pygame.draw.ellipse(view, (0, 0, 0, 0), (mx - 30, my - 8, 60, 12))
        pygame.draw.circle(view, (30, 30, 34), (mx - 18, my - 8), 9)
        pygame.draw.circle(view, (30, 30, 34), (mx + 20, my - 8), 9)
        pygame.draw.rect(view, (40, 160, 90), (mx - 22, my - 30, 40, 16), border_radius=7)
        pygame.draw.rect(view, (30, 30, 34), (mx - 10, my - 38, 20, 8), border_radius=3)
    elif kind == "rokok":
        cx_, cy_ = sx - 12, sy - 74
        pygame.draw.line(view, (240, 240, 236), (cx_, cy_), (cx_ - 7, cy_ + 1), 2)
        pygame.draw.circle(view, (255, 120, 60), (cx_ - 8, cy_ + 1), 2)
        for k in range(3):
            ph = (t + k * 20) % 60
            r = 3 + ph // 12
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (220, 220, 226, max(0, 140 - ph * 2)), (r, r), r)
            view.blit(s, (cx_ - 10 - r + math.sin(ph / 8) * 4, cy_ - ph - r))
    elif kind == "jaga":
        if (t // 90) % 2:
            pygame.draw.rect(view, (40, 40, 46), (hx - 4, hy - 4, 14, 6), border_radius=2)
            beam = pygame.Surface((90, 40), pygame.SRCALPHA)
            pygame.draw.polygon(beam, (255, 240, 180, 60), [(0, 18), (90, 0), (90, 40)])
            view.blit(beam, (hx + 8, hy - 18))


def update_dirt():
    for p in _dirt:
        p[0] += p[2]
        p[1] += p[3]
        p[3] += 0.18
        p[4] -= 1
    _dirt[:] = [p for p in _dirt if p[4] > 0][-200:]


def draw_dirt(view, cx, cy):
    for x, y, vx, vy, life, col in _dirt:
        pygame.draw.circle(view, col, (int(x - cx), int(y - cy)), 3 if life > 10 else 2)


# ------------------------------------------------------------------ badan bau: baju lusuh + lalat
_kotor = {}


def level_bau(st):
    """0 = bersih, 1 = mulai bau (baju lusuh), 2 = bau sekali (lalat banyak)."""
    b = st.get("bersih", 100)
    return 0 if b >= 35 else (1 if b >= 15 else 2)


def baju_lusuh(img, lk, level):
    """Salinan sprite dengan noda keringat/tanah dan kerutan di baju (hanya piksel warna baju)."""
    key = (id(img), level)
    out = _kotor.get(key)
    if out is not None:
        return out
    out = img.copy()
    w, h = out.get_size()
    sh = lk.get("shirt", (236, 236, 232))
    rng = random.Random(7 + level)
    shirt = set()
    for y in range(h // 2 - 8, h):
        for x in range(w):
            c = out.get_at((x, y))
            if c.a and sum(abs(c[i] - sh[i]) for i in range(3)) < 110:
                shirt.add((x, y))
    if shirt:
        xs = [p[0] for p in shirt]
        ys = [p[1] for p in shirt]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        spots = [(rng.randint(x0, x1), rng.randint(y0, y1), rng.randint(2, 4 + level)) for _ in range(4 + level * 4)]
        spots += [(x0 + 3, y0 + 4, 4), (x1 - 3, y0 + 4, 4)]                     # bekas keringat di ketiak
        for (x, y) in shirt:
            c = out.get_at((x, y))
            k = 0.0
            for sx, sy, r in spots:
                d = (x - sx) ** 2 + (y - sy) ** 2
                if d <= r * r:
                    k = max(k, 0.55 - d / (r * r) * 0.3)
            if (x + y * 3) % 7 == 0 and (x * 5 + y) % 3 == 0:                   # kerutan
                k = max(k, 0.35)
            if k:
                tint = (150, 120, 70)
                out.set_at((x, y), (int(c.r * (1 - k) + tint[0] * k * 0.8), int(c.g * (1 - k) + tint[1] * k * 0.8),
                                    int(c.b * (1 - k) + tint[2] * k * 0.7), c.a))
    if len(_kotor) > 200:
        _kotor.clear()
    _kotor[key] = out
    return out


def draw_bau(view, x, y, t, level, scale=1.0):
    """Garis bau melayang + lalat berputar di sekitar tokoh. x,y = titik tengah atas kepala."""
    if not level:
        return
    for k in range(2 + level):                                            # uap bau hijau
        ph = (t * 0.6 + k * 23) % 40
        bx = x + (-14 + k * 12) * scale
        by = y + 30 * scale - ph * scale
        a = max(0, 220 - int(ph * 5))
        s = pygame.Surface((int(10 * scale) + 4, int(12 * scale) + 4), pygame.SRCALPHA)
        pts = [(2 + int((3 + math.sin(ph / 4 + j) * 3) * scale), 2 + int(j * 3 * scale)) for j in range(5)]
        pygame.draw.lines(s, (130, 180, 60, a), False, pts, max(1, int(3 * scale)))
        view.blit(s, (int(bx), int(by)))
    for k in range(2 + level * 2):                                        # lalat
        a = t / (9 + k * 2) + k * 1.9
        r = (24 + k * 5) * scale
        fx = x + math.cos(a) * r
        fy = y + 16 * scale + math.sin(a * 1.6) * r * 0.45
        pygame.draw.circle(view, (20, 20, 24), (int(fx), int(fy)), max(1, int(3 * scale)))
        wing = (200, 210, 230) if (t // 2 + k) % 2 else (150, 160, 180)
        pygame.draw.line(view, wing, (int(fx) - int(2 * scale), int(fy) - int(2 * scale)), (int(fx), int(fy) - 1))
        pygame.draw.line(view, wing, (int(fx) + int(2 * scale), int(fy) - int(2 * scale)), (int(fx), int(fy) - 1))
