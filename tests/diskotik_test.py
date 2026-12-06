"""Diskotik: menuruti ajakan dugem Rani -> masuk diskotik Neon 99. Joget pas dentuman, Rani terus pesan ke tagihanmu,
pulang duluan (Pulang 2x) atau sampai jam 3; hasil memotong uang & energi; versi tokoh cewek pasangannya Reza."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, diskotik  # noqa
OUT = os.path.join(HERE, "shots"); os.makedirs(OUT, exist_ok=True)
G = main.Game()
K = lambda k: pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def nama():
    return type(G.next_scene or G.scene).__name__


def ajak(gd="l", uang=900000):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="bandung", slot=3, mq=9, money=uang, energy=100, job="barista")
    gender.apply(st)
    G.state = st
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    G.scene.talk = None
    saga.run_event(G.scene, "rani_dugem")
    for _ in range(10):
        if G.scene.talk:
            G.scene.talk["i"] = len(G.scene.talk["lines"]) - 1; G.scene.talk["chars"] = 999
            G.step([K(pygame.K_RETURN)]); G.step([])
    assert G.scene.menu and "DUGEM" in G.scene.menu.title, G.scene.menu
    G.scene.menu.i = 0
    G.step([K(pygame.K_RETURN)])
    for _ in range(4):
        G.step([])
    assert isinstance(G.scene, diskotik.DiskotikScene), nama()
    return st, G.scene


def ke_kota():
    for _ in range(300):
        if nama() not in ("DiskotikScene", "ResultScene"):        # kembali ke kota (malam: bisa langsung dicegat preman)
            return
        G.step([K(pygame.K_RETURN)]); G.step([])
    raise AssertionError(nama())


# 1 ikut -> diskotik; joget pas dentuman; Rani pesan; pulang duluan
st, d = ajak()
assert d.pasangan == "Rani" and d.tagihan == 150000
for _ in range(60 * 12):
    G.step([K(pygame.K_RETURN)] if d.f % diskotik.KETUKAN == diskotik.KETUKAN - 1 else [])
assert d.pas >= 15 and d.salah == 0, (d.pas, d.salah)
assert d.tagihan > 150000, d.tagihan                       # Rani sudah pesan lagi
pygame.image.save(G.screen, os.path.join(OUT, "diskotik.png"))
G.step([K(pygame.K_ESCAPE)]); G.step([])
assert not d.selesai                                        # sekali: cuma tanya
G.step([K(pygame.K_ESCAPE)])
assert d.selesai and d.selesai["pulang_awal"], d.selesai
tg = d.tagihan
for _ in range(45):
    G.step([])
G.step([K(pygame.K_RETURN)])
ke_kota()
assert st["money"] == 900000 - tg and st["energy"] == 80 and st["flags"]["diskotik_n"] == 1, (st["money"], st["energy"])
print("1 ikut dugem -> diskotik, joget pas, Rani pesan, pulang duluan: ok", tg)

# 2 sampai jam 3 dengan saldo pas-pasan: saldo habis, Rani manyun, tagihan tidak melebihi saldo
st, d = ajak(uang=200000)
for _ in range(diskotik.DURASI + 5):
    G.step([])
assert d.selesai and not d.selesai["pulang_awal"] and d.selesai["jam"] == "03.00", d.selesai
assert d.habis and d.tagihan <= 200000, (d.habis, d.tagihan)
for _ in range(45):
    G.step([])
G.step([K(pygame.K_RETURN)])
ke_kota()
assert st["money"] >= 0 and st["energy"] == 60, (st["money"], st["energy"])
print("2 sampai jam 3, saldo habis: ok", d.tagihan)

# 3 tokoh cewek: pasangannya Reza
st, d = ajak("p")
assert d.pasangan == "Reza", d.pasangan
print("3 tokoh cewek: Reza: ok")


# 4 cowok toxic (pasangan tokoh cewek): pesanan rokok/vape/anak motor; minta transfer rokok/modif motor; chat soal motor
assert d.menu_pesan is diskotik.PESANAN_COWO
G.change(city.CityScene(G))
for _ in range(5):
    G.step([])
import random, phone  # noqa
kata = set()
for s in range(40):
    random.seed(s)
    G.scene.talk = None; G.scene.menu = None
    saga.rani_transfer(G.scene)
    kata.add(G.scene.talk["lines"][1][1] if isinstance(G.scene.talk["lines"][1], tuple) else str(G.scene.talk["lines"][1]))
gabung = " ".join(map(str, kata)).lower()
assert ("rokok" in gabung or "motor" in gabung) and "skincare" not in gabung and "tas " not in gabung, gabung[:300]
assert "Reza" in gender.tx("Rani") and engine.new_state("x", 1, 1)
print("4 cowok toxic: rokok, modif motor, vape, anak motor: ok")
print("diskotik ok")
