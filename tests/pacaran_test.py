"""Tokoh cewek: di kedai (misi melamar) bisa memilih tetap pacaran & membangun rumah Bapak-Ibu dulu.
Harga rumah separuh (kekasih melunasi sisanya) -> ending 'Rumah dari Cinta'. Pilihan menikah tetap ada."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, saga, city, gender, world  # noqa
G = main.Game()
st = engine.new_state("Cika", 1, 1)
st.update(gender="p", jodoh="Arya", city="bandung", mq=13, day=45, slot=0, money=3500000, debt=0, energy=100)
st["flags"].update(bab2=True, copet=True, merantau=True, laras_met=True)
G.state = st
gender.apply(st)
G.change(city.CityScene(G))
for _ in range(5):
    G.step([])
sc = G.scene
sc.talk = None
kedai = next(b for b in world.CITIES["bandung"]["buildings"] if b["type"] == "kedai")

# 1 menu kedai: lamar & tetap pacaran tersedia
saga.at_kedai(sc, kedai)
ids = [o[1] for o in sc.menu.options]
label = next(o[0] for o in sc.menu.options if o[1] == "tunda")
assert "lamar" in ids and "pacaran" in label.lower(), (ids, label)
print("1 tokoh cewek: pilihan menikah & 'tetap pacaran' ada di kedai: ok")

# 2 pilih tetap pacaran -> rumah separuh harga
sc.menu.on_pick("tunda")
sc.menu = None
assert st["mq"] == 14 and st["flags"].get("tetap_pacaran") and not st["flags"].get("married")
assert saga.harga_rumah(st) == saga.RUMAH // 2
assert str(saga.RUMAH // 2 // 1000) in saga.objective(st).replace(".", "")
print("2 tetap pacaran: misi rumah Bapak-Ibu, harga separuh: ok")

# 3 bangun di kavling -> ending Rumah dari Cinta
st.update(city="desa", money=saga.RUMAH // 2 + 1000)
akhir = []
asli = saga.ending
saga.ending = lambda scene, eid: akhir.append(eid)
saga.at_kavling(sc, {})
sc.menu.on_pick("bangun")
assert not akhir                                    # Bab 6: rumah dibangun dulu, lalu syukuran
import bangun_rumah
st["flags"]["rumah_tahap"] = bangun_rumah.JADI
sc.talk = None
saga.at_kavling(sc, {})
sc.talk["then"]()
sc.menu.on_pick("syukuran")
saga.ending = asli
assert akhir == ["pacaran"], akhir
assert "pacaran" in [e[0] for e in saga.ENDINGS]
print("3 bangun rumah -> ending 'Rumah dari Cinta': ok")
print("pacaran ok")
