import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, minigames
G = main.Game()
G.state = engine.new_state("Budi", 1, 1)
for mode in ("sayur", "warung"):
    G.change(minigames.WarungScene(G, lambda r: None, mode=mode))
    for _ in range(330): G.step([])
    sc = G.scene
    want = next((c["want"] for c in sc.cust if c and c["arrived"]), 0)
    G.step([pygame.event.Event(pygame.KEYDOWN, key=[pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4][want], unicode=str(want + 1), mod=0, scancode=0)])
    for _ in range(8): G.step([])
    pygame.image.save(G.screen, os.path.join(HERE, "shots", f"mg_{mode}.png"))
print("ok")
