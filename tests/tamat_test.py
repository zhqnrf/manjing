"""Badge TAMAT di daftar profil, 'Lihat ending' hanya menampilkan ending; adegan Pos Ronda v2."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, akhir
G = main.Game()


def lewati_transisi():
    """Ending kini diawali layar transisi (TransisiEnding): tunggu sebentar lalu lanjut."""
    for i in range(120):
        if type(G.next_scene or G.scene).__name__ != "TransisiEnding":
            break
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)]
               if i > 55 and i % 4 == 0 else [])
    for _ in range(3):
        G.step([])
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
def tap(k, n=4):
    G.step(kd(k))
    for _ in range(n): G.step([])
def scene(): return type(G.next_scene or G.scene).__name__
# profil 1 tamat lewat ending sungguhan (Darah), profil 2 masih jalan
G.state = engine.new_state("Yudi", 1, 1); engine.save_game(G.state)
akhir.darah(type("S", (), {"st": G.state, "game": G})())
for _ in range(5): G.step([])
lewati_transisi()
while scene() == "DialogScene":
    G.scene.k = len(G.scene.lines) - 1; G.scene.chars = 999
    tap(pygame.K_RETURN, 3)
for _ in range(80): G.step([])
assert scene() == "EndingScene"
st2 = engine.new_state("Cika", 1, 2); st2["gender"] = "p"; engine.save_game(st2)
G.change(scenes.ProfileScene(G))
for _ in range(10): G.step([])
print("badges:", G.scene.menu.badges)
assert 0 in G.scene.menu.badges and "TAMAT" in G.scene.menu.badges[0][0]
pygame.image.save(G.screen, os.path.join(out, "profil_tamat.png"))
tap(pygame.K_RETURN, 6)                     # pilih profil 1
labels = [o[0] for o in G.scene.menu.options]
print("opsi:", labels)
assert labels[0].startswith("Lihat ending") and not any(l == "Lanjutkan" for l in labels)
tap(pygame.K_RETURN, 20)                    # lihat ending
assert scene() == "EndingScene" and G.scene.view
for _ in range(70): G.step([])
tap(pygame.K_RETURN, 6)
print("setelah lihat ending:", scene())
assert scene() == "ProfileScene"
# adegan Pos Ronda v2
for bg in ("ronda", "ronda_ribut", "ronda_sunyi"):
    d = scenes.DialogScene(G, [(bg, "", "tes")], lambda: None)
    G.change(d)
    for _ in range(40): G.step([])
    pygame.image.save(G.screen, os.path.join(out, f"v2_{bg}.png"))
print("tamat ok")
