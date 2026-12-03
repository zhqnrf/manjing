"""Melamar kerja dengan badan bau ditolak HRD; GPS menyuruh mandi dulu; setelah mandi boleh wawancara."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, world  # noqa
G = main.Game()


def siap(bersih):
    st = engine.new_state("Yudi", 1, 1)
    st.update(city="bandung", slot=0, mq=7, day=6, bersih=bersih, energy=100, skill=10, rep=10, cv=True)
    st["flags"].update(copet=True, merantau=True)
    G.state = st
    G.change(city.CityScene(G))
    G.step([])
    sc = G.scene
    sc.talk = None
    return st, sc


karir = next(b for b in world.CITIES["bandung"]["buildings"] if b["type"] == "karir")

# 1 bau: menu memperingatkan, memilih lowongan langsung ditolak tanpa wawancara
st, sc = siap(20)
sc.at_karir(karir)
assert sc.menu and any("bau" in s.lower() for s in sc.menu.info), sc.menu.info
v = sc.menu.options[0][1]
sc.menu.on_pick(v)
for _ in range(3):
    G.step([])
assert type(G.scene).__name__ != "InterviewScene", type(G.scene).__name__
assert st["flags"].get("lamar_" + v) == st["day"]
assert st["energy"] == 100 and st["slot"] == 0, (st["energy"], st["slot"])
print("1 bau: lamaran ditolak, energi & waktu tidak terpakai: ok")

# 2 bersih: lanjut wawancara
st, sc = siap(100)
sc.at_karir(karir)
assert not any("bau" in s.lower() for s in sc.menu.info)
sc.menu.on_pick(sc.menu.options[0][1])
for _ in range(3):
    G.step([])
assert type(G.scene).__name__ == "InterviewScene", type(G.scene).__name__
print("2 bersih: lanjut wawancara: ok")

# 3 GPS: tujuan melamar + bau -> mandi dulu
G.state = None
st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", slot=0, mq=7, day=6, bersih=20, energy=100, skill=3, rep=3, cv=True, money=200000)
st["flags"].update(copet=True, merantau=True)
G.state = st
G.change(island.IslandScene(G))
G.step([])
sc = G.scene
tb, lab = island.target_info(sc)
assert tb is None or "mandi" not in lab.lower() or tb["type"] in ("rumah", "kos", "masjid"), lab
tb2, lab2 = island.need_bath(sc, karir and next(b for b in sc.isl.buildings if b["b"]["id"] == karir["id"]),
                             "Pusat Karir")
assert tb2["type"] in ("rumah", "kos", "masjid") and "mandi" in lab2.lower(), lab2
st["bersih"] = 100
tb3, lab3 = island.need_bath(sc, next(b for b in sc.isl.buildings if b["b"]["id"] == karir["id"]), "Pusat Karir")
assert tb3["type"] == "karir", lab3
print("3 GPS: bau -> mandi dulu, bersih -> ke Pusat Karir: ok")
print("bau lamar ok")
