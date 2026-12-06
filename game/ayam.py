"""Adu ayam di kalangan belakang Pasar Desa Rejoso.

Beli ayam jago di pasar desa, beri pakan tiap hari supaya kuat, lalu tanding persahabatan (tanpa taruhan,
hadiah dari kas panitia) melawan tiga jagoan kampung. Setelah itu baru boleh menantang Kang Asep, sang Raja
Kalangan, dan ayam andalannya Raja Brewok. Ayam peliharaan ikut berjalan di belakang pemain."""
import math
import random

import pygame

from engine import (W, H, S, SW, SH, WHITE, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, CONFIRM, BACK, LEFT, RIGHT,
                    rupiah, text, panel)
from scenes import Scene

JENIS = [
    {"id": "kampung", "nama": "Ayam Kampung", "harga": 150000, "kuat": 8, "warna": (176, 92, 48),
     "ekor": (40, 60, 44), "ket": "Murah, kuat sedang. Butuh banyak latihan."},
    {"id": "bangkok", "nama": "Ayam Bangkok", "harga": 450000, "kuat": 14, "warna": (52, 48, 56),
     "ekor": (30, 90, 70), "ket": "Mahal, badan tegap, pukulan berat."},
]
PAKAN = 15000                 # jagung sekali sehari: kekuatan +1
KUAT_MAX = 30
ENERGI_TANDING = 15
LAWAN = [
    {"pemilik": "Pak Darmo", "ayam": "Si Blirik", "kuat": 9, "hadiah": 50000, "warna": (200, 196, 186),
     "ekor": (70, 70, 70)},
    {"pemilik": "Cak Mat", "ayam": "Jalak Kuning", "kuat": 14, "hadiah": 100000, "warna": (232, 196, 90),
     "ekor": (120, 80, 30)},
    {"pemilik": "Bang Jali", "ayam": "Wido Hitam", "kuat": 19, "hadiah": 200000, "warna": (40, 36, 40),
     "ekor": (20, 20, 24)},
    {"pemilik": "Kang Asep", "ayam": "Raja Brewok", "kuat": 24, "hadiah": 500000, "warna": (170, 46, 36),
     "ekor": (24, 70, 60), "raja": True},
]


