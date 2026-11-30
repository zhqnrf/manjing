import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, intro
G = main.Game(); G.change(intro.SplashScene(G))
for i in range(260):
    G.step([])
    if i in (70, 150, 250):
        pygame.image.save(G.screen, os.path.join(HERE, "shots", f"intro_{i}.png"))
print("scene setelah intro:", type(G.next_scene or G.scene).__name__)
for i in range(40): G.step([])
pygame.image.save(G.screen, os.path.join(HERE, "shots", "title_new.png"))
