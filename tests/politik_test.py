"""Jalur Walikota -> Gubernur -> Presiden: kantor di peta, program, masalah, kampanye blusukan, Pilgub/Pilpres,
kebijakan & kunjungan kerja presiden, ending gubernur/presiden/lengser/korupsi, kota baru di peta."""
import os, sys, tempfile, copy
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, gender, kades, politik, saga, world, island, warung_makan  # noqa
G = main.Game()


def habis(sc):
    for _ in range(20):
        if not getattr(sc, "talk", None):
            return
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()


def pilih(sc, v):
    m = sc.menu
    m.on_pick(v)
    if sc.menu is m:
        sc.menu = None
    habis(sc)


def gedung(sc, bid):
    b = next(b["b"] for b in sc.isl.buildings if b["b"]["id"] == bid)
    sc.menu = None; sc.talk = None
    sc.at_balai(b)
    habis(sc)


def warung(sc, kota):
    b = next(b["b"] for b in sc.isl.buildings if b["city"] == kota and b["b"]["type"] == "warung")
    sc.menu = None; sc.talk = None
    sc.st["city"] = kota
    sc.at_warung(b)
    habis(sc)
    return sc.menu


def baru(lvl="walikota"):
    st = engine.new_state("Yudi", 1, 1)
    st.update(city="desa", mq=12, day=80, slot=0, money=9000000, job="gudang", debt=0, energy=100, rep=20)
    st["flags"].update(bab2=True, rani_putus=True)
    gender.apply(st); G.state = st
    politik.lantik(st, lvl)
    G.change(city.CityScene(G))
    for _ in range(10):
        G.step([])
    return st, G.scene


def scene_now():
    return type(G.next_scene or G.scene).__name__


# ---------------------------------------------------------------- kota & peta baru
for cid in ("tanjung", "makassar"):
    assert cid in world.CITY_ORDER and cid in island.DISTRICTS and cid in island.ISLAND_OF
    assert world.route("desa", "tanjung", True) and world.route("makassar", "surabaya", True)
st, sc = baru()
ids = {b["b"]["id"]: b["city"] for b in sc.isl.buildings}
assert ids["balaikota"] == "tanjung" and ids["kantor_gub"] == "tanjung" and ids["istana"] == "jakarta"
assert ids["warung_mks"] == "makassar"

# ---------------------------------------------------------------- kantor salah -> ditolak satpam
gedung(sc, "istana")
assert not sc.menu
gedung(sc, "balaikota")
assert sc.menu.title == politik.LEVELS["walikota"]["judul"], sc.menu.title
vals = [o[1] for o in sc.menu.options]
assert "naik" not in vals and "purna" not in vals, vals
# program & masalah & laporan
pilih(sc, "program")
x = politik.lv(st)
pr = politik.LEVELS["walikota"]["program"][0]
kas0 = x["kas"]
pilih(sc, pr[0])
assert pr[0] in x["program"] and x["kas"] == kas0 - pr[2]
gedung(sc, "balaikota"); pilih(sc, "masalah")
assert sc.menu.title == "MASALAH HARI INI"
pilih(sc, 0)
assert x["masalah_hari"] == st["day"]
gedung(sc, "balaikota"); pilih(sc, "laporan")
# anggaran cair tiap 7 hari + gaji
m0, k0 = st["money"], x["kas"]
st["day"] += politik.SIKLUS
gedung(sc, "balaikota")
assert x["kas"] == k0 + politik.LEVELS["walikota"]["kas"] and st["money"] == m0 + politik.LEVELS["walikota"]["gaji"]

# ---------------------------------------------------------------- purna walikota (ending dari kades)
st["day"] = x["mulai"] + politik.MIN_HARI
x.update(sejahtera=80, puas=80)
st_wk = copy.deepcopy(st)
gedung(sc, "balaikota")
vals = [o[1] for o in sc.menu.options]
assert "naik" in vals and "purna" in vals, vals
pilih(sc, "purna"); pilih(sc, "ya")
assert scene_now() == "TransisiEnding", scene_now()

# ---------------------------------------------------------------- Pilgub: blusukan di warung desa & tanjung
G.state = st = st_wk; gender.apply(st); G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]
sc = G.scene
gedung(sc, "balaikota"); pilih(sc, "naik")
c = politik.data(st)["c"]
assert c and c["ke"] == "gubernur"
for kota in ("desa", "tanjung"):
    st["energy"] = 100
    m = warung(sc, kota)
    opts = [o[1] for o in m.options]
    v = next(o for o in opts if isinstance(o, str) and o.startswith("pol_blusukan_"))
    pilih(sc, v)
