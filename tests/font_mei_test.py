"""Font tetap bisa dibuat walau berkas font pygame hilang (folder _MEI exe terhapus saat game berjalan)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame
pygame.init(); pygame.display.set_mode((100, 100))
import engine
from pygame import pkgdata
engine.font(20)                                    # dibaca ke memori saat awal
asli = pkgdata.getResource
def hilang(*a, **k):
    raise FileNotFoundError(2, "No such file or directory", "_MEI/freesansbold.ttf")
pkgdata.getResource = hilang
_F = pygame.font.Font
def font_hilang(src, size):
    if src is None:
        raise FileNotFoundError(2, "No such file or directory", "_MEI/freesansbold.ttf")
    return _F(src, size)
pygame.font.Font = font_hilang
for n in (13, 37, 61, 99):
    s = pygame.Surface((300, 120))
    engine.text(s, "Halo Manjing", 5, 5, size=n)
    assert engine.font(n).size("Halo")[0] > 0
pygame.font.Font = _F; pkgdata.getResource = asli
print("font tanpa _MEI ok")
