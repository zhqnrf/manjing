"""Soundtrack Manjing -> assets/musik_<nama>.wav (mono 22050 Hz, 16-bit). Python murni.

  judul  "Merantau"         menu & layar judul: piano + string + lonceng, sendu tapi penuh harap
  kota   "Lampu Kota"       Jakarta/Bandung/Surabaya: city-pop, electric piano, drum
  pulau  "Angin Pantai"     Nusa Indah & Kalimantan: ukulele, marimba, conga
  gelut  "Gang Senggol"     perkelahian: cepat, minor, bass menderu
  kerja  "Banting Tulang"   minigame kerja: marimba lincah + tepuk tangan
  drama  "Hujan di Rumah"   adegan rumah/sedih: piano pelan + hujan
(desa = "Senja di Rejoso", dibuat tools/make_music.py)

Jalankan: python tools/make_soundtrack.py [nama ...]"""
import array
import math
import os
import random
import sys
import wave

SR = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
TAU = 2 * math.pi


def hz(n):
    return 261.63 * 2 ** (n / 12)


class Song:
    def __init__(self, bpm, bars):
        self.beat = 60 / bpm
        self.bar = self.beat * 4
        self.n = int(SR * self.bar * bars)
        self.buf = [0.0] * (self.n + SR * 4)

    def t(self, bar, beat=0.0):
        return bar * self.bar + beat * self.beat

    def add(self, start, samples, gain=1.0):
        i0 = int(start * SR)
        b = self.buf
        L = len(b)
        for k, v in enumerate(samples):
            j = i0 + k
            if j >= L:
                break
            if j >= 0:
                b[j] += v * gain

    def render(self, name, verb=(0.18, 0.15, 0.12), lp=0.55):
        buf = self.buf
        wet = [0.0] * len(buf)
        for dl, fb, g in ((int(SR * 0.113), 0.55, verb[0]), (int(SR * 0.167), 0.5, verb[1]),
                          (int(SR * 0.241), 0.45, verb[2])):
            line = [0.0] * len(buf)
            for i in range(len(buf)):
                prev = line[i - dl] if i >= dl else 0.0
                line[i] = buf[i] + prev * fb
                wet[i] += prev * g
        mix = [buf[i] + wet[i] for i in range(len(buf))]
        n = self.n
        for i in range(n, len(mix)):          # ekor ditumpuk ke awal: loop mulus
            mix[i - n] += mix[i]
        mix = mix[:n]
        y = 0.0
        for i in range(n):
            y += (mix[i] - y) * lp
            mix[i] = y
        peak = max(abs(v) for v in mix) or 1.0
        k = 0.95 / peak
        data = array.array("h", (int(math.tanh(v * k * 1.2) / math.tanh(1.2) * 0.88 * 32767) for v in mix))
        path = os.path.join(OUT, f"musik_{name}.wav")
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(data.tobytes())
        print("ok", name, round(n / SR, 1), "detik")


# ------------------------------------------------------------------ instrumen
def env_ar(t, dur, a, r):
    return min(1.0, t / a) * max(0.0, min(1.0, (dur - t) / r))


def piano(f, dur, gain, bright=1.0):
    total = int(SR * min(dur + 0.6, 3.5))
    out = []
    for k in range(total):
        t = k / SR
        d = math.exp(-t * (2.2 + f / 900))
        v = (math.sin(TAU * f * t) + 0.45 * bright * math.sin(TAU * 2 * f * t) * math.exp(-t * 2)
             + 0.18 * bright * math.sin(TAU * 3 * f * t) * math.exp(-t * 4))
        rel = 1.0 if t < dur else max(0.0, 1 - (t - dur) / 0.25)
        out.append(v * d * min(1.0, t / 0.004) * rel * gain)
    return out


def epiano(f, dur, gain):
    total = int(SR * (dur + 0.4))
    out = []
    for k in range(total):
        t = k / SR
        mod = 1.3 * math.exp(-t * 3) * math.sin(TAU * f * t)
        v = math.sin(TAU * f * t + mod) * math.exp(-t * 1.6)
        v *= 1 + 0.12 * math.sin(TAU * 4.5 * t)
        rel = 1.0 if t < dur else max(0.0, 1 - (t - dur) / 0.3)
        out.append(v * min(1.0, t / 0.003) * rel * gain)
    return out


