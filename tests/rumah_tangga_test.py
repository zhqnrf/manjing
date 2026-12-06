"""Masa awal nikah bertahap: bulan madu (+2), ribut uang (+5), ke mertua (+8), Lebaran (+10), hamil (+15), ngidam (+19).
Dulu 3 hari setelah nikah langsung hamil. Semua kejadian tampil untuk tokoh cowok & cewek."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, rumah_tangga  # noqa
G = main.Game()
ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)

for gd in ("l", "p"):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="bandung", mq=14, day=40, slot=0, money=500000, job="bank", debt=0, energy=80)
    st["flags"].update(bab2=True, married=True, married_day=40, rani_putus=True, bapak_diusir=True)
    for k in ("dinda_cireng", "penjamin", "jodoh_p", "ibu_cincin", "ibu_sakit", "bapak_diusir", "kebakaran"):
        st["flags"]["beat_" + k] = True
    gender.apply(st)
    G.state = st
    G.change(city.CityScene(G))
    for _ in range(10):
        G.step([])
    sc = G.scene
    urut = {}
    for d in range(1, 22):
        st["day"] = 40 + d
        st["events"] = []
        rumah_tangga.new_day(st, st["events"])
        for e in st["events"]:
            urut[e] = d
    assert urut == {"bulan_madu": 2, "ribut_uang": 5, "mertua": 8, "lebaran": 10, "hamil": 15, "ngidam": 19}, urut
    for e in urut:
        sc.talk = None; sc.menu = None
        saga.run_event(sc, e)
        assert sc.talk or sc.menu or type(G.next_scene or G.scene).__name__ == "DialogScene", e
        if sc.talk and sc.talk.get("then"):
            th = sc.talk["then"]; sc.talk = None; th()
            if sc.menu:
                sc.menu.on_pick(sc.menu.options[0][1])
        G.change(sc)
    teks = gender.tx("Laras")
    print(f"{gd}: urutan nikah bertahap {urut} (pasangan {teks}): ok")
print("rumah tangga ok")
