"""Bikin ikon Manjing (assets/icon.png + assets/icon.ico) dengan gaya logo grafiti di judul.

Jalankan: .venv\\Scripts\\python.exe tools\\make_icon.py
"""
import io
import os
import struct

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
N = 256


def dilate(mask, r, color):
    w, h = mask.get_size()
    out = pygame.Surface((w + r * 2, h + r * 2), pygame.SRCALPHA)
    m = mask.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                out.blit(m, (r + dx, r + dy))
    return out


def rounded_mask(size, rad):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(s, (255, 255, 255, 255), (0, 0, size, size), border_radius=rad)
    return s


def make():
    pygame.init()
    ico = pygame.Surface((N, N), pygame.SRCALPHA)
    # latar: tembok bata malam, sudut membulat
    bg = pygame.Surface((N, N), pygame.SRCALPHA)
    bg.fill((70, 36, 40))
    for row, y in enumerate(range(0, N, 22)):
        off = 0 if row % 2 else 22
        pygame.draw.line(bg, (50, 24, 30), (0, y), (N, y), 3)
        for x in range(-off, N, 44):
            pygame.draw.line(bg, (50, 24, 30), (x, y), (x, y + 22), 3)
            pygame.draw.rect(bg, (84, 46, 48), (x + 5, y + 5, 30, 6))
    # sorot lampu dari atas
    glow = pygame.Surface((N, N), pygame.SRCALPHA)
    for i in range(10):
        pygame.draw.circle(glow, (255, 200, 120, 8), (N // 2, 40), 60 + i * 16)
    bg.blit(glow, (0, 0))
    bg.blit(rounded_mask(N, 52), (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    ico.blit(bg, (0, 0))

    # huruf M grafiti
    font = pygame.font.Font(None, 300)
    raw = font.render("M", True, (255, 255, 255))
    g = pygame.mask.from_surface(raw, 110).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    g = pygame.transform.rotate(g, -6)
    gm = pygame.mask.from_surface(g, 128)
    rect = gm.get_bounding_rects()[0]
    g = g.subsurface(rect).copy()
    gm = pygame.mask.from_surface(g, 128)
    w, h = g.get_size()
    fill = pygame.Surface((w, h), pygame.SRCALPHA)
    top, bot = (255, 222, 70), (240, 70, 110)
    for y in range(h):
        k = y / max(1, h - 1)
        c = tuple(int(top[j] + (bot[j] - top[j]) * k) for j in range(3))
        pygame.draw.line(fill, c, (0, y), (w, y))
    for y in range(int(h * 0.18), int(h * 0.27)):
        pygame.draw.line(fill, (255, 255, 255, 80), (0, y), (w, y))
    fill.blit(g, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    layer = pygame.Surface((w + 40, h + 40), pygame.SRCALPHA)
    layer.blit(dilate(gm, 14, (0, 0, 0, 120)), (6 + 6, 6 + 10))
    layer.blit(dilate(gm, 14, (25, 14, 30, 255)), (6, 6))
    layer.blit(dilate(gm, 7, (255, 255, 255, 255)), (13, 13))
    layer.blit(fill, (20, 20))
    lw, lh = layer.get_size()
    x0, y0 = (N - lw) // 2 + 4, (N - lh) // 2 - 6
    ico.blit(layer, (x0, y0))
    # tetesan cat
    for dx, ln in ((0.13, 22), (0.84, 14)):
        bx = x0 + 20 + int(w * dx)
        by = y0 + 20 + h - 14
        pygame.draw.line(ico, (25, 14, 30), (bx, by + 8), (bx, by + 12 + ln), 13)
        pygame.draw.circle(ico, (25, 14, 30), (bx, by + 12 + ln), 10)
        pygame.draw.line(ico, bot, (bx, by), (bx, by + 12 + ln), 7)
        pygame.draw.circle(ico, bot, (bx, by + 12 + ln), 6)
    # kilau
    for sx, sy in ((x0 + 46, y0 + 40), (x0 + w - 10, y0 + 52)):
        pygame.draw.line(ico, (255, 255, 255), (sx - 9, sy), (sx + 9, sy), 3)
        pygame.draw.line(ico, (255, 255, 255), (sx, sy - 9), (sx, sy + 9), 3)
    ico.blit(rounded_mask(N, 52), (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return ico


def save_ico(surf, path, sizes=(256, 128, 64, 48, 32, 24, 16)):
    blobs = []
    for s in sizes:
        im = surf if s == N else pygame.transform.smoothscale(surf, (s, s))
        buf = io.BytesIO()
        pygame.image.save(im, buf, "x.png")
        blobs.append((s, buf.getvalue()))
    head = struct.pack("<HHH", 0, 1, len(blobs))
    off = 6 + 16 * len(blobs)
    dirs, data = b"", b""
    for s, b in blobs:
        dirs += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(b), off + len(data))
        data += b
    with open(path, "wb") as f:
        f.write(head + dirs + data)


if __name__ == "__main__":
    surf = make()
    os.makedirs(OUT, exist_ok=True)
    pygame.image.save(surf, os.path.join(OUT, "icon.png"))
    save_ico(surf, os.path.join(OUT, "icon.ico"))
    print("ikon dibuat di", os.path.abspath(OUT))
