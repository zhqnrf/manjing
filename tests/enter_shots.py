import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island
G = main.Game()
isl = island.get_island()
def run(n, ev=None):
    for i in range(n): G.step(ev if (ev and i == 0) else [])
def save(n): pygame.image.save(G.screen, os.path.join(HERE, "shots", f"in_{n}.png"))
def at(cid, bid, slot=1, below=1.0):
    G.state = engine.new_state("Budi", 1, 1); G.state.update(city=cid, slot=slot, mq=1)
    G.state["flags"].update(copet=True, visit_jkt=True, pamitan=True)
    b = isl.building_by_id(bid)
    dx, dy = b["door"]
    G.state["pos"] = [dx * 16 + 8, (dy + 1) * 16 + 12] if "door" in b and b["type"] not in island.PORT_TYPES + ("sawah",) else [b["x"] * 16 + b["w"] * 8, (b["y"] + b["h"]) * 16 + 30]
    G.change(city.CityScene(G)); run(20); G.scene.talk = None
for k in (0, 35, 45, 52):
    at("desa", "sawah"); run(k + 1); save(f"sawah_{k}")
at("desa", "rumah"); run(30); save("rumah_ibu_sapu")
E = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, unicode="e", mod=0, scancode=0)]
at("desa", "rumah"); run(1, E); run(14); save("enter_14"); run(14); save("enter_28"); run(20); save("inside_rumah")
for bid in ("warung_desa", "kos_bdg", "karir_bdg", "masjid_desa", "balai", "pasar"):
    b = isl.building_by_id(bid)
    if not b:
        print("tidak ada", bid); continue
    at(b["city"], bid); run(1, E); run(60); save("inside_" + bid)
print("ok")
