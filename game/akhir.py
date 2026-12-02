"""Kelelahan & ending tragis 'Pundak yang Terlalu Berat'.

Setiap tidur: energi hampir habis / tidur lapar -> 'lelah' naik; tidur cukup, pulang ke rumah, atau periksa di
klinik -> turun. Peringatan di 4 & 7. Di 10, tubuh menyerah: adegan rumah sakit lalu pemakaman."""
import math
import random

import pygame

from engine import W, H
import scenes
import sprites as sp

WARN1, WARN2, HABIS = 4, 7, 10


def lelah(st, energy_before, hungry, where):
    """Perbarui skor lelah saat tidur. Kembalikan baris peringatan (list str)."""
    f = st["flags"]
    n = f.get("lelah", 0)
    if energy_before <= 10:
        n += 2
    elif energy_before <= 20:
        n += 1
    elif energy_before >= 50:
        n -= 1
    if hungry:
        n += 1
    if where == "rumah":
        n -= 2
    n = max(0, n)
    old = f.get("lelah", 0)
    f["lelah"] = n
    out = []
    if n >= WARN2 and old < WARN2:
        out.append("Pagi ini hidungmu mimisan dan tanganmu gemetar. Badanmu benar-benar sudah di batas.")
        out.append("(Istirahatlah: tidur dengan energi cukup, pulang ke rumah, atau periksa di klinik.)")
    elif n >= WARN1 and old < WARN1:
        out.append("Kepalamu pusing berat waktu bangun. Kamu terlalu memaksakan diri belakangan ini.")
    return out


def habis(st):
    return st["flags"].get("lelah", 0) >= HABIS


def rest(st, amount):
    f = st["flags"]
    f["lelah"] = max(0, f.get("lelah", 0) - amount)


