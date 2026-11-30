import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, world
G = main.Game()
for cid, x, slot in [("desa", 150, 0), ("desa", 700, 2), ("bandung", 300, 1), ("bandung", 1150, 3),
                     ("jakarta", 900, 1), ("jakarta", 1400, 3), ("surabaya", 600, 0), ("surabaya", 1300, 2)]:
    G.state = engine.new_state("Budi", 1, 1)
    G.state.update(city=cid, x=x, slot=slot, mq=5)
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    pygame.image.save(G.screen, os.path.join(HERE, "shots", f"c_{cid}_{x}.png"))
print("ok")
