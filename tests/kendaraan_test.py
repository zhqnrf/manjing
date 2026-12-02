"""Kota Jawa dipisah hutan (wajib kereta), beli & naik motor/mobil, resign lalu kerja lagi tanpa mengulang Bab 2."""
import os, sys, tempfile
from collections import deque
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, world, saga, story  # noqa
G = main.Game()
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]


def tap(k, n=3):
    G.step(kd(k))
    for _ in range(n):
        G.step([])


def finish():
    for _ in range(10):
        if getattr(G.scene, "talk", None):
            G.scene.talk["i"] = len(G.scene.talk["lines"]) - 1
            G.scene.talk["chars"] = 999
            tap(pygame.K_RETURN)


def pick(label_part):
    m = G.scene.menu
    assert m, "menu tidak muncul"
    i = next(k for k, o in enumerate(m.options) if label_part.lower() in o[0].lower())
    m.i = i
    tap(pygame.K_RETURN)
    finish()


# ---------------------------------------------------------------- 1. hutan pemisah: tidak bisa jalan kaki antar kota Jawa
isl = island.get_island()


def reach(cid):
    x0, y0 = isl.spawn_for(cid)
    sx, sy = int(x0 // island.T), int(y0 // island.T)
    seen = {(sx, sy)}
    q = deque([(sx, sy)])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < island.MW and 0 <= ny < island.MH and (nx, ny) not in seen and not isl.block[ny][nx]:
                seen.add((nx, ny))
                q.append((nx, ny))
    return seen


for cid in ("jakarta", "bandung", "surabaya"):
    seen = reach(cid)
    for other in ("jakarta", "bandung", "surabaya"):
        if other == cid:
            continue
        ox, oy = isl.spawn_for(other)
        assert (int(ox // island.T), int(oy // island.T)) not in seen, f"{cid} bisa jalan kaki ke {other}"
    # semua gedung kota ini tetap terjangkau
    for b in isl.buildings:
        if b["city"] == cid and "door" in b:
            dx, dy = b["door"]
            near = any((dx + ex, dy + ey) in seen for ex in (-1, 0, 1) for ey in (-1, 0, 1, 2))
            assert near, f"gedung {b['b']['id']} di {cid} tidak terjangkau"
    assert story.far_station(cid, [c for c in ("jakarta", "bandung", "surabaya") if c != cid][0]), cid
for a in ("jakarta", "bandung", "surabaya"):
    for b in ("jakarta", "bandung", "surabaya"):
        if a != b:
            r = world.route(a, b)
            assert r and r[2] == "Kereta", (a, b, r)
print("1 kota Jawa dipisah hutan, wajib kereta: ok")

# ---------------------------------------------------------------- 2. beli motor lalu tukar tambah mobil, naik (V), lebih cepat
G.state = engine.new_state("Yudi", 1, 1)
G.state.update(city="bandung", slot=1, mq=6, money=20000000)
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
G.scene.talk = None
ojol = next(b for b in world.CITIES["bandung"]["buildings"] if b["type"] == "ojol")
G.scene.at_ojol(ojol); pick("dealer"); pick("motor")
assert G.state["kendaraan"] == "motor" and G.state["money"] == 20000000 - 2500000
G.scene.at_ojol(ojol); pick("dealer"); pick("mobil")
assert G.state["kendaraan"] == "mobil" and G.state["money"] == 20000000 - 2500000 - (15000000 - 1250000)
G.state["naik"] = False
tap(pygame.K_v)
assert G.state["naik"]
x0 = G.scene.x
for _ in range(30):
    G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d, mod=0, unicode="d", scancode=0)] if _ == 0 else [])
    G.scene.inp.held = getattr(G.scene.inp, "held", set())
pygame.image.save(G.screen, os.path.join(out, "naik_mobil.png"))
G.state["kendaraan"] = "motor"
for _ in range(4):
    G.step([])
pygame.image.save(G.screen, os.path.join(out, "naik_motor.png"))
money = G.state["money"]
G.state["flags"]["naik_hari"] = True
_pool = story.morning_pool
story.morning_pool = lambda st: [("Pagi biasa.", {})]      # kejadian pagi acak jangan ikut mengubah uang
story.new_day(G.state)
story.morning_pool = _pool
assert G.state["money"] == money - world.KENDARAAN["motor"]["bensin"], (money, G.state["money"])
print("2 beli motor/mobil, naik V, bensin harian: ok")

# ---------------------------------------------------------------- 3. resign lalu diterima kerja lagi (Bab 2 tidak terulang)
G.state = engine.new_state("Yudi", 1, 1)
G.state.update(city="bandung", slot=0, mq=12, job="barista", debt=900000, money=300000, day=20, b2=12, cv=True, skill=9, rep=12)
G.state["flags"]["bab2"] = True
saga.rel(G.state)
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
G.scene.talk = None
saga.at_kantor(G.scene, {}); pick("resign dari pekerjaan"); pick("ya, resign")
st = G.state
assert st["job"] is None and st["mq"] == 12
assert "menganggur" in saga.objective(st), saga.objective(st)
out_ = story.new_day(st)                                                # hari berganti tanpa kerja: tidak crash
assert st["mq"] == 12
c = world.COMPANIES["admin"]
G.scene.interview_done(c, True, 9)
assert st["job"] == "admin" and st["mq"] == 12 and st["debt"] >= 900000, (st["job"], st["mq"], st["debt"])
print("3 resign -> menganggur -> diterima kerja lagi: ok")

# ---------------------------------------------------------------- 4. resign lewat hari ke-21 tidak berarti 'Pulang Kampung'
st["job"] = None
st["day"] = 24
assert not G.scene.lose_day_check(), "resign di Bab 2 dianggap gagal 21 hari"
for _ in range(5):
    G.step([])
assert type(G.scene).__name__ != "EndingScene"
# profil lama yang telanjur kena bug dipulihkan saat dimuat
st2 = engine.new_state("An", 1, 1)
st2.update(profile=1, day=27, failed=True, job=None, mq=11, ending={"eid": "pulang", "title": "Pulang Kampung", "body": "x", "good": False})
st2["flags"]["bab2"] = True
engine.save_game(st2)
back = engine.load_game(1)
assert not back.get("failed") and not back.get("ending"), (back.get("failed"), back.get("ending"))
print("4 resign hari ke-24 tetap lanjut, profil terdampak pulih: ok")
print("kendaraan ok")
