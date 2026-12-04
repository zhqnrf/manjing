"""Buat assets/presplash.png: layar loading pembuka APK (ditampilkan Android sebelum Python siap)."""
import os, sys, random
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, scenes, intro, sprites as sp  # noqa
from engine import SW, SH, W, H, text

random.seed(7)
G = main.Game()
sc = scenes.TitleScene(G)
sc.t = 240
sc.walkers = []
low = pygame.Surface((W, H))
sc.draw(low)
sp_flush = getattr(sp, "flush", None)
out = pygame.transform.scale(low, (SW, SH))
if sp_flush:
    try:
        sp_flush(out)
    except TypeError:
        pass
# gelapkan sedikit supaya logo & tulisan menonjol
dim = pygame.Surface((SW, SH), pygame.SRCALPHA); dim.fill((10, 6, 20, 70)); out.blit(dim, (0, 0))
logo = pygame.Surface((intro.LW, intro.LH), pygame.SRCALPHA)
intro.draw_logo(logo, intro.LW // 2, intro.LH // 2, 0, wobble=False)
lw, lh = int(SW * 0.95), int(SH * 0.95)
out.blit(pygame.transform.scale(logo, (lw, lh)), ((SW - lw) // 2, 250 - lh // 2))
text(out, "Merantau, bekerja, pulang membawa rumah.", SW // 2, 400, 34, (255, 230, 190), "center")
# titik-titik memuat
by = 480
for k, c in enumerate([(255, 214, 90), (255, 160, 90), (230, 110, 150)]):
    pygame.draw.circle(out, (0, 0, 0), (SW // 2 - 40 + k * 40, by + 4), 11)
    pygame.draw.circle(out, c, (SW // 2 - 40 + k * 40, by), 11)
text(out, "Menyiapkan perantauan...", SW // 2, by + 34, 28, (235, 235, 245), "center")
text(out, "Pembukaan pertama butuh beberapa detik", SW // 2, by + 70, 22, (190, 180, 200), "center")
pygame.image.save(out, os.path.join(HERE, "..", "assets", "presplash.png"))
print("presplash ok", out.get_at((5, 5)), out.get_at((5, SH - 5)))
