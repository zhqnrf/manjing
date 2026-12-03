"""Misi rumah & tebus cincin: GPS baru mengajak pulang ke desa kalau uang cukup + ongkos jalan.
Dulu pemain dengan uang pas-pasan bolak-balik kota <-> desa selamanya (ongkos habis di jalan)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import engine, story, saga  # noqa

assert story.ongkos("desa", "desa") == 0
jalan = story.ongkos("bandung", "desa")
assert jalan > 100000, jalan                       # kereta + kapal


def keadaan(city, money, resign=True, **flags):
    st = engine.new_state("Bot", 1, 1)
    st.update(city=city, mq=14, day=90, slot=0, money=money, job="bank", debt=0)
    st["flags"].update(bab2=True, married=True, resign=resign, work_day=90, **flags)
    return st


# 1 uang pas rumah tapi belum termasuk ongkos: tetap kerja, objektif menjelaskan
st = keadaan("bandung", saga.RUMAH + 50000)
assert saga.target(st)[1] != "kavling", saga.target(st)
assert "ongkos" in story.objective(st), story.objective(st)
# 2 cukup rumah + ongkos: pulang bangun
st = keadaan("bandung", saga.RUMAH + jalan + 60000)
assert saga.target(st)[1] == "kavling"
# 3 sudah di desa, kurang sedikit: cari di desa, bukan balik ke kota
st = keadaan("desa", saga.RUMAH - 200000)
assert saga.target(st)[0] == "desa" and saga.target(st)[1] == "sawah", saga.target(st)
# 4 sudah di desa, uang cukup: bangun
st = keadaan("desa", saga.RUMAH)
assert saga.target(st)[1] == "kavling"
print("1 rumah: ongkos pulang ikut dihitung: ok")

# 5 cincin Ibu: dari kota butuh harga cincin + ongkos; di desa cukup harga cincin
st = keadaan("jakarta", saga.CINCIN + 1000, resign=False, cincin_janji=True)
st["mq"] = 10
assert saga.target(st) is None or saga.target(st)[1] != "pasar", saga.target(st)
st["money"] = saga.CINCIN + story.ongkos("jakarta", "desa") + 60000
assert saga.target(st)[1] == "pasar"
st.update(city="desa", money=saga.CINCIN)
assert saga.target(st)[1] == "pasar"
print("2 cincin: ongkos pulang ikut dihitung: ok")
print("rumah ongkos ok")
