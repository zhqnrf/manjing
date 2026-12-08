"""Dasar engine: ukuran layar, input, teks, suara, simpan data."""
import os
import sys
import json
import math
import random
import array

import pygame

W, H = 320, 180          # resolusi dunia (pixel art)
S = 4                    # skala ke layar
SW, SH = W * S, H * S    # 1280 x 720
FPS = 60
TITLE = "Manjing"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 220, 80)
RED = (235, 75, 75)
GREEN = (95, 215, 115)
GREY = (165, 165, 175)
DARK = (18, 18, 30)
ORANGE = (255, 150, 60)
BLUE = (90, 150, 255)
CREAM = (250, 240, 215)

CONFIRM = (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_KP_ENTER)
BACK = (pygame.K_ESCAPE,)
UP = (pygame.K_w, pygame.K_UP)
DOWN = (pygame.K_s, pygame.K_DOWN)
LEFT = (pygame.K_a, pygame.K_LEFT)
RIGHT = (pygame.K_d, pygame.K_RIGHT)


def rupiah(n):
    n = int(n)
    neg = n < 0
    s = f"{abs(n):,}".replace(",", ".")
    return ("-Rp " if neg else "Rp ") + s


# ---------------------------------------------------------------- teks
_fonts = {}
_font_bytes = None


def _baca_font():
    """Baca font bawaan pygame sekali ke memori. Exe PyInstaller menaruhnya di folder _MEI di Temp yang
    bisa terhapus (pembersih Temp/Storage Sense) saat game masih berjalan -> ukuran font baru = crash."""
    global _font_bytes
    if _font_bytes is None:
        try:
            import io
            from pygame import pkgdata
            with pkgdata.getResource(pygame.font.get_default_font()) as fh:
                _font_bytes = fh.read()
        except Exception:
            _font_bytes = b""
    return _font_bytes


def font(size):
    f = _fonts.get(size)
    if f is None:
        import io
        data = _baca_font()
        try:
            f = pygame.font.Font(io.BytesIO(data), size) if data else pygame.font.Font(None, size)
        except Exception:
            try:
                f = pygame.font.Font(None, size)
            except Exception:
                f = pygame.font.SysFont("arial", size)
        _fonts[size] = f
    return f


# Di HP tidak ada keyboard: petunjuk tombol diganti nama tombol sentuh di layar (urutan penting).
HP_GANTI = [
    ("F11 layar penuh  |  M musik", ""),
    ("F11 atau Alt+Enter layar penuh, M musik. ", ""),
    ("Tekan H atau klik ikon HP di pojok kiri bawah.", "Sentuh tombol HP di kanan atas."),
    ("WASD/Panah jalan, Shift lari, E/Enter interaksi, TAB Buku Catatan, P Peta, H HP, Esc jeda.",
     "Tombol arah: jalan. Lari, Jurnal, Peta, HP: tombol di kanan atas. OK: masuk/ngobrol. Kembali: jeda."),
    ("WASD / Panah: jalan ke segala arah.  Shift: lari.  E: masuk/ngobrol.",
     "Tombol arah: jalan ke segala arah.  Tombol Lari: lari.  OK: masuk/ngobrol."),
    ("V: naik/turun", "Tombol Naik: naik/turun"), ("Tekan V", "Sentuh tombol Naik"),
    ("Tekan H untuk HP", "Sentuh tombol HP"), ("Tekan H", "Sentuh tombol HP"), ("HP (H)", "tombol HP"),
    ("Tahan 1-5: tuang", "Tahan kartu bahan: tuang"), ("Backspace: buang", "Buang: buang"),
    ("Tahan Spasi", "Tahan tombol Tarik"), ("tahan/lepas Spasi", "tahan/lepas tombol Tarik"),
    ("SENTAK (Spasi)", "SENTAK (tombol Tarik)"), ("SENTAK! (Spasi)", "SENTAK! (Tarik)"),
    ("Spasi: PRIIIT!", "Stop: PRIIIT!"), ("Spasi untuk menyergap", "Tombol Tangkap untuk menyergap"),
    ("Pencet Spasi", "Tekan tombol"), ("Panah/WASD", "Tombol arah"), ("Panah:", "Tombol arah:"),
    ("C: ulang dari checkpoint", "Ulang: dari checkpoint"), ("[E] ", "[OK] "), ("   [P] Peta", ""), ("  [P] Peta", ""), ("[P] Peta", ""), ("TAB/Esc", "Jurnal/Kembali"), ("P/Esc", "Peta/Kembali"),
    ("Esc/H", "Kembali/HP"), ("Enter/Esc", "OK/Kembali"), ("OK / Enter", "OK"), ("Enter", "OK"), ("Esc", "Kembali"),
]
_hp_cache = {}


def hp_teks(s):
    if not ANDROID or not s:
        return s
    t = _hp_cache.get(s)
    if t is None:
        t = s
        for a, b in HP_GANTI:
            if a in t:
                t = t.replace(a, b)
        _hp_cache[s] = t
    return t


