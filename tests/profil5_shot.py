"""Menu PILIH PROFIL punya 5 slot dan muat di layar; profil 5 bisa disimpan & dimuat."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes  # noqa
G = main.Game()
st = engine.new_state("Lima", 1, 5); engine.save_game(st)
assert engine.load_game(5)["name"] == "Lima"
G.change(scenes.ProfileScene(G))
for _ in range(10):
    G.step([])
vals = [o[1] for o in G.scene.menu.options]
assert vals == [1, 2, 3, 4, 5, None], vals
assert "Lima" in G.scene.menu.options[4][0]
pygame.image.save(G.screen, os.path.join(HERE, "shots", "profil5.png"))
print("profil 5 ok")
