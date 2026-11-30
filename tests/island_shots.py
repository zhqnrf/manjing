import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island
G = main.Game()
for cid, bid, slot in [("desa", "rumah", 0), ("bandung", "warung_bdg", 1), ("jakarta", "mal", 3), ("surabaya", "pelabuhan", 2)]:
    G.state = engine.new_state("Budi", 1, 1); G.state.update(city=cid, slot=slot, mq=5)
    isl = island.get_island(); b = isl.building_by_id(bid)
    dx, dy = b["door"]; G.state["pos"] = [dx * 16 + 8, (dy + 1) * 16 + 12]
    G.change(city.CityScene(G))
    for _ in range(25): G.step([])
    pygame.image.save(G.screen, os.path.join(HERE, "shots", f"isl_{cid}.png"))
print("ok", type(G.scene).__name__)
