"""HP sungguhan: beranda, chat (kirim & balasan), dompet, galeri, musik; buku catatan; status kerja."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, saga, story
G = main.Game()
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
def tap(k, n=4):
    G.step(kd(k))
    for _ in range(n): G.step([])
def shot(n):
    pygame.image.save(G.screen, os.path.join(out, n + ".png"))
# awal game (desa, belum kerja): HP tetap bisa dibuka
G.state = engine.new_state("Yudi", 1, 1); G.state.update(city="desa", slot=1, mq=1, money=120000)
G.state["flags"]["bayu_met"] = True
G.state.setdefault("phone", []).append([1, "Dimas", "Bro, kalau sudah di Jawa kabari ya. Aku di Bandung."])
G.state["galeri"] = ["bekal", "gelang", "kaos"]
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
tap(pygame.K_h, 20); assert G.scene.phone is not None
shot("hp_beranda")
tap(pygame.K_RETURN, 6)                 # Chat
shot("hp_chat_daftar")
tap(pygame.K_RETURN, 6)                 # Ibu
tap(pygame.K_RETURN, 4)                 # tulis
shot("hp_chat_tulis")
tap(pygame.K_RETURN, 90)                # kirim, tunggu balasan
th = __import__("phone").thread(G.state, "Ibu")
print("thread Ibu:", th[-2:])
assert th[-1][0] is False and th[-2][0] is True
shot("hp_chat_obrolan")
tap(pygame.K_ESCAPE); tap(pygame.K_ESCAPE)
for k in (pygame.K_RIGHT, pygame.K_RIGHT, pygame.K_RIGHT, pygame.K_RIGHT, pygame.K_RIGHT):
    tap(k, 1)
tap(pygame.K_RETURN, 6)                 # Galeri
shot("hp_galeri")
tap(pygame.K_ESCAPE, 2)
tap(pygame.K_h, 16)
assert G.scene.phone is None
# sudah kerja: dompet + chip + panah ke kantor
G.state.update(job="bank", mq=9, debt=2500000, salary_day=13, slot=0, city="jakarta", pos=None)
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
for _ in range(3): G.step([])
print("target:", story.target(G.state, open_world=True))
shot("kerja_chip")
tap(pygame.K_h, 20); tap(pygame.K_RIGHT, 1); tap(pygame.K_RIGHT, 1); tap(pygame.K_RETURN, 6)
shot("hp_dompet")
tap(pygame.K_ESCAPE, 2); tap(pygame.K_h, 16)
G.state["slot"] = 2
print("target sore:", story.target(G.state, open_world=True))
for p in range(3):
    G.scene.journal = p
    for _ in range(3): G.step([])
    shot(f"catatan_{p}")
G.scene.journal = None
print("hp ok")
