"""Ekspor dunia Manjing (peta, gedung, tokoh, cerita) ke web3d/src/dunia.json untuk versi 3D (three.js).

Jalankan: .venv/Scripts/python.exe tools/ekspor_3d.py
Versi 3D tidak menyalin data dengan tangan: ubah data di game/, lalu ekspor ulang.
"""
import json
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(AKAR, "game"))
os.chdir(AKAR)

import pygame  # noqa: E402

pygame.init()
pygame.display.set_mode((64, 64))

import data  # noqa: E402
import gender  # noqa: E402
import ibu  # noqa: E402
import island  # noqa: E402
import saga  # noqa: E402
import story  # noqa: E402
import world  # noqa: E402
from engine import DIFFS  # noqa: E402


def pasangan(tabel):
    return [{"a": sorted(k)[0], "b": sorted(k)[1], "biaya": v[0], "lama": v[1], "alat": v[2]} for k, v in tabel.items()]


def baris(isi):
    """[(latar, siapa, teks, opsi)] -> daftar biasa; opsi panggung dipakai untuk daftar tokoh."""
    out = []
    for b in isi:
        op = b[3] if len(b) > 3 and isinstance(b[3], dict) else {}
        out.append({"l": b[0], "w": b[1], "t": b[2], "tokoh": op.get("tokoh"), "aku": op.get("aku", True)})
    return out


def main():
    isl = island.Island()
    gedung = []
    for b in isl.buildings:
        d = {k: v for k, v in b["b"].items() if k not in ("x", "w", "type") and not k.startswith("_")}
        d.update(type=b["type"], city=b["city"], x=b["x"], y=b["y"], w=b["w"], h=b["h"], door=list(b["door"]))
        gedung.append(d)
    keluar = {
        "mw": island.MW, "mh": island.MH,
        "g": ["".join(str(k) for k in baris_) for baris_ in isl.g],
        "block": ["".join("1" if v else "0" for v in baris_) for baris_ in isl.block],
        "gedung": gedung,
        "warga": [{k: (list(v) if isinstance(v, tuple) else v) for k, v in f.items()} for f in isl.fillers],
        "lampu": [list(p) for p in isl.lamps],
        "mobil": [list(p[:2]) for p in isl.cars_parked],
        "deco": [list(p) for p in isl.deco],
        "jalan": [list(r) for r in isl.roads],
        "daerah": {k: list(v) for k, v in island.DISTRICTS.items()},
        "pulau": {k: list(v) for k, v in island.ISLANDS.items()},
        "namaPulau": island.ISLAND_NAME, "pulauKota": island.ISLAND_OF,
        "kota": {k: {"name": c["name"], "theme": c["theme"], "lodging": c["lodging"]} for k, c in world.CITIES.items()},
        "urutKota": world.CITY_ORDER,
        "kapal": pasangan(world.FERRY), "rute": pasangan(world.ROUTES),
        "looks": dict(world.LOOKS, _l=gender.LOOK_L, _p=gender.LOOK_P,
                      **{f["name"]: f["look"] for f in data.FIGHTERS if f["id"] in ("ujang", "codet", "bogel", "copet")}),
        "petarung": {f["id"]: {k: f[k] for k in ("name", "title", "hp", "speed", "punch", "kick", "desc")}
                     for f in data.FIGHTERS},
        "perusahaan": world.COMPANIES, "bos": world.BOSSES, "tips": world.TIPS, "kendaraan": world.KENDARAAN,
        "soal": [{"q": q, "o": o, "a": a} for q, o, a in data.QUESTIONS],
        "diffs": DIFFS, "misi": [list(m) for m in story.MAIN], "misi2": [list(m) for m in saga.MAIN2],
        "hp": {str(k): list(v) for k, v in story.PHONE.items()},
        "pagi": {"umum": story.MORNING, "cari": story.MORNING_CARI, "kerja": story.MORNING_KERJA,
                 "rantau": story.MORNING_RANTAU, "desa": story.MORNING_DESA},
        "gaji": saga.GAJI, "pekerjaan": saga.JOBS, "chatLaras": saga.LARAS_CHAT,
        "ending": [list(e) for e in saga.ENDINGS],
        "endingTeks": dict({k: baris(v) for k, v in saga.END_TEXT.items()}, jodoh=baris(gender.JODOH_END)),
        "mulaiBab2": [list(x) for x in saga.start({"day": 0, "flags": {}}, {"pos": "{POS}", "name": "{PT}", "tier": 1})],
        "bukaL": baris(gender.opening({"gender": "l"})), "bukaP": baris(gender.opening({"gender": "p"})),
        "intro": baris(story.INTRO),
        "nikahP": [baris(gender.propose_lines_p(True)), baris(gender.propose_lines_p(False))],
        "gantiKalimatP": gender.SENTENCES_P,
        "ibu": {k: [[list(b) for b in obrol] if isinstance(obrol, (list, tuple)) else obrol for obrol in getattr(ibu, k)]
                for k in ("IBU_DESA", "IBU_RANTAU", "IBU_KERJA", "IBU_LUNAS", "IBU_UTANG", "IBU_RANI", "IBU_PUTUS",
                          "IBU_LARAS", "IBU_NIKAH")},
    }
    tujuan = os.path.join(AKAR, "web3d", "src", "dunia.json")
    os.makedirs(os.path.dirname(tujuan), exist_ok=True)
    with open(tujuan, "w", encoding="utf-8") as fh:
        json.dump(keluar, fh, ensure_ascii=False, separators=(",", ":"))
    print("ok", tujuan, os.path.getsize(tujuan) // 1024, "KB;", len(gedung), "gedung,", len(isl.fillers), "rumah warga,",
          len(isl.deco), "deco")
    print("contoh ibu:", keluar["ibu"]["IBU_DESA"][:2])


main()