def marimba(f, gain):
    total = int(SR * 0.7)
    return [(math.sin(TAU * f * k / SR) * math.exp(-k / SR * 8)
             + 0.35 * math.sin(TAU * 4 * f * k / SR) * math.exp(-k / SR * 22)) * min(1.0, k / 40) * gain
            for k in range(total)]


def bell(f, dur, gain):
    total = int(SR * dur)
    out = []
    for k in range(total):
        t = k / SR
        mod = math.sin(TAU * f * 3.5 * t) * 1.5 * math.exp(-t * 4)
        v = math.sin(TAU * f * t + mod) * math.exp(-t * 2.0) + 0.25 * math.sin(TAU * 2 * f * t) * math.exp(-t * 3.5)
        out.append(v * min(1.0, t / 0.004) * gain)
    return out


def lead(f, dur, gain, vib=0.008, soft=True):
    total = int(SR * (dur + 0.08))
    out = []
    ph = 0.0
    for k in range(total):
        t = k / SR
        ph += f * (1 + vib * math.sin(TAU * 5.5 * t) * min(1, t / 0.25)) / SR
        v = math.sin(TAU * ph) + 0.3 * math.sin(TAU * 3 * ph) + (0.0 if soft else 0.18 * math.sin(TAU * 5 * ph))
        out.append(v * env_ar(t, dur + 0.08, 0.02, 0.1) * gain)
    return out


def bass(f, dur, gain, grit=0.3):
    total = int(SR * dur)
    out = []
    for k in range(total):
        t = k / SR
        v = math.sin(TAU * f * t) + grit * math.sin(TAU * 2 * f * t) + grit * 0.5 * math.sin(TAU * 3 * f * t)
        out.append(v * env_ar(t, dur, 0.008, 0.05) * gain)
    return out


def pluck(f, dur, gain, bright=0.6):
    n = max(2, int(SR / f))
    line = [random.uniform(-1, 1) for _ in range(n)]
    out = []
    idx = 0
    damp = 0.996 - (1 - bright) * 0.006
    for _ in range(int(SR * dur)):
        a = line[idx]
        line[idx] = (a + line[(idx + 1) % n]) * 0.5 * damp
        idx = (idx + 1) % n
        out.append(a * gain)
    return out


def pad(notes, dur, gain, attack=0.6):
    total = int(SR * dur)
    out = [0.0] * total
    for nt in notes:
        for det in (-0.004, 0.004):
            f = hz(nt) * (1 + det)
            ph = random.random()
            inc = f / SR
            for k in range(total):
                ph += inc
                out[k] += 4 * abs(ph % 1 - 0.5) - 1
    m = gain / (len(notes) * 2)
    for k in range(total):
        out[k] *= env_ar(k / SR, dur, attack, 0.5) * m
    return out


def kick(gain):
    out, ph = [], 0.0
    for k in range(int(SR * 0.3)):
        t = k / SR
        ph += (48 + 110 * math.exp(-t * 35)) / SR
        out.append(math.sin(TAU * ph) * math.exp(-t * 9) * gain)
    return out


def noise_hit(dur, decay, gain, hp=True, tone=0.0, tf=200):
    out, prev = [], 0.0
    for k in range(int(SR * dur)):
        t = k / SR
        n = random.uniform(-1, 1)
        v = (n - prev) if hp else n
        prev = n
        if tone:
            v += tone * math.sin(TAU * tf * t) * math.exp(-t * 30)
        out.append(v * math.exp(-t * decay) * gain)
    return out


def snare(gain):
    return noise_hit(0.22, 18, gain, hp=False, tone=0.8, tf=190)


def hat(gain, open_=False):
    return noise_hit(0.2 if open_ else 0.05, 12 if open_ else 70, gain)


def clap(gain):
    out = [0.0] * int(SR * 0.2)
    for off in (0, 0.011, 0.022):
        h = noise_hit(0.17, 25, gain * 0.7, hp=False)
        o = int(off * SR)
        for k, v in enumerate(h):
            if o + k < len(out):
                out[o + k] += v
    return out


