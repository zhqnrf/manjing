import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island
G = main.Game()
for cid, bid in [("desa", "terminal_desa"), ("nusa", "dermaga_nusa"), ("nusa", "nelayan"), ("nusa", "homestay")]:
    G.state = engine.new_state("Budi", 1, 1); G.state.update(city=cid, slot=1, mq=5)
    isl = island.get_island(); b = isl.building_by_id(bid)
    if "door" in b:
        dx, dy = b["door"]; G.state["pos"] = [dx * 16 + 8, (dy + 1) * 16 + 12]
    else:
        G.state["pos"] = [b["x"] * 16 + b["w"] * 8, (b["y"] + b["h"]) * 16 + 4]
    G.change(city.CityScene(G))
    for _ in range(25): G.step([])
    pygame.image.save(G.screen, os.path.join(HERE, "shots", f"isl2_{bid}.png"))
G.scene.bigmap = island.BigIslandMap(G.scene)
for _ in range(10): G.step([])
pygame.image.save(G.screen, os.path.join(HERE, "shots", "isl2_bigmap.png"))
print("ok")
