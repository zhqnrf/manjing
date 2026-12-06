"""Misi kota gelombang 2: Motor Kang Dadan (Bandung->Surabaya->Bandung), Gaji Bang Roni (Jakarta, kabar 3 hari),
Perahu Pak Made (Nusa, besoknya melaut), Kawan Lama Julak Ijai (Samarinda->Balikpapan). Cowok & cewek."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, kisah, misi_kota, warung_makan  # noqa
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


for gd in ("l", "p"):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, mq=10, day=30, slot=0, money=1000000, job="bank", debt=0, energy=80, rep=0, skill=3)
    st["flags"].update(bab2=True, ngobrol_bandung=3, ngobrol_jakarta=2, ngobrol_nusa=2, ngobrol_samarinda=2)
    gender.apply(st)
    G.state = st
    f = st["flags"]
    # Kang Dadan
    pilih(warung(st, "bandung"), "mk_dadan_mulai", "ya")
    pilih(warung(st, "surabaya"), "mk_dadan_sapii", "beli")
    assert f["mk_dadan"] == 2 and st["money"] == 1000000 - misi_kota.ONDERDIL
    pilih(warung(st, "bandung"), "mk_dadan_selesai")
    assert f["mk_dadan"] == 3
    # Bang Roni
    pilih(warung(st, "jakarta"), "mk_roni_mulai", "tulis")
    assert f["mk_roni"] == 1
    for d in (31, 32, 33):
        st["day"] = d
        ev = []
        misi_kota.new_day(st, ev)
        assert ("mk_roni_kabar" in ev) == (d == 33), (d, ev)
    sc = G.scene; sc.talk = None
    saga.run_event(sc, "mk_roni_kabar")
    assert sc.talk and f["mk_roni"] == 2
    # Pak Made: hari ini tambal, besok melaut
    pilih(warung(st, "nusa"), "mk_made_mulai", "tenaga")
    assert f["mk_made"] == 1
    assert "mk_made_laut" not in [o[1] for o in warung(st, "nusa").menu.options]
    st["day"] += 1
    pilih(warung(st, "nusa"), "mk_made_laut")
    assert f["mk_made"] == 2
    # Julak Ijai
    pilih(warung(st, "samarinda"), "mk_ijai_mulai", "ya")
    pilih(warung(st, "balikpapan"), "mk_ijai_benny")
    assert f["mk_ijai"] == 2
    sq = {t: done for t, _, done in kisah.side_quests(st)}
    for t in ("Motor Kang Dadan", "Gaji Bang Roni", "Perahu Pak Made", "Kawan Lama Julak Ijai"):
        assert sq.get(t), (t, sq)
    ep = " ".join(x[2] for x in kisah.epilog(st, "rumah"))
    assert "Kang Dadan" in ep and "Bang Roni" in ep and "Pak Made" in ep and "Om Benny" in ep, ep
    # Roni butuh skill 2
    st2 = engine.new_state("Uji", 1, 1); st2.update(gender=gd, skill=0, money=500000)
    st2["flags"]["ngobrol_jakarta"] = 2
    G.state = st2
    sc = warung(st2, "jakarta"); sc.menu.on_pick("mk_roni_mulai")
    th = sc.talk["then"]; sc.talk = None; th()
    assert not next(o for o in sc.menu.options if o[1] == "tulis")[2]
    print(f"{gd}: 4 misi kota selesai, rep {st['rep']}: ok")
print("misi kota ok")
