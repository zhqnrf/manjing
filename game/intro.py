"""Intro: tulisan MANJING disemprot pilox di tembok, gaya grafiti jalanan."""
import math
import random
import pygame

from engine import W, H, S, SW, SH, WHITE, GREY, CREAM, text
from scenes import Scene
import sprites as sp

NAME = "MANJING"
LW, LH = 640, 360          # logo digambar di 640x360 lalu dibesarkan 2x (pixel tebal)
_letters = None


def _dilate(mask_surf, r, color):
    w, h = mask_surf.get_size()
    out = pygame.Surface((w + r * 2, h + r * 2), pygame.SRCALPHA)
    m = pygame.mask.from_surface(mask_surf, 1).to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                out.blit(m, (r + dx, r + dy))
    return out


def _make_letters():
    import engine as _e; font = _e.font(118)
    rng = random.Random(7)
    tops = [(255, 214, 60), (255, 150, 40), (255, 90, 120), (190, 90, 255), (70, 200, 255),
            (90, 230, 140), (255, 120, 60)]
    letters = []
    for i, ch in enumerate(NAME):
        raw = font.render(ch, True, (255, 255, 255))
        g = pygame.mask.from_surface(raw, 110).to_surface(setcolor=(255, 255, 255, 255),
                                                          unsetcolor=(0, 0, 0, 0))
        g = pygame.transform.rotate(g, rng.uniform(-9, 9))
        g = pygame.mask.from_surface(g, 128).to_surface(setcolor=(255, 255, 255, 255),
                                                        unsetcolor=(0, 0, 0, 0))
        w, h = g.get_size()
        fill = pygame.Surface((w, h), pygame.SRCALPHA)
        top = tops[i % len(tops)]
        bot = (max(0, top[0] - 120), max(0, top[1] - 90), min(255, top[2] + 60))
        for y in range(h):
            k = y / max(1, h - 1)
            c = tuple(int(top[j] + (bot[j] - top[j]) * k) for j in range(3))
            pygame.draw.line(fill, c, (0, y), (w, y))
        # pantulan cahaya (garis terang miring di atas)
        for y in range(int(h * 0.22), int(h * 0.3)):
            pygame.draw.line(fill, (255, 255, 255, 70), (0, y), (w, y))
        fill.blit(g, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        outer = _dilate(g, 8, (25, 14, 30, 255))
        mid = _dilate(g, 4, (255, 255, 255, 255))
        shadow = _dilate(g, 8, (0, 0, 0, 110))
        layer = pygame.Surface((w + 30, h + 30), pygame.SRCALPHA)
        layer.blit(shadow, (7 + 6, 7 + 8))
        layer.blit(outer, (7, 7))
        layer.blit(mid, (11, 11))
        layer.blit(fill, (15, 15))
        # kilau kecil
        for _ in range(3):
            sx, sy = rng.randint(20, w), rng.randint(15, h // 2)
            if layer.get_at((sx, sy))[3]:
                pygame.draw.line(layer, (255, 255, 255), (sx - 3, sy), (sx + 3, sy))
                pygame.draw.line(layer, (255, 255, 255), (sx, sy - 3), (sx, sy + 3))
        drips = [(rng.randint(20, w), rng.randint(10, 34), top) for _ in range(rng.randint(1, 3))]
        letters.append((layer, drips))
    return letters


def letters():
    global _letters
    if _letters is None:
        _letters = _make_letters()
    return _letters


def logo_width(gap=-16):
    return sum(l.get_width() + gap for l, _ in letters()) - gap


def draw_logo(surf, cx, cy, t, reveal=None, gap=-16, wobble=True):
    """Gambar logo di surface ukuran LW x LH. reveal: daftar 0..1 per huruf (None = semua penuh)."""
    ls = letters()
    x = cx - logo_width(gap) // 2
    for i, (layer, drips) in enumerate(ls):
        r = 1.0 if reveal is None else reveal[i]
        w, h = layer.get_size()
        dy = int(math.sin(t / 14 + i * 0.9) * 4) if wobble else 0
        y = cy - h // 2 + dy
        if r > 0:
            shown = int(w * min(1.0, r))
            surf.blit(layer, (x, y), (0, 0, shown, h))
            if r >= 1:
                for dx, ln, col in drips:
                    grow = min(ln, (t * 0.4 + i * 7) % (ln + 60))
                    if grow > 2:
                        bx = x + dx
                        by = y + h - 30
                        for yy in range(int(grow)):
                            if layer.get_at((min(w - 1, dx), max(0, h - 32)))[3] == 0:
                                break
                            pygame.draw.line(surf, col, (bx, by + yy), (bx + 2, by + yy))
                        pygame.draw.circle(surf, col, (bx + 1, by + int(grow)), 3)
        x += w + gap
    return x


def brick_wall(low, t):
    low.fill((92, 52, 48))
    for row, y in enumerate(range(0, 150, 8)):
        off = 0 if row % 2 else 8
        pygame.draw.line(low, (70, 38, 36), (0, y), (W, y))
        for x in range(-off, W, 16):
            pygame.draw.line(low, (70, 38, 36), (x, y), (x, y + 8))
            if (x * 7 + y * 3) % 5 == 0:
                pygame.draw.rect(low, (104, 60, 54), (x + 2, y + 2, 10, 4))
    # bekas tag lama, pudar
    rng = random.Random(3)
    for _ in range(9):
        x, y = rng.randint(0, W), rng.randint(0, 120)
        c = rng.choice([(60, 90, 120), (120, 60, 90), (60, 110, 70), (130, 110, 50)])
        pts = [(x + rng.randint(-14, 14), y + rng.randint(-6, 6)) for _ in range(5)]
        pygame.draw.lines(low, c, False, pts, 2)
    # trotoar & jalan
    pygame.draw.rect(low, (130, 128, 122), (0, 150, W, 8))
    pygame.draw.rect(low, (52, 52, 58), (0, 158, W, 22))
    for x in range(-(t * 2 % 40), W, 40):
        pygame.draw.rect(low, (220, 210, 120), (x, 168, 18, 2))
    # lampu jalan
    pygame.draw.rect(low, (40, 40, 46), (26, 60, 3, 92))
    pygame.draw.rect(low, (40, 40, 46), (26, 60, 14, 3))
    pygame.draw.rect(low, (255, 230, 160), (36, 63, 5, 3))
    glow = pygame.Surface((70, 100), pygame.SRCALPHA)
    pygame.draw.polygon(glow, (255, 220, 140, 26), [(30, 0), (40, 0), (70, 100), (0, 100)])
    low.blit(glow, (4, 64))
    # gelap pinggir (vignette)
    v = pygame.Surface((W, H), pygame.SRCALPHA)
    for i in range(12):
        pygame.draw.rect(v, (0, 0, 0, 14), (i, i, W - i * 2, H - i * 2), 2)
    low.blit(v, (0, 0))


class SplashScene(Scene):
    PER = 16          # frame per huruf
    START = 24

    def __init__(self, game, next_scene=None):
        super().__init__(game)
        self.next_scene = next_scene
        self.logo = pygame.Surface((LW, LH), pygame.SRCALPHA)
        self.mist = []
        self.walkers = [(random.uniform(-40, W), random.choice([-1, 1]), sp.random_look(), random.uniform(0.3, 0.6))
                        for _ in range(4)]
        letters()
        import data
        self.warm = [(data.PLAYER_LOOK, p, f) for p, f in (("idle", 0), ("idle", 1), ("walk", 0), ("walk", 1),
                                                            ("walk", 2), ("walk", 3))]
        for lk in sp.look_pool():
            self.warm += [(lk, "walk", f) for f in range(4)] + [(lk, "idle", 0), (lk, "idle", 1)]
        self.done_t = self.START + self.PER * len(NAME) + 120

    def reveal(self):
        out = []
        for i in range(len(NAME)):
            k = (self.t - self.START - i * self.PER) / self.PER
            out.append(max(0.0, min(1.0, k)))
        return out

    def siapkan_bangunan(self, batas_ms=25):
        """Gambar bangunan pulau (lambat di HP) dibuat bertahap selama splash, maks ~25 ms per frame."""
        import time
        if getattr(self, "_bangunan", None) is None:
            import island
            import hdworld as hw
            isl = island.get_island()
            if not hasattr(isl, "hd"):
                isl.hd = hw.HDWorld(isl)
            lewat = ("kavling", "tambang", "sawit", "sawah", "taman", "pelabuhan", "kapal", "nelayan")
            self._hd = isl.hd
            self._bangunan = [b for b in isl.buildings + isl.fillers if b["type"] not in lewat]
        mulai = time.perf_counter()
        while self._bangunan and (time.perf_counter() - mulai) * 1000 < batas_ms:
            self._hd.building_img(self._bangunan.pop())

    def finish(self):
        from scenes import TitleScene
        self.game.change(self.next_scene or TitleScene(self.game))

    def update(self):
        super().update()
        import hdpeople
        import toon
        if not toon.available():
            for _ in range(3):
                if self.warm:
                    lk, p, f = self.warm.pop()
                    hdpeople.person(lk, p, f, 1)
        import cachegambar
        if cachegambar.AKTIF:                    # HP: selama splash, gambar semua bangunan lebih dulu
            self.siapkan_bangunan()
        if self.t > 10 and (self.inp.pressed or self.t >= self.done_t):
            self.finish()
            return
        rv = self.reveal()
        active = [i for i, r in enumerate(rv) if 0 < r < 1]
        if active and self.t % 3 == 0:
            self.sfx.play("spray")
        # kabut semprotan di ujung huruf yang sedang dicat
        if active:
            i = active[0]
            nx, ny = self.nozzle(i, rv[i])
            for _ in range(6):
                self.mist.append([nx + random.gauss(0, 10), ny + random.gauss(0, 14), random.gauss(0, 0.6),
                                  random.gauss(-0.2, 0.4), random.randint(14, 30), letters()[i][1][0][2]
                                  if letters()[i][1] else (255, 255, 255)])
        for m in self.mist:
            m[0] += m[2]
            m[1] += m[3]
            m[4] -= 1
        self.mist = [m for m in self.mist if m[4] > 0]
        nw = []
        for x, d, lk, spd in self.walkers:
            x += d * spd
            if x < -30:
                x = W + 30
            elif x > W + 30:
                x = -30
            nw.append((x, d, lk, spd))
        self.walkers = nw

    def nozzle(self, i, r):
        x = LW // 2 - logo_width() // 2
        for k, (layer, _) in enumerate(letters()):
            if k == i:
                return x + layer.get_width() * r, LH // 2 - 70 + math.sin(self.t / 3) * 30
            x += layer.get_width() - 16
        return LW // 2, LH // 2

    def draw(self, low):
        brick_wall(low, self.t)
        for x, d, lk, spd in self.walkers:
            sp.shadow(low, x, 157)
            sp.draw_person(low, lk, x, 156, "walk", int(self.t * spd / 6) % 4, d)

    def draw_ui(self, scr):
        logo = self.logo
        logo.fill((0, 0, 0, 0))
        rv = self.reveal()
        draw_logo(logo, LW // 2, LH // 2 - 50, self.t, rv)
        for x, y, vx, vy, life, c in self.mist:
            a = max(0, min(255, life * 8))
            pygame.draw.circle(logo, (*c, a), (int(x), int(y)), 2)
        active = [i for i, r in enumerate(rv) if 0 < r < 1]
        if active:
            nx, ny = self.nozzle(active[0], rv[active[0]])
            can = pygame.Rect(int(nx) + 10, int(ny) - 30, 16, 34)
            pygame.draw.rect(logo, (220, 220, 230), can, border_radius=3)
            pygame.draw.rect(logo, (40, 40, 50), can, 2, border_radius=3)
            pygame.draw.rect(logo, (240, 60, 80), (can.x + 2, can.y + 10, 12, 10))
            pygame.draw.rect(logo, (40, 40, 50), (can.x + 4, can.y - 6, 8, 6))
        scr.blit(pygame.transform.scale(logo, (SW, SH)), (0, 0))
        if self.t > 30:
            text(scr, "tekan tombol apa saja", SW // 2, SH - 40, 24, GREY, "center")