# ================================================================== gambar ayam jago
def _campur(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def _lengkung(p0, p1, p2, n=8):
    """Titik-titik kurva Bezier kuadrat (untuk bulu ekor sabit)."""
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def gambar_ayam(surf, x, y, s, warna, ekor, d=1, pose="diam", t=0, kalah=False):
    """Ayam jago menghadap d (1 kanan, -1 kiri). (x, y) = titik kaki, s = skala (1 satuan = s piksel)."""
    warna, ekor = tuple(warna), tuple(ekor)
    garis = _campur(warna, (20, 14, 16), 0.75)
    gelap = _campur(warna, (0, 0, 0), 0.35)
    leher = _campur(warna, (250, 190, 70), 0.55)              # bulu leher keemasan
    kilau = _campur(ekor, (90, 230, 200), 0.45)
    tebal = max(1, int(s * 0.55))
    bob = math.sin(t / 8) * 0.35 if pose == "diam" else 0
    naik = 5 if pose == "lompat" else 0
    if kalah:
        naik -= 1

    def P(ux, uy):                                           # satuan ayam -> piksel layar
        return (x + ux * d * s, y + (uy - naik + bob) * s)

    def poli(pts, isi, tepi=True):
        q = [P(*p) for p in pts]
        pygame.draw.polygon(surf, isi, q)
        if tepi:
            pygame.draw.polygon(surf, garis, q, tebal)

    # kaki bersisik + taji
    kaki = (236, 184, 64)
    if pose == "lompat":
        for a, b in (((-1, -6), (4, -2)), ((1, -6), (6, -3))):
            pygame.draw.line(surf, garis, P(*a), P(*b), max(2, int(s * 1.3)))
            pygame.draw.line(surf, kaki, P(*a), P(*b), max(1, int(s * 0.8)))
            pygame.draw.line(surf, (250, 240, 220), P(b[0] - 1.5, b[1]), P(b[0] - 2.5, b[1] + 1.4), max(1, int(s * 0.5)))
    else:
        for kx in (-1.6, 1.4):
            pygame.draw.line(surf, garis, P(kx, -7), P(kx, 0), max(2, int(s * 1.3)))
            pygame.draw.line(surf, kaki, P(kx, -7), P(kx, 0), max(1, int(s * 0.8)))
            pygame.draw.line(surf, kaki, P(kx, 0), P(kx + 2.4, 0), max(1, int(s * 0.7)))
            pygame.draw.line(surf, kaki, P(kx, 0), P(kx - 1.2, 0.3), max(1, int(s * 0.6)))
            pygame.draw.line(surf, (250, 240, 220), P(kx - 0.2, -2.2), P(kx - 1.4, -1.6), max(1, int(s * 0.5)))   # taji
    # ekor sabit: beberapa bulu panjang melengkung
    goyang = math.sin(t / 11) * 0.6
    for k, (c, panjang) in enumerate(((ekor, 1.0), (kilau, 0.92), (ekor, 0.8), (_campur(ekor, (0, 0, 0), 0.3), 0.7))):
        pangkal = (-4.8, -11.5 + k * 0.9)
        atas = (-6.5 - k * 1.6, -30 * panjang + goyang + k * 0.5)       # melengkung tinggi lalu menjuntai
        ujung = (-14.5 + k * 1.2, -4.5 + k * 1.4)
        luar = _lengkung(pangkal, atas, ujung, 10)
        dalam = _lengkung((pangkal[0] + 0.6, pangkal[1] + 1.8), (atas[0] + 1.2, atas[1] + 4.5), (ujung[0] + 1.4, ujung[1] - 1.6), 10)
        poli(luar + dalam[::-1], c)
    # badan (telur miring) + dada
    badan = [(-6.5, -9), (-5.5, -12.5), (-2, -14), (3, -13.5), (6, -11.5), (6.5, -8.5), (4, -6), (-1, -5.5), (-5, -6.5)]
    poli(badan, warna)
    poli([(2, -12.5), (6, -11.5), (6.5, -8.5), (4, -6), (2, -7)], gelap, False)
    # sayap
    if pose == "kepak":
        for arah in (1, -1):
            ujung_x = 9 * arah - 2
            poli([(-1, -12), (ujung_x, -21), (ujung_x + 2 * arah, -15), (2, -9)], gelap)
            for j in range(3):
                pygame.draw.line(surf, warna, P(0, -11 + j), P(ujung_x * (0.6 + j * 0.12), -19 + j * 2), max(1, int(s * 0.5)))
    else:
        sayap = [(3.5, -11.5), (1.5, -12.6), (-2, -12.4), (-5, -11), (-6.6, -8.6), (-4.6, -7.4), (-3.4, -8.2),
                 (-2, -7.2), (-0.6, -8), (0.8, -7.4), (2.4, -8.6)]           # tepi bawah bergerigi (lapisan bulu)
        poli(sayap, gelap)
        for j in range(3):                                                   # garis bulu terbang
            pygame.draw.line(surf, _campur(gelap, warna, 0.6), P(2 - j * 0.4, -11.2 + j * 0.9),
                             P(-5.2 + j * 1.2, -9 + j * 0.6), max(1, int(s * 0.4)))
    # leher & bulu leher keemasan (hackle)
    maju = 3 if pose == "patuk" else 0
    turun = 3 if pose == "patuk" else (2 if kalah else 0)
    hx, hy = 6.6 + maju, -19.5 + turun
    poli([(2, -13.5), (3.4, -17.5), (hx - 0.8, hy - 1.2), (hx + 1.4, hy + 1.2), (6.4, -12.8), (4.8, -10.6)], leher)
    for j in range(4):
        pygame.draw.line(surf, _campur(leher, garis, 0.35), P(3 + j * 0.9, -12.4 - j * 0.3), P(3.8 + j * 0.8, -16.5 + turun * 0.4), max(1, int(s * 0.4)))
    # kepala
    kepala = _campur(warna, (255, 230, 200), 0.25)
    pygame.draw.circle(surf, garis, P(hx, hy), int(2.6 * s) + tebal)
    pygame.draw.circle(surf, kepala, P(hx, hy), int(2.6 * s))
    # jengger bergerigi
    gigi = [(hx - 2.4, hy - 1.2)]
    for j in range(5):
        gigi += [(hx - 2 + j * 1.0, hy - 3.6 - (0.9 if j % 2 == 0 else 0)), (hx - 1.5 + j * 1.0, hy - 2.4)]
    gigi.append((hx + 2.4, hy - 1.4))
    poli(gigi, (226, 34, 44))
    # paruh, pial, cuping
    poli([(hx + 2.2, hy - 0.6), (hx + 4.6, hy + 0.2), (hx + 2.2, hy + 0.9)], (246, 200, 66))
    poli([(hx + 1.4, hy + 1.6), (hx + 2.6, hy + 1.8), (hx + 2.2, hy + 4.0), (hx + 1.2, hy + 3.6)], (220, 36, 44))
    pygame.draw.circle(surf, (250, 246, 236), P(hx - 0.8, hy + 0.9), max(1, int(0.8 * s)))
    # mata
    if kalah:
        pygame.draw.line(surf, (20, 16, 18), P(hx + 0.6, hy - 1.2), P(hx + 1.8, hy - 0.4), max(1, int(s * 0.6)))
    else:
        pygame.draw.circle(surf, (250, 220, 120), P(hx + 1.1, hy - 0.7), max(1, int(0.75 * s)))
        pygame.draw.circle(surf, (20, 16, 18), P(hx + 1.25, hy - 0.7), max(1, int(0.45 * s)))


# ================================================================== data pemain
def ayamku(st):
    return st.get("ayam")


def lawan_berikut(st):
    i = st["flags"].get("kalangan_menang", 0)
    return LAWAN[min(i, len(LAWAN) - 1)], i


def beli(st, jenis_id, nama):
    j = next(j for j in JENIS if j["id"] == jenis_id)
    st["money"] -= j["harga"]
    st["ayam"] = {"nama": nama, "jenis": j["id"], "kuat": j["kuat"], "warna": list(j["warna"]),
                  "ekor": list(j["ekor"]), "menang": 0, "kalah": 0, "pakan": -1}


def beri_pakan(st):
    a = st["ayam"]
    st["money"] -= PAKAN
    a["pakan"] = st["day"]
    a["kuat"] = min(KUAT_MAX, a["kuat"] + 1)


# ================================================================== menu pasar desa & kalangan
NAMA_AYAM = ["Jalu", "Si Gagah", "Kliwon", "Bledek", "Si Jambul"]


def opsi_pasar(st):
    """Pilihan tambahan di menu Pasar Desa."""
    a = ayamku(st)
    out = []
    if not a:
        out.append(("Beli ayam jago (mulai Rp 150.000)", "ayam_beli", st["money"] >= JENIS[0]["harga"]))
    else:
        sudah = a.get("pakan") == st["day"]
        out.append((f"Beri jagung untuk {a['nama']} ({rupiah(PAKAN)})" + (" - sudah hari ini" if sudah else ""),
                    "ayam_pakan", st["money"] >= PAKAN and not sudah))
        out.append(("Ke kalangan adu ayam (belakang pasar)", "kalangan", True))
    return out


def pilih_pasar(scene, v):
    """Tangani pilihan ayam dari menu pasar. True kalau ditangani."""
    st = scene.st
    if v == "ayam_beli":
        menu_beli(scene)
        return True
    if v == "ayam_pakan":
        beri_pakan(st)
        a = st["ayam"]
        scene.sfx.play("coin")
        scene.toast(f"{a['nama']} makan jagung dengan lahap. Kekuatan {a['kuat']}/{KUAT_MAX}.")
        return True
    if v == "kalangan":
        di_kalangan(scene)
        return True
    return False


def menu_beli(scene):
    from scenes import Menu
    st = scene.st
    opts = [(f"{j['nama']} - {rupiah(j['harga'])} (kekuatan {j['kuat']})", j["id"], st["money"] >= j["harga"])
            for j in JENIS] + [("Batal", None)]

    def pick(v):
        if not v:
            return
        nama = NAMA_AYAM[(st["day"] + len(v)) % len(NAMA_AYAM)]
        beli(st, v, nama)
        scene.sfx.play("coin")
        scene.say([("Pak Darmo", "[senyum]Pilihan bagus! Jago yang ini galak tapi nurut sama yang ngasih makan."),
                   ("Pak Darmo", f"Mau dikasih nama apa? ...{nama}? Wah, cocok!"),
                   ("", f"{nama} kini ikut ke mana pun kamu pergi (bisa dimatikan di Pengaturan). Beri jagung tiap hari di pasar."),
                   ("", "Kalangan adu ayam ada di belakang pasar. Kang Asep, sang Raja Kalangan, biasa nongkrong di sana.")])
    scene.menu = Menu("BELI AYAM JAGO", opts, pick, lambda: None, [j["ket"] for j in JENIS], width=900)


def di_kalangan(scene):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    a = ayamku(st)
    if not f.get("kalangan_kenal"):
        f["kalangan_kenal"] = True
        scene.say([("Kang Asep", "[senyum]Lho, anaknya Ibu penjual sayur, ya? Kenalkan, saya Asep. Orang sini manggil saya Raja Kalangan."),
                   ("Kang Asep", "Di sini tanding persahabatan. Tidak ada taruhan, Pak Kades sudah wanti-wanti. Hadiahnya dari kas panitia."),
                   ("Kang Asep", "Kalahkan dulu tiga jagoan kampung: Pak Darmo, Cak Mat, Bang Jali."),
                   ("Kang Asep", "[ketawa]Baru boleh menantang Raja Brewok, ayam saya. Belum pernah kalah, lho!")],
                  lambda: di_kalangan(scene))
        return
    lw, i = lawan_berikut(st)
    opts = []
    juara = f.get("raja_kalangan")
    if a:
        siap = st["energy"] >= ENERGI_TANDING
        if juara:
            opts.append((f"Tanding ulang lawan Kang Asep (hadiah {rupiah(100000)})", "ulang", siap))
        else:
            label = ("TANTANG RAJA KALANGAN: " if lw.get("raja") else "Tanding: ") + \
                f"{lw['ayam']} milik {lw['pemilik']} (kekuatan {lw['kuat']})"
            opts.append((label, "tanding", siap))
    opts.append(("Batal", None))
    info = [f"Ayammu: {a['nama']}  kekuatan {a['kuat']}/{KUAT_MAX}  (menang {a['menang']}, kalah {a['kalah']})"
            if a else "Kamu belum punya ayam jago. Beli dulu di pasar desa.",
            f"Butuh {ENERGI_TANDING} energi. " + ("Kamu sudah Raja Kalangan Rejoso!" if juara else
                                                   f"Jagoan dikalahkan: {min(i, 3)}/3" + (" - giliran Kang Asep!" if i >= 3 else ""))]

    def pick(v):
        if v in ("tanding", "ulang"):
            mulai(scene, LAWAN[-1] if v == "ulang" else lw, v == "ulang")
    scene.menu = Menu("KALANGAN AYAM REJOSO", opts, pick, lambda: None, info, width=1000)


def mulai(scene, lw, ulang=False):
    st = scene.st
    st["energy"] = max(0, st["energy"] - ENERGI_TANDING)
    g = scene.game
    g.change(AduAyamScene(g, st["ayam"], lw, lambda r: selesai(scene, lw, r, ulang)))


def selesai(scene, lw, r, ulang):
    st = scene.st
    f = st["flags"]
    a = st["ayam"]
    g = scene.game
    from city import CityScene
    scene.next_slot()
    if r["menang"]:
        a["menang"] += 1
        a["kuat"] = min(KUAT_MAX, a["kuat"] + 1)          # makin berpengalaman
        hadiah = 100000 if ulang else lw["hadiah"]
        st["money"] += hadiah
        st["rep"] += 1
        if not ulang:
            f["kalangan_menang"] = f.get("kalangan_menang", 0) + 1
        if lw.get("raja") and not f.get("raja_kalangan"):
            f["raja_kalangan"] = True
            st["rep"] += 3
            from scenes import DialogScene
            g.change(DialogScene(g, [
                ("pasar", "", f"Raja Brewok mundur, lalu lari ke pelukan Kang Asep. Penonton terdiam... lalu bersorak.",
                 {"tokoh": ["Kang Asep", "{N}", "Pak Darmo", "Cak Mat"], "suasana": "senang", "mood": {"Kang Asep": "takut"}}),
                ("pasar", "Kang Asep", "[kaget]Raja Brewok... kalah? Dua puluh tahun saya di kalangan ini, baru sekarang!"),
                ("pasar", "Kang Asep", f"[ketawa]Hahaha! Hebat! Mulai hari ini, kamu dan {a['nama']} Raja Kalangan Rejoso!",
                 {"tokoh": ["Kang Asep", "{N}", "Pak Darmo", "Cak Mat"], "suasana": "senang"}),
                ("pasar", "", f"Hadiah {rupiah(hadiah)} dari kas panitia. Reputasi +4. Namamu jadi buah bibir se-Rejoso.")],
                lambda: g.change(CityScene(g))))
            return
        scene.result("MENANG!", [f"{a['nama']} mengalahkan {lw['ayam']} milik {lw['pemilik']}!",
                                 f"Hadiah panitia {rupiah(hadiah)}. Reputasi +1."])
    else:
        a["kalah"] += 1
        scene.result("KALAH", [f"{a['nama']} kalah melawan {lw['ayam']}.",
                               "Beri jagung tiap hari di pasar supaya makin kuat, lalu coba lagi."], good=False)


# ================================================================== minigame tarung ayam
WAKTU = 60 * 50
KEY_KIRI = (pygame.K_a, pygame.K_LEFT)
KEY_KANAN = (pygame.K_d, pygame.K_RIGHT)
KEY_PATUK = (pygame.K_j, pygame.K_f, pygame.K_1)
KEY_TAJI = (pygame.K_k, pygame.K_g, pygame.K_2)
KEY_KEPAK = (pygame.K_l, pygame.K_h, pygame.K_3)
LANTAI = 150


class Petarung:
    def __init__(self, nama, kuat, warna, ekor, x, d):
        self.nama, self.kuat = nama, kuat
        self.warna, self.ekor = tuple(warna), tuple(ekor)
        self.x, self.d = float(x), d
        self.vx = 0.0
        self.hp = 100.0
        self.st = 100.0                 # stamina
        self.pose = "diam"
        self.timer = 0                  # sisa frame gerakan
        self.cd = 0
        self.kena = 0                   # kedip saat terkena
        self.tinggi = 0.0
        self.sudah_kena = False
        self.n_serang = 0               # nomor serangan (lawan memutuskan tangkis sekali per serangan)

    def bisa(self):
        return self.timer <= 0 and self.cd <= 0

    def serang(self, jenis):
        biaya = {"patuk": 12, "taji": 26}[jenis]
        if not self.bisa() or self.st < biaya:
            return False
        self.st -= biaya
        self.pose = jenis
        self.timer = 14 if jenis == "patuk" else 30
        self.cd = 20 if jenis == "patuk" else 34
        self.sudah_kena = False
        self.n_serang += 1
        return True

    def tenaga(self):
        return 0.55 + self.kuat / 22


class AduAyamScene(Scene):
    def track(self):
        return "gelut"

    def __init__(self, game, ayam, lawan, done):
        super().__init__(game)
        self.done = done
        self.a = Petarung(ayam["nama"], ayam["kuat"], ayam["warna"], ayam["ekor"], 110, 1)
        self.b = Petarung(lawan["ayam"], lawan["kuat"], lawan["warna"], lawan["ekor"], 210, -1)
        self.lawan = lawan
        self.count = 130
        self.waktu = WAKTU
        self.over = 0
        self.hasil = None
        self.bulu = []                  # partikel bulu beterbangan
        self.otak = 0
        self.sorak = []
        self.dilihat = 0                # serangan pemain terakhir yang sudah ditanggapi lawan
        self.tangkis = False

    # ------------------------------------------------------------ jalan
    def update(self):
        super().update()
        for p in self.bulu:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.05
            p[4] -= 1
        self.bulu = [p for p in self.bulu if p[4] > 0]
        if self.count > 0:
            self.count -= 1
            if self.count == 60:
                self.sfx.play("kokok")
            return
        if self.hasil is not None:
            self.over += 1
            if self.over > 50 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"menang": self.hasil, "hp": int(self.a.hp)})
            return
        inp = self.inp
        a, b = self.a, self.b
        kepak = inp.h(KEY_KEPAK)
        gerak = (1 if inp.h(KEY_KANAN) else 0) - (1 if inp.h(KEY_KIRI) else 0)
        if inp.p(KEY_PATUK):
            if a.serang("patuk"):
                self.sfx.play("move")
        elif inp.p(KEY_TAJI):
            if a.serang("taji"):
                self.sfx.play("whoosh")
        self.gerakkan(a, gerak, kepak)
        self.pikir(b)
        self.cek_kena(a, b)
        self.cek_kena(b, a)
        self.waktu -= 1
        if a.hp <= 0 or b.hp <= 0 or self.waktu <= 0:
            self.hasil = a.hp > b.hp
            self.sfx.play("kokok" if self.hasil else "bad")

    def gerakkan(self, p, gerak, kepak):
        lain = self.b if p is self.a else self.a
        p.d = 1 if lain.x > p.x else -1
        if p.timer > 0:
            p.timer -= 1
            if p.pose == "taji":                                   # lompat melengkung ke depan
                fase = 1 - p.timer / 30
                p.tinggi = math.sin(fase * math.pi) * 18
                p.x += p.d * 1.6
            if p.timer <= 0:
                p.pose = "diam"
                p.tinggi = 0
        else:
            p.pose = "kepak" if kepak and p.st > 2 else "diam"
            if p.pose == "kepak":
                p.st -= 0.4
            p.vx = p.vx * 0.7 + gerak * 0.8
            p.x += p.vx
        if p.cd > 0:
            p.cd -= 1
        if p.pose != "kepak":
            p.st = min(100, p.st + 0.35)
        if p.kena:
            p.kena -= 1
        p.x = max(40, min(280, p.x))
        jarak = abs(p.x - lain.x)
        if jarak < 22:                                             # jangan bertumpuk
            p.x -= p.d * (22 - jarak) / 2

    def pikir(self, b):
        """Lawan komputer: mendekat, patuk, sesekali taji, menangkis saat diserang."""
        a = self.a
        jarak = abs(a.x - b.x)
        pintar = b.kuat / 26
        kepak = False
        gerak = 0
        if a.pose in ("patuk", "taji") and jarak < 44:
            if a.n_serang != self.dilihat:              # putuskan sekali per serangan
                self.dilihat = a.n_serang
                self.tangkis = random.random() < 0.12 + 0.28 * pintar
            kepak = self.tangkis
        elif jarak > 30:
            gerak = 1 if a.x > b.x else -1
        elif b.bisa():
            self.otak -= 1
            if self.otak <= 0:
                self.otak = random.randint(int(34 - 10 * pintar), int(56 - 14 * pintar))
                if a.pose == "kepak" and random.random() < 0.5 * pintar:        # lawan menunggu kita berhenti menangkis
                    self.otak = 12
                    return self.gerakkan(b, -1 if a.x > b.x else 1, False)
                if a.st < 20:                                               # stamina kita habis: hajar!
                    self.otak = int(self.otak * 0.8)
                b.serang("taji" if random.random() < 0.3 else "patuk")
        elif jarak < 20:
            gerak = -1 if a.x > b.x else 1
        self.gerakkan(b, gerak, kepak)

    def cek_kena(self, p, q):
        if p.pose not in ("patuk", "taji") or p.sudah_kena:
            return
        jangkau = 34 if p.pose == "patuk" else 40
        aktif = (p.pose == "patuk" and p.timer < 9) or (p.pose == "taji" and 8 < p.timer < 20)
        if not aktif or abs(p.x - q.x) > jangkau or (q.x - p.x) * p.d < 0:
            return
        p.sudah_kena = True
        dmg = (6 if p.pose == "patuk" else 13) * p.tenaga()
        if q.pose == "kepak":
            dmg *= 0.25
            q.st = max(0, q.st - 10)
            self.sfx.play("block")
        else:
            q.kena = 14
            self.sfx.play("punch" if p.pose == "patuk" else "kick")
            q.x += p.d * (6 if p.pose == "patuk" else 12)
        q.hp = max(0, q.hp - dmg)
        for _ in range(6 if q.pose != "kepak" else 2):           # bulu beterbangan (tanpa darah)
            self.bulu.append([q.x, LANTAI - 14 - random.uniform(0, 10), random.uniform(-1.2, 1.2),
                              random.uniform(-0.9, -0.2), random.randint(40, 80), q.warna])

    # ------------------------------------------------------------ gambar
    def draw(self, low):
        for y in range(0, 90):                                      # langit sore gradasi
            k = y / 90
            pygame.draw.line(low, (int(120 + 110 * k), int(170 + 50 * k), int(230 - 40 * k)), (0, y), (W, y))
        pygame.draw.circle(low, (255, 236, 170), (262, 30), 14)
        for k in range(14):                                         # rumpun bambu & pohon di belakang
            x = k * 26 - 6
            pygame.draw.ellipse(low, (70, 120, 70) if k % 2 else (84, 138, 80), (x, 46 + (k % 3) * 4, 40, 44))
            pygame.draw.rect(low, (110, 90, 60), (x + 18, 80, 3, 14))
        pygame.draw.rect(low, (150, 40, 40), (96, 50, 128, 16), border_radius=3)        # spanduk
        pygame.draw.rect(low, (240, 220, 160), (96, 50, 128, 16), 1, border_radius=3)
        for x in range(0, W, 8):                                    # tribun kayu
            pygame.draw.rect(low, (120, 86, 56), (x, 88, 7, 30))
        kulit = [(214, 160, 112), (190, 140, 100), (226, 178, 130), (176, 124, 86)]
        baju = [(200, 70, 70), (60, 120, 200), (240, 200, 70), (90, 160, 90), (230, 230, 230), (150, 90, 170)]
        for k in range(12):                                         # penonton berwarna, bersorak
            x = 10 + k * 27
            sorak = abs(math.sin(self.t / (4 if self.hasil is not None else 10) + k))
            bob = int(sorak * (4 if self.hasil is not None else 2))
            pygame.draw.rect(low, baju[k % len(baju)], (x - 8, 96 - bob, 16, 16), border_radius=5)
            pygame.draw.circle(low, kulit[k % len(kulit)], (x, 90 - bob), 6)
            pygame.draw.rect(low, (30, 24, 22), (x - 6, 84 - bob, 12, 4), border_radius=2)
            if sorak > 0.8:                                         # tangan terangkat
                pygame.draw.line(low, kulit[k % len(kulit)], (x + 7, 98 - bob), (x + 11, 88 - bob), 2)
        pygame.draw.rect(low, (96, 70, 44), (0, 112, W, 5))        # pagar bambu
        for x in range(0, W, 9):
            pygame.draw.rect(low, (176, 140, 80), (x, 104, 5, 20), border_radius=2)
            pygame.draw.line(low, (140, 104, 60), (x + 1, 110), (x + 4, 110))
        pygame.draw.rect(low, (150, 120, 82), (0, 124, W, H - 124))
        pygame.draw.ellipse(low, (204, 168, 116), (16, 124, 288, 48))   # tanah arena
        pygame.draw.ellipse(low, (226, 196, 146), (40, 130, 240, 34))
        pygame.draw.ellipse(low, (170, 134, 90), (16, 124, 288, 48), 2)
        rng = random.Random(3)
        for _ in range(40):                                         # kerikil & jerami
            x, y = rng.randint(30, 290), rng.randint(130, 168)
            low.set_at((x, y), (180, 146, 100) if rng.random() < 0.6 else (236, 210, 140))
        for p in (self.a, self.b):
            pygame.draw.ellipse(low, (150, 116, 80), (int(p.x) - 10, LANTAI - 2, 20, 5))

    def gambar_petarung(self, scr):
        """Ayam & bulu digambar di layar resolusi penuh supaya detailnya tajam."""
        for p in (self.a, self.b):
            if p.kena and (p.kena // 3) % 2:
                continue
            kalah = self.hasil is not None and ((p is self.a) != self.hasil)
            gambar_ayam(scr, p.x * S, (LANTAI - p.tinggi) * S, 7.0, p.warna, p.ekor, p.d,
                        "lompat" if p.pose == "taji" else p.pose, self.t, kalah)
        for x, y, vx, vy, umur, warna in self.bulu:                       # helai bulu pucat melayang
            pucat = _campur(warna, (250, 246, 236), 0.6)
            a = math.sin(umur / 6) * 6
            px, py = x * S, y * S
            pygame.draw.line(scr, pucat, (px - 6, py - a * 0.4), (px + 6, py + a * 0.4), 4)
            pygame.draw.line(scr, _campur(pucat, (90, 80, 70), 0.4), (px - 6, py - a * 0.4), (px + 6, py + a * 0.4), 1)

    def draw_ui_spanduk(self, scr):
        text(scr, "KALANGAN REJOSO", 160 * S, 51 * S, 30, (250, 236, 190), "center", shadow=False)

    def bar(self, scr, x, y, w, frac, col):
        pygame.draw.rect(scr, (20, 18, 30), (x, y, w, 24), border_radius=12)
        pygame.draw.rect(scr, col, (x, y, int(w * max(0, frac)), 24), border_radius=12)
        pygame.draw.rect(scr, (255, 255, 255), (x, y, w, 24), 2, border_radius=12)

    def draw_ui(self, scr):
        a, b = self.a, self.b
        self.draw_ui_spanduk(scr)
        self.gambar_petarung(scr)
        panel(scr, (12, 10, SW - 24, 92), alpha=210)
        text(scr, a.nama, 30, 18, 30, YELLOW)
        text(scr, f"{b.nama} ({self.lawan['pemilik']})", SW - 30, 18, 30, YELLOW, "right")
        self.bar(scr, 30, 54, 460, a.hp / 100, (90, 200, 110))
        self.bar(scr, SW - 490, 54, 460, b.hp / 100, (220, 90, 80))
        pygame.draw.rect(scr, (240, 200, 70), (30, 82, int(300 * a.st / 100), 8), border_radius=4)
        pygame.draw.rect(scr, (240, 200, 70), (SW - 330, 82, int(300 * b.st / 100), 8), border_radius=4)
        text(scr, str(max(0, self.waktu // 60)), SW // 2, 34, 44, WHITE, "center")
        if self.count > 0:
            from minigames3 import intro_box
            intro_box(scr, [(f"{a.nama} vs {b.nama}  -  tanding persahabatan, tanpa taruhan", CREAM),
                            ("Kiri/Kanan: maju-mundur   J: patuk   K: taji (lompat)   tahan L: kepak (tangkis)", WHITE),
                            ("Stamina (bar kuning) habis = tidak bisa menyerang. Jaga jarak!", YELLOW)])
        if self.hasil is not None:
            panel(scr, (SW // 2 - 300, SH // 2 - 110, 600, 200))
            text(scr, "MENANG!" if self.hasil else "KALAH...", SW // 2, SH // 2 - 90, 60,
                 GREEN if self.hasil else RED, "center")
            text(scr, (f"{b.nama} kabur dari arena!" if self.hasil else f"{a.nama} mundur, kelelahan."),
                 SW // 2, SH // 2 - 20, 32, WHITE, "center")
            if self.over > 50:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 40, 28, CREAM, "center")


# ================================================================== ayam ikut berjalan (peta HD)
def ikut(scene, view, cx, cy, F):
    """Gambar ayam peliharaan yang mengekor di belakang pemain."""
    st = scene.st
    a = st.get("ayam")
    if not a:
        return None
    pengaturan = getattr(getattr(scene, "game", None), "settings", None) or {}
    if not pengaturan.get("ayam_ikut", True):              # Pengaturan > Ayam jago ikut jalan: mati = di rumah
        scene.__dict__.pop("_jejak_ayam", None)
        return None
    jejak = scene.__dict__.setdefault("_jejak_ayam", [])
    pos = (scene.x, scene.y)
    if not jejak or math.hypot(pos[0] - jejak[-1][0], pos[1] - jejak[-1][1]) > 1.5:
        jejak.append(pos)
        del jejak[:-30]
    x, y = jejak[0] if len(jejak) > 12 else (scene.x - 10, scene.y + 2)
    d = 1 if scene.x > x else -1
    jalan = len(jejak) > 1 and getattr(scene, "walking", False)
    return (y * F, lambda: gambar_ayam(view, x * F - cx, y * F - cy, 2.0, tuple(a["warna"]), tuple(a["ekor"]), d,
                                       "patuk" if (not jalan and (scene.t // 40) % 4 == 0) else "diam", scene.t))
