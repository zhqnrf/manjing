"""Kartu 'zoom' barang pemberian di tengah layar (gelang manik, kaos bola, bekal, uang, dll.).

Dipicu tanda [item:<jenis>] di awal kalimat dialog (lihat portrait.tagged). show() lalu draw() tiap frame."""
import math
import random

import pygame

from engine import SW, SH, YELLOW, CREAM, text

NAMES = {
    "gelang": "Gelang Manik dari Dinda",
    "kaos": "Kaos Tim Bola SD",
    "bekal": "Bekal Nasi Bungkus dari Ibu",
    "uang": "Uang Patungan Rp 30.000",
    "surat": "Surat Pengantar Pak Kades",
    "kopi": "Kopi Senja Selamanya",
}

_cur = None        # [jenis, caption, t]
LIFE = 900         # tetap tampil selama kalimatnya belum dilewati (maks. 15 detik)
_cache = {}


def show(kind, caption=None):
    global _cur
    if kind not in NAMES:
        return
    _cur = [kind, caption or NAMES[kind], 0]


def clear():
    global _cur
    _cur = None


def fade():
    """Mulai memudar (dipanggil saat kalimat berikutnya muncul)."""
    if _cur and _cur[2] < LIFE - 20:
        _cur[2] = LIFE - 20


def active():
    return _cur is not None


OUT = (30, 22, 28)


