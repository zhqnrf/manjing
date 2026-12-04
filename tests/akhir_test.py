"""Kelelahan: peringatan, klinik meredakan, dan ending tragis saat batas terlampaui."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, akhir, scenes
G = main.Game()


def lewati_transisi():
    """Ending kini diawali layar transisi (TransisiEnding): tunggu sebentar lalu lanjut."""
    for i in range(120):
        if type(G.next_scene or G.scene).__name__ != "TransisiEnding":
            break
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)]
               if i > 55 and i % 4 == 0 else [])
    for _ in range(3):
        G.step([])
out = os.path.join(HERE, "shots")
G.state = engine.new_state("Yudi", 1, 1)
G.state.update(city="jakarta", slot=3, mq=9, job="bank", debt=1500000, money=200000, energy=8)
G.state["flags"]["lelah"] = 7
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
G.scene.sleep(0, 100, "kos")                       # 7 + 1 = 8: peringatan berat
for _ in range(5): G.step([])
print("lelah:", G.state["flags"]["lelah"], type(G.scene).__name__)
assert G.state["flags"]["lelah"] == 8
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
for _ in range(3): G.step([])
pygame.image.save(G.screen, os.path.join(out, "akhir_hud.png"))
# HP di pojok
G.scene.phone = __import__("phone").Phone(G.scene)
for _ in range(20): G.step([])
pygame.image.save(G.screen, os.path.join(out, "hp_pojok.png"))
G.scene.phone = None
G.state.update(energy=5, slot=3)
G.state["flags"]["lelah"] = 9                   # kelelahan kronis berhari-hari
G.scene.sleep(0, 100, "kos")                       # 9 + 1 = 10 -> ending
for _ in range(5): G.step([])
lewati_transisi()
print("scene:", type(G.scene).__name__)
assert type(G.scene).__name__ == "DialogScene"
ev = lambda: [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r", scancode=0)]
shots = 0
for k in range(40):
    for _ in range(60): G.step([])
    if type(G.scene).__name__ != "DialogScene":
        break
    bg = G.scene.lines[G.scene.k][0]
    if G.scene.k in (4, 10, 11, 15, 21):
        pygame.image.save(G.screen, os.path.join(out, f"akhir_{G.scene.k:02d}_{bg}.png")); shots += 1
    G.step(ev()); G.step(ev())
for _ in range(90): G.step([])
pygame.image.save(G.screen, os.path.join(out, "akhir_ending.png"))
print("akhir:", type(G.scene).__name__, "ending tersimpan:", "pundak" in G.settings.get("endings", []))
assert type(G.scene).__name__ == "EndingScene"
print("akhir ok")
