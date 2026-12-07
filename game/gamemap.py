"""Peta ala GTA: radar bundar di pojok, peta besar (tombol P), panah GPS & titik tujuan."""
import math
import pygame

from engine import SW, SH, S, W, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, BLUE, text, panel, hp_teks
import world
import story

ICON = {  # tipe: (huruf, warna)
    "rumah": ("R", (230, 160, 80)), "kos": ("K", (90, 150, 240)), "masjid": ("M", (70, 190, 120)),
    "warung": ("W", (240, 140, 50)), "ojol": ("O", (40, 180, 90)), "kursus": ("C", (120, 170, 240)),
    "karir": ("$", (180, 110, 240)), "gang": ("!", (230, 60, 60)), "terminal": ("T", (60, 200, 220)),
    "stasiun": ("T", (60, 200, 220)), "balai": ("B", (220, 200, 120)), "sawah": ("S", (150, 200, 80)),
    "taman": ("A", (90, 200, 110)), "kantorpos": ("P", (250, 150, 60)), "mall": ("M", (240, 100, 160)),
    "pelabuhan": ("L", (80, 140, 220)), "ronda": ("i", (200, 200, 200)),
    "kapal": ("F", (60, 200, 220)), "nelayan": ("N", (80, 140, 220)),
    "teman": ("&", (250, 130, 170)), "kantor": ("J", (90, 200, 255)), "bengkel": ("G", (160, 166, 180)), "klinik": ("+", (240, 80, 80)),
    "tambang": ("X", (110, 100, 96)), "sawit": ("V", (70, 170, 70)),
    "pasar": ("U", (240, 170, 40)), "kedai": ("L", (236, 120, 160)), "kavling": ("H", (176, 134, 92)),
}
LEGEND = [("K", "Tidur"), ("W", "Warung"), ("O", "Ojol"), ("C", "Kursus/CV"), ("$", "Pusat Karir"),
          ("T", "Terminal/Stasiun"), ("F", "Pelabuhan kapal"), ("M", "Masjid/Mal"), ("!", "Gang preman"), ("i", "Info/tips")]

_font = {}


def font(n):
    if n not in _font:
        import engine as _e; _font[n] = _e.font(n)
    return _font[n]


def icon(surf, x, y, btype, r=11, glow=False):
    ch, col = ICON.get(btype, ("?", (200, 200, 200)))
    if glow:
        pygame.draw.circle(surf, (255, 230, 90), (int(x), int(y)), r + 4)
    pygame.draw.circle(surf, BLACK, (int(x), int(y)), r + 2)
    pygame.draw.circle(surf, col, (int(x), int(y)), r)
    img = font(int(r * 2)).render(ch, True, (20, 20, 30))
    surf.blit(img, img.get_rect(center=(int(x), int(y) + 1)))


def star(surf, x, y, r, col=(255, 220, 60)):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    pygame.draw.polygon(surf, BLACK, [(px + 1, py + 1) for px, py in pts])
    pygame.draw.polygon(surf, col, pts)


def arrow(surf, x, y, ang, r, col):
    pts = [(x + math.cos(ang) * r, y + math.sin(ang) * r),
           (x + math.cos(ang + 2.5) * r * 0.75, y + math.sin(ang + 2.5) * r * 0.75),
           (x + math.cos(ang - 2.5) * r * 0.75, y + math.sin(ang - 2.5) * r * 0.75)]
    pygame.draw.polygon(surf, BLACK, [(px, py + 2) for px, py in pts])
    pygame.draw.polygon(surf, col, pts)
    pygame.draw.polygon(surf, BLACK, pts, 2)


def current_target(scene):
    """Titik tujuan: tanda pilihan pemain (GPS) diutamakan, kalau tidak, tujuan misi."""
    st = scene.st
    wp = st.get("waypoint")
    if wp and wp[0] == st["city"]:
        b = next((b for b in scene.city["buildings"] if b["id"] == wp[1]), None)
        if b:
            return b, "Tanda GPS: " + b["name"]
    t = story.target(st)
    if t and t[0] != st["city"] and t[1]:              # tujuan di kota jauh: tunjuk stasiun/terminal dulu
        stn = story.far_station(st["city"], t[0])
        t = (st["city"], stn, f"Naik kereta ke {world.CITIES[t[0]]['name']}: {t[2]}") if stn else None
    if t and t[0] == st["city"] and t[1]:
        b = next((b for b in scene.city["buildings"] if b["id"] == t[1]), None)
        if b:
            return b, t[2]
    return None, None


