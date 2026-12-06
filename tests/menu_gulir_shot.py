"""Menu panjang (toko baju, lemari penuh, 30 pilihan) tidak keluar layar; bisa digulir."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, gender, baju, scenes  # noqa
from engine import SH
G = main.Game()
st = engine.new_state("Cika", 1, 1)
st.update(gender="p", city="jakarta", mq=12, day=30, slot=0, money=9000000, job="admin")
gender.apply(st); G.state = st
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
sc = G.scene
sc.talk = None


class Rek:
    """Permukaan palsu: catat titik terbawah yang digambar menu."""


def gambar(nama):
    G.draw() if hasattr(G, "draw") else None
    pygame.image.save(G.screen, os.path.join(HERE, "shots", nama))


baju.menu_toko(sc, {"id": "mal"}, "atas")
for _ in range(3):
    G.step([])
gambar("menu_toko_atas.png")
d = baju.data(st)
d["punya"] = [k[0] for k in baju.KATALOG]
baju.menu_lemari(sc)
DOWN = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN, mod=0, unicode="", scancode=0)
for _ in range(17):
    G.step([DOWN])
G.step([])
gambar("menu_lemari_gulir.png")
m = sc.menu
assert m.i >= 17 and getattr(m, "atas", 0) > 0, (m.i, getattr(m, "atas", 0))
# 30 pilihan: panel tidak melewati bawah layar
sc.menu = scenes.Menu("UJI", [(f"Pilihan {k}", k) for k in range(30)], lambda v: None, lambda: None, ["info"])
surf = pygame.Surface((1280, 720))
sc.menu.draw(surf)
bawah = max(y for y in range(720) if surf.get_at((640, y))[:3] != (0, 0, 0))
assert bawah < SH - 10, bawah
print("menu gulir ok")
