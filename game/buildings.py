"""Gambar latar kota & bangunan (pixel art, di-cache)."""
import math
import random
import pygame

from engine import W, H
import sprites as sp

OUT = (34, 26, 32)
GROUND = 140
BH = 140          # tinggi kanvas bangunan; dasar bangunan di y=140
PAD = 12

_cache = {}
_lit = []


def R(s, c, x, y, w, h):
    pygame.draw.rect(s, c, (int(x), int(y), int(w), int(h)))


def box(s, c, x, y, w, h):
    R(s, c, x, y, w, h)
    pygame.draw.rect(s, OUT, (int(x), int(y), int(w), int(h)), 1)


def sh(c, d):
    return sp.shade(c, d)


def window(s, x, y, w, h, frame=(235, 232, 222), glass=(150, 200, 230), curtain=None):
    box(s, frame, x - 1, y - 1, w + 2, h + 2)
    R(s, glass, x, y, w, h)
    R(s, sh(glass, 35), x + 1, y + 1, max(1, w // 3), 1)
    R(s, frame, x + w // 2, y, 1, h)
    if curtain:
        R(s, curtain, x, y, 2, h)
        R(s, curtain, x + w - 2, y, 2, h)
    R(s, sh(frame, -40), x - 2, y + h + 1, w + 4, 1)
    _lit.append((x, y, w, h))


def door(s, x, y, w, h, col=(110, 72, 44)):
    box(s, sh(col, -30), x - 1, y - 1, w + 2, h + 1)
    R(s, col, x, y, w, h)
    R(s, sh(col, 25), x + 1, y + 1, w - 2, 1)
    R(s, sh(col, -25), x + 2, y + 3, w - 4, h // 2 - 4)
    R(s, (230, 200, 90), x + w - 3, y + h // 2, 1, 2)


def bricks(s, x, y, w, h, base):
    R(s, base, x, y, w, h)
    mort = sh(base, -25)
    for row, yy in enumerate(range(y + 3, y + h, 4)):
        R(s, mort, x, yy, w, 1)
        off = 0 if row % 2 else 4
        for xx in range(x + off, x + w, 8):
            R(s, mort, xx, yy - 3, 1, 3)


def planks(s, x, y, w, h, base):
    R(s, base, x, y, w, h)
    for xx in range(x, x + w, 5):
        R(s, sh(base, -22), xx, y, 1, h)
        R(s, sh(base, 12), xx + 2, y + 2, 1, h - 4)


def tile_roof(s, x, y, w, h, col, over=6):
    pts = [(x - over, y + h), (x + 6, y), (x + w - 6, y), (x + w + over, y + h)]
    pygame.draw.polygon(s, col, pts)
    for yy in range(y + 3, y + h, 3):
        k = (yy - y) / h
        x1 = x + 6 - (6 + over) * k
        x2 = x + w - 6 + (6 + over) * k
        R(s, sh(col, -28), x1, yy, x2 - x1, 1)
    R(s, sh(col, 30), x + 6, y, w - 12, 1)
    pygame.draw.polygon(s, OUT, pts, 1)


def awning(s, x, y, w, c1, c2=(240, 240, 236), drop=8):
    for i, xx in enumerate(range(x, x + w, 8)):
        c = c1 if i % 2 == 0 else c2
        R(s, c, xx, y, min(8, x + w - xx), drop)
        pygame.draw.polygon(s, c, [(xx, y + drop), (xx + 8, y + drop), (xx + 4, y + drop + 3)])
    R(s, sh(c1, -40), x, y, w, 1)


def board(s, cx, y, w, col=(30, 30, 44)):
    box(s, col, cx - w // 2, y, w, 11)
    R(s, sh(col, 30), cx - w // 2 + 1, y + 1, w - 2, 1)


def plant(s, x, y, rng):
    box(s, (160, 90, 60), x, y - 5, 7, 5)
    for _ in range(5):
        pygame.draw.circle(s, rng.choice([(70, 150, 70), (90, 175, 80), (50, 125, 60)]),
                           (x + rng.randint(1, 6), y - 6 - rng.randint(0, 4)), 3)


# -------------------------------------------------------------- tipe bangunan
def b_rumah(s, x, w, rng):
    y = GROUND - 62
    planks(s, x, y, w, 62, (160, 112, 70))
    pygame.draw.rect(s, OUT, (x, y, w, 62), 1)
    tile_roof(s, x - 2, y - 26, w + 4, 26, (150, 64, 48), 8)
    R(s, (120, 84, 54), x - 6, GROUND - 4, w + 12, 4)
    window(s, x + 10, y + 16, 18, 16, curtain=(200, 80, 80))
    window(s, x + w - 28, y + 16, 18, 16, curtain=(200, 80, 80))
    door(s, x + w // 2 - 8, GROUND - 30, 16, 26)
    plant(s, x + 4, GROUND - 4, rng)
    plant(s, x + w - 12, GROUND - 4, rng)


def b_sawah(s, x, w, rng):
    for i in range(10):
        yy = GROUND - 30 + i * 3
        R(s, (90, 150, 60) if i % 2 else (110, 170, 70), x, yy, w, 3)
    for xx in range(x + 2, x + w - 2, 4):
        for yy in range(GROUND - 30, GROUND, 6):
            R(s, (200, 190, 80), xx, yy - 2, 1, 3)
            R(s, (230, 210, 100), xx, yy - 3, 1, 1)
    # gubuk
    gx = x + w - 46
    R(s, (120, 80, 50), gx + 2, GROUND - 40, 3, 40)
    R(s, (120, 80, 50), gx + 33, GROUND - 40, 3, 40)
    box(s, (140, 100, 60), gx, GROUND - 18, 38, 4)
    pygame.draw.polygon(s, (190, 160, 90), [(gx - 6, GROUND - 38), (gx + 19, GROUND - 56),
                                            (gx + 44, GROUND - 38)])
    pygame.draw.polygon(s, OUT, [(gx - 6, GROUND - 38), (gx + 19, GROUND - 56), (gx + 44, GROUND - 38)], 1)
    # orang-orangan sawah
    sx = x + 30
    R(s, (110, 80, 50), sx, GROUND - 46, 2, 30)
    R(s, (110, 80, 50), sx - 10, GROUND - 40, 22, 2)
    box(s, (200, 80, 60), sx - 5, GROUND - 42, 12, 10)
    box(s, (230, 200, 150), sx - 3, GROUND - 52, 8, 8)
    pygame.draw.polygon(s, (200, 170, 80), [(sx - 7, GROUND - 52), (sx + 1, GROUND - 58), (sx + 9, GROUND - 52)])


def b_warung(s, x, w, rng):
    y = GROUND - 52
    bricks(s, x, y, w, 52, (205, 180, 140))
    pygame.draw.rect(s, OUT, (x, y, w, 52), 1)
    R(s, (120, 70, 40), x - 4, y - 6, w + 8, 6)
    awning(s, x - 4, y, w + 8, (215, 55, 55))
    box(s, (130, 85, 50), x + 4, GROUND - 22, w - 8, 22)
    R(s, (160, 110, 70), x + 4, GROUND - 22, w - 8, 2)
    for k in range(max(1, (w - 16) // 13)):
        jx = x + 8 + k * 13
        box(s, (200, 230, 240), jx, GROUND - 32, 9, 10)
        R(s, [(240, 180, 60), (220, 90, 60), (250, 220, 120)][k % 3], jx + 1, GROUND - 28, 7, 5)
    board(s, x + w // 2, y + 14, min(80, w - 10))


def b_balai(s, x, w, rng):
    y = GROUND - 56
    R(s, (236, 232, 218), x, y, w, 56)
    pygame.draw.rect(s, OUT, (x, y, w, 56), 1)
    tile_roof(s, x - 4, y - 18, w + 8, 18, (120, 70, 50), 10)
    pygame.draw.polygon(s, (100, 58, 40), [(x + w // 2 - 20, y - 18), (x + w // 2, y - 34), (x + w // 2 + 20, y - 18)])
    for k in range(4):
        R(s, (210, 200, 180), x + 8 + k * (w - 20) // 3, y + 4, 4, 52)
    window(s, x + 14, y + 22, 16, 14)
    window(s, x + w - 30, y + 22, 16, 14)
    door(s, x + w // 2 - 9, GROUND - 30, 18, 30)
    board(s, x + w // 2, y + 6, min(90, w - 20))
    # tiang bendera
    R(s, (200, 200, 200), x + w + 6, GROUND - 80, 2, 80)
    R(s, (220, 40, 40), x + w + 8, GROUND - 79, 14, 5)
    R(s, (245, 245, 245), x + w + 8, GROUND - 74, 14, 5)


def b_masjid(s, x, w, rng):
    y = GROUND - 54
    R(s, (240, 240, 230), x, y, w, 54)
    pygame.draw.rect(s, OUT, (x, y, w, 54), 1)
    R(s, (60, 140, 90), x, y, w, 4)
    cx = x + w // 2
    pygame.draw.circle(s, (60, 150, 95), (cx, y - 2), 22)
    pygame.draw.circle(s, OUT, (cx, y - 2), 22, 1)
    R(s, (240, 240, 230), x - 1, y, w + 2, 30)
    R(s, (60, 140, 90), x, y, w, 4)
    pygame.draw.circle(s, (120, 200, 140), (cx - 8, y - 14), 4)
    R(s, (220, 190, 80), cx - 1, y - 32, 2, 8)
    pygame.draw.circle(s, (220, 190, 80), (cx, y - 34), 3)
    for k in range(3):
        ax = x + 10 + k * (w - 30) // 2
        pygame.draw.rect(s, (60, 140, 90), (ax, y + 14, 14, 20), border_top_left_radius=7,
                         border_top_right_radius=7)
        _lit.append((ax + 2, y + 18, 10, 14))
    door(s, cx - 8, GROUND - 22, 16, 22, (70, 120, 90))
    # menara
    mx = x + w - 10
    box(s, (235, 235, 225), mx, GROUND - 92, 10, 92)
    pygame.draw.polygon(s, (60, 150, 95), [(mx - 2, GROUND - 92), (mx + 5, GROUND - 104), (mx + 12, GROUND - 92)])
    R(s, (60, 140, 90), mx, GROUND - 70, 10, 3)


def b_terminal(s, x, w, rng):
    y = GROUND - 46
    R(s, (100, 140, 170), x + 10, y, w - 20, 46)
    pygame.draw.rect(s, OUT, (x + 10, y, w - 20, 46), 1)
    for k in range(4):
        window(s, x + 18 + k * (w - 40) // 4, y + 10, (w - 60) // 4, 14, glass=(170, 210, 235))
    box(s, (70, 90, 120), x - 4, y - 10, w + 8, 10)
    for k in range(0, w, 30):
        R(s, (180, 180, 190), x + k, y, 3, 46)
    board(s, x + w // 2, y - 9, min(110, w - 20), (40, 70, 120))
    # bus
    bx = x + 16
    box(s, (230, 120, 40), bx, GROUND - 28, 70, 24)
    R(s, (250, 160, 70), bx + 1, GROUND - 27, 68, 2)
    for k in range(5):
        R(s, (170, 210, 235), bx + 4 + k * 13, GROUND - 24, 10, 8)
    for wx in (bx + 12, bx + 56):
        pygame.draw.circle(s, (30, 30, 30), (wx, GROUND - 3), 5)


def b_stasiun(s, x, w, rng):
    y = GROUND - 70
    bricks(s, x, y, w, 70, (200, 120, 90))
    pygame.draw.rect(s, OUT, (x, y, w, 70), 1)
    R(s, (90, 60, 50), x - 4, y - 6, w + 8, 6)
    cx = x + w // 2
    pygame.draw.polygon(s, (170, 90, 70), [(cx - 30, y - 6), (cx, y - 24), (cx + 30, y - 6)])
    pygame.draw.circle(s, (245, 245, 235), (cx, y - 12), 6)
    pygame.draw.circle(s, OUT, (cx, y - 12), 6, 1)
    R(s, OUT, cx, y - 16, 1, 4)
    R(s, OUT, cx, y - 12, 3, 1)
    for k in range(4):
        ax = x + 10 + k * (w - 30) // 3
        pygame.draw.rect(s, (235, 230, 215), (ax - 1, y + 14, 16, 26), border_top_left_radius=8,
                         border_top_right_radius=8)
        pygame.draw.rect(s, (150, 200, 230), (ax + 1, y + 16, 12, 24), border_top_left_radius=6,
                         border_top_right_radius=6)
        _lit.append((ax + 1, y + 20, 12, 20))
    door(s, cx - 10, GROUND - 26, 20, 26, (90, 70, 60))
    board(s, cx, y + 2, min(110, w - 20))


def b_kos(s, x, w, rng):
    y = GROUND - 84
    bricks(s, x, y, w, 84, rng.choice([(214, 186, 146), (196, 170, 140), (220, 200, 170)]))
    pygame.draw.rect(s, OUT, (x, y, w, 84), 1)
    tile_roof(s, x - 2, y - 18, w + 4, 18, (150, 66, 52))
    for r in range(2):
        for k in range(4):
            window(s, x + 8 + k * (w - 16) // 4, y + 14 + r * 30, 14, 14,
                   curtain=rng.choice([(200, 80, 80), (80, 120, 200), (200, 180, 80)]))
    R(s, (90, 90, 90), x, y + 40, w, 2)
    for k in range(0, w, 6):
        R(s, (90, 90, 90), x + k, y + 34, 1, 6)
    door(s, x + w // 2 - 8, GROUND - 26, 16, 26)
    board(s, x + w // 2, y + 2, min(90, w - 10))
    for k, c in enumerate([(220, 60, 60), (60, 120, 220), (240, 220, 80)]):
        R(s, c, x + 6 + k * 9, y + 36, 6, 7)


def b_ronda(s, x, w, rng):
    y = GROUND - 40
    R(s, (120, 80, 50), x + 2, y, 3, 40)
    R(s, (120, 80, 50), x + w - 5, y, 3, 40)
    box(s, (150, 105, 65), x, GROUND - 16, w, 4)
    tile_roof(s, x - 2, y - 14, w + 4, 14, (130, 80, 50), 5)
    box(s, (170, 120, 60), x + 8, y + 2, 5, 14)
    board(s, x + w // 2, y - 12, min(70, w + 10))


def b_ojol(s, x, w, rng):
    y = GROUND - 44
    box(s, (40, 160, 90), x - 4, y, w + 8, 8)
    R(s, (90, 200, 130), x - 4, y, w + 8, 2)
    for k in (0, w - 3):
        R(s, (80, 80, 90), x + k, y + 8, 3, 36)
    R(s, (60, 60, 70), x, y + 8, w, 1)
    for k in range(3):
        sp.motor(s, x + 18 + k * 34, GROUND - 1, (40, 160, 90), 1)
    board(s, x + w // 2, y - 12, min(90, w - 10), (20, 90, 50))


def b_kursus(s, x, w, rng):
    y = GROUND - 62
    R(s, (120, 165, 210), x, y, w, 62)
    pygame.draw.rect(s, OUT, (x, y, w, 62), 1)
    R(s, (90, 130, 180), x, y + 18, w, 2)
    window(s, x + 6, y + 26, w - 34, 26, glass=(190, 220, 240))
    R(s, (240, 240, 240), x + 10, y + 40, 20, 10)
    R(s, (150, 150, 160), x + 12, y + 36, 16, 4)
    door(s, x + w - 24, GROUND - 28, 16, 28, (80, 100, 140))
    board(s, x + w // 2, y + 4, min(90, w - 8))


def b_taman(s, x, w, rng):
    R(s, (90, 160, 80), x, GROUND - 6, w, 6)
    for k in range(0, w, 10):
        R(s, (240, 240, 240), x + k, GROUND - 14, 2, 10)
    R(s, (240, 240, 240), x, GROUND - 13, w, 1)
    for tx in (x + 18, x + w - 22):
        R(s, (110, 75, 45), tx - 2, GROUND - 40, 5, 30)
        for _ in range(9):
            pygame.draw.circle(s, rng.choice([(60, 140, 70), (80, 165, 80), (50, 120, 60)]),
                               (tx + rng.randint(-12, 12), GROUND - 46 + rng.randint(-10, 6)), 8)
    cx = x + w // 2
    box(s, (190, 190, 200), cx - 20, GROUND - 12, 40, 8)
    R(s, (120, 180, 230), cx - 18, GROUND - 11, 36, 4)
    R(s, (180, 180, 190), cx - 2, GROUND - 28, 4, 16)
    R(s, (160, 210, 250), cx - 1, GROUND - 34, 2, 6)
    box(s, (130, 90, 60), x + 40, GROUND - 12, 18, 3)
    board(s, cx, GROUND - 64, min(110, w - 20), (40, 90, 50))


def b_karir(s, x, w, rng):
    h = 120
    y = GROUND - h
    R(s, (90, 110, 140), x, y, w, h)
    pygame.draw.rect(s, OUT, (x, y, w, h), 1)
    R(s, (70, 90, 120), x, y, w, 6)
    cols = max(3, (w - 12) // 20)
    for r in range(6):
        for k in range(cols):
            wx = x + 8 + k * ((w - 16) // cols)
            window(s, wx, y + 22 + r * 14, (w - 16) // cols - 6, 9, frame=(180, 190, 200),
                   glass=(120, 170, 210))
    cx = x + w // 2
    box(s, (200, 200, 210), cx - 22, GROUND - 28, 44, 28)
    R(s, (140, 190, 225), cx - 18, GROUND - 25, 36, 25)
    R(s, (200, 200, 210), cx, GROUND - 25, 1, 25)
    board(s, cx, y + 8, min(120, w - 10), (30, 40, 70))


def b_gang(s, x, w, rng):
    y = GROUND - 92
    bricks(s, x, y, 22, 92, (150, 110, 100))
    bricks(s, x + w - 22, y + 10, 22, 82, (140, 120, 110))
    pygame.draw.rect(s, OUT, (x, y, 22, 92), 1)
    pygame.draw.rect(s, OUT, (x + w - 22, y + 10, 22, 82), 1)
    R(s, (40, 34, 40), x + 22, y + 20, w - 44, 72)
    R(s, (60, 54, 58), x + 22, GROUND - 6, w - 44, 6)
    R(s, (200, 60, 120), x + 4, y + 50, 12, 3)
    R(s, (60, 180, 220), x + 6, y + 56, 8, 3)
    R(s, (80, 80, 80), x + 22, y + 34, w - 44, 1)
    R(s, (230, 220, 160), x + w // 2 - 1, y + 22, 3, 3)
    _lit.append((x + w // 2 - 1, y + 22, 3, 3))
    board(s, x + w // 2, y + 6, min(76, w + 4))


def b_kantorpos(s, x, w, rng):
    y = GROUND - 60
    R(s, (240, 140, 50), x, y, w, 60)
    pygame.draw.rect(s, OUT, (x, y, w, 60), 1)
    R(s, (210, 110, 40), x, y, w, 6)
    window(s, x + 8, y + 24, 22, 18)
    window(s, x + w - 30, y + 24, 22, 18)
    box(s, (250, 250, 245), x + w // 2 - 9, y + 10, 18, 12)
    pygame.draw.lines(s, OUT, False, [(x + w // 2 - 9, y + 10), (x + w // 2, y + 17), (x + w // 2 + 9, y + 10)])
    door(s, x + w // 2 - 8, GROUND - 26, 16, 26, (120, 70, 40))
    board(s, x + w // 2, y - 12, min(90, w), (180, 80, 30))


def b_mall(s, x, w, rng):
    h = 104
    y = GROUND - h
    R(s, (200, 205, 215), x, y, w, h)
    pygame.draw.rect(s, OUT, (x, y, w, h), 1)
    R(s, (120, 180, 220), x + 6, y + 20, w - 12, 60)
    for k in range(0, w - 12, 14):
        R(s, (160, 200, 230), x + 6 + k, y + 20, 1, 60)
    for k in range(3):
        R(s, (160, 200, 230), x + 6, y + 40 + k * 20, w - 12, 1)
    _lit.append((x + 6, y + 20, w - 12, 60))
    box(s, (220, 60, 80), x + 14, y + 4, 40, 12)
    box(s, (60, 120, 220), x + w - 54, y + 4, 40, 12)
    box(s, (230, 230, 235), x + w // 2 - 28, GROUND - 22, 56, 22)
    R(s, (140, 190, 225), x + w // 2 - 24, GROUND - 20, 48, 20)
    board(s, x + w // 2, y + 84, min(130, w - 20), (60, 40, 80))


def b_pelabuhan(s, x, w, rng):
    R(s, (60, 110, 160), x, GROUND - 22, w, 22)
    for k in range(0, w, 12):
        R(s, (120, 170, 210), x + k + (k // 12 % 2) * 4, GROUND - 18, 5, 1)
    # kapal
    kx = x + 70
    pygame.draw.polygon(s, (180, 50, 50), [(kx, GROUND - 30), (kx + 120, GROUND - 30), (kx + 110, GROUND - 14),
                                           (kx + 8, GROUND - 14)])
    pygame.draw.polygon(s, OUT, [(kx, GROUND - 30), (kx + 120, GROUND - 30), (kx + 110, GROUND - 14),
                                 (kx + 8, GROUND - 14)], 1)
    box(s, (240, 240, 240), kx + 70, GROUND - 52, 36, 22)
    for k in range(4):
        R(s, (90, 140, 190), kx + 74 + k * 8, GROUND - 46, 5, 5)
    for k, c in enumerate([(220, 120, 40), (60, 120, 200), (90, 170, 90), (200, 60, 60)]):
        box(s, c, kx + 8 + (k % 2) * 30, GROUND - 42 - (k // 2) * 12, 28, 12)
    # dermaga & peti kemas
    box(s, (130, 110, 90), x, GROUND - 8, 70, 8)
    for k, c in enumerate([(200, 70, 60), (70, 120, 190), (230, 180, 60)]):
        box(s, c, x + 4, GROUND - 20 - k * 12, 36, 12)
        for j in range(4):
            R(s, sp.shade(c, -30), x + 8 + j * 8, GROUND - 19 - k * 12, 1, 10)
    # derek
    cx = x + w - 20
    R(s, (230, 180, 40), cx, GROUND - 110, 5, 110)
    R(s, (230, 180, 40), cx - 70, GROUND - 110, 90, 5)
    pygame.draw.rect(s, OUT, (cx, GROUND - 110, 5, 110), 1)
    R(s, (60, 60, 60), cx - 50, GROUND - 105, 1, 40)
    box(s, (90, 170, 90), cx - 60, GROUND - 66, 22, 10)
    board(s, x + w // 2, GROUND - 96, 120, (30, 60, 100))


TYPES = {"rumah": b_rumah, "sawah": b_sawah, "warung": b_warung, "balai": b_balai, "masjid": b_masjid,
         "terminal": b_terminal, "stasiun": b_stasiun, "kos": b_kos, "ronda": b_ronda, "ojol": b_ojol,
         "kursus": b_kursus, "taman": b_taman, "karir": b_karir, "gang": b_gang,
         "kantorpos": b_kantorpos, "mall": b_mall, "pelabuhan": b_pelabuhan}


def building_surface(b, night):
    key = (b["id"], night)
    got = _cache.get(key)
    if got is not None:
        return got
    w = b["w"]
    s = pygame.Surface((w + PAD * 2 + 40, BH), pygame.SRCALPHA)
    _lit.clear()
    TYPES[b["type"]](s, PAD, w, random.Random(b["id"]))
    lit = list(_lit)
    if night:
        dark = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        dark.fill((105, 105, 150, 255))
        s.blit(dark, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        rng = random.Random(b["id"] + "n")
        for (x, y, ww, hh) in lit:
            if rng.random() < 0.75:
                R(s, (255, 214, 120), x, y, ww, hh)
                R(s, (255, 240, 190), x + 1, y + 1, max(1, ww // 3), 1)
    _cache[key] = s
    return s


# -------------------------------------------------------------- latar
SKY = {
    0: ((150, 205, 255), (240, 246, 255)),
    1: ((90, 168, 248), (205, 232, 255)),
    2: ((236, 128, 86), (255, 210, 150)),
    3: ((12, 14, 42), (46, 40, 90)),
}


def gradient(low, top, bot, y0=0, y1=H):
    for y in range(y0, y1):
        k = (y - y0) / max(1, (y1 - y0))
        pygame.draw.line(low, tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)), (0, y), (W, y))


def tint(c, slot):
    if slot == 3:
        return (int(c[0] * 0.32), int(c[1] * 0.32), int(c[2] * 0.5))
    if slot == 2:
        return (min(255, int(c[0] * 1.05 + 10)), int(c[1] * 0.85), int(c[2] * 0.8))
    return c


def _layer(low, offset, seed, base, minh, maxh, col, slot, windows=False, wmin=16, wmax=34):
    rng = random.Random(seed)
    blocks = []
    x = 0
    while x < 1200:
        bw = rng.randint(wmin, wmax)
        blocks.append((x, bw, rng.randint(minh, maxh), rng.random()))
        x += bw + rng.randint(0, 5)
    span = x
    off = int(offset) % span
    c = tint(col, slot)
    for bx, bw, bh, r in blocks:
        for rep in (0, span):
            xx = bx - off + rep
            if xx > W or xx + bw < 0:
                continue
            R(low, c, xx, base - bh, bw, bh)
            R(low, sh(c, 12), xx, base - bh, bw, 1)
            if windows:
                lit = slot == 3
                for wy in range(base - bh + 4, base - 4, 6):
                    for wx in range(xx + 3, xx + bw - 3, 5):
                        if lit and (wx * 7 + wy * 3 + int(r * 100)) % 5 == 0:
                            low.set_at((wx, wy), (255, 220, 130))
                            low.set_at((wx + 1, wy), (255, 220, 130))
                        elif not lit:
                            low.set_at((wx, wy), sh(c, 25))


def _mountains(low, offset, col, slot, seed, base, peak):
    rng = random.Random(seed)
    c = tint(col, slot)
    xs = []
    x = -80
    while x < 900:
        xs.append((x, rng.randint(peak - 20, peak), rng.randint(70, 130)))
        x += rng.randint(60, 120)
    off = int(offset) % 900
    for mx, top, half in xs:
        for rep in (0, 900):
            cx = mx - off + rep
            if cx - half > W or cx + half < 0:
                continue
            pygame.draw.polygon(low, c, [(cx - half, base), (cx - 8, top), (cx + 8, top), (cx + half, base)])
            pygame.draw.polygon(low, sh(c, 18), [(cx - 8, top), (cx + 8, top), (cx + 4, top + 8), (cx - 6, top + 10)])


def _palms(low, offset, slot, seed):
    rng = random.Random(seed)
    off = int(offset) % 700
    for i in range(9):
        px = i * 80 + rng.randint(0, 30)
        for rep in (0, 700):
            x = px - off + rep
            if -30 < x < W + 30:
                trunk = tint((120, 90, 60), slot)
                leaf = tint((60, 140, 70), slot)
                for k in range(30):
                    low.set_at((int(x + math.sin(k / 9) * 3), GROUND - k), trunk)
                    low.set_at((int(x + 1 + math.sin(k / 9) * 3), GROUND - k), trunk)
                tx, ty = int(x + math.sin(30 / 9) * 3), GROUND - 30
                for ang in (-2.6, -2.0, -1.2, -0.6, 0.0, 0.5):
                    ex = tx + int(math.cos(ang) * 14)
                    ey = ty + int(math.sin(ang) * 6) + 4
                    pygame.draw.line(low, leaf, (tx, ty), (ex, ey), 2)


def _cranes(low, offset, slot):
    c = tint((150, 120, 70), slot)
    off = int(offset) % 600
    for i in range(4):
        for rep in (0, 600):
            x = i * 150 + 40 - off + rep
            if -60 < x < W + 60:
                R(low, c, x, 60, 3, 70)
                R(low, c, x - 30, 60, 50, 3)
                R(low, c, x - 25, 63, 1, 18)


def draw_background(low, theme, slot, cam, t):
    top, bot = SKY[slot]
    if theme == "jakarta" and slot < 3:
        bot = sh(bot, -12)
    gradient(low, top, bot, 0, GROUND)
    if slot == 3:
        for i in range(50):
            low.set_at(((i * 71 + 13) % W, (i * 29) % 100), (230, 230, 255) if i % 3 else (160, 160, 200))
        pygame.draw.circle(low, (240, 240, 210), (270, 26), 9)
        pygame.draw.circle(low, SKY[3][0], (266, 23), 7)
    else:
        sx = [50, 160, 270][slot]
        pygame.draw.circle(low, (255, 240, 170), (sx, 28 + slot * 6), 13)
        pygame.draw.circle(low, (255, 250, 220), (sx, 28 + slot * 6), 9)
        for i in range(3):
            cx = (i * 130 - int(t * 0.05 + cam * 0.05)) % (W + 80) - 40
            for dx, dy, r in ((0, 0, 8), (9, -3, 9), (18, 0, 7)):
                pygame.draw.circle(low, (250, 250, 255) if slot < 2 else (255, 220, 200), (cx + dx, 40 + i * 12 + dy), r)
    if theme == "desa":
        _mountains(low, cam * 0.08, (110, 140, 160), slot, 1, GROUND - 20, 40)
        _mountains(low, cam * 0.18, (80, 140, 100), slot, 2, GROUND - 10, 75)
        R(low, tint((100, 165, 80), slot), 0, GROUND - 20, W, 20)
        _palms(low, cam * 0.4, slot, 5)
    elif theme == "bandung":
        _mountains(low, cam * 0.06, (100, 130, 170), slot, 7, GROUND - 30, 30)
        _layer(low, cam * 0.25, 11, GROUND, 20, 60, (130, 150, 175), slot, True)
        _layer(low, cam * 0.45, 12, GROUND, 10, 40, (110, 130, 155), slot)
    elif theme == "jakarta":
        _layer(low, cam * 0.12, 21, GROUND, 60, 120, (130, 140, 165), slot, True, 18, 30)
        mx = int(160 - cam * 0.12) % 700 - 40
        mc = tint((210, 210, 200), slot)
        R(low, mc, mx, 30, 6, 90)
        pygame.draw.polygon(low, mc, [(mx - 12, 120), (mx + 18, 120), (mx + 9, 108), (mx - 3, 108)])
        pygame.draw.circle(low, tint((240, 200, 60), slot), (mx + 3, 28), 4)
        _layer(low, cam * 0.3, 22, GROUND, 30, 80, (105, 115, 140), slot, True, 20, 36)
    elif theme == "surabaya":
        R(low, tint((70, 130, 180), slot), 0, GROUND - 34, W, 34)
        for k in range(0, W, 9):
            low.set_at(((k + t // 6) % W, GROUND - 26 + (k * 7) % 20), tint((160, 200, 230), slot))
        for i in range(3):
            x = (i * 140 - int(cam * 0.1)) % (W + 120) - 60
            c = tint((200, 200, 205), slot)
            R(low, c, x, GROUND - 44, 40, 8)
            R(low, tint((180, 60, 60), slot), x + 4, GROUND - 36, 32, 4)
        _cranes(low, cam * 0.25, slot)


def draw_ground(low, theme, cam, slot):
    if theme == "desa":
        R(low, tint((95, 160, 75), slot), 0, GROUND, W, 8)
        for x in range(-(cam % 6), W, 6):
            low.set_at((x, GROUND + 1), tint((70, 130, 60), slot))
        R(low, tint((170, 130, 90), slot), 0, GROUND + 8, W, H - GROUND - 8)
        for x in range(-(cam % 23), W, 23):
            R(low, tint((150, 112, 78), slot), x, GROUND + 18, 8, 1)
            R(low, tint((150, 112, 78), slot), x + 11, GROUND + 30, 6, 1)
        return
    side = (170, 168, 160) if theme != "surabaya" else (180, 170, 150)
    R(low, tint(side, slot), 0, GROUND, W, 12)
    for x in range(-(cam % 14), W, 14):
        R(low, tint(sh(side, -25), slot), x, GROUND, 1, 12)
    R(low, tint(sh(side, -25), slot), 0, GROUND + 6, W, 1)
    R(low, tint((110, 110, 110), slot), 0, GROUND + 12, W, 2)
    R(low, tint((62, 62, 68), slot), 0, GROUND + 14, W, H - GROUND - 14)
    for x in range(-(cam % 40), W, 40):
        R(low, tint((235, 225, 130), slot), x, 166, 20, 2)
