"""Lembar kontrol visual: satu baris dialog per adegan penting, ekspresi + latar + teks harus selaras."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, akhir  # noqa
G = main.Game()
G.state = engine.new_state("Yudi", 1, 1)
out = os.path.join(HERE, "shots")
SAMPLES = {
    "a": [
        ("rumah", "Bapak", "[marah]Jangan kurang ajar! Bapak yang besarkan kamu!"),
        ("rumah", "Ibu", "[sedih]Maafkan Bapakmu, Nak... dia dulu tidak begitu."),
        ("desa", "Ibu", "[ketawa]Ibu mau jadi nenek! Nanti Ibu yang ajari Laras bikin bubur bayi!"),
        ("desa", "Dinda", "[ketawa]Foto keluarga! Ayo semua merapat!"),
        ("kota", "Laras", "[senyum]...Kamu tahu itu satu-satunya janji yang aku butuhin? Iya. Aku mau."),
        ("kota", "Rani", "[marah]Kamu nggak sayang aku! Kalau aku kenapa-kenapa gimana?!"),
    ],
    "b": [
        ("rs", "Ibu", "[nangis]Sssh. Ibu nggak butuh uang. Dari dulu Ibu cuma butuh kamu pulang."),
        ("layat", "Ustadz Hasan", "[sedih]Innalillahi wa inna ilaihi raji'un."),
        ("makam", "Bayu", "[nangis]Baksonya belum kamu bayar... Aku tunggu, bro."),
        ("ronda", "Bapak", "[marah]Apa?! Mau sok jadi orang suci kamu?"),
        ("rusak", "Polisi", "Saudara {N}, Anda kami amankan. Ikut kami ke kantor polisi."),
        ("penjara", "{N}", "[sedih](Pulang-pulang, aku sendiri yang menghancurkannya.)"),
    ],
}
for key, lines in SAMPLES.items():
    sheet = pygame.Surface((1280, 1080))
    for i, ln in enumerate(lines):
        d = scenes.DialogScene(G, [ln], lambda: None)
        G.change(d)
        for _ in range(50):
            G.step([])
        G.scene.chars = 999
        for _ in range(3):
            G.step([])
        sheet.blit(pygame.transform.smoothscale(G.screen, (640, 360)), ((i % 2) * 640, (i // 2) * 360))
    pygame.image.save(sheet, os.path.join(out, f"sheet_{key}.png"))
print("sheet ok")
