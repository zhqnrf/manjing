"""Bikin musik latar 'Senja di Rejoso' -> assets/musik_desa.wav (mono 22050 Hz, 16-bit).

Akustik santai 84 BPM: gitar petik (Karplus-Strong), bas lembut, pad hangat, melodi lonceng & suling,
kendang tipis + shaker. 32 birama (~91 detik), diulang di game. Python murni (tanpa numpy).
Jalankan: python tools/make_music.py"""
import array
import math
import os
import random
import wave

SR = 22050
BPM = 84
BEAT = 60 / BPM
BAR = BEAT * 4
random.seed(3)

# nada: 0 = C4 (261.63 Hz)
def hz(n):
    return 261.63 * 2 ** (n / 12)


CH = {  # akor: nada-nada (relatif C4)
    "C": [0, 4, 7], "Am": [-3, 0, 4], "F": [-7, -3, 0], "G": [-5, -1, 2], "Em": [-8, -5, -1],
    "Dm": [-10, -7, -3], "E": [-8, -4, -1],
}
ROOT = {"C": -12, "Am": -15, "F": -19, "G": -17, "Em": -20, "Dm": -22, "E": -20}

SEC_A = ["C", "Am", "F", "G", "C", "Am", "F", "G"]
SEC_B = ["Am", "F", "C", "G", "Am", "F", "Dm", "E"]
SEC_C = ["F", "G", "Em", "Am", "F", "G", "C", "C"]
SONG = SEC_A + SEC_B + SEC_C + SEC_A
N = int(SR * BAR * len(SONG))
buf = [0.0] * (N + SR * 3)

# melodi: (birama, ketukan mulai, panjang ketukan, nada) ; None = istirahat
MEL_A = [  # tema utama (dipakai di bagian A kedua, lonceng)
    (0, 0, 1.5, 7), (0, 1.5, 0.5, 9), (0, 2, 2, 12),
    (1, 0, 1, 9), (1, 1, 1, 7), (1, 2, 2, 4),
    (2, 0, 1.5, 5), (2, 1.5, 0.5, 4), (2, 2, 1, 2), (2, 3, 1, 0),
    (3, 0, 3, 2), (3, 3, 1, 7),
    (4, 0, 1.5, 7), (4, 1.5, 0.5, 9), (4, 2, 2, 12),
    (5, 0, 1, 14), (5, 1, 1, 12), (5, 2, 2, 9),
    (6, 0, 1, 9), (6, 1, 1, 7), (6, 2, 1, 5), (6, 3, 1, 4),
    (7, 0, 2, 2), (7, 2, 2, -1),
]
MEL_B = [  # bagian sendu (suling)
    (0, 0, 2, 4), (0, 2, 1, 7), (0, 3, 1, 9),
    (1, 0, 3, 9), (1, 3, 1, 7),
    (2, 0, 1.5, 7), (2, 1.5, 0.5, 4), (2, 2, 2, 0),
    (3, 0, 4, 2),
    (4, 0, 2, 4), (4, 2, 1, 7), (4, 3, 1, 9),
    (5, 0, 2, 12), (5, 2, 2, 9),
    (6, 0, 2, 5), (6, 2, 1, 2), (6, 3, 1, 5),
    (7, 0, 4, 4),
]
MEL_C = [  # jembatan, naik penuh harap (lonceng)
    (0, 0, 1, 9), (0, 1, 1, 12), (0, 2, 2, 12),
    (1, 0, 1, 11), (1, 1, 1, 14), (1, 2, 2, 14),
    (2, 0, 1, 12), (2, 1, 1, 11), (2, 2, 2, 7),
    (3, 0, 3, 9), (3, 3, 1, 12),
    (4, 0, 1, 9), (4, 1, 1, 12), (4, 2, 2, 17),
    (5, 0, 1, 16), (5, 1, 1, 14), (5, 2, 2, 14),
    (6, 0, 2, 12), (6, 2, 2, 16),
    (7, 0, 4, 12),
]


