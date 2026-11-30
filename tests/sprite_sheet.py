import os, sys, random
os.environ["SDL_VIDEODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
import sprites as sp, data
poses = [("idle",0),("walk",0),("walk",1),("walk",3),("punch",0),("kick",0),("block",0),("hurt",0),("jump",0),("ride",0),("special",0)]
looks = [f["look"] for f in data.FIGHTERS] + [data.LOOK_RATNA, data.LOOK_SITI, data.LOOK_RT, data.LOOK_HRD]
random.seed(4); looks += [sp.random_look() for _ in range(5)]
sc = 4
sheet = pygame.Surface((len(poses) * 34 * sc, len(looks) * 50 * sc)); sheet.fill((120, 160, 200))
for r, lk in enumerate(looks):
    for c, (po, fr) in enumerate(poses):
        img = pygame.transform.scale(sp.person(lk, po, fr, 1), (32 * sc, 48 * sc))
        sheet.blit(img, (c * 34 * sc, r * 50 * sc))
pygame.image.save(sheet, os.path.join(HERE, "shots", "sheet.png"))
