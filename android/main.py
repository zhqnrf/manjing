"""Titik masuk versi Android: jalankan game (folder game/, aset di ../assets dari folder itu).

Di APK semua file .py sudah diubah jadi .pyc, jadi game dimuat lewat import, bukan lewat nama file.

Kalau game tertutup sendiri (force close), penyebabnya dicatat ke folder aplikasi:
- error Python -> langsung ditampilkan di layar (bisa difoto), lalu disimpan;
- crash native (SIGSEGV dsb) -> dicatat faulthandler, ditampilkan saat aplikasi dibuka lagi."""
import importlib
import os
import sys
import traceback

ROOT = os.path.dirname(os.path.abspath(__file__))
DIR = os.environ.get("ANDROID_PRIVATE", ROOT)
F_ERR = os.path.join(DIR, "manjing_error.txt")
F_NATIVE = os.path.join(DIR, "manjing_crash_native.txt")
F_JEJAK = os.path.join(DIR, "manjing_jejak.txt")       # tahap startup terakhir yang tercapai
# salinan catatan di folder Download (bisa dibuka pemain lewat "File Saya" tanpa PC;
# Android 11+ mengizinkan aplikasi membuat file sendiri di Download tanpa izin tambahan)
PUB = "/storage/emulated/0/Download"
F_PUB = os.path.join(PUB, "manjing_log.txt")
F_LOGCAT = os.path.join(PUB, "manjing_logcat.txt")
os.environ["MANJING_LOG"] = F_PUB          # game/main.py menulis catatan kinerja (FPS) ke sini


def jejak(tahap):
    import time
    for p in (F_JEJAK, F_PUB):
        try:
            with open(p, "a") as fh:
                fh.write(time.strftime("%H:%M:%S ") + tahap + "\n")
        except OSError:
            pass


# catatan baru tiap kali dibuka (yang lama disimpan sebagai *_sebelumnya.txt)
for _p in (F_PUB, F_LOGCAT):
    try:
        if os.path.exists(_p):
            os.replace(_p, _p.replace(".txt", "_sebelumnya.txt"))
    except OSError:
        pass


def pilih_log(nama):
    """File log di Download yang benar-benar bisa ditulis. File dengan nama sama yang dibuat pemasangan lama
    (sebelum uninstall) tidak boleh ditimpa oleh aplikasi baru, jadi pakai nama lain (manjing_log_2.txt, ...)."""
    for i in range(1, 30):
        p = os.path.join(PUB, nama if i == 1 else nama.replace(".txt", "_%d.txt" % i))
        try:
            with open(p, "a"):
                pass
            return p
        except OSError:
            continue
    return os.path.join(DIR, nama)                # cadangan: folder aplikasi


F_PUB = pilih_log("manjing_log.txt")
F_LOGCAT = pilih_log("manjing_logcat.txt")
os.environ["MANJING_LOG"] = F_PUB
try:
    import platform
    jejak("Manjing mulai | Python %s | %s | %s" % (sys.version.split()[0], platform.machine(), platform.platform()))
except Exception as _e:
    jejak("Manjing mulai (info platform gagal: %r)" % (_e,))
# rekam log milik aplikasi ini sendiri (logcat) ke Download, untuk melacak crash di luar Python
try:
    import subprocess
    _logcat = subprocess.Popen(["logcat", "-v", "time", "-f", F_LOGCAT],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    jejak("logcat direkam ke " + F_LOGCAT)
except Exception as _e:
    jejak("logcat gagal: %r" % (_e,))


def baca(p):
    try:
        with open(p) as fh:
            return fh.read().strip()
    except OSError:
        return ""


def layar_error(judul, isi):
    """Tampilkan teks error di layar sampai disentuh (atau 60 detik)."""
    try:
        import pygame
        pygame.init()
        scr = pygame.display.get_surface()
        if scr is None:
            try:
                scr = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            except Exception:
                scr = pygame.display.set_mode((1280, 720))
        w, h = scr.get_size()
        uk = max(14, h // 40)
        font = pygame.font.Font(None, uk + 6)
        baris = [judul, "Foto layar ini dan kirim ke pembuat game. Sentuh layar untuk menutup.", ""]
        maks = max(20, w // (uk // 2 + 1))
        for b in isi.splitlines():
            while len(b) > maks:
                baris.append(b[:maks])
                b = "   " + b[maks:]
            baris.append(b)
        muat = max(4, h // (uk + 4) - 4)
        baris = baris[:3] + baris[3:][-muat:]
        scr.fill((25, 20, 30))
        for i, b in enumerate(baris):
            warna = (255, 200, 90) if i == 0 else (230, 230, 230)
            scr.blit(font.render(b, True, warna), (12, 10 + i * (uk + 4)))
        pygame.display.flip()
        jam = pygame.time.Clock()
        for _ in range(30 * 60):
            for e in pygame.event.get():
                if e.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN, pygame.KEYDOWN, pygame.QUIT):
                    return
            jam.tick(30)
    except Exception:
        pass


# crash native sebelumnya (dari folder aplikasi / Download) -> salin ke catatan sekarang
F_CRASH = os.path.join(PUB, "manjing_crash.txt")
for _p in (F_NATIVE, F_CRASH):
    _isi = baca(_p)
    if _isi:
        jejak("CRASH NATIVE SEBELUMNYA (%s):\n%s" % (_p, _isi))
        try:
            os.replace(_p, _p.replace(".txt", "_sebelumnya.txt"))
        except OSError:
            pass

# faulthandler: crash native (SIGSEGV dsb) -> traceback Python ditulis ke Download (cadangan: folder aplikasi)
_fh = None
try:
    import faulthandler
    try:
        _fh = open(F_CRASH, "w")
    except OSError:
        _fh = open(F_NATIVE, "w")
    faulthandler.enable(file=_fh, all_threads=True)
    jejak("faulthandler aktif -> " + _fh.name)
except Exception as _e:
    jejak("faulthandler gagal: %r" % (_e,))

jejak("python mulai " + sys.version.split()[0])
sys.path.insert(0, os.path.join(ROOT, "game"))
sys.modules.pop("main", None)                 # nama 'main' harus menunjuk game/main, bukan file ini
try:
    jejak("import pygame")
    import pygame
    jejak("pygame %s (SDL %s) ok" % (pygame.version.ver, ".".join(map(str, pygame.get_sdl_version()))))
    pygame.init()
    jejak("pygame.init ok; video=%s" % (pygame.display.get_driver() if pygame.display.get_init() else "-"))
    try:
        info = pygame.display.Info()
        jejak("layar %dx%d" % (info.current_w, info.current_h))
    except Exception as e:
        jejak("info layar gagal: %r" % (e,))
    jejak("import game")
    modul = importlib.import_module("main")
    jejak("jalankan game")
    modul.main()
    jejak("game selesai normal")
except SystemExit:
    pass
except BaseException:
    teks = traceback.format_exc()
    jejak("ERROR PYTHON:\n" + teks)
    try:
        with open(F_ERR, "w") as fh:
            fh.write(teks)
    except OSError:
        pass
    layar_error("Manjing berhenti karena error", teks + "\nTahap: " + " > ".join(baca(F_JEJAK).splitlines()))
    raise
finally:
    try:
        import faulthandler
        faulthandler.disable()
        _fh.close()
        if os.path.getsize(_fh.name) == 0:
            os.remove(_fh.name)
    except Exception:
        pass
