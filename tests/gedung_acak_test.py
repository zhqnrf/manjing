"""Uji acak: masuk SEMUA gedung di semua kota, tiap waktu & tahap misi, pilih menu acak. Tidak boleh crash/buntu."""
import os, sys, tempfile, random, traceback
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, world  # noqa
G = main.Game()
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
SAFE = ("IslandScene", "CityScene", "StreetScene")


def tap(k, n=3):
    G.step(kd(k))
    for _ in range(n):
        G.step([])


def drain(rng):
    """Selesaikan dialog & menu bertingkat dengan pilihan acak (maks 8 lapis)."""
    for _ in range(8):
        sc = G.scene
        if type(sc).__name__ not in SAFE:
            return type(sc).__name__
        if getattr(sc, "talk", None):
            sc.talk["i"] = len(sc.talk["lines"]) - 1
            sc.talk["chars"] = 999
            tap(pygame.K_RETURN)
            continue
        if sc.menu:
            opts = [k for k, o in enumerate(sc.menu.options) if o[2]]
            if not opts:
                tap(pygame.K_ESCAPE)
                continue
            sc.menu.i = rng.choice(opts)
            tap(pygame.K_RETURN)
            continue
        return None
    return None


errors = []
calls = 0
rng = random.Random(1)
for cid, c in world.CITIES.items():
    for b in c["buildings"]:
        h = "at_" + b["type"]
        for mq in (0, 2, 4, 6, 8, 9, 10, 11, 12, 13, 14):
            for slot in (0, 1, 2, 3):
                G.state = engine.new_state("Yudi", 1, 1)
                st = G.state
                st.update(city=cid, slot=slot, mq=mq, day=rng.choice([3, 11, 20]), money=rng.choice([0, 150000, 5000000, 40000000]),
                          gender=rng.choice(["l", "p"]), cv=mq >= 5, skill=rng.choice([0, 3, 8]), rep=rng.choice([0, 5, 15]))
                if mq >= 9:
                    st.update(job=rng.choice(list(world.COMPANIES) + [None]), debt=rng.choice([0, 500000]), b2=st["day"] - 3,
                              kendaraan=rng.choice([None, "motor", "mobil"]))
                    st["flags"]["bab2"] = True
                    saga.rel(st)
                    st["flags"]["laras_met"] = mq >= 12
                G.change(city.CityScene(G))
                for _ in range(3):
                    G.step([])
                sc = G.scene
                sc.talk = None
                sc.menu = None
                if not hasattr(sc, h):
                    errors.append((cid, b["id"], mq, slot, f"tidak ada {h}"))
                    continue
                try:
                    getattr(sc, h)(b)
                    calls += 1
                    drain(rng)
                    for _ in range(3):
                        G.step([])
                except Exception:
                    errors.append((cid, b["id"], mq, slot, traceback.format_exc()))
for e in errors[:5]:
    print(e[:4], e[4][-900:])
print(f"{calls} kunjungan gedung, {len(errors)} gagal")
assert not errors
print("gedung acak ok")
