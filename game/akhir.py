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
        ("desa", "Bapak", "[marah]Apa?! Mau sok jadi orang suci kamu? Bapak yang besarkan kamu! (mendorongmu keras)"),
        ("desa", "{N}", "[marah]SPP Dinda! Obat Ibu! Semua habis ke HP itu, Pak! SEMUANYA!"),
        ("desa", "", "Amarah yang ditahan bertahun-tahun meledak dalam satu malam. Teriakan, benturan... lalu sunyi."),
        ("desa", "", "Bapak tergeletak di lantai pos ronda. Tidak bergerak lagi. HP-nya masih berbunyi: 'Coba lagi, bonus menanti!'"),
        ("desa", "{N}", "[kaget]Pak...? Pak, bangun... Pak! Aku nggak bermaksud... aku nggak..."),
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