# ------------------------------------------------------------------ radar
RAD = 118          # jari-jari radar (px layar)
RANGE = 420        # lebar dunia yang terlihat di radar (px dunia, kiri+kanan)
_mask = None


def draw_radar(scr, scene):
    from sentuh import AKTIF
    if AKTIF:                     # HP: tanpa peta kecil (layar sempit); peta lengkap lewat tombol Peta
        return
    global _mask
    cxs, cys = SW - RAD - 22, SH - RAD - 22
    d = RAD * 2
    surf = pygame.Surface((d, d), pygame.SRCALPHA)
    night = scene.st["slot"] == 3
    surf.fill((40, 58, 46, 255) if scene.city["theme"] == "desa" else (52, 56, 66, 255))
    k = RAD / RANGE
    px = scene.px
    road_y = RAD + 18
    # blok-blok kota di sekitar (samar), ikut bergeser
    base = (66, 86, 66) if scene.city["theme"] == "desa" else (70, 76, 90)
    off = int(px * k * 0.9) % 46
    for row, y0 in enumerate((road_y - 118, road_y - 76 + 0, road_y + 34, road_y + 76)):
        if y0 == road_y - 76:
            continue
        for x in range(-off - 46, d + 46, 46):
            pygame.draw.rect(surf, base, (x + (row % 2) * 20, y0, 38, 30), border_radius=3)
    pygame.draw.rect(surf, tuple(v - 12 for v in base), (0, road_y - 86, d, 6))
    # bangunan (blok di atas jalan)
    for b in scene.city["buildings"]:
        x0 = RAD + (b["x"] - px) * k
        w = b["w"] * k
        if x0 > d or x0 + w < 0:
            continue
        col = ICON.get(b["type"], ("?", (150, 150, 150)))[1]
        dark = tuple(int(v * 0.55) for v in col)
        pygame.draw.rect(surf, dark, (x0, road_y - 58, max(4, w), 46), border_radius=3)
        pygame.draw.rect(surf, col, (x0, road_y - 58, max(4, w), 46), 2, border_radius=3)
    # jalan & trotoar
    pygame.draw.rect(surf, (150, 150, 150) if scene.city["theme"] != "desa" else (170, 130, 90),
                     (0, road_y - 12, d, 10))
    pygame.draw.rect(surf, (30, 30, 34), (0, road_y - 2, d, 26))
    for x in range(-int(px * k) % 24, d, 24):
        pygame.draw.rect(surf, (220, 210, 120), (x, road_y + 10, 12, 2))
    for b in scene.city["buildings"]:
        x = RAD + (b["x"] + b["w"] / 2 - px) * k
        if -12 < x < d + 12:
            icon(surf, x, road_y - 35, b["type"], 9)
    # preman malam hari
    if night:
        for b in scene.city["buildings"]:
            if b["type"] == "gang":
                x = RAD + (b["x"] + b["w"] / 2 - px) * k
                pygame.draw.circle(surf, (255, 60, 60), (int(x), road_y - 6), 5)
    # tujuan
    tb, label = current_target(scene)
    if tb:
        tx = RAD + (tb["x"] + tb["w"] / 2 - px) * k
        if 8 < tx < d - 8:
            star(surf, tx, road_y - 66, 11 + (scene.t // 15) % 2)
    # pemain di tengah
    arrow(surf, RAD, road_y - 6, 0 if scene.face > 0 else math.pi, 13, (90, 200, 255))
    # potong bundar
    if _mask is None:
        _mask = pygame.Surface((d, d), pygame.SRCALPHA)
        pygame.draw.circle(_mask, (255, 255, 255, 255), (RAD, RAD), RAD)
    surf.blit(_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    scr.blit(surf, (cxs - RAD, cys - RAD))
    pygame.draw.circle(scr, BLACK, (cxs, cys), RAD + 5, 5)
    pygame.draw.circle(scr, (240, 230, 200), (cxs, cys), RAD + 2, 3)
    # tujuan di luar radar: panah di pinggir lingkaran
    if tb:
        dx = tb["x"] + tb["w"] / 2 - px
        if abs(dx) * k > RAD - 10:
            ang = 0 if dx > 0 else math.pi
            arrow(scr, cxs + math.cos(ang) * (RAD - 4), cys + 26 - 60, ang, 14, (255, 220, 60))
            star(scr, cxs + math.cos(ang) * (RAD - 22), cys - 34, 8)
    lbl = font(24).render(hp_teks(scene.city["name"] + "   [P] Peta"), True, WHITE)
    bg = pygame.Surface((lbl.get_width() + 14, lbl.get_height() + 6), pygame.SRCALPHA)
    bg.fill((0, 0, 0, 170))
    scr.blit(bg, (cxs - bg.get_width() // 2, cys + RAD + 2 - bg.get_height()))
    scr.blit(lbl, (cxs - lbl.get_width() // 2, cys + RAD + 5 - bg.get_height()))


def draw_gps(scr, scene):
    """Panah di pinggir layar kalau tujuan tidak terlihat."""
    tb, label = current_target(scene)
    if not tb:
        return
    cam = scene.cam()
    tx = tb["x"] + tb["w"] / 2
    dist = int(abs(tx - scene.px) / 4)
    sx = (tx - cam) * S
    if 0 < sx < SW:
        bob = int(math.sin(scene.t / 10) * 6)
        star(scr, sx, 150 + bob, 18 + (scene.t // 20) % 2 * 2)
        t = font(26).render(label, True, YELLOW)
        scr.blit(t, t.get_rect(center=(sx, 180 + bob)))
        return
    right = sx >= SW
    x = SW - 40 if right else 40
    y = SH // 2 - 40
    arrow(scr, x, y, 0 if right else math.pi, 26 + (scene.t // 15) % 2 * 3, (255, 220, 60))
    t = font(26).render(f"{label}  {dist} m", True, YELLOW)
    r = t.get_rect(midright=(x - 34, y)) if right else t.get_rect(midleft=(x + 34, y))
    bg = pygame.Surface((r.w + 12, r.h + 6), pygame.SRCALPHA)
    bg.fill((0, 0, 0, 170))
    scr.blit(bg, (r.x - 6, r.y - 3))
    scr.blit(t, r)


# ------------------------------------------------------------------ peta besar
class BigMap:
    def __init__(self, scene):
        self.scene = scene
        bs = scene.city["buildings"]
        near = min(range(len(bs)), key=lambda i: abs(bs[i]["x"] + bs[i]["w"] / 2 - scene.px))
        wp = scene.st.get("waypoint")
        if wp:
            near = next((i for i, b in enumerate(bs) if b["id"] == wp[1]), near)
        self.i = near

    def update(self, inp, sfx):
        """True kalau peta ditutup."""
        bs = self.scene.city["buildings"]
        st = self.scene.st
        if inp.p(pygame.K_a, pygame.K_LEFT):
            self.i = (self.i - 1) % len(bs)
            sfx.play("move")
        elif inp.p(pygame.K_d, pygame.K_RIGHT):
            self.i = (self.i + 1) % len(bs)
            sfx.play("move")
        elif inp.p(pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
            b = bs[self.i]
            wp = st.get("waypoint")
            if wp and wp[1] == b["id"]:
                st["waypoint"] = None
            else:
                st["waypoint"] = [st["city"], b["id"]]
            sfx.play("select")
        elif inp.p(pygame.K_BACKSPACE, pygame.K_g, pygame.K_DELETE):
            st["waypoint"] = None
        elif inp.p(pygame.K_p, pygame.K_ESCAPE, pygame.K_TAB):
            return True
        return False

    def draw(self, scr):
        sc = self.scene
        st = sc.st
        r = pygame.Rect(40, 30, SW - 80, SH - 60)
        panel(scr, r, color=(22, 30, 40), alpha=246)
        text(scr, f"PETA  -  {sc.city['name'].upper()}", r.x + 30, r.y + 18, 44, YELLOW)
        text(scr, "Kiri/Kanan pilih tempat   Enter pasang/hapus tanda GPS   P/Esc tutup", r.x + 30, r.bottom - 36,
             24, GREY)
        # pulau jawa kecil
        jx, jy, js = r.right - 330, r.y + 14, 1.0
        from travel import JAVA
        pts = [(jx + x * js, jy + (y - 60) * js) for x, y in JAVA]
        pygame.draw.polygon(scr, (60, 130, 80), pts)
        pygame.draw.polygon(scr, (220, 200, 150), pts, 2)
        for cid, (x, y) in world.MAP_POS.items():
            p = (jx + x * js, jy + (y - 60) * js)
            here = cid == st["city"]
            pygame.draw.circle(scr, (90, 200, 255) if here else WHITE, (int(p[0]), int(p[1])), 6 if here else 4)
            t = font(20).render(world.CITIES[cid]["name"], True, WHITE)
            scr.blit(t, (p[0] - t.get_width() // 2, p[1] + 6))
        # jalan kota
        bs = sc.city["buildings"]
        mx, mw = r.x + 40, r.w - 80
        road_y = r.y + 330
        k = mw / sc.city["w"]
        pygame.draw.rect(scr, (150, 150, 150), (mx - 10, road_y - 14, mw + 20, 12))
        pygame.draw.rect(scr, (34, 34, 40), (mx - 10, road_y - 2, mw + 20, 30))
        for x in range(mx, mx + mw, 30):
            pygame.draw.rect(scr, (220, 210, 120), (x, road_y + 12, 14, 3))
        tb, label = current_target(sc)
        wp = st.get("waypoint")
        for i, b in enumerate(bs):
            x0 = mx + b["x"] * k
            w = max(8, b["w"] * k - 3)
            col = ICON.get(b["type"], ("?", (150, 150, 150)))[1]
            h = 40 + (b["w"] // 10) % 3 * 16
            sel = i == self.i
            pygame.draw.rect(scr, tuple(int(v * 0.5) for v in col), (x0, road_y - 14 - h, w, h), border_radius=4)
            pygame.draw.rect(scr, (255, 255, 255) if sel else col, (x0, road_y - 14 - h, w, h), 3 if sel else 2,
                             border_radius=4)
            cx = x0 + w / 2
            icon(scr, cx, road_y - 14 - h / 2, b["type"], 12, glow=sel)
            name = font(20).render(b["name"], True, WHITE if not sel else YELLOW)
            ny = road_y + 36 + (i % 3) * 22
            pygame.draw.line(scr, (90, 90, 100), (cx, road_y + 28), (cx, ny))
            scr.blit(name, (cx - name.get_width() // 2, ny))
            if tb is b:
                star(scr, cx, road_y - 30 - h, 14)
            if wp and wp[1] == b["id"]:
                pygame.draw.circle(scr, (255, 80, 200), (int(cx), int(road_y - 50 - h)), 8)
        arrow(scr, mx + sc.px * k, road_y + 6, 0 if sc.face > 0 else math.pi, 14, (90, 200, 255))
        # info tempat terpilih
        b = bs[self.i]
        y = r.y + 90
        text(scr, b["name"], r.x + 30, y, 36, WHITE)
        dist = int(abs(b["x"] + b["w"] / 2 - sc.px) / 4)
        text(scr, f"Jarak {dist} m", r.x + 30, y + 40, 26, CREAM)
        g = story.target(st)
        text(scr, "Tujuan misi: " + (g[2] if g else "-"), r.x + 30, y + 72, 26, YELLOW)
        star(scr, r.x + 18, y + 84, 9)
        if wp:
            wb = next((x for x in bs if x["id"] == wp[1]), None)
            text(scr, "Tanda GPS: " + (wb["name"] if wb else "-"), r.x + 30, y + 102, 26, (255, 120, 220))
        # legenda
        lx = r.x + 30
        ly = r.bottom - 80
        for ch, name in LEGEND:
            t_ = next((t for t, (c, _) in ICON.items() if c == ch), "ronda")
            icon(scr, lx + 10, ly + 10, t_, 10)
            t = font(22).render(name, True, CREAM)
            scr.blit(t, (lx + 26, ly + 2))
            lx += t.get_width() + 48
