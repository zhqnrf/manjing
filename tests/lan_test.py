"""Tes LAN: dua game dalam satu proses, tersambung lewat 127.0.0.1."""
import os, sys, random, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
SHOTS = os.path.join(HERE, "shots")
import pygame, main, engine, lan, scenes

class Held:
    def __init__(self): self.keys = set()
    def __getitem__(self, k): return k in self.keys
engine.Input.update_held = lambda self: setattr(self, "held", self.fake)

H = main.Game(); H.input.fake = Held()
C = main.Game(); C.input.fake = Held()
def kd(k, u=""): return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode=u, scancode=0)
def name(g): return type(g.scene).__name__ if g.next_scene is None else type(g.next_scene).__name__

def step(n=1, h=(), c=(), hold_h=(), hold_c=()):
    for i in range(n):
        H.input.fake.keys = set(hold_h); C.input.fake.keys = set(hold_c)
        H.step([kd(k) for k in h] if i == 0 else [])
        C.step([kd(k, u) for k, u in c] if i == 0 else [])

H.change(lan.LanMenuScene(H)); C.change(lan.LanMenuScene(C)); step(15)
step(1, h=[pygame.K_RETURN]); step(15)
assert name(H) == "HostScene", name(H)
assert not H.scene.host.error, H.scene.host.error
print("host IP:", H.scene.ips)
step(1, c=[(pygame.K_DOWN, "")]); step(3); step(1, c=[(pygame.K_RETURN, "")]); step(60)
assert name(C) == "JoinScene", name(C)
print("room ditemukan otomatis:", [i[0] for i in C.scene.items[:-2]])
pygame.image.save(C.screen, os.path.join(SHOTS, "21_lan_join.png"))
pygame.image.save(H.screen, os.path.join(SHOTS, "22_lan_host.png"))
# ketik IP manual
C.scene.i = len(C.scene.items) - 2
step(1, c=[(pygame.K_RETURN, "")]); step(3)
assert C.scene.mode == "type"
for ch in "127.0.0.1":
    step(1, c=[(pygame.K_PERIOD if ch == "." else getattr(pygame, "K_" + ch), ch)])
step(1, c=[(pygame.K_RETURN, "")])
for _ in range(300):
    step(1)
    if name(H) == "NetSelectScene" and name(C) == "NetSelectScene":
        break
assert name(H) == "NetSelectScene" and name(C) == "NetSelectScene", (name(H), name(C), C.scene.err if hasattr(C.scene, "err") else "")
print("tersambung")
step(10)
step(1, c=[(pygame.K_d, "d")]); step(10)
assert H.scene.sel[1] == 2, H.scene.sel
step(1, h=[pygame.K_f]); step(10)
assert C.scene.ready[0]
pygame.image.save(C.screen, os.path.join(SHOTS, "23_lan_select.png"))
step(1, c=[(pygame.K_f, "f")])
step(20)
assert name(H) == "NetHostFight" and name(C) == "NetClientFight", (name(H), name(C))
print("gelut dimulai:", H.scene.f[0].d["name"], "vs", H.scene.f[1].d["name"])

random.seed(3)
for i in range(40000):
    hs = H.scene
    if hs.phase == "match" and hs.menu is not None:
        break
    a, b = hs.f
    hh, hc, ph, pc = [], [], [], []
    d = b.x - a.x
    if abs(d) > 34:
        hh.append(pygame.K_d if d > 0 else pygame.K_a)
        hc.append(pygame.K_LEFT if d > 0 else pygame.K_RIGHT)
    else:
        if i % 12 == 0: ph.append(random.choice([pygame.K_f, pygame.K_g, pygame.K_h, pygame.K_w]))
        if i % 15 == 0: pc.append((random.choice([pygame.K_j, pygame.K_k, pygame.K_l, pygame.K_UP]), ""))
        if i % 40 < 6: hc.append(pygame.K_DOWN)
    step(1, h=ph, c=pc, hold_h=hh, hold_c=hc)
    if i == 500:
        pygame.image.save(C.screen, os.path.join(SHOTS, "24_lan_fight_client.png"))
step(5)
hs, cs = H.scene, C.scene
print("pemenang:", hs.match_winner, "hp host-view", [f.hp for f in hs.f], "client-view", [f.hp for f in cs.f])
assert [f.hp for f in hs.f] == [f.hp for f in cs.f] and cs.match_winner == hs.match_winner
assert [f.wins for f in hs.f] == [f.wins for f in cs.f]
# tanding ulang
step(1, h=[pygame.K_RETURN]); step(20)
assert name(H) == "NetHostFight" and name(C) == "NetClientFight"
assert H.scene.phase == "intro"
print("tanding ulang ok")
# host ganti jagoan
H.scene.phase = "match"; H.scene.match_winner = 0; H.scene.pt = 61; step(3)
step(1, h=[pygame.K_DOWN]); step(2); step(1, h=[pygame.K_RETURN]); step(20)
assert name(H) == "NetSelectScene" and name(C) == "NetSelectScene", (name(H), name(C))
print("kembali ke pilih jagoan ok")
# teman keluar
step(1, c=[(pygame.K_ESCAPE, "")]); step(20)
assert name(C) == "TitleScene", name(C)
assert name(H) == "ResultScene" and H.scene.title == "KONEKSI TERPUTUS", name(H)
print("teman keluar -> host diberi tahu ok")
print("TES LAN LULUS")
