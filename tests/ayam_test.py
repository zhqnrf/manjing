"""Adu ayam: beli ayam jago di Pasar Desa, beri pakan (sekali sehari), kenalan dengan Kang Asep di kalangan,
kalahkan tiga jagoan lalu sang Raja Kalangan; ayam ikut berjalan di peta; minigame tarung bisa dimenangkan."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island, saga, ayam, world  # noqa
G = main.Game()
st = engine.new_state("Yudi", 1, 1)
st.update(city="desa", slot=0, day=5, money=1000000, energy=100)
st["flags"].update(copet=True)
G.state = st
G.change(island.IslandScene(G))
for _ in range(30):
    G.step([])
sc = G.scene
sc.talk = None
pasar = next(b for b in world.CITIES["desa"]["buildings"] if b["type"] == "pasar")


def jalan(n=4):
    for _ in range(n):
        G.step([])


def lewati_bicara():
    for _ in range(200):
        if not sc.talk:
            return
        sc.talk["chars"] = 999
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
        G.step([])


# 1 beli ayam di pasar desa
saga.at_pasar(sc, pasar)
ids = [o[1] for o in sc.menu.options]
assert "ayam_beli" in ids, ids
sc.menu.on_pick("ayam_beli")
assert sc.menu and sc.menu.title == "BELI AYAM JAGO"
sc.menu.on_pick("kampung")
sc.menu = None
lewati_bicara()
assert st["ayam"]["jenis"] == "kampung" and st["money"] == 1000000 - 150000, (st.get("ayam"), st["money"])
print("1 beli ayam kampung di pasar desa:", st["ayam"]["nama"], ": ok")

# 2 pakan sekali sehari
k0 = st["ayam"]["kuat"]
saga.at_pasar(sc, pasar)
sc.menu.on_pick("ayam_pakan")
sc.menu = None
saga.at_pasar(sc, pasar)
pakan = next(o for o in sc.menu.options if o[1] == "ayam_pakan")
assert st["ayam"]["kuat"] == k0 + 1 and not pakan[2], (st["ayam"]["kuat"], pakan)
sc.menu = None
print("2 beri jagung: kekuatan +1, sekali sehari: ok")

# 3 kalangan Rejoso: kenalan raja kampung Bang Jali (Kang Asep sekarang di Balikpapan), lalu menu tanding
ayam.di_kalangan(sc)
assert sc.talk and any("Bang Jali" in str(ln) for ln in sc.talk["lines"]), sc.talk
assert not any("Asep" in str(ln[0]) for ln in sc.talk["lines"]), sc.talk
lewati_bicara()
jalan()
assert sc.menu and sc.menu.title == "KALANGAN AYAM REJOSO", sc.menu and sc.menu.title
assert "Si Blirik" in sc.menu.options[0][0]
sc.menu = None
print("3 kalangan Rejoso: kenalan Bang Jali, lawan pertama Si Blirik: ok")

# 4 kalahkan semua sampai Raja Kalangan (hasil tanding disimulasikan menang)
for i, lw in enumerate(ayam.KALANGAN["desa"]["lawan"]):
    st["slot"] = 0
    lw2, idx = ayam.lawan_berikut(st)
    assert lw2 is lw and idx == i, (lw2["ayam"], idx)
    ayam.selesai(sc, lw, {"menang": True, "hp": 50}, False)
    for _ in range(400):
        nm = type(G.next_scene or G.scene).__name__
        if nm in ("ResultScene", "DialogScene"):
            if hasattr(G.scene, "chars"):
                G.scene.chars = 999
            G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
        else:
            G.step([])
            if nm not in ("ResultScene", "DialogScene") and _ > 20:
                break
    sc = G.scene if hasattr(G.scene, "isl") else sc
assert "desa" in ayam.juara_kota(st) and st["ayam"]["menang"] == 5, (ayam.juara_kota(st), st["ayam"])
print("4 kalahkan 4 jagoan + Bang Jali -> Raja Kalangan Rejoso: ok")

# 5 minigame: ayam kuat bisa menang lawan pertama dengan main wajar
hasil = []
a = dict(st["ayam"], kuat=20)
G.change(ayam.AduAyamScene(G, a, ayam.KALANGAN["desa"]["lawan"][0], hasil.append))
for f in range(6000):
    s = G.scene
    if hasil:
        break
    if type(s).__name__ != "AduAyamScene" or s.count > 0:
        G.step([])
        continue
    if s.hasil is not None:
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)] if s.over > 55 else [])
        continue
    jarak = abs(s.a.x - s.b.x)
    ev = []
    if jarak > 30:
        ev.append(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d, mod=0, unicode="", scancode=0, virtual=True))
    elif s.a.bisa() and s.a.st > 15:
        ev.append(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_j, mod=0, unicode="", scancode=0))
    G.step(ev)
    G.input.vdown.discard(pygame.K_d)
    if f == 400:
        pygame.image.save(G.screen, os.path.join(HERE, "shots", "adu_ayam.png"))
assert hasil and hasil[0]["menang"], hasil
print("5 minigame tarung ayam dimenangkan ayam kuat: ok")

# 6 ayam mengekor di peta
G.change(island.IslandScene(G))
for _ in range(30):
    G.step([])
G.scene.talk = None
for i in range(40):
    G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d, mod=0, unicode="", scancode=0, virtual=True)] if i == 0 else [])
G.input.vdown.discard(pygame.K_d)
assert len(getattr(G.scene, "_jejak_ayam", [])) > 3, "ayam tidak mengekor"
pygame.image.save(G.screen, os.path.join(HERE, "shots", "ayam_ikut.png"))
print("6 ayam mengekor di belakang pemain: ok")
print("ayam ok")