TEKS_FRAME = []          # kotak teks layar penuh yang digambar frame ini (agar spanduk lagu tidak menimpanya)


def text(surf, s, x, y, size=28, color=WHITE, align="left", shadow=True):
    import gender
    s = hp_teks(gender.tx(s))
    if not s:
        return pygame.Rect(x, y, 0, 0)
    f = font(size)
    img = _render(f, s, color)
    r = img.get_rect()
    if align == "center":
        r.midtop = (x, y)
    elif align == "right":
        r.topright = (x, y)
    else:
        r.topleft = (x, y)
    if shadow:
        # bayangan tipis & transparan supaya huruf kecil tetap tajam (tidak tebal/buram)
        small = size < 28
        sh = _render(f, s, (0, 0, 0), 110 if small else 150)
        off = 1 if small else 2
        surf.blit(sh, r.move(off, off))
    surf.blit(img, r)
    if len(TEKS_FRAME) < 400 and surf.get_width() == SW:
        TEKS_FRAME.append(r.copy())
    return r


_tcache = {}


def _render(f, s, color, alpha=None):
    """Render teks halus (antialias), di-cache supaya ringan dipanggil tiap frame."""
    key = (id(f), s, tuple(color), alpha)
    img = _tcache.get(key)
    if img is None:
        img = f.render(s, True, color)
        if alpha is not None:
            img = img.convert_alpha() if pygame.display.get_surface() else img
            img.set_alpha(alpha)
        if len(_tcache) > 3000:
            _tcache.clear()
        _tcache[key] = img
    return img


def wrap(s, size, maxw):
    s = hp_teks(s)
    f = font(size)
    out = []
    for para in s.split("\n"):
        line = ""
        for word in para.split(" "):
            test = word if not line else line + " " + word
            if f.size(test)[0] <= maxw:
                line = test
            else:
                if line:
                    out.append(line)
                line = word
        out.append(line)
    return out


_PANEL_CACHE = {}


def _panel_surface(w, h, color, border, alpha):
    key = (w, h, color, border, alpha)
    img = _PANEL_CACHE.get(key)
    if img is not None:
        return img
    if len(_PANEL_CACHE) > 120:
        _PANEL_CACHE.clear()
    pad = 10                                   # ruang untuk bayangan
    rad = max(6, min(22, w // 6, h // 3))
    img = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
    # bayangan lembut di bawah
    for i in range(4, 0, -1):
        pygame.draw.rect(img, (0, 0, 0, 28), (pad - i + 2, pad - i + 8, w + i * 2, h + i * 2),
                         border_radius=rad + i)
    # isi bergradasi (atas sedikit lebih terang)
    body = pygame.Surface((w, h), pygame.SRCALPHA)
    top = tuple(min(255, c + 26) for c in color)
    for y in range(h):
        k = y / max(1, h - 1)
        c = tuple(int(top[j] + (color[j] - top[j]) * k) for j in range(3))
        pygame.draw.line(body, (*c, alpha), (0, y), (w, y))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w, h), border_radius=rad)
    body.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    # garis luar gelap, bingkai krem, kilau tipis di dalam
    pygame.draw.rect(img, (12, 10, 20, 255), (pad - 3, pad - 3, w + 6, h + 6), border_radius=rad + 3)
    img.blit(body, (pad, pad))
    pygame.draw.rect(img, border, (pad, pad, w, h), 3, border_radius=rad)
    pygame.draw.rect(img, (255, 255, 255, 40), (pad + 5, pad + 5, w - 10, h - 10), 2, border_radius=max(2, rad - 5))
    _PANEL_CACHE[key] = img
    return img


def panel(surf, rect, color=(20, 20, 40), border=CREAM, alpha=230):
    r = pygame.Rect(rect)
    if r.w < 8 or r.h < 8:
        return
    surf.blit(_panel_surface(r.w, r.h, tuple(color), tuple(border), alpha), (r.x - 10, r.y - 10))


