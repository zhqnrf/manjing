"""Rumah Rani di Bandung + ajak dugem sendiri (dari chat HP & dari rumah Rani). Cowok & cewek (Reza)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, phone, rumah_rani  # noqa
G = main.Game()


def habis(sc):
    for _ in range(10):
        if not sc.talk:
            return
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()


for gd in ("l", "p"):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="bandung", mq=9, day=20, slot=0, money=900000, job="gudang", debt=0, energy=80)
    st["flags"].update(bab2=True)
    gender.apply(st); G.state = st
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    rr = next(b for b in sc.isl.buildings if b["b"]["id"] == "rumah_rani")
    assert rr["city"] == "bandung"
    # masuk rumah lewat handler kota
    sc.at_teman(rr)
    vs = [o[1] for o in sc.menu.options]
    assert vs[:3] == ["ngobrol", "martabak", "dugem"], vs
    hati = saga.rel(st)["rani"]
    sc.menu.on_pick("ngobrol"); habis(sc)
    assert saga.rel(st)["rani"] == hati + 3
    sc.at_teman(rr)
    assert not next(o for o in sc.menu.options if o[1] == "ngobrol")[2]       # sekali sehari
    sc.menu.on_pick("martabak"); habis(sc)
    assert st["money"] == 900000 - rumah_rani.MARTABAK
    # ajak dugem dari rumah -> diskotik
    sc.at_teman(rr)
    sc.menu.on_pick("dugem"); habis(sc)
    nm = type(G.next_scene or G.scene).__name__
    assert nm == "DiskotikScene", nm
    d = G.next_scene or G.scene
    d.done({"tagihan": 150000, "pulang_awal": True, "jam": "23.00", "pas": 3})
    G.change(sc)
    for _ in range(20):
        G.step([])
    assert not saga.bisa_ajak_dugem(st)                                       # sudah dugem hari ini
    # besok: ajak lewat chat HP
    st["day"] += 1
    sc.talk = None; sc.menu = None
    ph = phone.Phone(sc)
    ph.who = "Rani"
    opsi = ph.reply_opts()
    assert phone.AJAK_DUGEM in opsi, opsi
    ph.send(phone.AJAK_DUGEM)
    for _ in range(200):
        if ph.update(type("I", (), {"p": lambda s, *k: False, "h": lambda s, *k: False, "clicks": []})(), sc.sfx):
            break
    habis(sc)
    nm = type(G.next_scene or G.scene).__name__
    assert nm == "DiskotikScene", nm
    G.change(sc)
    for _ in range(20):
        G.step([])
    # malam & setelah putus
    sc.talk = None; sc.menu = None
    st["slot"] = 3
    sc.at_teman(rr)
    assert sc.talk and "malam" in sc.talk["lines"][0][1].lower()
    sc.talk = None
    st["slot"] = 0
    st["flags"]["rani_putus"] = True
    sc.at_teman(rr)
    assert sc.talk and not sc.menu and not saga.bisa_ajak_dugem(st)
    sc.talk = None
    print(f"{gd}: rumah {gender.tx('Rani')}, ngobrol, martabak, dugem dari rumah & HP: ok")
print("rumah rani ok")
