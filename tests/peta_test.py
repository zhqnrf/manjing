"""Layar peta perjalanan: peta utuh, semua tujuan bisa dipilih & terlihat (bergulir), tidak crash di kota mana pun."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, world, travel  # noqa
G = main.Game()
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
shots = []
for cid in world.CITIES:
    for kind in ("kapal", "stasiun"):
        G.state = engine.new_state("Yudi", 1, 1)
        G.state.update(city=cid, money=10000000, mq=6)
        G.state["flags"].update(merantau=True)
        sc = travel.TravelScene(G, kind)
        G.change(sc)
        for _ in range(40):
            G.step([])
        for k in range(len(sc.dests)):                 # gulir ke setiap tujuan: tidak boleh crash
            for _ in range(2):
                G.step([])
            if cid == "desa" and kind == "kapal":
                shots.append(G.screen.copy())
            if k < len(sc.dests) - 1:
                G.step(kd(pygame.K_DOWN))
        if sc.dests:
            assert sc.i == len(sc.dests) - 1, (cid, kind, sc.i)
        mx, my, mw, mh = sc.map_rect()
        assert my + mh <= (engine.SH - 220) // engine.S + 1, "peta tertutup panel"
sheet = pygame.Surface((1280, 360 * ((len(shots) + 1) // 2)))
for i, im in enumerate(shots):
    sheet.blit(pygame.transform.smoothscale(im, (640, 360)), ((i % 2) * 640, (i // 2) * 360))
pygame.image.save(sheet, os.path.join(out, "peta_sheet.png"))
print("peta ok")
