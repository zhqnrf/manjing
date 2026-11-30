import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, city
G = main.Game()
def run(n=40):
    for _ in range(n): G.step([])
def save(name): pygame.image.save(G.screen, os.path.join(HERE, "shots", f"card_{name}.png"))
G.change(scenes.TitleScene(G)); run(260); save("title")
G.change(scenes.SettingsScene(G)); run(); save("settings")
G.change(scenes.GalleryScene(G)); run(); save("gallery")
G.state = engine.new_state("Budi", 1, 1); G.state.update(mq=5, city="bandung")
G.change(city.CityScene(G)); run()
G.scene.journal = 0; run(5); save("journal")
G.scene.journal = None
G.scene.say([("Ibu", "Hati-hati di rantau ya, Nak. Ibu doakan dari sini."), ("Raka", "Iya, Bu.")]); run(60); save("dialog")
print("ok")