def conga(gain, high=False):
    out, ph = [], 0.0
    for k in range(int(SR * 0.25)):
        t = k / SR
        ph += ((330 if high else 220) * (1 + 0.5 * math.exp(-t * 40))) / SR
        out.append(math.sin(TAU * ph) * math.exp(-t * 16) * gain)
    return out


def rain(dur, gain):
    out, y = [], 0.0
    for k in range(int(SR * dur)):
        y += (random.uniform(-1, 1) - y) * 0.35
        drop = 1.0 if random.random() < 0.0009 else 0.0
        out.append((y * 0.6 + drop * random.uniform(0.5, 1)) * gain)
    return out


CH = {"C": [0, 4, 7], "Am": [-3, 0, 4], "F": [-7, -3, 0], "G": [-5, -1, 2], "Em": [-8, -5, -1],
      "Dm": [-10, -7, -3], "E": [-8, -4, -1], "Bb": [-2, 2, 5], "A": [-3, 1, 4], "Gm": [-5, -2, 2],
      "D": [-10, -6, -3], "B": [-1, 3, 6], "Fmaj7": [-7, -3, 0, 4], "Em7": [-8, -5, -1, 2],
      "Dm7": [-10, -7, -3, 0], "Cmaj7": [-12, -8, -5, -1], "Am7": [-3, 0, 4, 7], "G7": [-5, -1, 2, 5]}
ROOT = {"C": 0, "Am": -3, "F": -7, "G": -5, "Em": -8, "Dm": -10, "E": -8, "Bb": -2, "A": -3, "Gm": -5, "D": -10,
        "B": -1, "Fmaj7": -7, "Em7": -8, "Dm7": -10, "Cmaj7": 0, "Am7": -3, "G7": -5}


def mel(s, notes, start_bar, fn):
    for bar, beat, ln, nt in notes:
        fn(s.t(start_bar + bar, beat), ln * s.beat, nt)


# ------------------------------------------------------------------ lagu-lagu
def judul():
    random.seed(11)
    s = Song(76, 16)
    prog = ["Am", "F", "C", "G", "Am", "F", "G", "E", "F", "G", "Em", "Am", "F", "G", "Am", "Am"]
    for b, ch in enumerate(prog):
        nt = CH[ch]
        r = ROOT[ch] - 12
        s.add(s.t(b), pad([n - 12 for n in nt], s.bar + 0.4, 0.16 if b >= 8 else 0.11))
        s.add(s.t(b), piano(hz(r - 12), s.bar * 0.9, 0.30, 0.6))
        arp = [r, nt[0], nt[1], nt[2], nt[1] + 12 if nt[1] + 12 < 14 else nt[1], nt[2], nt[1], nt[0]]
        for k, n in enumerate(arp):
            s.add(s.t(b, k * 0.5), piano(hz(n), s.beat * 0.6, 0.16 if k % 2 else 0.20))
    A = [(0, 0, 1.5, 9), (0, 1.5, .5, 7), (0, 2, 2, 4), (1, 0, 1, 5), (1, 1, 1, 4), (1, 2, 2, 0),
         (2, 0, 1.5, 4), (2, 1.5, .5, 2), (2, 2, 2, 0), (3, 0, 3, 2), (3, 3, 1, -1),
         (4, 0, 1.5, 9), (4, 1.5, .5, 7), (4, 2, 2, 4), (5, 0, 1, 5), (5, 1, 1, 9), (5, 2, 2, 12),
         (6, 0, 2, 11), (6, 2, 2, 7), (7, 0, 4, 8)]
    B = [(0, 0, 1, 12), (0, 1, 1, 9), (0, 2, 2, 12), (1, 0, 1, 14), (1, 1, 1, 11), (1, 2, 2, 14),
         (2, 0, 1, 16), (2, 1, 1, 14), (2, 2, 2, 11), (3, 0, 3, 12), (3, 3, 1, 9),
         (4, 0, 1, 12), (4, 1, 1, 9), (4, 2, 2, 5), (5, 0, 1, 7), (5, 1, 1, 11), (5, 2, 2, 14),
         (6, 0, 4, 12), (7, 0, 4, 9)]
    mel(s, A, 0, lambda t, d, n: s.add(t, bell(hz(n), d + 1.4, 0.16)))
    mel(s, B, 8, lambda t, d, n: s.add(t, piano(hz(n), d, 0.22)))
    mel(s, B, 8, lambda t, d, n: s.add(t, bell(hz(n + 12) / 2, d + 1.0, 0.07)))
    s.render("judul", verb=(0.26, 0.22, 0.18), lp=0.5)


