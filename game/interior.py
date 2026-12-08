"""Tampilan di dalam bangunan (digambar 640x360 lalu dibesarkan 2x, gaya HD membulat).
Dipakai saat pemain masuk lewat pintu; menu/dialog bangunan tampil di atasnya."""
import math

import pygame

from engine import SW, SH
import hdpeople

VW, VH = 640, 360
FLOOR_Y = 214          # garis pertemuan dinding & lantai

# tuan rumah di dalam tiap jenis bangunan
HOST = {"rumah": "Ibu", "pasar": "Ibu", "kedai": "Laras", "balai": "Pak Kades", "karir": "HRD", "kursus": "Petugas",
        "kantorpos": "Petugas", "terminal": "Petugas", "stasiun": "Petugas", "ojol": "Bang Jali", "mall": "Sari", "bengkel": "Bang Udin", "teman": "Bayu", "kantor": "HRD", "klinik": "Dokter Rina"}

STYLE = {
    # jenis: (dinding, aksen dinding, lantai, garis lantai, perabot)
    "rumah": ((196, 160, 116), (172, 136, 96), (146, 102, 68), (122, 84, 54), ["jendela", "foto", "meja", "tirai", "lampu"]),
    "warung": ((236, 214, 170), (214, 186, 140), (150, 110, 76), (126, 90, 60), ["rak", "konter", "menu", "lampu", "toples"]),
    "kos": ((214, 222, 230), (190, 200, 212), (170, 130, 96), (146, 108, 78), ["kasur", "jendela", "lemari", "lampu"]),
    "kursus": ((226, 234, 240), (200, 214, 226), (180, 184, 192), (160, 164, 172), ["papan", "meja_pc", "mesin", "lampu"]),
    "karir": ((232, 236, 242), (206, 214, 226), (176, 180, 190), (156, 160, 170), ["poster", "meja_pc", "tanaman", "lampu"]),
    "kantorpos": ((240, 214, 120), (220, 188, 90), (176, 160, 140), (150, 136, 118), ["konter", "rak_paket", "poster", "lampu"]),
    "masjid": ((238, 236, 226), (214, 210, 196), (60, 120, 90), (48, 100, 74), ["mihrab", "jendela_lengkung", "lampu"]),
    "mall": ((246, 240, 250), (226, 214, 236), (220, 220, 226), (200, 200, 210), ["etalase", "tanaman", "lampu"]),
    "pasar": ((200, 170, 120), (176, 146, 100), (130, 120, 108), (110, 100, 90), ["lapak", "lampu"]),
    "kedai": ((250, 226, 200), (236, 200, 170), (170, 120, 80), (146, 100, 64), ["etalase_kue", "konter", "menu", "lampu"]),
    "balai": ((220, 230, 210), (196, 210, 184), (170, 140, 100), (146, 118, 82), ["bendera", "foto", "meja", "lampu"]),
    "terminal": ((210, 220, 232), (186, 198, 214), (170, 170, 176), (150, 150, 158), ["loket", "jadwal", "lampu"]),
    "ojol": ((60, 170, 100), (40, 140, 80), (120, 120, 126), (100, 100, 106), ["motor", "poster", "lampu"]),
    "ronda": ((170, 130, 90), (146, 108, 74), (130, 100, 70), (110, 84, 58), ["kentongan", "meja", "lampu"]),
}
STYLE["kantor"] = STYLE["karir"]
STYLE["teman"] = ((186, 150, 110), (164, 128, 92), (140, 98, 66), (118, 82, 54),
                  ["jendela", "poster", "meja", "lampu"])
STYLE["bengkel"] = ((170, 176, 186), (150, 156, 166), (110, 110, 116), (92, 92, 98),
                    ["motor", "rak_paket", "poster", "lampu"])
STYLE["klinik"] = ((236, 244, 246), (210, 226, 232), (200, 210, 214), (180, 190, 196),
                   ["kasur", "lemari", "poster", "tanaman", "lampu"])
STYLE["stasiun"] = STYLE["terminal"]
STYLE["kapal"] = STYLE["terminal"]

_view = None
_low = None


def _L(name, **kw):
    def draw(low, t, night):
        import latar
        getattr(latar, name)(low, t, **kw)
    return draw


def _Ln(name):
    def draw(low, t, night):
        import latar
        getattr(latar, name)(low, t, night=night)
    return draw


