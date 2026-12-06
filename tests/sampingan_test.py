"""Misi sampingan lewat warung: Anak Pak Tarno (Rejoso -> Surabaya -> Rejoso), Skripsi Teh Rina (Bandung + 3 kota),
Buku untuk SD Rejoso (sumbang -> surat 3 hari kemudian). Muncul di menu warung & daftar misi kisah.side_quests."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, kisah, sampingan, warung_makan  # noqa
G = main.Game()


def warung(st, kota):
    st["city"] = kota
    G.change(city.CityScene(G))
    for _ in range(5):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    warung_makan.menu_warung(sc, {"name": "Warung Uji", "id": "uji"}, lambda: None)
    return sc


def pilih(sc, v, lalu=None):
    labels = [o[1] for o in sc.menu.options]
    assert v in labels, (v, labels)
    sc.menu.on_pick(v)
    while sc.talk:
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()
        if sc.menu and lalu:
            sc.menu.on_pick(lalu); lalu = None


def ngobrol(st, kota):
    sc = warung(st, kota)
    st["slot"] = 0
    sc.menu.on_pick("ngobrol")
    d = G.next_scene or G.scene
    return [str(a) for a in d.lines]


for gd in ("l", "p"):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, mq=10, day=30, slot=0, money=900000, job="bank", debt=0, energy=60, rep=0)
    st["flags"].update(bab2=True)
    gender.apply(st)
    G.state = st
    f = st["flags"]
    # belum ngobrol di Rejoso -> belum ada misi
    sc = warung(st, "desa")
    assert not any(str(o[1]).startswith("sq_") for o in sc.menu.options)
    f["ngobrol_desa"] = 3
    sc = warung(st, "desa")
    vs = [o[1] for o in sc.menu.options]
    assert "sq_tarno_mulai" in vs and "sq_buku" in vs, vs
    # --- Anak Pak Tarno
    pilih(sc, "sq_tarno_mulai", "ya")
    assert f["sq_tarno"] == 1
    sc = warung(st, "surabaya")
    pilih(sc, "sq_tarno_cari", "uang")
    assert f["sq_tarno"] == 2 and st["money"] == 800000
    sc = warung(st, "desa")
    rep0 = st["rep"]
    pilih(sc, "sq_tarno_kabar")
    assert f["sq_tarno"] == 3 and st["rep"] == rep0 + 2
    # --- Buku SD
    sc = warung(st, "desa")
    pilih(sc, "sq_buku", "ya")
    assert f["sq_buku"] == 1 and st["money"] == 800000 - sampingan.BUKU
    for d in (31, 32, 33):
        st["day"] = d
        ev = []
        sampingan.new_day(st, ev)
        assert ("sq_buku_surat" in ev) == (d == 33), (d, ev)
    sc = G.scene; sc.talk = None
    saga.run_event(sc, "sq_buku_surat")
    assert sc.talk and f["sq_buku"] == 2
    # --- Skripsi Teh Rina
    f["ngobrol_bandung"] = 2
    sc = warung(st, "bandung")
    pilih(sc, "sq_rina_mulai", "ya")
    assert f["sq_rina"] == 1
    teks = ngobrol(st, "jakarta")
    assert any("Kuesioner Teh Rina terisi: 1/3" in t for t in teks), teks[-2:]
    ngobrol(st, "jakarta")
    assert len(f["sq_rina_kota"]) == 1
    ngobrol(st, "surabaya"); ngobrol(st, "nusa")
    sc = warung(st, "bandung")
    sk = st.get("skill", 0)
    pilih(sc, "sq_rina_selesai")
    assert f["sq_rina"] == 2 and st["skill"] == sk + 1
    # daftar misi & epilog
    sq = {t: done for t, _, done in kisah.side_quests(st)}
    assert sq.get("Anak Pak Tarno") and sq.get("Skripsi Teh Rina") and sq.get("Buku untuk SD Rejoso"), sq
    ep = " ".join(x[2] for x in kisah.epilog(st, "rumah"))
    assert "Agus" in ep and "Teh Rina" in ep and "Perpustakaan" in ep
    print(f"{gd}: 3 misi sampingan selesai, rep {st['rep']}, skill {st['skill']}: ok")
print("sampingan ok")
