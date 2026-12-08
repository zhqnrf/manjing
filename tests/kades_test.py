"""Jalur Kepala Desa -> Walikota: Pilkades (kalah & menang), kantor desa, Pilwalkot, ending kades/walikota/korupsi."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, kades, rumah_ibu  # noqa
G = main.Game()
SHOTS = os.path.join(HERE, "shots")


def pilih(sc, v):
    """Seperti game: pilih opsi; menu yang sudah dipilih hilang kecuali callback memasang menu baru."""
    m = sc.menu
    m.on_pick(v)
    if sc.menu is m:
        sc.menu = None
    habis(sc)


def habis(sc):
    for _ in range(12):
        if not sc.talk:
            return
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()


def balai(sc):
    b = next(b["b"] for b in sc.isl.buildings if b["b"]["id"] == "balai" and b["city"] == "desa")
    sc.menu = None; sc.talk = None
    sc.at_balai(b)
    habis(sc)


def baru(gd="l", rep=14):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="desa", mq=12, day=40, slot=0, money=9000000, job="gudang", debt=0, energy=100, rep=rep)
    st["flags"].update(bab2=True, rani_putus=True)
    gender.apply(st); G.state = st
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    return st, G.scene


def kampanye(sc, st, aksi):
    for a in aksi:
        st["energy"] = 100
        balai(sc)
        assert sc.menu.title == "KAMPANYE PILKADES", sc.menu.title
        assert a in [o[1] for o in sc.menu.options], (a, sc.menu.options)
        pilih(sc, a)
        while sc.menu and sc.menu.title in ("DEBAT CALON KADES", "SERANGAN FAJAR"):
            pilih(sc, "tolak" if sc.menu.title == "SERANGAN FAJAR" else 0)
        st["day"] += 1


def ke_kota(sc):
    """Dialog pemilihan (DialogScene) -> kembali ke kota."""
    ds = G.next_scene or G.scene
    assert type(ds).__name__ == "DialogScene", type(ds).__name__
    ds.on_done()
    G.step([])
    return G.next_scene or G.scene


# ---------------------------------------------------------------- syarat & tawaran
st, sc = baru(rep=5)
balai(sc)
assert not (sc.menu and sc.menu.title == "PILKADES REJOSO"), "reputasi kurang: belum ditawari"
st, sc = baru()
balai(sc)
assert sc.menu and sc.menu.title == "PILKADES REJOSO", sc.menu and sc.menu.title
pilih(sc, "nanti")
balai(sc)
assert not (sc.menu and sc.menu.title == "PILKADES REJOSO"), "sudah menolak hari ini"
st["day"] += 1
balai(sc)
uang = st["money"]
pilih(sc, "daftar")
d = kades.data(st)
assert d["fase"] == "calon" and st["money"] == uang - kades.BIAYA_DAFTAR

# ---------------------------------------------------------------- kampanye: 1 kegiatan per hari, debat, serangan fajar
kampanye(sc, st, ["sawah"])
balai(sc)
st["day"] -= 1                       # hari yang sama: tidak bisa kampanye lagi
balai(sc)
assert "pasar" not in [o[1] for o in sc.menu.options]
st["day"] += 1
kampanye(sc, st, ["debat", "makelar"])
assert d["korupsi"] == 0
balai(sc)
assert "coblos" in [o[1] for o in sc.menu.options]
# kalah dulu
d["suara"] = 20
pilih(sc, "coblos")
sc = ke_kota(sc)
assert d["fase"] == "" and d["kalah_hari"] == st["day"]
balai(sc)
assert not (sc.menu and sc.menu.title == "PILKADES REJOSO"), "baru kalah: tunggu 10 hari"
st["day"] += 10
balai(sc)
assert sc.menu.title == "PILKADES REJOSO"
pilih(sc, "daftar")
kampanye(sc, st, ["sawah", "pasar", "pemuda"])
balai(sc)
d["suara"] = 75
pilih(sc, "coblos")
sc = ke_kota(sc)
assert d["fase"] == "jabat" and d["kas"] == kades.DANA_DESA, d

# ---------------------------------------------------------------- kantor desa
balai(sc)
assert sc.menu.title == "KANTOR KEPALA DESA REJOSO", sc.menu.title
pygame.image.save(G.screen, os.path.join(SHOTS, "kades_kantor_kota.png"))
G.step([]); G.step([])
pygame.image.save(G.screen, os.path.join(SHOTS, "kades_kantor.png"))
pilih(sc, "program")
assert sc.menu.title == "PROGRAM DESA"
pilih(sc, "irigasi")
assert "irigasi" in d["program"] and d["kas"] == kades.DANA_DESA - 35000000
assert next(o for o in sc.menu.options if o[1] == "irigasi")[2] is False      # sudah dibangun
pilih(sc, "kembali")
pilih(sc, "masalah")
assert sc.menu.title == "MASALAH WARGA"
pilih(sc, 0)
assert sc.menu.title == "KANTOR KEPALA DESA REJOSO"
# dana desa cair tiap 7 hari + gaji kades
uang, kas = st["money"], d["kas"]
st["day"] += 7
balai(sc)
assert d["kas"] == kas + kades.DANA_DESA and st["money"] == uang + kades.SILTAP, (d["kas"], st["money"])
# belum boleh maju walikota
vals = [o[1] for o in sc.menu.options]
assert "wali" not in vals and "purna" not in vals, vals
# ---------------------------------------------------------------- korupsi -> ending buruk (pada salinan)
import copy
st_k = copy.deepcopy(st)
G.state = st_k; gender.apply(st_k)
G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]
sck = G.scene
kades.data(st_k)["korupsi"] = 2
balai(sck)
nm = type(G.next_scene or G.scene).__name__
assert nm == "TransisiEnding", nm
# ---------------------------------------------------------------- Pilwalkot
G.state = st; gender.apply(st)
G.change(sc); [G.step([]) for _ in range(5)]
st["day"] = d["mulai"] + kades.WALI_MIN_HARI
d.update(sejahtera=80, puas=80)
balai(sc)
vals = [o[1] for o in sc.menu.options]
assert "wali" in vals and "purna" in vals, vals
pilih(sc, "wali")
assert sc.menu.title.startswith("PILWALKOT")
pilih(sc, "maju")
assert d["fase"] == "wali" and sc.menu.title.startswith("KAMPANYE WALIKOTA")
for a in ("kecamatan", "debat_w", "mahar"):
    st["energy"] = 100
    balai(sc)
    pilih(sc, a)
    while sc.menu and sc.menu.title in ("DEBAT CALON WALIKOTA", "MAHAR POLITIK"):
        pilih(sc, "tolak" if sc.menu.title == "MAHAR POLITIK" else 0)
    st["day"] += 1
assert d["korupsi"] == 0
# kalah dulu -> kembali jadi kades, bisa ending kades
st_w = copy.deepcopy(st)
balai(sc)
d["w_suara"] = 30
pilih(sc, "coblos")
assert d["fase"] == "jabat" and d["w_kalah"]
assert sc.menu.title == "KANTOR KEPALA DESA REJOSO"
pilih(sc, "purna")
pilih(sc, "ya")
nm = type(G.next_scene or G.scene).__name__
assert nm == "TransisiEnding", nm
# menang walikota
G.state = st_w; gender.apply(st_w)
G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]
scw = G.scene
kades.data(st_w)["w_suara"] = 75
balai(scw)
pilih(scw, "coblos")
import politik
assert politik.level(st_w) == "walikota" and kades.data(st_w)["fase"] == "pejabat"
balai(scw)                                   # balai desa sekarang cuma menyapa & menunjukkan arah kantor
assert not scw.menu, scw.menu and scw.menu.title
# ---------------------------------------------------------------- daftar ending & galeri
ids = [e[0] for e in saga.ENDINGS]
for e in ("kades", "walikota", "korupsi"):
    assert e in ids and e in saga.CLUE
# rumah Ibu lengkap: tawaran BUMDes tetap muncul, Pilkades jadi pilihan di dalamnya
st, sc = baru()
st["flags"].update({"ibu_" + p[0]: True for p in rumah_ibu.PERBAIKAN})
balai(sc)
assert sc.menu.title == "TAWARAN PAK KADES", sc.menu.title
assert "kades" in [o[1] for o in sc.menu.options]
pilih(sc, "kades")
assert sc.menu.title == "PILKADES REJOSO"
print("kades ok")
