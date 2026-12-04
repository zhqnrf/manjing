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


def jejak(tahap):
    try:
        with open(F_JEJAK, "a") as fh:
            fh.write(tahap + "\n")
    except OSError:
        pass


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


# crash sebelumnya? tampilkan dulu sekali
lama = baca(F_ERR)
native = baca(F_NATIVE)
tahap = baca(F_JEJAK)
if native or lama:
    teks = (lama + "\n\n" if lama else "") + (("Crash native:\n" + native + "\n\n") if native else "") \
        + "Tahap startup terakhir:\n" + "\n".join(tahap.splitlines()[-6:])
    for p in (F_ERR, F_NATIVE):
        try:
            os.replace(p, p + ".lama")
        except OSError:
            pass
    layar_error("Manjing sempat tertutup sendiri sebelumnya", teks)
try:
    os.remove(F_JEJAK)
except OSError:
    pass

_fh = None
try:
    import faulthandler
    _fh = open(F_NATIVE, "w")
    faulthandler.enable(file=_fh, all_threads=True)
except Exception:
    pass

jejak("python mulai " + sys.version.split()[0])
sys.path.insert(0, os.path.join(ROOT, "game"))
sys.modules.pop("main", None)                 # nama 'main' harus menunjuk game/main, bukan file ini
try:
    jejak("import game")
    modul = importlib.import_module("main")
    jejak("jalankan game")
    modul.main()
    jejak("game selesai normal")
except SystemExit:
    pass
except BaseException:
    teks = traceback.format_exc()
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
        if os.path.getsize(F_NATIVE) == 0:
            os.remove(F_NATIVE)
    except Exception:
        pass
