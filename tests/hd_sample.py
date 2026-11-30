import os, sys, time
os.environ["SDL_VIDEODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
import hdsprite, sprites as sp, data, buildings as bl
t = time.time(); a = hdsprite.perantau(0); print("render", round(time.time() - t, 2), "s", a.get_size())
# perbandingan berdampingan, skala sama tinggi
W2, H2 = 640, 360
low = pygame.Surface((W2, H2))
[pygame.draw.line(low, (int(110+115*y/250), int(180+60*y/250), int(245+10*y/250)), (0, y), (W2, y)) for y in range(250)]
pygame.draw.rect(low, (170, 168, 160), (0, 250, W2, 20)); pygame.draw.rect(low, (62, 62, 68), (0, 270, W2, 90))
old = pygame.transform.scale(sp.person(data.PLAYER_LOOK, "idle", 0, 1), (64, 96))
low.blit(old, (150, 262 - 94))
low.blit(a, (430, 262 - 102))
scr = pygame.transform.scale(low, (1280, 720))
f = pygame.font.Font(None, 44)
scr.blit(f.render("SEKARANG", True, (20, 20, 40)), (250, 40))
scr.blit(f.render("CONTOH BARU", True, (20, 20, 40)), (800, 40))
pygame.image.save(scr, os.path.join(HERE, "shots", "hd_compare.png"))
big = pygame.transform.scale(a, (64 * 6, 104 * 6))
bg = pygame.Surface((64 * 6 + 40, 104 * 6 + 40)); bg.fill((120, 175, 230)); bg.blit(big, (20, 20))
pygame.image.save(bg, os.path.join(HERE, "shots", "hd_zoom.png"))
