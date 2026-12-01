"""Racik kopi bisa dimainkan; animasi naik kereta; gedung kafe & kereta di stasiun tergambar."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, travel, minigames4 as m4
G = main.Game()
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
held = set()
class Hd:
    def __getitem__(self, k): return k in held
G.input.update_held = lambda: setattr(G.input, "held", Hd())
G.state = engine.new_state("Yudi", 1, 1); G.state.update(city="bandung", slot=0, mq=9, job="barista", money=100000)
# --- racik kopi: bot menuang sesuai resep
res = {}
sc = m4.CoffeeScene(G, lambda r: res.update(r), 1.0)
G.change(sc)
n = 0
while not res and n < 60 * 90:
    held.clear(); ev = []
    if sc.count <= 0 and sc.time > 0 and not sc.serve_t:
        recipe = sc.order[1]
        acc = 0; target = None
        for k, (bi, amt) in enumerate(recipe):
            acc += amt
            if sc.filled() < acc - 0.004:
                target = bi; break
        if target is not None:
            held.add(m4.KEYS[target][0])
        else:
            ev = kd(pygame.K_RETURN)
    if sc.time <= 0 and sc.over > 45:
        ev = kd(pygame.K_RETURN)
    G.step(ev); n += 1
    if n == 520:
        pygame.image.save(G.screen, os.path.join(out, "kopi.png"))
held.clear()
print("kopi:", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in res.items()})
assert res and res["drinks"] >= 5 and res["frac"] > 0.6
# --- animasi kereta
tr = travel.TransitScene(G, "bandung", "surabaya", 3, "Kereta")
G.change(tr)
for want, name in ((70, "kereta_datang"), (160, "kereta_naik"), (290, "kereta_berangkat"), (400, "kereta_jalan"),
                   (tr.BOARD + tr.RIDE + 130, "kereta_tiba")):
    while tr.t < want:
        G.step([])
    pygame.image.save(G.screen, os.path.join(out, name + ".png"))
for _ in range(400):
    G.step([])
print("setelah kereta:", type(G.scene).__name__, G.state["city"], "tiket:", __import__("world").route("bandung", "surabaya"))
# --- gedung kafe & stasiun di dunia
isl = island.get_island()
for bid, name in (("kantor_barista", "gedung_kafe"), ("stasiun_bdg", "stasiun_kereta")):
    b = isl.building_by_id(bid)
    dx, dy = b["door"]
    x, y = isl.free_near(dx * 16 + 8, (dy + 2) * 16 + 4)
    G.state.update(city="bandung", pos=[x, y], slot=1)
    G.change(city.CityScene(G))
    for _ in range(150): G.step([])
    G.scene.talk = None
    for _ in range(3): G.step([])
    pygame.image.save(G.screen, os.path.join(out, name + ".png"))
print("kereta_kopi ok")
