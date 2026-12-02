"""Posisi selalu sesuai tempat: tiba di stasiun/pelabuhan yang benar, kota = daerah tempat berdiri,
semua gedung terjangkau, posisi simpanan yang salah dibetulkan, tujuan GPS menunjuk gedung yang ada."""
import os, sys, tempfile
from collections import deque
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, world, story, travel  # noqa
G = main.Game()
isl = island.get_island()
T = island.T
errors = []


def nearest_building(x, y, cid):
    best, bd = None, 1e9
    for b in isl.buildings:
        if b["city"] != cid:
            continue
        if b["b"]["type"] in island.PORT_TYPES:
            px, py = (b["x"] + b["w"] / 2) * T, (b["y"] + 2) * T
        else:
            dx, dy = b["door"]
            px, py = dx * T + 8, (dy + 1) * T + 10
        d = (px - x) ** 2 + (py - y) ** 2
        if d < bd:
            best, bd = b, d
    return best, bd ** 0.5


# ---------------------------------------------------------------- 1. tiba di tempat yang benar untuk SETIAP rute
WANT = {"Kereta": ("stasiun", "terminal"), "Bus": ("terminal", "stasiun"), "Kapal": ("kapal",)}
pairs = [(tuple(k), v, False) for k, v in world.ROUTES.items()] + [(tuple(k), v, True) for k, v in world.FERRY.items()]
n = 0
for (a, b), (cost, dur, veh), ferry in pairs:
    for src, dst in ((a, b), (b, a)):
        G.state = engine.new_state("Yudi", 1, 1)
        st = G.state
        st.update(city=src, slot=0, mq=6, money=10000000, day=5)
        st["flags"].update(merantau=True, pamitan=True, copet=True)
        tr = travel.TransitScene(G, src, dst, dur, veh)
        G.change(tr); G.step([])
        tr.arrive()
        for _ in range(3):
            G.step([])
        if hasattr(G.scene, "on_done"):
            G.scene.on_done()
        for _ in range(3):
            G.step([])
        sc = G.scene
        if not hasattr(sc, "isl"):
            errors.append(f"{src}->{dst} {veh}: bukan di dunia terbuka ({type(sc).__name__})")
            continue
        tx, ty = int(sc.x // T), int(sc.y // T)
        here = isl.in_district(tx, ty, margin=2)
        bld, dist = nearest_building(sc.x, sc.y, dst)
        n += 1
        if st["city"] != dst:
            errors.append(f"{src}->{dst} {veh}: kota tercatat {st['city']}")
        on_dock = bld is not None and bld["b"]["type"] in island.PORT_TYPES and dist < 6 * T
        if here != dst and not (here is None and on_dock):
            errors.append(f"{src}->{dst} {veh}: berdiri di daerah {here}")
        if isl.block[ty][tx]:
            errors.append(f"{src}->{dst} {veh}: tersangkut di tile terhalang")
        types_here = {x["type"] for x in world.CITIES[dst]["buildings"]}
        want = [t for t in WANT[veh] if t in types_here]
        if want and (bld is None or bld["b"]["type"] not in want):
            errors.append(f"{src}->{dst} {veh}: tiba dekat {bld and bld['b']['id']} ({bld and bld['b']['type']}), "
                          f"seharusnya {want[0]}")
print(f"1 {n} kedatangan dicek")

# ---------------------------------------------------------------- 2. semua gedung di tiap kota terjangkau dari titik muncul


def reach(cid):
    x0, y0 = isl.spawn_for(cid)
    s = (int(x0 // T), int(y0 // T))
    seen = {s}
    q = deque([s])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + dx, y + dy)
            if 0 <= p[0] < island.MW and 0 <= p[1] < island.MH and p not in seen and not isl.block[p[1]][p[0]]:
                seen.add(p)
                q.append(p)
    return seen


for cid in world.CITIES:
    seen = reach(cid)
    for b in isl.buildings:
        if b["city"] != cid:
            continue
        if b["b"]["type"] in island.PORT_TYPES:
            pts = [(b["x"] + k, b["y"] + j) for k in range(b["w"]) for j in range(0, 4)]
        else:
            dx, dy = b["door"]
            pts = [(dx + ex, dy + ey) for ex in (-1, 0, 1) for ey in (0, 1, 2)]
        if not any(p in seen for p in pts):
            errors.append(f"gedung {b['b']['id']} di {cid} tidak terjangkau")
print("2 keterjangkauan gedung dicek")

# ---------------------------------------------------------------- 3. posisi simpanan salah tempat dibetulkan
for cid in ("jakarta", "bandung", "surabaya"):
    G.state = engine.new_state("Yudi", 1, 1)
    st = G.state
    other = "surabaya" if cid != "surabaya" else "jakarta"
    st.update(city=cid, slot=1, mq=6, pos=list(isl.spawn_for(other)))
    G.change(city.CityScene(G))
    for _ in range(3):
        G.step([])
    here = isl.in_district(int(G.scene.x // T), int(G.scene.y // T), margin=2)
    if here != cid or st["city"] != cid:
        errors.append(f"simpanan {cid} dengan posisi di {other}: jadi {here}/{st['city']}")
    wx, wy = next(iter(isl.wild))
    st.update(pos=[wx * T + 8, wy * T + 8])
    G.change(city.CityScene(G))
    for _ in range(3):
        G.step([])
    if (int(G.scene.x // T), int(G.scene.y // T)) in isl.wild:
        errors.append(f"posisi di hutan tidak dipindah ({cid})")
print("3 posisi simpanan dicek")

# ---------------------------------------------------------------- 4. panah GPS selalu menunjuk tempat yang bisa didatangi
REACH = {c: reach(c) for c in world.CITIES}


class Fake:
    pass


jobs = [None] + list(world.COMPANIES)
for cid in world.CITIES:
    for mq in range(0, 15):
        for slot in (0, 1, 2, 3):
            for job in (jobs if mq >= 9 else [None]):
                st = engine.new_state("Yudi", 1, 1)
                st.update(city=cid, mq=mq, slot=slot, day=11, job=job)
                st["flags"]["bab2"] = mq >= 9
                sc = Fake(); sc.st = st; sc.isl = isl
                sc.x, sc.y = isl.spawn_for(cid)              # GPS memilih tempat terdekat dari posisi pemain
                try:
                    tb, label = island.target_info(sc)
                except Exception as e:
                    errors.append(f"GPS {cid} mq{mq} slot{slot} {job}: {e!r}")
                    continue
                if tb is None:
                    continue
                if tb["b"]["type"] in island.PORT_TYPES:
                    pts = [(tb["x"] + k, tb["y"] + j) for k in range(tb["w"]) for j in range(0, 4)]
                else:
                    dx, dy = tb["door"]
                    pts = [(dx + ex, dy + ey) for ex in (-1, 0, 1) for ey in (0, 1, 2)]
                if not any(p in REACH[cid] for p in pts):
                    errors.append(f"GPS dari {cid} (mq{mq}, {job}) menunjuk {tb['b']['id']} di {tb['city']}: "
                                  f"tidak bisa didatangi ('{label}')")
print("4 panah GPS dicek")

for e in errors[:30]:
    print("BUG:", e)
assert not errors, f"{len(errors)} masalah posisi"
print("posisi ok")
