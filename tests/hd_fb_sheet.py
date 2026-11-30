import os, sys
os.environ["SDL_VIDEODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
import hdpeople as hp, data, world
looks = [data.PLAYER_LOOK, world.LOOKS["Ibu"], world.LOOKS["Bang Jali"], world.LOOKS["Pak Kades"], world.LOOKS["Dimas"]]
cols = [("bawah", 0, False), ("bawah", 1, True), ("bawah", 3, True), ("atas", 0, False), ("atas", 1, True),
        ("kanan", 1, True)]
sc = 3
s = pygame.Surface((len(cols) * 66 * sc, len(looks) * 106 * sc)); s.fill((120, 170, 220))
for r, lk in enumerate(looks):
    for c, (d, f, w) in enumerate(cols):
        s.blit(pygame.transform.scale(hp.person_view(lk, d, f, w), (64 * sc, 104 * sc)), (c * 66 * sc, r * 106 * sc))
pygame.image.save(s, os.path.join(HERE, "shots", "hd_fb.png"))
print("ok")
