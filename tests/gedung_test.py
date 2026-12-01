"""Gedung perusahaan & rumah sakit: ada di peta, pintu bisa didatangi, tidak menabrak air/district lain."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, world, saga
G = main.Game()
isl = island.get_island()
bad = []
for b in isl.buildings:
    x0, y0, w, h = island.DISTRICTS[b["city"]]
    if b["type"] in island.PORT_TYPES:
        continue
    if not (x0 <= b["x"] and b["x"] + b["w"] <= x0 + w + 1 and y0 <= b["y"] and b["y"] + b["h"] <= y0 + h + 2):
        bad.append((b["b"]["id"], "keluar district", (b["x"], b["y"], b["w"], b["h"]), (x0, y0, w, h)))
    for yy in range(b["y"], b["y"] + b["h"]):
        for xx in range(b["x"], b["x"] + b["w"]):
            if isl.g[yy][xx] == island.WATER:
                bad.append((b["b"]["id"], "air", xx, yy)); break
    dx, dy = b["door"]
    if isl.solid_px(dx * 16 + 8, (dy + 1) * 16 + 10):
        p = isl.free_near(dx * 16 + 8, (dy + 1) * 16 + 10)
        if abs(p[0] - (dx * 16 + 8)) > 40 or abs(p[1] - ((dy + 1) * 16 + 10)) > 40:
            bad.append((b["b"]["id"], "pintu terhalang"))
for x in bad[:20]: print(x)
ids = {b["b"]["id"] for b in isl.buildings}
for cid in world.COMPANIES:
    assert "kantor_" + cid in ids, cid
for r in ("rs_jkt", "rs_bdg", "rs_sby", "puskesmas_desa"):
    assert r in ids, r
st = engine.new_state("Yudi", 1, 1); st.update(job="barista", city="bandung")
print("kantor barista:", saga.job_building(st))
assert saga.job_building(st) == ("bandung", "kantor_barista")
print("gedung ok" if not bad else f"MASALAH {len(bad)}")
