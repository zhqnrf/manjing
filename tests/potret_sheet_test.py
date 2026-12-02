"""Lembar potret: tiap tokoh x tiap ekspresi, untuk memeriksa wajah sesuai suasana."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, portrait  # noqa
G = main.Game()
WHO = sys.argv[1].split(",") if len(sys.argv) > 1 else ["Bapak", "Ibu", "Dinda", "Rani", "Laras", "Polisi", "Bayu", "Dimas"]
EX = ["normal", "senyum", "ketawa", "marah", "sedih", "kaget"]
cell = 150
sheet = pygame.Surface((cell * len(EX), cell * len(WHO)))
sheet.fill((40, 40, 60))
for r, w in enumerate(WHO):
    for c, e in enumerate(EX):
        img = portrait.get(w, e, 1.0)
        img = pygame.transform.scale(img, (cell - 10, int(img.get_height() * (cell - 10) / img.get_width())))
        sheet.blit(img, (c * cell + 5, r * cell + 5))
pygame.image.save(sheet, os.path.join(HERE, "shots", "potret_sheet.png"))
print("potret ok")
