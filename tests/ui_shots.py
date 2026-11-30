import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, minigames
G = main.Game()
def run(n):
    for _ in range(n): G.step([])
def save(n): pygame.image.save(G.screen, os.path.join(HERE, "shots", f"ui_{n}.png"))
G.change(scenes.TitleScene(G)); run(260); save("title")
G.change(scenes.GenderScene(G, 1)); run(30); save("gender")
G.state = engine.new_state("Budi", 1, 1)
G.change(minigames.WarungScene(G, lambda r: None)); run(30); save("warung_intro"); run(330); save("warung")
print("ok")
