"""Ulah Rani: transfer, pura-pura sakit, pinjol atas namamu, cemburu, dugem; 6x menuruti -> ending bucin."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, saga
G = main.Game()


def lewati_transisi():
    """Ending kini diawali layar transisi (TransisiEnding): tunggu sebentar lalu lanjut."""
    for i in range(120):
        if type(G.next_scene or G.scene).__name__ != "TransisiEnding":
            break
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)]
               if i > 55 and i % 4 == 0 else [])
    for _ in range(3):
        G.step([])
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
def tap(k, n=4):
    G.step(kd(k))
    for _ in range(n): G.step([])
def scene(): return type(G.next_scene or G.scene).__name__
def finish():
    for i in range(400):                            # ikut dugem -> diskotik: pulang duluan, lalu layar hasil
        if scene() not in ("DiskotikScene", "ResultScene"):
            break
        sc = G.scene
        if scene() == "DiskotikScene" and sc is G.scene and not getattr(sc, "selesai", None):
            G.step(kd(pygame.K_ESCAPE) if i % 3 == 0 else [])
        else:
            G.step(kd(pygame.K_RETURN) if i % 3 == 0 else [])
    for _ in range(3): G.step([])
    for _ in range(8):
        if G.scene.talk:
            G.scene.talk["i"] = len(G.scene.talk["lines"]) - 1; G.scene.talk["chars"] = 999
            tap(pygame.K_RETURN, 3)
G.state = engine.new_state("Yudi", 1, 1)
G.state.update(city="bandung", slot=1, mq=9, job="barista", debt=2000000, money=900000)
saga.rel(G.state)["laras"] = 20
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
for ev, title, pilih in (("rani_transfer", "TRANSFER", 0), ("rani_sakit", "SAKIT", 0), ("rani_pinjol", "PINJOL", 1),
                         ("rani_cemburu", "CEMBURU", 1), ("rani_dugem", "DUGEM", 0)):
    d0, m0, r0 = G.state["debt"], G.state["money"], saga.rel(G.state)["rani"]
    saga.run_event(G.scene, ev)
    finish()
    assert G.scene.menu and title in G.scene.menu.title, (ev, G.scene.menu and G.scene.menu.title)
    pygame.image.save(G.screen, os.path.join(out, f"{ev}.png"))
    G.scene.menu.i = pilih
    tap(pygame.K_RETURN, 4)
    finish()
    print(ev, "| uang", G.state["money"] - m0, "| utang", G.state["debt"] - d0, "| hati Rani", saga.rel(G.state)["rani"] - r0,
          "| turuti", G.state["flags"].get("rani_turuti", 0))
assert G.state["flags"]["rani_turuti"] == 5
# sekali lagi menuruti -> ending
saga.run_event(G.scene, "rani_transfer"); finish()
G.scene.menu.i = 0; tap(pygame.K_RETURN, 4); finish()
assert "end_bucin" in G.state.get("events", []), G.state.get("events")
saga.run_event(G.scene, "end_bucin")
for _ in range(5): G.step([])
lewati_transisi()
ev_ = lambda: [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r", scancode=0)]
k = 0
while scene() == "DialogScene" and k < 30:
    for _ in range(40): G.step([])
    if G.scene.k == 3:
        pygame.image.save(G.screen, os.path.join(out, "bucin_03.png"))
    G.step(ev_()); G.step(ev_()); k += 1
for _ in range(80): G.step([])
pygame.image.save(G.screen, os.path.join(out, "bucin_ending.png"))
print("akhir:", scene(), "galeri:", "bucin" in G.settings.get("endings", []))
assert scene() == "EndingScene"
# galeri muat 12
import scenes
G.change(scenes.GalleryScene(G))
for _ in range(10): G.step([])
pygame.image.save(G.screen, os.path.join(out, "galeri12.png"))
print("rani ok")
