"""Lembar latar tempat: tiap obrolan tampil di tempat kejadiannya, lengkap dengan lawan bicara; plus layar ending."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, akhir  # noqa
G = main.Game()
G.state = engine.new_state("Yudi", 1, 1)
G.state["stats"].update(kerja=12, menang=3, lamar=1, jalan=18)
out = os.path.join(HERE, "shots")
SAMPLES = [
    ("kedai", "Laras", "[senyum]...Kamu tahu itu satu-satunya janji yang aku butuhin? Iya. Aku mau."),
    ("masjid", "Ibu", "(menangis tersedu-sedu) Anak Ibu... anak Ibu sudah menikah..."),
    ("kantor", "HRD", "Mohon maaf, kontrak Anda tidak kami perpanjang."),
    ("kos", "Ibu", "[sedih](telepon) Nak... sudah tiga minggu nggak ada kabar."),
    ("kapal", "", "Akhirnya kamu pulang naik kapal, tiket dek paling murah."),
    ("gedung", "Rani", "[ketawa]Makasih, Sayang! Semua orang bilang pestaku paling mewah tahun ini!"),
    ("rumah_baru", "Laras", "Selamat datang di rumah kita, Sayang. Kecil, tapi punya kita sendiri."),
    ("juragan", "Dinda", "[sedih](berbisik di dapur) Kak... Kakak bahagia?"),
    ("kontrakan", "Bu Wati", "Nak, Ibu nggak minta mahar mahal."),
    ("rs", "Ibu", "[nangis]Sssh. Ibu nggak butuh uang. Dari dulu Ibu cuma butuh kamu pulang."),
    ("makam", "Dinda", "[nangis]Kakak bohong... katanya pasti pulang."),
    ("rusak", "Polisi", "Saudara {N}, Anda kami amankan. Ikut kami ke kantor polisi."),
    ("penjara", "{N}", "[sedih](Pulang-pulang, aku sendiri yang menghancurkannya.)"),
]
for part in range(0, len(SAMPLES), 6):
    sheet = pygame.Surface((1280, 1080))
    for i, ln in enumerate(SAMPLES[part:part + 6]):
        G.change(scenes.DialogScene(G, [ln], lambda: None))
        for _ in range(50):
            G.step([])
        G.scene.chars = 999
        for _ in range(3):
            G.step([])
        sheet.blit(pygame.transform.smoothscale(G.screen, (640, 360)), ((i % 2) * 640, (i // 2) * 360))
    pygame.image.save(sheet, os.path.join(out, f"tempat_{part // 6}.png"))
for name, args in (("ending_kampung", (False, "Pulang Kampung", "Cerita profil ini sudah tamat. Mulai ulang untuk mencoba jalan lain.", None, True)),
                   ("ending_rumah", (True, "Rumah Impian", "Yudi keluar dari lingkaran utang, menikahi Laras, dan membangun rumah sendiri.", "rumah", False)),
                   ("ending_darah", (False, "Darah di Pos Ronda", "Yudi divonis bersalah. Dalam satu malam, Ibu dan Dinda kehilangan suami, kakak, dan rumah.", "darah", True))):
    G.state = engine.new_state("Yudi", 1, 1)
    G.state["stats"].update(kerja=12, menang=3, lamar=1, jalan=18)
    G.change(scenes.EndingScene(G, *args[:4], view=args[4]))
    for _ in range(90):
        G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"{name}.png"))
print("tempat ok")
