"""Perbaiki & isi rumah Ibu (atap, kasur, TV, kulkas, kebun) + ending baru Pulang Membangun Rejoso."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, interior, rumah_ibu  # noqa
G = main.Game()
SHOTS = os.path.join(HERE, "shots")


def habis(sc):
    for _ in range(10):
        if not sc.talk:
            return
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()


def gedung(sc, bid):
    return next(b for b in sc.isl.buildings if b["b"]["id"] == bid and b["city"] == "desa")


for gd in ("l", "p"):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="desa", mq=12, day=40, slot=0, money=7000000, job="gudang", debt=0, energy=50, rep=10)
    st["flags"].update(bab2=True, rani_putus=True)
    gender.apply(st); G.state = st
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    rm = gedung(sc, "rumah")
    # interior tanpa perbaikan: ada ember menadah bocor
    interior.draw(G.screen, sc, rm, 30)
    if gd == "l":
        pygame.image.save(G.screen, os.path.join(SHOTS, "rumah_ibu_sebelum.png"))
    sc.at_rumah(rm)
    vs = [o[1] for o in sc.menu.options]
    assert "ibu_perbaiki" in vs and "ibu_bekal" not in vs, vs
    uang = st["money"]
    rep0 = st["rep"]
    for pid, *_ in rumah_ibu.PERBAIKAN:
        sc.at_rumah(rm)
        sc.menu.on_pick("ibu_perbaiki")
        assert sc.menu.title == "PERBAIKI RUMAH IBU"
        opt = next(o for o in sc.menu.options if o[1] == pid)
        assert len(opt) < 3 or opt[2], opt
        sc.menu.on_pick(pid)
        habis(sc)
        assert rumah_ibu.punya(st, pid)
    assert st["money"] == uang - sum(rumah_ibu.HARGA.values()), st["money"]
    assert st["rep"] == rep0 + 3
    assert rumah_ibu.lengkap(st)
    sc.at_rumah(rm)
    vs = [o[1] for o in sc.menu.options]
    assert "ibu_perbaiki" not in vs and "ibu_bekal" in vs and "ibu_kebun" in vs, vs
    # bekal kulkas sekali sehari
    sc.menu.on_pick("ibu_bekal"); habis(sc)
    assert st["energy"] == 70
    sc.at_rumah(rm)
    assert "ibu_bekal" not in [o[1] for o in sc.menu.options]
    # kebun: jual sayur, lalu belum berbuah 3 hari
    m = st["money"]
    sc.menu.on_pick("ibu_kebun"); habis(sc)
    assert st["money"] == m + rumah_ibu.JUAL_SAYUR
    sc.at_rumah(rm)
    assert not next(o for o in sc.menu.options if o[1] == "ibu_kebun")[2]
    sc.menu = None
    # kasur baru: lelah turun lebih banyak
    st["flags"]["lelah"] = 6
    out = rumah_ibu.tidur(st)
    assert out and st["flags"]["lelah"] == 5
    # interior dengan semua isi
    interior.draw(G.screen, sc, rm, 30)
    if gd == "l":
        pygame.image.save(G.screen, os.path.join(SHOTS, "rumah_ibu_sesudah.png"))
    # Balai Desa: Pak Kades menawari ending; tunda dulu, lalu terima
    st["rep"] = 14
    sc.talk = None; sc.menu = None
    sc.at_balai(gedung(sc, "balai"))
    assert sc.talk and "BUMDes" in " ".join(l[1] for l in sc.talk["lines"]), sc.talk["lines"]
    habis(sc)
    assert sc.menu and sc.menu.title == "TAWARAN PAK KADES"
    sc.menu.on_pick("tunda"); habis(sc)
    sc.menu = None
    sc.at_balai(gedung(sc, "balai"))                     # hari ini sudah menolak: tidak ditawari lagi
    assert not sc.menu
    habis(sc)
    st["day"] += 1
    sc.at_balai(gedung(sc, "balai"))
    habis(sc)
    sc.menu.on_pick("terima")
    nm = type(G.next_scene or G.scene).__name__
    assert nm == "TransisiEnding", nm
    G.change(sc)
    for _ in range(5):
        G.step([])
    # syarat tidak terpenuhi: tidak ditawari
    st2 = dict(st); st2["flags"] = dict(st["flags"]); st2["rep"] = 5
    assert not rumah_ibu.bisa_ending(st2)
    st2["rep"] = 20; st2["flags"]["ibu_tv"] = False
    assert not rumah_ibu.bisa_ending(st2)
    print(f"{gd}: 5 perbaikan, bekal, kebun, kasur, tawaran Pak Kades: ok")
assert any(e[0] == "desa" for e in saga.ENDINGS)
print("rumah ibu ok")