# jenis bangunan -> latar detail (320x180, dibesarkan 2x)
LATAR = {"rumah": _Ln("rumah"), "kos": _Ln("kos"), "kedai": _Ln("kedai"), "warung": _L("warung"),
         "kursus": _L("kursus_in"), "karir": _L("kantor"), "kantor": _L("kantor"), "kantorpos": _L("kantorpos"),
         "masjid": _L("masjid", akad=False), "mall": _L("mal"), "pasar": _L("pasar"), "balai": _L("balai"),
         "terminal": _L("loket", kind="terminal"), "stasiun": _L("loket", kind="stasiun"),
         "kapal": _L("loket", kind="kapal"), "ojol": _L("ojol_base"), "ronda": _Ln("pos_ronda_hari"),
         "teman": _L("kontrakan"), "bengkel": _L("kerja_bengkel"), "klinik": _L("klinik")}
OWN_NIGHT = ("rumah", "kos", "kedai", "ronda")
# posisi kaki tuan rumah (koordinat tampilan 640x360)
HOST_POS = {"kantor": (470, 256), "karir": (470, 256), "kedai": (520, 256), "warung": (420, 236),
            "kantorpos": (420, 240), "terminal": (60 + 2 * 116, 236), "stasiun": (292, 236), "kapal": (292, 236),
            "klinik": (440, 256), "masjid": (420, 240), "ojol": (480, 240), "ronda": (360, 254),
            "pasar": (430, 250), "balai": (330, 256), "bengkel": (230, 262), "kursus": (420, 262)}


def _rr(v, col, r, rad=10, out=True):
    r = pygame.Rect(r)
    if out:
        pygame.draw.rect(v, (34, 24, 22), r.inflate(6, 6), border_radius=rad + 3)
    pygame.draw.rect(v, col, r, border_radius=rad)


def _hi(col, k=30):
    return tuple(min(255, c + k) for c in col)


def _lo(col, k=30):
    return tuple(max(0, c - k) for c in col)


