"""Modif kendaraan: cat, velg, stiker, knalpot (lebih cepat), kirim pulang ke desa (bukan ontel lagi),
bonceng Ibu & hadiahkan kendaraan untuk Ibu di Pasar Desa, epilog. Motor & mobil, tokoh cowok & cewek."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, gender, kisah, modif, hdworld  # noqa
G = main.Game()


def kota(st, k):
    st["city"] = k
    G.change(city.CityScene(G))
    for _ in range(5):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    return sc


def habis(sc):
    while sc.talk:
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()


shot = pygame.Surface((640, 140), pygame.SRCALPHA)
shot.fill((120, 170, 120))
for gd, kd in (("l", "motor"), ("p", "mobil")):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, mq=10, day=30, slot=0, money=40000000, job="bank", debt=0, energy=60, rep=0, kendaraan=kd, naik=True)
    st["flags"].update(bab2=True)
    gender.apply(st)
    G.state = st
    sc = kota(st, "bandung")
    sc.at_ojol({"name": "Pangkalan Ojol", "id": "ojol"})
    assert "modif" in [o[1] for o in sc.menu.options]
    sc.menu.on_pick("modif")
    uang = st["money"]
    sc.menu.on_pick("cat")
    sc.menu.on_pick("hijau")
    habis(sc)
    assert st["modif"]["warna"] == "hijau" and st["money"] == uang - modif.CAT[kd]
    for key in ("velg", "stiker", "knalpot"):
        modif.bengkel(sc); sc.menu.on_pick("pasang_" + key); habis(sc)
        assert st["modif"][key]
    assert modif.gaya(st) == (modif.WARNA["hijau"], True, True)
    assert modif.bonus_cepat(st) > 0
    for i, d in enumerate(("kiri", "kanan", "atas", "bawah")):
        img = hdworld.ride_img(kd, d, modif.gaya(st))
        polos = hdworld.ride_img(kd, d)
        assert pygame.image.tobytes(img, "RGBA") != pygame.image.tobytes(polos, "RGBA"), (kd, d)
        shot.blit(img, ((0 if kd == "motor" else 320) + i * 78, 20))
    # di desa masih ontel sebelum dikirim
    assert not modif.boleh_di_desa(st)
    sc = kota(st, "desa")
    assert modif.opsi_pasar(st) == []
    sc = kota(st, "bandung")
    modif.bengkel(sc); sc.menu.on_pick("kirim"); habis(sc)
    assert modif.boleh_di_desa(st)
    sc = kota(st, "desa")
    for _ in range(3):
        G.step([])                                   # gambar pemain di atas kendaraan sendiri di desa
    saga_pasar = [o[1] for o in modif.opsi_pasar(st)]
    assert saga_pasar == ["ibu_jalan", "ibu_hadiah"], saga_pasar
    rep = st["rep"]
    modif.pilih_pasar(sc, "ibu_jalan"); habis(sc)
    assert st["rep"] == rep + 1 and not modif.opsi_pasar(st)[0][2]          # sekali sehari
    modif.pilih_pasar(sc, "ibu_hadiah")
    sc.menu.on_pick("ya"); habis(sc)
    assert st["kendaraan"] is None and st["flags"]["ibu_kendaraan"] == kd and st["modif"] == {}
    ep = " ".join(x[2] for x in kisah.epilog(st, "rumah"))
    assert "hijau" in ep, ep
    print(f"{gd} {kd}: cat, velg, stiker, knalpot, kirim pulang, bonceng & hadiah Ibu: ok")
pygame.image.save(shot, os.path.join(HERE, "shots", "modif_kendaraan.png"))
print("modif ok")
