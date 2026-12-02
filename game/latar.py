"""Latar adegan dialog yang detail: Desa Rejoso (siang) dan jalan kota (senja).

Bagian diam digambar sekali lalu disimpan; yang bergerak (awan, ayam, angkot, lampu) digambar tiap frame.
Koordinat di permukaan rendah 320x180. Baris 0-30 dan >157 nyaris tak terlihat (layar digeser & kotak dialog).
"""
import math
import random

import pygame

from engine import W, H

_cache = {}


def _grad(s, top, bot, y0, y1):
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0 - 1)
        s.fill(tuple(int(a + (b - a) * k) for a, b in zip(top, bot)), (0, y, W, 1))


def _shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


# ================================================================== DESA
def _desa_sky():
    s = pygame.Surface((W, H))
    _grad(s, (96, 160, 236), (214, 232, 246), 0, 112)
    glow = pygame.Surface((90, 90), pygame.SRCALPHA)
    for r in range(44, 10, -4):
        pygame.draw.circle(glow, (255, 246, 200, 14), (45, 45), r)
    s.blit(glow, (224, 18))
    pygame.draw.circle(s, (255, 246, 196), (269, 63), 11)
    pygame.draw.circle(s, (255, 252, 230), (267, 61), 6)
    return s


def _cloud(s, x, y, k):
    for dx, dy, r in ((0, 4, 7), (8, 0, 9), (18, 3, 8), (26, 6, 6), (12, 7, 8)):
        pygame.draw.circle(s, (206, 220, 236), (int(x + dx * k), int(y + dy * k + 2)), int(r * k))
    for dx, dy, r in ((0, 4, 7), (8, 0, 9), (18, 3, 8), (26, 6, 6), (12, 7, 8)):
        pygame.draw.circle(s, (250, 252, 255), (int(x + dx * k), int(y + dy * k)), int(r * k))


def _palm(s, x, y, h, lean, rng):
    pts = []
    for i in range(h):
        pts.append((x + lean * (i / h) ** 2 * 10, y - i))
    for i, (px, py) in enumerate(pts):
        c = (120, 86, 52) if i % 5 else (92, 64, 40)
        s.fill(c, (int(px) - 1, int(py), 3, 1))
    tx, ty = pts[-1]
    for a in range(8):
        ang = math.radians(a * 45 + 10)
        for j in range(16):
            fx = tx + math.cos(ang) * j
            fy = ty + math.sin(ang) * j * 0.5 + (j * j) * 0.035
            col = (54, 120, 60) if j % 3 else (38, 96, 48)
            s.fill(col, (int(fx), int(fy), 2, 1))
            if j % 2 == 0 and j > 3:
                s.fill((70, 140, 70), (int(fx), int(fy) + 1, 1, 2))
    for cx_ in (-2, 1, 3):
        pygame.draw.circle(s, (110, 80, 40), (int(tx + cx_), int(ty + 3)), 2)


