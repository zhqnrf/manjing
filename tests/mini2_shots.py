"""Menu warung beda tiap kota; minigame sortir paket & tukang parkir bisa dimainkan sampai selesai."""
import os, sys, tempfile, random
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, minigames, minigames2, menu_warung
G = main.Game()
out = os.path.join(HERE, "shots")
G.state = engine.new_state("Yudi", 1, 1)
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
for key in ("warung_desa", "warung_jkt", "warung_sby", "warung_bpp"):
    sc = minigames.WarungScene(G, lambda r: None, 1.0, menu=key)
    G.change(sc)
    for _ in range(260): G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"warung_{key}.png"))
    print(key, sc.items)
assert minigames.WarungScene(G, lambda r: None, menu="warung_desa").items != minigames.WarungScene(G, lambda r: None, menu="warung_jkt").items
# sortir: tekan tombol yang benar untuk paket terdepan
res = {}
sc = minigames2.SortirScene(G, lambda r: res.update(r), 1.0)
G.change(sc)
n = 0
while not res and n < 60 * 60:
    ev = []
    if sc.count <= 0 and sc.time > 0 and sc.boxes and n % 20 == 0:
        front = max(sc.boxes, key=lambda b: b[0])
        if front[0] > 120:
            ev = kd(minigames2.KEYS[front[1]][0])
    if sc.time <= 0 and sc.over > 45:
        ev = kd(pygame.K_RETURN)
    G.step(ev); n += 1
    if n == 900:
        pygame.image.save(G.screen, os.path.join(out, "sortir.png"))
print("sortir:", res)
assert res and res["perfect"] > 5
# parkir: setir ke petak lalu PRIIT di dekat garis
res = {}
sc = minigames2.ParkirScene(G, lambda r: res.update(r), 1.0)
G.change(sc)
n = 0
held = set()
class H:
    def __getitem__(self, k): return k in held
while not res and n < 60 * 120:
    ev = []
    held.clear()
    if sc.count <= 0 and sc.n < sc.CARS and sc.car["moving"]:
        c = sc.car
        if c["x"] < sc.slot_x - 3: held.add(pygame.K_RIGHT)
        if c["x"] > sc.slot_x + 3: held.add(pygame.K_LEFT)
        if (c["y"] - 22) - sc.LINE < 4: ev = kd(pygame.K_SPACE)
    if sc.n >= sc.CARS and sc.over > 45:
        ev = kd(pygame.K_RETURN)
    G.input.held = None
    orig = G.input.update_held
    G.input.update_held = lambda: setattr(G.input, "held", H())
    G.step(ev); n += 1
    if n == 500:
        pygame.image.save(G.screen, os.path.join(out, "parkir.png"))
print("parkir:", res)
assert res and res["perfect"] + res["good"] >= 3
print("mini2 ok")
