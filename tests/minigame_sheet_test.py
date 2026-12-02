"""Lembar kontrol visual semua minigame & layar perjalanan (latar harus detail, bukan polos)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, world  # noqa
from minigames import OjolScene, WarungScene, InterviewScene, TimingScene
from minigames2 import SortirScene, ParkirScene
from minigames3 import FishingScene, SambalScene, TypingScene, RondaScene
from minigames4 import CoffeeScene, MandiScene
from travel import TravelScene, TransitScene
import senja
G = main.Game()
G.state = engine.new_state("Yudi", 1, 1)
G.state["city"] = "bandung"
nop = lambda *a, **k: None
comp = next(iter(world.COMPANIES.values()))
MAKE = [
    ("ojol", lambda: OjolScene(G, nop)), ("warung", lambda: WarungScene(G, nop)),
    ("pasar", lambda: WarungScene(G, nop, 0.8, mode="sayur")), ("interview", lambda: InterviewScene(G, comp, nop)),
    ("t_sawah", lambda: TimingScene(G, "PANEN PADI", "SPASI", "sawah", 3000, nop)),
    ("t_tambang", lambda: TimingScene(G, "GALI", "SPASI", "tambang", 3000, nop)),
    ("t_sawit", lambda: TimingScene(G, "SAWIT", "SPASI", "sawit", 3000, nop)),
    ("t_bengkel", lambda: TimingScene(G, "SERVIS", "SPASI", "bengkel", 3000, nop)),
    ("t_kantor", lambda: TimingScene(G, "KANTOR", "SPASI", "kantor", 3000, nop)),
    ("t_pelabuhan", lambda: TimingScene(G, "KULI", "SPASI", "pelabuhan", 3000, nop)),
    ("sortir", lambda: SortirScene(G, nop)), ("parkir", lambda: ParkirScene(G, nop)),
    ("mancing", lambda: FishingScene(G, nop)), ("sambal", lambda: SambalScene(G, nop)),
    ("ketik", lambda: TypingScene(G, nop)), ("ronda", lambda: RondaScene(G, nop)),
    ("kopi", lambda: CoffeeScene(G, nop)), ("mandi", lambda: MandiScene(G, nop)),
    ("stasiun", lambda: TravelScene(G, "terminal")), ("transit", lambda: TransitScene(G, "bandung", "jakarta", 2, "Kereta")),
    ("senja_tidur", lambda: senja.SkyScene(G, nop, "tidur")), ("senja_buka", lambda: senja.SkyScene(G, nop, "buka")),
]
out = os.path.join(HERE, "shots")
for part in range(0, len(MAKE), 6):
    sheet = pygame.Surface((1280, 1080))
    for i, (name, mk) in enumerate(MAKE[part:part + 6]):
        G.change(mk())
        for _ in range(120):
            G.step([])
        img = G.screen.copy()
        pygame.image.save(img, os.path.join(out, f"mini_{name}.png"))
        sheet.blit(pygame.transform.smoothscale(img, (640, 360)), ((i % 2) * 640, (i // 2) * 360))
    pygame.image.save(sheet, os.path.join(out, f"mini_sheet_{part // 6}.png"))
print("minigame ok")
