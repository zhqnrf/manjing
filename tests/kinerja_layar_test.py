"""Angka kinerja di layar (HP): FPS, rincian per bagian, dan profil otomatis saat frame lambat."""
import os, sys, tempfile, time
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["MANJING_SENTUH"] = "1"
log = os.path.join(tempfile.mkdtemp(), "log.txt"); os.environ["MANJING_LOG"] = log
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island  # noqa
G = main.Game()
G.settings["fps"] = True
st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", slot=0, mq=7, day=6, energy=100)
st["flags"].update(copet=True, merantau=True)
G.state = st
G.change(island.IslandScene(G))


def frame():
    G.profil_otomatis(True)
    t0 = time.perf_counter()
    G.step([])
    t1 = time.perf_counter()
    G.profil_otomatis(False)
    G.layar_kinerja(t1 - t0)


for _ in range(30):
    frame()
G.scene.talk = None
assert G._kin["surf"] is not None
G._kin["rata"] = 120                       # pura-pura lambat seperti di HP
for _ in range(45):
    frame()
teks = G._profil_teks
print("\n".join(teks))
assert teks[0].startswith("terberat di IslandScene") and len(teks) == 19 and any(b.startswith("tampil: ") for b in teks), teks
assert "PROFIL" in open(log).read()
G._kin["mulai"] -= 2
frame()
pygame.image.save(G.screen, os.path.join(HERE, "shots", "kinerja_layar.png"))
print("kinerja layar ok")
