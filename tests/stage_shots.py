"""Screenshot tiap baris adegan pembuka (dalam rumah, beranimasi)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, gender, story
G = main.Game()
def run(n):
    for _ in range(n): G.step([])
for g, nm in (("l", "Raka"), ("p", "Sekar")):
    G.state = engine.new_state(nm, 1, 1); G.state["gender"] = g
    gender.apply(G.state)
    lines = story.INTRO[:1] + gender.opening(G.state) + story.INTRO[1:3]
    G.change(scenes.DialogScene(G, lines, lambda: None)); run(5)
    sc = G.scene
    for k in range(1, len(lines)):
        sc.k = k; sc.chars = 0; sc.enter_line()
        run(60)
        pygame.image.save(G.screen, os.path.join(HERE, "shots", f"stage_{g}_{k:02d}.png"))
    print(g, "ok", len(lines))
