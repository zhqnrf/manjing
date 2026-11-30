import os, sys, time
os.environ["SDL_VIDEODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
import portrait as P
sc = 3
names = list(P.SPECS)
exprs = ["normal", "senyum", "ketawa", "marah", "sedih", "kaget"]
t = time.time()
cols = 5
sheet = pygame.Surface((cols * P.PW * sc, 3 * (P.PH * sc + 30)))
for y in range(sheet.get_height()):
    k = y / sheet.get_height()
    pygame.draw.line(sheet, (int(80 + 60 * k), int(220 - 20 * k), 240), (0, y), (sheet.get_width(), y))
f = pygame.font.Font(None, 34)
moods = {"Raka": "senyum", "Ibu": "senyum", "Bang Codet": "marah", "Bu Siti": "ketawa", "Dimas": "ketawa",
         "Pak Kades": "senyum", "Bang Jali": "normal", "Sari": "kaget", "Cak Bogel": "ketawa", "Paman Darto": "senyum"}
for i, n in enumerate(names):
    img = pygame.transform.scale(P.make(P.SPECS[n], moods[n]), (P.PW * sc, P.PH * sc))
    x, y = (i % cols) * P.PW * sc, (i // cols) * (P.PH * sc + 30)
    sheet.blit(img, (x, y + 30))
    sheet.blit(f.render(n, True, (20, 20, 40)), (x + 10, y + 4))
for i, e in enumerate(exprs[:5]):
    img = pygame.transform.scale(P.make(P.SPECS["Raka"], e), (P.PW * sc, P.PH * sc))
    x, y = i * P.PW * sc, 2 * (P.PH * sc + 30)
    sheet.blit(img, (x, y + 30))
    sheet.blit(f.render("Raka: " + e, True, (20, 20, 40)), (x + 10, y + 4))
print("render", round(time.time() - t, 2))
pygame.image.save(sheet, os.path.join(HERE, "shots", "portraits.png"))
