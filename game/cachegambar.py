"""Cache gambar tokoh di disk, supaya HP tidak perlu menggambar ulang tokoh (lambat: ~10 ms/gambar di PC,
berkali lipat di HP) setiap kali game dibuka.

- Paket bawaan  : assets/tokoh_cache.bin, dibuat di PC oleh tools/bake_tokoh.py dan ikut di APK.
- Cache pemain  : <folder data>/cache_tokoh/<hash>.bin, berisi gambar yang dibuat di HP sendiri
                  (mis. tokoh dengan ekspresi tertentu), disimpan sekali lalu dipakai lagi.
Aktif di Android, atau di PC bila MANJING_CACHE=1. MANJING_BAKE=1 dipakai alat pembuat paket."""
import hashlib
import json
import os
import struct
import zlib

import pygame

MAGIC = b"MJC1"
AKTIF = bool(os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE")
             or os.environ.get("MANJING_CACHE"))
BAKE = bool(os.environ.get("MANJING_BAKE"))
PAKET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tokoh_cache.bin")

_indeks = None          # hash -> (offset, panjang, w, h) di paket bawaan
_fh = None
_dir = None
DIKUMPULKAN = {}        # mode bake: hash -> (w, h, bytes RGBA)


def kunci_hash(key):
    return hashlib.md5(repr(key).encode("utf-8")).hexdigest()[:20]


def _buka():
    global _indeks, _fh
    if _indeks is not None:
        return
    _indeks = {}
    try:
        _fh = open(PAKET, "rb")
        if _fh.read(4) != MAGIC:
            raise ValueError("bukan paket tokoh")
        n = struct.unpack("<I", _fh.read(4))[0]
        _indeks = {k: tuple(v) for k, v in json.loads(_fh.read(n).decode("utf-8")).items()}
    except (OSError, ValueError):
        _indeks, _fh = {}, None


def _folder():
    global _dir
    if _dir is None:
        try:
            from engine import data_dir
            _dir = os.path.join(data_dir(), "cache_tokoh")
            os.makedirs(_dir, exist_ok=True)
        except Exception:
            _dir = ""
    return _dir


def _ke_surface(w, h, data):
    buat = getattr(pygame.image, "frombytes", None) or pygame.image.fromstring
    img = buat(data, (w, h), "RGBA")
    if pygame.display.get_surface() is not None:      # format layar: blit ~3x lebih cepat
        try:
            img = img.convert_alpha()
        except pygame.error:
            pass
    return img


def ambil(key):
    """Gambar dari paket bawaan / cache pemain, atau None."""
    h = kunci_hash(key)
    _buka()
    got = _indeks.get(h)
    if got is not None and _fh is not None:
        off, n, w, hh = got
        try:
            _fh.seek(off)
            return _ke_surface(w, hh, zlib.decompress(_fh.read(n)))
        except (OSError, zlib.error, ValueError):
            pass
    d = _folder()
    if d:
        p = os.path.join(d, h + ".bin")
        try:
            with open(p, "rb") as fh:
                w, hh = struct.unpack("<HH", fh.read(4))
                return _ke_surface(w, hh, zlib.decompress(fh.read()))
        except (OSError, zlib.error, ValueError, struct.error):
            pass
    return None


def simpan(key, img):
    w, h = img.get_size()
    raw = pygame.image.tobytes(img, "RGBA") if hasattr(pygame.image, "tobytes") else pygame.image.tostring(img, "RGBA")
    if BAKE:
        DIKUMPULKAN[kunci_hash(key)] = (w, h, raw)
        return
    d = _folder()
    if not d:
        return
    try:
        tmp = os.path.join(d, kunci_hash(key) + ".tmp")
        with open(tmp, "wb") as fh:
            fh.write(struct.pack("<HH", w, h) + zlib.compress(raw, 6))
        os.replace(tmp, tmp[:-4] + ".bin")
    except OSError:
        pass


def ambil_atau(key, buat):
    """Pakai gambar tersimpan bila ada; kalau belum, buat lalu simpan (hanya saat cache aktif)."""
    if not (AKTIF or BAKE):
        return buat()
    if not BAKE:
        img = ambil(key)
        if img is not None:
            return img
    img = buat()
    simpan(key, img)
    return img


def tulis_paket(path):
    """Mode bake: tulis semua gambar yang terkumpul ke satu paket."""
    indeks, blobs, off = {}, [], 0
    for h, (w, hh, raw) in sorted(DIKUMPULKAN.items()):
        z = zlib.compress(raw, 9)
        indeks[h] = [off, len(z), w, hh]
        blobs.append(z)
        off += len(z)
    awal = 8
    while True:                                      # offset = posisi sesudah kepala; ulangi sampai panjangnya tetap
        geser = {h: [v[0] + awal] + v[1:] for h, v in indeks.items()}
        kepala = json.dumps(geser, separators=(",", ":")).encode("utf-8")
        if 8 + len(kepala) == awal:
            break
        awal = 8 + len(kepala)
    with open(path, "wb") as fh:
        fh.write(MAGIC + struct.pack("<I", len(kepala)) + kepala)
        for z in blobs:
            fh.write(z)
    return len(indeks), os.path.getsize(path)
