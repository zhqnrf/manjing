"""Galeri Ending: pilih kartu, OK memutar ulang ending yang sudah terbuka lalu kembali ke galeri;
ending terkunci menolak; simpanan profil pemain tidak berubah."""
import os, sys, tempfile, json
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, saga  # noqa
G = main.Game()
st = engine.new_state("Rina", 1, 1)
st["gender"] = "p"
st.update(day=33, mq=12)
engine.save_game(st)
asli = open(engine.slot_path(1), encoding="utf-8").read()
ids = [e[0] for e in saga.ENDINGS]
G.settings["endings"] = [e for e in ids if e != "darah"]


def tekan(k=pygame.K_RETURN):
    G.step([pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)])


def ke_galeri():
    G.change(scenes.GalleryScene(G))
    for _ in range(40):
        G.step([])


# 1 ending terkunci menolak
ke_galeri()
scenes.GalleryScene.pilih = ids.index("darah")
tekan()
assert type(G.scene).__name__ == "GalleryScene" and G.scene.msg, G.scene.msg
pygame.image.save(G.screen, os.path.join(HERE, "shots", "galeri_pilih.png"))
print("1 ending terkunci tidak bisa diputar: ok")

# 2 tiap ending terbuka bisa ditonton sampai layar ending, lalu kembali ke galeri
for eid in ("utuh", "pulang", "pundak", "jodoh"):
    ke_galeri()
    scenes.GalleryScene.pilih = ids.index(eid)
    tekan()
    lihat = None
    for f in range(4000):
        nm = type(G.scene).__name__
        if nm == "EndingScene":
            lihat = (G.scene.eid, G.scene.title)
            for _ in range(80):
                G.step([])
            tekan()
            for _ in range(5):
                G.step([])
            break
        if hasattr(G.scene, "chars"):
            G.scene.chars = 999
        tekan() if f % 6 == 0 else G.step([])
    assert lihat and lihat[0] == eid, (eid, lihat, type(G.scene).__name__)
    assert type(G.scene).__name__ == "GalleryScene", (eid, type(G.scene).__name__)
    assert scenes.GalleryScene.pilih == ids.index(eid)
    print(f"2 tonton '{lihat[1]}' lalu kembali ke galeri: ok")
assert open(engine.slot_path(1), encoding="utf-8").read() == asli, "simpanan profil berubah!"
assert set(G.settings["endings"]) == set(ids) - {"darah"}
print("3 simpanan profil & daftar ending tidak berubah: ok")
print("galeri ok")