def kota():
    random.seed(12)
    s = Song(104, 24)
    prog = ["Fmaj7", "Em7", "Dm7", "Cmaj7"] * 6
    for b, ch in enumerate(prog):
        nt = CH[ch]
        r = ROOT[ch] - 24
        # electric piano: off-beat
        for beat in (0.5, 1.5, 2.5, 3.0):
            for n in nt:
                s.add(s.t(b, beat), epiano(hz(n), s.beat * 0.45, 0.07))
        # bas sinkop
        for beat, ln, d in ((0, 0.75, 0), (0.75, 0.5, 12), (1.5, 0.5, 0), (2.5, 0.5, 7), (3, 1, 0)):
            s.add(s.t(b, beat), bass(hz(r + d), s.beat * ln, 0.34, 0.35))
        if b >= 2:
            s.add(s.t(b, 0), kick(0.55))
            s.add(s.t(b, 1.5), kick(0.4))
            s.add(s.t(b, 2.5), kick(0.45))
            s.add(s.t(b, 1), snare(0.3))
            s.add(s.t(b, 3), snare(0.3))
        for k in range(8):
            s.add(s.t(b, k * 0.5 + (0.04 if k % 2 else 0)), hat(0.12 if k % 2 else 0.08, open_=(k == 7 and b % 4 == 3)))
    A = [(0, 0, .5, 12), (0, .5, .5, 14), (0, 1, 1, 16), (0, 2.5, 1.5, 14),
         (1, 0, .5, 12), (1, .5, .5, 11), (1, 1, 2, 7), (1, 3, 1, 9),
         (2, 0, .5, 9), (2, .5, .5, 11), (2, 1, 1, 12), (2, 2.5, 1.5, 9),
         (3, 0, 3, 7), (3, 3, .5, 4), (3, 3.5, .5, 7)]
    B = [(0, 0, 1, 16), (0, 1, .5, 17), (0, 1.5, 1.5, 16), (0, 3, 1, 14),
         (1, 0, 1, 14), (1, 1, .5, 16), (1, 1.5, 1.5, 14), (1, 3, 1, 12),
         (2, 0, .5, 12), (2, .5, .5, 14), (2, 1, 1, 17), (2, 2, 2, 16),
         (3, 0, 4, 12)]
    for st in (4, 8):
        mel(s, A, st, lambda t, d, n: s.add(t, lead(hz(n), d, 0.11)))
    for st in (12, 16):
        mel(s, B, st, lambda t, d, n: s.add(t, lead(hz(n), d, 0.11)))
        mel(s, B, st, lambda t, d, n: s.add(t, bell(hz(n), d + 0.6, 0.06)))
    mel(s, A, 20, lambda t, d, n: s.add(t, epiano(hz(n), d, 0.14)))
    s.render("kota", verb=(0.15, 0.12, 0.1), lp=0.6)


