"""Sahabat di kampung: Bayu (cowok) / Wulan (cewek), obrolan bertahap, patungan, ikut pamit."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, teman, kisah, gender
G = main.Game()
isl = island.get_island()
out = os.path.join(HERE, "shots")
for g in ("l", "p"):
    b = isl.building_by_id("rumah_bayu")
    dx, dy = b["door"]
    x, y = isl.free_near(dx * 16 + 8, (dy + 2) * 16 + 4)
    G.state = engine.new_state("Budi", 1, 1); G.state.update(city="desa", slot=1, mq=1, pos=[x, y], money=100000, gender=g)
    gender.apply(G.state)
    G.change(city.CityScene(G))
    for _ in range(40): G.step([])
    G.scene.talk = None
    for _ in range(3): G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"teman_luar_{g}.png"))
    m0 = G.state["money"]
    for i in range(4):
        G.state["day"] += 1
        lines = teman.talk(G.state)
    print(g, "uang +", G.state["money"] - m0, "| baris:", gender.tx(lines[0][0]), "-", gender.tx(lines[0][1])[:50])
    assert G.state["money"] - m0 == 30000
    G.scene.at_teman(G.scene.near())
    for _ in range(3): G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"teman_menu_{g}.png"))
    G.scene.menu = None
    # ikut pamit
    px, py = isl.spawn_for("desa", ("kapal",))
    G.state.update(pos=[px, py], mq=2, money=250000)
    G.change(city.CityScene(G))
    for _ in range(20): G.step([])
    G.scene.talk = None
    kisah.pamitan(G.scene, lambda: None)
    ev = lambda: [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r", scancode=0)]
    for k in range(9):
        for _ in range(60): G.step([])
        G.step(ev()); G.step(ev())
    for _ in range(80): G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"teman_pamit_{g}.png"))
    print("  pamit baris:", G.scene.talk and gender.tx(G.scene.talk["lines"][G.scene.talk["i"]][0]), "extras", len(G.scene.extras))
print("teman ok")
