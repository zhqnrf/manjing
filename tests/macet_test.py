"""Pemain tidak boleh tersangkut: free_near memeriksa seluruh badan, pemain yang sisi badannya menempel tembok
(mis. habis terpental ditabrak motor) tetap bisa jalan menjauh, dan simpanan di titik menempel dibetulkan saat dimuat."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island  # noqa
from island import T, MW, MH, HITBOX
G = main.Game()
st = engine.new_state("Yudi", 1, 1); st.update(city="balikpapan")
G.state = st; G.change(island.IslandScene(G))
for _ in range(10):
    G.step([])
sc = G.scene; isl = sc.isl
sc.talk = None


def bisa_gerak(x, y):
    return any(isl.muat_px(x + dx, y + dy) for dx, dy in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5)))


# 1 setiap titik yang diterima free_near: badan muat & bisa bergerak
macet = 0
for ty in range(0, MH):
    for tx in range(0, MW):
        if isl.block[ty][tx]:
            continue
        for ox in range(0, 16, 3):
            for oy in range(0, 16, 3):
                x, y = isl.free_near(tx * T + ox, ty * T + oy)
                if not isl.muat_px(x, y) or not bisa_gerak(x, y):
                    macet += 1
assert macet == 0, macet
print("1 free_near selalu memberi titik yang muat & bisa bergerak: ok")

# 2 titik menempel tembok (tengah bebas, sisi badan menancap): pemain bisa keluar sendiri dengan menekan arah
contoh = []
for ty in range(MH):
    for tx in range(MW):
        if isl.block[ty][tx] or len(contoh) >= 40:
            continue
        for ox in range(0, 16, 2):
            for oy in range(0, 16, 2):
                x, y = tx * T + ox, ty * T + oy
                if not isl.solid_px(x, y) and not isl.muat_px(x, y) and len(contoh) < 40 and (tx * 7 + ty) % 5 == 0:
                    contoh.append((x, y))
assert contoh
KEYS = (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN)
lolos = 0
for x0, y0 in contoh:
    sc.x, sc.y = float(x0), float(y0)
    sc.talk = sc.menu = None
    for k in KEYS:
        sc.inp.vdown = {k}                                 # tahan tombol arah (seperti tombol sentuh)
        for i in range(25):
            G.step([])
        sc.inp.vdown = set()
        if isl.muat_px(sc.x, sc.y):
            break
    lolos += isl.muat_px(sc.x, sc.y) and bisa_gerak(sc.x, sc.y)
assert lolos == len(contoh), (lolos, len(contoh))
print(f"2 {len(contoh)} titik menempel tembok: pemain bisa keluar: ok")

# 3 simpanan di titik menempel dibetulkan saat masuk peta
x0, y0 = contoh[0]
st["pos"] = [x0, y0]
G.change(island.IslandScene(G))
for _ in range(5):
    G.step([])
assert isl.muat_px(*G.state["pos"]), G.state["pos"]
print("3 posisi simpanan yang menempel dibetulkan: ok")
print("macet ok")
