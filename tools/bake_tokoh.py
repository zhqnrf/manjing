"""Buat assets/tokoh_cache.bin: semua gambar tokoh HD (dunia terbuka & pertarungan) dibuat di PC,
lalu dibawa APK supaya HP tidak perlu menggambar tokoh saat main (penyebab tersendat).
Jalankan sebelum build APK:  .venv/Scripts/python.exe tools/bake_tokoh.py"""
import os
import sys
import time

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["MANJING_BAKE"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame  # noqa: E402

pygame.init()
pygame.display.set_mode((8, 8))
import cachegambar, hdpeople, world, data, gender, sprites  # noqa: E402,E401
from sprites import make_look  # noqa: E402

t0 = time.perf_counter()
looks = {}


def tambah(lk):
    if lk:
        looks[hdpeople._key(lk)] = dict(lk)


for lk in world.LOOKS.values():
    tambah(lk)
for lk in sprites.look_pool():
    tambah(lk)
for spec in (gender.LOOK_L, gender.LOOK_P):                 # tokoh utama cowok & cewek
    tambah(make_look(**spec))
for f in data.FIGHTERS:
    tambah(f.get("look"))
print(len(looks), "look")

POSE_TARUNG = ("punch", "kick", "special", "block", "hurt", "jump", "ko")
n = 0
for i, lk in enumerate(looks.values()):
    for d in ("atas", "bawah", "kiri", "kanan"):            # dunia terbuka: 4 arah x 4 frame x jalan/diam
        for fr in range(4):
            for mv in (False, True):
                hdpeople.person_view(lk, d, fr, mv)
    for p in POSE_TARUNG:
        hdpeople.person(lk, p, 0, 1)
    if (i + 1) % 10 == 0:
        print(f"  {i + 1}/{len(looks)} look, {len(cachegambar.DIKUMPULKAN)} gambar, "
              f"{time.perf_counter() - t0:.0f} dtk")
out = os.path.join(HERE, "..", "assets", "tokoh_cache.bin")
jumlah, besar = cachegambar.tulis_paket(out)
print(f"selesai: {jumlah} gambar, {besar / 1024 / 1024:.1f} MB -> {out} ({time.perf_counter() - t0:.0f} dtk)")
