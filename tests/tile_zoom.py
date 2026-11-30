import os, sys
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
K = r"D:\Games\SimulatorWNI\assets\kenney"
f = pygame.font.Font(None, 18)
path, name, cols_total, c0, c1, r0, r1, sc = sys.argv[1], sys.argv[2], int(sys.argv[3]), *map(int, sys.argv[4:9])
img = pygame.image.load(K + path)
out = pygame.Surface(((c1 - c0) * 16 * sc, (r1 - r0) * 16 * sc)); out.fill((255, 0, 255))
for r in range(r0, r1):
    for c in range(c0, c1):
        t = img.subsurface((17 * c, 17 * r, 16, 16))
        out.blit(pygame.transform.scale(t, (16 * sc, 16 * sc)), ((c - c0) * 16 * sc, (r - r0) * 16 * sc))
        out.blit(f.render(str(r * cols_total + c), True, (255, 255, 255), (0, 0, 0)), ((c - c0) * 16 * sc + 1, (r - r0) * 16 * sc + 1))
pygame.image.save(out, f"tests/shots/zoom_{name}.png")
