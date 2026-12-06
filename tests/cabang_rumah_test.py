"""Ending rumah bercabang: setelah syukuran, pilih rumah untuk apa -> rumah / serumah / singgah / rantau.
Ending dengan Bapak berubah / resign / rumah untuk Ibu tetap langsung (tanpa pilihan)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, bangun_rumah  # noqa
G = main.Game()


def habis(sc):
    for _ in range(10):
        if not sc.talk:
            return
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()


def siapkan(gd, **fl):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="desa", mq=15, day=80, slot=0, money=500000, job="bank", debt=0)
    st["flags"].update(bab2=True, married=True, rani_putus=True, rumah_bangun=True, rumah_tahap=bangun_rumah.JADI, **fl)
    gender.apply(st); G.state = st
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    b = next(b for b in sc.isl.buildings if b["b"]["id"] == "kavling")
    bangun_rumah.at_kavling(sc, b)
    habis(sc)
    assert sc.menu.title == "RUMAH SUDAH JADI"
    sc.menu.on_pick("syukuran")
    return sc


dipakai = []
for gd in ("l", "p"):
    for eid, _ in bangun_rumah.CABANG:
        sc = siapkan(gd)
        assert sc.talk, "Laras bertanya dulu"
        habis(sc)
        assert sc.menu and sc.menu.title == "RUMAH INI MAU JADI APA?", sc.menu
        assert [o[1] for o in sc.menu.options] == [e for e, _ in bangun_rumah.CABANG]
        sc.menu.on_pick(eid)
        nm = type(G.next_scene or G.scene).__name__
        assert nm == "TransisiEnding", (eid, nm)
        assert any(e[0] == eid for e in saga.ENDINGS)
        if eid != "rumah":
            assert len(bangun_rumah.EPILOG[eid]) >= 8, eid
        dipakai.append(eid)
    # "Nanti dulu": tidak tamat, rumah menunggu, syukuran bisa kapan saja
    st = engine.new_state("Yudi", 1, 1)
    st.update(gender=gd, city="desa", mq=15, day=80, slot=0, money=500000, job="bank", debt=0)
    st["flags"].update(bab2=True, married=True, rani_putus=True, rumah_bangun=True, rumah_tahap=bangun_rumah.JADI)
    gender.apply(st); G.state = st
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    b = next(b for b in sc.isl.buildings if b["b"]["id"] == "kavling")
    bangun_rumah.at_kavling(sc, b)
    habis(sc)
    assert [o[1] for o in sc.menu.options] == ["syukuran", "nanti"], sc.menu.options
    sc.menu.on_pick("nanti")
    habis(sc)
    assert not st["flags"].get("rumah_jadi") and bangun_rumah.siap(st)
    assert type(G.next_scene or G.scene).__name__ in ("CityScene", "IslandScene"), type(G.next_scene or G.scene).__name__
    sc.menu = None
    bangun_rumah.at_kavling(sc, b)                     # datang lagi: masih bisa syukuran
    habis(sc)
    assert sc.menu.title == "RUMAH SUDAH JADI"
    sc.menu = None
    # jalur khusus tetap langsung tanpa pilihan
    sc = siapkan(gd, bapak_berubah=True)
    assert not sc.talk and type(G.next_scene or G.scene).__name__ == "TransisiEnding"
    print(f"{gd}: 4 cabang ending rumah + utuh langsung: ok")
print("cabang rumah ok")
