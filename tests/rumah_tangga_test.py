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
        G.change(sc); G.step([])
        saga.run_event(sc, e)
        d = G.next_scene or G.scene
        assert type(d).__name__ == "DialogScene", (e, type(d).__name__)     # adegan penuh, bukan dialog di jalan kota
        assert d.lines[0][0] not in ("masjid",), e
        for _ in range(60):
            cur = G.next_scene or G.scene
            if type(cur).__name__ != "DialogScene":
                break
            cur.chars = 9999
            G.step([ENTER])
        assert (G.next_scene or G.scene) is sc, e
        if e == "ribut_uang":
            assert sc.menu, "menu pertengkaran muncul setelah adegan"
            sc.menu.on_pick("catat")
            d = G.next_scene or G.scene
            assert type(d).__name__ == "DialogScene"
            for _ in range(60):
                cur = G.next_scene or G.scene
                if type(cur).__name__ != "DialogScene":
                    break
                cur.chars = 9999
                G.step([ENTER])
            assert st["flags"].get("catat_uang")
    teks = gender.tx("Laras")
    print(f"{gd}: urutan nikah bertahap {urut} (pasangan {teks}): ok")
print("rumah tangga ok")
