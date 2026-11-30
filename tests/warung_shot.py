import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, minigames
G = main.Game()
G.change(minigames.WarungScene(G, lambda r: None))
for i in range(700):
    G.step([])
pygame.image.save(G.screen, os.path.join(HERE, "shots", "20_warung_wait.png"))
print([ (c["want"], c["arrived"]) if c else None for c in G.scene.cust])
