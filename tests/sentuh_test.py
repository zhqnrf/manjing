"""Tombol sentuh (versi Android) diuji di PC: klik mouse = jari. Arah menggerakkan tokoh, HP membuka HP,
tombol angka muncul di minigame warung, dan sentuhan tiruan di luar tombol tetap sampai ke game."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["MANJING_SENTUH"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island, sentuh, minigames  # noqa
out = os.path.join(HERE, "shots")
os.makedirs(out, exist_ok=True)
S = sentuh.SENTUH
assert S is not None
G = main.Game()
st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", slot=0, mq=7, day=6, energy=100)
st["flags"].update(copet=True, merantau=True)
G.state = st
G.change(island.IslandScene(G))
for _ in range(40):
    G.step(S.proses([], G.next_scene or G.scene))
sc = G.scene
sc.talk = None


def klik(pos, tahan=20):
    ev = [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1)]
    for i in range(tahan):
        G.step(S.proses(ev if i == 0 else [], G.next_scene or G.scene))
    G.step(S.proses([pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1)], G.next_scene or G.scene))
    G.step(S.proses([], G.next_scene or G.scene))


# 0 mode "ikut jari" (pilihan di Pengaturan; bawaan sekarang diam di pojok): tekan di kiri, geser kanan -> jalan
assert not G.settings.get("pad_ikut", False)  # bawaan: diam
G.settings["pad_ikut"] = True
x0 = sc.x
G.step(S.proses([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(330, 430), button=1)], G.scene))
assert S.pad_pusat == (330, 430), S.pad_pusat
for i in range(30):
    G.step(S.proses([pygame.event.Event(pygame.MOUSEMOTION, pos=(400, 432), rel=(0, 0), buttons=(1, 0, 0))] if i == 0 else [], G.scene))
assert sc.x > x0 + 5, ("tombol arah mengambang tidak menggerakkan tokoh", x0, sc.x)
G.step(S.proses([pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(400, 432), button=1)], G.scene))
G.step(S.proses([], G.scene))
assert S.pad_pusat is None and not S.tahan
pygame.image.save(G.screen, os.path.join(out, "sentuh_ikut_jari.png"))
print("0 tombol arah ikut jari: muncul di tempat disentuh, jalan, berhenti: ok")

# 1 mode tetap: tombol arah kanan menggerakkan tokoh ke kanan, lalu berhenti saat dilepas
G.settings["pad_ikut"] = False
px, py, pr = sentuh.LAYOUT["IslandScene"]["pad"]
x0 = sc.x
klik((px + pr * 0.7, py), 30)
assert sc.x > x0 + 5, (x0, sc.x)
assert not S.tahan, S.tahan
x1 = sc.x
for _ in range(10):
    G.step(S.proses([], G.scene))
assert abs(sc.x - x1) < 0.5, "tokoh tetap jalan setelah jari dilepas"
pygame.image.save(G.screen, os.path.join(out, "sentuh_peta.png"))
print("1 tombol arah: jalan & berhenti: ok")

# 2 tombol HP membuka HP
hp = next(b for b in S.tombol() if b[0] == "hp")
klik((hp[1], hp[2]), 2)
assert sc.phone is not None, "HP tidak terbuka"
klik((hp[1], hp[2]), 2)
print("2 tombol HP: ok")

# 3 klik di luar tombol tetap sampai ke game sebagai klik mouse
ev = S.proses([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(640, 300), button=1)], G.scene)
assert any(e.type == pygame.MOUSEBUTTONDOWN for e in ev)
S.proses([pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(640, 300), button=1)], G.scene)
print("3 klik di luar tombol diteruskan: ok")

# 4 minigame warung: tombol angka melayani pembeli
hasil = []
G.change(minigames.WarungScene(G, lambda r: hasil.append(r)))
for _ in range(5):
    G.step(S.proses([], G.next_scene or G.scene))
ws = G.scene
assert S.layout().get("zona") == 4 and not S.layout().get("pad")
ws.count = 0
for _ in range(400):
    siap = [c for c in ws.cust if c and c["arrived"]]
    if siap:
        break
    G.step(S.proses([], ws))
c = min(siap, key=lambda c: c["pat"])
klik((int((c["want"] + 0.5) * 320), 640), 2)          # sentuh kartu bernomor milik warung
assert ws.served == 1, (ws.served, ws.wrong)
pygame.image.save(G.screen, os.path.join(out, "sentuh_warung.png"))
print("4 sentuh kartu warung melayani pembeli: ok")

# 5 layar cerita: sentuh di mana saja = lanjut
S.scene_name = "DialogScene"
assert S.keys_at(400, 200)[0] == set(sentuh.OK_KEYS)
print("5 dialog: sentuh di mana saja lanjut: ok")
print("sentuh ok")

# 6 versi HP: Jurnal & Kendaraan pindah ke dalam HP game; geser tombol arah ke tepi = lari
import phone
G.change(island.IslandScene(G))
for _ in range(30):
    G.step(S.proses([], G.next_scene or G.scene))
sc = G.scene
sc.talk = None
assert [b[0] for b in S.tombol() if b[0] not in ("ok", "kembali")] == ["hp"], [b[0] for b in S.tombol()]
ids = [a[0] for a in phone.APPS]
assert "jurnal" in ids and "kendaraan" in ids, ids
sc.phone = phone.Phone(sc)
sc.phone.open_app("jurnal")
for _ in range(40):
    G.step(S.proses([], G.scene))
assert sc.phone is None and sc.journal == 0, (sc.phone, sc.journal)
sc.journal = None
st["kendaraan"] = "motor"
st["naik"] = False
sc.phone = phone.Phone(sc)
sc.phone.open_app("kendaraan")
for _ in range(40):
    G.step(S.proses([], G.scene))
assert st.get("naik"), "aplikasi Kendaraan tidak menaikkan motor"
print("6 HP game: aplikasi Jurnal & Kendaraan: ok")
G.settings["pad_ikut"] = False
px, py, pr = sentuh.LAYOUT["IslandScene"]["pad"]
G.step(S.proses([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(px + pr * 0.95, py), button=1)], G.scene))
assert pygame.K_LSHIFT in S.tahan and pygame.K_d in S.tahan, S.tahan
G.step(S.proses([pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(px + pr * 0.95, py), button=1)], G.scene))
G.step(S.proses([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(px + pr * 0.4, py), button=1)], G.scene))
assert pygame.K_LSHIFT not in S.tahan and pygame.K_d in S.tahan, S.tahan
G.step(S.proses([pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(px + pr * 0.4, py), button=1)], G.scene))
print("7 geser tombol arah ke tepi = lari, setengah = jalan: ok")
# 8 masuk gedung sambil naik motor -> diparkir; keluar -> otomatis naik lagi
st["naik"] = True
st["naik_lagi"] = True
st["naik"] = False
sc.inside = sc.isl.buildings[0]
sc.inside_b = sc.isl.buildings[0]
G.step(S.proses([], G.scene))
assert st.get("naik") and "naik_lagi" not in st, (st.get("naik"), st.get("naik_lagi"))
print("8 keluar gedung otomatis naik motor lagi: ok")
print("sentuh hp ok")
