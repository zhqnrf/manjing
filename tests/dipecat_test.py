"""Bolos kerja: minggu dengan 0-1 hari masuk = peringatan terakhir; dua minggu berturut-turut = dipecat.
Plus: adegan ending tokoh cewek menampilkan pasangan jodohnya (bukan Laras)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, saga, scenes, gender, world  # noqa
G = main.Game()


def keadaan():
    st = engine.new_state("Yudi", 1, 1)
    st.update(day=20, mq=9, job="bank", salary_day=20, work_days=0, debt=0)
    st["flags"]["bab2"] = True
    return st


# 1 seminggu tidak masuk: peringatan terakhir, belum dipecat
st = keadaan()
out = saga.new_day(st)
assert "end_dipecat" not in st.get("events", []) and any("PERINGATAN TERAKHIR" in s for s in out), out
# 2 minggu berikutnya cuma masuk 1 hari: dipecat
st["salary_day"], st["work_days"] = st["day"], 1
saga.new_day(st)
assert "end_dipecat" in st["events"], st["events"]
print("1 bolos 2 minggu berturut-turut -> dipecat (minggu pertama peringatan): ok")

# 3 masuk normal di antaranya: peringatan direset
st = keadaan()
saga.new_day(st)
st["salary_day"], st["work_days"] = st["day"], 4
saga.new_day(st)
st["salary_day"], st["work_days"] = st["day"], 0
saga.new_day(st)
assert "end_dipecat" not in st["events"] and st["zero_weeks"] == 1, (st["events"], st["zero_weeks"])
print("2 masuk rajin di antaranya -> peringatan mulai dari awal lagi: ok")

# 4 tokoh cewek: adegan ending menampilkan jodohnya, bukan Laras
st = engine.new_state("Cika", 1, None)
st.update(gender="p", jodoh="Fajar")
G.state = st
gender.apply(st)
ds = scenes.DialogScene(G, [("rumah_baru", "", "Enam bulan kemudian.", {"tokoh": ["Laras", "Bima", "{N}"]})], lambda: None)
G.change(ds)
for _ in range(5):
    G.step([])
dipakai = []
asli = scenes.sp.draw_person
scenes.sp.draw_person = lambda surf, lk, *a, **k: dipakai.append(lk)
ds.draw(G.low)
scenes.sp.draw_person = asli
tanpa_mood = [{k: v for k, v in lk.items() if k != "mood"} for lk in dipakai]
assert world.LOOKS["Fajar"] in tanpa_mood and world.LOOKS["Laras"] not in tanpa_mood, "pasangan tokoh cewek salah"
print("3 ending tokoh cewek: pasangan = jodohnya (Fajar), bukan Laras: ok")
print("dipecat ok")