# ------------------------------------------------------------------ latar adegan
def bg_rs(low, t):
    low.fill((206, 226, 222))
    pygame.draw.rect(low, (186, 210, 204), (0, 0, W, 24))
    pygame.draw.rect(low, (170, 190, 186), (0, 112, W, H - 112))                   # lantai
    for x in range(0, W, 24):
        pygame.draw.line(low, (156, 176, 172), (x, 112), (x - 30, H))
    # jendela hujan
    pygame.draw.rect(low, (90, 110, 130), (210, 26, 70, 50))
    pygame.draw.rect(low, (120, 140, 160), (213, 29, 64, 44))
    for k in range(12):
        x = 214 + (k * 11 + t // 2) % 62
        y = 30 + (k * 17 + t * 2) % 40
        pygame.draw.line(low, (190, 210, 230), (x, y), (x - 1, y + 4))
    pygame.draw.line(low, (90, 110, 130), (245, 26), (245, 76), 2)
    # ranjang
    pygame.draw.rect(low, (120, 130, 140), (80, 92, 130, 8))
    pygame.draw.rect(low, (236, 240, 244), (84, 78, 124, 16))
    pygame.draw.rect(low, (160, 200, 220), (120, 74, 88, 18))                      # selimut
    pygame.draw.ellipse(low, (250, 250, 250), (86, 72, 30, 12))                    # bantal
    pygame.draw.circle(low, (196, 146, 100), (100, 74), 7)                        # kepala
    for x in (84, 204):
        pygame.draw.line(low, (110, 120, 130), (x, 100), (x, 118), 2)
    # tiang infus
    pygame.draw.line(low, (150, 156, 166), (60, 40), (60, 118), 2)
    pygame.draw.rect(low, (220, 240, 250), (54, 38, 12, 16))
    pygame.draw.line(low, (220, 240, 250), (60, 54), (92, 76), 1)
    # monitor detak jantung: makin lambat
    pygame.draw.rect(low, (30, 34, 40), (16, 58, 36, 26))
    beat = 50 + (t // 300) * 10
    pts = []
    for x in range(34):
        ph = (x + t // 2) % beat
        y = 72 - (8 if ph == 0 else (-4 if ph == 1 else 0))
        pts.append((18 + x, y))
    pygame.draw.lines(low, (90, 230, 120), False, pts, 1)


def bg_makam(low, t):
    for y in range(H):
        k = y / H
        pygame.draw.line(low, (int(90 + 30 * k), int(96 + 30 * k), int(110 + 20 * k)), (0, y), (W, y))
    pygame.draw.rect(low, (70, 96, 70), (0, 110, W, H - 110))
    # pohon kamboja
    pygame.draw.line(low, (70, 56, 50), (262, 112), (258, 50), 5)
    pygame.draw.line(low, (70, 56, 50), (259, 70), (240, 54), 3)
    pygame.draw.line(low, (70, 56, 50), (260, 64), (284, 48), 3)
    for x, y in ((236, 50), (246, 46), (282, 44), (270, 40), (254, 44)):
        pygame.draw.circle(low, (60, 110, 60), (x, y), 9)
        pygame.draw.circle(low, (250, 246, 230), (x + 2, y - 2), 2)
    # makam-makam lain
    for x in (30, 70, 300):
        pygame.draw.rect(low, (150, 150, 146), (x, 96, 8, 16))
    # makam baru: gundukan tanah basah + nisan + taburan bunga
    pygame.draw.ellipse(low, (96, 70, 50), (120, 104, 80, 20))
    pygame.draw.ellipse(low, (120, 88, 60), (124, 102, 72, 14))
    pygame.draw.rect(low, (236, 236, 230), (186, 84, 10, 24))
    pygame.draw.polygon(low, (236, 236, 230), [(186, 84), (191, 79), (196, 84)])
    for k in range(14):
        pygame.draw.circle(low, random.Random(k).choice([(240, 90, 120), (250, 250, 240), (250, 200, 80)]),
                           (128 + (k * 5) % 64, 106 + (k * 3) % 8), 1)
    # hujan
    for k in range(70):
        x = (k * 23 + t * 3) % (W + 20) - 10
        y = (k * 41 + t * 7) % H
        pygame.draw.line(low, (190, 200, 214), (x, y), (x - 2, y + 6))


scenes.BACKGROUNDS["rs"] = bg_rs
scenes.BACKGROUNDS["makam"] = bg_makam


# ------------------------------------------------------------------ rumah duka (layat)
def bg_layat(low, t):
    """Rumah keluarga di Desa Rejoso saat berduka: bendera kuning, tenda, karangan bunga, para pelayat."""
    import world
    for y in range(H):
        k = y / H
        pygame.draw.line(low, (int(96 + 40 * k), int(84 + 30 * k), int(110 + 10 * k)), (0, y), (W, y))
    pygame.draw.rect(low, (104, 92, 70), (0, 118, W, H - 118))                     # halaman tanah
    # rumah
    pygame.draw.rect(low, (196, 160, 116), (120, 58, 120, 62))
    pygame.draw.polygon(low, (150, 60, 50), [(110, 60), (180, 26), (250, 60)])
    pygame.draw.rect(low, (255, 214, 150), (168, 82, 24, 38))                      # pintu terbuka, terang
    pygame.draw.rect(low, (120, 86, 56), (166, 80, 28, 3))
    pygame.draw.rect(low, (255, 230, 170), (132, 76, 20, 16))
    pygame.draw.rect(low, (255, 230, 170), (208, 76, 20, 16))
    # tenda terpal
    pygame.draw.polygon(low, (60, 110, 170), [(20, 86), (300, 86), (312, 96), (8, 96)])
    for x in (24, 296):
        pygame.draw.line(low, (90, 80, 70), (x, 96), (x, 140), 2)
    # bendera kuning di ujung gang
    pygame.draw.line(low, (170, 150, 90), (14, 70), (14, 140), 2)
    wave = math.sin(t / 10) * 2
    pygame.draw.polygon(low, (250, 220, 40), [(15, 72), (34, 75 + wave), (15, 82)])
    # karangan bunga duka cita
    pygame.draw.rect(low, (60, 40, 30), (270, 100, 2, 40))
    pygame.draw.rect(low, (60, 40, 30), (300, 100, 2, 40))
    pygame.draw.rect(low, (250, 250, 244), (266, 96, 40, 24))
    for k in range(10):
        pygame.draw.circle(low, [(240, 90, 120), (250, 250, 240), (250, 200, 80)][k % 3],
                           (268 + (k * 4) % 38, 96 + (k % 2) * 23), 2)
    for k in range(3):
        pygame.draw.line(low, (40, 40, 50), (272, 102 + k * 5), (300, 102 + k * 5))
    # tikar & kursi plastik
    pygame.draw.rect(low, (170, 150, 90), (40, 128, 90, 14))
    for x in range(40, 130, 6):
        pygame.draw.line(low, (150, 130, 76), (x, 128), (x, 142))
    for x in (214, 232, 250):
        pygame.draw.rect(low, (60, 130, 200), (x, 128, 12, 10))
        pygame.draw.line(low, (40, 100, 160), (x, 138), (x, 144))
    # para pelayat (wajah sedih)
    L = world.LOOKS
    sad = lambda lk: (lk or {}) | {"mood": "sedih"}
    peeps = [(L.get("Ustadz Hasan"), 56, 146, 1), (L.get("Pak Kades"), 84, 148, 1), (L.get("Bayu"), 108, 150, 1),
             (L.get("Mbok Darmi"), 150, 128, 1), (L.get("Ibu"), 178, 124, -1), (L.get("Dinda"), 196, 126, -1),
             (L.get("Bu Wati"), 222, 130, -1), (L.get("Pak RT") or L.get("Pak Kades"), 246, 150, -1)]
    for lk, x, y, d in peeps:
        if lk:
            sp.draw_person(low, sad(lk), x, y, "idle", (t // 40) % 2, d)


scenes.BACKGROUNDS["layat"] = bg_layat


# ------------------------------------------------------------------ layar kenangan (ending)
def draw_memorial(scr, scene):
    from engine import SW, SH, WHITE, CREAM, text, wrap, rupiah, font, panel
    import portrait
    st = scene.st or {}
    t = scene.t
    name = st.get("name") or "Yudi"
    a = min(1.0, t / 60)
    text(scr, "SELAMAT JALAN...", SW // 2, 26, 76, (222, 228, 255), "center")
    text(scr, scene.title, SW // 2, 106, 32, (200, 200, 220), "center")
    # bingkai foto kenangan
    fx_, fy, fw, fh = 110, 160, 300, 360
    glow = pygame.Surface((fw + 120, fh + 120), pygame.SRCALPHA)
    for r in range(8, 0, -1):
        pygame.draw.rect(glow, (255, 200, 120, 6), (60 - r * 6, 60 - r * 6, fw + r * 12, fh + r * 12), border_radius=30)
    scr.blit(glow, (fx_ - 60, fy - 60))
    pygame.draw.rect(scr, (40, 26, 18), (fx_ - 6, fy - 6, fw + 12, fh + 12), border_radius=10)
    pygame.draw.rect(scr, (120, 84, 52), (fx_, fy, fw, fh), border_radius=8)
    pygame.draw.rect(scr, (160, 116, 74), (fx_ + 6, fy + 6, fw - 12, fh - 12), 3, border_radius=6)
    pygame.draw.rect(scr, (240, 234, 220), (fx_ + 20, fy + 20, fw - 40, fh - 90))
    pic = portrait.get(name, "senyum", player=name)
    pic = pygame.transform.smoothscale(pic, (fw - 52, fh - 102))
    gray = pic.copy()
    gray.fill((235, 225, 210), special_flags=pygame.BLEND_MULT)                  # warna foto lama, hangat
    scr.blit(gray, (fx_ + 26, fy + 26))
    # pita hitam di sudut
    pygame.draw.polygon(scr, (20, 20, 24), [(fx_ + fw - 70, fy), (fx_ + fw, fy), (fx_ + fw, fy + 70)])
    pygame.draw.polygon(scr, (20, 20, 24), [(fx_ + fw - 46, fy), (fx_ + fw - 30, fy), (fx_ + fw, fy + 30), (fx_ + fw, fy + 46)])
    # papan nama
    pygame.draw.rect(scr, (30, 24, 20), (fx_ + 40, fy + fh - 62, fw - 80, 44), border_radius=8)
    text(scr, name, fx_ + fw // 2, fy + fh - 56, 32, (240, 220, 170), "center")
    # bunga & lilin
    for k in range(9):
        cx = fx_ + 20 + k * 33
        cy = fy + fh + 18 + (k % 2) * 6
        col = [(250, 250, 244), (250, 210, 80), (240, 130, 160)][k % 3]
        for j in range(5):
            ang = j * 1.2566 + t / 200
            pygame.draw.circle(scr, col, (int(cx + math.cos(ang) * 6), int(cy + math.sin(ang) * 6)), 5)
        pygame.draw.circle(scr, (250, 200, 60), (cx, cy), 3)
    for cx in (fx_ - 30, fx_ + fw + 30):
        pygame.draw.rect(scr, (240, 236, 222), (cx - 8, fy + fh - 60, 16, 60), border_radius=4)
        fl = 1 + math.sin(t / 5 + cx) * 0.15
        g = pygame.Surface((80, 80), pygame.SRCALPHA)
        for r in range(36, 4, -4):
            pygame.draw.circle(g, (255, 190, 90, 10), (40, 40), int(r * fl))
        scr.blit(g, (cx - 40, fy + fh - 110))
        pygame.draw.ellipse(scr, (255, 214, 110), (cx - 5, fy + fh - 82, 10, int(20 * fl)))
        pygame.draw.ellipse(scr, (255, 250, 220), (cx - 2, fy + fh - 74, 4, 10))
    # kartu pesan
    px, py, pw, ph = 470, 160, SW - 470 - 90, 420
    card = pygame.Surface((pw, ph), pygame.SRCALPHA)
    pygame.draw.rect(card, (16, 18, 34, int(215 * a)), (0, 0, pw, ph), border_radius=22)
    pygame.draw.rect(card, (200, 206, 240, int(120 * a)), (0, 0, pw, ph), 2, border_radius=22)
    scr.blit(card, (px, py))
    y = py + 26
    for line in wrap(scene.body, 28, pw - 60):
        text(scr, line, px + 30, y, 28, (236, 236, 248))
        y += 34
    y += 14
    pygame.draw.line(scr, (90, 96, 130), (px + 30, y), (px + pw - 30, y), 2)
    y += 16
    text(scr, "KENANGAN", px + 30, y, 22, (170, 176, 210))
    y += 32
    f = st.get("flags", {})
    stats = st.get("stats", {})
    sent = f.get("kirim_ibu", 0) * 100000 + (100000 if f.get("kirim") else 0) + (250000 if f.get("spp_lunas") else 0)
    mem = [f"{st.get('day', 1)} hari berjuang di tanah rantau"]
    if stats.get("kerja", 0):
        mem.append(f"{stats.get('kerja', 0)} kali bekerja tanpa mengeluh")
    mem.append("Selalu ingat Ibu setiap kali capek")
    if sent:
        mem.append(f"{rupiah(sent)} dikirim untuk Ibu & Dinda")
    if "gelang" in st.get("galeri", []):
        mem.append("Gelang manik dari Dinda tak pernah dilepas")
    if f.get("bayu_met"):
        mem.append("Janji traktir bakso ke Bayu, belum sempat ditepati")
    for m in mem[:5]:
        pygame.draw.circle(scr, (250, 210, 120), (px + 38, y + 12), 4)
        text(scr, m, px + 54, y, 24, CREAM)
        y += 32
    if scene.t > 60 and (scene.t // 20) % 2:
        text(scr, "Enter: kembali ke menu", SW // 2, SH - 46, 28, (200, 200, 220), "center")


# ------------------------------------------------------------------ ending
def tragic(scene):
    """Tubuh menyerah. Adegan rumah sakit, pemakaman, lalu layar ending."""
    st = scene.st
    g = scene.game
    debt = st.get("debt", 0)
    lines = [
        ("kota", "", "Pagi itu {N} berangkat seperti biasa. Sudah berminggu-minggu tidurnya cuma sebentar, makannya seadanya."),
        ("kota", "{N}", "[sedih](Sedikit lagi. Utang Bapak, SPP Dinda, obat Ibu... sedikit lagi saja.)"),
        ("kota", "", "Di tengah jalan pandangannya berputar. Suara klakson terdengar jauh sekali. Lalu gelap."),
        ("rs", "", "Rumah sakit. Kata dokter, jantungnya terlalu lelah. Tubuh yang dipaksa terlalu lama, tanpa istirahat."),
        ("rs", "Ibu", "[nangis]Nak... Ibu di sini. Ibu naik kapal paling pagi. Bangun, Nak. Ibu bawa sambal teri."),
        ("rs", "{N}", "[sedih]Bu... maaf... uangnya belum cukup..."),
        ("rs", "Ibu", "[nangis]Sssh. Ibu nggak butuh uang. Dari dulu Ibu cuma butuh kamu pulang. Sehat."),
        ("rs", "{N}", "[sedih]Gelang dari Dinda... masih aku pakai. Bilang Dinda... Kakak sudah pulang, ya."),
        ("rs", "", "Tangan {N} pelan-pelan terasa dingin di genggaman Ibu. Hujan turun di luar jendela."),
        ("layat", "", "Kabar itu sampai di Desa Rejoso sore harinya. Bendera kuning dipasang di ujung gang."),
        ("layat", "Mbok Darmi", "[nangis]Sabar, Yu... sabar. Dia anak baik. Anak paling baik se-kampung ini."),
        ("layat", "Ibu", "[nangis]Dia bilang mau pulang, Mbok... dia janji mau pulang... (Ibu terisak di pelukan para tetangga)"),
        ("layat", "Dinda", "[nangis]Ibu... Ibu jangan ikut pergi, ya. Dinda masih di sini... Dinda di sini, Bu..."),
        ("layat", "Pak Kades", "[sedih]Bapak-bapak, tolong bantu gelar tikar. Malam ini kita tahlilan di rumah ini."),
        ("layat", "Ustadz Hasan", "[sedih]Innalillahi wa inna ilaihi raji'un. Dia sudah berjuang, Bu. Sekarang biarkan dia istirahat."),
        ("layat", "", "Rumah kecil itu penuh orang. Tak ada yang bicara keras. Hanya lantunan Yasin, dan isak Ibu yang tak kunjung reda."),
        ("makam", "", "Esok harinya. Gerimis membasahi tanah merah yang masih baru."),
        ("makam", "Dinda", "[nangis]Kakak bohong... katanya pasti pulang. Kenapa pulangnya begini..."),
        ("makam", "Bayu", "[nangis]Baksonya belum kamu bayar... Aku tunggu, bro. Aku tunggu sampai kapan pun."),
        ("makam", "Bapak", "[nangis]Ini salah Bapak. Harusnya Bapak yang menanggung. Bukan kamu, Nak... bukan kamu."),
        ("makam", "", "Di saku kemejanya ditemukan secarik kertas, ditulis dengan tangan gemetar:"),
        ("makam", "{N}", "[sedih]'Bu, setiap capek aku ingat Ibu, terus kuat lagi. Maaf ya, Bu. Kali ini aku capek sekali.'"),
    ]
    body = ("{N} pergi terlalu muda, menanggung beban yang bukan miliknya sendiri."
            + (f" Sisa utang Rp {debt:,}".replace(",", ".") + " ditanggung keluarga." if debt else "")
            + " Kerja keras itu mulia, tapi tubuhmu juga titipan. Istirahatlah. Bicaralah. Mintalah tolong."
              " Tidak ada utang yang lebih berharga dari nyawamu.")
    import story
    from scenes import DialogScene, EndingScene
    from engine import save_game

    def end():
        g.change(EndingScene(g, False, "Pundak yang Terlalu Berat", story.N(st, body), "pundak"))
    st["failed"] = True
    save_game(st)
    d = DialogScene(g, lines, end)
    d.force_track = "drama"
    g.change(d)



# ------------------------------------------------------------------ Pos Ronda Rejoso & ending 'Darah di Pos Ronda'
def pos_ronda(scene, b):
    """Pulang dari rantau, Bapak kedapatan merokok & main judi online di pos ronda."""
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    here = st.get("slot", 0) >= 2 and st.get("mq", 0) >= 3 and not f.get("bapak_berubah") and not f.get("bapak_pergi")
    if not here:
        scene.say([("", "Pos ronda sepi. Hanya kentongan yang tergantung dan puntung rokok berserakan.")])
        return
    first = not f.get("ronda_bapak_lihat")
    f["ronda_bapak_lihat"] = True
    intro = [("", "Asap rokok mengepul di Pos Ronda Rejoso. Di bawah lampu redup, Bapak menunduk ke layar HP."),
             ("", "Suara notifikasi slot online berbunyi berulang-ulang. Di sampingnya, tiga bungkus rokok kosong."),
             ("Bapak", "[kaget]Lho, kamu pulang? ...Pas sekali. Kirimi Bapak dua ratus ribu, Bapak lagi nanggung."),
             ("{N}", "[marah](Uang yang aku kirim untuk SPP Dinda dan obat Ibu... habis di sini.)")]
    if not first:
        intro = intro[:1] + [("Bapak", "[marah]Ngapain lagi kamu ke sini? Mau ceramah lagi?")]

    def pick(v):
        if v == "tegur":
            f["bapak_tolak"] = f.get("bapak_tolak", 0) + 1
            st["rep"] += 1
            scene.say([("{N}", "Pak. Aku capek kerja di rantau tiap hari. Ibu jualan sampai pingsan. Tolong berhenti."),
                       ("Bapak", "[marah]...Sudah, pergi sana. Jangan ganggu Bapak."),
                       ("", "Bapak membuang muka. Tapi tangannya berhenti menekan layar sebentar. Reputasi +1")])
        elif v == "pergi":
            scene.say([("", "Kamu berbalik dan pulang. Dadamu sesak, tapi kamu memilih diam malam ini.")])
        elif v == "amarah":
            scene.menu = Menu("KAMU YAKIN?", [("Tidak. Tarik napas, pergi dari sini.", "batal"),
                                              ("Ya. Luapkan semuanya. (tidak bisa ditarik kembali)", "ya")],
                              lambda w: darah(scene) if w == "ya" else scene.say(
                                  [("", "Kamu mengepalkan tangan, lalu melepasnya. Kamu berjalan pergi dengan gemetar.")]),
                              lambda: None, ["Amarah sesaat bisa menghancurkan semua yang ingin kamu lindungi."])
    scene.say(intro, lambda: setattr(scene, "menu", Menu(
        "POS RONDA REJOSO", [("Tegur Bapak baik-baik", "tegur"), ("Pergi saja", "pergi"),
                             ("Luapkan amarah pada Bapak", "amarah")], pick, lambda: None,
        ["Bapak sedang judi online dengan uang kirimanmu."])))


def bg_rusak(low, t):
    """Rumah keluarga porak-poranda malam hari, lampu polisi berkedip."""
    for y in range(H):
        k = y / H
        pygame.draw.line(low, (int(20 + 20 * k), int(22 + 16 * k), int(40 + 20 * k)), (0, y), (W, y))
    pygame.draw.rect(low, (60, 54, 50), (0, 120, W, H - 120))
    pygame.draw.rect(low, (120, 100, 80), (110, 56, 120, 64))
    pygame.draw.polygon(low, (90, 44, 40), [(100, 58), (170, 26), (240, 58)])
    pygame.draw.polygon(low, (20, 18, 24), [(150, 26), (176, 30), (164, 46)])               # atap jebol
    for wx in (124, 202):                                                                   # jendela pecah
        pygame.draw.rect(low, (30, 30, 40), (wx, 74, 22, 18))
        pygame.draw.line(low, (170, 190, 210), (wx, 74), (wx + 22, 92))
        pygame.draw.line(low, (170, 190, 210), (wx + 22, 74), (wx + 6, 92))
    pygame.draw.rect(low, (40, 30, 24), (160, 84, 22, 36))                                  # pintu roboh
    pygame.draw.polygon(low, (90, 64, 44), [(160, 120), (190, 112), (196, 122), (166, 128)])
    for k in range(9):                                                                      # barang berserakan
        x = 40 + (k * 37) % 250
        pygame.draw.rect(low, [(150, 110, 70), (200, 200, 190), (120, 60, 50)][k % 3], (x, 130 + (k * 7) % 30, 10, 6))
    for x in range(0, W, 26):                                                               # garis polisi
        pygame.draw.line(low, (250, 210, 40) if (x // 26) % 2 else (30, 30, 30), (x, 112), (x + 26, 110), 2)
    on = (t // 10) % 2
    glow = pygame.Surface((W, H), pygame.SRCALPHA)
    glow.fill((220, 40, 40, 40) if on else (40, 80, 240, 40))
    low.blit(glow, (0, 0))
    pygame.draw.rect(low, (230, 230, 236), (250, 128, 54, 20))                              # mobil polisi
    pygame.draw.rect(low, (30, 30, 34), (250, 140, 54, 6))
    pygame.draw.rect(low, (240, 60, 60) if on else (60, 100, 250), (268, 122, 8, 6))
    pygame.draw.rect(low, (60, 100, 250) if on else (240, 60, 60), (278, 122, 8, 6))


def bg_penjara(low, t):
    low.fill((52, 54, 60))
    pygame.draw.rect(low, (70, 72, 78), (0, 120, W, 60))
    pygame.draw.rect(low, (120, 140, 160), (240, 30, 40, 26))                               # jendela kecil
    for x in range(244, 280, 8):
        pygame.draw.line(low, (40, 40, 46), (x, 30), (x, 56), 2)
    pygame.draw.polygon(low, (110, 130, 150), [(240, 56), (280, 56), (300, 120), (220, 120)])
    for x in range(10, W, 22):                                                              # jeruji
        pygame.draw.rect(low, (30, 30, 36), (x, 0, 5, H))
    pygame.draw.rect(low, (30, 30, 36), (0, 20, W, 5))


scenes.BACKGROUNDS["rusak"] = bg_rusak
scenes.BACKGROUNDS["penjara"] = bg_penjara


def darah(scene):
    """Ending 'Darah di Pos Ronda' (tanpa detail kekerasan; fokus ke akibatnya)."""
    st = scene.st
    g = scene.game
    lines = [
        ("ronda", "", "Malam itu di Pos Ronda Rejoso. Asap rokok, lampu redup, dan suara notifikasi judi online."),
        ("ronda", "Bapak", "[marah]Apa?! Mau sok jadi orang suci kamu? Bapak yang besarkan kamu!"),
        ("ronda", "{N}", "[marah]SPP Dinda! Obat Ibu! Semua habis ke HP itu, Pak! SEMUANYA!"),
        ("ronda_ribut", "", "Bapak mendorongmu keras. Amarah yang ditahan bertahun-tahun meledak dalam satu malam."),
        ("ronda_ribut", "", "Teriakan. Dorongan. Benturan..."),
        ("ronda_sunyi", "", "...lalu sunyi. Bapak tergeletak di tanah depan pos ronda. Tidak bergerak lagi."),
        ("ronda_sunyi", "", "HP-nya masih menyala di tanah: 'Coba lagi, bonus menanti!'"),
        ("ronda_sunyi", "{N}", "[kaget]Pak...? Pak, bangun... Pak! Aku nggak bermaksud... aku nggak..."),
        ("rusak", "", "Sirene. Lampu biru-merah memantul di dinding rumah-rumah Rejoso. Warga berkerumun."),
        ("rusak", "Polisi", "Saudara {N}, Anda kami amankan. Ikut kami ke kantor polisi."),
        ("rusak", "Ibu", "[nangis]Jangan bawa anakku! Ya Allah... suamiku... anakku... dua-duanya..."),
        ("rusak", "", "Malam itu juga penagih pinjol datang. Mendengar kabar, mereka mengangkut apa saja yang tersisa."),
        ("rusak", "", "Jendela pecah, pintu roboh. Rumah kecil keluarga itu porak-poranda."),
        ("rusak", "Dinda", "[nangis]Kak... kenapa... Sekarang Dinda sama Ibu tinggal di mana..."),
        ("penjara", "", "Rumah tahanan. Di balik jeruji, {N} memandangi gelang manik dari Dinda yang masih melingkar di tangan."),
        ("penjara", "{N}", "[sedih](Aku merantau untuk menyelamatkan keluarga. Pulang-pulang, aku sendiri yang menghancurkannya.)"),
    ]
    body = ("{N} divonis bersalah. Dalam satu malam, Ibu dan Dinda kehilangan suami, kakak, dan rumah. "
            "Amarah yang tidak dikendalikan menghancurkan semua yang ingin kamu lindungi. "
            "Kalau kamu sedang sangat marah pada seseorang: berhenti, pergi dulu, dan bicaralah pada orang yang kamu percaya.")
    import story
    from scenes import DialogScene, EndingScene
    from engine import save_game

    def end():
        g.change(EndingScene(g, False, "Darah di Pos Ronda", story.N(st, body), "darah"))
    st["failed"] = True
    save_game(st)
    d = DialogScene(g, lines, end)
    d.force_track = "drama"
    g.change(d)



def bucin(scene):
    """Ending 'Bucin Sampai Bangkrut': terlalu sering menuruti Rani."""
    st = scene.st
    g = scene.game
    lines = [
        ("kota", "", "Transfer demi transfer. Malam demi malam di karaoke. Pinjol atas namamu. Semuanya demi Rani."),
        ("kota", "HRD", "[normal]Kamu sering telat dan izin mendadak. Mulai hari ini, kontrakmu kami putus."),
        ("kota", "", "Kamu menelepon Rani. Lama tidak diangkat. Lalu sebuah pesan masuk."),
        ("kota", "Rani", "[normal]Maaf ya. Aku capek sama cowok yang nggak punya masa depan. Aku udah sama yang lain."),
        ("kota", "", "Story Rani malam itu: makan malam di hotel bintang lima, bersama lelaki berjam tangan emas."),
        ("desa", "Ibu", "[sedih](telepon) Nak... sudah tiga minggu nggak ada kabar. SPP Dinda nunggak. Kamu baik-baik saja?"),
        ("desa", "{N}", "[sedih](Aku tidak sanggup menjawab. Uangku habis. Utangku menumpuk. Aku malu pulang.)"),
        ("desa", "", "Akhirnya kamu pulang naik kapal, tiket dek paling murah. Tanpa oleh-oleh, tanpa pekerjaan, dengan utang atas namamu."),
    ]
    debt = st.get("debt", 0)
    body = ("{N} menghabiskan uang, waktu, dan pekerjaannya demi menyenangkan Rani, lalu ditinggalkan saat semuanya habis."
            + (f" Utang Rp {debt:,}".replace(",", ".") + " kini atas namanya sendiri." if debt else "")
            + " Sayang itu saling menjaga, bukan saling menguras. Berani berkata 'tidak' juga bentuk menyayangi diri sendiri.")
    import story
    from scenes import DialogScene, EndingScene
    from engine import save_game

    def end():
        g.change(EndingScene(g, False, "Bucin Sampai Bangkrut", story.N(st, body), "bucin"))
    st["failed"] = True
    save_game(st)
    d = DialogScene(g, lines, end)
    d.force_track = "drama"
    g.change(d)



# ------------------------------------------------------------------ latar Pos Ronda malam (ending Darah)
def _ronda_base(low, t, shake=0, lamp_on=True):
    import random as _r
    ox = _r.randint(-shake, shake) if shake else 0
    oy = _r.randint(-shake, shake) if shake else 0
    # langit malam bergradasi + bintang + bulan
    for y in range(H):
        k = y / H
        pygame.draw.line(low, (int(8 + 22 * k), int(10 + 22 * k), int(30 + 30 * k)), (0, y), (W, y))
    for i in range(40):
        x, y = (i * 61 + 7) % W, (i * 23) % 64
        if (t // 25 + i) % 6:
            low.set_at((x, y), (190, 196, 220) if i % 3 else (120, 126, 160))
    mg = pygame.Surface((60, 60), pygame.SRCALPHA)
    for r in range(28, 8, -4):
        pygame.draw.circle(mg, (240, 236, 200, 10), (30, 30), r)
    low.blit(mg, (250, 4))
    pygame.draw.circle(low, (240, 236, 210), (280, 34), 9)
    pygame.draw.circle(low, (210, 206, 180), (283, 31), 3)
    # siluet rumah warga + jendela menyala + pohon kelapa
    for hx, hw_, hh in ((-10, 50, 22), (200, 46, 20), (250, 60, 26)):
        pygame.draw.rect(low, (20, 22, 34), (hx, 104 - hh, hw_, hh))
        pygame.draw.polygon(low, (20, 22, 34), [(hx - 4, 104 - hh), (hx + hw_ // 2, 104 - hh - 12), (hx + hw_ + 4, 104 - hh)])
        pygame.draw.rect(low, (230, 180, 90), (hx + 10, 104 - hh + 6, 6, 5))
    for tx in (36, 232):
        pygame.draw.line(low, (16, 18, 26), (tx, 104), (tx + 4, 62), 2)
        for a in range(6):
            ang = math.radians(200 + a * 28)
            pygame.draw.line(low, (16, 18, 26), (tx + 4, 62), (tx + 4 + math.cos(ang) * 14, 62 + math.sin(ang) * 6 + 4), 2)
    # tanah: jalan tanah + rumput
    pygame.draw.rect(low, (40, 44, 34), (0, 104, W, H - 104))
    pygame.draw.polygon(low, (58, 52, 42), [(0, 150), (W, 140), (W, 164), (0, 172)])
    for i in range(30):
        x, y = (i * 47) % W, 108 + (i * 19) % 30
        pygame.draw.line(low, (60, 74, 46), (x, y), (x - 1, y - 3))
        pygame.draw.line(low, (60, 74, 46), (x + 2, y), (x + 3, y - 3))
    # gardu ronda (bambu & kayu)
    gx = 66 + ox
    gy = oy
    roof = [(gx - 18, 64 + gy), (gx + 74, 42 + gy), (gx + 166, 64 + gy)]
    pygame.draw.polygon(low, (24, 16, 14), [(p[0], p[1] + 2) for p in roof])
    pygame.draw.polygon(low, (110, 54, 40), roof)
    for k in range(1, 6):                                                    # garis genteng
        yy = 44 + k * 4 + gy
        pygame.draw.line(low, (90, 42, 32), (gx - 14 + k * 2, yy + 16 - k * 2), (gx + 162 - k * 2, yy + 16 - k * 2))
    pygame.draw.line(low, (70, 30, 24), (gx - 18, 64 + gy), (gx + 166, 64 + gy), 2)
    for px_ in (gx - 6, gx + 148):                                           # tiang bambu beruas
        pygame.draw.rect(low, (150, 130, 70), (px_, 64 + gy, 6, 62))
        for yy in range(70, 124, 12):
            pygame.draw.line(low, (110, 96, 50), (px_, yy + gy), (px_ + 5, yy + gy))
    pygame.draw.rect(low, (120, 86, 52), (gx - 10, 112 + gy, 170, 7))        # lantai panggung
    for x in range(gx - 10, gx + 160, 10):
        pygame.draw.line(low, (94, 66, 40), (x, 112 + gy), (x, 118 + gy))
    pygame.draw.rect(low, (80, 56, 36), (gx - 10, 119 + gy, 170, 3))
    for px_ in (gx, gx + 70, gx + 140):                                      # kaki panggung
        pygame.draw.rect(low, (70, 50, 32), (px_, 122 + gy, 4, 10))
    # kentongan bertali & kalender
    pygame.draw.line(low, (60, 50, 40), (gx + 18, 64 + gy), (gx + 18, 70 + gy))
    pygame.draw.rect(low, (24, 16, 12), (gx + 13, 69 + gy, 10, 28))
    pygame.draw.rect(low, (150, 104, 60), (gx + 14, 70 + gy, 8, 26))
    pygame.draw.rect(low, (40, 24, 16), (gx + 16, 78 + gy, 4, 8))
    pygame.draw.rect(low, (230, 226, 214), (gx + 128, 74 + gy, 12, 14))
    pygame.draw.rect(low, (200, 50, 50), (gx + 128, 74 + gy, 12, 3))
    # lincak + gelas kopi + asbak + bungkus rokok
    pygame.draw.rect(low, (130, 96, 58), (gx + 92, 104 + gy, 40, 4))
    for px_ in (gx + 94, gx + 128):
        pygame.draw.rect(low, (100, 74, 44), (px_, 108 + gy, 3, 6))
    pygame.draw.rect(low, (210, 220, 230), (gx + 100, 99 + gy, 5, 5))
    pygame.draw.rect(low, (90, 60, 40), (gx + 101, 101 + gy, 3, 3))
    pygame.draw.ellipse(low, (150, 150, 160), (gx + 110, 101 + gy, 8, 3))
    pygame.draw.rect(low, (200, 50, 50), (gx + 120, 100 + gy, 6, 4))
    # bohlam berayun & kerucut cahaya
    sw = math.sin(t / 45) * 4
    bx, by = gx + 74 + sw, 74 + gy
    pygame.draw.line(low, (40, 36, 30), (gx + 74, 60 + gy), (bx, by))
    if lamp_on:
        cone = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.polygon(cone, (255, 214, 140, 34), [(bx, by), (bx - 70, 150), (bx + 70, 150)])
        pygame.draw.polygon(cone, (255, 214, 140, 24), [(bx, by), (bx - 44, 150), (bx + 44, 150)])
        low.blit(cone, (0, 0))
        pygame.draw.circle(low, (255, 236, 180), (int(bx), by + 2), 3)
    else:
        pygame.draw.circle(low, (120, 110, 90), (int(bx), by + 2), 3)
    return ox


def _phone_glow(low, x, y):
    pygame.draw.rect(low, (20, 20, 26), (x - 3, y - 4, 6, 9))
    pygame.draw.rect(low, (120, 200, 255), (x - 2, y - 3, 4, 6))
    g = pygame.Surface((24, 24), pygame.SRCALPHA)
    pygame.draw.circle(g, (120, 200, 255, 40), (12, 12), 11)
    low.blit(g, (x - 12, y - 12))


def bg_ronda(low, t):
    """Malam di Pos Ronda: Bapak merokok sambil main judi online, kamu berdiri di depannya."""
    import data
    import world
    ox = _ronda_base(low, t)
    bapak = world.LOOKS["Bapak"] | {"mood": "marah"}
    sp.draw_person(low, bapak, 150 + ox, 132, "idle", (t // 30) % 2, 1)
    _phone_glow(low, 160 + ox, 106)
    for k in range(4):                                               # asap rokok
        ph = (t + k * 20) % 80
        c = 150 - ph
        pygame.draw.circle(low, (c, c, c + 10), (int(144 + ox + math.sin(ph / 9) * 3), 100 - ph // 2), 1 + ph // 30)
    sp.draw_person(low, data.PLAYER_LOOK | {"mood": "marah"}, 214, 150, "idle", (t // 30) % 2, -1)


def bg_ronda_ribut(low, t):
    """Amarah meledak: dorong-dorongan, garis gerak komik, bintang benturan, kilat merah."""
    import data
    import world
    ox = _ronda_base(low, t, shake=3)
    ph = (t // 9) % 2
    cx, cy = 184, 118
    sl = pygame.Surface((W, H), pygame.SRCALPHA)                     # garis gerak memancar
    for k in range(18):
        a = k * math.pi / 9 + t / 30
        r1, r2 = 30, 120
        pygame.draw.line(sl, (255, 255, 255, 50), (cx + math.cos(a) * r1, cy + math.sin(a) * r1 * 0.6),
                         (cx + math.cos(a) * r2, cy + math.sin(a) * r2 * 0.6), 2)
    low.blit(sl, (0, 0))
    bapak = world.LOOKS["Bapak"] | {"mood": "marah"}
    sp.draw_person(low, bapak, 166 + ox + (6 if ph else 0), 148, "punch" if ph else "hurt", 0, 1)
    sp.draw_person(low, data.PLAYER_LOOK | {"mood": "marah"}, 204 + ox + (6 if ph else 0), 150, "hurt" if ph else "punch", 0, -1)
    star = [(cx + math.cos(i * math.pi / 5) * (12 if i % 2 == 0 else 5), 96 + math.sin(i * math.pi / 5) * (12 if i % 2 == 0 else 5))
            for i in range(10)]
    pygame.draw.polygon(low, (255, 230, 120), star)
    pygame.draw.polygon(low, (240, 120, 60), star, 1)
    if (t // 7) % 4 == 0:
        fl = pygame.Surface((W, H), pygame.SRCALPHA)
        fl.fill((200, 30, 30, 60))
        low.blit(fl, (0, 0))


def bg_ronda_sunyi(low, t):
    """Sunyi: siluet Bapak tergeletak, sandal & peci terlepas, HP masih menyala; kamu terpaku."""
    import data
    _ronda_base(low, t)
    dim = pygame.Surface((W, H), pygame.SRCALPHA)
    dim.fill((0, 0, 24, 110))
    low.blit(dim, (0, 0))
    # siluet tergeletak (tanpa wajah/detail)
    sil = (18, 18, 26)
    sh = pygame.Surface((W, H), pygame.SRCALPHA)                     # bayangan di tanah
    pygame.draw.ellipse(sh, (0, 0, 0, 90), (104, 118, 80, 9))
    low.blit(sh, (0, 0))
    pygame.draw.ellipse(low, sil, (120, 113, 44, 9))                 # badan
    pygame.draw.circle(low, sil, (116, 117), 5)                      # kepala
    pygame.draw.line(low, sil, (162, 117), (178, 121), 3)            # kaki
    pygame.draw.line(low, sil, (164, 115), (180, 117), 3)
    pygame.draw.line(low, sil, (130, 118), (140, 123), 2)            # tangan terkulai
    pygame.draw.line(low, (70, 70, 92), (121, 113), (162, 113))      # tepi diterpa cahaya lampu
    # sandal & peci terlepas, HP masih menyala di tanah
    pygame.draw.ellipse(low, (90, 70, 50), (186, 121, 7, 3))
    pygame.draw.ellipse(low, (90, 70, 50), (196, 124, 7, 3))
    pygame.draw.ellipse(low, (24, 24, 30), (100, 119, 10, 5))
    pygame.draw.rect(low, (20, 20, 26), (145, 122, 7, 3))
    pygame.draw.rect(low, (120, 200, 255), (146, 122, 5, 2))
    g = pygame.Surface((20, 10), pygame.SRCALPHA)
    pygame.draw.ellipse(g, (120, 200, 255, 50), (0, 0, 20, 10))
    low.blit(g, (139, 118))
    sp.draw_person(low, data.PLAYER_LOOK | {"mood": "takut"}, 230, 152, "idle", 0, -1)


scenes.BACKGROUNDS["ronda"] = bg_ronda
scenes.BACKGROUNDS["ronda_ribut"] = bg_ronda_ribut
scenes.BACKGROUNDS["ronda_sunyi"] = bg_ronda_sunyi
