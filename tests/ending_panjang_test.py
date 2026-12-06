"""Semua ending diputar sampai layar akhir (tokoh cowok & cewek), setiap adegan digambar.
Ending selain rumah kini punya babak lanjutan dari ending_panjang.LANJUT."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, saga, ending_panjang  # noqa
G = main.Game()
ENTER = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)

for eid in ending_panjang.LANJUT:
    assert len(ending_panjang.LANJUT[eid]) >= 7, eid
for gd in ("l", "p"):
    for eid, *_ in saga.ENDINGS:
        st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, None)
        st["gender"] = gd
        engine.list_profiles = (lambda s=st: (lambda: {1: s}))()
        saga.putar_ulang(G, eid)
        n = 0
        teks = []
        for _ in range(4000):
            sc = G.next_scene or G.scene
            nm = type(sc).__name__
            if nm == "EndingScene":
                break
            if nm == "DialogScene":
                ln = sc.lines[sc.k] if sc.k < len(sc.lines) else None
                if ln and (not teks or teks[-1] != ln[2]):
                    teks.append(ln[2]); n += 1
                    G.step([]); G.draw() if hasattr(G, "draw") else None
                    sc.chars = 9999
                G.step([ENTER])
            else:
                G.step([ENTER] if nm != "CityScene" else [])
        assert type(G.next_scene or G.scene).__name__ == "EndingScene", (gd, eid, type(G.scene).__name__)
        if eid in ending_panjang.LANJUT:
            akhir = ending_panjang.LANJUT[eid][-1][2]
            import gender
            ujung = gender.tx(akhir)[-18:]
            assert any(ujung in t for t in teks), (gd, eid, ujung, teks[-2:])
        if eid in ("rumah", "utuh", "berbakti", "pacaran"):
            assert not any("ijab kabul" in t or "Enam bulan kemudian" in t for t in teks), (gd, eid)   # tidak nikah lagi
        if gd == "p":
            for t in teks:
                assert G.state["gender"] == "p" and " Rani" not in t and "Laras" not in t, (eid, t)
        print(f"{gd} {eid}: {n} adegan")
print("ending panjang ok")
