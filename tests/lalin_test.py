"""Lalu lintas: kendaraan bergerak, berhenti di lampu merah, menjaga jarak, bisa menabrak pemain (ada akibatnya)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, lalin  # noqa
G = main.Game()
out = os.path.join(HERE, "shots")
G.state = engine.new_state("Yudi", 1, 1)
G.state.update(city="bandung", slot=1, mq=6, energy=100, money=100000)
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
G.scene.talk = None
tr = G.scene.isl.traffic
assert tr.cars and tr.signs, "tidak ada kendaraan/rambu"
assert any(c["kind"] == "mobil" for c in tr.cars) and any(c["kind"] == "motor" for c in tr.cars)
assert any(s[0] == "lampu" for s in tr.signs)

# 1. bergerak
x0 = [c["x"] for c in tr.cars]
for t in range(200):
    tr.update(t, -9999, -9999)
moved = sum(1 for c, a in zip(tr.cars, x0) if abs(c["x"] - a) > 20)
assert moved > len(tr.cars) * 0.6, f"hanya {moved}/{len(tr.cars)} kendaraan bergerak"

# 2. berhenti di lampu merah (fase merah = 360..599)
ln = next(l for l in tr.lanes if l["light"] is not None)
cars = [c for c in tr.cars if c["lane"] is ln]
base = 400 - int(ln["light"] * 3) % lalin.CYCLE
for c in cars:
    c["x"] = ln["light"] - ln["dir"] * 70
    c["v"] = c["max"]
    break
for k in range(160):
    tr.update(base + k if lalin.light_state(base + k, ln["light"]) != "hijau" else base, -9999, -9999)
c = cars[0]
assert lalin.light_state(base, ln["light"]) == "merah"
assert (ln["light"] - c["x"]) * ln["dir"] > 0, "kendaraan menerobos lampu merah"
assert c["v"] < 0.2, f"kendaraan tidak berhenti di lampu merah (v={c['v']:.2f})"

# 3. tidak saling tembus (jarak minimal dalam satu jalur)
for t in range(600):
    tr.update(t, -9999, -9999)
for l in tr.lanes:
    xs = sorted(c["x"] for c in tr.cars if c["lane"] is l)
    for a, b in zip(xs, xs[1:]):
        assert b - a > 8, f"kendaraan menumpuk di jalur y={l['y']} ({a:.0f}, {b:.0f})"

# 4. pemain berdiri mendadak di depan kendaraan yang melaju -> tertabrak, terpental, energi berkurang
sc = G.scene
G.state["flags"]["copet"] = True
di_bdg = [c for c in tr.cars if sc.isl.in_district(int(c["x"] // 16), int(c["lane"]["y"] // 16), margin=0) == "bandung"]
# 4a. pengemudi biasa (mobil) selalu mengerem: tidak menabrak
c = next(c for c in di_bdg if c["kind"] == "mobil")
c["v"] = c["max"]
sc.x, sc.y = c["x"] + c["lane"]["dir"] * 10, c["lane"]["y"]
tr.hit_cd = 0
e0, m0 = G.state["energy"], G.state["money"]
G.step([])
assert G.state["energy"] == e0 and c["v"] == 0.0, "mobil biasa menabrak / tidak mengerem"
# 4b. motor ugal-ugalan menyerempet: terpental, energi turun, kesehatan tidak di bawah 40%, uang tidak dipotong
c = next(c for c in di_bdg if c["kind"] == "motor")
c["nekat"] = True
c["v"] = 2.4
sc.x, sc.y = c["x"] + c["lane"]["dir"] * 10, c["lane"]["y"]
tr.hit_cd = 0
G.state["flags"]["lelah"] = 6
e0, m0 = G.state["energy"], G.state["money"]
G.step([])
assert G.state["energy"] < e0, "tidak terjadi apa-apa saat diserempet"
assert abs(sc.y - c["lane"]["y"]) > 12, "pemain tidak terpental dari jalan"
assert G.state["money"] >= m0, "uang berkurang padahal yang salah si pengebut"
import akhir
assert akhir.sehat(G.state) >= 40
# 4c. jeda: tidak bisa diserempet lagi segera
c["v"] = 2.4
sc.x, sc.y = c["x"] + c["lane"]["dir"] * 10, c["lane"]["y"]
e1 = G.state["energy"]
G.step([])
assert G.state["energy"] == e1, "tertabrak berulang tanpa jeda"

# gambar
for _ in range(40):
    G.step([])
sc.x, sc.y = tr.lanes[0]["x0"] + 200, tr.lanes[0]["y"] - 30
for _ in range(60):
    G.step([])
pygame.image.save(G.screen, os.path.join(out, "lalin.png"))
print("lalin ok")
