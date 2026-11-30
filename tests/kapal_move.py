"""Tiba lewat kapal di tiap pelabuhan: pemain harus bisa jalan & menekan E."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island
G = main.Game()
isl = island.get_island()
for cid in ("surabaya", "jakarta", "nusa", "desa"):
    x, y = isl.spawn_for(cid, ("kapal",))
    assert not isl.solid_px(x, y), (cid, "spawn di tempat padat")
    free = [k for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            for k in [next((j for j in range(1, 40) if isl.solid_px(x + dx * j, y + dy * j)), 40)]]
    G.state = engine.new_state("Budi", 1, 1); G.state.update(city=cid, slot=1, mq=5, pos=[x, y])
    G.state["flags"].update(copet=True, visit_jkt=True, visit_nusa=True, merantau=True, pamitan=True)
    G.change(city.CityScene(G))
    for _ in range(20): G.step([])
    G.scene.talk = None
    near = G.scene.near()
    print(cid, "bebas px kanan/kiri/bawah/atas:", free, "dekat:", near and near["id"])
    assert max(free) > 16 and near and near["type"] == "kapal", cid
print("kapal ok")
