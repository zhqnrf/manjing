"""Update versi HP (APK): cek mencari Manjing.apk, OK mengunduh APK di dalam game (animasi + kemajuan),
selesai -> petunjuk memasang dari File Saya > Download."""
import io, os, sys, tempfile, time
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["ANDROID_PRIVATE"] = tempfile.mkdtemp()          # tiru HP Android
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, updater, scenes, engine  # noqa
assert updater.ANDROID and updater.ASSET == "Manjing.apk" and updater.bisa_update()
assert engine.hp_teks("Enter: lanjut") == "OK: lanjut" and engine.hp_teks("Tekan H untuk HP") == "Sentuh tombol HP"
print("1 mode HP: cari Manjing.apk, petunjuk tombol diganti: ok")
G = main.Game()
u = updater.UPDATER
ISI = b"PK" + b"x" * 3_000_000
u.state, u.latest, u.url, u.size, u.notes = ("available", "9.9.9",
    "https://github.com/zhqnrf/manjing/releases/download/v9.9.9/Manjing.apk", len(ISI), "Perbaikan")
tujuan = os.path.join(tempfile.mkdtemp(), "Manjing-9.9.9.apk")
updater.Updater._apk_target = lambda self: (tujuan, open(tujuan, "wb"))


class Pelan(io.BytesIO):                                   # tiruan unduhan lambat
    def read(self, n=-1):
        time.sleep(0.01)
        return super().read(n)
    def geturl(self):
        return "https://release-assets.githubusercontent.com/x"
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False


updater.urllib.request.urlopen = lambda req, timeout=0, context=None: Pelan(ISI)
sc = scenes.UpdateScene(G)
G.change(sc)
for _ in range(10):
    G.step([])
assert u.state == "available", u.state
G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
for _ in range(20):
    G.step([])
assert u.state == "downloading", u.state
pygame.image.save(G.screen, os.path.join(HERE, "shots", "update_apk_unduh.png"))
print("2 OK mengunduh APK di dalam game (animasi): ok")
for _ in range(600):
    G.step([])
    if u.state != "downloading":
        break
    time.sleep(0.005)
assert u.state == "ready", (u.state, u.error)
assert os.path.getsize(tujuan) == len(ISI)
for _ in range(5):
    G.step([])
pygame.image.save(G.screen, os.path.join(HERE, "shots", "update_apk_selesai.png"))
G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
for _ in range(3):
    G.step([])
assert type(G.scene).__name__ == "TitleScene", type(G.scene).__name__
print("3 selesai: petunjuk pasang dari Download, OK kembali ke menu: ok")
print("update apk ok")