def _desa_land():
    rng = random.Random(7)
    s = pygame.Surface((W, H), pygame.SRCALPHA)
    # gunung jauh berlapis
    pygame.draw.polygon(s, (150, 186, 200), [(-10, 104), (60, 58), (100, 74), (150, 44), (215, 86), (250, 66),
                                             (330, 104)])
    pygame.draw.polygon(s, (134, 172, 186), [(150, 44), (215, 86), (190, 104), (140, 104)])
    pygame.draw.polygon(s, (106, 150, 128), [(-10, 108), (40, 80), (90, 96), (140, 72), (200, 100), (260, 80),
                                             (330, 108)])
    pygame.draw.polygon(s, (92, 136, 114), [(140, 72), (200, 100), (160, 108), (120, 108)])
    # deretan pepohonan
    for i in range(46):
        x = i * 7 + rng.randint(-2, 2)
        r = rng.randint(4, 7)
        pygame.draw.circle(s, (60, 112, 66), (x, 104 - rng.randint(0, 3)), r)
        pygame.draw.circle(s, (78, 134, 76), (x - 1, 102 - rng.randint(0, 3)), r - 2)
    # sawah berundak dengan pantulan air
    pygame.draw.rect(s, (118, 178, 70), (0, 106, W, 34))
    for k, y in enumerate((106, 113, 121, 130)):
        pygame.draw.line(s, (92, 150, 54), (0, y), (W, y + (2 if k % 2 else -1)))
        pygame.draw.line(s, (150, 200, 96), (0, y + 1), (W, y + 1 + (2 if k % 2 else -1)))
    for y in range(108, 139, 3):
        step = 3 + (y - 106) // 8
        for x in range(rng.randint(0, 3), W, step):
            s.fill((84, 146, 52), (x, y, 1, 2))
            s.fill((150, 206, 90), (x, y, 1, 1))
    for _ in range(10):
        x, y = rng.randint(0, W - 30), rng.choice((109, 116, 124))
        pygame.draw.line(s, (178, 214, 226), (x, y), (x + rng.randint(10, 26), y))
    # gubuk sawah kecil di kejauhan
    pygame.draw.polygon(s, (150, 110, 60), [(232, 110), (244, 103), (256, 110)])
    pygame.draw.rect(s, (110, 80, 46), (236, 110, 2, 6))
    pygame.draw.rect(s, (110, 80, 46), (250, 110, 2, 6))
    # pohon kelapa
    _palm(s, 8, 138, 52, 1, rng)
    _palm(s, 302, 140, 60, -1, rng)
    _palm(s, 118, 132, 40, 1, rng)
    # rumah kayu-bambu
    hx, hy = 22, 98
    pygame.draw.rect(s, (60, 44, 30), (hx + 2, hy + 40, 82, 4))                      # bayangan
    for x in range(hx + 4, hx + 82):                                                # dinding anyaman
        for y in range(hy + 12, hy + 40):
            c = (196, 160, 102) if ((x // 2) + (y // 2)) % 2 else (176, 138, 84)
            s.set_at((x, y), c)
    for px in (hx + 3, hx + 30, hx + 56, hx + 81):                                  # tiang kayu
        pygame.draw.rect(s, (112, 72, 42), (px, hy + 10, 3, 31))
    pygame.draw.rect(s, (112, 72, 42), (hx + 3, hy + 11, 81, 2))
    roof = [(hx - 6, hy + 13), (hx + 20, hy - 6), (hx + 66, hy - 6), (hx + 92, hy + 13)]
    pygame.draw.polygon(s, (132, 52, 40), roof)
    for k in range(1, 6):                                                           # genteng
        y = hy - 6 + k * 3.6
        x0 = hx - 6 + (13 - (y - hy + 6)) * 0 + (19 - k * 3.6) * 26 / 19
        pygame.draw.line(s, (106, 40, 32), (hx + 20 - k * 5, int(y)), (hx + 66 + k * 5, int(y)))
        for x in range(int(hx + 22 - k * 5), int(hx + 66 + k * 5), 5):
            s.set_at((x, int(y) - 1), (160, 70, 54))
    pygame.draw.line(s, (90, 32, 26), (hx + 20, hy - 6), (hx + 66, hy - 6), 2)
    pygame.draw.line(s, (80, 30, 24), (hx - 6, hy + 13), (hx + 92, hy + 13))
    # pintu & jendela
    pygame.draw.rect(s, (86, 54, 32), (hx + 37, hy + 18, 13, 22))
    pygame.draw.rect(s, (110, 72, 42), (hx + 38, hy + 19, 5, 20))
    pygame.draw.rect(s, (110, 72, 42), (hx + 44, hy + 19, 5, 20))
    s.set_at((hx + 43, hy + 30), (230, 200, 120))
    for wx in (hx + 10, hx + 62):
        pygame.draw.rect(s, (70, 46, 28), (wx - 1, hy + 18, 15, 12))
        pygame.draw.rect(s, (40, 50, 66), (wx, hy + 19, 13, 10))
        pygame.draw.rect(s, (230, 220, 180), (wx + 1, hy + 20, 5, 8))                # tirai
        pygame.draw.line(s, (70, 46, 28), (wx + 6, hy + 19), (wx + 6, hy + 28))
        pygame.draw.rect(s, (130, 86, 50), (wx - 4, hy + 18, 3, 12))                # daun jendela
        pygame.draw.rect(s, (130, 86, 50), (wx + 14, hy + 18, 3, 12))
    # teras: bale bambu, pot bunga, sandal
    pygame.draw.rect(s, (150, 120, 70), (hx + 56, hy + 34, 22, 3))
    for lx in (hx + 57, hx + 76):
        pygame.draw.rect(s, (120, 90, 50), (lx, hy + 37, 2, 4))
    for px, col in ((hx + 6, (230, 80, 90)), (hx + 26, (250, 200, 60)), (hx + 52, (240, 120, 160))):
        pygame.draw.rect(s, (160, 84, 50), (px, hy + 36, 6, 5))
        pygame.draw.circle(s, (60, 130, 60), (px + 3, hy + 34), 3)
        s.set_at((px + 2, hy + 33), col)
        s.set_at((px + 4, hy + 34), col)
    # jemuran
    pygame.draw.line(s, (90, 70, 50), (hx + 92, hy + 6), (hx + 92, hy + 40))
    pygame.draw.line(s, (90, 70, 50), (hx + 130, hy + 8), (hx + 130, hy + 40))
    # pagar bambu
    for x in range(0, W, 6):
        if hx + 84 < x < hx + 140:
            continue
        pygame.draw.rect(s, (176, 150, 90), (x, 132, 2, 9))
        s.set_at((x, 132), (210, 190, 130))
    pygame.draw.line(s, (150, 120, 70), (0, 135), (W, 135))
    pygame.draw.line(s, (150, 120, 70), (0, 138), (W, 138))
    # jalan tanah
    _grad(s, (196, 146, 96), (170, 118, 76), 141, H)
    for _ in range(140):
        x, y = rng.randint(0, W), rng.randint(142, H - 1)
        s.set_at((x, y), rng.choice([(150, 104, 66), (214, 170, 120), (180, 130, 86)]))
    for _ in range(18):
        x, y = rng.randint(0, W), rng.randint(144, H - 4)
        pygame.draw.ellipse(s, (150, 140, 130), (x, y, 3, 2))
        s.set_at((x + 1, y), (200, 196, 186))
    pygame.draw.line(s, (160, 112, 70), (0, 160), (W, 158))
    pygame.draw.line(s, (160, 112, 70), (0, 170), (W, 168))
    # rumput & bunga di tepi jalan
    for x in range(0, W, 3):
        h = rng.randint(1, 4)
        pygame.draw.line(s, (80, 150, 60), (x, 141), (x + rng.randint(-1, 1), 141 - h))
    for _ in range(14):
        x = rng.randint(0, W)
        s.set_at((x, 139), rng.choice([(250, 240, 120), (250, 140, 160), (255, 255, 255)]))
    # sumur timba
    wx, wy = 262, 124
    pygame.draw.rect(s, (150, 150, 150), (wx, wy, 16, 10))
    for x in range(wx, wx + 16, 4):
        pygame.draw.line(s, (120, 120, 120), (x, wy), (x, wy + 10))
    pygame.draw.rect(s, (110, 80, 50), (wx + 1, wy - 12, 2, 12))
    pygame.draw.rect(s, (110, 80, 50), (wx + 13, wy - 12, 2, 12))
    pygame.draw.rect(s, (110, 80, 50), (wx, wy - 13, 16, 2))
    pygame.draw.line(s, (60, 60, 60), (wx + 8, wy - 11), (wx + 8, wy - 4))
    pygame.draw.rect(s, (70, 110, 170), (wx + 6, wy - 4, 5, 4))
    return s


def desa(low, t):
    if "desa_sky" not in _cache:
        _cache["desa_sky"] = _desa_sky()
        _cache["desa_land"] = _desa_land()
    low.blit(_cache["desa_sky"], (0, 0))
    for i, (x0, y, k) in enumerate(((20, 40, 1.0), (150, 30, 0.8), (240, 46, 0.7), (90, 54, 0.6))):
        x = (x0 + t * (0.05 + i * 0.015)) % (W + 70) - 40
        _cloud(low, x, y, k)
    for i in range(3):                                                    # burung
        bx = (t * 0.4 + i * 40) % (W + 40) - 20
        by = 48 + i * 6 + math.sin(t / 10 + i) * 2
        w = 2 if (t // 8 + i) % 2 else 1
        pygame.draw.line(low, (60, 60, 70), (bx - 3, by - w + 1), (bx, by + 1))
        pygame.draw.line(low, (60, 60, 70), (bx, by + 1), (bx + 3, by - w + 1))
    low.blit(_cache["desa_land"], (0, 0))
    # baju di jemuran berkibar
    for k, col in enumerate(((220, 70, 70), (70, 120, 210), (240, 220, 110))):
        x = 122 + k * 12
        sway = int(math.sin(t / 14 + k) * 1.5)
        pygame.draw.line(low, (240, 240, 240), (114, 105), (152, 107))
        pygame.draw.rect(low, col, (x + sway, 106, 7, 8 + (k % 2) * 2))
        pygame.draw.rect(low, _shade(col, -40), (x + sway, 112 + (k % 2) * 2, 7, 2))
    # ayam mematuk di jalan
    for i, base in enumerate((70, 236)):
        cx = base + int(math.sin(t / 60 + i * 2) * 14)
        peck = (t // 12 + i) % 5 == 0
        d = 1 if math.cos(t / 60 + i * 2) > 0 else -1
        pygame.draw.ellipse(low, (250, 246, 236) if i else (170, 90, 50), (cx - 4, 146, 8, 5))
        pygame.draw.circle(low, (250, 246, 236) if i else (190, 110, 60), (cx + 4 * d, 146 + (2 if peck else 0)), 2)
        low.set_at((cx + 5 * d, 145 + (2 if peck else 0)), (220, 40, 40))
        low.set_at((cx + 6 * d, 147 + (2 if peck else 0)), (240, 180, 40))
        pygame.draw.polygon(low, (60, 50, 40) if i == 0 else (220, 220, 210),
                            [(cx - 4 * d, 147), (cx - 7 * d, 143), (cx - 6 * d, 148)])
        pygame.draw.line(low, (220, 160, 50), (cx - 1, 151), (cx - 1, 153))
        pygame.draw.line(low, (220, 160, 50), (cx + 1, 151), (cx + 1, 153))


# ================================================================== KOTA
def _kota_static():
    rng = random.Random(11)
    s = pygame.Surface((W, H))
    _grad(s, (92, 70, 130), (250, 168, 110), 0, 96)
    _grad(s, (250, 168, 110), (255, 214, 160), 96, 140)
    glow = pygame.Surface((100, 60), pygame.SRCALPHA)
    for r in range(40, 8, -4):
        pygame.draw.circle(glow, (255, 230, 170, 16), (50, 50), r)
    s.blit(glow, (180, 72))
    pygame.draw.circle(s, (255, 226, 160), (230, 122), 12)
    # kota jauh (siluet + jendela menyala)
    x = -6
    while x < W:
        w, h = rng.randint(14, 30), rng.randint(30, 70)
        pygame.draw.rect(s, (130, 92, 120), (x, 130 - h, w, h))
        if rng.random() < 0.3:
            pygame.draw.line(s, (130, 92, 120), (x + w // 2, 130 - h), (x + w // 2, 120 - h))
        for wy in range(130 - h + 4, 128, 5):
            for wx in range(x + 2, x + w - 2, 4):
                if rng.random() < 0.25:
                    s.fill((255, 214, 130), (wx, wy, 2, 2))
        x += w + rng.randint(0, 4)
    # gedung dekat berwarna
    x = 0
    cols = [(176, 96, 84), (92, 112, 150), (200, 150, 96), (120, 130, 110), (160, 110, 140)]
    while x < W:
        w, h = rng.randint(34, 54), rng.randint(36, 60)
        c = rng.choice(cols)
        y0 = 138 - h
        pygame.draw.rect(s, c, (x, y0, w, h))
        pygame.draw.rect(s, _shade(c, -26), (x + w - 5, y0, 5, h))
        pygame.draw.rect(s, _shade(c, 24), (x, y0, w, 2))
        for wy in range(y0 + 6, 126, 9):
            for wx in range(x + 4, x + w - 8, 8):
                lit = rng.random() < 0.35
                s.fill((255, 220, 140) if lit else _shade(c, -50), (wx, wy, 5, 5))
                s.fill(_shade(c, 30), (wx, wy + 5, 5, 1))
        if rng.random() < 0.5:                                         # tandon air
            pygame.draw.rect(s, (90, 90, 96), (x + 6, y0 - 8, 9, 8))
            pygame.draw.line(s, (60, 60, 66), (x + 7, y0), (x + 7, y0 - 2))
        else:                                                          # papan reklame
            pygame.draw.rect(s, (40, 40, 46), (x + 8, y0 - 14, 24, 13))
            pygame.draw.rect(s, rng.choice([(230, 70, 60), (60, 160, 220), (250, 200, 60)]), (x + 9, y0 - 13, 22, 11))
            pygame.draw.rect(s, (255, 255, 255), (x + 12, y0 - 10, 14, 2))
            pygame.draw.rect(s, (255, 255, 255), (x + 12, y0 - 6, 9, 2))
        x += w
    # terminal: atap kanopi + papan nama
    tx = 14
    pygame.draw.rect(s, (220, 220, 214), (tx, 104, 130, 36))
    pygame.draw.rect(s, (180, 180, 176), (tx, 104, 130, 3))
    for gx in range(tx + 6, tx + 128, 16):
        pygame.draw.rect(s, (70, 100, 130), (gx, 112, 11, 18))
        pygame.draw.rect(s, (150, 190, 220), (gx + 1, 113, 4, 16))
    pygame.draw.polygon(s, (50, 110, 150), [(tx - 8, 104), (tx + 138, 104), (tx + 130, 96), (tx, 96)])
    pygame.draw.line(s, (30, 80, 110), (tx - 8, 104), (tx + 138, 104), 2)
    pygame.draw.rect(s, (30, 60, 90), (tx + 34, 86, 62, 10))
    for i, cx in enumerate(range(tx + 38, tx + 92, 6)):                # huruf "TERMINAL" (tiruan piksel)
        pygame.draw.rect(s, (255, 230, 140), (cx, 88, 4, 6))
        pygame.draw.rect(s, (30, 60, 90), (cx + 1, 89 + (i % 3), 2, 2))
    for px in (tx + 2, tx + 126):
        pygame.draw.rect(s, (90, 90, 96), (px, 104, 3, 36))
    # warung kaki lima beratap terpal bergaris
    wx = 238
    for i in range(10):
        pygame.draw.rect(s, (220, 60, 60) if i % 2 else (250, 246, 236), (wx + i * 5, 116, 5, 6))
    pygame.draw.polygon(s, (180, 40, 40), [(wx, 122), (wx + 50, 122), (wx + 48, 125), (wx + 2, 125)])
    pygame.draw.rect(s, (150, 100, 60), (wx + 4, 128, 42, 10))
    pygame.draw.rect(s, (200, 230, 240), (wx + 8, 126, 12, 6))
    pygame.draw.rect(s, (240, 200, 90), (wx + 26, 126, 6, 3))
    pygame.draw.rect(s, (240, 120, 60), (wx + 34, 126, 6, 3))
    # trotoar berpola
    pygame.draw.rect(s, (176, 170, 164), (0, 138, W, 10))
    for x in range(0, W, 10):
        pygame.draw.line(s, (150, 144, 140), (x, 138), (x - 3, 147))
    pygame.draw.line(s, (150, 144, 140), (0, 142), (W, 142))
    pygame.draw.rect(s, (220, 214, 200), (0, 147, W, 2))
    for x in range(0, W, 16):                                          # kerb hitam-putih
        pygame.draw.rect(s, (40, 40, 44), (x, 149, 8, 2))
        pygame.draw.rect(s, (236, 236, 236), (x + 8, 149, 8, 2))
    # jalan aspal + marka
    _grad(s, (70, 70, 78), (50, 50, 58), 151, H)
    for _ in range(120):
        s.set_at((rng.randint(0, W - 1), rng.randint(151, H - 1)), (86, 86, 94))
    for x in range(0, W, 24):
        pygame.draw.rect(s, (236, 230, 200), (x, 164, 12, 2))
    # pohon peneduh di pot
    for px in (152, 214):
        pygame.draw.rect(s, (120, 80, 50), (px + 4, 124, 3, 15))
        pygame.draw.circle(s, (60, 110, 60), (px + 5, 118), 9)
        pygame.draw.circle(s, (86, 140, 76), (px + 3, 115), 6)
        pygame.draw.rect(s, (150, 150, 150), (px, 136, 11, 4))
    return s


def kota(low, t):
    if "kota" not in _cache:
        _cache["kota"] = _kota_static()
    low.blit(_cache["kota"], (0, 0))
    # kabel listrik
    for k in range(2):
        pts = [(x, 70 + k * 3 + int(10 * math.sin(math.pi * (x % 106) / 106))) for x in range(0, W + 1, 4)]
        pygame.draw.lines(low, (40, 36, 46), False, pts)
    # lampu jalan menyala dengan kerucut cahaya
    cone = pygame.Surface((W, H), pygame.SRCALPHA)
    for lx in (106, 266):
        pygame.draw.rect(low, (60, 60, 66), (lx, 96, 2, 52))
        pygame.draw.line(low, (60, 60, 66), (lx, 97), (lx + 8, 95), 2)
        flick = 6 if (t // 40) % 17 else 0
        pygame.draw.polygon(cone, (255, 220, 140, 36 - flick), [(lx + 6, 98), (lx - 14, 148), (lx + 28, 148)])
        pygame.draw.rect(low, (255, 236, 170), (lx + 6, 96, 4, 3))
    low.blit(cone, (0, 0))
    # angkot & motor lewat
    ax = (t * 1.4) % (W + 160) - 80
    pygame.draw.rect(low, (40, 40, 40), (int(ax) + 2, 169, 40, 3))
    pygame.draw.rect(low, (40, 150, 200), (int(ax), 154, 44, 14), border_radius=3)
    pygame.draw.rect(low, (30, 110, 160), (int(ax), 164, 44, 4))
    for wx in range(4, 36, 9):
        pygame.draw.rect(low, (190, 226, 240), (int(ax) + wx, 157, 7, 5))
    pygame.draw.rect(low, (190, 226, 240), (int(ax) + 37, 156, 6, 6))
    pygame.draw.rect(low, (255, 240, 150), (int(ax) + 42, 163, 2, 2))
    for wx in (8, 34):
        pygame.draw.circle(low, (24, 24, 26), (int(ax) + wx, 169), 3)
        pygame.draw.circle(low, (150, 150, 150), (int(ax) + wx, 169), 1)
    mx = W + 40 - (t * 2.2) % (W + 120)
    pygame.draw.circle(low, (24, 24, 26), (int(mx), 176), 3)
    pygame.draw.circle(low, (24, 24, 26), (int(mx) + 12, 176), 3)
    pygame.draw.rect(low, (200, 40, 40), (int(mx), 170, 13, 4))
    pygame.draw.rect(low, (40, 160, 90), (int(mx) + 4, 162, 5, 8))          # pengemudi ojol berjaket hijau
    pygame.draw.circle(low, (40, 160, 90), (int(mx) + 6, 160), 3)


# ================================================================== RUMAH (dalam, malam)
def _rumah_static():
    s = pygame.Surface((W, H))
    rng = random.Random(7)
    # dinding gedek anyaman bambu
    s.fill((182, 148, 104), (0, 0, W, 98))
    for ty in range(0, 98, 6):
        for tx in range(0, W, 6):
            hor = ((tx // 6) + (ty // 6)) % 2
            c = _shade((194, 160, 112) if hor else (170, 136, 94), rng.randint(-6, 6))
            s.fill(c, (tx, ty, 6, 6))
            if hor:
                s.fill(_shade(c, 14), (tx, ty + 1, 6, 1))
                s.fill(_shade(c, -16), (tx, ty + 5, 6, 1))
            else:
                s.fill(_shade(c, 12), (tx + 1, ty, 1, 6))
                s.fill(_shade(c, -18), (tx + 5, ty, 1, 6))
    for _ in range(5):                                                    # noda lembap
        x, y = rng.randint(10, W - 20), rng.randint(40, 90)
        blot = pygame.Surface((22, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(blot, (90, 70, 40, 40), (0, 0, 22, 12))
        s.blit(blot, (x, y))
    # balok atas & tiang bambu beruas
    s.fill((96, 64, 40), (0, 26, W, 9))
    s.fill((120, 82, 52), (0, 26, W, 2))
    s.fill((70, 46, 30), (0, 34, W, 1))
    for x in range(0, W, 9):
        s.fill((86, 56, 36), (x + rng.randint(0, 6), 29 + rng.randint(0, 3), 4, 1))
    for px in (40, 112, 198, 262):
        s.fill((150, 120, 70), (px, 35, 6, 63))
        s.fill((176, 146, 92), (px + 1, 35, 1, 63))
        s.fill((118, 92, 52), (px + 5, 35, 1, 63))
        for ny in (52, 78):
            s.fill((112, 86, 48), (px - 1, ny, 8, 2))
    # kabel listrik & sakelar
    pygame.draw.line(s, (40, 36, 34), (160, 26), (160, 35))
    pygame.draw.line(s, (40, 36, 34), (160, 34), (248, 34))
    pygame.draw.line(s, (40, 36, 34), (248, 34), (248, 86))
    s.fill((236, 232, 220), (245, 86, 7, 9))
    s.fill((180, 176, 166), (247, 89, 3, 3))
    # lambris papan
    s.fill((124, 86, 56), (0, 98, W, 24))
    for x in range(0, W, 11):
        s.fill((104, 70, 44), (x, 98, 1, 24))
        s.fill((140, 100, 66), (x + 1, 98, 1, 24))
    s.fill((92, 60, 38), (0, 96, W, 3))
    s.fill((150, 108, 70), (0, 96, W, 1))
    s.fill((78, 52, 34), (0, 120, W, 2))
    # lantai papan berserat
    for k, y in enumerate(range(122, H, 8)):
        c = (140, 98, 64) if k % 2 else (132, 92, 60)
        s.fill(c, (0, y, W, 8))
        s.fill((112, 76, 50), (0, y, W, 1))
        for x in range((k * 29) % 70, W, 70):
            s.fill((106, 72, 46), (x, y, 1, 8))
        for _ in range(10):
            s.fill(_shade(c, -10), (rng.randint(0, W - 12), y + rng.randint(2, 6), rng.randint(5, 12), 1))
    # tikar pandan di bawah meja
    mat = [(98, 132), (202, 132), (214, 156), (86, 156)]
    pygame.draw.polygon(s, (204, 176, 110), mat)
    for y in range(134, 155, 3):
        inset = (156 - y) // 2
        for x in range(88 + inset, 212 - inset, 6):
            if ((x // 6) + (y // 3)) % 2:
                s.fill((184, 154, 92), (x, y, 3, 2))
    for y in (137, 150):
        inset = (156 - y) // 2
        pygame.draw.line(s, (170, 60, 60), (87 + inset, y), (213 - inset, y))
    pygame.draw.polygon(s, (150, 120, 70), mat, 1)
    # jendela kayu: bingkai, ambang, tirai batik terikat
    s.fill((92, 62, 40), (46, 32, 50, 44))
    s.fill((112, 78, 50), (46, 32, 50, 2))
    s.fill((150, 108, 70), (42, 74, 58, 4))
    s.fill((120, 84, 54), (42, 77, 58, 1))
    # foto keluarga berbingkai emas + foto nikah Bapak-Ibu
    s.fill((150, 112, 50), (119, 39, 26, 20))
    s.fill((92, 66, 30), (120, 40, 24, 18))
    s.fill((228, 218, 194), (122, 42, 20, 14))
    s.fill((170, 196, 210), (122, 42, 20, 6))
    for k, (c, h) in enumerate((((140, 90, 70), 9), ((90, 110, 160), 10), ((200, 150, 110), 7), ((120, 160, 110), 6))):
        x = 125 + k * 5
        s.fill(c, (x - 1, 59 - h, 3, h - 3))
        s.fill((220, 176, 130), (x - 1, 57 - h, 2, 2))
    s.fill((60, 42, 28), (124, 62, 14, 15))
    s.fill((226, 226, 230), (125, 63, 12, 13))
    s.fill((60, 60, 70), (127, 68, 4, 8))
    s.fill((240, 240, 246), (132, 67, 4, 9))
    s.fill((210, 170, 130), (128, 65, 2, 2))
    s.fill((210, 170, 130), (133, 64, 2, 2))
    pygame.draw.line(s, (60, 42, 28), (132, 35), (121, 39))
    pygame.draw.line(s, (60, 42, 28), (132, 35), (143, 39))
    # kalender dinding
    s.fill((244, 240, 230), (206, 42, 18, 24))
    s.fill((200, 60, 60), (206, 42, 18, 6))
    s.fill((250, 250, 250), (208, 43, 14, 2))
    for r in range(4):
        for c in range(5):
            s.fill((200, 60, 60) if c == 4 else (110, 110, 110), (208 + c * 3, 50 + r * 4, 2, 2))
    pygame.draw.line(s, (200, 40, 40), (213, 54), (217, 58))
    pygame.draw.line(s, (200, 40, 40), (217, 54), (213, 58))
    # kaligrafi di atas pintu
    s.fill((150, 112, 50), (274, 36, 28, 11))
    s.fill((30, 90, 60), (275, 37, 26, 9))
    for k in range(6):
        pygame.draw.arc(s, (230, 200, 110), (277 + k * 4, 38 + (k % 2), 4, 5), 0, math.pi, 1)
    # rak dinding: piring, radio tua, toples kerupuk, termos
    s.fill((112, 76, 48), (218, 76, 42, 3))
    s.fill((92, 62, 40), (220, 79, 2, 5))
    s.fill((92, 62, 40), (256, 79, 2, 5))
    for k in range(3):
        pygame.draw.ellipse(s, (240, 240, 236), (220 + k * 4, 60, 7, 11))
        pygame.draw.ellipse(s, (60, 120, 180), (221 + k * 4, 62, 5, 7), 1)
    s.fill((70, 60, 54), (220, 68, 16, 8))
    s.fill((40, 34, 30), (222, 70, 6, 5))
    s.fill((200, 190, 160), (230, 70, 4, 2))
    s.fill((150, 150, 150), (231, 73, 2, 2))
    pygame.draw.line(s, (150, 150, 150), (234, 68), (238, 58))
    s.fill((220, 236, 240), (238, 68, 7, 8))
    s.fill((230, 170, 80), (239, 71, 5, 4))
    s.fill((220, 60, 60), (238, 66, 7, 2))
    s.fill((200, 70, 60), (248, 62, 6, 14))
    s.fill((240, 240, 240), (249, 64, 4, 2))
    s.fill((60, 60, 60), (248, 60, 6, 2))
    # peci & sarung tergantung di paku
    s.fill((60, 50, 40), (101, 44, 1, 3))
    s.fill((30, 30, 34), (97, 47, 10, 5))
    s.fill((70, 70, 80), (97, 47, 10, 1))
    for k in range(5):
        s.fill((120, 40, 50) if k % 2 else (40, 70, 110), (97 + k * 2, 54, 2, 20))
        s.fill((200, 180, 120), (97 + k * 2, 64, 2, 1))
    s.fill((60, 50, 40), (97, 53, 10, 1))
    # ambang kamar & kusen pintu depan
    s.fill((92, 62, 40), (3, 48, 36, 4))
    s.fill((92, 62, 40), (3, 48, 3, 74))
    s.fill((92, 62, 40), (36, 48, 3, 74))
    s.fill((80, 54, 34), (266, 48, 44, 4))
    s.fill((80, 54, 34), (266, 48, 4, 74))
    s.fill((80, 54, 34), (306, 48, 4, 74))
    # sandal jepit di dekat pintu
    for k, c in enumerate(((60, 120, 200), (60, 120, 200), (200, 70, 60), (200, 70, 60))):
        x = 272 + k * 6 + (4 if k > 1 else 0)
        pygame.draw.ellipse(s, c, (x, 149 + (k % 2), 5, 4))
        s.fill(_shade(c, 40), (x + 1, 149 + (k % 2), 3, 1))
    return s


def rumah(low, t, door=0.0, night=True):
    """Ruang tengah rumah di Desa Rejoso. door: 0 tertutup .. 1 terbuka. night=False: jendela siang."""
    if "rumah" not in _cache:
        _cache["rumah"] = _rumah_static()
    low.blit(_cache["rumah"], (0, 0))
    sway = math.sin(t / 30) * 2
    if night:   # langit malam di jendela: bulan, bintang berkelip, pohon pisang bergoyang
        sky, tree = ((22, 28, 62), (32, 40, 80)), (12, 26, 24)
        pygame.draw.rect(low, sky[0], (52, 38, 38, 32))
        pygame.draw.rect(low, sky[1], (52, 60, 38, 10))
        pygame.draw.circle(low, (240, 236, 200), (80, 47), 5)
        pygame.draw.circle(low, sky[0], (82, 45), 4)
        for i, (sx, sy) in enumerate(((58, 44), (66, 58), (74, 41), (86, 62), (61, 50))):
            if (t // 20 + i) % 4:
                low.set_at((sx, sy), (230, 230, 250))
    else:       # siang: langit biru, awan, sawah & pohon pisang hijau
        tree = (60, 130, 60)
        _grad_box(low, 52, 38, 38, 32, (120, 186, 240), (214, 234, 248))
        low.fill((110, 176, 80), (52, 62, 38, 8))
        cx = 54 + int(t * 0.05) % 40
        pygame.draw.circle(low, (250, 250, 250), (cx, 44), 3)
        pygame.draw.circle(low, (250, 250, 250), (cx + 4, 43), 4)
    pygame.draw.line(low, tree, (58, 70), (58, 58), 2)
    for k in range(3):
        pygame.draw.line(low, tree, (58, 59), (52 + int(sway) + k * 6, 54 + k * 2 + (k == 1) * -3), 2)
    pygame.draw.polygon(low, _shade(tree, -4), [(70, 70), (90, 70), (90, 61), (82, 63), (75, 60)])
    pygame.draw.line(low, (92, 62, 40), (71, 38), (71, 70), 2)
    pygame.draw.line(low, (92, 62, 40), (52, 54), (90, 54), 2)
    for side, x0 in ((1, 44), (-1, 90)):                                  # tirai batik terikat
        for k in range(8):
            w = max(2, 8 - k)
            xx = x0 if side > 0 else x0 + 8 - w
            s = 1 if k > 4 and (t // 45) % 2 else 0
            col = (40, 70, 130) if (k // 2) % 2 else (180, 140, 60)
            pygame.draw.rect(low, col, (xx + s * side, 32 + k * 5, w, 5))
            low.set_at((xx + w // 2, 34 + k * 5), (240, 220, 160))
        pygame.draw.rect(low, (200, 60, 60), (x0 if side > 0 else x0 + 2, 54, 6, 2))
    # jam dinding berdetak
    pygame.draw.circle(low, (92, 62, 40), (178, 50), 9)
    pygame.draw.circle(low, (246, 242, 230), (178, 50), 7)
    for k in range(12):
        a = k * math.pi / 6
        low.set_at((178 + round(math.cos(a) * 6), 50 + round(math.sin(a) * 6)), (90, 90, 90))
    am = (t // 60) * math.pi / 30 - math.pi / 2
    pygame.draw.line(low, (30, 30, 30), (178, 50), (178 + round(math.cos(am) * 5), 50 + round(math.sin(am) * 5)))
    pygame.draw.line(low, (30, 30, 30), (178, 50), (181, 48), 2)
    pend = round(math.sin(t / 15) * 3)
    pygame.draw.line(low, (150, 120, 50), (178, 59), (178 + pend, 66))
    pygame.draw.circle(low, (200, 170, 70), (178 + pend, 67), 2)
    # cicak merayap di dinding
    cx = 156 + math.sin(t / 140) * 56
    cy = 86 + math.sin(t / 90) * 5
    d = 1 if math.cos(t / 140) > 0 else -1
    col = (150, 140, 110)
    pygame.draw.line(low, col, (int(cx - 4 * d), int(cy)), (int(cx + 3 * d), int(cy)), 2)
    low.set_at((int(cx + 4 * d), int(cy)), col)
    pygame.draw.line(low, col, (int(cx - 4 * d), int(cy)), (int(cx - 8 * d), int(cy + 1)))
    leg = 1 if (t // 10) % 2 else -1
    for lx in (-2, 2):
        low.set_at((int(cx + lx * d), int(cy - 2 * leg * (1 if lx < 0 else -1))), col)
        low.set_at((int(cx + lx * d), int(cy + 2 * leg * (1 if lx < 0 else -1))), col)
    # tirai kamar bergoyang
    for k in range(5):
        x = 7 + k * 6
        wave = int(math.sin(t / 20 + k) * 1)
        pygame.draw.rect(low, (170, 60, 70) if k % 2 else (190, 80, 90), (x + wave, 52, 6, 66))
        for y in range(57, 116, 10):
            low.set_at((x + wave + 2, y + k % 2 * 5), (230, 190, 120))
    pygame.draw.rect(low, (40, 30, 24), (6, 118, 30, 4))
    # pintu depan
    if door > 0.05:
        pygame.draw.rect(low, (14, 18, 36), (270, 52, 36, 70))
        pygame.draw.rect(low, (20, 30, 28), (270, 106, 36, 16))
        for sx, sy in ((280, 60), (296, 70), (288, 84)):
            low.set_at((sx, sy), (220, 220, 250))
        leaf = max(4, int(36 * (1 - door)))
        pygame.draw.rect(low, (132, 88, 52), (270, 52, leaf, 70))
        pygame.draw.line(low, (100, 66, 40), (270 + leaf - 1, 52), (270 + leaf - 1, 121))
    else:
        pygame.draw.rect(low, (132, 88, 52), (270, 52, 36, 70))
        for x in range(276, 306, 6):
            pygame.draw.line(low, (116, 76, 46), (x, 52), (x, 121))
        pygame.draw.rect(low, (104, 68, 42), (272, 60, 32, 4))
        pygame.draw.rect(low, (104, 68, 42), (272, 106, 32, 4))
        pygame.draw.line(low, (104, 68, 42), (274, 64), (302, 106), 2)
        pygame.draw.rect(low, (200, 170, 80), (297, 86, 5, 2))
        pygame.draw.circle(low, (220, 190, 90), (300, 90), 2)
    pygame.draw.rect(low, (70, 46, 30), (266, 120, 44, 3))


def laron(low, t, lx, ly):
    """Laron beterbangan mengitari lampu."""
    for i in range(4):
        a = t / (11 + i * 3) + i * 1.7
        x = lx + math.cos(a) * (6 + i * 3)
        y = ly + 6 + math.sin(a * 1.3) * (4 + i)
        low.set_at((int(x), int(y)), (255, 250, 220))
        if (t // 3 + i) % 2:
            low.set_at((int(x) + 1, int(y)), (220, 210, 180))


# ================================================================== alat bantu tempat
def _get(key, fn):
    s = _cache.get(key)
    if s is None:
        s = _cache[key] = fn()
    return s


def _glow(low, x, y, r, col, power=0.55):
    """Cahaya hangat (BLEND_ADD) berbentuk lingkaran."""
    g = pygame.Surface((r * 2, r * 2))
    g.fill((0, 0, 0))
    step = max(1, r // 7)
    for k in range(r, 0, -step):
        f = (1 - k / r) * power
        pygame.draw.circle(g, tuple(int(c * f) for c in col), (r, r), k)
    low.blit(g, (int(x) - r, int(y) - r), special_flags=pygame.BLEND_ADD)


def _tint(low, col):
    sh = pygame.Surface((W, H))
    sh.fill(col)
    low.blit(sh, (0, 0), special_flags=pygame.BLEND_MULT)


def _tiles(s, y0, y1, a, b, w=10, h=8, line=None):
    for k, y in enumerate(range(y0, y1, h)):
        for x in range(-(k % 2) * (w // 2), W, w):
            s.fill(a if ((x // w) + k) % 2 else b, (x, y, w, h))
    if line:
        for y in range(y0, y1, h):
            s.fill(line, (0, y, W, 1))


def _plank_floor(s, y0, c1, c2, seam, rng):
    for k, y in enumerate(range(y0, H, 7)):
        c = c1 if k % 2 else c2
        s.fill(c, (0, y, W, 7))
        s.fill(seam, (0, y, W, 1))
        for x in range((k * 37) % 64, W, 64):
            s.fill(seam, (x, y, 1, 7))
        for _ in range(8):
            s.fill(_shade(c, -9), (rng.randint(0, W - 10), y + rng.randint(2, 5), rng.randint(4, 10), 1))


def _window_night(s, x, y, w, h, frame, rng, lights=True):
    s.fill(frame, (x - 3, y - 3, w + 6, h + 6))
    _grad_box(s, x, y, w, h, (14, 18, 44), (40, 44, 86))
    if lights:
        for bx in range(x, x + w, 12):
            bh = rng.randint(h // 4, h // 2)
            s.fill((26, 28, 46), (bx, y + h - bh, 10, bh))
            for wy in range(y + h - bh + 3, y + h - 2, 5):
                if rng.random() < 0.5:
                    s.fill((250, 214, 120), (bx + 2 + rng.randint(0, 5), wy, 2, 2))
    for _ in range(4):
        s.set_at((x + rng.randint(1, w - 2), y + rng.randint(1, h // 3)), (230, 230, 250))


def _window_day(s, x, y, w, h, frame, rng, city=True):
    s.fill(frame, (x - 3, y - 3, w + 6, h + 6))
    _grad_box(s, x, y, w, h, (120, 186, 240), (214, 234, 248))
    if city:
        for bx in range(x, x + w, 12):
            bh = rng.randint(h // 4, h // 2)
            col = rng.choice([(150, 170, 196), (176, 186, 206), (200, 200, 210)])
            s.fill(col, (bx, y + h - bh, 10, bh))
            for wy in range(y + h - bh + 3, y + h - 2, 5):
                s.fill(_shade(col, 30), (bx + 2, wy, 2, 2))
                s.fill(_shade(col, 30), (bx + 6, wy, 2, 2))
    else:
        s.fill((100, 170, 90), (x, y + h * 2 // 3, w, h - h * 2 // 3))
    for k in range(2):
        cx = x + 8 + k * (w // 2)
        pygame.draw.circle(s, (250, 250, 250), (cx, y + 8), 3)
        pygame.draw.circle(s, (250, 250, 250), (cx + 4, y + 7), 4)


def _grad_box(s, x, y, w, h, top, bot):
    for i in range(h):
        k = i / max(1, h - 1)
        s.fill(tuple(int(a + (b - a) * k) for a, b in zip(top, bot)), (x, y + i, w, 1))


def _pendant(low, x, top, length, t, shade=(60, 96, 84), sway=1.0):
    a = math.sin(t / 40 + x) * 0.06 * sway
    bx, by = x + int(math.sin(a) * length), top + int(math.cos(a) * length)
    pygame.draw.line(low, (40, 34, 30), (x, top), (bx, by))
    pygame.draw.polygon(low, shade, [(bx - 7, by + 6), (bx + 7, by + 6), (bx + 3, by), (bx - 3, by)])
    pygame.draw.line(low, _shade(shade, 40), (bx - 6, by + 6), (bx + 6, by + 6))
    pygame.draw.circle(low, (255, 240, 180), (bx, by + 7), 2)
    return bx, by + 8


def _rain(low, t, n=60, col=(190, 200, 214), x0=0, x1=W, y0=0, y1=H):
    for k in range(n):
        x = x0 + (k * 23 + t * 3) % max(1, x1 - x0 + 20) - 10
        y = y0 + (k * 41 + t * 7) % max(1, y1 - y0)
        pygame.draw.line(low, col, (x, y), (x - 2, y + 6))


def _person_dark(s, x, y, col=(30, 26, 36), h=22):
    """Siluet tamu/warga di kejauhan."""
    pygame.draw.circle(s, col, (x, y - h + 3), 3)
    s.fill(col, (x - 4, y - h + 6, 8, h - 6))


# ================================================================== KEDAI KUE LARAS (malam, sudah tutup)
def _kedai_static(night=True):
    s = pygame.Surface((W, H))
    rng = random.Random(3)
    s.fill((238, 216, 196), (0, 0, W, 100))
    for y in range(36, 98, 8):
        for x in range((y // 8) % 2 * 8, W, 16):
            s.fill((226, 196, 176), (x, y, 2, 2))
            s.fill((232, 206, 186), (x + 1, y + 3, 1, 1))
    s.fill((150, 96, 70), (0, 26, W, 6))
    s.fill((178, 122, 90), (0, 26, W, 1))
    s.fill((120, 176, 160), (0, 100, W, 22))
    for k, y in enumerate(range(100, 122, 5)):
        for x in range((k % 2) * 5, W, 10):
            s.fill((156, 208, 192), (x, y, 9, 4))
    s.fill((110, 72, 52), (0, 99, W, 2))
    _tiles(s, 122, H, (222, 206, 184), (196, 120, 92), 12, 7)
    # papan nama dengan ikon cupcake
    s.fill((96, 54, 42), (22, 33, 100, 13))
    s.fill((130, 80, 60), (22, 33, 100, 1))
    pygame.draw.polygon(s, (240, 150, 170), [(28, 39), (36, 39), (35, 44), (29, 44)])
    pygame.draw.circle(s, (250, 236, 220), (32, 38), 4)
    s.set_at((32, 34), (220, 40, 60))
    for i in range(11):
        if i != 4:
            s.fill((250, 226, 170), (42 + i * 7, 37, 5, 5))
            s.fill((96, 54, 42), (43 + i * 7, 39, 3 if i % 3 else 1, 1))
    # bendera segitiga
    for k in range(10):
        x = 130 + k * 7
        yy = 34 + int(math.sin(k / 9 * math.pi) * 3)
        pygame.draw.polygon(s, [(240, 120, 140), (250, 210, 110), (120, 190, 200)][k % 3], [(x, yy), (x + 6, yy), (x + 3, yy + 6)])
    pygame.draw.line(s, (120, 90, 70), (130, 34), (200, 34))
    # etalase kue
    s.fill((150, 96, 70), (16, 104, 108, 22))
    for x in range(20, 124, 12):
        s.fill((130, 82, 60), (x, 106, 1, 18))
    s.fill((120, 76, 56), (16, 124, 108, 2))
    s.fill((196, 228, 236), (18, 82, 104, 22))
    s.fill((160, 120, 90), (16, 80, 108, 3))
    s.fill((170, 200, 210), (18, 93, 104, 1))
    cakes = [(130, 180, 90), (110, 60, 40), (240, 220, 140), (240, 160, 180), (150, 200, 120), (200, 140, 80), (250, 240, 230)]
    for row, yy in enumerate((87, 98)):
        for i in range(7):
            c = cakes[(i + row * 3) % 7]
            x = 22 + i * 14
            if (i + row) % 3 == 0:
                pygame.draw.circle(s, c, (x + 5, yy + 1), 4)
                pygame.draw.circle(s, (196, 228, 236), (x + 5, yy + 1), 1)
            else:
                s.fill(c, (x, yy - 2, 10, 5))
                s.fill(_shade(c, 30), (x, yy - 2, 10, 1))
                if i % 2:
                    s.fill(_shade(c, -40), (x, yy, 10, 1))
    for k in range(6):
        pygame.draw.line(s, (236, 248, 252), (24 + k * 18, 83), (30 + k * 18, 91))
    s.fill((60, 60, 70), (100, 70, 18, 10))
    s.fill((90, 200, 140), (103, 72, 8, 3))
    s.fill((200, 200, 200), (100, 78, 18, 2))
    pygame.draw.ellipse(s, (220, 236, 240), (24, 68, 12, 12))
    s.fill((200, 140, 80), (26, 73, 8, 5))
    s.fill((200, 60, 70), (26, 67, 8, 2))
    # papan tulis menu
    s.fill((150, 96, 70), (134, 44, 46, 36))
    s.fill((38, 56, 48), (136, 46, 42, 32))
    s.fill((240, 240, 230), (146, 49, 22, 3))
    for k in range(5):
        s.fill((220, 220, 210), (140, 56 + k * 4, rng.randint(14, 24), 1))
        s.fill((250, 214, 120), (170, 56 + k * 4, 5, 1))
    pygame.draw.polygon(s, (240, 160, 180), [(160, 74), (172, 74), (170, 70), (162, 70)])
    # jendela depan: malam (TUTUP) / siang (BUKA)
    (_window_night if night else _window_day)(s, 196, 42, 106, 52, (150, 96, 70), rng)
    for x in (231, 266):
        s.fill((150, 96, 70), (x, 42, 3, 52))
    s.fill((150, 96, 70), (196, 66, 106, 2))
    for k in range(13):
        x = 196 + k * 8
        pygame.draw.circle(s, (240, 140, 150) if k % 2 else (250, 240, 236), (x + 4, 42), 4)
    s.fill((238, 216, 196), (192, 34, 114, 8))
    s.fill((150, 96, 70), (190, 96, 118, 3))
    pygame.draw.line(s, (90, 80, 70), (240, 46), (246, 54))
    pygame.draw.line(s, (90, 80, 70), (258, 46), (252, 54))
    s.fill((200, 40, 50) if night else (40, 160, 80), (238, 54, 22, 10))
    for i in range(5 if night else 4):
        s.fill((250, 250, 250), (240 + i * 4 + (0 if night else 2), 57, 3, 4))
    # rak roti di bawah jendela
    s.fill((150, 96, 70), (204, 110, 92, 3))
    for i in range(8):
        pygame.draw.ellipse(s, (206, 150, 80) if i % 2 else (176, 116, 60), (206 + i * 11, 104, 10, 7))
        s.fill((236, 196, 130), (209 + i * 11, 105, 4, 1))
    # meja bundar & dua kursi
    for cx in (132, 202):
        s.fill((120, 76, 56), (cx - 6, 116, 12, 2))
        pygame.draw.arc(s, (120, 76, 56), (cx - 6, 100, 12, 18), 0, math.pi, 2)
        s.fill((120, 76, 56), (cx - 6, 124, 12, 3))
        for lx in (-5, 4):
            s.fill((110, 70, 50), (cx + lx, 127, 2, 22))
    pygame.draw.ellipse(s, (150, 100, 80), (146, 146, 40, 6))
    s.fill((130, 84, 60), (164, 128, 4, 20))
    s.fill((120, 76, 56), (156, 146, 20, 3))
    pygame.draw.ellipse(s, (240, 170, 186), (144, 120, 44, 11))
    pygame.draw.ellipse(s, (250, 220, 226), (145, 120, 42, 8))
    for k in range(8):
        s.fill((255, 255, 255), (148 + k * 5, 128 + (k % 2), 2, 2))
    for cx in (152, 180):
        s.fill((250, 250, 246), (cx - 3, 117, 6, 5))
        s.fill((150, 90, 50), (cx - 2, 117, 4, 1))
        s.set_at((cx + 3, 119), (250, 250, 246))
        pygame.draw.ellipse(s, (240, 240, 236), (cx - 5, 121, 10, 3))
    s.fill((250, 250, 246), (163, 120, 8, 2))
    pygame.draw.polygon(s, (130, 190, 110), [(164, 120), (170, 120), (167, 116)])
    s.fill((200, 220, 240), (166, 108, 3, 9))
    pygame.draw.circle(s, (240, 90, 110), (167, 107), 2)
    s.set_at((168, 105), (140, 200, 100))
    return s


def kedai(low, t, night=True):
    low.blit(_get(("kedai", night), lambda: _kedai_static(night)), (0, 0))
    for i in range(13):                                                   # lampu senar di luar
        x = 200 + i * 8
        if (t // 15 + i) % 3:
            low.set_at((x, 48 + (i % 2)), (255, 220, 120))
    for cx in (152, 180):                                                 # uap teh
        for k in range(3):
            ph = (t / 8 + k * 2 + cx) % 8
            low.set_at((cx + int(math.sin(t / 10 + k + cx) * 1.5), 115 - int(ph)), (250, 250, 250))
    if night:
        _tint(low, (210, 196, 220))
    for x, l in ((70, 18), (166, 34), (262, 14)):
        bx, by = _pendant(low, x, 26, l, t, (70, 110, 96))
        _glow(low, bx, by + 14, 46, (255, 200, 120), 0.55 if night else 0.25)


# ================================================================== MASJID AL-IKHLAS (akad nikah)
def _masjid_static(akad=True):
    s = pygame.Surface((W, H))
    rng = random.Random(5)
    s.fill((246, 242, 230), (0, 0, W, 112))
    s.fill((40, 110, 80), (0, 28, W, 12))
    s.fill((210, 176, 90), (0, 28, W, 1))
    s.fill((210, 176, 90), (0, 39, W, 1))
    for x in range(4, W, 9):
        pygame.draw.arc(s, (236, 206, 120), (x, 30, 7, 8), 0, math.pi, 1)
        s.set_at((x + 3, 36), (236, 206, 120))
    # jendela lengkung berkaca hijau
    for x in (26, 262):
        pygame.draw.rect(s, (220, 210, 186), (x - 2, 50, 36, 50))
        pygame.draw.ellipse(s, (220, 210, 186), (x - 2, 40, 36, 24))
        pygame.draw.rect(s, (90, 160, 140), (x + 2, 54, 28, 44))
        pygame.draw.ellipse(s, (90, 160, 140), (x + 2, 44, 28, 22))
        for k in range(3):
            pygame.draw.line(s, (220, 210, 186), (x + 2 + k * 9 + 5, 46), (x + 2 + k * 9 + 5, 97))
        pygame.draw.line(s, (220, 210, 186), (x + 2, 72), (x + 30, 72))
        for k in range(4):
            s.set_at((x + 6 + k * 7, 60 + (k % 2) * 20), (200, 236, 220))
    # mihrab
    s.fill((214, 196, 150), (124, 46, 72, 66))
    pygame.draw.ellipse(s, (214, 196, 150), (124, 26, 72, 48))
    s.fill((60, 120, 90), (132, 54, 56, 58))
    pygame.draw.ellipse(s, (60, 120, 90), (132, 34, 56, 40))
    pygame.draw.ellipse(s, (210, 176, 90), (132, 34, 56, 40), 1)
    for k in range(5):
        pygame.draw.arc(s, (230, 200, 110), (140 + k * 8, 50, 8, 8), 0, math.pi, 1)
    s.fill((40, 96, 70), (136, 70, 48, 42))
    for y in range(74, 110, 8):
        for x in range(140, 182, 8):
            pygame.draw.rect(s, (52, 112, 84), (x, y, 6, 6), 1)
    # mimbar kayu
    s.fill((130, 84, 50), (200, 76, 26, 36))
    for k in range(4):
        s.fill((150, 100, 60), (202 + k * 6, 84 + k * 6, 6, 2))
    s.fill((110, 70, 40), (200, 70, 6, 42))
    pygame.draw.ellipse(s, (130, 84, 50), (198, 62, 10, 10))
    # tiang
    for x in (100, 236):
        s.fill((236, 230, 214), (x, 40, 10, 72))
        s.fill((250, 248, 240), (x + 2, 40, 2, 72))
        s.fill((210, 176, 90), (x - 2, 40, 14, 4))
        s.fill((210, 176, 90), (x - 2, 108, 14, 4))
    # karpet saf
    s.fill((40, 120, 90), (0, 112, W, H - 112))
    for k, y in enumerate(range(116, H, 11)):
        s.fill((150, 40, 50), (0, y, W, 2))
        s.fill((210, 176, 90), (0, y + 2, W, 1))
        for x in range((k % 2) * 10, W, 20):
            pygame.draw.arc(s, (60, 140, 106), (x, y + 3, 16, 14), 0, math.pi, 1)
    if not akad:                                                          # kunjungan biasa: tanpa meja akad
        return s
    # meja akad berkain putih + mahar
    s.fill((250, 250, 246), (130, 122, 60, 12))
    s.fill((210, 176, 90), (130, 133, 60, 2))
    for x in range(132, 190, 6):
        pygame.draw.arc(s, (230, 230, 226), (x, 130, 6, 6), math.pi, 2 * math.pi, 1)
    s.fill((200, 196, 186), (130, 122, 60, 1))
    s.fill((60, 60, 66), (148, 104, 2, 18))
    s.fill((40, 40, 44), (146, 102, 6, 4))
    pygame.draw.ellipse(s, (210, 176, 90), (156, 116, 24, 8))
    s.fill((140, 30, 40), (160, 112, 16, 6))
    s.fill((210, 176, 90), (160, 112, 16, 1))
    s.fill((250, 250, 240), (163, 110, 10, 3))
    s.fill((30, 90, 60), (136, 116, 8, 6))
    s.fill((210, 176, 90), (138, 118, 4, 2))
    # rangkaian melati & tirai putih
    for x in (112, 208):
        s.fill((200, 176, 120), (x, 116, 2, 32))
        for k in range(14):
            pygame.draw.circle(s, (255, 255, 250) if k % 3 else (250, 200, 210),
                               (x + 1 + rng.randint(-6, 6), 110 + rng.randint(-6, 6)), 2)
        for k in range(10):
            s.set_at((x + 1 + rng.randint(-7, 7), 110 + rng.randint(-7, 7)), (110, 170, 100))
    for x0, d in ((118, 1), (202, -1)):
        for k in range(6):
            pygame.draw.line(s, (250, 250, 248) if k % 2 else (232, 232, 230), (x0 + d * k, 40), (x0 + d * (k + 8), 70))
    return s


def masjid(low, t, akad=True):
    low.blit(_get(("masjid", akad), lambda: _masjid_static(akad)), (0, 0))
    # lampu gantung kristal
    cx = 160
    pygame.draw.line(low, (150, 130, 80), (cx, 26), (cx, 44))
    pygame.draw.ellipse(low, (210, 176, 90), (cx - 12, 44, 24, 6))
    for k in range(5):
        x = cx - 10 + k * 5
        on = (t // 12 + k) % 4
        pygame.draw.line(low, (230, 236, 250), (x, 50), (x, 54 + (k % 2) * 2))
        low.set_at((x, 55 + (k % 2) * 2), (255, 255, 255) if on else (200, 220, 250))
    _glow(low, cx, 50, 50, (255, 230, 170), 0.35)
    # kipas angin dinding berputar
    for fx_ in (62, 258):
        pygame.draw.circle(low, (220, 220, 226), (fx_, 106), 6, 1)
        a = t / 3
        for k in range(3):
            aa = a + k * 2.1
            pygame.draw.line(low, (200, 200, 210), (fx_, 106), (fx_ + int(math.cos(aa) * 5), 106 + int(math.sin(aa) * 5)), 2)


# ================================================================== KANTOR (ruang HRD, siang)
def _kantor_static():
    s = pygame.Surface((W, H))
    rng = random.Random(9)
    s.fill((216, 224, 230), (0, 0, W, 116))
    s.fill((190, 200, 208), (0, 26, W, 4))
    for x in range(0, W, 40):
        s.fill((230, 236, 240), (x + 6, 26, 28, 2))
    s.fill((150, 160, 172), (0, 110, W, 6))
    _tiles(s, 116, H, (120, 128, 140), (112, 120, 132), 16, 8, (100, 108, 120))
    # jendela kota
    s.fill((90, 100, 112), (16, 36, 108, 64))
    _grad_box(s, 19, 39, 102, 58, (130, 184, 236), (214, 232, 246))
    for bx in range(19, 121, 13):
        bh = rng.randint(18, 46)
        col = rng.choice([(120, 140, 170), (150, 160, 180), (100, 120, 150)])
        s.fill(col, (bx, 97 - bh, 11, bh))
        for wy in range(97 - bh + 3, 95, 4):
            for wx in range(bx + 2, bx + 10, 3):
                s.fill(_shade(col, 40), (wx, wy, 2, 2))
    s.fill((90, 100, 112), (68, 36, 3, 64))
    for y in range(40, 58, 3):
        s.fill((236, 238, 240), (19, y, 102, 2))
    s.fill((200, 206, 214), (14, 98, 112, 4))
    # logo perusahaan
    s.fill((250, 250, 252), (138, 42, 60, 22))
    pygame.draw.circle(s, (220, 70, 60), (150, 53), 7)
    pygame.draw.circle(s, (250, 250, 252), (150, 53), 3)
    s.fill((60, 70, 90), (162, 48, 30, 4))
    s.fill((140, 150, 170), (162, 56, 22, 3))
    # papan tulis dengan grafik
    s.fill((170, 176, 186), (208, 38, 96, 52))
    s.fill((252, 252, 252), (210, 40, 92, 48))
    for i, h in enumerate((14, 22, 18, 30, 26, 36)):
        s.fill([(70, 140, 220), (90, 190, 120), (240, 170, 60)][i % 3], (218 + i * 12, 82 - h, 8, h))
    pygame.draw.lines(s, (220, 60, 60), False, [(222, 70), (234, 64), (246, 66), (258, 54), (270, 56), (282, 44)])
    s.fill((60, 60, 70), (214, 44, 30, 2))
    s.fill((170, 176, 186), (236, 88, 24, 2))
    # AC & jam
    s.fill((246, 248, 250), (238, 28, 52, 9))
    s.fill((200, 206, 214), (240, 34, 48, 2))
    s.fill((60, 200, 120), (284, 30, 2, 2))
    # dispenser galon
    s.fill((236, 240, 244), (4, 112, 16, 36))
    pygame.draw.ellipse(s, (110, 170, 230), (4, 92, 16, 22))
    s.fill((140, 196, 240), (7, 96, 4, 14))
    s.fill((220, 60, 60), (7, 118, 3, 3))
    s.fill((60, 120, 220), (13, 118, 3, 3))
    # tanaman pot
    s.fill((180, 120, 80), (292, 132, 16, 16))
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.35
        pygame.draw.line(s, (50, 130, 70) if k % 2 else (70, 160, 90), (300, 132), (300 + int(math.cos(a) * 18), 132 + int(math.sin(a) * 30)), 2)
    # meja kerja
    pygame.draw.ellipse(s, (96, 104, 116), (120, 144, 100, 8))
    s.fill((150, 118, 84), (124, 120, 92, 26))
    s.fill((132, 102, 72), (124, 120, 92, 2))
    for x in range(130, 214, 14):
        s.fill((140, 108, 76), (x, 124, 1, 20))
    s.fill((196, 160, 116), (118, 114, 104, 7))
    s.fill((216, 180, 136), (118, 114, 104, 1))
    s.fill((40, 44, 52), (148, 92, 30, 20))
    s.fill((80, 140, 200), (150, 94, 26, 15))
    s.fill((200, 230, 250), (152, 96, 12, 2))
    s.fill((240, 240, 240), (152, 100, 18, 1))
    s.fill((240, 240, 240), (152, 103, 14, 1))
    s.fill((60, 64, 72), (160, 112, 6, 2))
    s.fill((220, 222, 226), (150, 112, 26, 2))
    for k in range(4):
        s.fill((250, 250, 250) if k % 2 else (236, 236, 230), (186 + k, 110 - k * 2, 18, 2))
    s.fill((60, 60, 70), (124, 108, 18, 6))
    s.fill((230, 200, 120), (126, 110, 14, 2))
    s.fill((250, 250, 250), (208, 106, 6, 8))
    s.fill((200, 60, 60), (208, 108, 6, 2))
    return s


def kantor(low, t):
    low.blit(_get("kantor", _kantor_static), (0, 0))
    for k in range(3):                                                    # angin AC
        x = 244 + k * 16 + (t // 6 + k * 3) % 10
        low.set_at((x, 40 + (t // 6 + k) % 6), (230, 240, 250))
    if (t // 30) % 2:
        low.fill((250, 250, 250), (165, 100, 1, 4))                       # kursor berkedip


# ================================================================== KAMAR KOS (malam)
def _kos_static(night=True):
    s = pygame.Surface((W, H))
    rng = random.Random(11)
    s.fill((178, 196, 168), (0, 0, W, 118))
    for _ in range(9):
        x, y = rng.randint(0, W - 30), rng.randint(36, 100)
        blot = pygame.Surface((30, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(blot, (120, 120, 90, 36), (0, 0, 30, 16))
        s.blit(blot, (x, y))
    for _ in range(5):
        x, y = rng.randint(10, W - 20), rng.randint(36, 96)
        pygame.draw.polygon(s, (226, 220, 196), [(x, y), (x + 8, y + 2), (x + 6, y + 7), (x + 1, y + 5)])
    pygame.draw.lines(s, (130, 140, 116), False, [(244, 30), (240, 40), (246, 52), (242, 60)])
    s.fill((150, 160, 140), (0, 26, W, 4))
    s.fill((140, 150, 130), (0, 112, W, 6))
    _tiles(s, 118, H, (206, 198, 180), (196, 188, 170), 14, 8, (170, 162, 146))
    for _ in range(14):
        s.fill((180, 170, 150), (rng.randint(0, W), rng.randint(122, H - 2), 2, 1))
    # jendela berteralis
    (_window_night if night else _window_day)(s, 214, 44, 46, 36, (120, 100, 80), rng)
    for x in range(218, 260, 7):
        s.fill((60, 60, 64), (x, 44, 1, 36))
    s.fill((60, 60, 64), (214, 62, 46, 1))
    for k in range(5):
        s.fill((230, 210, 140) if k % 2 else (216, 196, 126), (260 - k, 40 + k * 8, 6 + k, 8))
    # kasur lantai
    pygame.draw.ellipse(s, (0, 0, 0), (16, 140, 100, 8))
    s.fill((200, 92, 96), (18, 128, 96, 14))
    s.fill((220, 120, 120), (18, 128, 96, 3))
    for k in range(16):
        pygame.draw.circle(s, (250, 220, 120), (22 + (k * 13) % 92, 133 + (k * 5) % 8), 1)
    s.fill((240, 236, 226), (20, 122, 22, 8))
    s.fill((220, 214, 200), (20, 128, 22, 2))
    s.fill((80, 110, 170), (72, 124, 40, 8))
    for y in (126, 129):
        s.fill((100, 130, 190), (72, y, 40, 1))
    pygame.draw.lines(s, (30, 30, 30), False, [(44, 130), (54, 138), (70, 136), (80, 146), (96, 148)])
    # foto keluarga ditempel selotip
    s.fill((240, 236, 226), (40, 62, 22, 16))
    s.fill((150, 190, 210), (42, 64, 18, 8))
    for k, c in enumerate(((140, 90, 70), (120, 150, 90), (200, 150, 110), (90, 110, 160))):
        s.fill(c, (43 + k * 4, 70, 3, 6))
    for x in (38, 58):
        s.fill((236, 236, 210), (x, 60, 6, 3))
    s.fill((60, 60, 70), (76, 54, 26, 36))
    s.fill((200, 60, 60), (78, 56, 22, 12))
    s.fill((250, 220, 90), (80, 72, 18, 3))
    s.fill((250, 250, 250), (80, 78, 12, 2))
    # gantungan baju & handuk
    s.fill((90, 80, 70), (120, 50, 46, 2))
    for k, c in enumerate(((60, 90, 150), (240, 240, 240), (200, 160, 60))):
        x = 122 + k * 15
        pygame.draw.line(s, (60, 60, 60), (x + 6, 51), (x + 6, 54))
        pygame.draw.line(s, (60, 60, 60), (x, 57), (x + 12, 57))
        s.fill(c, (x, 57, 12, 18 + k * 3))
        s.fill(_shade(c, -30), (x, 57, 2, 18 + k * 3))
    # rak kecil: rice cooker, galon, gelas
    s.fill((120, 90, 60), (184, 122, 34, 3))
    s.fill((110, 80, 54), (186, 125, 2, 23))
    s.fill((110, 80, 54), (214, 125, 2, 23))
    s.fill((240, 240, 236), (188, 110, 14, 12))
    s.fill((220, 220, 216), (188, 108, 14, 3))
    s.fill((220, 60, 60), (193, 114, 3, 2))
    s.fill((250, 250, 250), (204, 116, 5, 6))
    s.fill((140, 196, 240), (190, 132, 20, 16))
    s.fill((110, 170, 230), (192, 134, 3, 12))
    s.fill((60, 120, 220), (197, 128, 6, 4))
    # lemari plastik resleting
    s.fill((60, 110, 170), (270, 70, 38, 78))
    s.fill((80, 130, 190), (270, 70, 38, 3))
    pygame.draw.line(s, (220, 220, 230), (289, 76), (289, 144))
    for y in range(80, 144, 12):
        s.fill((50, 96, 150), (272, y, 34, 1))
    s.fill((240, 240, 250), (288, 96, 3, 5))
    for x in (272, 304):
        s.fill((200, 200, 210), (x, 148, 3, 2))
    return s


def kos(low, t, night=True):
    low.blit(_get(("kos", night), lambda: _kos_static(night)), (0, 0))
    # kipas angin berdiri
    fx_, fy = 244, 112
    pygame.draw.line(low, (90, 90, 96), (fx_, fy), (fx_, 146), 2)
    pygame.draw.ellipse(low, (90, 90, 96), (fx_ - 8, 144, 16, 5))
    pygame.draw.circle(low, (150, 200, 220), (fx_, fy), 9, 1)
    for k in range(3):
        a = t / 2.5 + k * 2.1
        pygame.draw.line(low, (190, 220, 236), (fx_, fy), (fx_ + int(math.cos(a) * 7), fy + int(math.sin(a) * 7)), 3)
    pygame.draw.circle(low, (60, 60, 70), (fx_, fy), 2)
    # gorden tertiup kipas
    sw = int(math.sin(t / 8) * 2)
    for k in range(4):
        low.fill((230, 210, 140), (262 + k + sw, 72 + k * 2, 3, 4))
    if night:
        _tint(low, (150, 150, 196))
    bx, by = _pendant(low, 150, 26, 12, t, (240, 240, 236), 0.3)
    if night:
        _glow(low, bx, by + 12, 70, (255, 226, 150), 0.6)
    for k in range(3):                                                    # nyamuk
        a = t / (7 + k) + k * 2
        low.set_at((bx + int(math.cos(a) * (8 + k * 3)), by + 6 + int(math.sin(a * 1.4) * 5)), (30, 30, 30))


# ================================================================== DEK KAPAL (malam)
def _kapal_static():
    s = pygame.Surface((W, H))
    rng = random.Random(13)
    _grad_box(s, 0, 0, W, 78, (10, 14, 40), (40, 50, 96))
    for _ in range(50):
        s.set_at((rng.randint(0, W - 1), rng.randint(0, 70)), rng.choice([(200, 200, 230), (255, 255, 255), (150, 160, 200)]))
    pygame.draw.circle(s, (250, 246, 220), (252, 46), 9)
    pygame.draw.circle(s, (232, 228, 200), (249, 44), 2)
    pygame.draw.circle(s, (232, 228, 200), (256, 49), 2)
    pygame.draw.polygon(s, (20, 26, 40), [(0, 78), (30, 70), (70, 74), (110, 66), (150, 78)])
    for x in (40, 96):
        s.set_at((x, 73), (255, 210, 120))
    _grad_box(s, 0, 78, W, 34, (20, 40, 76), (12, 26, 54))
    # dinding kabin kiri
    s.fill((236, 236, 230), (0, 36, 66, 86))
    s.fill((200, 200, 196), (0, 36, 66, 3))
    for y in (60, 84):
        s.fill((220, 220, 214), (0, y, 66, 1))
    for x in (14, 44):
        pygame.draw.circle(s, (150, 150, 150), (x, 56), 7)
        pygame.draw.circle(s, (40, 60, 90), (x, 56), 5)
        s.set_at((x - 2, 54), (200, 220, 240))
    s.fill((170, 60, 50), (22, 76, 20, 46))
    s.fill((150, 50, 40), (24, 80, 16, 18))
    s.fill((240, 200, 90), (37, 100, 2, 3))
    # sekoci oranye
    pygame.draw.ellipse(s, (240, 120, 40), (2, 24, 64, 14))
    s.fill((200, 90, 30), (2, 30, 64, 2))
    s.fill((150, 150, 150), (10, 26, 2, 12))
    s.fill((150, 150, 150), (56, 26, 2, 12))
    # pagar dek
    s.fill((236, 236, 230), (66, 100, W - 66, 3))
    s.fill((220, 220, 214), (66, 110, W - 66, 2))
    for x in range(70, W, 16):
        s.fill((236, 236, 230), (x, 100, 2, 22))
    # pelampung
    pygame.draw.circle(s, (240, 90, 60), (226, 112), 7)
    pygame.draw.circle(s, (12, 26, 54), (226, 112), 3)
    for a in (0.6, 2.2, 3.8, 5.4):
        pygame.draw.line(s, (250, 250, 250), (226 + int(math.cos(a) * 4), 112 + int(math.sin(a) * 4)),
                         (226 + int(math.cos(a) * 6), 112 + int(math.sin(a) * 6)), 2)
    # lantai dek
    s.fill((96, 120, 120), (0, 122, W, H - 122))
    for k, y in enumerate(range(122, H, 6)):
        s.fill((86, 110, 110), (0, y, W, 1))
        for x in range((k * 21) % 50, W, 50):
            s.fill((80, 102, 102), (x, y, 1, 6))
    s.fill((240, 200, 60), (0, 122, W, 2))
    # bangku & penumpang tidur berselimut sarung
    s.fill((180, 120, 70), (228, 136, 80, 4))
    for x in (232, 300):
        s.fill((150, 100, 60), (x, 140, 3, 10))
    pygame.draw.ellipse(s, (60, 90, 150), (232, 126, 34, 12))
    pygame.draw.ellipse(s, (150, 50, 60), (268, 127, 36, 11))
    for x in range(236, 264, 5):
        s.fill((80, 110, 170), (x, 128, 2, 8))
    pygame.draw.circle(s, (60, 40, 30), (230, 130), 4)
    pygame.draw.circle(s, (40, 30, 26), (306, 131), 4)
    s.fill((140, 100, 60), (80, 140, 22, 10))
    s.fill((200, 60, 60), (84, 136, 14, 5))
    s.fill((220, 200, 160), (104, 142, 12, 8))
    return s


def kapal(low, t):
    low.blit(_get("kapal", _kapal_static), (0, 0))
    for k in range(40):                                                   # ombak berkilau
        x = (k * 37 + t // 2) % W
        y = 80 + (k * 13) % 30
        if (t // 10 + k) % 3:
            low.fill((70, 100, 150), (x, y, 3 + k % 3, 1))
    for k in range(9):                                                    # jalur bulan di laut
        y = 80 + k * 3
        w = 8 + k * 2 + int(math.sin(t / 9 + k) * 2)
        low.fill((220, 220, 190), (252 - w // 2 + int(math.sin(t / 7 + k) * 2), y, w, 1))
    _glow(low, 60, 40, 30, (255, 220, 150), 0.6)
    low.fill((255, 236, 170), (58, 38, 5, 4))


# ================================================================== GEDUNG RESEPSI
def _gedung_static():
    s = pygame.Surface((W, H))
    rng = random.Random(17)
    _grad_box(s, 0, 0, W, 120, (70, 20, 40), (120, 40, 60))
    for x in range(0, W, 10):                                             # tirai beludru
        s.fill((100, 30, 50), (x, 26, 4, 94))
    s.fill((210, 170, 80), (0, 26, W, 4))
    for x in range(0, W, 20):
        pygame.draw.arc(s, (230, 190, 100), (x, 22, 20, 14), math.pi, 2 * math.pi, 2)
    # pelaminan berukir emas
    pygame.draw.ellipse(s, (210, 170, 80), (84, 30, 152, 80))
    s.fill((210, 170, 80), (84, 70, 152, 50))
    pygame.draw.ellipse(s, (250, 240, 220), (92, 38, 136, 70))
    s.fill((250, 240, 220), (92, 72, 136, 48))
    for k in range(9):
        pygame.draw.arc(s, (220, 180, 90), (98 + k * 14, 46, 14, 16), 0, math.pi, 1)
        pygame.draw.circle(s, (220, 180, 90), (105 + k * 14, 66), 2)
    for x in (128, 176):                                                  # kursi pengantin
        s.fill((210, 170, 80), (x, 78, 18, 30))
        pygame.draw.ellipse(s, (210, 170, 80), (x, 70, 18, 16))
        s.fill((180, 30, 50), (x + 3, 80, 12, 18))
        s.fill((180, 30, 50), (x + 1, 98, 16, 6))
    for k in range(30):                                                   # rangkaian bunga
        x = 86 + (k * 11) % 150
        pygame.draw.circle(s, rng.choice([(250, 250, 250), (250, 170, 190), (240, 90, 120)]), (x, 112 + rng.randint(-2, 2)), 3)
        s.set_at((x + 2, 110), (90, 160, 90))
    s.fill((236, 228, 210), (70, 114, 180, 8))
    s.fill((210, 170, 80), (70, 114, 180, 1))
    # lantai & karpet merah
    s.fill((60, 40, 44), (0, 122, W, H - 122))
    pygame.draw.polygon(s, (170, 30, 44), [(140, 122), (180, 122), (230, H), (90, H)])
    pygame.draw.line(s, (210, 170, 80), (140, 122), (90, H))
    pygame.draw.line(s, (210, 170, 80), (180, 122), (230, H))
    # meja tamu bundar & siluet tamu
    for cx, cy in ((34, 136), (282, 136), (54, 156), (264, 158)):
        for k in range(4):
            _person_dark(s, cx - 14 + k * 9, cy - 2, (40, 24, 34))
        pygame.draw.ellipse(s, (250, 250, 246), (cx - 18, cy - 4, 36, 8))
        s.fill((236, 236, 230), (cx - 16, cy, 32, 8))
        pygame.draw.circle(s, (240, 150, 170), (cx, cy - 6), 3)
    # rangkaian bunga berdiri
    for x in (74, 246):
        s.fill((210, 170, 80), (x, 90, 3, 32))
        for k in range(16):
            pygame.draw.circle(s, rng.choice([(250, 250, 250), (250, 170, 190), (240, 220, 120)]),
                               (x + 1 + rng.randint(-8, 8), 84 + rng.randint(-8, 8)), 3)
    return s


def gedung(low, t):
    low.blit(_get("gedung", _gedung_static), (0, 0))
    for cx in (40, 160, 280):
        pygame.draw.line(low, (210, 170, 80), (cx, 26), (cx, 36))
        for k in range(7):
            x = cx - 12 + k * 4
            pygame.draw.line(low, (240, 236, 250), (x, 38), (x, 42 + (k % 3) * 2))
            if (t // 8 + k) % 4 == 0:
                low.set_at((x, 43 + (k % 3) * 2), (255, 255, 255))
        pygame.draw.ellipse(low, (230, 190, 100), (cx - 14, 35, 28, 5))
        _glow(low, cx, 42, 40, (255, 230, 170), 0.4)
    for k in range(10):                                                   # kilau confetti
        x = (k * 61 + t) % W
        y = (k * 29 + t * (1 + k % 2)) % 100 + 30
        low.set_at((x, y), (255, 230, 150))


# ================================================================== RUMAH BARU BERCAT KUNING (siang)
def _rumah_baru_static():
    s = _desa_sky().copy()
    rng = random.Random(21)
    for k, (col, base) in enumerate((((120, 160, 150), 84), ((90, 140, 110), 96))):
        pts = [(0, H)] + [(x, base - int(10 * math.sin(x / (40 + k * 13) + k * 2)) - rng.randint(0, 2)) for x in range(0, W + 8, 8)] + [(W, H)]
        pygame.draw.polygon(s, col, pts)
    s.fill((110, 170, 90), (0, 112, W, H - 112))
    for _ in range(140):
        x, y = rng.randint(0, W - 1), rng.randint(114, H - 1)
        s.set_at((x, y), rng.choice([(90, 150, 76), (130, 190, 100)]))
    # pohon pepaya
    s.fill((150, 140, 100), (34, 60, 3, 56))
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.6
        pygame.draw.line(s, (70, 150, 70), (35, 60), (35 + int(math.cos(a) * 16), 60 + int(math.sin(a) * 12)), 2)
    for k in range(3):
        pygame.draw.ellipse(s, (240, 160, 50) if k else (120, 170, 60), (31 + k * 3, 64, 4, 6))
    # rumah
    s.fill((150, 70, 50), (78, 108, 168, 14))
    for x in range(78, 246, 8):
        for y in range(108, 122, 4):
            s.fill((170, 84, 60), (x + (y // 4 % 2) * 4, y, 7, 3))
    s.fill((246, 214, 96), (84, 62, 156, 48))
    for y in range(66, 108, 6):
        s.fill((236, 202, 86), (84, y, 156, 1))
    pygame.draw.polygon(s, (200, 92, 60), [(70, 64), (110, 34), (214, 34), (254, 64)])
    for k, y in enumerate(range(36, 64, 4)):
        inset = int(40 * (64 - y) / 30)
        for x in range(70 + inset, 254 - inset, 6):
            s.fill((176, 76, 50), (x + (k % 2) * 3, y + 3, 5, 1))
    s.fill((160, 70, 46), (70, 63, 184, 3))
    # teras
    s.fill((236, 230, 220), (120, 104, 84, 6))
    for x in (122, 198):
        s.fill((250, 250, 246), (x, 66, 5, 40))
    s.fill((140, 90, 60), (152, 72, 20, 34))
    s.fill((180, 220, 240), (156, 76, 12, 8))
    s.fill((240, 200, 90), (167, 90, 2, 3))
    for x in (96, 210):
        s.fill((250, 250, 250), (x - 1, 72, 22, 20))
        s.fill((170, 210, 236), (x + 1, 74, 18, 16))
        s.fill((250, 250, 250), (x + 9, 74, 2, 16))
        s.fill((240, 160, 180), (x + 1, 74, 5, 16))
        s.fill((240, 160, 180), (x + 14, 74, 5, 16))
    s.fill((40, 90, 160), (176, 70, 10, 6))
    s.fill((250, 250, 250), (179, 72, 4, 2))
    s.fill((250, 240, 200), (140, 70, 4, 4))
    # pagar putih & bunga Ibu
    for x in range(0, W, 7):
        if not 140 <= x <= 180:
            s.fill((250, 250, 246), (x, 118, 4, 16))
            pygame.draw.polygon(s, (250, 250, 246), [(x, 118), (x + 2, 115), (x + 4, 118)])
    s.fill((236, 236, 230), (0, 122, 140, 2))
    s.fill((236, 236, 230), (184, 122, W - 184, 2))
    for k in range(22):
        x = rng.randint(4, 316)
        if 136 < x < 186:
            continue
        pygame.draw.circle(s, rng.choice([(240, 80, 100), (250, 220, 80), (250, 140, 60), (200, 120, 220)]), (x, 134 + rng.randint(0, 6)), 2)
        s.fill((60, 130, 60), (x, 137, 1, 4))
    pygame.draw.polygon(s, (190, 170, 140), [(146, 122), (178, 122), (196, H), (128, H)])
    for k in range(6):
        pygame.draw.ellipse(s, (210, 196, 170), (140 + (k % 2) * 16 - k, 126 + k * 9, 18, 5))
    return s


def rumah_baru(low, t):
    low.blit(_get("rumah_baru", _rumah_baru_static), (0, 0))
    for i, (x0, y, k) in enumerate(((30, 40, 0.8), (200, 30, 0.7))):
        _cloud(low, (x0 + t * (0.05 + i * 0.02)) % (W + 70) - 40, y, k)
    for k in range(2):                                                    # kupu-kupu
        x = 60 + k * 180 + math.sin(t / 30 + k) * 20
        y = 128 + math.sin(t / 13 + k * 3) * 6
        w = 2 if (t // 5 + k) % 2 else 1
        col = (250, 200, 60) if k else (250, 250, 250)
        low.fill(col, (int(x) - w, int(y), w, 2))
        low.fill(col, (int(x) + 1, int(y), w, 2))


# ================================================================== RUMAH JURAGAN HARTO (megah tapi dingin)
def _juragan_static():
    s = pygame.Surface((W, H))
    rng = random.Random(23)
    s.fill((96, 26, 34), (0, 0, W, 104))
    for y in range(32, 104, 12):
        for x in range((y // 12) % 2 * 10, W, 20):
            pygame.draw.polygon(s, (116, 36, 44), [(x, y - 4), (x + 4, y), (x, y + 4), (x - 4, y)])
    s.fill((200, 160, 70), (0, 26, W, 4))
    s.fill((200, 160, 70), (0, 102, W, 2))
    s.fill((70, 20, 26), (0, 104, W, 18))
    for x in range(0, W, 16):
        pygame.draw.rect(s, (200, 160, 70), (x + 2, 107, 12, 12), 1)
    # lantai marmer
    s.fill((226, 224, 220), (0, 122, W, H - 122))
    for k, y in enumerate(range(122, H, 12)):
        s.fill((200, 198, 194), (0, y, W, 1))
        for x in range((k % 2) * 20, W, 40):
            s.fill((200, 198, 194), (x, y, 1, 12))
    for _ in range(12):
        x, y = rng.randint(0, W - 20), rng.randint(124, H - 4)
        pygame.draw.line(s, (180, 178, 176), (x, y), (x + rng.randint(6, 18), y + rng.randint(-3, 3)))
    # jendela tinggi bertirai tebal
    for x in (14, 262):
        _window_night(s, x + 8, 42, 28, 56, (200, 160, 70), rng, lights=False)
        for k in range(4):
            s.fill((150, 110, 40) if k % 2 else (176, 136, 52), (x + k * 3, 34, 3, 70))
            s.fill((150, 110, 40) if k % 2 else (176, 136, 52), (x + 44 - k * 3, 34, 3, 70))
        s.fill((200, 160, 70), (x - 2, 32, 50, 4))
    # lukisan besar sang juragan
    s.fill((200, 160, 70), (126, 36, 68, 52))
    s.fill((230, 190, 90), (126, 36, 68, 2))
    s.fill((60, 50, 44), (131, 41, 58, 42))
    pygame.draw.circle(s, (180, 130, 90), (160, 58), 9)
    s.fill((30, 30, 34), (151, 47, 18, 5))
    s.fill((40, 30, 26), (155, 61, 10, 2))
    s.fill((20, 20, 24), (157, 55, 2, 2))
    s.fill((20, 20, 24), (162, 55, 2, 2))
    s.fill((200, 160, 70), (142, 68, 36, 15))
    s.fill((230, 200, 100), (158, 70, 3, 13))
    # sofa emas & guci
    s.fill((200, 160, 70), (90, 116, 34, 4))
    s.fill((150, 30, 40), (92, 104, 30, 13))
    s.fill((200, 160, 70), (90, 102, 4, 18))
    s.fill((200, 160, 70), (120, 102, 4, 18))
    for x in (220, 238):
        pygame.draw.ellipse(s, (236, 240, 250), (x, 102, 14, 22))
        s.fill((236, 240, 250), (x + 4, 98, 6, 6))
        for k in range(3):
            pygame.draw.arc(s, (50, 80, 170), (x + 2, 106 + k * 5, 10, 5), 0, math.pi, 1)
    # meja panjang hidangan bekas pesta
    s.fill((200, 160, 70), (40, 140, 2, 12))
    return s


def juragan(low, t):
    low.blit(_get("juragan", _juragan_static), (0, 0))
    cx = 160
    pygame.draw.line(low, (200, 160, 70), (cx, 26), (cx, 32))
    pygame.draw.ellipse(low, (220, 180, 80), (cx - 22, 31, 44, 6))
    for k in range(11):
        x = cx - 20 + k * 4
        pygame.draw.line(low, (240, 240, 250), (x, 37), (x, 41 + (k % 3) * 2))
        if (t // 10 + k) % 5 == 0:
            low.set_at((x, 42 + (k % 3) * 2), (255, 255, 255))
    _tint(low, (190, 196, 220))
    _glow(low, cx, 40, 54, (255, 220, 150), 0.35)


# ================================================================== RUMAH KONTRAKAN (sederhana, hangat)
def _kontrakan_static():
    s = pygame.Surface((W, H))
    rng = random.Random(29)
    s.fill((178, 204, 216), (0, 0, W, 116))
    for x in range(0, W, 40):
        s.fill((160, 186, 200), (x, 26, 1, 90))
    s.fill((150, 120, 90), (0, 26, W, 4))
    s.fill((140, 112, 84), (0, 112, W, 4))
    _plank_floor(s, 116, (170, 130, 90), (160, 122, 84), (138, 102, 70), rng)
    # jendela bertirai bunga
    s.fill((250, 250, 250), (34, 42, 56, 44))
    _grad_box(s, 37, 45, 50, 38, (150, 200, 240), (220, 236, 246))
    s.fill((110, 170, 100), (37, 72, 50, 11))
    s.fill((250, 250, 250), (61, 45, 2, 38))
    for side in (0, 1):
        for k in range(4):
            x = 30 + side * 52 + (k if side == 0 else -k)
            s.fill((246, 236, 220), (x, 38, 10, 52))
        for k in range(8):
            pygame.draw.circle(s, (240, 130, 150), (34 + side * 52 + (k % 2) * 4, 42 + k * 6), 1)
    s.fill((150, 120, 90), (26, 37, 72, 2))
    # rak perkakas kue Laras
    s.fill((150, 110, 76), (108, 74, 56, 3))
    s.fill((150, 110, 76), (108, 96, 56, 3))
    s.fill((240, 240, 236), (112, 62, 16, 12))
    s.fill((60, 60, 66), (114, 64, 9, 7))
    s.fill((250, 120, 60), (124, 66, 2, 2))
    s.fill((220, 80, 90), (132, 64, 8, 10))
    s.fill((240, 240, 240), (140, 60, 2, 14))
    for k in range(3):
        s.fill((250, 200, 210) if k % 2 else (250, 230, 236), (112, 88 - k * 5, 22, 5))
        s.fill((220, 120, 140), (122, 88 - k * 5, 2, 5))
    for k in range(4):
        pygame.draw.ellipse(s, (230, 230, 236), (138 + k * 6, 88, 6, 8))
    # kalender & jam
    s.fill((244, 240, 230), (180, 46, 16, 22))
    s.fill((40, 130, 90), (180, 46, 16, 6))
    for r in range(3):
        for c in range(4):
            s.fill((110, 110, 110), (182 + c * 3, 55 + r * 4, 2, 2))
    # meja TV
    s.fill((130, 90, 60), (226, 112, 50, 4))
    s.fill((110, 76, 50), (228, 116, 4, 32))
    s.fill((110, 76, 50), (270, 116, 4, 32))
    s.fill((150, 110, 76), (232, 124, 38, 2))
    s.fill((60, 60, 66), (230, 84, 42, 28))
    s.fill((30, 34, 40), (233, 87, 30, 22))
    s.fill((180, 180, 186), (266, 90, 3, 3))
    s.fill((180, 180, 186), (266, 96, 3, 3))
    pygame.draw.line(s, (60, 60, 66), (244, 84), (236, 70))
    pygame.draw.line(s, (60, 60, 66), (252, 84), (262, 72))
    # kursi plastik hijau
    for x in (94, 290):
        s.fill((60, 160, 100), (x, 120, 18, 4))
        s.fill((60, 160, 100), (x + 1, 104, 16, 16))
        for k in range(3):
            s.fill((80, 190, 120), (x + 3, 106 + k * 4, 12, 2))
        for lx in (0, 15):
            s.fill((50, 140, 86), (x + lx, 124, 3, 22))
    # pintu dapur bertirai
    s.fill((120, 90, 60), (8, 48, 2, 68))
    s.fill((120, 90, 60), (8, 48, 18, 2))
    for k in range(3):
        s.fill((200, 120, 60) if k % 2 else (230, 160, 80), (10 + k * 5, 50, 5, 40))
    return s


def kontrakan(low, t):
    low.blit(_get("kontrakan", _kontrakan_static), (0, 0))
    # jam dinding
    pygame.draw.circle(low, (90, 90, 96), (214, 52), 7)
    pygame.draw.circle(low, (250, 250, 250), (214, 52), 6)
    a = t / 60 * math.pi / 30 - math.pi / 2
    pygame.draw.line(low, (30, 30, 30), (214, 52), (214 + int(math.cos(a) * 5), 52 + int(math.sin(a) * 5)))
    pygame.draw.line(low, (30, 30, 30), (214, 52), (216, 49), 2)
    # TV menyala: gambar berganti
    c = [(90, 150, 210), (200, 140, 90), (120, 190, 120)][(t // 90) % 3]
    low.fill(c, (234, 88, 28, 20))
    low.fill(_shade(c, 50), (236, 90, 10, 4))
    for y in range(88, 108, 2):
        low.fill(_shade(c, -20), (234, y, 28, 1))


# ================================================================== RUMAH SAKIT
def _rs_static():
    s = pygame.Surface((W, H))
    rng = random.Random(31)
    s.fill((228, 238, 234), (0, 0, W, 96))
    s.fill((150, 200, 184), (0, 96, W, 22))
    s.fill((120, 176, 160), (0, 95, W, 2))
    s.fill((200, 220, 214), (0, 26, W, 4))
    for x in range(0, W, 32):
        s.fill((236, 244, 242), (x + 4, 26, 24, 2))
    s.fill((200, 206, 200), (0, 118, W, H - 118))
    _tiles(s, 118, H, (206, 212, 206), (196, 204, 198), 16, 10, (180, 188, 182))
    for _ in range(80):
        s.set_at((rng.randint(0, W - 1), rng.randint(119, H - 1)), (170, 180, 176))
    # tirai pemisah
    s.fill((170, 176, 186), (0, 30, W, 2))
    for k in range(7):
        s.fill((150, 196, 220) if k % 2 else (170, 210, 230), (k * 5, 32, 5, 84))
    for x in range(2, 36, 5):
        s.fill((140, 140, 150), (x, 30, 2, 3))
    # panel kepala ranjang: oksigen & lampu
    s.fill((236, 236, 230), (64, 52, 70, 16))
    s.fill((60, 160, 120), (70, 56, 8, 8))
    s.fill((220, 220, 220), (82, 56, 8, 8))
    s.fill((240, 240, 200), (100, 54, 30, 4))
    s.fill((80, 80, 90), (73, 64, 2, 8))
    # monitor jantung di lengan
    s.fill((120, 126, 136), (42, 72, 22, 2))
    s.fill((40, 44, 52), (18, 56, 34, 26))
    s.fill((24, 28, 34), (20, 58, 30, 22))
    # tiang infus
    s.fill((160, 166, 176), (58, 40, 2, 106))
    pygame.draw.ellipse(s, (120, 126, 136), (50, 144, 18, 4))
    s.fill((224, 240, 250), (53, 40, 12, 16))
    s.fill((200, 226, 240), (55, 48, 8, 6))
    pygame.draw.lines(s, (220, 236, 246), False, [(59, 56), (66, 80), (84, 104)])
    # ranjang
    s.fill((200, 206, 214), (66, 92, 6, 34))
    s.fill((200, 206, 214), (194, 104, 4, 22))
    s.fill((170, 176, 186), (70, 112, 128, 6))
    s.fill((250, 250, 250), (72, 104, 124, 9))
    s.fill((140, 146, 156), (76, 118, 3, 26))
    s.fill((140, 146, 156), (188, 118, 3, 26))
    for x in (77, 189):
        pygame.draw.circle(s, (60, 60, 66), (x + 1, 145), 2)
    pygame.draw.ellipse(s, (250, 250, 250), (74, 96, 30, 11))
    s.fill((190, 210, 220), (100, 112, 98, 2))
    for x in range(104, 196, 10):
        s.fill((200, 206, 214), (x, 104, 1, 8))
    # nakas: bunga, termos, toples sambal teri
    s.fill((236, 230, 214), (238, 110, 26, 36))
    s.fill((220, 214, 196), (238, 110, 26, 3))
    s.fill((200, 194, 176), (240, 126, 22, 1))
    s.fill((180, 220, 236), (242, 96, 6, 14))
    for k in range(4):
        pygame.draw.circle(s, [(240, 200, 60), (240, 120, 140)][k % 2], (243 + k * 2, 92 - (k % 2) * 3), 2)
    s.fill((200, 60, 60), (251, 94, 6, 16))
    s.fill((240, 240, 240), (251, 98, 6, 2))
    s.fill((180, 60, 40), (258, 102, 5, 8))
    s.fill((230, 220, 200), (258, 101, 5, 2))
    # jendela hujan bertirai lipat
    s.fill((150, 160, 170), (232, 38, 72, 52))
    s.fill((110, 130, 150), (235, 41, 66, 46))
    for k in range(4):
        s.fill((170, 190, 200), (235, 41 + k * 3, 66, 2))
    s.fill((150, 160, 170), (267, 41, 2, 46))
    s.fill((180, 190, 196), (228, 88, 80, 3))
    return s


def rs(low, t):
    import sprites as sp
    import data
    low.blit(_get("rs", _rs_static), (0, 0))
    for k in range(14):
        x = 236 + (k * 11 + t // 2) % 64
        y = 54 + (k * 17 + t * 2) % 32
        pygame.draw.line(low, (190, 210, 230), (x, y), (x - 1, y + 4))
    beat = 50 + (t // 300) * 10                                           # detak makin lambat
    pts = []
    for x in range(28):
        ph = (x + t // 2) % beat
        pts.append((21 + x, 70 - (7 if ph == 0 else (-3 if ph == 1 else 0))))
    pygame.draw.lines(low, (90, 230, 120), False, pts, 1)
    low.fill((230, 90, 90), (22, 60, 2, 2))
    low.fill((90, 230, 120), (40, 60, 8, 2))
    terbaring(low, data.PLAYER_LOOK, t)


def terbaring(low, lk, t):
    """Pasien terbaring telentang: kepala di bantal, badan di bawah selimut, lengan berinfus."""
    skin = lk.get("skin", (196, 146, 100))
    hair = lk.get("hair", (30, 25, 25))
    breathe = 1 if (t // 50) % 2 else 0
    # badan di bawah selimut (naik-turun pelan karena bernapas)
    pygame.draw.ellipse(low, (150, 190, 214), (96, 98 - breathe, 98, 16))
    low.fill((150, 190, 214), (100, 104, 94, 9))
    pygame.draw.ellipse(low, (170, 206, 226), (98, 99 - breathe, 94, 6))
    for k in range(4):
        pygame.draw.line(low, (130, 170, 196), (112 + k * 20, 104), (120 + k * 20, 111))
    pygame.draw.ellipse(low, (150, 190, 214), (172, 96, 18, 10))           # ujung kaki
    # baju pasien di bahu
    low.fill((190, 214, 230), (92, 101, 10, 7))
    for y in (102, 105):
        low.fill((150, 186, 210), (92, y, 10, 1))
    # kepala di bantal
    if lk.get("hat") == "hijab":
        pygame.draw.circle(low, lk.get("hatc", (200, 190, 160)), (87, 100), 7)
        pygame.draw.circle(low, skin, (88, 101), 4)
    else:
        pygame.draw.circle(low, hair, (85, 99), 6)
        pygame.draw.circle(low, skin, (88, 101), 5)
        low.fill(hair, (84, 95, 8, 3))
    low.fill((60, 40, 36), (87, 100, 2, 1))                                # mata terpejam
    low.fill((60, 40, 36), (91, 100, 2, 1))
    low.fill(_shade(skin, -40), (89, 104, 3, 1))
    low.fill((220, 236, 246), (93, 99, 1, 3))                              # selang oksigen
    # lengan berinfus di atas selimut
    low.fill(skin, (100, 106, 26, 3))
    low.fill(_shade(skin, -20), (100, 108, 26, 1))
    pygame.draw.circle(low, skin, (127, 107), 2)
    low.fill((250, 250, 250), (110, 105, 5, 4))


def rs_over(scr, t):
    """Selimut di atas tokoh yang terbaring."""
    from engine import S
    y0 = (104 - 30) * S
    pygame.draw.rect(scr, (150, 190, 214), (106 * S, y0, 90 * S, 11 * S), border_radius=6)
    pygame.draw.rect(scr, (170, 206, 226), (106 * S, y0, 90 * S, 3 * S), border_radius=6)
    for k in range(4):
        pygame.draw.line(scr, (136, 176, 200), ((120 + k * 20) * S, y0 + 4 * S), ((128 + k * 20) * S, y0 + 10 * S), 3)


# ================================================================== MAKAM (gerimis)
def _makam_static():
    s = pygame.Surface((W, H))
    rng = random.Random(37)
    _grad_box(s, 0, 0, W, 100, (96, 104, 120), (150, 156, 164))
    for k, (col, base) in enumerate((((112, 124, 126), 86), ((92, 110, 100), 98))):
        pts = [(0, H)] + [(x, base - int(8 * math.sin(x / (30 + k * 11) + k)) - rng.randint(0, 2)) for x in range(0, W + 6, 6)] + [(W, H)]
        pygame.draw.polygon(s, col, pts)
    for x in range(0, W, 9):                                              # rumpun bambu
        h = rng.randint(20, 40)
        pygame.draw.line(s, (70, 96, 80), (x, 100), (x + rng.randint(-4, 4), 100 - h), 2)
        for k in range(3):
            s.fill((80, 110, 86), (x - 3 + rng.randint(-2, 2), 100 - h + k * 6, 6, 2))
    s.fill((80, 108, 76), (0, 104, W, H - 104))
    for _ in range(160):
        s.set_at((rng.randint(0, W - 1), rng.randint(105, H - 1)), rng.choice([(70, 96, 66), (96, 124, 86)]))
    pygame.draw.polygon(s, (120, 100, 80), [(0, 150), (W, 140), (W, 150), (0, 160)])
    # makam lama berkijing
    for x, y in ((20, 110), (60, 108), (250, 110), (290, 112), (40, 126), (276, 128)):
        s.fill((170, 170, 164), (x, y, 22, 8))
        s.fill((190, 190, 184), (x, y, 22, 2))
        s.fill((210, 210, 204), (x + 2, y - 10, 5, 12))
        pygame.draw.polygon(s, (210, 210, 204), [(x + 2, y - 10), (x + 4, y - 13), (x + 7, y - 10)])
        s.fill((120, 120, 116), (x + 3, y - 6, 3, 1))
        for k in range(3):
            s.set_at((x + 8 + k * 4, y + 1), (80, 120, 60))
    # pohon kamboja
    for tx, sc in ((208, 1.0), (86, 0.8)):
        pygame.draw.line(s, (90, 74, 64), (tx, 108), (tx - 4, int(108 - 56 * sc)), 5)
        pygame.draw.line(s, (90, 74, 64), (tx - 3, int(108 - 36 * sc)), (tx - 22, int(108 - 52 * sc)), 3)
        pygame.draw.line(s, (90, 74, 64), (tx - 2, int(108 - 44 * sc)), (tx + 20, int(108 - 60 * sc)), 3)
        for dx, dy in ((-24, -54), (-14, -60), (18, -62), (8, -66), (-4, -58), (24, -56)):
            x, y = tx + int(dx * sc), 108 + int(dy * sc)
            pygame.draw.circle(s, (64, 112, 66), (x, y), int(9 * sc))
            pygame.draw.circle(s, (80, 130, 76), (x - 2, y - 2), int(5 * sc))
            for k in range(3):
                s.fill((252, 248, 230), (x + rng.randint(-5, 5), y + rng.randint(-5, 3), 2, 2))
                s.set_at((x + rng.randint(-4, 4), y + rng.randint(-4, 2)), (250, 220, 120))
    # makam baru: tanah merah, nisan kayu, bunga tabur, payung hitam
    pygame.draw.ellipse(s, (110, 60, 44), (112, 112, 92, 24))
    pygame.draw.ellipse(s, (140, 76, 52), (118, 110, 80, 16))
    for _ in range(40):
        s.set_at((rng.randint(122, 192), rng.randint(112, 124)), (160, 92, 64))
    for x in (124, 188):
        s.fill((236, 230, 214), (x, 92, 7, 26))
        pygame.draw.polygon(s, (236, 230, 214), [(x, 92), (x + 3, 88), (x + 7, 92)])
        s.fill((60, 60, 60), (x + 2, 98, 3, 1))
        s.fill((60, 60, 60), (x + 1, 101, 5, 1))
    for k in range(40):
        pygame.draw.circle(s, rng.choice([(240, 90, 120), (250, 250, 240), (250, 200, 80), (200, 60, 90)]),
                           (128 + rng.randint(0, 58), 112 + rng.randint(0, 10)), 1)
    for k in range(12):
        s.fill((80, 150, 70), (130 + rng.randint(0, 50), 113 + rng.randint(0, 8), 2, 1))
    s.fill((180, 120, 70), (198, 120, 14, 8))
    for k in range(4):
        s.fill((150, 96, 56), (199 + k * 3, 121, 1, 6))
    for k in range(5):
        pygame.draw.circle(s, rng.choice([(240, 90, 120), (250, 250, 240)]), (200 + k * 2, 119), 1)
    s.fill((40, 40, 46), (110, 86, 2, 30))
    pygame.draw.polygon(s, (30, 30, 36), [(96, 90), (111, 78), (126, 90)])
    pygame.draw.arc(s, (30, 30, 36), (106, 112, 6, 6), math.pi, 2 * math.pi, 1)
    return s


def makam(low, t):
    low.blit(_get("makam", _makam_static), (0, 0))
    _rain(low, t, 70)
    for k in range(5):                                                    # riak genangan
        x = 40 + k * 60 + (k * 13) % 20
        r = (t // 3 + k * 7) % 12
        pygame.draw.ellipse(low, (150, 170, 176), (x - r, 152 - r // 3, r * 2, max(1, r // 2)), 1)


# ================================================================== RUMAH PORAK-PORANDA (malam, polisi)
def _rusak_static():
    s = pygame.Surface((W, H))
    rng = random.Random(41)
    _grad_box(s, 0, 0, W, 120, (16, 18, 38), (44, 40, 64))
    for _ in range(20):
        s.set_at((rng.randint(0, W - 1), rng.randint(0, 60)), (180, 180, 210))
    for x, w, h in ((0, 60, 34), (250, 70, 40)):                          # rumah tetangga
        s.fill((40, 36, 50), (x, 120 - h, w, h))
        pygame.draw.polygon(s, (30, 26, 40), [(x - 4, 120 - h), (x + w // 2, 120 - h - 16), (x + w + 4, 120 - h)])
        s.fill((240, 200, 120), (x + 12, 120 - h + 10, 8, 7))
    s.fill((56, 50, 46), (0, 120, W, H - 120))
    for _ in range(60):
        s.set_at((rng.randint(0, W - 1), rng.randint(121, H - 1)), (70, 64, 58))
    # rumah keluarga: dinding gedek koyak
    s.fill((130, 106, 80), (96, 58, 140, 62))
    for y in range(60, 120, 5):
        for x in range(96 + (y // 5 % 2) * 5, 236, 10):
            s.fill((116, 94, 70), (x, y, 5, 4))
    pygame.draw.polygon(s, (90, 44, 40), [(86, 60), (166, 24), (246, 60)])
    for k, y in enumerate(range(30, 60, 4)):
        inset = int(80 * (60 - y) / 36)
        for x in range(86 + inset, 246 - inset, 6):
            s.fill((110, 54, 48), (x + (k % 2) * 3, y + 2, 5, 1))
    pygame.draw.polygon(s, (16, 18, 38), [(144, 30), (180, 34), (172, 50), (150, 48)])
    for k in range(6):
        s.fill((110, 54, 48), (146 + k * 5, 50 + (k % 3) * 3, 4, 2))
    pygame.draw.polygon(s, (16, 14, 20), [(110, 80), (130, 96), (104, 110)])
    for wx in (112, 200):
        s.fill((24, 24, 32), (wx, 74, 24, 20))
        pygame.draw.lines(s, (170, 190, 210), False, [(wx, 74), (wx + 10, 84), (wx + 24, 76)])
        pygame.draw.lines(s, (170, 190, 210), False, [(wx + 10, 84), (wx + 6, 94)])
        pygame.draw.lines(s, (170, 190, 210), False, [(wx + 10, 84), (wx + 20, 94)])
    s.fill((20, 16, 14), (156, 82, 24, 38))
    pygame.draw.polygon(s, (100, 70, 46), [(150, 122), (184, 112), (190, 124), (156, 132)])
    for k in range(4):
        pygame.draw.line(s, (80, 54, 36), (156 + k * 8, 128 - k * 2), (160 + k * 8, 118 - k * 2))
    # barang berserakan: TV pecah, kursi terguling, baju, piring
    s.fill((50, 50, 56), (40, 132, 22, 16))
    s.fill((20, 22, 26), (43, 135, 16, 10))
    pygame.draw.lines(s, (180, 200, 220), False, [(46, 136), (52, 142), (56, 137)])
    pygame.draw.line(s, (60, 150, 90), (224, 140), (240, 128), 3)
    pygame.draw.line(s, (60, 150, 90), (232, 146), (244, 136), 2)
    for k in range(10):
        x = rng.randint(70, 250)
        y = rng.randint(128, 156)
        col = rng.choice([(200, 60, 70), (60, 100, 170), (230, 220, 200), (220, 180, 70)])
        pygame.draw.polygon(s, col, [(x, y), (x + 8, y - 2), (x + 10, y + 3), (x + 2, y + 5)])
    for k in range(6):
        pygame.draw.polygon(s, (230, 230, 230), [(80 + k * 30, 150), (84 + k * 30, 147), (86 + k * 30, 151)])
    # foto keluarga jatuh di tanah
    s.fill((92, 66, 30), (190, 146, 14, 10))
    s.fill((220, 210, 186), (191, 147, 12, 8))
    pygame.draw.line(s, (240, 240, 250), (191, 147), (202, 154))
    # kerumunan warga
    for k in range(9):
        _person_dark(s, 8 + k * 9 + (k % 2) * 3, 128 + (k % 2) * 2, (24, 22, 32), 20 + k % 3 * 2)
    for k in range(5):
        _person_dark(s, 258 + k * 11, 128 + (k % 2), (24, 22, 32), 20)
    # garis polisi
    for x in range(0, W, 12):
        pygame.draw.line(s, (250, 210, 40) if (x // 12) % 2 else (30, 30, 30), (x, 116 + x // 40), (x + 12, 116 + (x + 12) // 40), 2)
    return s


def rusak(low, t):
    low.blit(_get("rusak", _rusak_static), (0, 0))
    on = (t // 10) % 2
    _glow(low, 280, 120, 70, (220, 40, 40) if on else (40, 80, 240), 0.5)
    # mobil polisi
    x = 262
    pygame.draw.rect(low, (236, 236, 240), (x, 132, 58, 14), border_radius=3)
    pygame.draw.rect(low, (236, 236, 240), (x + 10, 124, 34, 10), border_radius=3)
    pygame.draw.rect(low, (40, 60, 90), (x + 13, 126, 12, 7))
    pygame.draw.rect(low, (40, 60, 90), (x + 28, 126, 12, 7))
    pygame.draw.rect(low, (40, 70, 160), (x, 138, 58, 3))
    pygame.draw.rect(low, (240, 60, 60) if on else (90, 30, 30), (x + 18, 120, 8, 4))
    pygame.draw.rect(low, (30, 50, 120) if on else (70, 110, 255), (x + 28, 120, 8, 4))
    for wx in (x + 10, x + 46):
        pygame.draw.circle(low, (20, 20, 24), (wx, 147), 5)
        pygame.draw.circle(low, (140, 140, 150), (wx, 147), 2)
    pygame.draw.rect(low, (255, 250, 200), (x, 135, 3, 3))
    _rain(low, t, 18, (90, 90, 120))


# ================================================================== SEL TAHANAN
def _penjara_static():
    s = pygame.Surface((W, H))
    rng = random.Random(43)
    _grad_box(s, 0, 0, W, 120, (70, 72, 78), (92, 94, 98))
    for y in range(30, 120, 10):
        for x in range((y // 10 % 2) * 14, W, 28):
            s.fill((80, 82, 88), (x, y, 27, 1))
            s.fill((80, 82, 88), (x, y, 1, 10))
    for _ in range(8):
        x, y = rng.randint(0, W - 30), rng.randint(40, 110)
        blot = pygame.Surface((28, 18), pygame.SRCALPHA)
        pygame.draw.ellipse(blot, (40, 44, 40, 50), (0, 0, 28, 18))
        s.blit(blot, (x, y))
    pygame.draw.lines(s, (50, 52, 58), False, [(40, 30), (46, 50), (40, 66), (48, 84)])
    for k in range(4):                                                    # coretan hitung hari
        x0 = 196 + k * 16
        for i in range(4):
            s.fill((170, 170, 176), (x0 + i * 3, 70, 1, 10))
        pygame.draw.line(s, (170, 170, 176), (x0 - 1, 78), (x0 + 11, 71))
    s.fill((60, 62, 66), (0, 120, W, H - 120))
    for _ in range(90):
        s.set_at((rng.randint(0, W - 1), rng.randint(121, H - 1)), (74, 76, 80))
    # jendela kecil berjeruji tinggi
    s.fill((50, 52, 56), (130, 34, 44, 24))
    _grad_box(s, 133, 37, 38, 18, (20, 26, 60), (40, 50, 90))
    pygame.draw.circle(s, (240, 236, 210), (162, 44), 3)
    for x in range(136, 172, 7):
        s.fill((30, 30, 34), (x, 37, 2, 18))
    # bale beton & tikar tipis
    s.fill((110, 110, 112), (20, 120, 100, 10))
    s.fill((126, 126, 128), (20, 120, 100, 2))
    s.fill((90, 90, 92), (22, 130, 96, 18))
    s.fill((180, 160, 110), (26, 114, 90, 6))
    for x in range(28, 114, 5):
        s.fill((160, 140, 92), (x, 114, 2, 6))
    s.fill((110, 120, 90), (92, 110, 22, 6))
    # ember, piring nasi, gelas plastik
    s.fill((60, 120, 200), (262, 132, 14, 14))
    s.fill((40, 90, 160), (262, 132, 14, 2))
    pygame.draw.ellipse(s, (220, 220, 214), (218, 146, 20, 5))
    pygame.draw.ellipse(s, (250, 250, 246), (222, 144, 12, 4))
    s.fill((220, 90, 60), (242, 140, 5, 8))
    return s


def penjara(low, t):
    low.blit(_get("penjara", _penjara_static), (0, 0))
    beam = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.polygon(beam, (200, 210, 240, 34), [(133, 55), (171, 55), (230, 150), (120, 150)])
    low.blit(beam, (0, 0))
    if (t // 200) % 3 == 0:                                               # tetesan air
        y = 40 + (t % 200) // 2
        if y < 120:
            low.set_at((60, y), (160, 180, 200))


def penjara_over(scr, t):
    """Jeruji di depan tokoh."""
    from engine import SW, SH, S
    for x in range(0, 320, 26):
        pygame.draw.rect(scr, (34, 34, 40), (x * S, 0, 5 * S, SH))
        pygame.draw.rect(scr, (70, 70, 80), (x * S + 4, 0, 4, SH))
    for y in (2, 118):
        pygame.draw.rect(scr, (34, 34, 40), (0, y * S, SW, 5 * S))
        pygame.draw.rect(scr, (70, 70, 80), (0, y * S + 4, SW, 4))


# ================================================================== MINIGAME KERJA (layar penuh 320x180)
def _hills(s, layers, rng):
    for col, base, amp, per in layers:
        pts = [(0, H)] + [(x, base - int(amp * math.sin(x / per + base)) - rng.randint(0, 2)) for x in range(0, W + 6, 6)] + [(W, H)]
        pygame.draw.polygon(s, col, pts)


def _treeline(s, y, col, rng, n=40):
    for _ in range(n):
        x = rng.randint(-6, W + 6)
        r = rng.randint(4, 8)
        pygame.draw.circle(s, col, (x, y - r // 2), r)
        pygame.draw.circle(s, _shade(col, 14), (x - 1, y - r // 2 - 2), max(2, r - 3))


def _birds(low, t, y0=40, n=3, col=(60, 60, 70)):
    for i in range(n):
        bx = (t * 0.4 + i * 50) % (W + 40) - 20
        by = y0 + i * 6 + math.sin(t / 10 + i) * 2
        w = 2 if (t // 8 + i) % 2 else 1
        pygame.draw.line(low, col, (bx - 3, by - w + 1), (bx, by + 1))
        pygame.draw.line(low, col, (bx, by + 1), (bx + 3, by - w + 1))


def _k_sawah():
    s = _desa_sky().copy()
    rng = random.Random(51)
    _hills(s, (((120, 160, 160), 74, 10, 30), ((96, 146, 120), 86, 8, 22)), rng)
    _treeline(s, 96, (60, 116, 70), rng, 50)
    for x, h in ((24, 40), (296, 46), (270, 36)):
        _palm(s, x, 98, h, rng.choice((-3, 3)), rng)
    s.fill((116, 176, 76), (0, 96, W, H - 96))
    for y in range(98, 150, 5):
        s.fill((104, 164, 70), (0, y, W, 1))
    # gubuk sawah
    s.fill((120, 90, 56), (238, 76, 2, 22))
    s.fill((120, 90, 56), (268, 76, 2, 22))
    s.fill((150, 116, 70), (236, 88, 36, 3))
    pygame.draw.polygon(s, (176, 150, 90), [(230, 78), (254, 64), (278, 78)])
    for k in range(6):
        pygame.draw.line(s, (150, 124, 70), (236 + k * 7, 77), (254, 65))
    # orang-orangan sawah
    s.fill((110, 80, 50), (196, 70, 2, 30))
    s.fill((110, 80, 50), (186, 78, 22, 2))
    s.fill((200, 60, 60), (191, 76, 12, 10))
    pygame.draw.circle(s, (230, 210, 160), (197, 70), 4)
    pygame.draw.polygon(s, (190, 160, 90), [(190, 68), (197, 61), (204, 68)])
    for x in (186, 207):
        s.fill((200, 200, 210), (x, 80, 2, 3))
    # pematang & saluran air
    s.fill((150, 120, 76), (0, 150, W, 9))
    s.fill((170, 140, 92), (0, 150, W, 2))
    s.fill((96, 150, 190), (0, 159, W, 7))
    s.fill((80, 130, 70), (0, 166, W, H - 166))
    for _ in range(80):
        s.set_at((rng.randint(0, W - 1), rng.randint(166, H - 1)), (100, 156, 80))
    return s


def kerja_sawah(low, t):
    low.blit(_get("k_sawah", _k_sawah), (0, 0))
    for i, (x0, y, k) in enumerate(((40, 34, 0.8), (190, 26, 0.7))):
        _cloud(low, (x0 + t * (0.05 + i * 0.02)) % (W + 70) - 40, y, k)
    _birds(low, t, 40)
    for k in range(10):
        x = (k * 37 + t // 3) % W
        if (t // 9 + k) % 3:
            low.fill((190, 226, 250), (x, 161 + k % 4, 4, 1))
    for i, x in enumerate((206, 186)):                                     # kaleng orang-orangan bergoyang
        low.set_at((x + int(math.sin(t / 8 + i) * 1.5), 84), (220, 220, 230))


def _k_tambang():
    s = pygame.Surface((W, H))
    rng = random.Random(53)
    _grad_box(s, 0, 0, W, 90, (206, 170, 130), (240, 220, 190))
    _hills(s, (((170, 140, 110), 64, 6, 40),), rng)
    # dinding tambang berundak dengan lapisan batu bara
    for k in range(6):
        y = 64 + k * 14
        col = _shade((150, 110, 74), -k * 8)
        inset = k * 18
        pygame.draw.polygon(s, col, [(0, y), (W, y - 4), (W, y + 14), (0, y + 18)])
        s.fill(_shade(col, 18), (0, y, W, 2))
        s.fill((34, 32, 36), (0, y + 8, W, 3))
        for _ in range(12):
            s.set_at((rng.randint(0, W - 1), y + rng.randint(3, 14)), _shade(col, -20))
        if k == 2:
            # ekskavator di undakan
            ex, ey = 230 - inset, y + 2
            s.fill((40, 40, 44), (ex - 2, ey - 3, 30, 4))
            s.fill((240, 190, 40), (ex, ey - 13, 22, 10))
            s.fill((60, 70, 80), (ex + 14, ey - 18, 9, 6))
            pygame.draw.line(s, (220, 170, 30), (ex + 4, ey - 12), (ex - 14, ey - 24), 3)
            pygame.draw.line(s, (220, 170, 30), (ex - 14, ey - 24), (ex - 24, ey - 10), 2)
            pygame.draw.polygon(s, (90, 80, 70), [(ex - 28, ey - 10), (ex - 20, ey - 10), (ex - 22, ey - 5)])
        if k == 1:
            for tx in (60, 120):                                           # truk jauh
                s.fill((220, 90, 50), (tx, y - 6, 14, 6))
                s.fill((240, 240, 236), (tx + 14, y - 5, 5, 5))
                pygame.draw.circle(s, (30, 30, 30), (tx + 3, y), 2)
                pygame.draw.circle(s, (30, 30, 30), (tx + 16, y), 2)
    s.fill((116, 84, 56), (0, 148, W, H - 148))
    for y in (156, 166):                                                   # jejak ban
        for x in range(0, W, 8):
            s.fill((96, 68, 44), (x, y, 5, 2))
    # papan K3
    s.fill((90, 90, 90), (296, 120, 2, 30))
    s.fill((250, 250, 250), (284, 108, 26, 16))
    s.fill((40, 160, 70), (294, 111, 6, 10))
    s.fill((40, 160, 70), (292, 113, 10, 6))
    return s


def kerja_tambang(low, t):
    low.blit(_get("k_tambang", _k_tambang), (0, 0))
    dust = pygame.Surface((W, H), pygame.SRCALPHA)
    for k in range(8):
        x = (k * 47 + t * 0.4) % (W + 60) - 30
        pygame.draw.ellipse(dust, (230, 200, 160, 40), (x, 120 + (k % 3) * 8, 50, 14))
    low.blit(dust, (0, 0))


def _k_sawit():
    s = pygame.Surface((W, H))
    rng = random.Random(55)
    _grad_box(s, 0, 0, W, 110, (120, 190, 236), (220, 240, 246))
    s.fill((70, 130, 66), (0, 96, W, H - 96))
    # deretan sawit menjauh (perspektif)
    for depth, (y, sc, col) in enumerate(((98, 0.45, (60, 110, 70)), (106, 0.65, (50, 120, 60)))):
        for x in range(-10 + depth * 17, W + 20, int(46 * sc + 10)):
            tx = x + rng.randint(-3, 3)
            s.fill((100, 80, 56), (tx, int(y - 40 * sc), max(2, int(5 * sc)), int(40 * sc)))
            for a in range(8):
                ang = math.radians(-190 + a * 26)
                pygame.draw.line(s, _shade(col, (a % 2) * 16), (tx + 1, int(y - 40 * sc)),
                                 (tx + 1 + int(math.cos(ang) * 26 * sc), int(y - 40 * sc + 4 + math.sin(ang) * 18 * sc)), 2)
    # jalan tanah & angkong berisi tandan
    pygame.draw.polygon(s, (170, 130, 86), [(150, 108), (176, 108), (240, H), (90, H)])
    for y in range(112, H, 6):
        s.fill((150, 112, 72), (100 + (y - 108) // 2, y, 6, 1))
    s.fill((60, 60, 66), (262, 150, 26, 10))
    pygame.draw.circle(s, (30, 30, 30), (290, 160), 4)
    pygame.draw.line(s, (90, 70, 50), (262, 152), (246, 146), 2)
    for k in range(5):
        pygame.draw.circle(s, (210, 90, 40), (266 + k * 5, 148 - (k % 2) * 3), 3)
    for _ in range(140):
        s.set_at((rng.randint(0, W - 1), rng.randint(110, H - 1)), rng.choice([(60, 116, 56), (90, 150, 76)]))
    return s


def kerja_sawit(low, t):
    low.blit(_get("k_sawit", _k_sawit), (0, 0))
    ray = pygame.Surface((W, H), pygame.SRCALPHA)
    for k in range(3):
        x = 40 + k * 90 + int(math.sin(t / 80 + k) * 6)
        pygame.draw.polygon(ray, (255, 250, 210, 26), [(x, 0), (x + 20, 0), (x + 60, 150), (x + 30, 150)])
    low.blit(ray, (0, 0))
    _birds(low, t, 30, 2)


def _k_bengkel():
    s = pygame.Surface((W, H))
    rng = random.Random(57)
    s.fill((196, 188, 170), (0, 0, W, 100))
    for y in range(100, 140, 6):                                           # dinding bata bawah
        for x in range((y // 6 % 2) * 7, W, 14):
            s.fill((150, 90, 70), (x, y, 13, 5))
    s.fill((120, 70, 56), (0, 100, W, 40))
    for y in range(100, 140, 6):
        for x in range((y // 6 % 2) * 7, W, 14):
            s.fill((160, 98, 74), (x, y, 13, 5))
    # papan perkakas
    s.fill((170, 130, 90), (14, 20, 84, 50))
    for y in range(24, 68, 5):
        for x in range(18, 96, 5):
            s.set_at((x, y), (130, 96, 64))
    for k in range(6):
        x = 22 + k * 12
        s.fill((150, 156, 166), (x, 28, 3, 18 + (k % 3) * 4))
        pygame.draw.circle(s, (150, 156, 166), (x + 1, 28), 3, 1)
    s.fill((220, 50, 50), (24, 54, 20, 8))
    s.fill((60, 60, 66), (52, 54, 34, 8))
    # rolling door terbuka ke jalan
    s.fill((90, 94, 100), (110, 14, 120, 8))
    for y in range(14, 22, 2):
        s.fill((70, 74, 80), (110, y, 120, 1))
    _grad_box(s, 112, 22, 116, 78, (150, 196, 236), (220, 236, 246))
    for bx in range(112, 228, 18):
        bh = rng.randint(20, 40)
        s.fill((150, 160, 176), (bx, 100 - bh - 10, 16, bh))
    s.fill((60, 60, 66), (112, 90, 116, 10))
    s.fill((220, 220, 200), (120, 94, 10, 1))
    s.fill((220, 220, 200), (150, 94, 10, 1))
    # poster & oli
    s.fill((250, 240, 220), (244, 22, 30, 40))
    s.fill((220, 40, 40), (246, 24, 26, 12))
    pygame.draw.circle(s, (30, 30, 30), (252, 52), 5, 2)
    pygame.draw.circle(s, (30, 30, 30), (266, 52), 5, 2)
    s.fill((140, 100, 60), (280, 40, 36, 3))
    for k in range(5):
        s.fill([(40, 120, 220), (240, 200, 40), (220, 60, 50)][k % 3], (282 + k * 7, 30, 5, 10))
    # ban bertumpuk & drum oli
    for k in range(4):
        pygame.draw.ellipse(s, (30, 30, 34), (282, 122 - k * 8, 30, 12))
        pygame.draw.ellipse(s, (60, 60, 66), (290, 124 - k * 8, 14, 6))
    for x, c in ((6, (40, 90, 170)), (26, (190, 60, 50))):
        s.fill(c, (x, 112, 18, 30))
        s.fill(_shade(c, 30), (x, 112, 18, 3))
        s.fill(_shade(c, -30), (x, 124, 18, 2))
    # lantai beton bernoda oli
    s.fill((128, 126, 122), (0, 140, W, H - 140))
    for x in range(0, W, 40):
        s.fill((112, 110, 106), (x, 140, 1, 40))
    for _ in range(5):
        blot = pygame.Surface((26, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(blot, (30, 30, 30, 70), (0, 0, 26, 8))
        s.blit(blot, (rng.randint(40, 280), rng.randint(150, 172)))
    s.fill((200, 40, 40), (60, 160, 22, 12))
    s.fill((160, 30, 30), (60, 160, 22, 3))
    return s


def kerja_bengkel(low, t):
    low.blit(_get("k_bengkel", _k_bengkel), (0, 0))
    mx = (t * 1.2) % (W + 60) - 30
    if 112 < mx < 214:                                                     # motor lewat di luar
        low.fill((40, 160, 90), (int(mx), 86, 12, 4))
        pygame.draw.circle(low, (20, 20, 20), (int(mx) + 2, 91), 2)
        pygame.draw.circle(low, (20, 20, 20), (int(mx) + 11, 91), 2)
    _glow(low, 170, 4, 60, (255, 240, 200), 0.3)


def _k_kantor():
    s = pygame.Surface((W, H))
    rng = random.Random(59)
    s.fill((222, 226, 230), (0, 0, W, 132))
    for k in range(3):                                                     # jendela kota
        x = 22 + k * 100
        s.fill((150, 160, 172), (x - 2, 14, 74, 50))
        _grad_box(s, x, 16, 70, 46, (140, 190, 236), (220, 236, 246))
        for bx in range(x, x + 70, 12):
            bh = rng.randint(14, 36)
            col = rng.choice([(130, 150, 176), (160, 170, 190)])
            s.fill(col, (bx, 62 - bh, 10, bh))
            for wy in range(62 - bh + 3, 60, 4):
                s.fill(_shade(col, 40), (bx + 2, wy, 2, 2))
                s.fill(_shade(col, 40), (bx + 6, wy, 2, 2))
        s.fill((150, 160, 172), (x + 34, 16, 2, 46))
    # sekat kubikel & rekan kerja di belakang
    s.fill((120, 140, 160), (0, 86, W, 26))
    s.fill((150, 170, 190), (0, 86, W, 3))
    for x in range(0, W, 64):
        s.fill((100, 116, 136), (x, 86, 3, 26))
    for x, col in ((40, (60, 50, 40)), (150, (30, 30, 34)), (230, (80, 50, 40)), (290, (40, 30, 30))):
        pygame.draw.circle(s, (200, 150, 110), (x, 80), 5)
        s.fill(col, (x - 5, 74, 10, 4))
        s.fill(rng.choice([(60, 90, 150), (200, 200, 210), (150, 60, 60)]), (x - 6, 84, 12, 4))
    for x in (70, 200):
        s.fill((40, 44, 52), (x, 72, 18, 12))
        s.fill((90, 150, 210), (x + 2, 74, 14, 8))
    # printer, tanaman, jam
    s.fill((230, 230, 234), (290, 100, 24, 14))
    s.fill((60, 60, 66), (294, 104, 16, 2))
    s.fill((180, 120, 80), (6, 116, 14, 16))
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.4
        pygame.draw.line(s, (60, 140, 80), (13, 116), (13 + int(math.cos(a) * 12), 116 + int(math.sin(a) * 22)), 2)
    pygame.draw.circle(s, (250, 250, 250), (300, 30), 7)
    pygame.draw.circle(s, (90, 90, 96), (300, 30), 7, 1)
    pygame.draw.line(s, (30, 30, 30), (300, 30), (300, 25))
    pygame.draw.line(s, (30, 30, 30), (300, 30), (304, 31))
    # karpet
    s.fill((96, 104, 120), (0, 132, W, H - 132))
    for y in range(134, H, 8):
        for x in range((y // 8 % 2) * 8, W, 16):
            s.fill((104, 112, 128), (x, y, 8, 8))
    return s


def kerja_kantor(low, t):
    low.blit(_get("k_kantor", _k_kantor), (0, 0))
    for x in (60, 160, 260):
        low.fill((250, 250, 240), (x - 16, 0, 32, 3))
        _glow(low, x, 2, 34, (255, 250, 230), 0.25)


def _k_pelabuhan():
    s = pygame.Surface((W, H))
    rng = random.Random(61)
    _grad_box(s, 0, 0, W, 100, (110, 176, 230), (220, 236, 248))
    _hills(s, (((120, 150, 160), 96, 6, 34),), rng)
    _grad_box(s, 0, 96, W, 54, (60, 120, 170), (40, 90, 140))
    s.fill((150, 150, 156), (40, 88, 30, 8))                               # kapal jauh
    s.fill((250, 250, 250), (56, 82, 10, 6))
    # derek pelabuhan
    s.fill((230, 170, 40), (110, 20, 5, 100))
    s.fill((230, 170, 40), (150, 20, 5, 100))
    s.fill((230, 170, 40), (96, 20, 200, 6))
    for x in range(100, 290, 8):
        pygame.draw.line(s, (200, 140, 30), (x, 20), (x + 4, 26))
    s.fill((60, 60, 66), (230, 26, 1, 40))
    s.fill((60, 60, 66), (224, 66, 14, 4))
    # kapal kargo dengan kontainer
    pygame.draw.polygon(s, (170, 40, 40), [(150, 120), (W, 120), (W, 150), (164, 150)])
    s.fill((40, 40, 50), (150, 118, W - 150, 3))
    s.fill((250, 250, 250), (160, 124, W - 160, 2))
    for k in range(5):
        pygame.draw.circle(s, (60, 70, 90), (200 + k * 24, 132), 2)
    cols = [(40, 110, 190), (220, 120, 40), (60, 160, 90), (200, 60, 60), (230, 200, 60)]
    for row in range(2):
        for i in range(4):
            x = 240 + i * 20 - row * 6
            if x < W - 2:
                c = cols[(i + row * 2) % 5]
                s.fill(c, (x, 100 - row * 9, 19, 8))
                for j in range(x + 2, x + 18, 3):
                    s.fill(_shade(c, -30), (j, 101 - row * 9, 1, 6))
    s.fill((250, 250, 250), (292, 74, 24, 26))
    s.fill((60, 120, 180), (296, 78, 6, 4))
    s.fill((60, 120, 180), (306, 78, 6, 4))
    # dermaga kayu
    s.fill((140, 112, 84), (0, 148, 200, H - 148))
    for y in range(148, H, 6):
        s.fill((120, 94, 70), (0, y, 200, 1))
    for x in range(0, 200, 24):
        s.fill((110, 84, 60), (x, 148, 1, 32))
    s.fill((60, 120, 170), (200, 150, W - 200, H - 150))
    for x in (30, 170):                                                    # bolder & tali
        s.fill((40, 40, 46), (x, 140, 8, 10))
        s.fill((60, 60, 66), (x - 2, 138, 12, 3))
    pygame.draw.lines(s, (200, 180, 140), False, [(176, 140), (184, 132), (190, 126)], 2)
    return s


def kerja_pelabuhan(low, t):
    low.blit(_get("k_pelabuhan", _k_pelabuhan), (0, 0))
    for k in range(18):
        x = (k * 41 + t // 2) % W
        y = 100 + (k * 11) % 46
        if (t // 10 + k) % 3 and not (150 < x and y > 116):
            low.fill((120, 170, 210), (x, y, 4, 1))
    for i in range(3):                                                     # camar
        bx = (t * 0.5 + i * 90) % (W + 40) - 20
        by = 40 + i * 9 + math.sin(t / 12 + i) * 3
        w = 2 if (t // 7 + i) % 2 else 0
        pygame.draw.line(low, (250, 250, 250), (bx - 4, by - w), (bx, by + 1), 2)
        pygame.draw.line(low, (250, 250, 250), (bx, by + 1), (bx + 4, by - w), 2)
    hook = 40 + int(math.sin(t / 40) * 6)
    pygame.draw.line(low, (60, 60, 66), (231, 70), (231, 70 + hook // 4))


# ================================================================== WAWANCARA (ruang HRD)
def _wawancara():
    s = pygame.Surface((W, H))
    rng = random.Random(63)
    s.fill((214, 222, 228), (0, 0, W, 102))
    s.fill((190, 200, 208), (0, 0, W, 6))
    s.fill((150, 160, 172), (0, 96, W, 6))
    s.fill((112, 92, 76), (0, 102, W, H - 102))
    for y in range(104, H, 7):
        s.fill((100, 82, 66), (0, y, W, 1))
    # jendela kota
    s.fill((140, 150, 162), (116, 12, 88, 40))
    _grad_box(s, 119, 15, 82, 34, (140, 190, 236), (220, 236, 246))
    for bx in range(119, 200, 11):
        bh = rng.randint(10, 28)
        s.fill((130, 150, 176), (bx, 49 - bh, 9, bh))
    for y in range(15, 26, 3):
        s.fill((236, 238, 240), (119, y, 82, 1))
    s.fill((140, 150, 162), (159, 15, 2, 34))
    # logo & sertifikat
    s.fill((250, 250, 252), (232, 12, 52, 20))
    pygame.draw.circle(s, (220, 70, 60), (243, 22), 6)
    s.fill((60, 70, 90), (252, 17, 26, 3))
    s.fill((140, 150, 170), (252, 24, 18, 2))
    for k in range(2):
        s.fill((200, 170, 90), (238 + k * 26, 38, 20, 16))
        s.fill((250, 248, 236), (240 + k * 26, 40, 16, 12))
        s.fill((200, 60, 60), (246 + k * 26, 50, 4, 2))
    # rak buku & tanaman
    s.fill((140, 100, 66), (288, 26, 28, 76))
    for y in (44, 64, 84):
        s.fill((110, 76, 50), (288, y, 28, 2))
        for k in range(6):
            s.fill(rng.choice([(200, 60, 60), (60, 110, 180), (230, 190, 60), (70, 150, 90)]), (290 + k * 4, y - 12, 3, 12))
    s.fill((180, 120, 80), (26, 88, 18, 14))
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.33
        pygame.draw.line(s, (50, 130, 70) if k % 2 else (70, 160, 90), (35, 88), (35 + int(math.cos(a) * 16), 88 + int(math.sin(a) * 34)), 2)
    s.fill((246, 248, 250), (8, 8, 50, 8))
    s.fill((60, 200, 120), (52, 10, 2, 2))
    return s


def wawancara(low, t):
    low.blit(_get("wawancara", _wawancara), (0, 0))
    pygame.draw.circle(low, (250, 250, 250), (82, 28), 7)
    pygame.draw.circle(low, (90, 90, 96), (82, 28), 7, 1)
    a = t / 60 * math.pi / 30 - math.pi / 2
    pygame.draw.line(low, (30, 30, 30), (82, 28), (82 + int(math.cos(a) * 5), 28 + int(math.sin(a) * 5)))


# ================================================================== OJOL: deretan toko bergulir
def _ojol_strip():
    s = pygame.Surface((W * 2, 44), pygame.SRCALPHA)
    rng = random.Random(65)
    x = 0
    while x < W * 2:
        w = rng.randint(36, 58)
        col = rng.choice([(236, 214, 170), (200, 220, 230), (240, 190, 170), (210, 230, 200), (230, 230, 230)])
        s.fill(col, (x, 6, w - 2, 38))
        s.fill(_shade(col, -30), (x, 6, w - 2, 2))
        aw = rng.choice([(220, 60, 60), (60, 120, 200), (60, 160, 90), (240, 170, 40)])
        for k in range(0, w - 2, 6):
            s.fill(aw if (k // 6) % 2 else (250, 250, 250), (x + k, 20, 6, 5))
        s.fill((40, 40, 50), (x + 4, 8, w - 10, 8))
        for k in range(rng.randint(3, 6)):
            s.fill((250, 230, 120), (x + 6 + k * 6, 11, 4, 2))
        s.fill((150, 200, 230), (x + 4, 28, w - 18, 14))
        s.fill((90, 60, 40), (x + w - 12, 28, 8, 16))
        for k in range(3):
            s.fill(rng.choice([(220, 80, 80), (250, 220, 120), (120, 180, 90)]), (x + 8 + k * 8, 36, 5, 6))
        x += w
    return s


def ojol_strip(low, scroll, t):
    strip = _get("ojol_strip", _ojol_strip)
    off = int(scroll * 0.7) % (W * 2)
    low.blit(strip, (-off, 60))
    low.blit(strip, (W * 2 - off, 60))
    # trotoar berpola + pohon & tiang lampu
    low.fill((176, 170, 160), (0, 104, W, 8))
    for x in range(-int(scroll) % 10, W, 10):
        low.fill((156, 150, 142), (x, 104, 1, 8))
    low.fill((210, 210, 210), (0, 110, W, 2))
    for x in range(-int(scroll) % 80, W + 40, 80):
        low.fill((110, 80, 56), (x, 86, 3, 18))
        pygame.draw.circle(low, (60, 140, 70), (x + 1, 82), 9)
        pygame.draw.circle(low, (80, 170, 90), (x - 1, 79), 5)
        lx = x + 40
        low.fill((70, 70, 76), (lx, 70, 2, 34))
        low.fill((70, 70, 76), (lx, 70, 7, 2))
        low.fill((255, 240, 180), (lx + 5, 72, 3, 2))


# ================================================================== GUDANG SORTIR
def _gudang():
    s = pygame.Surface((W, H))
    rng = random.Random(67)
    s.fill((170, 176, 180), (0, 0, W, 100))
    for x in range(0, W, 6):                                               # seng bergelombang
        s.fill((156, 162, 166), (x, 0, 3, 100))
    s.fill((120, 126, 132), (0, 0, W, 4))
    # rak tinggi berisi paket
    for rx in (0, 112, 224):
        s.fill((40, 90, 170), (rx + 4, 6, 3, 70))
        s.fill((40, 90, 170), (rx + 92, 6, 3, 70))
        for y in (24, 46, 68):
            s.fill((240, 120, 40), (rx + 4, y, 91, 3))
            x = rx + 8
            while x < rx + 88:
                w = rng.randint(8, 16)
                h = rng.randint(8, 14)
                c = rng.choice([(210, 170, 110), (196, 156, 100), (226, 190, 130)])
                s.fill(c, (x, y - h, w - 1, h))
                s.fill(_shade(c, -30), (x + w // 2, y - h, 1, h))
                x += w
    s.fill((60, 60, 66), (0, 76, W, 2))
    s.fill((196, 196, 192), (0, 100, W, H - 100))
    for x in range(0, W, 32):
        s.fill((180, 180, 176), (x, 100, 1, 80))
    for x in range(0, W, 16):                                              # garis kuning lantai
        s.fill((240, 200, 40) if (x // 16) % 2 else (40, 40, 40), (x, 120, 16, 3))
    # forklift di pojok
    s.fill((240, 190, 40), (276, 98, 30, 18))
    s.fill((60, 60, 66), (282, 86, 2, 12))
    s.fill((60, 60, 66), (300, 86, 2, 12))
    s.fill((60, 60, 66), (282, 86, 20, 2))
    s.fill((60, 60, 66), (266, 80, 3, 36))
    s.fill((60, 60, 66), (262, 112, 12, 2))
    pygame.draw.circle(s, (30, 30, 30), (282, 118), 5)
    pygame.draw.circle(s, (30, 30, 30), (302, 118), 5)
    return s


def gudang(low, t):
    low.blit(_get("gudang", _gudang), (0, 0))
    for x in (60, 160, 260):
        low.fill((60, 60, 66), (x, 0, 1, 6))
        pygame.draw.polygon(low, (80, 84, 90), [(x - 8, 10), (x + 8, 10), (x + 4, 6), (x - 4, 6)])
        _glow(low, x, 14, 40, (255, 246, 210), 0.3)


# ================================================================== PARKIRAN MAL
def parkiran(low, t, line):
    low.blit(_get(("parkir", line), lambda: _parkiran(line)), (0, 0))
    on = (t // 30) % 2
    low.fill((80, 220, 120) if on else (40, 120, 70), (14, line - 30, 3, 3))


def _parkiran(line):
    s = pygame.Surface((W, H))
    rng = random.Random(69)
    s.fill((66, 68, 76))
    for _ in range(300):
        s.set_at((rng.randint(0, W - 1), rng.randint(line - 10, H - 1)), rng.choice([(74, 76, 84), (58, 60, 68)]))
    for _ in range(6):
        blot = pygame.Surface((22, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(blot, (20, 20, 24, 60), (0, 0, 22, 10))
        s.blit(blot, (rng.randint(60, 300), rng.randint(line + 10, H - 10)))
    s.fill((200, 196, 188), (0, 0, W, line - 10))
    for x in range(0, W, 60):                                              # pilar bernomor
        s.fill((236, 232, 224), (x + 4, 0, 14, line - 10))
        s.fill((240, 200, 40), (x + 4, line - 22, 14, 4))
        s.fill((40, 40, 40), (x + 4, line - 18, 14, 4))
        s.fill((40, 90, 170), (x + 7, 6, 8, 10))
        s.fill((250, 250, 250), (x + 9, 8, 4, 6))
    s.fill((40, 90, 170), (120, 6, 70, 14))
    s.fill((250, 250, 250), (124, 9, 10, 8))
    s.fill((40, 90, 170), (127, 11, 4, 2))
    for k in range(5):
        s.fill((250, 250, 250), (140 + k * 9, 11, 6, 4))
    s.fill((240, 200, 60), (200, 8, 40, 10))
    s.fill((40, 40, 40), (204, 11, 30, 4))
    s.fill((240, 200, 60), (0, line - 12, W, 3))
    return s


# ================================================================== SUNGAI / DANAU (mancing)
def _sungai():
    s = pygame.Surface((W, H))
    rng = random.Random(71)
    _grad_box(s, 0, 0, W, 70, (130, 190, 240), (220, 236, 246))
    _hills(s, (((110, 150, 130), 64, 8, 30), ((80, 130, 90), 70, 5, 22)), rng)
    _treeline(s, 74, (56, 110, 64), rng, 40)
    for x in (210, 250, 284):                                              # rumah panggung di tepi seberang
        s.fill((130, 96, 64), (x, 64, 24, 12))
        pygame.draw.polygon(s, (110, 60, 46), [(x - 3, 64), (x + 12, 56), (x + 27, 64)])
        s.fill((250, 230, 170), (x + 4, 67, 5, 4))
        for px in (x + 2, x + 21):
            s.fill((90, 66, 44), (px, 76, 2, 6))
    _grad_box(s, 0, 74, W, H - 74, (70, 140, 170), (40, 96, 130))
    for x in range(200, 312, 6):                                           # bayangan rumah di air
        s.fill((96, 120, 120), (x, 82, 4, 1))
    # tepian berumput & alang-alang
    pygame.draw.polygon(s, (120, 90, 60), [(0, 120), (70, 128), (90, H), (0, H)])
    for y in range(128, H, 6):
        s.fill((104, 76, 50), (0, y, 80, 1))
    pygame.draw.polygon(s, (80, 150, 70), [(0, 114), (74, 124), (62, 132), (0, 124)])
    for k in range(16):
        x = rng.randint(2, 70)
        pygame.draw.line(s, rng.choice([(90, 160, 70), (120, 180, 80)]), (x, 124 + (x // 12)), (x + rng.randint(-3, 3), 108 + rng.randint(0, 8)), 1)
    s.fill((60, 50, 40), (8, 120, 10, 8))                                  # ember ikan
    s.fill((80, 140, 200), (9, 121, 8, 2))
    return s


def sungai(low, t):
    low.blit(_get("sungai", _sungai), (0, 0))
    _cloud(low, (30 + t * 0.06) % (W + 70) - 40, 22, 0.7)
    for k in range(16):
        x = (k * 37 + t // 2) % (W + 20) - 10
        y = 90 + (k * 13) % 70
        low.fill((120, 186, 206), (x, y, 8, 1))
    px = (t * 0.3) % (W + 60) - 30                                         # perahu lewat
    pygame.draw.polygon(low, (120, 70, 40), [(px, 92), (px + 26, 92), (px + 22, 97), (px + 4, 97)])
    low.fill((220, 200, 120), (px + 10, 86, 6, 6))
    _birds(low, t, 30, 2)


# ================================================================== DAPUR DESA (masak sambal)
def _dapur():
    s = pygame.Surface((W, H))
    rng = random.Random(73)
    for ty in range(0, 110, 6):
        for tx in range(0, W, 6):
            hor = ((tx // 6) + (ty // 6)) % 2
            c = _shade((176, 140, 96) if hor else (156, 122, 82), rng.randint(-6, 6))
            s.fill(c, (tx, ty, 6, 6))
    s.fill((90, 60, 40), (0, 0, W, 8))
    # jendela kayu terbuka
    s.fill((100, 70, 46), (220, 18, 50, 40))
    _grad_box(s, 224, 22, 42, 32, (150, 200, 240), (220, 236, 246))
    s.fill((90, 150, 80), (224, 44, 42, 10))
    s.fill((100, 70, 46), (244, 22, 2, 32))
    # rak dengan panci, piring, toples
    s.fill((110, 76, 50), (90, 50, 110, 3))
    s.fill((110, 76, 50), (90, 30, 110, 3))
    for k in range(4):
        pygame.draw.ellipse(s, (240, 240, 236), (94 + k * 6, 20, 8, 10))
    s.fill((180, 180, 186), (124, 40, 18, 10))
    s.fill((150, 150, 156), (122, 40, 22, 2))
    s.fill((60, 60, 66), (150, 38, 20, 12))
    for k in range(3):
        s.fill((220, 236, 240), (176 + k * 8, 40, 6, 10))
        s.fill([(200, 60, 40), (240, 200, 80), (120, 70, 40)][k], (176 + k * 8, 44, 6, 6))
    # alat masak tergantung
    for k, x in enumerate((20, 30, 40)):
        s.fill((60, 50, 40), (x, 14, 1, 8))
        pygame.draw.circle(s, (120, 120, 126) if k != 1 else (160, 110, 60), (x, 26), 4)
    # tungku kayu
    s.fill((150, 90, 60), (268, 76, 46, 34))
    s.fill((120, 70, 46), (268, 76, 46, 3))
    s.fill((30, 20, 16), (280, 92, 20, 18))
    pygame.draw.ellipse(s, (40, 40, 44), (274, 66, 34, 12))
    for k in range(3):
        s.fill((110, 80, 50), (300 + k * 4, 104 - k, 14, 3))
    # karung beras
    s.fill((230, 220, 196), (4, 82, 26, 28))
    s.fill((200, 60, 60), (8, 92, 18, 4))
    # meja dapur kayu
    s.fill((176, 130, 90), (0, 110, W, H - 110))
    s.fill((140, 100, 70), (0, 110, W, 4))
    for y in range(118, H, 9):
        for _ in range(6):
            s.fill((160, 116, 80), (rng.randint(0, W - 20), y + rng.randint(0, 6), rng.randint(8, 20), 1))
    for x, c in ((232, (200, 40, 40)), (246, (160, 60, 120)), (260, (240, 240, 230))):
        pygame.draw.circle(s, c, (x, 120), 4)
    return s


def dapur(low, t):
    low.blit(_get("dapur", _dapur), (0, 0))
    for k in range(5):                                                     # api tungku
        h = 6 + int(abs(math.sin(t / 5 + k)) * 6)
        pygame.draw.polygon(low, (255, 150 + k * 15, 40), [(282 + k * 4, 109), (286 + k * 4, 109), (284 + k * 4, 109 - h)])
    _glow(low, 290, 100, 26, (255, 150, 60), 0.6)
    for k in range(4):                                                     # asap
        ph = (t * 0.5 + k * 12) % 48
        low.fill((200, 200, 200), (288 + int(math.sin(ph / 6 + k) * 4), int(64 - ph), 3, 3))


# ================================================================== RUANG KURSUS KOMPUTER
def _lab():
    s = pygame.Surface((W, H))
    rng = random.Random(75)
    s.fill((214, 222, 230), (0, 0, W, 132))
    s.fill((190, 198, 210), (0, 0, W, 6))
    # papan tulis
    s.fill((150, 156, 166), (4, 10, 70, 46))
    s.fill((250, 252, 252), (6, 12, 66, 42))
    for k in range(4):
        s.fill((40, 90, 170) if k % 2 else (200, 50, 50), (10, 18 + k * 8, rng.randint(30, 56), 2))
    # deretan komputer & peserta lain
    for x in (250, 286):
        s.fill((140, 120, 96), (x - 14, 96, 36, 4))
        s.fill((40, 44, 52), (x - 6, 80, 22, 14))
        s.fill((90, 150, 210), (x - 4, 82, 18, 10))
        pygame.draw.circle(s, (200, 150, 110), (x + 5, 76), 6)
        s.fill(rng.choice([(40, 30, 30), (60, 40, 30)]), (x - 1, 69, 12, 5))
        s.fill(rng.choice([(200, 80, 80), (80, 120, 200)]), (x - 3, 82, 16, 4))
    # poster & AC
    s.fill((250, 220, 100), (256, 16, 40, 28))
    s.fill((40, 40, 50), (260, 20, 32, 4))
    s.fill((200, 60, 60), (260, 28, 20, 2))
    s.fill((60, 120, 200), (260, 34, 26, 6))
    s.fill((246, 248, 250), (8, 64, 48, 9))
    s.fill((60, 200, 120), (50, 66, 2, 2))
    # meja panjang
    s.fill((160, 120, 86), (0, 132, W, H - 132))
    s.fill((180, 140, 100), (0, 132, W, 3))
    for y in range(138, H, 8):
        for _ in range(5):
            s.fill((146, 108, 76), (rng.randint(0, W - 20), y + rng.randint(0, 5), rng.randint(8, 22), 1))
    s.fill((60, 60, 66), (250, 140, 18, 10))                               # mouse & buku
    s.fill((40, 90, 170), (26, 140, 30, 20))
    s.fill((250, 250, 250), (28, 142, 26, 3))
    return s


def lab(low, t):
    low.blit(_get("lab", _lab), (0, 0))
    if (t // 25) % 2:
        low.fill((250, 250, 250), (262, 86, 4, 1))


# ================================================================== KAFE (racik kopi)
def _kafe():
    s = pygame.Surface((W, 110))
    rng = random.Random(77)
    s.fill((150, 100, 70))
    for y in range(0, 110, 6):                                             # dinding bata ekspos
        for x in range((y // 6 % 2) * 8, W, 16):
            s.fill(_shade((176, 110, 80), rng.randint(-14, 8)), (x, y, 15, 5))
    # papan menu kapur
    s.fill((120, 80, 50), (188, 8, 114, 48))
    s.fill((40, 34, 30), (190, 10, 110, 44))
    s.fill((240, 220, 160), (208, 14, 70, 3))
    for k in range(4):
        s.fill((220, 220, 210), (198, 22 + k * 7, rng.randint(40, 60), 1))
        s.fill((250, 200, 120), (282, 22 + k * 7, 10, 1))
    # rak toples biji kopi & tanaman gantung
    for y in (30, 52):
        s.fill((100, 66, 44), (8, y, 70, 3))
    for k in range(5):
        s.fill((220, 236, 240), (12 + k * 13, 18, 9, 12))
        s.fill(rng.choice([(90, 56, 36), (60, 40, 26), (140, 96, 60)]), (12 + k * 13, 22, 9, 8))
    for k in range(4):
        s.fill((250, 250, 250), (12 + k * 16, 42, 8, 10))
        s.fill((150, 100, 60), (14 + k * 16, 44, 4, 2))
    s.fill((60, 50, 40), (100, 0, 1, 12))
    pygame.draw.ellipse(s, (200, 130, 90), (94, 12, 14, 8))
    for k in range(6):
        pygame.draw.line(s, (60, 140, 70), (101, 16), (92 + k * 4, 28 + (k % 3) * 4), 1)
    return s


def kafe(low, t):
    low.blit(_get("kafe", _kafe), (0, 0))
    for x in (50, 160):
        low.fill((40, 34, 30), (x, 0, 1, 12))
        pygame.draw.polygon(low, (30, 30, 34), [(x - 6, 16), (x + 6, 16), (x + 3, 11), (x - 3, 11)])
        low.fill((255, 240, 180), (x - 1, 16, 3, 2))
        _glow(low, x, 24, 36, (255, 200, 120), 0.45)


def kafe_meja(low):
    low.fill((70, 46, 34), (0, 110, W, 70))
    for x in range(0, W, 20):
        low.fill((60, 40, 30), (x, 114, 1, 66))
    low.fill((160, 116, 76), (0, 106, W, 6))
    low.fill((190, 144, 100), (0, 106, W, 1))
    for k in range(4):                                                     # cangkir & toples gula
        x = 220 + k * 22
        low.fill((250, 250, 246), (x, 100, 8, 6))
        low.fill((240, 240, 236), (x - 2, 105, 12, 1))
    low.fill((220, 236, 240), (20, 94, 10, 12))
    low.fill((250, 250, 250), (21, 98, 8, 7))


# ================================================================== KAMAR MANDI
def _kamar_mandi():
    s = pygame.Surface((W, H))
    rng = random.Random(79)
    for y in range(0, 120, 12):
        for x in range(0, W, 12):
            c = _shade((176, 214, 222), rng.randint(-6, 6))
            s.fill(c, (x, y, 11, 11))
            s.fill(_shade(c, 16), (x, y, 11, 1))
    for x in range(0, W, 12):
        s.fill((60, 120, 140), (x, 60, 11, 4))                             # list keramik hias
    # jendela kecil bercahaya
    s.fill((240, 240, 236), (40, 14, 36, 22))
    s.fill((250, 250, 220), (42, 16, 32, 18))
    for x in range(44, 74, 6):
        s.fill((220, 220, 200), (x, 16, 2, 18))
    # rak sabun & sampo, handuk
    s.fill((240, 240, 236), (120, 74, 40, 3))
    s.fill((240, 120, 160), (124, 64, 6, 10))
    s.fill((60, 150, 220), (134, 62, 7, 12))
    s.fill((250, 250, 250), (135, 60, 5, 2))
    pygame.draw.ellipse(s, (240, 220, 120), (146, 70, 10, 5))
    s.fill((150, 150, 156), (6, 50, 30, 2))
    s.fill((240, 100, 100), (10, 52, 22, 30))
    for y in range(56, 82, 6):
        s.fill((250, 250, 250), (10, y, 22, 2))
    # lantai keramik & saluran
    for y in range(120, H, 10):
        for x in range((y // 10 % 2) * 10, W, 20):
            s.fill((120, 150, 160), (x, y, 19, 9))
    s.fill((110, 140, 150), (0, 120, W, 1))
    s.fill((60, 70, 80), (120, 168, 14, 4))
    for x in range(121, 133, 3):
        s.fill((150, 160, 170), (x, 169, 1, 2))
    # bak mandi berkeramik
    s.fill((70, 140, 180), (206, 90, 88, 44))
    for x in range(206, 294, 8):
        s.fill((90, 160, 200), (x, 96, 7, 7))
        s.fill((90, 160, 200), (x + 4, 110, 7, 7))
    s.fill((40, 90, 120), (206, 90, 88, 3))
    s.fill((60, 120, 150), (60, 140, 22, 18))                              # ember
    s.fill((40, 100, 130), (60, 140, 22, 3))
    return s


def kamar_mandi(low, t):
    low.blit(_get("kamar_mandi", _kamar_mandi), (0, 0))
    low.fill((120, 190, 220), (210, 93, 80, 4))
    for k in range(5):
        x = 212 + (k * 17 + t // 3) % 76
        low.fill((200, 236, 250), (x, 94, 5, 1))
    ray = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.polygon(ray, (255, 255, 230, 30), [(42, 34), (74, 34), (140, 140), (90, 140)])
    low.blit(ray, (0, 0))


# ================================================================== INTERIOR GEDUNG (dipakai interior.py, layar penuh)
def _wall_plaster(s, col, y1, rng, dots=True):
    s.fill(col, (0, 0, W, y1))
    if dots:
        for _ in range(90):
            s.set_at((rng.randint(0, W - 1), rng.randint(0, y1 - 1)), _shade(col, rng.choice((-8, 6))))
    s.fill(_shade(col, -26), (0, 0, W, 6))
    s.fill(_shade(col, -14), (0, 6, W, 1))


def _shelf_goods(s, x, y, w, rng, palette, h=(6, 11)):
    s.fill((120, 80, 50), (x, y, w, 3))
    xx = x + 2
    while xx < x + w - 4:
        gw = rng.randint(4, 8)
        gh = rng.randint(*h)
        c = rng.choice(palette)
        s.fill(c, (xx, y - gh, gw - 1, gh))
        s.fill(_shade(c, 40), (xx, y - gh, gw - 1, 1))
        if gw > 5:
            s.fill(_shade(c, -40), (xx + 1, y - gh // 2, gw - 3, 2))
        xx += gw


GOODS = [(220, 70, 60), (240, 200, 70), (90, 170, 220), (120, 190, 110), (240, 140, 60), (250, 250, 240), (150, 90, 160)]


def _warung():
    s = pygame.Surface((W, H))
    rng = random.Random(81)
    _wall_plaster(s, (226, 206, 160), 122, rng)
    s.fill((60, 130, 90), (0, 98, W, 24))
    for x in range(0, W, 10):
        s.fill((70, 146, 104), (x, 100, 9, 20))
    _plank_floor(s, 122, (150, 112, 78), (140, 104, 72), (120, 88, 60), rng)
    # rak barang kelontong
    s.fill((130, 88, 56), (10, 28, 96, 70))
    for y in (46, 66, 88):
        _shelf_goods(s, 12, y, 92, rng, GOODS)
    # renceng kopi sachet & kerupuk gantung
    for k in range(6):
        x = 120 + k * 9
        s.fill((80, 70, 60), (x + 3, 20, 1, 6))
        for j in range(5):
            s.fill([(120, 60, 40), (220, 60, 50), (240, 200, 60)][k % 3], (x, 26 + j * 7, 8, 6))
            s.fill((250, 250, 240), (x + 2, 28 + j * 7, 4, 1))
    for k in range(3):
        pygame.draw.ellipse(s, (240, 236, 220), (190 + k * 12, 28, 10, 20))
        pygame.draw.ellipse(s, (240, 200, 120), (192 + k * 12, 32, 6, 12))
    # papan harga & kalender
    s.fill((40, 50, 46), (234, 22, 70, 44))
    s.fill((240, 220, 120), (240, 26, 40, 3))
    for k in range(5):
        s.fill((230, 230, 220), (240, 34 + k * 6, rng.randint(26, 40), 1))
        s.fill((250, 200, 90), (290, 34 + k * 6, 8, 1))
    # etalase gorengan & termos es
    s.fill((150, 110, 76), (124, 96, 140, 26))
    s.fill((170, 128, 90), (124, 96, 140, 3))
    s.fill((200, 230, 240), (136, 80, 60, 16))
    s.fill((170, 200, 210), (136, 80, 60, 1))
    for k in range(10):
        pygame.draw.ellipse(s, rng.choice([(220, 160, 70), (200, 130, 50), (230, 180, 90)]), (138 + (k % 5) * 11, 84 + (k // 5) * 5, 9, 4))
    for k, c in enumerate(((240, 120, 160), (90, 170, 220))):
        s.fill(c, (210 + k * 22, 78, 18, 18))
        s.fill(_shade(c, 30), (210 + k * 22, 78, 18, 3))
        s.fill((250, 250, 250), (215 + k * 22, 84, 8, 4))
    # bangku kayu panjang
    s.fill((130, 90, 60), (8, 132, 90, 5))
    for x in (12, 90):
        s.fill((110, 76, 50), (x, 137, 4, 16))
    # galon & krat minuman
    s.fill((110, 170, 230), (280, 104, 20, 22))
    pygame.draw.ellipse(s, (130, 190, 240), (280, 100, 20, 8))
    for k in range(2):
        s.fill((220, 60, 60), (268 + k * 2, 128 - k * 10, 34, 10))
        for j in range(4):
            s.fill((240, 240, 240), (271 + j * 8 + k * 2, 130 - k * 10, 4, 6))
    return s


def warung(low, t):
    low.blit(_get("warung_in", _warung), (0, 0))
    for k in range(3):                                                    # uap kopi di etalase
        ph = (t * 0.4 + k * 9) % 18
        low.set_at((150 + k * 14 + int(math.sin(ph / 3) * 2), int(78 - ph)), (250, 250, 250))
    bx, by = _pendant(low, 160, 6, 10, t, (240, 240, 236), 0.3)
    _glow(low, bx, by + 10, 40, (255, 236, 180), 0.3)


def _kantorpos():
    s = pygame.Surface((W, H))
    rng = random.Random(83)
    _wall_plaster(s, (244, 200, 90), 122, rng)
    s.fill((220, 100, 40), (0, 26, W, 6))
    s.fill((250, 250, 250), (0, 30, W, 1))
    _tiles(s, 122, H, (210, 200, 186), (196, 186, 172), 16, 8, (180, 170, 156))
    # logo pos & jam
    pygame.draw.circle(s, (220, 100, 40), (40, 52), 12)
    pygame.draw.circle(s, (250, 250, 250), (40, 52), 8)
    pygame.draw.line(s, (220, 100, 40), (34, 52), (46, 52), 2)
    pygame.draw.line(s, (220, 100, 40), (40, 46), (46, 52), 2)
    # loket berkaca
    s.fill((150, 100, 60), (70, 96, 200, 26))
    s.fill((176, 120, 76), (70, 96, 200, 3))
    for k in range(3):
        x = 80 + k * 64
        s.fill((120, 80, 50), (x - 2, 46, 52, 50))
        s.fill((200, 228, 240), (x, 48, 48, 40))
        s.fill((236, 246, 250), (x + 4, 50, 10, 30))
        s.fill((40, 50, 60), (x + 14, 86, 20, 4))
        s.fill((250, 250, 250), (x + 8, 38, 32, 7))
        s.fill((220, 100, 40), (x + 10, 40, 4 + k * 2, 3))
    # rak paket & kotak surat
    s.fill((120, 80, 50), (276, 40, 40, 82))
    for y in (60, 82, 104):
        _shelf_goods(s, 278, y, 36, rng, [(196, 150, 100), (210, 170, 110), (180, 140, 90)], (8, 14))
    s.fill((220, 100, 40), (14, 96, 30, 40))
    s.fill((180, 70, 30), (14, 96, 30, 4))
    s.fill((30, 30, 30), (20, 104, 18, 3))
    s.fill((60, 60, 66), (26, 136, 6, 12))
    # kursi antre & poster prangko
    for x in (90, 110, 130, 150):
        s.fill((60, 120, 200), (x, 140, 16, 8))
        s.fill((40, 90, 160), (x, 132, 16, 8))
        s.fill((80, 80, 86), (x + 7, 148, 2, 8))
    s.fill((250, 250, 250), (230, 46, 34, 26))
    for k in range(4):
        s.fill(rng.choice(GOODS), (233 + (k % 2) * 16, 49 + (k // 2) * 11, 13, 9))
    return s


def kantorpos(low, t):
    low.blit(_get("kantorpos_in", _kantorpos), (0, 0))
    no = 12 + (t // 300) % 30
    low.fill((20, 24, 30), (196, 8, 40, 14))
    for i, ch in enumerate(f"{no:03d}"):
        low.fill((255, 80, 60), (200 + i * 12, 11, 8, 8))
    for x in (80, 240):
        low.fill((250, 250, 240), (x - 18, 0, 36, 3))


def _mal():
    s = pygame.Surface((W, H))
    rng = random.Random(85)
    _grad_box(s, 0, 0, W, 122, (246, 242, 250), (226, 220, 236))
    s.fill((200, 190, 214), (0, 26, W, 3))
    # lantai atas & eskalator
    s.fill((236, 232, 244), (0, 30, W, 22))
    s.fill((180, 200, 220), (0, 30, W, 3))
    for x in range(0, W, 16):
        s.fill((200, 220, 236), (x, 33, 2, 12))
    pygame.draw.polygon(s, (170, 176, 190), [(220, 52), (240, 52), (300, 122), (280, 122)])
    pygame.draw.polygon(s, (120, 126, 140), [(222, 52), (226, 52), (286, 122), (282, 122)])
    for k in range(8):
        s.fill((140, 146, 160), (228 + k * 7, 58 + k * 8, 10, 1))
    # toko berkaca
    for k, (col, nm) in enumerate((((230, 90, 120), 4), ((90, 150, 230), 5), ((240, 190, 60), 3))):
        x = 8 + k * 70
        s.fill((250, 250, 252), (x, 56, 64, 66))
        s.fill(col, (x, 56, 64, 10))
        for i in range(nm):
            s.fill((250, 250, 250), (x + 6 + i * 11, 59, 8, 4))
        s.fill((214, 234, 246), (x + 3, 68, 58, 54))
        for i in range(3):
            s.fill(rng.choice(GOODS), (x + 8 + i * 18, 84, 10, 22))
            pygame.draw.circle(s, (230, 200, 170), (x + 13 + i * 18, 80), 3)
        pygame.draw.line(s, (250, 250, 255), (x + 6, 70), (x + 20, 118))
    # lantai mengilap
    s.fill((226, 226, 232), (0, 122, W, H - 122))
    for k, y in enumerate(range(122, H, 12)):
        for x in range((k % 2) * 20, W, 40):
            s.fill((236, 236, 242), (x, y, 20, 12))
    for x in range(0, W, 30):
        s.fill((246, 246, 252), (x, 140, 10, 1))
    # pot tanaman & bangku
    for x in (226, 300):
        s.fill((250, 250, 250), (x, 126, 14, 14))
        for k in range(6):
            a = -math.pi / 2 + (k - 2.5) * 0.4
            pygame.draw.line(s, (60, 150, 80), (x + 7, 126), (x + 7 + int(math.cos(a) * 10), 126 + int(math.sin(a) * 18)), 2)
    s.fill((140, 100, 70), (250, 140, 40, 4))
    return s


def mal(low, t):
    low.blit(_get("mal_in", _mal), (0, 0))
    for k in range(4):                                                    # anak tangga bergerak
        p = (t * 0.3 + k * 7) % 28
        low.fill((200, 206, 220), (230 + int(p * 2.2), 58 + int(p * 2.3), 8, 1))
    for x in (40, 120, 200, 280):
        _glow(low, x, 2, 30, (255, 250, 240), 0.2)


def _pasar():
    s = pygame.Surface((W, H))
    rng = random.Random(87)
    s.fill((180, 150, 110), (0, 0, W, 122))
    for x in range(0, W, 6):
        s.fill((166, 138, 100), (x, 0, 3, 122))
    for x in (0, 108, 216):                                               # tiang & atap seng
        s.fill((90, 70, 50), (x + 2, 0, 4, 122))
    s.fill((150, 150, 156), (0, 0, W, 10))
    for x in range(0, W, 8):
        s.fill((130, 130, 136), (x, 0, 4, 10))
    # lapak sayur, ikan, bumbu
    stalls = [((220, 60, 60), [(90, 170, 70), (220, 60, 50), (240, 160, 40), (110, 180, 80)]),
              ((60, 140, 220), [(180, 200, 210), (150, 170, 180), (200, 120, 100)]),
              ((240, 180, 40), [(200, 60, 40), (240, 220, 200), (150, 90, 160), (200, 160, 60)])]
    for k, (aw, items) in enumerate(stalls):
        x = 6 + k * 106
        for i in range(0, 100, 10):
            s.fill(aw if (i // 10) % 2 else (250, 250, 250), (x + i, 40, 10, 8))
            pygame.draw.polygon(s, aw if (i // 10) % 2 else (250, 250, 250), [(x + i, 48), (x + i + 10, 48), (x + i + 5, 52)])
        s.fill((150, 110, 70), (x + 2, 96, 96, 26))
        s.fill((170, 128, 86), (x + 2, 96, 96, 3))
        for j in range(12):
            c = rng.choice(items)
            if k == 1:
                pygame.draw.ellipse(s, c, (x + 6 + (j % 6) * 15, 86 + (j // 6) * 5, 13, 5))
                s.set_at((x + 8 + (j % 6) * 15, 88 + (j // 6) * 5), (30, 30, 30))
            else:
                pygame.draw.circle(s, c, (x + 10 + (j % 6) * 15, 90 + (j // 6) * 5), 4)
        for j in range(3):                                                # timbangan & keranjang
            s.fill((160, 120, 70), (x + 10 + j * 28, 112, 20, 10))
            for q in range(4):
                s.fill((130, 96, 56), (x + 11 + j * 28 + q * 5, 113, 1, 8))
        s.fill((80, 80, 86), (x + 80, 72, 12, 8))
        s.fill((200, 200, 200), (x + 78, 70, 16, 2))
        s.fill((60, 60, 66), (x + 2, 52, 2, 44))
        s.fill((60, 60, 66), (x + 96, 52, 2, 44))
    # lantai becek
    s.fill((120, 112, 100), (0, 122, W, H - 122))
    for _ in range(180):
        s.set_at((rng.randint(0, W - 1), rng.randint(123, H - 1)), rng.choice([(110, 102, 90), (132, 124, 110)]))
    for _ in range(5):
        pygame.draw.ellipse(s, (130, 150, 160), (rng.randint(10, 290), rng.randint(130, 170), rng.randint(16, 30), 4))
    for k in range(6):                                                    # sampah daun & kantong
        s.fill(rng.choice([(90, 150, 70), (250, 250, 250), (220, 60, 60)]), (rng.randint(0, W), rng.randint(140, 176), 4, 2))
    return s


def pasar(low, t):
    low.blit(_get("pasar_in", _pasar), (0, 0))
    for i in range(2):                                                    # lalat di lapak ikan
        a = t / 6 + i * 3
        low.set_at((160 + int(math.cos(a) * 10), 82 + int(math.sin(a * 1.3) * 4)), (20, 20, 20))
    for k, x in enumerate((50, 160, 270)):
        _glow(low, x, 56, 26, (255, 230, 170), 0.25)


def _balai():
    s = pygame.Surface((W, H))
    rng = random.Random(89)
    _wall_plaster(s, (226, 232, 214), 122, rng)
    s.fill((150, 110, 70), (0, 100, W, 22))
    for x in range(0, W, 12):
        s.fill((136, 98, 62), (x, 100, 1, 22))
    _plank_floor(s, 122, (170, 140, 100), (160, 130, 92), (140, 112, 78), rng)
    # foto presiden & wakil + garuda
    for k, x in enumerate((122, 178)):
        s.fill((200, 160, 70), (x, 30, 22, 28))
        s.fill((230, 230, 236), (x + 2, 32, 18, 24))
        pygame.draw.circle(s, (200, 150, 110), (x + 11, 40), 5)
        s.fill((30, 30, 34), (x + 6, 34, 10, 3))
        s.fill((40, 40, 50), (x + 4, 46, 14, 10))
        s.fill((250, 250, 250), (x + 10, 46, 2, 6))
    s.fill((200, 160, 70), (152, 30, 20, 20))
    pygame.draw.polygon(s, (230, 190, 70), [(162, 32), (154, 40), (162, 48), (170, 40)])
    s.fill((200, 60, 60), (158, 38, 8, 4))
    # papan pengumuman & peta desa
    s.fill((150, 110, 70), (18, 34, 80, 54))
    s.fill((200, 170, 120), (20, 36, 76, 50))
    for k in range(6):
        s.fill(rng.choice([(250, 250, 240), (250, 230, 150), (200, 230, 250)]), (24 + (k % 3) * 24, 40 + (k // 3) * 22, 20, 18))
        s.fill((220, 50, 50), (32 + (k % 3) * 24, 40 + (k // 3) * 22, 3, 2))
    s.fill((150, 110, 70), (214, 34, 88, 56))
    s.fill((140, 200, 140), (216, 36, 84, 52))
    pygame.draw.lines(s, (60, 140, 220), False, [(218, 70), (240, 64), (262, 72), (298, 60)], 2)
    for k in range(8):
        s.fill((200, 80, 60), (222 + rng.randint(0, 70), 40 + rng.randint(0, 40), 4, 3))
    # meja & kursi rapat, bendera
    s.fill((150, 100, 62), (96, 124, 128, 6))
    s.fill((250, 250, 246), (96, 122, 128, 3))
    for x in (100, 216):
        s.fill((120, 80, 50), (x, 130, 4, 20))
    for x in range(104, 220, 24):
        s.fill((60, 120, 200), (x, 136, 14, 4))
        s.fill((40, 90, 160), (x + 1, 140, 2, 10))
    s.fill((60, 60, 60), (300, 50, 2, 98))
    pygame.draw.ellipse(s, (200, 170, 70), (297, 46, 8, 6))
    return s


def balai(low, t):
    low.blit(_get("balai_in", _balai), (0, 0))
    w = int(math.sin(t / 10) * 2)
    pygame.draw.polygon(low, (220, 40, 40), [(302, 52), (322 + w, 54), (322 + w, 62), (302, 60)])
    pygame.draw.polygon(low, (250, 250, 250), [(302, 60), (322 + w, 62), (322 + w, 70), (302, 68)])
    a = t / 3
    pygame.draw.circle(low, (230, 230, 236), (160, 14), 7, 1)
    for k in range(3):
        aa = a + k * 2.1
        pygame.draw.line(low, (200, 200, 210), (160, 14), (160 + int(math.cos(aa) * 6), 14 + int(math.sin(aa) * 3)), 2)


def _loket(kind):
    s = pygame.Surface((W, H))
    rng = random.Random(91)
    col = {"terminal": (60, 110, 170), "stasiun": (190, 60, 50), "kapal": (30, 110, 140)}.get(kind, (60, 110, 170))
    _grad_box(s, 0, 0, W, 122, (226, 232, 240), (206, 214, 226))
    s.fill(col, (0, 26, W, 8))
    for x in range(0, W, 40):                                             # rangka atap
        pygame.draw.line(s, (170, 178, 190), (x, 0), (x + 20, 26), 2)
        pygame.draw.line(s, (170, 178, 190), (x + 40, 0), (x + 20, 26), 2)
    # papan jadwal digital
    s.fill((20, 24, 34), (190, 40, 122, 50))
    for k in range(5):
        s.fill((250, 200, 80), (196, 46 + k * 9, 30, 3))
        s.fill((140, 230, 160) if k % 2 else (240, 240, 240), (232, 46 + k * 9, 46, 3))
        s.fill((250, 120, 90) if k == 2 else (140, 230, 160), (284, 46 + k * 9, 20, 3))
    # loket tiket
    for k in range(3):
        x = 10 + k * 58
        s.fill(col, (x, 40, 52, 12))
        for i in range(4):
            s.fill((250, 250, 250), (x + 6 + i * 10, 44, 7, 4))
        s.fill((236, 236, 236), (x, 52, 52, 44))
        s.fill((190, 220, 240), (x + 4, 56, 44, 28))
        s.fill((150, 110, 70), (x - 2, 96, 56, 26))
        s.fill((170, 128, 86), (x - 2, 96, 56, 3))
    # pemandangan sesuai jenis lewat jendela besar
    if kind == "kapal":
        s.fill((60, 120, 170), (190, 96, 122, 26))
        s.fill((250, 250, 250), (230, 98, 50, 8))
        s.fill((200, 60, 60), (226, 106, 58, 6))
    elif kind == "stasiun":
        s.fill((236, 236, 236), (190, 98, 122, 20))
        for x in range(196, 306, 14):
            s.fill((120, 170, 220), (x, 102, 10, 7))
        s.fill((200, 50, 50), (190, 112, 122, 2))
    else:
        s.fill((236, 236, 236), (194, 98, 70, 20))
        for x in range(198, 260, 10):
            s.fill((120, 170, 220), (x, 102, 8, 7))
        s.fill(col, (194, 112, 70, 2))
    s.fill((200, 206, 214), (186, 94, 130, 2))
    # lantai & kursi tunggu & koper
    _tiles(s, 122, H, (196, 198, 204), (186, 188, 196), 20, 10, (170, 172, 180))
    for x in range(10, 150, 20):
        s.fill((60, 130, 200), (x, 138, 16, 6))
        s.fill((40, 100, 170), (x, 130, 16, 8))
        s.fill((80, 80, 86), (x + 7, 144, 2, 10))
    s.fill((200, 60, 60), (170, 130, 16, 20))
    s.fill((60, 60, 66), (176, 124, 4, 6))
    s.fill((60, 90, 160), (190, 138, 22, 12))
    return s


def loket(low, t, kind="terminal"):
    low.blit(_get(("loket", kind), lambda: _loket(kind)), (0, 0))
    if (t // 20) % 2:
        low.fill((250, 120, 90), (284, 64, 20, 3))
    for x in (60, 160, 260):
        _glow(low, x, 36, 30, (255, 250, 230), 0.2)


def _ojol_base():
    s = pygame.Surface((W, H))
    rng = random.Random(93)
    _wall_plaster(s, (230, 240, 232), 122, rng)
    s.fill((40, 160, 90), (0, 26, W, 14))
    for i in range(10):
        s.fill((250, 250, 250), (110 + i * 10, 30, 7, 6))
    pygame.draw.circle(s, (250, 250, 250), (96, 33), 5)
    s.fill((40, 160, 90), (0, 108, W, 14))
    _tiles(s, 122, H, (150, 154, 160), (140, 144, 150), 20, 10, (124, 128, 134))
    # papan peringkat driver
    s.fill((250, 250, 250), (14, 48, 70, 54))
    s.fill((40, 160, 90), (14, 48, 70, 8))
    for k in range(5):
        pygame.draw.circle(s, (240, 200, 60) if k == 0 else (180, 186, 196), (22, 62 + k * 8), 3)
        s.fill((80, 80, 90), (28, 61 + k * 8, 40 - k * 4, 2))
    # rak helm & jaket
    s.fill((120, 120, 126), (98, 50, 80, 3))
    for k in range(5):
        pygame.draw.ellipse(s, (40, 160, 90), (100 + k * 15, 38, 13, 12))
        s.fill((30, 30, 30), (104 + k * 15, 44, 6, 3))
    for k in range(4):
        s.fill((40, 160, 90), (104 + k * 18, 58, 14, 24))
        s.fill((30, 130, 70), (110 + k * 18, 58, 2, 24))
    # meja pendaftaran & dispenser & motor
    s.fill((250, 250, 250), (192, 50, 110, 40))
    s.fill((40, 160, 90), (196, 54, 102, 10))
    for k in range(3):
        s.fill((120, 130, 140), (198, 70 + k * 6, 80, 2))
    s.fill((60, 60, 66), (190, 96, 120, 4))
    s.fill((236, 240, 244), (288, 100, 16, 22))
    pygame.draw.ellipse(s, (110, 170, 230), (288, 88, 16, 14))
    for x in (40, 130):
        s.fill((30, 30, 30), (x + 2, 148, 1, 1))
        pygame.draw.circle(s, (30, 30, 34), (x, 150), 7)
        pygame.draw.circle(s, (30, 30, 34), (x + 36, 150), 7)
        pygame.draw.circle(s, (150, 150, 156), (x, 150), 3)
        pygame.draw.circle(s, (150, 150, 156), (x + 36, 150), 3)
        pygame.draw.polygon(s, (40, 160, 90), [(x - 2, 142), (x + 22, 132), (x + 38, 140), (x + 14, 146)])
        s.fill((30, 30, 34), (x + 8, 130, 16, 4))
        s.fill((150, 150, 156), (x + 30, 128, 2, 10))
    return s


def ojol_base(low, t):
    low.blit(_get("ojol_base", _ojol_base), (0, 0))
    if (t // 15) % 2:
        low.fill((250, 60, 60), (300, 32, 4, 4))
    for x in (80, 240):
        _glow(low, x, 4, 30, (255, 250, 240), 0.2)


def _pos_ronda():
    s = pygame.Surface((W, H))
    rng = random.Random(95)
    _grad_box(s, 0, 0, W, 120, (16, 20, 44), (40, 44, 70))
    for _ in range(30):
        s.set_at((rng.randint(0, W - 1), rng.randint(0, 80)), (200, 200, 230))
    pygame.draw.circle(s, (240, 236, 200), (60, 30), 7)
    for x, w, h in ((0, 70, 30), (230, 90, 36)):
        s.fill((30, 30, 44), (x, 120 - h, w, h))
        pygame.draw.polygon(s, (24, 24, 36), [(x - 4, 120 - h), (x + w // 2, 120 - h - 14), (x + w + 4, 120 - h)])
        s.fill((240, 200, 120), (x + 14, 120 - h + 10, 6, 6))
    s.fill((40, 50, 40), (0, 120, W, H - 120))
    # pos ronda bambu (dari dalam)
    for x in (70, 250):
        s.fill((150, 120, 70), (x, 30, 7, 112))
        for y in (54, 84, 114):
            s.fill((120, 94, 52), (x - 1, y, 9, 2))
    s.fill((160, 70, 50), (60, 20, 200, 12))
    for x in range(60, 260, 8):
        s.fill((130, 56, 40), (x, 26, 4, 6))
    s.fill((170, 140, 90), (70, 122, 187, 8))
    for x in range(72, 256, 6):
        s.fill((150, 120, 74), (x, 122, 2, 8))
    # kentongan, papan jadwal ronda, TV kecil, papan catur, termos
    s.fill((60, 40, 30), (230, 34, 1, 10))
    pygame.draw.ellipse(s, (150, 100, 60), (222, 44, 16, 40))
    s.fill((60, 40, 30), (228, 56, 4, 16))
    s.fill((240, 236, 220), (90, 40, 46, 40))
    s.fill((200, 50, 50), (90, 40, 46, 6))
    for k in range(6):
        s.fill((60, 60, 70), (94, 50 + k * 5, rng.randint(20, 36), 1))
    s.fill((60, 60, 66), (160, 98, 30, 24))
    s.fill((40, 60, 90), (163, 101, 22, 17))
    s.fill((180, 180, 186), (187, 102, 2, 2))
    s.fill((230, 210, 170), (100, 114, 20, 8))
    for i in range(4):
        for j in range(2):
            if (i + j) % 2:
                s.fill((60, 40, 30), (100 + i * 5, 114 + j * 4, 5, 4))
    s.fill((200, 60, 60), (130, 110, 6, 12))
    s.fill((240, 240, 240), (140, 116, 8, 6))
    return s


def pos_ronda(low, t):
    low.blit(_get("pos_ronda", _pos_ronda), (0, 0))
    c = [(90, 150, 210), (200, 140, 90), (120, 190, 120)][(t // 90) % 3]
    low.fill(c, (163, 101, 22, 17))
    for y in range(101, 118, 2):
        low.fill(_shade(c, -24), (163, y, 22, 1))
    _glow(low, 176, 110, 24, c, 0.4)
    bx, by = _pendant(low, 160, 32, 10, t, (60, 60, 60), 0.6)
    _glow(low, bx, by + 10, 60, (255, 220, 140), 0.5)
    for k in range(3):                                                    # laron
        a = t / (8 + k) + k * 2
        low.set_at((bx + int(math.cos(a) * (6 + k * 3)), by + 8 + int(math.sin(a * 1.4) * 4)), (255, 250, 220))


def klinik(low, t):
    low.blit(_get("rs", _rs_static), (0, 0))
    _grad_box(low, 235, 41, 66, 46, (130, 186, 236), (214, 234, 248))
    for k in range(4):
        low.fill((236, 238, 240), (235, 41 + k * 3, 66, 2))
    low.fill((150, 160, 170), (267, 41, 2, 46))
    beat = 40
    pts = [(21 + x, 70 - (7 if (x + t // 2) % beat == 0 else (-3 if (x + t // 2) % beat == 1 else 0))) for x in range(28)]
    pygame.draw.lines(low, (90, 230, 120), False, pts, 1)


# ================================================================== PELAYARAN (layar perjalanan kapal)
def _pulau(seed, w, h, col):
    rng = random.Random(seed)
    s = pygame.Surface((w, h + 4), pygame.SRCALPHA)
    pts = [(0, h)] + [(x, h - int(h * math.sin(math.pi * x / w) ** 0.8) + rng.randint(0, 2)) for x in range(0, w + 1, 4)] + [(w, h)]
    pygame.draw.polygon(s, col, pts)
    for _ in range(w // 6):
        x = rng.randint(2, w - 3)
        y = h - int(h * math.sin(math.pi * x / w) ** 0.8)
        pygame.draw.circle(s, _shade(col, 14), (x, y + 2), 2)
    s.fill((230, 220, 180), (w // 5, h, w * 3 // 5, 2))
    return s


def _kapal_penumpang():
    s = pygame.Surface((180, 70), pygame.SRCALPHA)
    pygame.draw.polygon(s, (240, 240, 240), [(0, 40), (180, 40), (164, 68), (14, 68)])
    s.fill((200, 50, 50), (8, 58, 162, 5))
    s.fill((30, 60, 110), (12, 63, 150, 4))
    for k in range(14):
        pygame.draw.circle(s, (60, 90, 140), (20 + k * 11, 50), 2)
    s.fill((246, 246, 246), (24, 22, 130, 18))
    s.fill((230, 230, 232), (24, 22, 130, 2))
    for k in range(12):
        s.fill((90, 150, 210), (28 + k * 10, 27, 7, 6))
    s.fill((250, 250, 250), (44, 8, 80, 14))
    for k in range(7):
        s.fill((90, 150, 210), (48 + k * 10, 11, 7, 6))
    s.fill((60, 60, 66), (24, 39, 130, 1))
    for x in range(24, 154, 4):
        s.fill((200, 200, 206), (x, 18, 1, 4))
    s.fill((40, 40, 48), (112, 0, 14, 10))
    s.fill((200, 50, 50), (112, 2, 14, 3))
    for k, x in enumerate((30, 138)):                                      # sekoci
        pygame.draw.ellipse(s, (240, 130, 40), (x, 16, 18, 7))
    s.fill((250, 250, 250), (150, 34, 4, 6))
    return s


def pelayaran(low, t):
    sky = _get("lay_sky", lambda: _sky_grad((110, 176, 236), (220, 236, 248)))
    low.blit(sky, (0, 0))
    pygame.draw.circle(low, (255, 250, 220), (268, 34), 10)
    _glow(low, 268, 34, 40, (255, 240, 180), 0.35)
    for i, (y, k, sp_) in enumerate(((22, 0.9, 0.08), (40, 0.7, 0.05), (14, 0.6, 0.12))):
        _cloud(low, W + 40 - (t * sp_ + i * 130) % (W + 90), y, k)
    for i, (seed, w, h, col, sp_, y) in enumerate(((3, 120, 18, (120, 160, 160), 0.12, 96), (7, 80, 12, (140, 176, 176), 0.07, 98),
                                                   (11, 60, 22, (90, 140, 110), 0.25, 98))):
        isl = _get(("pulau", seed), lambda seed=seed, w=w, h=h, col=col: _pulau(seed, w, h, col))
        x = W - (t * sp_ + i * 170) % (W + w + 60) + 30
        low.blit(isl, (int(x) - w, y - h))
    _grad_box(low, 0, 98, W, H - 98, (60, 130, 186), (30, 80, 130))
    for k in range(70):                                                    # ombak bergerak
        x = (k * 37 - t * (1 + (k % 3) * 0.6)) % (W + 20) - 10
        y = 102 + (k * 13) % 76
        low.fill((120, 180, 224) if k % 4 else (220, 236, 248), (int(x), y, 4 + (k % 3) * 3, 1))
    bob = math.sin(t / 14) * 2
    tilt = math.sin(t / 22) * 1
    ship = _get("kapal_penumpang", _kapal_penumpang)
    img = pygame.transform.rotate(ship, tilt)
    sx, sy = 70, int(52 + bob)
    for k in range(10):                                                    # buih di belakang kapal
        wx = sx + 170 + k * 10 + (t * 2) % 10
        low.fill((236, 244, 250), (wx, 118 + (k % 2) * 3 + int(bob), 8 - k // 2, 1))
    for k in range(6):
        low.fill((236, 244, 250), (sx + 4 - k * 3, 116 + k + int(bob), 6, 1))
    low.blit(img, (sx, sy))
    for k in range(3):                                                     # penumpang di dek
        px = sx + 60 + k * 26
        low.fill([(200, 60, 60), (60, 90, 160), (240, 200, 60)][k], (px, sy + 34, 3, 5))
        low.fill((200, 150, 110), (px, sy + 32, 3, 2))
    for k in range(4):                                                     # asap cerobong
        ph = (t * 0.5 + k * 10) % 40
        r = 3 + int(ph / 8)
        pygame.draw.circle(low, (226, 226, 230), (int(sx + 120 + ph * 1.2), int(sy - 2 - ph * 0.6)), r)
    for i in range(3):                                                     # camar
        bx = (t * 0.7 + i * 80) % (W + 40) - 20
        by = 50 + i * 10 + math.sin(t / 10 + i) * 4
        w = 2 if (t // 7 + i) % 2 else 0
        pygame.draw.line(low, (250, 250, 250), (bx - 4, by - w), (bx, by + 1), 2)
        pygame.draw.line(low, (250, 250, 250), (bx, by + 1), (bx + 4, by - w), 2)
    ph = t % 240                                                           # ikan terbang sesekali
    if ph < 30:
        fx = 260 - ph * 3
        fy = 140 - math.sin(ph / 30 * math.pi) * 18
        low.fill((180, 200, 220), (int(fx), int(fy), 5, 2))
        low.set_at((int(fx) + 2, int(fy) - 1), (220, 230, 240))


def _sky_grad(top, bot):
    s = pygame.Surface((W, 100))
    _grad_box(s, 0, 0, W, 100, top, bot)
    return s


# ================================================================== POS RONDA SIANG
def _pos_ronda_siang():
    s = pygame.Surface((W, H))
    rng = random.Random(97)
    _grad_box(s, 0, 0, W, 120, (120, 186, 240), (220, 236, 248))
    for x, w, h in ((0, 70, 30), (230, 90, 36)):
        s.fill((200, 170, 120), (x, 120 - h, w, h))
        pygame.draw.polygon(s, (180, 80, 60), [(x - 4, 120 - h), (x + w // 2, 120 - h - 14), (x + w + 4, 120 - h)])
        s.fill((150, 200, 230), (x + 14, 120 - h + 10, 8, 7))
    _treeline(s, 104, (70, 130, 70), rng, 18)
    s.fill((110, 160, 80), (0, 120, W, H - 120))
    for _ in range(120):
        s.set_at((rng.randint(0, W - 1), rng.randint(121, H - 1)), rng.choice([(96, 146, 70), (130, 180, 96)]))
    for x in (70, 250):
        s.fill((170, 140, 84), (x, 30, 7, 112))
        for y in (54, 84, 114):
            s.fill((140, 112, 66), (x - 1, y, 9, 2))
    s.fill((190, 90, 60), (60, 20, 200, 12))
    for x in range(60, 260, 8):
        s.fill((160, 70, 48), (x, 26, 4, 6))
    s.fill((190, 160, 104), (70, 122, 187, 8))
    for x in range(72, 256, 6):
        s.fill((166, 136, 86), (x, 122, 2, 8))
    s.fill((60, 40, 30), (230, 34, 1, 10))
    pygame.draw.ellipse(s, (160, 110, 66), (222, 44, 16, 40))
    s.fill((60, 40, 30), (228, 56, 4, 16))
    s.fill((244, 240, 226), (90, 40, 46, 40))
    s.fill((200, 50, 50), (90, 40, 46, 6))
    for k in range(6):
        s.fill((60, 60, 70), (94, 50 + k * 5, rng.randint(20, 36), 1))
    s.fill((70, 70, 76), (160, 98, 30, 24))
    s.fill((30, 34, 40), (163, 101, 22, 17))
    s.fill((240, 220, 180), (100, 114, 20, 8))
    for i in range(4):
        for j in range(2):
            if (i + j) % 2:
                s.fill((60, 40, 30), (100 + i * 5, 114 + j * 4, 5, 4))
    s.fill((200, 60, 60), (130, 110, 6, 12))
    s.fill((240, 240, 240), (140, 116, 8, 6))
    pygame.draw.circle(s, (160, 160, 166), (210, 118), 4)                  # kopi & asbak
    s.fill((120, 80, 50), (200, 114, 6, 8))
    return s


def pos_ronda_hari(low, t, night):
    if night:
        pos_ronda(low, t)
        return
    low.blit(_get("pos_ronda_siang", _pos_ronda_siang), (0, 0))
    _cloud(low, (40 + t * 0.06) % (W + 70) - 40, 24, 0.8)
    _birds(low, t, 40, 2)
    for k in range(3):                                                     # ayam lewat
        cx = (t * 0.3 + k * 110) % (W + 40) - 20
        pygame.draw.ellipse(low, (250, 246, 236) if k % 2 else (170, 90, 50), (int(cx) - 4, 146, 8, 5))
        pygame.draw.circle(low, (250, 246, 236) if k % 2 else (190, 110, 60), (int(cx) + 4, 146), 2)
        low.set_at((int(cx) + 5, 145), (220, 40, 40))


# ================================================================== RUANG KURSUS (interior: deretan komputer)
def _kursus_in():
    s = _lab().copy()
    rng = random.Random(99)
    s.fill((214, 222, 230), (0, 96, W, 36))
    for row, (y, sc) in enumerate(((98, 1.0), (128, 1.15))):
        s.fill((160, 120, 86), (0, y + 12, W, 4))
        s.fill((140, 104, 74), (0, y + 16, W, 2))
        for k in range(5):
            x = 20 + k * 62 + row * 14
            if row == 1 and k in (1, 3):
                continue                                                   # kursi kosong untukmu
            s.fill((40, 44, 52), (x, y - 6, 26, 16))
            s.fill((90, 150, 210), (x + 2, y - 4, 22, 12))
            s.fill((240, 240, 240), (x + 4, y - 2, 10, 1))
            s.fill((60, 60, 66), (x + 10, y + 10, 6, 2))
            s.fill((150, 152, 160), (x + 2, y + 12, 20, 2))
            if rng.random() < 0.7 and row == 0:
                pygame.draw.circle(s, (200, 150, 110), (x + 13, y - 12), 5)
                s.fill(rng.choice([(40, 30, 30), (60, 40, 30), (30, 30, 34)]), (x + 8, y - 18, 10, 4))
                s.fill(rng.choice([(200, 80, 80), (80, 120, 200), (90, 170, 90)]), (x + 6, y - 7, 14, 3))
    for x in range(30, W, 62):                                             # kursi
        s.fill((60, 120, 200), (x, 146, 14, 6))
        s.fill((40, 90, 160), (x + 6, 152, 2, 10))
    return s


def kursus_in(low, t):
    low.blit(_get("kursus_in", _kursus_in), (0, 0))
    for k in range(4):
        if (t // 25 + k) % 3 == 0:
            low.fill((250, 250, 250), (26 + k * 62, 96, 6, 1))