def add(start, samples, gain=1.0):
    i0 = int(start * SR)
    for k, v in enumerate(samples):
        j = i0 + k
        if 0 <= j < len(buf):
            buf[j] += v * gain


def pluck(f, dur, gain, bright=0.5):
    """Gitar petik: Karplus-Strong."""
    n = max(2, int(SR / f))
    line = [random.uniform(-1, 1) for _ in range(n)]
    out = []
    total = int(SR * dur)
    idx = 0
    damp = 0.996 - (1 - bright) * 0.004
    for k in range(total):
        a = line[idx]
        b = line[(idx + 1) % n]
        nv = (a + b) * 0.5 * damp
        line[idx] = nv
        idx = (idx + 1) % n
        out.append(a * gain)
    return out


def sine_note(f, dur, gain, attack=0.01, release=0.2, vib=0.0, harm=(1.0,), breath=0.0):
    total = int(SR * dur)
    out = []
    ph = 0.0
    for k in range(total):
        t = k / SR
        fv = f * (1 + vib * math.sin(2 * math.pi * 5.2 * t) * min(1, t / 0.3))
        ph += fv / SR
        v = 0.0
        for h, a in enumerate(harm, 1):
            v += a * math.sin(2 * math.pi * ph * h)
        if breath:
            v += random.uniform(-1, 1) * breath
        env = min(1.0, t / attack) * min(1.0, (dur - t) / release)
        out.append(v * env * gain)
    return out


def bell(f, dur, gain):
    """Lonceng/gender: FM lembut, peluruhan eksponensial."""
    total = int(SR * dur)
    out = []
    for k in range(total):
        t = k / SR
        mod = math.sin(2 * math.pi * f * 3.5 * t) * 1.6 * math.exp(-t * 4)
        v = math.sin(2 * math.pi * f * t + mod) * math.exp(-t * 2.2)
        v += 0.25 * math.sin(2 * math.pi * f * 2 * t) * math.exp(-t * 3.5)
        out.append(v * min(1.0, t / 0.004) * gain)
    return out


def kendang(gain, low=True):
    total = int(SR * 0.28)
    out = []
    ph = 0.0
    for k in range(total):
        t = k / SR
        f = (120 if low else 210) * (1 + 1.4 * math.exp(-t * 30))
        ph += f / SR
        out.append(math.sin(2 * math.pi * ph) * math.exp(-t * (14 if low else 22)) * gain)
    return out


_lp = 0.0


def shaker(gain):
    total = int(SR * 0.07)
    out = []
    prev = 0.0
    for k in range(total):
        t = k / SR
        n = random.uniform(-1, 1)
        hp = n - prev          # desis tinggi
        prev = n
        out.append(hp * math.exp(-t * 60) * gain)
    return out


def pad(notes, dur, gain):
    total = int(SR * dur)
    out = [0.0] * total
    for nt in notes:
        for det in (-0.004, 0.004):
            f = hz(nt) * (1 + det)
            ph = random.random()
            for k in range(total):
                ph += f / SR
                tri = 4 * abs(ph % 1 - 0.5) - 1
                out[k] += tri
    for k in range(total):
        t = k / SR
        env = min(1.0, t / 0.6) * min(1.0, (dur - t) / 0.5)
        out[k] *= env * gain / (len(notes) * 2)
    return out


