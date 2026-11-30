import os, sys, time, random
os.environ["SDL_VIDEODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
import hdpeople as hp, data, world, sprites as sp
poses = [("idle",0),("walk",0),("walk",1),("walk",3),("punch",0),("kick",0),("block",0),("hurt",0),("jump",0),("ride",0)]
looks = [data.PLAYER_LOOK, world.LOOKS["Ibu"], data.fighter("codet")["look"], world.LOOKS["Bang Jali"],
         world.LOOKS["Bu Siti"], world.LOOKS["Pak Kades"]]
random.seed(3); looks += [sp.random_look() for _ in range(2)]
sc = 2
t = time.time()
sheet = pygame.Surface((len(poses) * 66 * sc, len(looks) * 106 * sc)); sheet.fill((120, 170, 220))
for r, lk in enumerate(looks):
    for c, (po, fr) in enumerate(poses):
        sheet.blit(pygame.transform.scale(hp.person(lk, po, fr, 1), (64 * sc, 104 * sc)), (c * 66 * sc, r * 106 * sc))
print("render", round(time.time() - t, 2), "s untuk", len(poses) * len(looks))
pygame.image.save(sheet, os.path.join(HERE, "shots", "hd_people.png"))