def _gelang():
    s = pygame.Surface((300, 220), pygame.SRCALPHA)
    cx, cy = 150, 110
    pygame.draw.ellipse(s, (120, 90, 60), (cx - 104, cy - 66, 208, 132), 3)        # tali
    cols = [(230, 70, 70), (250, 170, 50), (250, 230, 80), (90, 190, 100), (70, 150, 230), (160, 100, 210),
            (240, 130, 180), (250, 250, 250)]
    n = 22
    for i in range(n):
        a = i / n * math.tau
        x, y = cx + math.cos(a) * 104, cy + math.sin(a) * 66
        r = 13 if i % 5 else 16
        c = cols[i % len(cols)]
        pygame.draw.circle(s, OUT, (int(x), int(y)), r + 2)
        pygame.draw.circle(s, c, (int(x), int(y)), r)
        pygame.draw.circle(s, tuple(min(255, v + 70) for v in c), (int(x - r / 3), int(y - r / 3)), max(2, r // 3))
    # manik huruf "D" (dari Dinda)
    pygame.draw.rect(s, OUT, (cx - 18, cy + 50, 36, 30), border_radius=8)
    pygame.draw.rect(s, (250, 246, 230), (cx - 16, cy + 52, 32, 26), border_radius=7)
    text(s, "D", cx, cy + 52, 28, (200, 60, 80), "center")
    return s


def _kaos():
    s = pygame.Surface((300, 240), pygame.SRCALPHA)
    body = [(70, 40), (120, 22), (180, 22), (230, 40), (280, 92), (240, 122), (220, 104), (220, 226), (80, 226),
            (80, 104), (60, 122), (20, 92)]
    pygame.draw.polygon(s, OUT, [(x, y + 3) for x, y in body])
    pygame.draw.polygon(s, (210, 40, 50), body)
    for x in range(100, 210, 28):                                   # garis putih
        pygame.draw.rect(s, (250, 250, 250), (x, 30, 10, 196))
    pygame.draw.polygon(s, (210, 40, 50), [(120, 22), (150, 52), (180, 22)])
    pygame.draw.polygon(s, OUT, [(120, 22), (150, 52), (180, 22)], 3)
    pygame.draw.polygon(s, OUT, body, 3)
    pygame.draw.rect(s, OUT, (112, 96, 76, 62), border_radius=10)
    pygame.draw.rect(s, (250, 250, 240), (115, 99, 70, 56), border_radius=9)
    text(s, "10", 150, 102, 52, (210, 40, 50), "center")
    text(s, "SD REJOSO", 150, 186, 24, (250, 250, 240), "center")
    return s


def _bekal():
    s = pygame.Surface((300, 220), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (0, 0, 0, 60), (40, 170, 220, 30))
    pts = [(60, 180), (240, 180), (200, 70), (100, 70)]
    pygame.draw.polygon(s, OUT, [(x, y + 3) for x, y in pts])
    pygame.draw.polygon(s, (60, 140, 60), pts)                     # daun pisang
    for k in range(5):
        pygame.draw.line(s, (40, 110, 44), (150, 70), (70 + k * 40, 180), 2)
    pygame.draw.polygon(s, (220, 190, 140), [(90, 120), (210, 120), (230, 180), (70, 180)])   # kertas nasi
    pygame.draw.line(s, (220, 60, 60), (64, 140), (236, 140), 6)   # karet
    pygame.draw.polygon(s, OUT, pts, 3)
    # telur balado di samping
    pygame.draw.ellipse(s, OUT, (220, 136, 64, 50))
    pygame.draw.ellipse(s, (250, 250, 240), (223, 139, 58, 44))
    pygame.draw.ellipse(s, (220, 60, 40), (232, 146, 40, 30))
    return s


def _uang():
    s = pygame.Surface((300, 220), pygame.SRCALPHA)
    for k, (col, lab, rot) in enumerate((((150, 110, 190), "20.000", -8), ((110, 170, 120), "10.000", 6))):
        b = pygame.Surface((210, 100), pygame.SRCALPHA)
        pygame.draw.rect(b, OUT, (0, 0, 210, 100), border_radius=8)
        pygame.draw.rect(b, col, (3, 3, 204, 94), border_radius=7)
        pygame.draw.rect(b, tuple(min(255, v + 50) for v in col), (12, 12, 186, 76), 2, border_radius=5)
        pygame.draw.circle(b, tuple(max(0, v - 40) for v in col), (60, 50), 26)
        text(b, lab, 140, 34, 30, (250, 250, 240), "center")
        b = pygame.transform.rotate(b, rot)
        s.blit(b, b.get_rect(center=(150, 96 + k * 26)))
    text(s, "lecek, terlipat", 150, 186, 22, CREAM, "center")
    return s


def _surat():
    s = pygame.Surface((300, 220), pygame.SRCALPHA)
    pygame.draw.rect(s, OUT, (60, 20, 180, 190), border_radius=6)
    pygame.draw.rect(s, (250, 246, 230), (63, 23, 174, 184), border_radius=5)
    for y in range(70, 180, 16):
        pygame.draw.line(s, (150, 150, 160), (80, y), (220, y), 2)
    text(s, "SURAT PENGANTAR", 150, 34, 22, (40, 40, 60), "center")
    pygame.draw.circle(s, (200, 40, 60), (196, 176), 18, 4)
    return s


def _kopi():
    s = pygame.Surface((300, 220), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (0, 0, 0, 50), (60, 180, 180, 24))
    pygame.draw.polygon(s, OUT, [(92, 40), (208, 40), (196, 196), (104, 196)])
    pygame.draw.polygon(s, (236, 240, 246), [(96, 44), (204, 44), (193, 192), (107, 192)])
    pygame.draw.polygon(s, (120, 70, 40), [(100, 100), (200, 100), (194, 190), (106, 190)])   # kopi
    pygame.draw.polygon(s, (236, 214, 180), [(99, 70), (201, 70), (200, 100), (100, 100)])   # susu
    pygame.draw.rect(s, (40, 120, 80), (110, 120, 80, 34), border_radius=8)                  # stiker
    text(s, "KOPI", 150, 124, 22, (255, 255, 255), "center")
    pygame.draw.rect(s, OUT, (84, 30, 132, 14), border_radius=6)                              # tutup
    pygame.draw.line(s, (220, 60, 60), (170, 34), (190, 4), 6)                               # sedotan
    return s


ART = {"kopi": _kopi, "gelang": _gelang, "kaos": _kaos, "bekal": _bekal, "uang": _uang, "surat": _surat}


def update():
    if _cur:
        _cur[2] += 1
        if _cur[2] > LIFE:
            clear()


def draw(scr):
    if not _cur:
        return
    kind, cap, t = _cur
    if kind not in _cache:
        _cache[kind] = ART[kind]()
    art = _cache[kind]
    a = min(1.0, t / 12) * min(1.0, (LIFE - t) / 20)
    pop = 1 + 0.25 * max(0.0, 1 - t / 14) * math.sin(t / 14 * math.pi)
    cx, cy = SW // 2, SH // 2 - 60
    # lingkaran cahaya berputar
    glow = pygame.Surface((420, 420), pygame.SRCALPHA)
    for i in range(12):
        ang = t / 60 + i * math.pi / 6
        p = [(210, 210), (210 + math.cos(ang - 0.12) * 210, 210 + math.sin(ang - 0.12) * 210),
             (210 + math.cos(ang + 0.12) * 210, 210 + math.sin(ang + 0.12) * 210)]
        pygame.draw.polygon(glow, (255, 230, 140, int(40 * a)), p)
    pygame.draw.circle(glow, (255, 240, 190, int(90 * a)), (210, 210), 150)
    scr.blit(glow, (cx - 210, cy - 210))
    img = pygame.transform.smoothscale(art, (int(art.get_width() * pop), int(art.get_height() * pop)))
    img.set_alpha(int(255 * a))
    scr.blit(img, img.get_rect(center=(cx, cy)))
    # kilau
    rnd = random.Random(t // 6)
    for _ in range(3):
        x, y = cx + rnd.randint(-150, 150), cy + rnd.randint(-110, 110)
        r = rnd.randint(4, 9)
        pygame.draw.line(scr, (255, 255, 230), (x - r, y), (x + r, y), 2)
        pygame.draw.line(scr, (255, 255, 230), (x, y - r), (x, y + r), 2)
    cap_s = pygame.Surface((SW, 60), pygame.SRCALPHA)
    text(cap_s, cap, SW // 2, 10, 36, YELLOW, "center")
    cap_s.set_alpha(int(255 * a))
    scr.blit(cap_s, (0, cy + 130))
