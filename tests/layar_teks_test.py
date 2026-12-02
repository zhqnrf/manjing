"""Lembar visual layar penuh teks: semua halaman bantuan, semua aplikasi HP, buku catatan, pengaturan, galeri."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, city, phone, saga, world  # noqa
G = main.Game()
out = os.path.join(HERE, "shots")
imgs = []


def snap(n=30):
    for _ in range(n):
        G.step([])
    imgs.append(G.screen.copy())


G.change(scenes.HelpScene(G))
snap(20)
for k in range(len(scenes.HELP_PAGES) - 1):
    G.scene.page = k + 1
    snap(14)
G.state = engine.new_state("Yudi", 1, 1)
st = G.state
st.update(city="bandung", slot=1, mq=12, job="barista", debt=900000, money=2500000, day=20, b2=10, cv=True,
          kendaraan="motor")
st["flags"].update(bab2=True, laras_met=True, rani_putus=True, copet=True, lelah=5)
saga.rel(st)["laras"] = 60
st["phone"] = [[d, "Ibu", f"Pesan ke-{d} dari Ibu: sudah makan, Nak?"] for d in range(1, 12)]
G.change(city.CityScene(G))
snap(20)
G.scene.talk = None
for pg in range(3):
    G.scene.journal = pg
    snap(6)
G.scene.journal = None
G.scene.phone = phone.Phone(G.scene)
snap(20)
for aid, *_ in phone.APPS:
    G.scene.phone = phone.Phone(G.scene)
    G.scene.phone.open_app(aid)
    snap(24)
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
G.scene.talk = None
import island
G.scene.bigmap = island.BigIslandMap(G.scene)
snap(10)
G.scene.bigmap = None
G.change(scenes.SettingsScene(G))
snap(20)
G.change(scenes.GalleryScene(G))
snap(20)
for part in range(0, len(imgs), 6):
    sheet = pygame.Surface((1280, 1080))
    for i, im in enumerate(imgs[part:part + 6]):
        sheet.blit(pygame.transform.smoothscale(im, (640, 360)), ((i % 2) * 640, (i // 2) * 360))
    pygame.image.save(sheet, os.path.join(out, f"teks_{part // 6}.png"))
print("layar teks ok", len(imgs))
