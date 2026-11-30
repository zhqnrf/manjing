import os, sys
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame; pygame.init(); pygame.display.set_mode((10, 10))
K = r"D:\Games\SimulatorWNI\assets\kenney"
f = pygame.font.Font(None, 14)
def sheet(path, name, sp, scale=3, part=None):
    img = pygame.image.load(path)
    w, h = img.get_size()
    cols, rows = (w + sp) // (16 + sp), (h + sp) // (16 + sp)
    print(name, w, h, "->", cols, "x", rows)
    r0, r1 = part or (0, rows)
    out = pygame.Surface((cols * 16 * scale, (r1 - r0) * 16 * scale)); out.fill((255, 0, 255))
    for r in range(r0, r1):
        for c in range(cols):
            t = img.subsurface(((16 + sp) * c, (16 + sp) * r, 16, 16))
            out.blit(pygame.transform.scale(t, (16 * scale, 16 * scale)), (c * 16 * scale, (r - r0) * 16 * scale))
            out.blit(f.render(str(r * cols + c), True, (255, 255, 255), (0, 0, 0)), (c * 16 * scale + 1, (r - r0) * 16 * scale + 1))
    pygame.image.save(out, f"tests/shots/tiles_{name}.png")
sheet(K + r"\rpg-urban-pack\Tilemap\tilemap.png", "urban", 1)
sheet(K + r"\roguelike-modern-city\Tilemap\tilemap.png", "city", 1)
sheet(K + r"\roguelike-rpg-pack\Spritesheet\roguelikeSheet_transparent.png", "rpg_a", 1, 2, (0, 16))
sheet(K + r"\roguelike-rpg-pack\Spritesheet\roguelikeSheet_transparent.png", "rpg_b", 1, 2, (16, 31))
