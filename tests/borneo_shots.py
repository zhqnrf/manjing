"""Pulau Kalimantan: Balikpapan & Samarinda tergambar, bisa dijangkau, bangunan baru bisa dipakai."""
import os, sys, tempfile, time
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, world
t0 = time.time()
G = main.Game()
isl = island.get_island()
print("pulau dibuat", round(time.time() - t0, 2), "dtk")
out = os.path.join(HERE, "shots"); os.makedirs(out, exist_ok=True)
for cid in ("balikpapan", "samarinda"):
    bs = [b for b in isl.buildings if b["city"] == cid]
    print(cid, len(bs), "bangunan")
    for b in bs:
        dx, dy = b["door"]
        px, py = isl.free_near(dx * 16 + 8, (dy + 1) * 16 + 10)
        assert not isl.solid_px(px, py), b["b"]["id"]
for cid, bid in (("balikpapan", "tambang_bpp"), ("balikpapan", "bengkel_bpp"), ("balikpapan", "klinik_bpp"),
                 ("samarinda", "sawit"), ("balikpapan", "semayang"), ("samarinda", "mahakam")):
    b = isl.building_by_id(bid)
    dx, dy = b["door"]
    x, y = isl.free_near(dx * 16 + 8, (dy + 2) * 16 + 4)
    G.state = engine.new_state("Budi", 1, 1); G.state.update(city=cid, slot=0, mq=6, pos=[x, y], money=300000)
    G.state["flags"].update(copet=True, visit_bpp=True, visit_smd=True, merantau=True, pamitan=True)
    G.change(city.CityScene(G))
    for _ in range(40): G.step([])
    G.scene.talk = None
    for _ in range(5): G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"borneo_{bid}.png"))
    nb = G.scene.near()
    print(bid, "dekat:", nb and nb["id"])
    if nb and nb["id"] == bid and b["type"] not in ("kapal", "nelayan"):
        getattr(G.scene, "at_" + b["type"])(nb)
        for _ in range(60): G.step([])
        print("  ->", type(G.scene).__name__, "menu" if getattr(G.scene, "menu", None) else "", "talk" if getattr(G.scene, "talk", None) else "")
        pygame.image.save(G.screen, os.path.join(out, f"borneo_{bid}_act.png"))
# peta besar
G.state = engine.new_state("Budi", 1, 1); G.state.update(city="balikpapan", slot=1, mq=6)
G.state["flags"].update(copet=True, visit_bpp=True)
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
G.scene.bigmap = island.BigIslandMap(G.scene)
for _ in range(5): G.step([])
pygame.image.save(G.screen, os.path.join(out, "borneo_peta.png"))
print("rute", world.route("balikpapan", "samarinda"), world.route("desa", "balikpapan", True))