def pulau():
    random.seed(13)
    s = Song(96, 20)
    prog = ["C", "G", "Am", "F"] * 4 + ["F", "G", "C", "C"]
    strum = [(0, 1), (1, 1), (1.5, -1), (2.5, -1), (3, 1), (3.5, -1)]     # D D U U D U
    for b, ch in enumerate(prog):
        nt = CH[ch]
        uke = [nt[2] - 12 + 12, nt[0] + 12 - 12, nt[1], nt[2]]
        for beat, d in strum:
            order = uke if d > 0 else uke[::-1]
            for i, n in enumerate(order):
                s.add(s.t(b, beat) + i * 0.012, pluck(hz(n + 12), 0.6, 0.10 if d > 0 else 0.07, 0.75))
        r = ROOT[ch] - 24
        s.add(s.t(b, 0), bass(hz(r), s.beat * 1.4, 0.32, 0.2))
        s.add(s.t(b, 2), bass(hz(r + 7), s.beat * 0.9, 0.26, 0.2))
        s.add(s.t(b, 3), bass(hz(r + 12), s.beat * 0.9, 0.22, 0.2))
        if b >= 1:
            for beat, hi, g in ((0, False, .32), (1.5, True, .22), (2, False, .26), (3, True, .2), (3.5, True, .16)):
                s.add(s.t(b, beat), conga(g, hi))
            for k in range(8):
                s.add(s.t(b, k * 0.5 + 0.25), noise_hit(0.06, 60, 0.05 if k % 2 else 0.035))
    A = [(0, 0, .5, 16), (0, .5, .5, 14), (0, 1, 1, 12), (0, 2, 1, 14), (0, 3, 1, 16),
         (1, 0, 1.5, 19), (1, 1.5, .5, 16), (1, 2, 2, 14),
         (2, 0, .5, 12), (2, .5, .5, 14), (2, 1, 1, 16), (2, 2, 1, 12), (2, 3, 1, 9),
         (3, 0, 3, 12), (3, 3, .5, 9), (3, 3.5, .5, 12)]
    for st in (4, 8, 12):
        mel(s, A, st, lambda t, d, n: s.add(t, marimba(hz(n), 0.24)))
        if st == 12:
            mel(s, A, st, lambda t, d, n: s.add(t, marimba(hz(n - 5), 0.12)))
    s.render("pulau", verb=(0.16, 0.13, 0.1), lp=0.62)


def gelut():
    random.seed(14)
    s = Song(150, 24)
    prog = ["Em", "C", "D", "B"] * 4 + ["Em", "C", "Am", "B"] * 2
    for b, ch in enumerate(prog):
        nt = CH[ch]
        r = ROOT[ch] - 24
        for k in range(8):
            s.add(s.t(b, k * 0.5), bass(hz(r + (12 if k in (3, 7) else 0)), s.beat * 0.42, 0.32, 0.6))
        for beat in (0, 1.5, 3):
            for n in nt:
                s.add(s.t(b, beat), lead(hz(n), s.beat * 0.35, 0.05, 0, soft=False))
        s.add(s.t(b, 0), kick(0.6))
        s.add(s.t(b, 1), snare(0.34))
        s.add(s.t(b, 2), kick(0.5))
        s.add(s.t(b, 2.5), kick(0.4))
        s.add(s.t(b, 3), snare(0.34))
        if b % 4 == 3:
            s.add(s.t(b, 3.5), snare(0.24))
            s.add(s.t(b, 3.75), snare(0.2))
        for k in range(8):
            s.add(s.t(b, k * 0.5), hat(0.1 if k % 2 else 0.07))
    R = [(0, 0, .5, 4), (0, .5, .5, 7), (0, 1, .5, 11), (0, 1.5, 1, 12), (0, 2.5, .5, 11), (0, 3, 1, 7),
         (1, 0, .5, 4), (1, .5, .5, 7), (1, 1, .5, 9), (1, 1.5, 1, 11), (1, 2.5, .5, 9), (1, 3, 1, 7),
         (2, 0, .5, 9), (2, .5, .5, 11), (2, 1, .5, 14), (2, 1.5, 1, 14), (2, 2.5, .5, 12), (2, 3, 1, 11),
         (3, 0, 1, 11), (3, 1, 1, 15), (3, 2, 2, 18)]
    for st in (4, 8, 16, 20):
        mel(s, R, st, lambda t, d, n: s.add(t, lead(hz(n), d, 0.10, 0.004, soft=False)))
    s.render("gelut", verb=(0.1, 0.08, 0.06), lp=0.7)


