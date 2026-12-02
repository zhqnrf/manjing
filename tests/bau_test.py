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
print("bau ok")