print("render...", len(SONG), "birama")
for b, ch in enumerate(SONG):
    t0 = b * BAR
    sec = b // 8
    notes = CH[ch]
    # pad hangat (oktaf bawah)
    add(t0, pad([n - 12 for n in notes] + [notes[0]], BAR + 0.3, 0.10 if sec != 2 else 0.13))
    # bas: akar di ketukan 1, kwint di ketukan 3
    r = ROOT[ch]
    add(t0, sine_note(hz(r), BEAT * 1.8, 0.30, 0.01, 0.15, harm=(1.0, 0.3)))
    add(t0 + BEAT * 2, sine_note(hz(r + 7), BEAT * 1.6, 0.24, 0.01, 0.15, harm=(1.0, 0.3)))
    if sec == 2 and b % 2 == 1:
        add(t0 + BEAT * 3.5, sine_note(hz(r + 12), BEAT * 0.5, 0.18, 0.01, 0.08, harm=(1.0, 0.3)))
    # gitar petik: arpeggio 8 per birama
    pat = [0, 1, 2, 1, 3, 1, 2, 1]
    tones = [notes[0] - 12, notes[1], notes[2], notes[0] + 12 if notes[0] + 12 <= 12 else notes[0]]
    for k, p in enumerate(pat):
        if sec == 0 and b < 2 and k % 2 == 1:
            continue                           # intro lebih jarang
        g = 0.20 if k % 2 == 0 else 0.14
        add(t0 + k * BEAT / 2 + random.uniform(0, 0.008), pluck(hz(tones[p]), 1.4, g, 0.55))
    # perkusi (mulai birama 2)
    if b >= 2:
        add(t0, kendang(0.42, True))
        add(t0 + BEAT * 1.5, kendang(0.22, False))
        add(t0 + BEAT * 2.5, kendang(0.30, True))
        if b % 4 == 3:
            add(t0 + BEAT * 3.5, kendang(0.22, False))
            add(t0 + BEAT * 3.75, kendang(0.18, False))
        for k in range(8):
            add(t0 + k * BEAT / 2 + BEAT / 4, shaker(0.05 if k % 2 else 0.035))

# melodi
def play_mel(mel, start_bar, inst):
    for bar, beat, ln, nt in mel:
        t = (start_bar + bar) * BAR + beat * BEAT
        d = ln * BEAT
        if inst == "bell":
            add(t, bell(hz(nt + 12) / 2, d + 1.2, 0.20))
        else:   # suling: sinus + sedikit napas & vibrato
            add(t, sine_note(hz(nt + 12) / 2 * 2, d + 0.05, 0.13, 0.06, 0.12, vib=0.006,
                             harm=(1.0, 0.12, 0.05), breath=0.03))


play_mel(MEL_A[:10], 4, "bell")          # A: cuplikan tema di paruh kedua
play_mel(MEL_B, 8, "suling")
play_mel(MEL_C, 16, "bell")
play_mel(MEL_A, 24, "suling")            # A akhir: tema penuh dengan suling
play_mel([(m[0], m[1], m[2], m[3] + 12) for m in MEL_A[18:]], 24, "bell")   # sahutan lonceng

# gaung sederhana (comb feedback) + bungkus ke awal lagu supaya loop mulus
print("reverb...")
wet = [0.0] * len(buf)
for dl, fb, g in ((int(SR * 0.113), 0.55, 0.18), (int(SR * 0.167), 0.5, 0.15), (int(SR * 0.241), 0.45, 0.12)):
    line = [0.0] * len(buf)
    for i in range(len(buf)):
        prev = line[i - dl] if i >= dl else 0.0
        line[i] = buf[i] + prev * fb
        wet[i] += prev * g
mix = [buf[i] + wet[i] for i in range(len(buf))]
for i in range(N, len(mix)):                 # ekor gaung di akhir ditumpuk ke awal
    mix[i - N] += mix[i]
mix = mix[:N]
# filter low-pass halus & normalisasi + soft clip
y = 0.0
for i in range(N):
    y += (mix[i] - y) * 0.55
    mix[i] = y
peak = max(abs(v) for v in mix) or 1.0
k = 0.92 / peak
out = array.array("h", (int(math.tanh(v * k * 1.1) / math.tanh(1.1) * 0.9 * 32767) for v in mix))
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "musik_desa.wav")
with wave.open(path, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(out.tobytes())
print("ok", path, round(N / SR, 1), "detik")
