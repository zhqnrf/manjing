"""Badan bau terlihat: baju lusuh bernoda + uap bau + lalat (makin kotor makin banyak lalat)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, aktivitas, hdpeople, data
G = main.Game()
out = os.path.join(HERE, "shots")
assert aktivitas.level_bau({"bersih": 80}) == 0
assert aktivitas.level_bau({"bersih": 30}) == 1
assert aktivitas.level_bau({"bersih": 5}) == 2
img = hdpeople.person_view(data.PLAYER_LOOK, "bawah", 0, False)
kotor = aktivitas.baju_lusuh(img, data.PLAYER_LOOK, 2)
beda = sum(1 for y in range(img.get_height()) for x in range(img.get_width()) if img.get_at((x, y)) != kotor.get_at((x, y)))
assert beda > 40, beda
shots = []
for b in (100, 30, 5):
    G.state = engine.new_state("Yudi", 1, 1)
    G.state.update(city="bandung", slot=0, mq=6, bersih=b)
    G.change(city.CityScene(G))
    for _ in range(25): G.step([])
    G.scene.talk = None
    for _ in range(30): G.step([])
    shots.append(G.screen.copy())
    pygame.image.save(G.screen, os.path.join(out, f"bau_{b}.png"))
# zoom ke tokoh untuk diperiksa
sheet = pygame.Surface((960, 400))
for i, s in enumerate(shots):
    crop = s.subsurface((s.get_width() // 2 - 160, s.get_height() // 2 - 260, 320, 400))
    sheet.blit(crop, (i * 320, 0))
pygame.image.save(sheet, os.path.join(out, "bau_zoom.png"))

# efek bau & kendaraan hanya untuk pemain, bukan pejalan kaki lain
calls = {"bau": 0, "ride": 0}
orig_bau, orig_ride = aktivitas.draw_bau, None
import hdworld
orig_ride = hdworld.draw_ride


def spy_bau(*a, **k):
    calls["bau"] += 1
    return orig_bau(*a, **k)


def spy_ride(*a, **k):
    calls["ride"] += 1
    return orig_ride(*a, **k)


aktivitas.draw_bau = spy_bau
hdworld.draw_ride = spy_ride
G.state.update(bersih=5, kendaraan="motor", naik=True)
sc = G.scene
for w in sc.walkers[:12]:                         # taruh pejalan kaki di dekat pemain supaya pasti terlihat
    w["x"], w["y"] = sc.x + (len(calls) * 3), sc.y
    w["x"] += 20
for _ in range(10):
    G.step([])
assert calls["bau"] <= 10, f"efek bau digambar {calls['bau']}x dalam 10 frame (ikut ke orang lain)"
assert calls["ride"] <= 20, f"kendaraan digambar {calls['ride']}x dalam 10 frame (ikut ke orang lain)"
aktivitas.draw_bau, hdworld.draw_ride = orig_bau, orig_ride
print("bau ok")
