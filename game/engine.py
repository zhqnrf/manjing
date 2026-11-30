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


def font(size):
    f = _fonts.get(size)
    if f is None:
        f = pygame.font.Font(None, size)
        _fonts[size] = f
    return f


def text(surf, s, x, y, size=28, color=WHITE, align="left", shadow=True):
    f = font(size)
    img = f.render(s, False, color)
    r = img.get_rect()
    if align == "center":
        r.midtop = (x, y)
    elif align == "right":
        r.topright = (x, y)
    else:
        r.topleft = (x, y)
    if shadow:
        sh = f.render(s, False, BLACK)
        surf.blit(sh, r.move(2, 2))
    surf.blit(img, r)
    return r


def wrap(s, size, maxw):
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


def panel(surf, rect, color=(20, 20, 40), border=CREAM, alpha=230):
    r = pygame.Rect(rect)
    box = pygame.Surface(r.size, pygame.SRCALPHA)
    box.fill((*color, alpha))
    surf.blit(box, r.topleft)
    pygame.draw.rect(surf, border, r, 4)
    pygame.draw.rect(surf, BLACK, r.inflate(4, 4), 2)


def bar(surf, x, y, w, h, frac, color, back=(40, 40, 50)):
    frac = max(0.0, min(1.0, frac))
    pygame.draw.rect(surf, back, (x, y, w, h))
    pygame.draw.rect(surf, color, (x, y, int(w * frac), h))
    pygame.draw.rect(surf, BLACK, (x, y, w, h), 2)


# ---------------------------------------------------------------- input
class Input:
    def __init__(self):
        self.pressed = set()
        self.chars = []
        self.held = None

    def begin(self):
        self.pressed.clear()
        self.chars = []

    def event(self, e):
        if e.type == pygame.KEYDOWN:
            self.pressed.add(e.key)
            if getattr(e, "unicode", ""):
                self.chars.append(e.unicode)

    def update_held(self):
        self.held = pygame.key.get_pressed()

    def p(self, *keys):
        if len(keys) == 1 and isinstance(keys[0], tuple):
            keys = keys[0]
        return any(k in self.pressed for k in keys)

    def h(self, *keys):
        if len(keys) == 1 and isinstance(keys[0], tuple):
            keys = keys[0]
        if self.held is None:
            return False
        return any(self.held[k] for k in keys)


# ---------------------------------------------------------------- suara
class Sfx:
    def __init__(self):
        self.ok = False
        self.snd = {}
        self.music = None
        self.music_on = True
        try:
            pygame.mixer.pre_init(22050, -16, 1, 512)
            pygame.mixer.init()
            init = pygame.mixer.get_init()
            if not init:
                return
            self.rate, _, self.channels = init
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(1)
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

    def _build(self):
        t = self._tone
        self.snd["blip"] = t([660], 0.04, 0.15)
        self.snd["select"] = t([520, 780], 0.08, 0.18)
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
        # musik: lagu pentatonis (nuansa gamelan) yang diulang-ulang
        sr = self.rate
        notes = [0, 2, 4, 7, 4, 2, 9, 7, 0, 4, 7, 9, 7, 4, 2, 0,
                 2, 4, 7, 9, 12, 9, 7, 4, 7, 4, 2, 4, 2, 0, -3, 0]
        bass = [0, 0, 7, 7, 5, 5, 7, 7]
        step = 0.22
        n_step = int(sr * step)
        out = []
        p1 = p2 = 0.0
        for i, nt in enumerate(notes):
            f = 392 * 2 ** (nt / 12)
            fb = 98 * 2 ** (bass[(i // 4) % len(bass)] / 12)
            for j in range(n_step):
                p1 += f / sr
                p2 += fb / sr
                env = math.exp(-j / (sr * 0.09))
                v = (4 * abs(p1 % 1 - 0.5) - 1) * env * 0.10
                v += (1.0 if (p2 % 1) < 0.5 else -1.0) * 0.035
                out.append(int(v * 32767))
        self.music = self._to_sound(out)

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
        if self.music:
            self.music.set_volume(self.mvol)
            if self.mvol <= 0:
                self.music.stop()
            elif self.music_on and not pygame.mixer.Channel(0).get_busy():
                self.start_music()

    def start_music(self):
        if self.ok and self.music and self.music_on and getattr(self, "mvol", 0.5) > 0:
            try:
                self.music.set_volume(getattr(self, "mvol", 0.5))
                pygame.mixer.Channel(0).play(self.music, loops=-1)
            except Exception:
                pass

    def toggle_music(self):
        if not self.ok or not self.music:
            return
        self.music_on = not self.music_on
        if self.music_on:
            self.start_music()
        else:
            self.music.stop()


# ---------------------------------------------------------------- simpan
def data_dir():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, "SimulatorWNI")
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        d = os.path.dirname(os.path.abspath(sys.argv[0]))
    return d


PROFILES = 3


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
            base.setdefault("name", "Raka")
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


def save_game(state):
    n = state.get("profile")
    if not n:
        return False
    try:
        tmp = slot_path(n) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f)
        os.replace(tmp, slot_path(n))
        return True
    except OSError:
        return False


def load_game(n):
    try:
        with open(slot_path(n), "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and "day" in data:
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


def list_profiles():
    _migrate_old()
    return {n: load_game(n) for n in range(1, PROFILES + 1)}


def new_state(name="Raka", diff=1, profile=None):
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
    {"name": "Santai", "pay": 1.3, "lodge": 0.7, "cpu": -1, "start": 150000,
     "desc": "Upah besar, penginapan murah, preman lebih lemah."},
    {"name": "Normal", "pay": 1.0, "lodge": 1.0, "cpu": 0, "start": 100000,
     "desc": "Seimbang, sesuai cerita."},
    {"name": "Susah", "pay": 0.75, "lodge": 1.4, "cpu": 1, "start": 70000,
     "desc": "Upah kecil, penginapan mahal, preman jago gelut."},
]


def diff_of(st):
    i = st.get("diff", 1) if st else 1
    return DIFFS[i if i in (0, 1, 2) else 1]


# ---------------------------------------------------------------- pengaturan
DEFAULT_SETTINGS = {"music": 6, "sfx": 8, "fullscreen": False, "text_speed": 1, "shake": True,
                    "hints": True, "endings": []}


def load_settings():
    s = dict(DEFAULT_SETTINGS)
    try:
        with open(os.path.join(data_dir(), "pengaturan.json"), "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            for k in s:
                if k in d and type(d[k]) is type(s[k]):
                    s[k] = list(d[k]) if isinstance(d[k], list) else d[k]
    except (OSError, ValueError):
        pass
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
