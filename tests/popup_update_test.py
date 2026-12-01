"""Popup ajakan update muncul sekali di menu utama saat ada versi baru; tombol berfungsi."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, scenes, updater
G = main.Game()
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
U = updater.UPDATER
U.state, U.latest = "available", "9.9.9"
U.notes = "- Tiap perusahaan punya gedung sendiri dan minigame sesuai pekerjaan.\n- Tiket kereta murah dengan animasi naik kereta."
G.change(scenes.TitleScene(G))
for _ in range(40): G.step([])
assert G.scene.popup is not None, "popup tidak muncul"
pygame.image.save(G.screen, os.path.join(HERE, "shots", "popup_update.png"))
G.step(kd(pygame.K_RIGHT)); G.step([])
assert G.scene.popup["i"] == 1
G.step(kd(pygame.K_RETURN))
for _ in range(5): G.step([])
assert type(G.scene).__name__ == "TitleScene" and G.scene.popup is None, "Nanti saja gagal"
# tidak muncul lagi di sesi yang sama
G.change(scenes.TitleScene(G))
for _ in range(20): G.step([])
assert getattr(G.scene, "popup", None) is None
# Update sekarang -> layar update
G.update_prompted = False
G.change(scenes.TitleScene(G))
for _ in range(30): G.step([])
G.step(kd(pygame.K_RETURN))
for _ in range(5): G.step([])
print("setelah Update sekarang:", type(G.scene).__name__)
assert type(G.scene).__name__ == "UpdateScene"
print("popup update ok")
