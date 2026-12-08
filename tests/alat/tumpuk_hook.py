"""Pencatat teks: setiap engine.text dicatat per frame; teks yang saling tumpuk / keluar layar dilaporkan.
Dipakai: python tumpuk_hook.py <skrip uji> -> menjalankan skrip itu dengan pencatat aktif."""
import os, sys, runpy, json, atexit, tempfile
os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("APPDATA", tempfile.mkdtemp())
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "game"))
import engine  # noqa

ASLI = engine.text
FRAME = []
TEMUAN = {}
_n_mod = [0]


def text(surf, s, x, y, size=28, color=engine.WHITE, align="left", shadow=True):
    r = ASLI(surf, s, x, y, size, color, align, shadow)
    if surf is not None and surf.get_size() == (engine.SW, engine.SH) and r.w and r.h:
        FRAME.append((pygame_rect(r), str(s)))
    return r


def pygame_rect(r):
    return (r.x, r.y, r.w, r.h)


def _pasang():
    if len(sys.modules) == _n_mod[0]:
        return
    _n_mod[0] = len(sys.modules)
    for m in list(sys.modules.values()):
        try:
            if getattr(m, "text", None) is ASLI:
                m.text = text
            if getattr(m, "panel", None) is ASLI_PANEL:
                m.panel = panel
        except Exception:
            pass


SHOT = os.environ.get("TUMPUK_SHOT")
_shot_n = [0]


def periksa(scene, layar=None):
    nama = type(scene).__name__ if scene else "?"
    n0 = len(TEMUAN)
    rs = FRAME[:]
    FRAME.clear()
    for i, (a, sa) in enumerate(rs):
        ax, ay, aw, ah = a
        if ax < -2 or ay < -2 or ax + aw > engine.SW + 2 or ay + ah > engine.SH + 2:
            TEMUAN.setdefault((nama, "KELUAR", sa[:50], ""), a)
        for b, sb in rs[i + 1:]:
            if sb == sa:
                continue
            bx, by, bw, bh = b
            ix = min(ax + aw, bx + bw) - max(ax, bx)
            iy = min(ay + ah, by + bh) - max(ay, by)
            if ix > 4 and iy > 6:
                kecil = min(aw * ah, bw * bh)
                if ix * iy > 0.12 * kecil:
                    TEMUAN.setdefault((nama, "TUMPUK", sa[:50], sb[:50]), (a, b))
    if SHOT and layar is not None and len(TEMUAN) > n0 and _shot_n[0] < 40:
        import pygame, re
        _shot_n[0] += 1
        k = list(TEMUAN)[-1]
        nm = re.sub(r"[^A-Za-z0-9]+", "_", f"{os.path.basename(sys.argv[0])[:-3]}_{_shot_n[0]}_{k[0]}_{k[1]}_{k[2][:20]}")
        pygame.image.save(layar, os.path.join(SHOT, nm + ".png"))


ASLI_PANEL = engine.panel


def panel(surf, rect, *a, **k):
    out = ASLI_PANEL(surf, rect, *a, **k)
    if surf is not None and surf.get_size() == (engine.SW, engine.SH):
        x, y, w, h = rect
        FRAME[:] = [(r, s) for r, s in FRAME                  # teks di bawah panel tertutup: abaikan
                    if not (r[0] >= x - 4 and r[1] >= y - 4 and r[0] + r[2] <= x + w + 4 and r[1] + r[3] <= y + h + 4)]
    return out


engine.text = text
engine.panel = panel
import main  # noqa
_step = main.Game.step


def step(self, *a, **k):
    _pasang()
    FRAME.clear()
    out = _step(self, *a, **k)
    periksa(getattr(self, "scene", None), getattr(self, "screen", None))
    return out


main.Game.step = step


@atexit.register
def lapor():
    out = os.environ.get("TUMPUK_OUT")
    import re
    rows = sorted({tuple(re.sub(r"\d+", "#", x) for x in k) for k in TEMUAN})
    if out:
        with open(out, "a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps([os.path.basename(sys.argv[0])] + list(r), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    skrip = sys.argv[1]
    sys.argv = [skrip] + sys.argv[2:]
    _pasang()
    runpy.run_path(skrip, run_name="__main__")
