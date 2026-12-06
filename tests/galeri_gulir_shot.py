"""Galeri Ending 17 kartu: digulir, tidak menabrak teks petunjuk."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, saga, scenes  # noqa
G = main.Game()
G.settings["endings"] = [e[0] for e in saga.ENDINGS[::2]]
G.change(scenes.GalleryScene(G))
for _ in range(30):
    G.step([])
DOWN = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN, mod=0, unicode="", scancode=0)
for k in range(9):
    for _ in range(4):
        G.step([])
    if k in (0, 8):
        G.draw() if hasattr(G, "draw") else None
        pygame.image.save(G.screen, os.path.join(HERE, "shots", f"galeri_gulir_{k}.png"))
    if k < 8:
        G.step([DOWN])
assert scenes.GalleryScene.atas == (len(saga.ENDINGS) + 1) // 2 - scenes.GalleryScene.BARIS, scenes.GalleryScene.atas
print("galeri gulir ok")
