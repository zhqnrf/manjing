"""Pesan kopi, mandi, aplikasi Hubungan, pasangan acak tokoh cewek, Rani ngajak dugem, ending Pos Ronda."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, saga, gender, phone, story, scenes, akhir
G = main.Game()


def lewati_transisi():
    """Ending kini diawali layar transisi (TransisiEnding): tunggu sebentar lalu lanjut."""
    for i in range(120):
        if type(G.next_scene or G.scene).__name__ != "TransisiEnding":
            break
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)]
               if i > 55 and i % 4 == 0 else [])
    for _ in range(3):
        G.step([])
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
def tap(k, n=4):
    G.step(kd(k))
    for _ in range(n): G.step([])
def shot(n): pygame.image.save(G.screen, os.path.join(out, n + ".png"))
def scene(): return type(G.next_scene or G.scene).__name__
isl = island.get_island()
def at(city_, bid, slot=1, **kw):
    b = isl.building_by_id(bid)
    dx, dy = b["door"]
    x, y = isl.free_near(dx * 16 + 8, (dy + 2) * 16 + 4)
    G.state.update(city=city_, pos=[x, y], slot=slot, **kw)
    G.change(city.CityScene(G))
    for _ in range(25): G.step([])
    G.scene.talk = None
    return b
# --- pesan kopi
G.state = engine.new_state("Yudi", 1, 1); G.state.update(mq=6, money=100000, energy=50)
b = at("bandung", "kantor_barista")
G.scene.at_kantor(b["b"])
assert G.scene.menu and "KOPI" in G.scene.menu.title
G.scene.menu.i = 0
tap(pygame.K_RETURN, 20)
shot("pesan_kopi")
print("kopi: uang", G.state["money"], "energi", G.state["energy"])
assert G.state["money"] == 85000 and G.state["energy"] == 65
# --- mandi
G.scene.talk = None
G.state["bersih"] = 20
for _ in range(3): G.step([])
shot("hud_mandi")
G.scene.mandi("kos")
for _ in range(2): G.step([])
assert scene() == "MandiScene", scene()
for _ in range(60): G.step([])
shot("mandi")
for _ in range(150): G.step([])
print("bersih:", G.state["bersih"], scene())
assert G.state["bersih"] == 100
# --- aplikasi Hubungan
G.state.update(mq=12, flags={**G.state["flags"], "bayu_met": True})
saga.rel(G.state)["laras"] = 70
G.change(city.CityScene(G)); [G.step([]) for _ in range(20)]
G.scene.talk = None
G.scene.phone = phone.Phone(G.scene)
for _ in range(16): G.step([])
shot("hp_beranda9")
G.scene.phone.open_app("hub")
for _ in range(6): G.step([])
shot("hp_hubungan")
G.scene.phone = None
# --- pasangan acak tokoh cewek
G.state = engine.new_state("Cika", 1, 2); G.state.update(gender="p", jodoh="Fajar")
gender.apply(G.state)
t = gender.tx("Laras tersenyum. Bagas bilang: aku sayang kamu.")
print("jodoh:", t, "| cast:", gender.cast("Laras"))
assert "Fajar" in t and "Bagas" not in t and "Laras" not in t
G.state.update(gender="l"); gender.apply(G.state)
# --- Rani ngajak dugem
G.state = engine.new_state("Yudi", 1, 1); G.state.update(mq=9, money=300000, job="bank", debt=1000000)
at("jakarta", "kos_jkt", slot=3)
saga.run_event(G.scene, "rani_dugem")
from city import CityScene
for _ in range(4):
    if G.scene.talk:
        G.scene.talk["i"] = len(G.scene.talk["lines"]) - 1; G.scene.talk["chars"] = 999
        tap(pygame.K_RETURN, 3)
assert G.scene.menu and "DUGEM" in G.scene.menu.title, G.scene.menu
shot("rani_dugem")
G.scene.menu.i = 1; tap(pygame.K_RETURN, 4)
print("rani setelah tolak:", saga.rel(G.state)["rani"])
# --- ending Pos Ronda
G.state = engine.new_state("Yudi", 1, 1); G.state.update(mq=6, money=100000)
b = at("desa", "ronda_desa", slot=3)
for _ in range(5): G.step([])
shot("pos_ronda")
akhir.pos_ronda(G.scene, b["b"])
for _ in range(6):
    if G.scene.talk:
        G.scene.talk["i"] = len(G.scene.talk["lines"]) - 1; G.scene.talk["chars"] = 999
        tap(pygame.K_RETURN, 3)
assert G.scene.menu and "RONDA" in G.scene.menu.title
G.scene.menu.i = 2; tap(pygame.K_RETURN, 4)
assert G.scene.menu and "YAKIN" in G.scene.menu.title
G.scene.menu.i = 1; tap(pygame.K_RETURN, 8)
lewati_transisi()
assert scene() == "DialogScene"
ev = lambda: [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r", scancode=0)]
k = 0
while scene() == "DialogScene" and k < 40:
    for _ in range(40): G.step([])
    bg = G.scene.lines[G.scene.k][0]
    if G.scene.k in (1, 3, 5, 9, 12):
        shot(f"darah_{G.scene.k:02d}_{bg}")
    G.step(ev()); G.step(ev()); k += 1
for _ in range(80): G.step([])
shot("darah_ending")
print("akhir:", scene(), "galeri:", "darah" in G.settings.get("endings", []))
assert scene() == "EndingScene"
print("fitur baru ok")
