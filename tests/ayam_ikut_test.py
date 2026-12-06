"""Pengaturan 'Ayam jago ikut jalan': mati -> ayam tidak digambar mengekor; nyala -> ayam ikut lagi."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["MANJING_SENTUH"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island, ayam, scenes  # noqa
G = main.Game()
assert G.settings.get("ayam_ikut") is True
st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", slot=0, mq=7, day=6, energy=100)
st["flags"].update(copet=True, merantau=True)
G.state = st
ayam.beli(st, ayam.JENIS[0]["id"], "Jalu")
G.change(island.IslandScene(G))
for _ in range(30):
    G.step([])
G.scene.talk = None
view = pygame.Surface((640, 360))
assert ayam.ikut(G.scene, view, 0, 0, 1) is not None
G.settings["ayam_ikut"] = False
for _ in range(3):
    G.step([])
assert ayam.ikut(G.scene, view, 0, 0, 1) is None
pygame.image.save(G.screen, os.path.join(HERE, "shots", "ayam_dirumah.png"))
G.settings["ayam_ikut"] = True
assert ayam.ikut(G.scene, view, 0, 0, 1) is not None
print("1 ayam ikut / di rumah sesuai pengaturan: ok")
G.change(scenes.SettingsScene(G))
for _ in range(3):
    G.step([])
assert "ayam_ikut" in [r[0] for r in G.scene.ROWS]
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
while G.scene.ROWS[G.scene.i][0] != "ayam_ikut":
    G.step(kd(pygame.K_DOWN)); G.step([])
G.step(kd(pygame.K_RETURN)); G.step([])
assert G.settings.get("ayam_ikut") is False, G.settings.get("ayam_ikut")
pygame.image.save(G.screen, os.path.join(HERE, "shots", "pengaturan_ayam.png"))
print("2 baris Pengaturan mengubah pilihan: ok")
print("ayam ikut ok")
