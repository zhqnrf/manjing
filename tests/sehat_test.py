"""Bar kesehatan: turun karena cedera/kelelahan, naik karena berobat/rawat inap, GPS ke klinik saat sakit parah."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, akhir, island, world  # noqa
G = main.Game()
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]


def tap(k, n=3):
    G.step(kd(k))
    for _ in range(n):
        G.step([])


def finish():
    for _ in range(8):
        if getattr(G.scene, "talk", None):
            G.scene.talk["i"] = len(G.scene.talk["lines"]) - 1
            G.scene.talk["chars"] = 999
            tap(pygame.K_RETURN)


def pick(part):
    m = G.scene.menu
    m.i = next(k for k, o in enumerate(m.options) if part.lower() in o[0].lower())
    tap(pygame.K_RETURN)
    finish()


G.state = engine.new_state("Yudi", 1, 1)
st = G.state
st.update(city="bandung", slot=0, mq=6, money=1000000)
st["flags"]["copet"] = True
assert akhir.sehat(st) == 100
akhir.cedera(st, 3)
assert akhir.sehat(st) == 70
akhir.cedera(st, 20)
assert akhir.sehat(st) == 40, "cedera saja tidak boleh menurunkan kesehatan di bawah 40%"
st["flags"]["lelah"] = 9                         # kelelahan kronis (bukan cedera) yang membuat sakit parah
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
G.scene.talk = None
pygame.image.save(G.screen, os.path.join(HERE, "shots", "hud_sehat.png"))
# GPS ke klinik saat sakit parah
tb, label = island.target_info(G.scene)
assert tb is not None and tb["type"] == "klinik", (tb and tb["type"], label)
# rawat inap
kl = next(b for b in world.CITIES["bandung"]["buildings"] if b["type"] == "klinik")
G.scene.at_klinik(kl)
pick("Rawat inap")
assert akhir.sehat(st) == 70 and st["energy"] == 100, akhir.sehat(st)      # 10% + 60%
# berobat (besoknya)
st["day"] += 1
st["slot"] = 0
G.scene.at_klinik(kl)
pick("Berobat")
assert akhir.sehat(st) == 100, akhir.sehat(st)
print("sehat ok")
