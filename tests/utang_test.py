"""Utang lunas lewat jalan selain HP (cincin Ibu, penagih) tidak boleh membuat misi Bab 2 macet."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga
G = main.Game()
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
def tap(k, n=4):
    G.step(kd(k))
    for _ in range(n): G.step([])
def finish():
    for _ in range(8):
        if G.scene.talk:
            G.scene.talk["i"] = len(G.scene.talk["lines"]) - 1; G.scene.talk["chars"] = 999
            tap(pygame.K_RETURN, 3)

# 1) cincin Ibu memotong Rp 400.000 saat sisa utang tinggal Rp 300.000
G.state = engine.new_state("Yudi", 1, 1)
G.state.update(city="bandung", slot=1, mq=9, job="barista", debt=300000, money=100000)
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
saga.run_event(G.scene, "ibu_cincin")
finish()
G.scene.menu.i = 1; tap(pygame.K_RETURN, 4); finish()
assert G.state["debt"] == 0, G.state["debt"]
for _ in range(40): G.step([])
assert G.state["mq"] == 10, ("misi macet di Bab 2", G.state["mq"])
assert "Rani" in saga.objective(G.state), saga.objective(G.state)

# 2) bayar seadanya ke debt collector sampai lunas
G.state.update(mq=9, debt=250000, money=500000)
saga.run_event(G.scene, "dc")
finish()
G.scene.menu.i = 0; tap(pygame.K_RETURN, 4); finish()
assert G.state["debt"] == 0, G.state["debt"]
for _ in range(40): G.step([])
assert G.state["mq"] == 10, G.state["mq"]

# 3) main tanpa utang sebelum Bab 2: tidak ada bunga, chip, atau penagih
G.state = engine.new_state("Yudi", 1, 1)
out = saga.new_day(G.state)
assert not any("pinjol" in o.lower() or "hutang" in o.lower() for o in out), out
assert "dc" not in G.state.get("events", [])
print("utang ok")
