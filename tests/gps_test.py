"""Tanda GPS bisa dimatikan: peta besar mulai di tanda GPS (Enter = hapus), tombol G di jalan, G/Backspace di peta,
dan tanda hilang sendiri saat sampai tujuan."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, gender, island  # noqa
G = main.Game()


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


class Tekan:
    """Input palsu: satu tombol ditekan (untuk memanggil peta.update langsung)."""
    def __init__(self, k):
        self.k = k

    def p(self, *ks):
        return self.k in ks


class Sunyi:
    def play(self, *a):
        pass


st = engine.new_state("Yudi", 1, 1)
st.update(gender="l", city="jakarta", mq=14, day=94, slot=0, money=500000, job="bank", debt=0, energy=80)
st["flags"].update(bab2=True)
gender.apply(st); G.state = st
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
sc = G.scene
kar = next(b for b in sc.isl.buildings if b["b"]["id"] == "karir_jkt")
pos = next(b for b in sc.isl.buildings if b["b"]["name"].startswith("Kantor Pos") and b["city"] == "jakarta")
px, py = island.door_px(pos)
sc.x, sc.y = px + 250, py + 40
# 1) peta besar: kursor mulai di tanda GPS, Enter = matikan
st["waypoint"] = ["jakarta", "karir_jkt"]
m = island.BigIslandMap(sc)
assert m.list[m.i]["b"]["id"] == "karir_jkt"
sc.talk = None; sc.menu = None
sc.bigmap = island.BigIslandMap(sc)
assert sc.bigmap is not None
assert sc.bigmap.list[sc.bigmap.i]["b"]["id"] == "karir_jkt"
sc.bigmap.update(Tekan(pygame.K_RETURN), Sunyi())
assert st.get("waypoint") is None, st.get("waypoint")
st["waypoint"] = ["jakarta", "karir_jkt"]
sc.bigmap.update(Tekan(pygame.K_g), Sunyi())
assert st.get("waypoint") is None
sc.bigmap = None
# 2) tombol G di jalan
st["waypoint"] = ["jakarta", "karir_jkt"]
tb, label = island.target_info(sc)
assert "[G] matikan" in label
for _ in range(3):
    G.step([key(pygame.K_g)] if _ == 0 else [])
assert st.get("waypoint") is None, "tombol G di jalan"
# 3) sampai tujuan -> hilang sendiri
st["waypoint"] = ["jakarta", "karir_jkt"]
kx, ky = island.door_px(kar)
sc.x, sc.y = kx, ky + 20
island.target_info(sc)
assert st.get("waypoint") is None
# 4) beda kota tetap tampil (rute)
st["waypoint"] = ["bandung", "karir_bdg"]
tb, label = island.target_info(sc)
assert st.get("waypoint") and tb is not None
print("gps ok")
