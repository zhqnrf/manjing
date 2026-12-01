"""HP: ikon pojok (klik membuka), HP di tengah + gantungan, header & tombol kembali, cerita Ibu lewat chat."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, hud, phone
G = main.Game()
out = os.path.join(HERE, "shots")
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]
def tap(k, n=4):
    G.step(kd(k))
    for _ in range(n): G.step([])
def shot(n): pygame.image.save(G.screen, os.path.join(out, n + ".png"))
G.state = engine.new_state("Yudi", 1, 1); G.state.update(city="bandung", slot=1, mq=9, job="barista", debt=2200000,
                                                         money=150000, salary_day=12, spp_due=11)
G.state["flags"].update(bayu_met=True)
G.state.setdefault("phone", []).append([3, "Dimas", "Bro, besok main futsal yuk."])
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
for _ in range(3): G.step([])
shot("hp2_ikon")
# klik ikon membuka HP
G.step([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=hud.PHONE_BTN.center)])
for _ in range(20): G.step([])
assert G.scene.phone is not None, "klik ikon tidak membuka HP"
shot("hp2_beranda")
tap(pygame.K_RETURN, 6); shot("hp2_kontak")
tap(pygame.K_RETURN, 6)                          # Ibu
tap(pygame.K_RETURN, 4)                          # tulis -> opsi pertama: Cerita dong, Bu
for _ in range(1): pass
shot("hp2_opsi")
tap(pygame.K_RETURN, 600)                        # kirim cerita, tunggu semua gelembung
th = phone.thread(G.state, "Ibu")
print("gelembung Ibu:", len(th), [(m, t[:28]) for m, t, d in th[:4]])
assert len(th) >= 4 and any(m is None for m, t, d in th)
shot("hp2_cerita")
tap(pygame.K_ESCAPE); tap(pygame.K_ESCAPE)
tap(pygame.K_RIGHT, 1); tap(pygame.K_RIGHT, 1); tap(pygame.K_RETURN, 8); shot("hp2_dompet")
tap(pygame.K_ESCAPE); tap(pygame.K_RIGHT, 1); tap(pygame.K_RETURN, 8); shot("hp2_misi")
print("hp2 ok")
