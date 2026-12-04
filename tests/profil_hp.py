"""Ukur beban per frame tiap scene utama dalam mode HP (tombol sentuh aktif).
Hasil: ms/frame untuk update, gambar dunia (draw), skala, flush sprite HD, UI, sentuh + 25 fungsi terberat.
Pakai: python tests/profil_hp.py [jumlah_frame]"""
import cProfile
import os
import pstats
import sys
import tempfile
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ["MANJING_SENTUH"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame  # noqa
import main, engine, scenes, city, gender, sprites, fx, hadiah  # noqa
from engine import SW, SH, W, H  # noqa

N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
G = main.Game()


def keadaan(kota):
    st = engine.new_state("Raka", 1, 1)
    st.update(city=kota, mq=9, day=20, money=500000, job="bank", energy=100)
    st["flags"].update(bab2=True, copet=True, merantau=True)
    return st


def ukur(nama, buat):
    G.state = buat()
    gender.apply(G.state)
    G.change(city.CityScene(G) if nama != "judul" else scenes.TitleScene(G))
    for _ in range(30):
        G.step([])
    sc = G.scene
    t = {"update": 0.0, "draw": 0.0, "skala": 0.0, "flush": 0.0, "ui": 0.0, "sentuh": 0.0}
    from sentuh import SENTUH
    pr = cProfile.Profile()
    pr.enable()
    for f in range(N):
        a = time.perf_counter()
        G.input.begin()
        if hasattr(sc, "keys"):
            pass
        sc.update(); fx.update(); hadiah.update()
        b = time.perf_counter()
        sprites.begin_frame(G.low)
        sc.draw(G.low)
        c = time.perf_counter()
        pygame.transform.scale(G.low, (SW, SH), G.screen)
        d = time.perf_counter()
        sprites.flush(G.screen, SW // W, 0, 0)
        e = time.perf_counter()
        sc.draw_ui(G.screen); fx.draw(G.screen); hadiah.draw(G.screen)
        g = time.perf_counter()
        if SENTUH is not None:
            SENTUH.draw(G.screen)
        h = time.perf_counter()
        t["update"] += b - a; t["draw"] += c - b; t["skala"] += d - c
        t["flush"] += e - d; t["ui"] += g - e; t["sentuh"] += h - g
    pr.disable()
    tot = sum(t.values())
    print(f"\n=== {nama} ({type(sc).__name__}): {tot / N * 1000:.2f} ms/frame  "
          + "  ".join(f"{k}={v / N * 1000:.2f}" for k, v in t.items()))
    st = pstats.Stats(pr)
    st.sort_stats("tottime").print_stats(18)


ukur("judul", lambda: keadaan("bandung"))
ukur("bandung", lambda: keadaan("bandung"))
ukur("jakarta", lambda: keadaan("jakarta"))
ukur("desa", lambda: keadaan("desa"))