def kerja():
    random.seed(15)
    s = Song(124, 16)
    prog = ["C", "F", "G", "C", "Am", "Dm", "G", "C"] * 2
    for b, ch in enumerate(prog):
        nt = CH[ch]
        r = ROOT[ch] - 24
        for beat in (0, 1, 2, 3):
            s.add(s.t(b, beat), bass(hz(r + (7 if beat % 2 else 0)), s.beat * 0.4, 0.3, 0.3))
        for beat in (0.5, 1.5, 2.5, 3.5):
            for n in nt:
                s.add(s.t(b, beat), marimba(hz(n), 0.06))
        s.add(s.t(b, 0), kick(0.5))
        s.add(s.t(b, 2), kick(0.45))
        s.add(s.t(b, 1), clap(0.28))
        s.add(s.t(b, 3), clap(0.28))
        for k in range(8):
            s.add(s.t(b, k * 0.5 + 0.25), noise_hit(0.05, 70, 0.05))
    M = [(0, 0, .5, 12), (0, .5, .5, 16), (0, 1, .5, 19), (0, 1.5, .5, 16), (0, 2, 1, 12), (0, 3, .5, 14),
         (0, 3.5, .5, 16),
         (1, 0, .5, 17), (1, .5, .5, 16), (1, 1, .5, 14), (1, 1.5, .5, 12), (1, 2, 1, 9), (1, 3, 1, 12),
         (2, 0, .5, 14), (2, .5, .5, 11), (2, 1, .5, 7), (2, 1.5, .5, 11), (2, 2, 1, 14), (2, 3, 1, 17),
         (3, 0, 1, 16), (3, 1, 1, 12), (3, 2, 2, 12)]
    for st in (0, 4, 8, 12):
        mel(s, M, st, lambda t, d, n: s.add(t, marimba(hz(n), 0.26)))
        if st >= 8:
            mel(s, M, st, lambda t, d, n: s.add(t, lead(hz(n), d * 0.8, 0.05)))
    s.render("kerja", verb=(0.12, 0.1, 0.08), lp=0.65)


def drama():
    random.seed(16)
    s = Song(64, 12)
    prog = ["Dm", "Bb", "F", "A", "Dm", "Gm", "A", "Dm", "Bb", "C", "A", "Dm"]
    for b, ch in enumerate(prog):
        nt = CH[ch]
        r = ROOT[ch] - 12
        s.add(s.t(b), pad([n - 12 for n in nt], s.bar + 0.5, 0.12, 1.0))
        s.add(s.t(b), piano(hz(r - 12), s.bar, 0.26, 0.5))
        for k, n in enumerate([nt[0], nt[1], nt[2], nt[1]]):
            s.add(s.t(b, k), piano(hz(n), s.beat * 0.9, 0.12, 0.6))
    M = [(0, 0, 2, 14), (0, 2, 1, 12), (0, 3, 1, 10), (1, 0, 3, 9), (2, 0, 1, 9), (2, 1, 1, 10),
         (2, 2, 2, 12), (3, 0, 4, 13), (4, 0, 2, 14), (4, 2, 2, 17), (5, 0, 3, 14), (5, 3, 1, 12),
         (6, 0, 2, 13), (6, 2, 2, 9), (7, 0, 4, 14), (8, 1, 1, 10), (8, 2, 2, 14), (9, 0, 2, 12),
         (9, 2, 2, 16), (10, 0, 4, 13), (11, 0, 4, 14)]
    mel(s, M, 0, lambda t, d, n: s.add(t, piano(hz(n), d, 0.22, 0.8)))
    s.add(0, rain(s.n / SR, 0.05))
    s.render("drama", verb=(0.28, 0.24, 0.2), lp=0.45)


