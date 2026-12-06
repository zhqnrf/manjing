"""Beli & ganti baju: toko di Mal Plaza Jakarta dan Mal Balikpapan, lemari di rumah/kos, tampil di dunia & potret."""
import os, sys, tempfile, json
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, gender, baju, data, portrait, world, island, hdworld as hw  # noqa
G = main.Game()
SHOTS = os.path.join(HERE, "shots")


def habis(sc):
    for _ in range(10):
        if not sc.talk:
            return
        th = sc.talk.get("then"); sc.talk = None
        if th:
            th()


def gedung(sc, kota, bid):
    return next(b["b"] for b in sc.isl.buildings if b["city"] == kota and b["b"]["id"] == bid)


assert any(b["id"] == "mal_bpp" for b in world.CITIES["balikpapan"]["buildings"])
for gd in ("l", "p"):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="jakarta", mq=12, day=30, slot=0, money=3000000, job="admin", debt=0)
    st["flags"].update(bab2=True, sari_ask=True, sari_done=True, sari_thanks=True)
    gender.apply(st); G.state = st
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    awal = dict(data.PLAYER_LOOK)
    assert awal["top"] == "kemeja"
    sc.at_mall(gedung(sc, "jakarta", "mal"))
    assert sc.menu.options[0][1] == "baju", sc.menu.options
    sc.menu.on_pick("baju")
    assert sc.menu and "TOKO BAJU" in sc.menu.title, sc.menu and sc.menu.title
    assert [o[1] for o in sc.menu.options][:3] == ["atas", "bawah", "aks"]
    mal = gedung(sc, "jakarta", "mal")
    semua = []
    for sl in ("atas", "bawah", "aks"):
        sc.menu.on_pick(sl)
        assert sc.menu.title.endswith(baju.SLOT_NAMA[sl].upper()), sc.menu.title
        assert len(sc.menu.options) <= 13, (sl, len(sc.menu.options))       # muat di layar
        semua += [o[1] for o in sc.menu.options]
        sc.menu.on_pick("kembali")
        assert "TOKO BAJU" in sc.menu.title and " - " not in sc.menu.title
    assert "kaos_merah" in semua and "jaket_kulit" in semua
    assert ("rok_batik" in semua) == (gd == "p") and ("peci" in semua) == (gd == "l") and ("hijab" in semua) == (gd == "p")
    sc.menu.on_pick("atas")
    jas = next(o for o in sc.menu.options if o[1] == "jas")
    assert not jas[2], "jas khusus manajer"
    # beli jaket kulit -> langsung dipakai, uang berkurang, kembali ke kategori yang sama
    sc.menu.on_pick("jaket_kulit"); habis(sc)
    assert st["money"] == 3000000 - 600000
    assert data.PLAYER_LOOK["top"] == "jaket" and data.PLAYER_LOOK["shirt"] == (36, 32, 32)
    assert sc.menu and sc.menu.title.endswith("BAJU") and " - " in sc.menu.title
    assert "jaket_kulit" not in [o[1] for o in sc.menu.options]                 # sudah punya
    baju.menu_toko(sc, mal, "bawah")
    sc.menu.on_pick("jeans"); habis(sc)
    assert data.PLAYER_LOOK["pants"] == (60, 90, 140) and data.PLAYER_LOOK["skirt"] is False
    baju.menu_toko(sc, mal, "aks")
    sc.menu.on_pick("kacamata"); habis(sc)
    assert data.PLAYER_LOOK["glasses"]
    assert portrait.SPECS[portrait.PLAYER_KEY]["cloth"] == (36, 32, 32) and portrait.SPECS[portrait.PLAYER_KEY]["glasses"]
    # gambar pemain di dunia dengan baju baru
    sc.menu = None
    G.change(island.IslandScene(G))
    for _ in range(40):
        G.step([])
    if gd == "l":
        G.draw() if hasattr(G, "draw") else None
        pygame.image.save(G.screen, os.path.join(SHOTS, "baju_dunia.png"))
    isc = G.scene
    isc.talk = None
    # lemari di kos: ganti kembali ke kemeja Ibu, lepas kacamata
    baju.menu_lemari(isc)
    assert isc.menu.title == "LEMARI BAJU"
    isc.menu.on_pick("kemeja_ibu")
    assert data.PLAYER_LOOK["top"] == "kemeja" and data.PLAYER_LOOK["pants"] == (60, 90, 140)
    isc.menu.on_pick("kacamata")                                                 # pilih aksesori dipakai = lepas
    assert not data.PLAYER_LOOK["glasses"]
    isc.menu.on_pick("jaket_kulit")
    isc.menu = None
    # simpan -> muat ulang: baju tetap
    st2 = json.loads(json.dumps(st))
    gender.apply(None) if False else None
    data.PLAYER_LOOK.clear(); data.PLAYER_LOOK.update(awal)
    gender.apply(st2)
    assert data.PLAYER_LOOK["top"] == "jaket" and data.PLAYER_LOOK["pants"] == (60, 90, 140), data.PLAYER_LOOK
    # profil baru: baju default
    st3 = engine.new_state("Baru", 1, 2); st3["gender"] = gd
    gender.apply(st3)
    assert data.PLAYER_LOOK["top"] == "kemeja" and not data.PLAYER_LOOK["glasses"]
    G.state = st; gender.apply(st)
    # manajer bisa beli jas
    st["flags"]["jabatan"] = 3
    sc = city.CityScene(G); G.change(sc)
    for _ in range(20):
        G.step([])
    sc.talk = None; sc.menu = None
    baju.menu_toko(sc, {"id": "mal"}, "atas")
    assert next(o for o in sc.menu.options if o[1] == "jas")[2]
    sc.menu = None
    # Balikpapan: mal langsung ke butik
    st["city"] = "balikpapan"
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    sc.at_mall(gedung(sc, "balikpapan", "mal_bpp"))
    assert sc.menu and "BUTIK BORNEO" in sc.menu.title, sc.menu and sc.menu.title
    sc.menu = None
    # rumah: ada lemari
    st["city"] = "desa"
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    sc = G.scene
    sc.talk = None; sc.menu = None
    sc.at_rumah(gedung(sc, "desa", "rumah"))
    assert "lemari" in [o[1] for o in sc.menu.options]
    sc.menu.on_pick("lemari")
    assert sc.menu.title == "LEMARI BAJU"
    sc.menu = None
    print(f"{gd}: beli, pakai, lemari, simpan-muat, jas manajer, butik Balikpapan: ok")
print("baju ok")