def pill(surf, rect, color=(255, 196, 60), glow=True):
    """Sorotan pilihan menu: kapsul membulat."""
    r = pygame.Rect(rect)
    rad = r.h // 2
    if glow:
        g = pygame.Surface((r.w + 12, r.h + 12), pygame.SRCALPHA)
        pygame.draw.rect(g, (*color, 50), (0, 0, r.w + 12, r.h + 12), border_radius=rad + 6)
        surf.blit(g, (r.x - 6, r.y - 6))
    pygame.draw.rect(surf, (12, 10, 20), r.inflate(4, 4), border_radius=rad + 2)
    pygame.draw.rect(surf, color, r, border_radius=rad)
    hi = tuple(min(255, c + 50) for c in color)
    pygame.draw.rect(surf, hi, (r.x + rad // 2, r.y + 3, r.w - rad, max(2, r.h // 5)), border_radius=rad)


def draw_now_playing(scr, sfx):
    """Spanduk kecil kanan bawah: lagu yang sedang diputar (muncul sebentar saat lagu berganti)."""
    b = getattr(sfx, "banner", None)
    if not b or b[1] <= 0:
        return
    b[1] -= 1
    k = min(1.0, b[1] / 30, (200 - b[1]) / 15)
    w = 64 + font(26).size(b[0])[0]
    calon = [(108, SH - 70), (108, SH - 130), (SW // 2 - w // 2, SH - 70), (SW // 2 - w // 2, 130),
             (SW - w - 20, 130), (20, 180)]

    def kosong(c):
        return pygame.Rect(c[0] - 6, c[1] - 6, w + 12, 58).collidelist(TEKS_FRAME) < 0
    if len(b) < 3:                    # posisi dipilih saat muncul: tempat kosong tanpa teks
        b.append(next((c for c in calon if kosong(c)), calon[0]))
    elif not kosong(b[2]):            # ada teks baru (mis. menu dibuka): pindah ke tempat kosong lain
        b[2] = next((c for c in calon if kosong(c)), b[2])
    x = b[2][0] - int((1 - k) * 60)
    y = b[2][1]
    s = pygame.Surface((w, 46), pygame.SRCALPHA)
    pygame.draw.rect(s, (14, 18, 34, int(220 * k)), (0, 0, w, 46), border_radius=23)
    pygame.draw.rect(s, (255, 214, 110, int(255 * k)), (0, 0, w, 46), 2, border_radius=23)
    # ikon not balok
    c = (255, 214, 110, int(255 * k))
    pygame.draw.ellipse(s, c, (14, 25, 11, 9))
    pygame.draw.ellipse(s, c, (28, 22, 11, 9))
    pygame.draw.line(s, c, (24, 29), (24, 10), 3)
    pygame.draw.line(s, c, (38, 26), (38, 7), 3)
    pygame.draw.line(s, c, (24, 10), (38, 7), 4)
    scr.blit(s, (x, y))
    img = font(26).render(b[0], True, (250, 244, 226))
    img.set_alpha(int(255 * k))
    scr.blit(img, (x + 52, y + 23 - img.get_height() // 2))


def bar(surf, x, y, w, h, frac, color, back=(40, 40, 50)):
    frac = max(0.0, min(1.0, frac))
    pygame.draw.rect(surf, back, (x, y, w, h))
    pygame.draw.rect(surf, color, (x, y, int(w * frac), h))
    pygame.draw.rect(surf, BLACK, (x, y, w, h), 2)


# ---------------------------------------------------------------- input
# di layar sungguhan, tombol yang ditahan juga dicatat dari event (cadangan bila get_pressed() kosong,
# mis. jendela dibuka ulang updater tanpa fokus). Di mode uji (video dummy) tidak dipakai karena uji
# mengirim KEYDOWN tanpa KEYUP.
HELD_FALLBACK = os.environ.get("SDL_VIDEODRIVER") != "dummy"
ANDROID = bool(os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_PRIVATE"))


class Input:
    def __init__(self):
        self.pressed = set()
        self.chars = []
        self.clicks = []          # posisi klik kiri mouse frame ini
        self.held = None
        self.down = set()         # cadangan: tombol yang sedang ditahan menurut event KEYDOWN/KEYUP
        self.vdown = set()        # tombol tiruan dari layar sentuh yang sedang ditahan
        self.focused = True

    def begin(self):
        self.pressed.clear()
        self.chars = []
        self.clicks = []

    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
            self.clicks.append(e.pos)
        if getattr(e, "virtual", False):              # tombol sentuh di layar
            (self.vdown.add if e.type == pygame.KEYDOWN else self.vdown.discard)(e.key)
        if e.type == pygame.KEYDOWN:
            self.pressed.add(e.key)
            self.down.add(e.key)
            if getattr(e, "unicode", "") and not ANDROID:
                self.chars.append(e.unicode)
        elif e.type == pygame.TEXTINPUT and ANDROID:       # keyboard HP mengirim teks lewat TEXTINPUT
            self.chars.extend(e.text)
        elif e.type == pygame.KEYUP:
            self.down.discard(e.key)
        elif e.type in (getattr(pygame, "WINDOWFOCUSLOST", -1), getattr(pygame, "WINDOWMINIMIZED", -1)):
            self.down.clear()             # jangan sampai tombol 'tersangkut' saat pindah jendela
            self.focused = False
        elif e.type in (getattr(pygame, "WINDOWFOCUSGAINED", -1), getattr(pygame, "WINDOWRESTORED", -1)):
            self.focused = True

    def update_held(self):
        try:
            self.held = pygame.key.get_pressed()
            if HELD_FALLBACK:
                self.focused = bool(pygame.key.get_focused())
                if not self.focused:
                    self.down.clear()
        except pygame.error:
            self.held = None

    def p(self, *keys):
        if len(keys) == 1 and isinstance(keys[0], tuple):
            keys = keys[0]
        return any(k in self.pressed for k in keys)

    def h(self, *keys):
        if len(keys) == 1 and isinstance(keys[0], tuple):
            keys = keys[0]
        if any(k in self.vdown for k in keys):
            return True
        if HELD_FALLBACK and any(k in self.down for k in keys):
            return True
        if self.held is None:
            return False
        return any(self.held[k] for k in keys)


# ---------------------------------------------------------------- suara
TRACKS = [("bahagia", "Pulang ke Rumah"), ("duka", "Sesal"), ("judul", "Merantau"), ("desa", "Senja di Rejoso"), ("kota", "Lampu Kota"), ("pulau", "Angin Pantai"),
          ("gelut", "Gang Senggol"), ("kerja", "Banting Tulang"), ("drama", "Hujan di Rumah")]
TRACK_TITLE = dict(TRACKS)


class Sfx:
    def __init__(self):
        self.ok = False
        self.snd = {}
        self.music_on = True
        self.tracks = {}
        self.cur = None
        self.want = "judul"
        self.ch_i = 0
        try:
            pygame.mixer.pre_init(22050, -16, 1, 512)
            pygame.mixer.init()
            init = pygame.mixer.get_init()
            if not init:
                return
            self.rate, _, self.channels = init
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(2)
            self.ok = True
        except Exception:
            self.ok = False
            return
        try:
            self._build()
        except Exception:
            self.ok = False

    def _to_sound(self, samples):
        buf = array.array("h")
        if self.channels == 1:
            buf.extend(samples)
        else:
            for v in samples:
                for _ in range(self.channels):
                    buf.append(v)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _tone(self, freqs, dur, vol=0.22, kind="square", decay=True):
        sr = self.rate
        n = max(1, int(sr * dur))
        out = []
        phase = 0.0
        for i in range(n):
            f = freqs[min(len(freqs) - 1, int(i / n * len(freqs)))]
            phase += f / sr
            if kind == "noise":
                v = random.uniform(-1, 1)
            elif kind == "tri":
                v = 4 * abs(phase % 1 - 0.5) - 1
            else:
                v = 1.0 if (phase % 1) < 0.5 else -1.0
            env = (1 - i / n) if decay else min(1.0, (n - i) / (sr * 0.01))
            out.append(int(v * env * vol * 32767))
        return self._to_sound(out)

    def _synth(self, dur, fn, vol):
        sr = self.rate
        n = max(1, int(sr * dur))
        return self._to_sound([int(max(-1.0, min(1.0, fn(i / sr))) * vol * 32767) for i in range(n)])

    def _build(self):
        t = self._tone
        S = math.sin
        P = 2 * math.pi
        # suara tombol/menu: lembut & beda-beda supaya terasa 'klik'
        self.snd["move"] = self._synth(0.05, lambda x: (S(P * 1500 * x) * 0.7 + S(P * 2300 * x) * 0.3)
                                       * math.exp(-x * 90) + random.uniform(-1, 1) * math.exp(-x * 400) * 0.25, 0.20)
        self.snd["select"] = self._synth(0.22, lambda x: (S(P * (880 if x < 0.06 else 1320) * x)
                                         + 0.3 * S(P * (1760 if x < 0.06 else 2640) * x))
                                         * math.exp(-(x if x < 0.06 else x - 0.06) * 18), 0.20)
        self.snd["back"] = self._synth(0.14, lambda x: S(P * (700 - 1500 * x) * x) * math.exp(-x * 22), 0.20)
        self.snd["toggle"] = self._synth(0.06, lambda x: S(P * 1000 * x) * math.exp(-x * 70)
                                         + S(P * 1500 * x) * math.exp(-x * 120) * 0.4, 0.18)
        self.snd["start"] = self._synth(0.7, lambda x: sum(S(P * f * (x - d)) * math.exp(-(x - d) * 6)
                                        for d, f in ((0, 523), (0.08, 659), (0.16, 784), (0.24, 1046)) if x >= d)
                                        * 0.5, 0.22)
        self.snd["page"] = self._synth(0.12, lambda x: random.uniform(-1, 1) * S(P * x / 0.24) * 0.5, 0.14)
        self.snd["blip"] = t([620], 0.03, 0.08, "tri")
        self.snd["coin"] = t([988, 1318], 0.12, 0.18)
        self.snd["bad"] = t([220, 160], 0.18, 0.22)
        self.snd["punch"] = t([180], 0.07, 0.35, "noise")
        self.snd["kick"] = t([120], 0.12, 0.4, "noise")
        self.snd["block"] = t([400, 300], 0.06, 0.2, "tri")
        self.snd["whoosh"] = t([90], 0.06, 0.12, "noise")
        self.snd["ko"] = t([300, 250, 200, 150, 100], 0.6, 0.3)
        self.snd["win"] = t([523, 659, 784, 1046], 0.5, 0.2)
        self.snd["special"] = t([200, 400, 800, 1200], 0.25, 0.25)
        self.snd["jump"] = t([300, 500], 0.08, 0.12, "tri")
        self.snd["spray"] = t([100], 0.09, 0.05, "noise", decay=False)
        self._build_stingers()
        # musik: beberapa lagu (assets/musik_<nama>.wav), dimuat saat pertama dibutuhkan
        self.tracks = {}
        self.cur = None
        self.want = "judul"
        self.ch_i = 0

    def _noise_lp(self, dur, k, fn):
        """Desis yang dihaluskan (k kecil = makin berat), dikali amplop fn(t)."""
        sr = self.rate
        out, y = [], 0.0
        for i in range(int(sr * dur)):
            y += (random.uniform(-1, 1) - y) * k
            out.append(y * fn(i / sr))
        return out

    def _build_stingers(self):
        """Efek suara singkat saat lagu/tempat berganti, beda tiap suasana."""
        sr = self.rate
        S, P, X = math.sin, 2 * math.pi, math.exp

        def snd(samples, vol):
            return self._to_sound([int(max(-1.0, min(1.0, v)) * vol * 32767) for v in samples])

        def mix(*parts):
            n = max(len(p) for p in parts)
            return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]

        def tone(dur, fn):
            return [fn(i / sr) for i in range(int(sr * dur))]

        # desa: kicau burung + 'tung' kentongan
        chirp = tone(0.7, lambda t: sum(S(P * (2600 + 900 * ((t - d) * 14 % 1)) * (t - d)) * X(-(t - d) * 18)
                                        for d in (0.0, 0.12, 0.42, 0.52) if t >= d) * 0.45)
        tung = tone(0.5, lambda t: S(P * 330 * t) * X(-t * 9) * 0.6)
        self.snd["st_desa"] = snd(mix(chirp, tung), 0.5)
        # kota: klakson 'tin-tin' + desir kendaraan lewat
        horn = tone(0.42, lambda t: ((1 if (t * 410) % 1 < .5 else -1) * .5 + (1 if (t * 520) % 1 < .5 else -1) * .5)
                    * (1 if t < .12 or .2 < t < .36 else 0) * 0.35)
        swish = self._noise_lp(0.6, 0.25, lambda t: S(P * t / 1.2) ** 2 * 0.8)
        self.snd["st_kota"] = snd(mix(horn, swish), 0.45)
        # pulau: debur ombak + camar
        wave = self._noise_lp(1.1, 0.12, lambda t: (S(P * t / 2.2) ** 2) * 1.6)
        gull = tone(0.5, lambda t: S(P * (1500 - 700 * t) * t) * X(-t * 6) * (t > .15) * 0.25)
        self.snd["st_pulau"] = snd(mix(wave, gull), 0.55)
        # gelut: dentuman berat + denting logam
        boom = tone(0.6, lambda t: S(P * (40 + 90 * X(-t * 20)) * t) * X(-t * 5))
        clang = tone(0.5, lambda t: (S(P * 1250 * t) + S(P * 1873 * t) * .6) * X(-t * 10) * 0.3)
        self.snd["st_gelut"] = snd(mix(boom, clang, self._noise_lp(0.15, 0.6, lambda t: X(-t * 30) * .6)), 0.6)
        # kerja: lonceng 'ding' + tepuk
        ding = tone(0.8, lambda t: (S(P * 1046 * t) + .4 * S(P * 2092 * t)) * X(-t * 4) * 0.5)
        self.snd["st_kerja"] = snd(mix(ding, self._noise_lp(0.1, 0.9, lambda t: X(-t * 40) * .5)), 0.45)
        # drama: guntur jauh
        self.snd["st_drama"] = snd(self._noise_lp(1.6, 0.03, lambda t: min(1, t / 0.15) * X(-t * 2.2) * 6), 0.5)
        # ayam berkokok: "ku-ku-ruu-yuuuk"
        def kokok(t):
            segs = ((0.0, 0.12, 620, 700), (0.15, 0.27, 640, 720), (0.30, 0.55, 700, 980), (0.58, 1.15, 980, 620))
            for a, b, f1, f2 in segs:
                if a <= t < b:
                    k = (t - a) / (b - a)
                    f = f1 + (f2 - f1) * k
                    e = min(1, (t - a) / 0.02) * min(1, (b - t) / 0.05)
                    return (S(P * f * t) + 0.5 * S(P * 2 * f * t) + 0.3 * S(P * 3 * f * t)) * e * 0.5 \
                        * (1 + 0.3 * S(P * 28 * t))
            return 0.0
        self.snd["kokok"] = snd(tone(1.2, kokok), 0.4)
        self.snd["jangkrik"] = snd(tone(0.35, lambda t: S(P * 4400 * t) * (S(P * 60 * t) > 0.3)
                                          * min(1, (0.35 - t) / 0.05) * 0.4), 0.25)
        # judul: kilau naik
        self.snd["st_judul"] = snd(tone(0.9, lambda t: sum(S(P * f * (t - d)) * X(-(t - d) * 5)
                                                          for d, f in ((0, 784), (.07, 988), (.14, 1175), (.21, 1568))
                                                          if t >= d) * 0.3), 0.45)

    def _track(self, name):
        if name not in self.tracks:
            snd = None
            try:
                base = getattr(sys, "_MEIPASS", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
                snd = pygame.mixer.Sound(os.path.join(base, "assets", f"musik_{name}.wav"))
            except (pygame.error, FileNotFoundError, OSError):
                snd = None
            self.tracks[name] = snd
        return self.tracks[name]

    @property
    def music(self):
        return self._track(self.want) if self.ok else None

    def play(self, name):
        if self.ok and name in self.snd:
            try:
                self.snd[name].play()
            except Exception:
                pass

    def set_volumes(self, music, sfx):
        """music, sfx: 0-10."""
        self.mvol = max(0, min(10, music)) / 10 * 0.8
        if not self.ok:
            return
        for snd in self.snd.values():
            snd.set_volume(max(0, min(10, sfx)) / 10)
        for snd in self.tracks.values():
            if snd:
                snd.set_volume(self.mvol)
        if self.mvol <= 0:
            self.stop_music()
        elif self.music_on and self.cur is None:
            self.start_music()

    def stop_music(self, fade=0):
        if not self.ok:
            return
        for c in (0, 1):
            try:
                if fade:
                    pygame.mixer.Channel(c).fadeout(fade)
                else:
                    pygame.mixer.Channel(c).stop()
            except Exception:
                pass
        self.cur = None

    def start_music(self):
        """Mainkan lagu yang diinginkan sekarang (crossfade dari lagu sebelumnya)."""
        if not (self.ok and self.music_on and getattr(self, "mvol", 0.5) > 0):
            return
        snd = self._track(self.want)
        if snd is None or self.cur == self.want:
            return
        try:
            old = pygame.mixer.Channel(self.ch_i)
            if self.cur is not None:
                old.fadeout(900)
                self.ch_i = 1 - self.ch_i
            snd.set_volume(getattr(self, "mvol", 0.5))
            switching = self.cur is not None
            pygame.mixer.Channel(self.ch_i).play(snd, loops=-1, fade_ms=900 if switching else 400)
            self.cur = self.want
            if switching:          # spanduk hanya saat lagu berganti, bukan saat game baru dibuka
                self.banner = [TRACK_TITLE.get(self.want, self.want), 200]
        except Exception:
            pass

    def set_track(self, name):
        """Lagu yang diminta adegan. Kalau pemain memilih lagu tetap, itu yang dipakai."""
        if not name:
            return
        self.scene_want = name
        target = getattr(self, "fixed", None) or name
        if target == self.want:
            return
        self.want = target
        if self.music_on and self.cur is not None:
            self.play("st_" + target)
            self.start_music()

    def set_fixed(self, name):
        """name: 'auto' / None = ikut adegan, atau nama lagu."""
        self.fixed = name if name in TRACK_TITLE else None
        want = self.fixed or getattr(self, "scene_want", self.want)
        if want != self.want:
            self.want = want
            if self.music_on and self.cur is not None:
                self.start_music()

    def toggle_music(self):
        if not self.ok:
            return
        self.music_on = not self.music_on
        if self.music_on:
            self.start_music()
        else:
            self.stop_music(300)


# ---------------------------------------------------------------- simpan
def data_dir():
    base = (os.environ.get("ANDROID_PRIVATE") if ANDROID else None) or os.environ.get("APPDATA")         or os.path.expanduser("~")
    d = os.path.join(base, "SimulatorWNI")
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        d = os.path.dirname(os.path.abspath(sys.argv[0]))
    return d


PROFILES = 5


def slot_path(n):
    return os.path.join(data_dir(), f"profil{n}.json")


def _migrate_old():
    """Save lama (save.json) dipindah ke profil 1."""
    old = os.path.join(data_dir(), "save.json")
    if os.path.exists(old) and not os.path.exists(slot_path(1)):
        try:
            with open(old, "r", encoding="utf-8") as f:
                st = json.load(f)
            base = new_state()
            base.update(st)
            base["profile"] = 1
            base.setdefault("name", "Yudi")
            base["city"] = "bandung"
            base["mq"] = max(base.get("mq", 0), 4)
            with open(slot_path(1), "w", encoding="utf-8") as f:
                json.dump(base, f)
        except (OSError, ValueError):
            pass
        try:
            os.remove(old)
        except OSError:
            pass


def save_game(state, checkpoint=True):
    n = state.get("profile")
    if not n:
        return False
    try:
        import time
        state["saved_at"] = time.time()
        tmp = slot_path(n) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f)
        os.replace(tmp, slot_path(n))
        if checkpoint:
            simpan_checkpoint(state)
        return True
    except OSError:
        return False


# ---------------------------------------------------------------- checkpoint otomatis
CP_MAX = 6          # checkpoint terakhir yang disimpan per profil


def cp_path(n):
    return os.path.join(data_dir(), f"profil{n}_checkpoint.json")


def baca_checkpoint(n):
    try:
        with open(cp_path(n), "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def simpan_checkpoint(state):
    """Satu checkpoint per hari & tiap misi berganti (6 terakhir). Keadaan yang sudah tamat tidak disimpan,
    jadi checkpoint terakhir selalu titik tepat sebelum ending."""
    n = state.get("profile")
    if not n or state.get("done") or state.get("failed") or state.get("ending"):
        return
    try:
        import story
        label = story.objective(state)
    except Exception:
        label = ""
    cps = baca_checkpoint(n)
    isi = {"day": state.get("day", 1), "slot": state.get("slot", 0), "mq": state.get("mq", 0),
           "label": str(label)[:90], "state": json.loads(json.dumps(state))}
    if cps and cps[-1].get("day") == isi["day"] and cps[-1].get("mq") == isi["mq"]:
        cps[-1] = isi                                   # hari & misi sama: perbarui yang terakhir
    else:
        cps.append(isi)
    try:
        tmp = cp_path(n) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cps[-CP_MAX:], f)
        os.replace(tmp, cp_path(n))
    except OSError:
        pass


def muat_checkpoint(n, i=-1):
    """Pulihkan profil n ke checkpoint i (default: terakhir). Kembalikan keadaan baru atau None."""
    cps = baca_checkpoint(n)
    if not cps:
        return None
    data = dict(cps[i]["state"])
    for k in ("done", "failed", "ending"):
        data.pop(k, None)
    base = new_state()
    base.update(data)
    base["profile"] = n
    save_game(base, checkpoint=False)            # memuat checkpoint tidak menambah checkpoint baru
    return base


def hapus_checkpoint(n):
    try:
        os.remove(cp_path(n))
    except OSError:
        pass


def load_game(n):
    try:
        with open(slot_path(n), "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and "day" in data:
            end = data.get("ending") or {}
            if data.get("failed") and end.get("eid") == "pulang" and (data.get("flags") or {}).get("bab2"):
                data["failed"] = False                     # bug lama: resign di Bab 2 dianggap gagal 21 hari
                data.pop("ending", None)
            base = new_state()
            base.update(data)
            base["profile"] = n
            return base
    except (OSError, ValueError):
        pass
    return None


def delete_save(n):
    try:
        os.remove(slot_path(n))
    except OSError:
        pass
    hapus_checkpoint(n)


def list_profiles():
    _migrate_old()
    return {n: load_game(n) for n in range(1, PROFILES + 1)}


def new_state(name="Yudi", diff=1, profile=None):
    return {
        "name": name,
        "profile": profile,
        "day": 1,
        "slot": 0,          # 0 pagi, 1 siang, 2 sore, 3 malam
        "money": DIFFS[diff]["start"],
        "energy": 100,
        "skill": 0,
        "rep": 0,
        "cv": False,
        "job": None,
        "city": "desa",
        "x": 150,
        "mq": 0,
        "diff": diff,
        "flags": {},
        "phone": [],
        "stats": {"ojol": 0, "warung": 0, "menang": 0, "kalah": 0, "lamar": 0, "kerja": 0,
                  "jalan": 0},
    }


SLOTS = ["Pagi", "Siang", "Sore", "Malam"]

DIFFS = [
    {"name": "Santai", "pay": 1.3, "lodge": 0.7, "cpu": -1, "start": 90000,
     "desc": "Upah besar, penginapan murah, preman lebih lemah."},
    {"name": "Normal", "pay": 1.5, "lodge": 0.8, "cpu": 0, "start": 75000,
     "desc": "Seimbang, sesuai cerita."},
    {"name": "Susah", "pay": 0.75, "lodge": 1.4, "cpu": 1, "start": 30000,
     "desc": "Upah kecil, penginapan mahal, preman jago gelut."},
]


def diff_of(st):
    i = st.get("diff", 1) if st else 1
    return DIFFS[i if i in (0, 1, 2) else 1]


# ---------------------------------------------------------------- pengaturan
DEFAULT_SETTINGS = {"lagu": "auto", "fs_v2": True, "music": 6, "sfx": 8, "fullscreen": True, "text_speed": 1, "shake": True,
                    "hints": True, "pad_ikut": False, "fps": ANDROID, "ayam_ikut": True, "endings": []}


def load_settings():
    s = dict(DEFAULT_SETTINGS)
    try:
        with open(os.path.join(data_dir(), "pengaturan.json"), "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            for k in s:
                if k in d and type(d[k]) is type(s[k]):
                    s[k] = list(d[k]) if isinstance(d[k], list) else d[k]
        if isinstance(d, dict) and "fs_v2" not in d:
            s["fullscreen"] = True          # versi lama: default jendela kecil -> sekarang layar penuh
        if isinstance(d, dict) and "pad_v2" not in d:
            s["pad_ikut"] = False         # sejak v3.25.7: tombol arah sentuh default diam di pojok
    except (OSError, ValueError):
        pass
    s["fs_v2"] = True
    s["pad_v2"] = True
    s["endings"] = list(s.get("endings", []))
    try:
        pass
    except (OSError, ValueError):
        pass
    return s


def save_settings(s):
    try:
        with open(os.path.join(data_dir(), "pengaturan.json"), "w", encoding="utf-8") as f:
            json.dump(s, f)
    except OSError:
        pass


def wipe_all():
    for n in range(1, PROFILES + 1):
        delete_save(n)
    for name in ("pengaturan.json", "save.json"):
        try:
            os.remove(os.path.join(data_dir(), name))
        except OSError:
            pass


def hilite(surf, rect):
    """Sorotan baris terpilih (teks tetap kuning): kapsul transparan berbingkai."""
    r = pygame.Rect(rect)
    rad = r.h // 2
    g = pygame.Surface(r.size, pygame.SRCALPHA)
    pygame.draw.rect(g, (255, 196, 60, 46), (0, 0, r.w, r.h), border_radius=rad)
    surf.blit(g, r.topleft)
    pygame.draw.rect(surf, (255, 206, 90), r, 2, border_radius=rad)


def topbar(surf, title, mid=(), right=(), h=64):
    """Bilah atas minigame yang tidak pernah bertabrakan.
    title: str atau (str, warna). mid: [(str, warna)] di kiri-tengah. right: [(str, warna)] rata kanan.
    Huruf dikecilkan bertahap sampai semuanya muat; tetap kepanjangan -> teks tengah dipotong '...'."""
    import gender
    panel(surf, (12, 12, SW - 24, h), alpha=210)
    if isinstance(title, str):
        title = (title, YELLOW)
    mid = [m for m in mid if m and m[0]]
    right = [r for r in right if r and r[0]]
    gap = 28
    left0, right0 = 30, SW - 40

    def w(s, sz):
        return font(sz).size(hp_teks(gender.tx(s)))[0]
    for big in (36, 34, 32, 30, 28, 26, 24, 22):
        small = min(28, big - 4) if big > 28 else big - 2
        tw = w(title[0], big)
        mw = sum(w(s, small) for s, _ in mid) + gap * len(mid)
        rw = sum(w(s, big) for s, _ in right) + gap * max(0, len(right) - 1)
        if left0 + tw + mw + gap + rw <= right0:
            break
    y_big = 12 + (h - font(big).get_height()) // 2 + 2
    y_small = 12 + (h - font(small).get_height()) // 2 + 2
    text(surf, title[0], left0, y_big, big, title[1])
    x = left0 + tw + gap
    xr = right0
    for s, c in reversed(right):
        text(surf, s, xr, y_big, big, c, "right")
        xr -= w(s, big) + gap
    for s, c in mid:
        sw_ = w(s, small)
        if x + sw_ > xr:                          # benar-benar tidak muat: potong
            while s and x + w(s + "...", small) > xr:
                s = s[:-1]
            if not s:
                break
            s += "..."
            sw_ = w(s, small)
        text(surf, s, x, y_small, small, c)
        x += sw_ + gap


def kotak_teks(surf, lines, y, gap=8, pad=22, minw=560):
    """Panel di tengah layar yang lebarnya mengikuti baris terpanjang (tidak pernah ada teks keluar kotak).
    lines: [(teks, ukuran, warna)]. Baris kepanjangan mengecil dulu, lalu dibungkus."""
    import gender
    maxw = SW - 120
    rows = []
    for s, size, col in lines:
        s2 = hp_teks(gender.tx(s))
        sz = size
        while sz > 20 and font(sz).size(s2)[0] > maxw:
            sz -= 2
        if font(sz).size(s2)[0] > maxw:
            for ln in wrap(s2, sz, maxw):
                rows.append((ln, ln, sz, col))
        else:
            rows.append((s, s2, sz, col))           # teks asli: text() yang mengubahnya (sekali)
    w = max([minw] + [font(sz).size(m)[0] + 2 * pad + 20 for _, m, sz, _ in rows])
    h = pad * 2 + sum(font(sz).get_height() + gap for _, _, sz, _ in rows) - gap
    panel(surf, (SW // 2 - w // 2, y, w, h))
    yy = y + pad
    for ln, _, sz, col in rows:
        text(surf, ln, SW // 2, yy, sz, col, "center")
        yy += font(sz).get_height() + gap
    return pygame.Rect(SW // 2 - w // 2, y, w, h)
