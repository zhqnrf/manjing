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
        ("makam", "", "Desa Rejoso. Gerimis membasahi tanah merah yang masih baru."),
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
