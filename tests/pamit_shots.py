"""Adegan pamit di Pelabuhan Rejoso: Ibu, Dinda, lalu Bapak tampil di dermaga."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, kisah
G = main.Game()
isl = island.get_island()
x, y = isl.spawn_for("desa", ("kapal",))
G.state = engine.new_state("Budi", 1, 1); G.state.update(city="desa", slot=0, mq=2, pos=[x, y], money=226000)
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
done = []
m0 = G.state["money"]
kisah.pamitan(G.scene, lambda: done.append(1))
out = os.path.join(HERE, "shots"); os.makedirs(out, exist_ok=True)
ev = lambda: [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r", scancode=0)]
n = 0
for k in range(40):
    for _ in range(70): G.step([])
    if getattr(G.scene, "talk", None) is None: break
    i = G.scene.talk["i"]
    if i in (1, 4, 12, 13, 18, 20):
        pygame.image.save(G.screen, os.path.join(out, f"pamit_{i:02d}.png")); n += 1
    G.step(ev()); G.step(ev())
print("done", done, "uang +", G.state["money"] - m0, "scene", type(G.scene).__name__, "shots", n)
assert done and G.state["money"] - m0 == 20000
