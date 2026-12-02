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
