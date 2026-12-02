"""Lembar interior semua jenis bangunan (terang penuh) untuk memeriksa detail."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, interior  # noqa
G = main.Game()
st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", slot=1)


class Fake:
    pass


sc = Fake()
sc.st = st
types = list(interior.STYLE)
out = os.path.join(HERE, "shots")
scr = pygame.Surface((1280, 720))
for part in range(0, len(types), 6):
    sheet = pygame.Surface((1280, 1080))
    for i, typ in enumerate(types[part:part + 6]):
        b = {"type": typ, "name": typ.upper(), "b": {"name": typ.upper()}}
        interior.draw(scr, sc, b, 100, 255)
        pygame.image.save(scr, os.path.join(out, f"int_{typ}.png"))
        sheet.blit(pygame.transform.smoothscale(scr, (640, 360)), ((i % 2) * 640, (i // 2) * 360))
    pygame.image.save(sheet, os.path.join(out, f"int_sheet_{part // 6}.png"))
print("interior ok", len(types))
