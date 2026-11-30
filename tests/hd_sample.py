import os, sys, time
os.environ["SDL_VIDEODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
import hdsprite
a = hdsprite.perantau(0); b = hdsprite.ibu(0)
sc = 5
bg = pygame.Surface((64 * sc * 2 + 60, 104 * sc + 40)); bg.fill((120, 175, 230))
bg.blit(pygame.transform.scale(a, (64 * sc, 104 * sc)), (20, 20))
bg.blit(pygame.transform.scale(b, (64 * sc, 104 * sc)), (64 * sc + 40, 20))
pygame.image.save(bg, os.path.join(HERE, "shots", "hd_zoom.png"))
