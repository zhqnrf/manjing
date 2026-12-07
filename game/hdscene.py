"""Prototipe adegan HD 3/4 dari atas: warung tenda pecel lele malam hari."""
import math
import random
import pygame

import hdsprite as hs

SW2, SH2 = 640, 360
OUT = (26, 18, 24)


def R(s, c, x, y, w, h):
    pygame.draw.rect(s, c, (int(x), int(y), int(w), int(h)))


def sh(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


_glow = {}


def glow(radius, color, strength=1.0):
    key = (radius, color, strength)
    if key not in _glow:
        g = pygame.Surface((radius * 2, radius * 2))
        g.fill((0, 0, 0))
        for r in range(radius, 0, -1):
            k = (1 - r / radius) ** 1.6 * strength
            pygame.draw.circle(g, (min(255, int(color[0] * k)), min(255, int(color[1] * k)),
                                   min(255, int(color[2] * k))), (radius, radius), r)
        _glow[key] = g
    return _glow[key]


def soft_shadow(s, x, y, w, h, a=90):
    sd = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(sd, (0, 0, 0, a), (0, 0, w, h))
    s.blit(sd, (int(x - w / 2), int(y - h / 2)))


# ------------------------------------------------------------------ properti
def paving(s, rng):
    y = 150
    row = 0
    while y < SH2:
        h = int(6 + (y - 150) / 210 * 10)
        w = h * 2 + 6
        off = (w // 2) if row % 2 else 0
        for x in range(-off, SW2, w):
            base = rng.choice([(150, 112, 78), (142, 104, 72), (158, 120, 84), (136, 100, 70)])
            R(s, base, x + 1, y + 1, w - 2, h - 1)
            R(s, sh(base, 14), x + 1, y + 1, w - 2, 1)
            R(s, sh(base, -24), x + 1, y + h - 1, w - 2, 1)
            if rng.random() < 0.08:
                R(s, sh(base, -30), x + rng.randint(3, w - 5), y + rng.randint(1, h - 2), 3, 1)
        R(s, (92, 66, 46), 0, y, SW2, 1)
        y += h
        row += 1


def table(s, cx, y, w=150, d=26, cloth=((210, 60, 60), (240, 236, 226))):
    """Meja panjang dilihat miring: permukaan + sisi depan + kaki."""
    x0 = cx - w // 2
    soft_shadow(s, cx, y + 34, w + 30, 18, 110)
    for lx in (x0 + 6, x0 + w - 10):
        R(s, (70, 52, 40), lx, y + d, 4, 24)
        R(s, OUT, lx, y + d, 1, 24)
    # taplak kotak-kotak
    for j in range(d):
        for i in range(0, w, 6):
            c = cloth[((i // 6) + (j // 5)) % 2]
            R(s, sh(c, -8 if j > d * 0.6 else 6), x0 + i, y + j, min(6, w - i), 1)
    R(s, sh(cloth[0], -50), x0, y + d, w, 7)
    for i in range(0, w, 6):
        R(s, sh(cloth[(i // 6) % 2], -40), x0 + i, y + d, 6, 7)
    pygame.draw.rect(s, OUT, (x0, y, w, d + 7), 1)
    R(s, sh(cloth[1], 30), x0 + 2, y + 1, w - 4, 1)


def stool(s, x, y, col):
    soft_shadow(s, x, y + 16, 24, 8, 100)
    pts = [(x - 9, y), (x + 9, y), (x + 7, y + 16), (x - 7, y + 16)]
    pygame.draw.polygon(s, sh(col, -30), pts)
    pygame.draw.polygon(s, OUT, pts, 1)
    pygame.draw.ellipse(s, col, (x - 10, y - 4, 20, 8))
    pygame.draw.ellipse(s, sh(col, 40), (x - 7, y - 3, 10, 3))
    pygame.draw.ellipse(s, OUT, (x - 10, y - 4, 20, 8), 1)


def plate(s, x, y, food="lele"):
    pygame.draw.ellipse(s, (240, 240, 236), (x - 9, y - 4, 18, 8))
    pygame.draw.ellipse(s, OUT, (x - 9, y - 4, 18, 8), 1)
    if food == "lele":
        pygame.draw.ellipse(s, (150, 96, 50), (x - 6, y - 3, 11, 4))
        R(s, (110, 70, 36), x + 4, y - 2, 3, 2)
        R(s, (250, 250, 245), x - 6, y - 1, 3, 2)
        R(s, (80, 170, 80), x - 2, y - 4, 2, 1)
    else:
        R(s, (230, 160, 60), x - 4, y - 3, 8, 3)


def glass(s, x, y):
    R(s, (200, 230, 240), x, y - 9, 6, 9)
    R(s, (230, 140, 50), x + 1, y - 6, 4, 6)
    R(s, (255, 255, 255), x + 1, y - 8, 1, 2)
    pygame.draw.rect(s, OUT, (x, y - 9, 6, 9), 1)


def bubble(s, x, y, food, t):
    bob = int(math.sin(t / 15) * 2)
    r = pygame.Rect(x - 16, y - 14 + bob, 32, 22)
    pygame.draw.ellipse(s, OUT, r.inflate(2, 2))
    pygame.draw.ellipse(s, (250, 250, 246), r)
    pygame.draw.polygon(s, (250, 250, 246), [(x - 4, r.bottom - 2), (x + 3, r.bottom - 2), (x - 6, r.bottom + 6)])
    plate(s, x, y - 2 + bob, food)


def motor(s, x, y, col=(50, 90, 170)):
    soft_shadow(s, x + 30, y + 2, 76, 12, 120)
    c = hs.Canvas(80, 46)
    mats = {"tire": hs.ramp((40, 40, 44)), "rim": hs.ramp((170, 170, 176)), "body": hs.ramp(col),
            "seat": hs.ramp((40, 34, 36)), "metal": hs.ramp((120, 120, 126)), "lamp": hs.ramp((250, 240, 200))}
    c.ellipse(14, 34, 10, 10, "tire", 1)
    c.ellipse(64, 34, 10, 10, "tire", 1)
    c.ellipse(14, 34, 5, 5, "rim", 1.5, "rimb")
    c.ellipse(64, 34, 5, 5, "rim", 1.5, "rimf")
    c.capsule(18, 26, 56, 26, 6, "body", 2, "body")
    c.rbox(30, 16, 15, 4, "seat", 3, "seat")
    c.capsule(58, 26, 62, 8, 2.5, "metal", 2.5, "fork")
    c.capsule(56, 6, 70, 4, 2, "metal", 3, "bar")
    c.ellipse(70, 14, 5, 5, "body", 3.2, "headbody")
    c.ellipse(73, 14, 2.5, 3, "lamp", 3.4, "lamp")
    c.capsule(4, 26, 14, 24, 3, "body", 2.2, "rear")
    img = c.render(mats)
    s.blit(img, (x - 10, y - 44))


def cat(s, x, y, t):
    soft_shadow(s, x, y + 2, 26, 6, 90)
    c = hs.Canvas(30, 16)
    mats = {"fur": hs.ramp((230, 150, 70)), "ear": hs.ramp((230, 150, 70))}
    c.ellipse(13, 10, 11, 5.5, "fur", 1)
    c.ellipse(23, 8, 5, 4.5, "fur", 2, "head")
    c.poly([(20, 5), (21, 1), (23, 4)], "ear", 2.5, "e1")
    c.poly([(24, 4), (26, 1), (27, 5)], "ear", 2.5, "e2")
    c.capsule(3, 11, 0, 6 + int(math.sin(t / 20) * 2), 1.5, "fur", 0.5, "tail")
    img = c.render(mats)
    for k in range(2):
        img.set_at((22 + k * 3, 8), (40, 30, 30))
    s.blit(img, (x - 15, y - 14))


def tent_and_stall(s, t, font):
    # dinding belakang tenda (terpal)
    R(s, (60, 50, 70), 90, 40, 460, 110)
    for x in range(90, 550, 16):
        R(s, (52, 44, 62), x, 40, 2, 110)
    # spanduk
    ban = pygame.Rect(150, 52, 340, 34)
    R(s, (190, 40, 40), ban.x, ban.y, ban.w, ban.h)
    R(s, (230, 70, 60), ban.x, ban.y, ban.w, 3)
    R(s, (140, 26, 30), ban.x, ban.bottom - 3, ban.w, 3)
    pygame.draw.rect(s, OUT, ban, 1)
    txt = font.render("PECEL LELE  BU SITI", False, (255, 236, 160))
    s.blit(txt, txt.get_rect(center=ban.center))
    for k, (fx, fc) in enumerate(((172, (240, 200, 80)), (466, (240, 200, 80)))):
        pygame.draw.circle(s, fc, (fx, ban.centery), 9)
        pygame.draw.circle(s, OUT, (fx, ban.centery), 9, 1)
    # atap terpal berlekuk
    pts = [(70, 44)]
    for i in range(0, 13):
        x = 70 + i * 40
        pts.append((x + 20, 40))
        pts.append((x + 40, 44))
    roof = [(70, 0), (570, 0)] + list(reversed(pts))
    pygame.draw.polygon(s, (230, 150, 50), roof)
    for x in range(70, 570, 20):
        R(s, (200, 120, 36), x, 0, 3, 40)
    for i in range(13):
        x = 70 + i * 40
        pygame.draw.arc(s, (170, 96, 30), (x, 34, 40, 14), math.pi, 2 * math.pi, 2)
    pygame.draw.lines(s, OUT, False, pts, 1)
    # tiang
    for px in (80, 556):
        R(s, (110, 110, 118), px, 30, 6, 150)
        R(s, (160, 160, 168), px + 1, 30, 1, 150)
        R(s, OUT, px, 30, 1, 150)


def counter(s, t):
    x0, y0, w = 190, 120, 260
    soft_shadow(s, x0 + w // 2, y0 + 66, w + 40, 16, 120)
    # etalase kaca
    R(s, (40, 50, 60), x0, y0, w, 22)
    R(s, (150, 200, 220), x0 + 4, y0 + 3, w - 8, 16)
    for k in range(9):
        fx = x0 + 14 + k * 27
        food = [(150, 96, 50), (200, 140, 60), (230, 200, 120)][k % 3]
        pygame.draw.ellipse(s, food, (fx, y0 + 9, 18, 8))
        pygame.draw.ellipse(s, sh(food, -40), (fx, y0 + 9, 18, 8), 1)
    R(s, (230, 245, 250), x0 + 6, y0 + 4, 60, 1)
    pygame.draw.rect(s, OUT, (x0, y0, w, 22), 1)
    # meja depan gerobak (kayu)
    R(s, (150, 96, 56), x0 - 6, y0 + 22, w + 12, 8)
    R(s, (184, 126, 78), x0 - 6, y0 + 22, w + 12, 2)
    R(s, (120, 74, 44), x0 - 4, y0 + 30, w + 8, 34)
    for x in range(x0, x0 + w, 12):
        R(s, (104, 64, 38), x, y0 + 30, 1, 34)
    R(s, (90, 56, 34), x0 - 4, y0 + 30, w + 8, 3)
    pygame.draw.rect(s, OUT, (x0 - 6, y0 + 22, w + 12, 42), 1)
    # wajan & termos nasi
    pygame.draw.ellipse(s, (60, 60, 66), (x0 + 30, y0 + 14, 40, 12))
    pygame.draw.ellipse(s, (210, 170, 90), (x0 + 36, y0 + 16, 28, 6))
    R(s, (210, 70, 60), x0 + 200, y0 - 6, 22, 28)
    R(s, (240, 110, 90), x0 + 202, y0 - 6, 4, 28)
    pygame.draw.rect(s, OUT, (x0 + 200, y0 - 6, 22, 28), 1)
    # uap
    for k in range(3):
        yy = y0 + 6 - ((t + k * 20) % 60) * 0.5
        a = max(0, 120 - ((t + k * 20) % 60) * 2)
        stm = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(stm, (255, 255, 255, a), (5, 5), 4)
        s.blit(stm, (x0 + 44 + k * 6, yy))


def lights(s, t):
    """Kabel lampu gantung (melengkung) + bohlam."""
    bulbs = []
    for (xa, xb, ya, sag) in ((20, 620, 20, 40), (40, 600, 10, 24)):
        pts = []
        for i in range(41):
            k = i / 40
            x = xa + (xb - xa) * k
            y = ya + math.sin(k * math.pi) * sag
            pts.append((x, y))
        pygame.draw.lines(s, (30, 24, 30), False, pts, 1)
        for i in range(2, 40, 3):
            bulbs.append(pts[i])
    for i, (x, y) in enumerate(bulbs):
        on = 0.85 + 0.15 * math.sin(t / 9 + i)
        col = (255, int(214 * on), int(120 * on))
        R(s, (60, 50, 40), x - 1, y, 2, 2)
        pygame.draw.circle(s, col, (int(x), int(y) + 4), 3)
        pygame.draw.circle(s, (255, 250, 220), (int(x) - 1, int(y) + 3), 1)
    return bulbs


# ------------------------------------------------------------------ adegan
def warung_malam(t=0):
    rng = random.Random(5)
    s = pygame.Surface((SW2, SH2))
    import engine as _e; font = _e.font(26)
    # langit malam & pepohonan
    for y in range(150):
        k = y / 150
        pygame.draw.line(s, (int(14 + 20 * k), int(16 + 18 * k), int(40 + 30 * k)), (0, y), (SW2, y))
    for i in range(60):
        s.set_at((rng.randint(0, SW2), rng.randint(0, 60)), (200, 200, 230))
    for x in range(-20, SW2 + 40, 34):
        pygame.draw.circle(s, (18, 36, 34), (x, 110 + rng.randint(-10, 10)), rng.randint(22, 34))
    # ruko di belakang
    for bx in (0, 560):
        R(s, (56, 52, 66), bx, 70, 90, 80)
        for wy in (82, 112):
            for wx in range(bx + 10, bx + 80, 24):
                R(s, (255, 210, 120) if rng.random() < 0.6 else (40, 40, 56), wx, wy, 14, 14)
    paving(s, rng)
    tent_and_stall(s, t, font)
    # Ibu & koki di belakang etalase (badan atas terlihat)
    ibu = hs.ibu(t // 30 % 2)
    s.blit(ibu, (300 - 32, 168 - 102), (0, 0, 64, 56))
    cook = hs.perantau(t // 30 % 2, skin=(190, 132, 90), hair=(30, 26, 30), shirt=(230, 230, 228),
                       pants=(40, 40, 44), bag=False)
    s.blit(cook, (390 - 32, 168 - 102), (0, 0, 64, 56))
    counter(s, t)
    # meja & pembeli
    table(s, 180, 238)
    table(s, 462, 262, w=160)
    custs = [(140, 236, (90, 150, 210), "lele"), (210, 236, (220, 120, 60), "ayam"),
             (430, 260, (120, 180, 110), "lele"), (500, 260, (200, 200, 90), "ayam")]
    for i, (cx, cy, shirt, food) in enumerate(custs):
        stool(s, cx, cy + 30, [(220, 60, 60), (60, 120, 220), (240, 200, 60), (60, 170, 100)][i])
    # pembeli duduk (badan atas terlihat di belakang meja)
    for i, (cx, cy, shirt, food) in enumerate(custs):
        img = hs.perantau((t // 30 + i) % 2, skin=[(220, 166, 120), (190, 130, 90), (205, 150, 104),
                                                   (176, 120, 82)][i],
                          hair=[(40, 30, 30), (20, 20, 24), (70, 46, 30), (30, 24, 26)][i], shirt=shirt,
                          bag=False)
        if i % 2 == 0:
            img = pygame.transform.flip(img, True, False)
        s.blit(img, (cx - 32, cy - 44), (0, 0, 64, 50))
    table(s, 180, 238)
    table(s, 462, 262, w=160)
    plate(s, 150, 246)
    plate(s, 205, 248, "ayam")
    glass(s, 176, 250)
    plate(s, 440, 270)
    glass(s, 470, 274)
    # tokoh utama berdiri membawa pesanan
    hero = hs.perantau(t // 30 % 2)
    soft_shadow(s, 330, 330, 40, 10, 120)
    s.blit(hero, (330 - 32, 330 - 102))
    plate(s, 348, 296)
    motor(s, 540, 350)
    cat(s, 70, 330, t)
    # gerobak es teh kiri
    R(s, (60, 140, 200), 20, 200, 60, 40)
    R(s, (90, 170, 230), 20, 200, 60, 3)
    pygame.draw.rect(s, OUT, (20, 200, 60, 40), 1)
    for k in range(3):
        glass(s, 30 + k * 14, 198)
    pygame.draw.circle(s, (40, 40, 44), (30, 244), 7)
    pygame.draw.circle(s, (40, 40, 44), (70, 244), 7)
    txt = font.render("ES TEH", False, (255, 255, 255))
    s.blit(txt, (28, 214))

    # ---- pencahayaan malam ----
    # peta cahaya: gelap kebiruan + kolam cahaya hangat dari lampu, lalu dikalikan ke adegan
    lmap = pygame.Surface((SW2, SH2))
    lmap.fill((92, 92, 140))
    bulbs = lights(pygame.Surface((SW2, SH2)), t)
    for i, (x, y) in enumerate(bulbs):
        lmap.blit(glow(40, (150, 120, 70), 1.0), (x - 40, y - 34), special_flags=pygame.BLEND_ADD)
    lmap.blit(glow(260, (190, 150, 90), 1.0), (320 - 260, 210 - 260), special_flags=pygame.BLEND_ADD)
    lmap.blit(glow(120, (90, 70, 40), 1.0), (60 - 120, 220 - 120), special_flags=pygame.BLEND_ADD)
    s.blit(lmap, (0, 0), special_flags=pygame.BLEND_MULT)
    # sedikit pendar (bloom) di sekitar bohlam
    bloom = pygame.Surface((SW2, SH2))
    bloom.fill((0, 0, 0))
    for x, y in bulbs:
        bloom.blit(glow(14, (110, 80, 30), 1.0), (x - 14, y - 10), special_flags=pygame.BLEND_ADD)
    s.blit(bloom, (0, 0), special_flags=pygame.BLEND_ADD)
    lights(s, t)
    # gelembung pesanan (tidak terkena gelap)
    bubble(s, 210, 186, "ayam", t)
    bubble(s, 500, 210, "lele", t)
    return s
