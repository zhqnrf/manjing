"""Bab 6 Membangun Rumah: bayar di Tanah Kavling tidak langsung tamat. Rumah dibangun bertahap (kabar HP, kejadian
semen/gotong royong/hujan, bantu tukang), lalu pulang untuk syukuran pindahan, lalu ending panjang (syukuran + epilog)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, saga, story, bangun_rumah as br  # noqa
OUT = os.path.join(HERE, "shots")
G = main.Game()
ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)


def nama():
    return type(G.next_scene or G.scene).__name__


def lewati_bicara(sc):
    for _ in range(100):
        if not sc.talk:
            return
        sc.talk["i"] = len(sc.talk["lines"]) - 1; sc.talk["chars"] = 999
        G.step([ENTER]); G.step([])


st = engine.new_state("Yudi", 1, 1)
st.update(city="desa", mq=14, day=60, slot=0, money=saga.RUMAH + 1000000, job="bank", debt=0, energy=100)
st["flags"].update(bab2=True, married=True, rani_putus=True)
G.state = st
G.change(city.CityScene(G))
for _ in range(10):
    G.step([])
sc = G.scene; sc.talk = None

# 1 bangun: uang dipotong, Bab 6 mulai, belum tamat
akhir = []
asli = saga.ending
saga.ending = lambda scene, eid: akhir.append(eid)
saga.at_kavling(sc, {})
sc.menu.on_pick("bangun")
assert not akhir and st["flags"].get("rumah_bangun") and br.tahap(st) == 0, (akhir, st["flags"].get("rumah_bangun"))
assert st["money"] == 1000000 and any("BAB 6" in str(x) for x in sc.talk["lines"])
lewati_bicara(sc)
assert "Bab 6" in saga.objective(st), saga.objective(st)
print("1 bayar rumah -> Bab 6 Membangun Rumah (belum tamat): ok")

# 2 hari berlalu: tahap naik, kabar HP, kejadian semen (pilih tunda -> mundur 2 hari)
kejadian = []
def hari():
    st["day"] += 1
    out, ev = [], []
    br.new_day(st, ev, out)
    kejadian.extend(ev)
    return ev
hari(); hari()
assert br.tahap(st) == 1 and kejadian == ["rumah_semen"], (br.tahap(st), kejadian)
assert any(m[1] == "Pak Karyo" for m in st["phone"])
saga.run_event(sc, "rumah_semen")
lewati_bicara(sc)
assert sc.menu and "SEMEN" in sc.menu.title
sc.menu.on_pick("tunda"); sc.menu = None; lewati_bicara(sc)
hari(); hari()
assert br.tahap(st) == 1, br.tahap(st)                       # mundur 2 hari
print("2 tahap naik + kabar HP + harga semen naik (tunda = mundur): ok")

# 3 pulang lihat: bantu tukang -> maju 1 hari
saga.at_kavling(sc, {})
lewati_bicara(sc)
assert sc.menu and sc.menu.title == "RUMAH DIBANGUN", sc.menu and sc.menu.title
m0 = st["flags"]["rumah_mulai"]
sc.menu.on_pick("bantu"); sc.menu = None; lewati_bicara(sc)
assert st["flags"]["rumah_mulai"] == m0 - 1 and st["energy"] == 70
print("3 lihat pembangunan & bantu tukang: ok")

# 4 kejadian lain muncul, lalu rumah jadi -> objektif & GPS ke syukuran
for _ in range(14):
    hari()
assert {"rumah_gotong", "rumah_hujan"} <= set(kejadian), kejadian
assert br.siap(st) and "syukuran" in saga.objective(st)
st["city"] = "bandung"
assert saga.target(st)[1] == "kavling", saga.target(st)
st["city"] = "desa"
print("4 gotong royong & hujan deras muncul; rumah jadi -> pulang syukuran: ok")

# 5 peta: rumah setengah jadi tergambar (tanpa error)
st["flags"]["rumah_tahap"] = 2
kav = island.get_island().building_by_id("kavling")
st["pos"] = [(kav["x"] + kav["w"] / 2) * island.T, (kav["y"] + kav["h"] + 1) * island.T]
G.change(island.IslandScene(G))
for _ in range(20):
    G.step([])
pygame.image.save(G.screen, os.path.join(OUT, "rumah_dibangun.png"))
st["flags"]["rumah_tahap"] = br.JADI
G.change(city.CityScene(G))
for _ in range(10):
    G.step([])
sc = G.scene; sc.talk = None
print("5 peta: rumah dibangun bertahap tergambar: ok")

# 6 syukuran -> ending panjang
saga.at_kavling(sc, {})
lewati_bicara(sc)
assert sc.menu and "JADI" in sc.menu.title
sc.menu.on_pick("syukuran")
lewati_bicara(sc)                                    # ending rumah bercabang: pilih rumah untuk apa
assert sc.menu and "MAU JADI APA" in sc.menu.title
sc.menu.on_pick("rumah")
assert akhir == ["rumah"] and st["flags"].get("rumah_jadi"), akhir
saga.ending = asli
saga.ending(sc, "rumah")
for _ in range(400):
    if nama() == "DialogScene":
        break
    G.step([ENTER] if _ % 5 == 0 else [])
d = G.next_scene or G.scene
assert nama() == "DialogScene", nama()
teks = " ".join(ln[2] for ln in d.lines)
assert len(d.lines) >= 20 and "Hari akad" not in teks and "Tumpeng" in teks and "Lima tahun kemudian" in teks, (len(d.lines), teks[:200])
for _ in range(400):
    if nama() != "DialogScene":
        break
    G.scene.chars = 999
    G.step([ENTER]); G.step([])
assert nama() == "EndingScene", nama()
print(f"6 syukuran pindahan -> ending panjang ({len(d.lines)} adegan): ok")

# 7 semua ending rumah punya syukuran + epilog
for eid in br.EPILOG:
    ls = br.syukuran(st, eid) + br.EPILOG[eid]
    assert len(ls) >= 15, (eid, len(ls))
print("bangun rumah ok")
