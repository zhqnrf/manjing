import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga
G = main.Game()
G.state = engine.new_state("Budi", 1, 1); G.state.update(job="bank", mq=13, money=5000000, city="bandung")
G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]
saga.propose(G.scene); [G.step([]) for _ in range(5)]
kd = lambda: pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)
for i in range(60):
    sc = G.scene
    if type(sc).__name__ != "DialogScene":
        break
    if "tersedu" in sc.lines[sc.k][2]:
        for _ in range(80): G.step([])
        pygame.image.save(G.screen, os.path.join(HERE, "shots", "27_ibu_nangis.png"))
        break
    G.step([kd()]); [G.step([]) for _ in range(3)]; G.step([kd()]); [G.step([]) for _ in range(3)]
print("ok")
