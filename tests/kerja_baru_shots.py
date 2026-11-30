import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, minigames
G = main.Game()
out = os.path.join(HERE, "shots")
for k in ("tambang", "sawit", "bengkel"):
    sc = minigames.TimingScene(G, k.upper(), "tes", k, 1000, lambda r: None)
    sc.perfect, sc.good, sc.anim, sc.count = 5, 2, 15, 0
    G.change(sc)
    for _ in range(3): G.step([])
    sc.anim = 15
    G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"kerja_{k}.png"))
print("ok")
