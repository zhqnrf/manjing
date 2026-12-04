"""Update versi HP (APK): cek mencari Manjing.apk, OK membuka halaman unduhan di browser, pesan petunjuk tampil."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["ANDROID_PRIVATE"] = tempfile.mkdtemp()          # tiru HP Android
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, updater, scenes, engine  # noqa
assert updater.ANDROID and updater.ASSET == "Manjing.apk" and updater.bisa_update()
assert engine.hp_teks("Enter: lanjut") == "OK: lanjut" and engine.hp_teks("Tekan H untuk HP") == "Sentuh tombol HP"
print("1 mode HP: cari Manjing.apk, petunjuk tombol diganti: ok")
G = main.Game()
u = updater.UPDATER
u.state, u.latest, u.url, u.size, u.notes = "available", "9.9.9", "https://github.com/zhqnrf/manjing/releases/download/v9.9.9/Manjing.apk", 34000000, "Perbaikan"
dibuka = []
updater.buka_url = lambda url: dibuka.append(url) or True
sc = scenes.UpdateScene(G)
G.change(sc)
for _ in range(40):
    G.step([])
assert u.state == "available", u.state                       # HP tidak mengunduh sendiri
G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
for _ in range(3):
    G.step([])
assert dibuka == [u.url] and sc.dibuka, (dibuka, sc.dibuka)
pygame.image.save(G.screen, os.path.join(HERE, "shots", "update_apk.png"))
print("2 OK membuka halaman unduhan APK di browser: ok")
print("update apk ok")
