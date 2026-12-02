"""Teks harus sesuai keadaan: pesan pagi, pesan HP terjadwal, pesan harian Bab 2, chat HP."""
import os, sys, tempfile, random, copy
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, story, saga, phone  # noqa
G = main.Game()


def run_days(n=80, **kw):
    out = []
    for seed in range(n):
        random.seed(seed)
        s = engine.new_state("Yudi", 1, 1)
        s.update(kw.pop("_dummy", {}) or {})
        s.update(copy.deepcopy(kw))
        s["day"] = kw.get("day", 5)
        out += story.new_day(s)
    return " | ".join(out)


# 1. sudah kerja: tidak ada ajakan 'cari kerja' / 'lowongan' / 'dua hari lagi'
kerja = run_days(120, job="barista", mq=9, city="bandung", day=18, flags={"bab2": True})
for bad in ("Semangat cari kerja", "Info lowongan", "Dua hari lagi", "Sisa waktu"):
    assert bad not in kerja, ("kerja", bad)
# 2. masih di desa (belum merantau): tidak ada 'tetangga kamar', Kades tidak tanya kabar rantau, Dimas belum dikenal
desa = run_days(120, mq=1, city="desa", day=16)
for bad in ("Tetangga kamar", "kabarmu di rantau", "Job Fair"):
    assert bad not in desa, ("desa", bad)
desa7 = run_days(40, mq=1, city="desa", day=7)
assert "Job Fair" not in desa7
# 3. sudah menikah: pesan harian tidak bilang 'nikah nanti'
for seed in range(200):
    random.seed(seed)
    s = engine.new_state("Yudi", 1, 1)
    s.update(job="barista", mq=14, city="bandung", day=30, b2=10, debt=0)
    s["flags"].update(bab2=True, married=True, married_day=25, beat_hamil=True, beat_lebaran=True)
    saga.rel(s)
    out = " ".join(saga.new_day(s))
    assert "nikah nanti" not in out, out
# 4. chat HP: di desa tidak ada topik kangen/oleh-oleh; jawaban soal Bapak sesuai cerita
s = engine.new_state("Yudi", 1, 1)
s.update(city="desa", mq=1)
for d in range(1, 40):
    for who in ("Ibu", "Dinda", "Bayu"):
        tp = phone.topics(who, str(d), phone.CHAT[who], s)
        assert not set(tp) & phone.RANTAU_ONLY, (who, tp)
s["flags"]["bapak_pergi"] = True
assert phone.bapak_reply(s) in phone.BAPAK_PERGI
s["flags"]["bapak_berubah"] = True
assert phone.bapak_reply(s) in phone.BAPAK_BERUBAH
print("keadaan ok")
