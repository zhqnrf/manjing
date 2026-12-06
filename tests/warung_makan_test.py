"""Warung tiap kota: menu makan & ngopi (harga per kota, energi naik, maks 2x sehari), ngobrol dengan pengunjung
khas kota (adegan kafe, cerita bergiliran), tetap bisa jaga warung (kerja) dan menu ayam."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island, world, warung_makan as wm  # noqa
OUT = os.path.join(HERE, "shots")
G = main.Game()
ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)


def nama():
    return type(G.next_scene or G.scene).__name__


def ke_peta(kota):
    st = G.state
    st["city"] = kota
    G.change(island.IslandScene(G))
    for _ in range(15):
        G.step([])
    G.scene.talk = None
    return G.scene


def warung(kota):
    return next(b for b in world.CITIES[kota]["buildings"] if b["type"] == "warung")


st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", slot=0, day=4, money=200000, energy=50)
G.state = st

# 1 semua kota: warung punya menu makan, ngobrol, kerja; pengunjung 3 orang punya look
for kota in wm.PENGUNJUNG:
    sc = ke_peta(kota)
    sc.at_warung(warung(kota))
    ids = [o[1] for o in sc.menu.options]
    assert ids[:3] == ["makan", "ngobrol", "kerja"] and ids[-1] is None, (kota, ids)
    assert len(wm.PENGUNJUNG[kota]) == 3 and all(n in world.LOOKS for n, _, _ in wm.PENGUNJUNG[kota])
    sc.menu = None
print("1 warung di 7 kota: makan, ngobrol, kerja: ok")

# 2 makan & ngopi: harga kota, energi naik, maks 2x sehari
sc = ke_peta("jakarta")
sc.at_warung(warung("jakarta"))
sc.menu.on_pick("makan")
assert sc.menu.title == "MAKAN & NGOPI", sc.menu.title
item = sc.menu.options[0][1]
it = next(i for i in __import__("menu_warung").MENUS["warung_jkt"][2] if i[0] == item)
h = wm.harga(st, it)
m0, e0 = st["money"], st["energy"]
sc.menu.on_pick(item)
assert st["money"] == m0 - h and st["energy"] == e0 + wm.ENERGI[wm.jenis(it)], (st["money"], st["energy"])
assert wm.harga(st, ("Es Teh", "gelas")) > wm.harga(dict(st, city="desa"), ("Es Teh", "gelas"))
sc.at_warung(warung("jakarta")); sc.menu.on_pick("makan"); sc.menu.on_pick(sc.menu.options[3][1])
sc.at_warung(warung("jakarta"))
assert not sc.menu.options[0][2], sc.menu.options[0]                       # jatah 2x habis
sc.menu = None
st["day"] += 1
sc.at_warung(warung("jakarta"))
assert sc.menu.options[0][2]
sc.menu = None
print("2 makan & ngopi: harga Jakarta > Rejoso, energi naik, maks 2x sehari: ok")

# 3 ngobrol: adegan kafe dengan pengunjung, energi +3 sekali sehari, cerita bergiliran
sc = ke_peta("surabaya")
e0 = st["energy"]
sc.at_warung(warung("surabaya"))
sc.menu.on_pick("ngobrol")
for _ in range(3):
    G.step([])
assert nama() == "DialogScene", nama()
d = G.next_scene or G.scene
pertama = wm.PENGUNJUNG["surabaya"][0][0]
assert pertama in d.acts[0]["tokoh"], d.acts[0]
for _ in range(8):
    G.step([])
pygame.image.save(G.screen, os.path.join(OUT, "warung_ngobrol.png"))
for _ in range(300):
    if nama() != "DialogScene":
        break
    if hasattr(G.scene, "chars"):
        G.scene.chars = 999
    G.step([ENTER]); G.step([])
assert nama() == "IslandScene", nama()
assert st["energy"] == min(100, e0 + 3), (st["energy"], e0)
sc = G.scene; sc.talk = None
sc.at_warung(warung("surabaya")); sc.menu.on_pick("ngobrol")
for _ in range(3):
    G.step([])
d = G.next_scene or G.scene
assert wm.PENGUNJUNG["surabaya"][1][0] in d.acts[0]["tokoh"]          # giliran pengunjung berikutnya
print("3 ngobrol pengunjung: adegan kafe, energi +3, bergiliran: ok")

# 4 kerja tetap bisa
for _ in range(300):
    if nama() != "DialogScene":
        break
    if hasattr(G.scene, "chars"):
        G.scene.chars = 999
    G.step([ENTER]); G.step([])
sc = G.scene; sc.talk = None
st["energy"] = 80
sc.at_warung(warung("surabaya"))
sc.menu.on_pick("kerja")
for _ in range(200):
    if sc.talk:
        sc.talk["chars"] = 999; G.step([ENTER]); G.step([])
    else:
        break
for _ in range(4):
    G.step([])
assert nama() == "WarungScene", nama()
print("4 jaga warung (kerja) tetap jalan: ok")
print("warung makan ok")
