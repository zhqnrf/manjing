"""Alat diagnosa (angka FPS & pengukur) yang error tidak boleh menutup game: error tampil di layar & log."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
log = os.path.join(tempfile.mkdtemp(), "log.txt"); os.environ["MANJING_LOG"] = log
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, scenes  # noqa
G = main.Game()
G.settings["fps"] = True
G.change(scenes.TitleScene(G))
for _ in range(5):
    G.step([])


def rusak(*a):
    raise ValueError("uji rusak")


rusak.__name__ = "layar_kinerja"
for _ in range(3):
    G.aman(rusak, 0.01)
assert G._profil_teks[0].startswith("pengukur error"), G._profil_teks
assert any("uji rusak" in b for b in G._profil_teks), G._profil_teks
isi = open(log).read()
assert isi.count("ERROR PENGUKUR") == 1, isi
G.aman(G.layar_kinerja, 0.01)                    # yang normal tetap jalan
print("kinerja aman ok")
