import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, fx
from engine import SW, SH
G = main.Game()
def run(n):
    for _ in range(n): G.step([])
def save(n): pygame.image.save(G.screen, os.path.join(HERE, "shots", f"fx_{n}.png"))
G.state = engine.new_state("Budi", 1, 1); G.state.update(city="bandung", slot=0, mq=5)
G.state["flags"].update(copet=True)
G.change(city.CityScene(G)); run(30); G.scene.talk = None; run(5); save("kabut_pagi")
G.state["slot"] = 1; run(5); save("awan_siang")
G.state["slot"] = 3; run(5); save("kabut_malam")
G.state["slot"] = 1
fx.boom(500, 300, "ko", 1.5); fx.dust(500, 420, 16); run(6); save("gedebum")
run(60)
fx.explode(640, 360, 1.3); fx.smoke(640, 400, 20, 1.5); run(7); save("ledakan")
run(25); save("asap")
print("ok")