assert len(c["wilayah"]) == 2, c
st["city"] = "tanjung"
gedung(sc, "balaikota")
assert "k_coblos" not in [o[1] for o in sc.menu.options], "belum debat"
pilih(sc, "k_debat")
while sc.menu and sc.menu.title.startswith("DEBAT"):
    pilih(sc, 0)
gedung(sc, "balaikota"); pilih(sc, "k_sponsor"); pilih(sc, "tolak")
assert kades.data(st)["korupsi"] == 0
c["suara"] = 80
gedung(sc, "balaikota"); pilih(sc, "k_coblos")
assert politik.level(st) == "gubernur", politik.level(st)
assert scene_now() == "DialogScene"
G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]; sc = G.scene
gedung(sc, "balaikota")                      # bukan kantornya lagi
assert not sc.menu
gedung(sc, "kantor_gub")
assert sc.menu.title == politik.LEVELS["gubernur"]["judul"]

# ---------------------------------------------------------------- Pilpres: 4 wilayah
x = politik.lv(st)
st["day"] = x["mulai"] + politik.MIN_HARI
x.update(sejahtera=85, puas=85)
st_gb = copy.deepcopy(st)
gedung(sc, "kantor_gub"); pilih(sc, "naik")
c = politik.data(st)["c"]
assert c["ke"] == "presiden"
for kota in ("jakarta", "balikpapan", "makassar", "nusa"):
    st["energy"] = 100
    m = warung(sc, kota)
    v = next(o[1] for o in m.options if isinstance(o[1], str) and o[1].startswith("pol_blusukan_"))
    pilih(sc, v)
assert len(c["wilayah"]) == 4, c
gedung(sc, "kantor_gub"); pilih(sc, "k_debat")
while sc.menu and sc.menu.title.startswith("DEBAT"):
    pilih(sc, 0)
c["suara"] = 70
gedung(sc, "kantor_gub"); pilih(sc, "k_coblos")
assert politik.level(st) == "presiden"
G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]; sc = G.scene

# ---------------------------------------------------------------- Presiden: kebijakan, kunjungan kerja, ending
gedung(sc, "istana")
assert sc.menu.title == politik.LEVELS["presiden"]["judul"]
pilih(sc, "kebijakan")
assert sc.menu.title == "KEBIJAKAN NEGARA"
x = politik.lv(st)
k = politik.KEBIJAKAN[0]
pilih(sc, k[0])
assert k[0] in x["kebijakan"]
p0 = x["puas"]
m = warung(sc, "makassar")
v = next(o[1] for o in m.options if isinstance(o[1], str) and o[1].startswith("pol_kunker_"))
pilih(sc, v)
assert x["puas"] == min(100, p0 + 5)
m = warung(sc, "makassar")
assert not any(isinstance(o[1], str) and o[1].startswith("pol_kunker_") for o in m.options), "kunker sekali seminggu"
st_pr = copy.deepcopy(st)
st["day"] = x["mulai"] + politik.MIN_HARI
x["sejahtera"] = 80
gedung(sc, "istana")
vals = [o[1] for o in sc.menu.options]
assert "naik" not in vals and "purna" in vals
pilih(sc, "purna"); pilih(sc, "ya")
assert scene_now() == "TransisiEnding"

# lengser: kepuasan habis
G.state = st = copy.deepcopy(st_pr); G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]; sc = G.scene
politik.lv(st)["puas"] = 10
gedung(sc, "istana")
assert scene_now() == "TransisiEnding"

# korupsi: terima donatur di Pilpres lalu korupsi lagi -> ditangkap
G.state = st = copy.deepcopy(st_gb); G.change(city.CityScene(G)); [G.step([]) for _ in range(5)]; sc = G.scene
kades.data(st)["korupsi"] = 1
gedung(sc, "kantor_gub"); pilih(sc, "naik")
gedung(sc, "kantor_gub"); pilih(sc, "k_sponsor"); pilih(sc, "terima")
assert kades.data(st)["korupsi"] == 2
gedung(sc, "kantor_gub")
G.step([]); G.step([])
for _ in range(5):
    habis(G.scene)
assert scene_now() == "TransisiEnding", scene_now()

# ---------------------------------------------------------------- daftar ending
eids = [e[0] for e in saga.ENDINGS]
for e in ("gubernur", "presiden", "lengser"):
    assert e in eids and e in saga.CLUE
assert len(eids) == len(set(eids))
print("politik ok")
