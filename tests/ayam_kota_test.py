"""Ayam di setiap kota: beli jenis khas kota di menu warung, kalangan tiap kota (4 jagoan + raja), kandang di rumah
Rejoso (titip / ambil / tukar / pakan), Kang Asep = raja terakhir di Balikpapan (hanya untuk juara semua kalangan)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island, ayam, world  # noqa
G = main.Game()
st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", slot=0, day=9, money=5000000, energy=100)
st["flags"].update(copet=True, merantau=True)
G.state = st
G.change(island.IslandScene(G))
for _ in range(30):
    G.step([])
sc = G.scene
sc.talk = None
ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)


def lewati_bicara():
    for _ in range(200):
        if not sc.talk:
            return
        sc.talk["chars"] = 999
        G.step([ENTER])
        G.step([])


def warung(kota):
    return next(b for b in world.CITIES[kota]["buildings"] if b["type"] == "warung")


def kembali_ke_peta():
    global sc
    for _ in range(400):
        nm = type(G.next_scene or G.scene).__name__
        if nm in ("ResultScene", "DialogScene"):
            if hasattr(G.scene, "chars"):
                G.scene.chars = 999
            G.step([ENTER])
        else:
            G.step([])
            if hasattr(G.scene, "isl"):
                break
    sc = G.scene
    sc.talk = None


# 0 pemain baru: warung kota langsung kerja (tanpa menu ayam)
sc.at_warung(warung("bandung"))
assert sc.menu is None and type(G.next_scene or G.scene).__name__ in ("WarungScene", "IslandScene"), sc.menu
G.next_scene = None
sc.talk = None
print("0 belum kenal ayam: warung langsung kerja: ok")

# 1 kenal ayam -> menu warung kota punya pilihan ayam; beli jenis khas kota (Sentul di Bandung)
st["flags"]["ayam_kenal"] = True
sc.at_warung(warung("bandung"))
ids = [o[1] for o in sc.menu.options]
assert ids[0] == "kerja" and "ayam_beli" in ids and "kalangan" in ids, ids
sc.menu.on_pick("ayam_beli")
assert sc.menu.title == "BELI AYAM JAGO" and [o[1] for o in sc.menu.options] == ["sentul", None], sc.menu.options
sc.menu.on_pick("sentul")
sc.menu = None
lewati_bicara()
assert st["ayam"]["jenis"] == "sentul", st["ayam"]
sc.at_warung(warung("bandung"))
beli = next(o for o in sc.menu.options if o[1] == "ayam_beli")
assert not beli[2], beli                                  # sudah membawa satu: titip dulu di kandang
sc.menu = None
print("1 beli Ayam Sentul di warung Bandung; ayam kedua harus titip kandang dulu: ok")

# 2 kalangan Bandung: kenalan raja kota, lawan pertama Mang Ujang
sc.at_warung(warung("bandung"))
sc.menu.on_pick("kalangan")
assert sc.talk and any("Abah Engkus" in str(ln) for ln in sc.talk["lines"]), sc.talk
lewati_bicara()
for _ in range(4):
    G.step([])
assert sc.menu and sc.menu.title == "KALANGAN AYAM BANDUNG", sc.menu and sc.menu.title
assert "Si Jalu Ciamis" in sc.menu.options[0][0], sc.menu.options
sc.menu = None
print("2 kalangan Bandung: raja Abah Engkus, lawan pertama Si Jalu Ciamis: ok")

# 3 menang 3x di Bandung -> raja kalangan Bandung
for i in range(5):
    st["slot"] = 0
    lw, idx = ayam.lawan_berikut(st)
    assert idx == i and lw is ayam.KALANGAN["bandung"]["lawan"][i], (lw["ayam"], idx)
    ayam.selesai(sc, lw, {"menang": True, "hp": 50}, False)
    kembali_ke_peta()
assert "bandung" in ayam.juara_kota(st), ayam.juara_kota(st)
print("3 kalahkan 4 jagoan + Abah Engkus -> Raja Kalangan Bandung: ok")

# 4 Kang Asep tidak di Rejoso; di Balikpapan terkunci sampai juara semua kalangan lain
assert all(not lw.get("asep") for lw in ayam.KALANGAN["desa"]["lawan"])
st["city"] = "balikpapan"
st["flags"]["kalangan_kenal_balikpapan"] = True
st["flags"]["kalangan_kota"]["balikpapan"] = 4
ayam.di_kalangan(sc)
tanding = sc.menu.options[0]
assert "Raja Brewok" in tanding[0] and not tanding[2], tanding
assert any("Kang Asep menunggu" in s for s in sc.menu.info), sc.menu.info
sc.menu = None
for k in ayam.KOTA_URUT:
    if k != "balikpapan":
        st["flags"]["kalangan_kota"][k] = len(ayam.KALANGAN[k]["lawan"])
assert ayam.boleh_asep(st)
ayam.di_kalangan(sc)
assert sc.menu.options[0][2], sc.menu.options[0]
sc.menu = None
ayam.selesai(sc, ayam.ASEP, {"menang": True, "hp": 50}, False)
assert st["flags"].get("raja_nusantara"), st["flags"]
kembali_ke_peta()
print("4 Kang Asep di Balikpapan: terkunci, lalu dikalahkan -> Raja Kalangan Nusantara: ok")

# 5 kandang di rumah Rejoso: titip, beli lagi, tukar, pakan
st["city"] = "desa"
rumah = next(b for b in world.CITIES["desa"]["buildings"] if b["type"] == "rumah")
sc.at_rumah(rumah)
assert "kandang" in [o[1] for o in sc.menu.options], sc.menu.options
sc.menu.on_pick("kandang")
assert sc.menu.title == "KANDANG AYAM"
nama1 = st["ayam"]["nama"]
sc.menu.on_pick("titip")
assert st.get("ayam") is None and [k["nama"] for k in st["kandang"]] == [nama1]
sc.menu = None
pasar = next(b for b in world.CITIES["desa"]["buildings"] if b["type"] == "pasar")
import saga  # noqa
saga.at_pasar(sc, pasar)
sc.menu.on_pick("ayam_beli")
sc.menu.on_pick("bangkok")
sc.menu = None
lewati_bicara()
assert st["ayam"]["jenis"] == "bangkok"
sc.at_rumah(rumah)
sc.menu.on_pick("kandang")
k0 = st["kandang"][0]["kuat"]
sc.menu.on_pick("pakan_kandang")
assert st["kandang"][0]["kuat"] == k0 + 1
sc.at_rumah(rumah)
sc.menu.on_pick("kandang")
sc.menu.on_pick("ambil:0")
assert st["ayam"]["nama"] == nama1 and st["kandang"][0]["jenis"] == "bangkok", (st["ayam"], st["kandang"])
sc.menu = None
print("5 kandang Rejoso: titip, beli lagi, pakan semua, tukar ayam: ok")

# 6 simpanan lama (Raja Kalangan Rejoso versi lama) tetap terhitung juara Rejoso
st2 = engine.new_state("Lama", 1, 1)
st2["flags"].update(kalangan_menang=4, raja_kalangan=True)
assert ayam.menang_kota(st2, "desa") == 5 and "desa" in ayam.juara_kota(st2)
print("6 simpanan lama: juara Rejoso tetap terhitung: ok")
print("ayam kota ok")
