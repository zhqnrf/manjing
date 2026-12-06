"""Dakon: aturan sebar (main lagi di lumbung, berantai, nembak), jumlah biji tetap 98, tokoh cewek main dakon bareng
Wulan (bukan mancing), tokoh cowok tetap mancing bareng Bayu, permainan selesai -> hasil + energi -10."""
import os, sys, tempfile, random
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island, world, gender, dakon  # noqa

# 1 aturan dasar
p = dakon.awal()
assert sum(p) == 98 and p[7] == 0 and p[15] == 0
q, lagi, _ = dakon.langkah(p, 0, "p")                 # 7 biji dari lubang 0: terakhir di lumbung -> main lagi
assert lagi and q[7] == 1 and q[0] == 0 and sum(q) == 98, q
p = [0] * 16; p[5] = 1; p[9] = 4                       # biji jatuh di lubang kosong sendiri (6), seberang (8) kosong
q, lagi, _ = dakon.langkah(p, 5, "p")
assert not lagi and q[6] == 1, q
p = [0] * 16; p[5] = 1; p[8] = 4                       # nembak: seberang lubang 6 = 8
q, lagi, j = dakon.langkah(p, 5, "p")
assert q[7] == 5 and q[6] == 0 and q[8] == 0 and -100 in j, q
p = [0] * 16; p[0] = 2; p[2] = 3                       # berantai: jatuh di lubang 2 berisi -> ambil 4, lanjut
q, lagi, j = dakon.langkah(p, 0, "p")
assert q[2] == 0 and q[1] == 1 and sum(q) == 5 and -3 in j, (q, j)
p = [0] * 16; p[14] = 2                                # lawan melewati lumbung pemain
q, _, _ = dakon.langkah(p, 14, "l")
assert q[7] == 0 and q[15] == 1 and q[0] == 1, q
random.seed(3)                                         # simulasi acak: biji selalu 98, permainan selalu selesai
for g in range(200):
    p, s = dakon.awal(), "p"
    for _ in range(500):
        if dakon.habis(p, s):
            p = dakon.tutup(p)
            break
        i = random.choice([i for i in dakon.lubang(s) if p[i]])
        p, lagi, _ = dakon.langkah(p, i, s)
        assert sum(p) == 98, p
        if not (lagi and not dakon.habis(p, s)):
            s = "l" if s == "p" else "p"
    else:
        raise AssertionError("tidak selesai")
    assert p[7] + p[15] == 98
print("1 aturan dakon (lumbung, berantai, nembak, lewati lumbung lawan, 98 biji): ok")

G = main.Game()
ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)


def siap(gd):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="desa", slot=0, day=3, energy=100)
    gender.apply(st)
    G.state = st
    G.change(island.IslandScene(G))
    for _ in range(20):
        G.step([])
    G.scene.talk = None
    return st, G.scene


teman = next(b for b in world.CITIES["desa"]["buildings"] if b["type"] == "teman")

# 2 tokoh cowok: tetap mancing
st, sc = siap("l")
import teman as tm  # noqa
tm.at_teman(sc, teman)
ids = [o[1] for o in sc.menu.options]
assert "mancing" in ids and "dakon" not in ids, ids
sc.menu = None
print("2 tokoh cowok: mancing bareng Bayu: ok")

# 3 tokoh cewek: dakon bareng Wulan
st, sc = siap("p")
tm.at_teman(sc, teman)
ids = [o[1] for o in sc.menu.options]
assert "dakon" in ids and "mancing" not in ids, ids
sc.menu.on_pick("dakon")
sc.menu = None
for _ in range(200):
    if not sc.talk:
        break
    sc.talk["chars"] = 999
    G.step([ENTER]); G.step([])
for _ in range(5):
    G.step([])
d = G.scene
assert isinstance(d, dakon.DakonScene) and d.lawan == "Wulan", (type(d).__name__, getattr(d, "lawan", None))
print("3 tokoh cewek: menu dakon, lawan Wulan: ok")

# 4 mainkan sampai selesai (tahan OK = cepat; pilih lubang berisi)
e0 = st["energy"]
for n in range(20000):
    d = G.scene
    if not isinstance(d, dakon.DakonScene):
        break
    if not d.selesai and d.giliran == "p" and not d.anim and not d.papan[d.pilih]:
        d.pilih = next(i for i in range(7) if d.papan[i])
    G.step([ENTER] if n % 2 == 0 else [])
else:
    raise AssertionError("dakon tidak selesai")
for _ in range(10):
    G.step([])
nm = type(G.next_scene or G.scene).__name__
assert nm == "ResultScene", nm
assert st["energy"] == e0 - 10 and st["flags"].get("dakon_n") == 1, (st["energy"], st["flags"].get("dakon_n"))
print("4 dakon selesai -> hasil, energi -10: ok")
print("dakon ok")