def bahagia():
    """'Pulang ke Rumah' - ending bagus: hangat, mayor, piano arpeggio + lonceng, tepuk pelan di bagian akhir."""
    random.seed(21)
    s = Song(84, 16)
    prog = ["C", "G", "Am", "F", "C", "G", "F", "G", "Am", "Em", "F", "C", "F", "G", "C", "C"]
    for b, ch in enumerate(prog):
        nt = CH[ch]
        r = ROOT[ch] - 12
        s.add(s.t(b), pad([n - 12 for n in nt], s.bar + 0.5, 0.10 if b < 8 else 0.14, 0.8))
        s.add(s.t(b), piano(hz(r - 12), s.bar * 0.9, 0.26, 0.6))
        for k, n in enumerate([nt[0], nt[1], nt[2], nt[1] + 12, nt[2], nt[1], nt[0] + 12, nt[2]]):
            s.add(s.t(b, k * 0.5), piano(hz(n), s.beat * 0.55, 0.13 if k % 2 else 0.17, 0.8))
        if b >= 8:
            s.add(s.t(b, 1), clap(0.10))
            s.add(s.t(b, 3), clap(0.10))
            for k in range(8):
                s.add(s.t(b, k * 0.5), hat(0.05))
    A = [(0, 0, 1, 7), (0, 1, 1, 9), (0, 2, 2, 12), (1, 0, 1, 11), (1, 1, 1, 9), (1, 2, 2, 7),
         (2, 0, 1.5, 9), (2, 1.5, .5, 7), (2, 2, 2, 4), (3, 0, 2, 5), (3, 2, 2, 9),
         (4, 0, 1, 7), (4, 1, 1, 9), (4, 2, 2, 12), (5, 0, 1, 14), (5, 1, 1, 12), (5, 2, 2, 11),
         (6, 0, 2, 9), (6, 2, 2, 12), (7, 0, 4, 11)]
    B = [(0, 0, 2, 12), (0, 2, 2, 11), (1, 0, 2, 7), (1, 2, 2, 11), (2, 0, 1, 12), (2, 1, 1, 14),
         (2, 2, 2, 16), (3, 0, 4, 12), (4, 0, 1, 9), (4, 1, 1, 12), (4, 2, 2, 17), (5, 0, 1, 16),
         (5, 1, 1, 14), (5, 2, 2, 11), (6, 0, 4, 12), (7, 0, 4, 12)]
    mel(s, A, 0, lambda t, d, n: s.add(t, bell(hz(n), d + 1.2, 0.15)))
    mel(s, B, 8, lambda t, d, n: s.add(t, piano(hz(n), d, 0.22)))
    mel(s, B, 8, lambda t, d, n: s.add(t, bell(hz(n + 12) / 2, d + 0.8, 0.06)))
    s.render("bahagia", verb=(0.24, 0.2, 0.16), lp=0.52)


def duka():
    """'Sesal' - ending buruk: minor, pelan, piano + suara gesek, gerimis tipis."""
    random.seed(22)
    s = Song(58, 12)
    prog = ["Am", "F", "C", "E", "Am", "Dm", "E", "Am", "F", "G", "E", "Am"]
    for b, ch in enumerate(prog):
        nt = CH[ch]
        r = ROOT[ch] - 12
        s.add(s.t(b), pad([n - 12 for n in nt], s.bar + 0.8, 0.14, 1.4))
        s.add(s.t(b), piano(hz(r - 12), s.bar, 0.24, 0.45))
        for k, n in enumerate([nt[0], nt[2], nt[1], nt[2]]):
            s.add(s.t(b, k), piano(hz(n), s.beat * 1.1, 0.10, 0.5))
    M = [(0, 0, 3, 12), (0, 3, 1, 11), (1, 0, 2, 9), (1, 2, 2, 8), (2, 0, 3, 7), (2, 3, 1, 4),
         (3, 0, 4, 8), (4, 0, 2, 12), (4, 2, 2, 16), (5, 0, 3, 14), (5, 3, 1, 12), (6, 0, 2, 11),
         (6, 2, 2, 8), (7, 0, 4, 9), (8, 0, 2, 9), (8, 2, 2, 12), (9, 0, 3, 14), (9, 3, 1, 12),
         (10, 0, 4, 11), (11, 0, 4, 9)]
    mel(s, M, 0, lambda t, d, n: s.add(t, lead(hz(n), d, 0.16, 0.012)))
    mel(s, M, 0, lambda t, d, n: s.add(t, piano(hz(n), d, 0.12, 0.6)))
    s.add(0, rain(s.n / SR, 0.03))
    s.render("duka", verb=(0.3, 0.26, 0.22), lp=0.42)


SONGS = {"judul": judul, "kota": kota, "pulau": pulau, "gelut": gelut, "kerja": kerja, "drama": drama,
         "bahagia": bahagia, "duka": duka}

if __name__ == "__main__":
    for name in (sys.argv[1:] or SONGS):
        SONGS[name]()
