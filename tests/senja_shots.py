"""Pergantian hari: senja -> malam -> fajar, dan pemandangan saat profil dibuka."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, senja
G = main.Game()
out = os.path.join(HERE, "shots")
G.state = engine.new_state("Budi", 1, 1); G.state.update(city="desa", slot=3, mq=1)
G.change(city.CityScene(G))
for _ in range(10): G.step([])
G.scene.talk = None
G.scene.sleep(0, 100, "rumah")
for _ in range(3): G.step([])
assert type(G.scene).__name__ == "SkyScene", type(G.scene).__name__
for t in (60, 150, 230, 330, 420, 500):
    while G.scene.t < t and type(G.scene).__name__ == "SkyScene":
        G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"senja_{t}.png"))
for _ in range(200): G.step([])
print("setelah:", type(G.scene).__name__, G.state["day"])
assert type(G.scene).__name__ == "ResultScene"
# buka profil (pagi)
G.state["slot"] = 0
G.change(senja.SkyScene(G, lambda: G.change(city.CityScene(G)), "buka"))
for _ in range(90): G.step([])
pygame.image.save(G.screen, os.path.join(out, "senja_buka.png"))
for _ in range(200): G.step([])
print("buka ->", type(G.scene).__name__)
assert type(G.scene).__name__ == "IslandScene"
print("senja ok")