def _prop(v, name, t, style):
    wall, acc, floor, fl, _ = style
    if name == "jendela":
        _rr(v, (110, 76, 50), (60, 54, 120, 96), 12)
        pygame.draw.rect(v, (120, 180, 230), (70, 64, 100, 76), border_radius=8)
        pygame.draw.line(v, (110, 76, 50), (120, 64), (120, 140), 5)
        pygame.draw.line(v, (110, 76, 50), (70, 102), (170, 102), 5)
        pygame.draw.circle(v, (250, 250, 255), (90, 80), 10)
    elif name == "jendela_lengkung":
        for x in (60, 480):
            pygame.draw.rect(v, (34, 24, 22), (x - 3, 60, 106, 120), border_top_left_radius=56, border_top_right_radius=56)
            pygame.draw.rect(v, (150, 210, 240), (x, 63, 100, 114), border_top_left_radius=50, border_top_right_radius=50)
            pygame.draw.line(v, (230, 230, 230), (x + 50, 63), (x + 50, 177), 4)
    elif name == "foto":
        _rr(v, (90, 60, 40), (250, 60, 70, 54), 6)
        pygame.draw.rect(v, (230, 220, 196), (256, 66, 58, 42), border_radius=4)
        for k, c in enumerate(((150, 90, 70), (90, 110, 160), (200, 150, 110), (110, 160, 110))):
            pygame.draw.circle(v, c, (266 + k * 13, 90), 6)
    elif name == "tirai":
        pygame.draw.rect(v, (60, 40, 30), (430, 70, 70, FLOOR_Y - 70), border_radius=6)
        for k in range(5):
            w = int(math.sin(t / 20 + k) * 2)
            pygame.draw.rect(v, (180, 64, 76) if k % 2 else (204, 90, 100), (434 + k * 13 + w, 72, 13, FLOOR_Y - 76),
                             border_radius=4)
    elif name == "meja":
        _rr(v, (150, 100, 62), (240, 250, 160, 18), 7)
        pygame.draw.rect(v, (110, 70, 44), (252, 266, 10, 40), border_radius=3)
        pygame.draw.rect(v, (110, 70, 44), (378, 266, 10, 40), border_radius=3)
        pygame.draw.ellipse(v, (210, 210, 206), (280, 232, 34, 22))
        pygame.draw.rect(v, (200, 230, 245), (340, 236, 14, 16), border_radius=3)
    elif name == "lampu":
        sw = math.sin(t / 40) * 4
        pygame.draw.line(v, (40, 30, 24), (320, 0), (320 + sw, 40), 2)
        pygame.draw.polygon(v, (60, 52, 46), [(306 + sw, 50), (334 + sw, 50), (326 + sw, 38), (314 + sw, 38)])
        pygame.draw.circle(v, (255, 240, 170), (int(320 + sw), 52), 6)
    elif name in ("rak", "rak_paket"):
        _rr(v, (120, 80, 50), (40, 70, 150, 140), 8)
        for row in range(3):
            y = 80 + row * 44
            pygame.draw.rect(v, (96, 62, 38), (46, y + 34, 138, 6), border_radius=3)
            for k in range(5):
                col = [(220, 70, 60), (240, 200, 70), (90, 170, 220), (120, 190, 110), (240, 140, 60)][(k + row) % 5]
                if name == "rak_paket":
                    col = (196, 150, 100)
                pygame.draw.rect(v, col, (52 + k * 26, y + 8, 20, 26), border_radius=5)
    elif name == "konter":
        _rr(v, _lo(acc, 40), (150, 234, 340, 70), 12)
        pygame.draw.rect(v, _hi(_lo(acc, 40), 40), (150, 234, 340, 10), border_radius=6)
    elif name == "menu":
        _rr(v, (40, 50, 46), (420, 60, 150, 90), 10)
        for k in range(4):
            pygame.draw.line(v, (230, 230, 220), (436, 82 + k * 16), (520 - (k % 2) * 30, 82 + k * 16), 3)
            pygame.draw.circle(v, (240, 200, 90), (548, 82 + k * 16), 3)
    elif name == "toples":
        for k in range(3):
            x = 200 + k * 46
            pygame.draw.rect(v, (34, 24, 22), (x - 2, 196, 34, 40), border_radius=10)
            pygame.draw.rect(v, (220, 236, 240), (x, 198, 30, 36), border_radius=9)
            pygame.draw.rect(v, [(230, 170, 60), (200, 100, 60), (240, 220, 140)][k], (x + 3, 210, 24, 22), border_radius=6)
    elif name == "kasur":
        _rr(v, (110, 80, 60), (40, 230, 200, 60), 12)
        pygame.draw.rect(v, (240, 240, 246), (48, 222, 184, 34), border_radius=12)
        pygame.draw.rect(v, (110, 150, 210), (110, 226, 122, 30), border_radius=10)
        pygame.draw.rect(v, (250, 250, 250), (54, 226, 46, 20), border_radius=8)
    elif name == "lemari":
        _rr(v, (140, 96, 60), (470, 60, 110, 160), 10)
        pygame.draw.line(v, (110, 70, 44), (525, 64), (525, 216), 3)
        pygame.draw.circle(v, (230, 200, 100), (516, 140), 4)
        pygame.draw.circle(v, (230, 200, 100), (534, 140), 4)
    elif name == "papan":
        _rr(v, (40, 70, 56), (190, 46, 260, 110), 10)
        for k in range(3):
            pygame.draw.line(v, (230, 240, 230), (210, 70 + k * 24), (380 - k * 40, 70 + k * 24), 3)
    elif name == "meja_pc":
        for x in (60, 470):
            _rr(v, (170, 170, 180), (x, 230, 120, 16), 6)
            _rr(v, (40, 40, 48), (x + 30, 190, 60, 40), 6)
            pygame.draw.rect(v, (110, 190, 240) if (t // 30) % 2 else (90, 170, 230), (x + 34, 194, 52, 30), border_radius=4)
    elif name == "mesin":
        _rr(v, (210, 210, 216), (500, 160, 100, 70), 10)
        pygame.draw.rect(v, (60, 200, 120) if (t // 20) % 2 else (40, 120, 70), (580, 172, 10, 6), border_radius=3)
        pygame.draw.rect(v, (250, 250, 250), (512, 152, 70, 10), border_radius=3)
    elif name == "poster":
        _rr(v, (250, 250, 250), (470, 60, 100, 120), 8)
        pygame.draw.rect(v, (220, 70, 70), (480, 70, 80, 30), border_radius=6)
        for k in range(4):
            pygame.draw.line(v, (120, 120, 130), (484, 116 + k * 14), (556, 116 + k * 14), 3)
    elif name == "tanaman":
        for x in (40, 590):
            pygame.draw.rect(v, (34, 24, 22), (x - 18, 190, 36, 34), border_radius=8)
            pygame.draw.rect(v, (200, 110, 70), (x - 16, 192, 32, 30), border_radius=7)
            for k in range(5):
                a = math.radians(200 + k * 35)
                pygame.draw.ellipse(v, (70, 160, 80), (x + math.cos(a) * 18 - 10, 170 + math.sin(a) * 18, 20, 30))
    elif name == "mihrab":
        pygame.draw.rect(v, (34, 24, 22), (257, 54, 126, FLOOR_Y - 52), border_top_left_radius=64, border_top_right_radius=64)
        pygame.draw.rect(v, (200, 170, 110), (260, 57, 120, FLOOR_Y - 57), border_top_left_radius=60, border_top_right_radius=60)
        pygame.draw.rect(v, (150, 120, 70), (280, 87, 80, FLOOR_Y - 87), border_top_left_radius=40, border_top_right_radius=40)
        for k in range(6):
            pygame.draw.rect(v, (40, 110, 80) if k % 2 else (60, 140, 100), (40 + k * 96, FLOOR_Y + 30, 86, 120), border_radius=10)
    elif name == "etalase":
        for k in range(3):
            x = 60 + k * 190
            _rr(v, (210, 230, 240), (x, 120, 150, 90), 10)
            for j in range(3):
                pygame.draw.rect(v, [(230, 90, 120), (90, 150, 230), (240, 200, 80)][(j + k) % 3], (x + 14 + j * 44, 140, 32, 50),
                                 border_radius=8)
    elif name == "etalase_kue":
        _rr(v, (230, 240, 246), (160, 180, 320, 60), 12)
        for k in range(6):
            x = 180 + k * 50
            pygame.draw.circle(v, [(240, 200, 120), (120, 200, 120), (230, 120, 140)][k % 3], (x + 14, 214), 14)
            pygame.draw.circle(v, (255, 255, 255), (x + 9, 208), 3)
    elif name == "lapak":
        for k in range(3):
            x = 30 + k * 205
            _rr(v, (150, 110, 70), (x, 190, 180, 40), 8)
            pygame.draw.polygon(v, (220, 60, 60) if k % 2 else (60, 140, 220), [(x - 6, 120), (x + 186, 120), (x + 170, 96), (x + 10, 96)])
            for j in range(6):
                pygame.draw.circle(v, [(220, 60, 50), (90, 170, 70), (240, 180, 60), (150, 90, 160)][(j + k) % 4],
                                   (x + 20 + j * 28, 184), 11)
    elif name == "bendera":
        pygame.draw.line(v, (60, 60, 60), (560, 60), (560, 214), 5)
        pygame.draw.rect(v, (220, 40, 40), (564, 60, 56, 20))
        pygame.draw.rect(v, (250, 250, 250), (564, 80, 56, 20))
    elif name == "loket":
        _rr(v, (60, 110, 170), (120, 60, 400, 50), 10)
        for k in range(3):
            pygame.draw.rect(v, (250, 250, 250), (150 + k * 130, 74, 90, 22), border_radius=6)
        _rr(v, _lo(acc, 40), (120, 234, 400, 70), 12)
        for k in range(3):
            pygame.draw.rect(v, (170, 210, 240), (150 + k * 130, 160, 90, 60), border_radius=10)
    elif name == "jadwal":
        _rr(v, (20, 24, 34), (540, 70, 86, 120), 8)
        for k in range(6):
            pygame.draw.line(v, (255, 200, 80) if k % 2 else (120, 230, 140), (548, 86 + k * 16), (614, 86 + k * 16), 3)
    elif name == "motor":
        for x in (80, 470):
            pygame.draw.circle(v, (30, 30, 34), (x, 290), 22)
            pygame.draw.circle(v, (30, 30, 34), (x + 90, 290), 22)
            _rr(v, (40, 160, 90), (x - 6, 240, 110, 36), 16)
    elif name == "kentongan":
        pygame.draw.line(v, (60, 40, 30), (520, 60), (520, 90), 3)
        _rr(v, (150, 100, 60), (500, 90, 40, 100), 18)
        pygame.draw.rect(v, (60, 40, 30), (512, 120, 16, 40), border_radius=6)


def draw(scr, scene, b, t, alpha=255):
    """Gambar interior bangunan b ke layar penuh."""
    global _view
    import world
    import city as citymod
    if _view is None:
        _view = pygame.Surface((VW, VH))
    v = _view
    typ = b["type"]
    style = STYLE.get(typ, STYLE["warung"])
    wall, acc, floor, fl, props = style
    night = scene.st.get("slot") == 3
    fn = LATAR.get(typ)
    if fn is not None:                       # latar pixel-art detail (sama gayanya dengan adegan dialog)
        global _low
        if _low is None:
            _low = pygame.Surface((320, 180))
        fn(_low, t, night)
        if typ == "rumah" and (b.get("b") or b).get("id") == "rumah":     # isi Rumah Keluarga yang sudah dibeli
            import rumah_ibu
            rumah_ibu.gambar(_low, scene.st, t, night)
        pygame.transform.scale(_low, (VW, VH), v)
        _people(v, scene, typ, b, t)
        if night and typ not in OWN_NIGHT:
            sh = pygame.Surface((VW, VH))
            sh.fill((180, 176, 210))
            v.blit(sh, (0, 0), special_flags=pygame.BLEND_MULT)
        _present(scr, v, b, alpha)
        return
    # dinding bergradasi + lis
    for y in range(FLOOR_Y):
        k = y / FLOOR_Y
        v.fill(tuple(int(wall[j] * (1.02 - 0.12 * k)) for j in range(3)), (0, y, VW, 1))
    for x in range(0, VW, 40):
        pygame.draw.line(v, _lo(wall, 10), (x, 0), (x, FLOOR_Y))
    pygame.draw.rect(v, acc, (0, FLOOR_Y - 40, VW, 40))
    pygame.draw.rect(v, _lo(acc, 30), (0, FLOOR_Y - 40, VW, 4))
    # lantai
    for y in range(FLOOR_Y, VH):
        k = (y - FLOOR_Y) / (VH - FLOOR_Y)
        v.fill(tuple(int(floor[j] * (0.9 + 0.15 * k)) for j in range(3)), (0, y, VW, 1))
    for y in range(FLOOR_Y + 14, VH, 22):
        pygame.draw.line(v, fl, (0, y), (VW, y), 2)
    pygame.draw.rect(v, (30, 22, 20), (0, FLOOR_Y - 2, VW, 4))
    for p in props:
        if p not in ("meja", "konter", "loket", "kasur", "motor"):
            _prop(v, p, t, style)
    _host(v, scene, typ, b, t)
    for p in props:
        if p in ("meja", "konter", "loket", "kasur", "motor"):
            _prop(v, p, t, style)
    _player(v, scene, t)
    # cahaya hangat & sudut gelap
    glow = pygame.Surface((VW, VH))
    glow.fill((0, 0, 0))
    for k in range(8, 0, -1):
        c = (9 - k) * 4
        pygame.draw.circle(glow, (c, int(c * 0.8), int(c * 0.4)), (320, 60), k * 40)
    v.blit(glow, (0, 0), special_flags=pygame.BLEND_ADD)
    if scene.st.get("slot") == 3:
        sh = pygame.Surface((VW, VH))
        sh.fill((180, 176, 210))
        v.blit(sh, (0, 0), special_flags=pygame.BLEND_MULT)
    _present(scr, v, b, alpha)


def _host(v, scene, typ, b, t):
    """Tuan rumah berdiri di dalam (di belakang konter)."""
    import world
    import gender
    host = (b.get("b", {}).get("owner") if typ in ("teman", "mall", "balai") else None) or HOST.get(typ) or b.get("b", {}).get("owner")
    if typ == "rumah" and scene.st.get("job") and scene.st.get("mq", 0) <= 13 and scene.st["slot"] < 3:
        host = "Bapak"
    if typ == "masjid":
        host = "Ustadz Hasan" if scene.st["city"] == "desa" else None
    host = gender.cast(host) if host else None
    lk = world.LOOKS.get(host) if host else None
    if lk:
        x, y = HOST_POS.get(typ, (548, 250))
        img = hdpeople.person_view(lk, "bawah", (t // 30) % 2, False)
        v.blit(img, (x - 32, y - 102))


def _player(v, scene, t):
    """Pemain di dekat pintu masuk (tampak belakang); baju lusuh bila badan bau."""
    import data
    import aktivitas
    pimg = hdpeople.person_view(data.PLAYER_LOOK, "atas", (t // 30) % 2, False)
    bau = aktivitas.level_bau(scene.st)
    if bau:
        pimg = aktivitas.baju_lusuh(pimg, data.PLAYER_LOOK, bau)
    v.blit(pimg, (92 - 32, VH - 102 + 10))
    if bau:
        aktivitas.draw_bau(v, 92, VH - 92, t, bau)


def _people(v, scene, typ, b, t):
    _host(v, scene, typ, b, t)
    _player(v, scene, t)


def _present(scr, v, b, alpha):
    out = pygame.transform.scale(v, (SW, SH))
    if alpha < 255:
        out.set_alpha(alpha)
    scr.blit(out, (0, 0))
    # nama tempat
    from engine import text, YELLOW
    name = b["b"]["name"] if "b" in b else b.get("name", "")
    w = text(scr, name, SW // 2, 20, 36, YELLOW, "center", shadow=False).w
    pill = pygame.Surface((w + 40, 48), pygame.SRCALPHA)
    pygame.draw.rect(pill, (12, 10, 20, 200), (0, 0, w + 40, 48), border_radius=24)
    scr.blit(pill, (SW // 2 - w // 2 - 20, 14))
    text(scr, name, SW // 2, 20, 36, YELLOW, "center")
