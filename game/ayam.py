"""Adu ayam: kalangan di setiap kota (Rejoso di belakang pasar, kota lain di belakang warung).

Beli ayam jago (tiap kota menjual jenis khasnya), beri pakan tiap hari supaya kuat, lalu tanding persahabatan
(tanpa taruhan, hadiah dari kas panitia) melawan empat jagoan dan raja kalangan kota itu. Raja terakhir, Kang Asep
dan Raja Brewok, ada di Balikpapan: hanya mau ditantang oleh juara semua kalangan lain.
Hanya satu ayam yang dibawa (ikut berjalan di belakang pemain); sisanya dititipkan di kandang rumah Rejoso."""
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
    {"id": "sentul", "nama": "Ayam Sentul", "harga": 300000, "kuat": 12, "warna": (150, 150, 160),
     "ekor": (60, 62, 74), "ket": "Jago abu-abu khas Ciamis. Lincah dan tahan banting."},
    {"id": "saigon", "nama": "Ayam Saigon", "harga": 650000, "kuat": 16, "warna": (196, 120, 70),
     "ekor": (50, 40, 34), "ket": "Badan besar, leher panjang. Pukulannya keras."},
    {"id": "birma", "nama": "Ayam Birma", "harga": 800000, "kuat": 18, "warna": (214, 160, 60),
     "ekor": (36, 70, 50), "ket": "Gesit dan cerdik, jarang kena pukul."},
    {"id": "bali", "nama": "Ayam Bali", "harga": 500000, "kuat": 15, "warna": (236, 232, 220),
     "ekor": (200, 150, 60), "ket": "Bulu putih keemasan, tenang tapi mematikan."},
    {"id": "nunukan", "nama": "Ayam Nunukan", "harga": 700000, "kuat": 17, "warna": (190, 70, 40),
     "ekor": (120, 40, 30), "ket": "Jago merah dari Kalimantan Utara. Kuat dan setia."},
    {"id": "shamo", "nama": "Ayam Shamo", "harga": 1200000, "kuat": 20, "warna": (70, 40, 36),
     "ekor": (30, 30, 34), "ket": "Raksasa tegak dari Jepang. Paling kuat, paling mahal."},
]
PAKAN = 15000                 # jagung sekali sehari: kekuatan +1
KUAT_MAX = 40
ENERGI_TANDING = 15


def _l(pemilik, ayam, kuat, hadiah, warna, ekor, **lain):
    return dict(pemilik=pemilik, ayam=ayam, kuat=kuat, hadiah=hadiah, warna=warna, ekor=ekor, **lain)


# kalangan tiap kota: empat jagoan lalu raja kalangan kota itu. Kang Asep = raja terakhir (Balikpapan).
# Hadiah sengaja kecil (kas panitia, bukan taruhan): adu ayam untuk gengsi, bukan cari uang.
KALANGAN = {
    "desa": {"nama": "Kalangan Rejoso", "tempat": "belakang Pasar Desa", "jual": ["kampung", "bangkok"],
             "lawan": [_l("Pak Darmo", "Si Blirik", 7, 10000, (200, 196, 186), (70, 70, 70)),
                       _l("Lek Gimin", "Kutilang", 9, 15000, (226, 120, 60), (60, 50, 40)),
                       _l("Cak Mat", "Jalak Kuning", 12, 20000, (232, 196, 90), (120, 80, 30)),
                       _l("Mas Paijo", "Gagak Ireng", 15, 30000, (30, 30, 36), (50, 40, 70)),
                       _l("Bang Jali", "Wido Hitam", 19, 75000, (40, 36, 40), (20, 20, 24), raja=True)]},
    "bandung": {"nama": "Kalangan Bandung", "tempat": "belakang warung", "jual": ["sentul"],
                "lawan": [_l("Mang Ujang", "Si Jalu Ciamis", 13, 20000, (150, 150, 160), (60, 62, 74)),
                          _l("Kang Ade", "Kasep", 15, 25000, (210, 150, 90), (70, 50, 40)),
                          _l("Kang Dadang", "Hideung", 17, 30000, (34, 32, 38), (24, 60, 50)),
                          _l("Teh Euis", "Si Geulis", 19, 40000, (236, 220, 200), (180, 120, 60)),
                          _l("Abah Engkus", "Sentul Perak", 23, 100000, (196, 198, 208), (90, 92, 110), raja=True)]},
    "jakarta": {"nama": "Kalangan Jakarta", "tempat": "belakang warung", "jual": ["saigon"],
                "lawan": [_l("Bang Mamat", "Si Pitung", 16, 25000, (196, 120, 70), (50, 40, 34)),
                          _l("Bang Somad", "Ondel", 18, 30000, (220, 80, 60), (240, 200, 80)),
                          _l("Koh Ahong", "Naga Merah", 20, 40000, (200, 50, 40), (60, 30, 24)),
                          _l("Mpok Ijah", "Si Kembang", 22, 50000, (240, 180, 190), (120, 60, 80)),
                          _l("Bang Rojali", "Jawara Betawi", 26, 125000, (60, 44, 40), (180, 140, 40), raja=True)]},
    "surabaya": {"nama": "Kalangan Surabaya", "tempat": "belakang warung", "jual": ["birma"],
                 "lawan": [_l("Cak Kirun", "Arek Suroboyo", 19, 30000, (214, 160, 60), (36, 70, 50)),
                           _l("Cak Mukidi", "Rujak Cingur", 21, 35000, (170, 100, 60), (80, 50, 30)),
                           _l("Cak Sholeh", "Bledek Ijo", 23, 45000, (90, 110, 60), (30, 70, 40)),
                           _l("Ning Sri", "Si Merak", 25, 55000, (60, 120, 150), (40, 90, 60)),
                           _l("Pak Haji Mansur", "Macan Kenjeran", 29, 150000, (226, 150, 50), (40, 30, 26),
                              raja=True)]},
    "nusa": {"nama": "Kalangan Nusa Indah", "tempat": "belakang warung", "jual": ["bali"],
             "lawan": [_l("Pak Made", "Si Bagus", 18, 30000, (236, 232, 220), (200, 150, 60)),
                       _l("Pak Wayan", "Garuda Kecil", 20, 35000, (190, 140, 70), (90, 60, 30)),
                       _l("Bli Komang", "Barong", 22, 45000, (190, 60, 40), (220, 180, 60)),
                       _l("Bu Ketut", "Si Jegeg", 24, 55000, (250, 240, 230), (230, 190, 90)),
                       _l("Pak Lalu", "Raja Segara", 28, 150000, (60, 110, 170), (30, 50, 90), raja=True)]},
    "samarinda": {"nama": "Kalangan Samarinda", "tempat": "belakang warung", "jual": ["nunukan"],
                  "lawan": [_l("Daeng Rahman", "Si Mahakam", 22, 35000, (190, 70, 40), (120, 40, 30)),
                            _l("Pak Arif", "Tepian", 24, 45000, (150, 120, 80), (60, 50, 40)),
                            _l("Pak Hasan", "Enggang Hitam", 26, 55000, (30, 28, 32), (230, 200, 120)),
                            _l("Bu Aminah", "Si Anggrek", 28, 65000, (220, 160, 220), (110, 60, 120)),
                            _l("Haji Udin", "Pesut Emas", 32, 200000, (230, 190, 90), (150, 100, 40), raja=True)]},
    "balikpapan": {"nama": "Kalangan Balikpapan", "tempat": "belakang warung", "jual": ["shamo"],
                   "lawan": [_l("Om Robert", "Si Baja", 25, 40000, (110, 110, 120), (40, 40, 46)),
                             _l("Pak Gusti", "Bekantan", 27, 50000, (200, 120, 80), (90, 60, 40)),
                             _l("Bang Togar", "Sigale", 29, 60000, (120, 60, 40), (40, 30, 30)),
                             _l("Pak Yohanes", "Kilang Api", 31, 75000, (240, 120, 40), (60, 40, 30)),
                             _l("Kang Asep", "Raja Brewok", 36, 500000, (170, 46, 36), (24, 70, 60),
                                raja=True, asep=True)]},
}
KOTA_URUT = ["desa", "bandung", "jakarta", "surabaya", "nusa", "samarinda", "balikpapan"]
LAWAN = KALANGAN["desa"]["lawan"] + [KALANGAN["balikpapan"]["lawan"][-1]]     # kompatibel: LAWAN[-1] = Kang Asep
ASEP = KALANGAN["balikpapan"]["lawan"][-1]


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


def gambar_ayam(surf, x, y, s, warna, ekor, d=1, pose="diam", t=0, kalah=False, fase=0.0):
    """Ayam jago menghadap d (1 kanan, -1 kiri). (x, y) = titik kaki, s = skala (1 satuan = s piksel).
    pose "jalan"/"lari": kaki melangkah bergantian, kepala maju-mundur, badan naik-turun mengikuti `fase`
    (fase = jarak tempuh, jadi langkah sesuai kecepatan). "lari" sambil sesekali mengepak."""
    warna, ekor = tuple(warna), tuple(ekor)
    garis = _campur(warna, (20, 14, 16), 0.75)
    gelap = _campur(warna, (0, 0, 0), 0.35)
    leher = _campur(warna, (250, 190, 70), 0.55)              # bulu leher keemasan
    kilau = _campur(ekor, (90, 230, 200), 0.45)
    tebal = max(1, int(s * 0.55))
    gerak = pose in ("jalan", "lari")
    bob = math.sin(t / 8) * 0.35 if pose == "diam" else 0
    naik = 5 if pose == "lompat" else 0
    if gerak:
        bob = -abs(math.sin(fase)) * (0.9 if pose == "jalan" else 1.4)       # badan naik saat kaki melintas
        if pose == "lari":
            naik = abs(math.sin(fase)) * 1.6                                  # setengah melompat
    kepak = pose == "kepak" or (pose == "lari" and (t // 7) % 3 == 0)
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
        for kx, geser in ((-1.6, 0.0), (1.4, math.pi)):
            fx, fy = kx, 0.0
            if gerak:                                        # langkah bergantian: ayun maju-mundur, angkat kaki
                ayun = math.sin(fase + geser)
                fx = kx + ayun * (2.2 if pose == "jalan" else 3.0)
                fy = -max(0.0, math.cos(fase + geser)) * (1.8 if pose == "jalan" else 2.6) + naik
            lutut = ((kx + fx) / 2 + 0.6, (-7 + fy) / 2)
            for a_, b_ in ((P(kx, -7), P(*lutut)), (P(*lutut), P(fx, fy))):
                pygame.draw.line(surf, garis, a_, b_, max(2, int(s * 1.3)))
            for a_, b_ in ((P(kx, -7), P(*lutut)), (P(*lutut), P(fx, fy))):
                pygame.draw.line(surf, kaki, a_, b_, max(1, int(s * 0.8)))
            pygame.draw.line(surf, kaki, P(fx, fy), P(fx + 2.4, fy), max(1, int(s * 0.7)))
            pygame.draw.line(surf, kaki, P(fx, fy), P(fx - 1.2, fy + 0.3), max(1, int(s * 0.6)))
            pygame.draw.line(surf, (250, 240, 220), P(lutut[0] - 0.2, lutut[1] + 1.2), P(lutut[0] - 1.4, lutut[1] + 1.8),
                             max(1, int(s * 0.5)))   # taji
    # ekor sabit: beberapa bulu panjang melengkung
    goyang = math.sin(t / 11) * 0.6 + (math.sin(fase * 2) * 1.2 if gerak else 0)   # ekor ikut bergoyang saat jalan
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
    if kepak:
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
    if gerak:                                                # kepala maju-mundur khas ayam berjalan
        maju = 1.0 + math.sin(fase * 2) * (1.3 if pose == "jalan" else 0.8)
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


def kandang(st):
    return st.setdefault("kandang", [])


def menang_kota(st, kota):
    """Jumlah lawan yang sudah dikalahkan di kalangan kota itu (simpanan lama: 'kalangan_menang' = Rejoso)."""
    f = st["flags"]
    k = f.setdefault("kalangan_kota", {})
    if "desa" not in k and f.get("kalangan_menang"):
        n = len(KALANGAN["desa"]["lawan"])
        k["desa"] = n if f.get("raja_kalangan") else min(n - 1, f["kalangan_menang"])
    return k.get(kota, 0)


def juara_kota(st):
    """Kota-kota yang raja kalangannya sudah dikalahkan."""
    return [k for k in KOTA_URUT if menang_kota(st, k) >= len(KALANGAN[k]["lawan"])]


def boleh_asep(st):
    """Kang Asep hanya mau ditantang juara semua kalangan lain."""
    jr = juara_kota(st)
    return all(k in jr for k in KOTA_URUT if k != "balikpapan")


def lawan_berikut(st, kota=None):
    kota = kota if kota in KALANGAN else (st.get("city") if st.get("city") in KALANGAN else "desa")
    ls = KALANGAN[kota]["lawan"]
    i = menang_kota(st, kota)
    return ls[min(i, len(ls) - 1)], i


def beli(st, jenis_id, nama):
    j = next(j for j in JENIS if j["id"] == jenis_id)
    st["money"] -= j["harga"]
    st["ayam"] = {"nama": nama, "jenis": j["id"], "kuat": j["kuat"], "warna": list(j["warna"]),
                  "ekor": list(j["ekor"]), "menang": 0, "kalah": 0, "pakan": -1}
    st["flags"]["ayam_kenal"] = True


def beri_pakan(st):
    a = st["ayam"]
    st["money"] -= PAKAN
    a["pakan"] = st["day"]
    a["kuat"] = min(KUAT_MAX, a["kuat"] + 1)


# ================================================================== menu pasar desa & kalangan
NAMA_AYAM = ["Jalu", "Si Gagah", "Kliwon", "Bledek", "Si Jambul"]


def jual_di(kota):
    return [j for j in JENIS if j["id"] in KALANGAN.get(kota, KALANGAN["desa"])["jual"]]


def opsi_pasar(st):
    """Pilihan ayam di menu Pasar Desa (Rejoso) dan menu warung di kota lain."""
    kota = st.get("city") if st.get("city") in KALANGAN else "desa"
    a = ayamku(st)
    out = []
    murah = min(j["harga"] for j in jual_di(kota))
    if not a:
        out.append((f"Beli ayam jago (mulai {rupiah(murah)})", "ayam_beli", st["money"] >= murah))
    else:
        out.append((f"Beli ayam jago lain (titipkan dulu {a['nama']} di kandang rumah Rejoso)", "ayam_beli", False))
        sudah = a.get("pakan") == st["day"]
        out.append((f"Beri jagung untuk {a['nama']} ({rupiah(PAKAN)})" + (" - sudah hari ini" if sudah else ""),
                    "ayam_pakan", st["money"] >= PAKAN and not sudah))
    out.append((f"Ke kalangan adu ayam ({KALANGAN[kota]['tempat']})", "kalangan", True))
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
    kota = st.get("city") if st.get("city") in KALANGAN else "desa"
    dijual = jual_di(kota)
    penjual = "Pak Darmo" if kota == "desa" else KALANGAN[kota]["lawan"][0]["pemilik"]
    opts = [(f"{j['nama']} - {rupiah(j['harga'])} (kekuatan {j['kuat']})", j["id"], st["money"] >= j["harga"])
            for j in dijual] + [("Batal", None)]

    def pick(v):
        if not v:
            return
        nama = NAMA_AYAM[(st["day"] + len(v)) % len(NAMA_AYAM)]
        beli(st, v, nama)
        scene.sfx.play("coin")
        scene.say([(penjual, "[senyum]Pilihan bagus! Jago yang ini galak tapi nurut sama yang ngasih makan."),
                   (penjual, f"Mau dikasih nama apa? ...{nama}? Wah, cocok!"),
                   ("", f"{nama} kini ikut ke mana pun kamu pergi (bisa dimatikan di Pengaturan). Beri jagung tiap hari di pasar."),
                   ("", "Setiap kota punya kalangan adu ayam. Ayam lain bisa dititipkan di kandang rumah Rejoso.")])
    scene.menu = Menu("BELI AYAM JAGO", opts, pick, lambda: None, [j["ket"] for j in dijual], width=900)


def opsi_rumah(st):
    """Pilihan kandang ayam di menu rumah Rejoso."""
    if not (ayamku(st) or kandang(st)):
        return []
    return [(f"Kandang ayam ({len(kandang(st))} ekor di kandang)", "kandang", True)]


def menu_kandang(scene):
    """Titip ayam yang dibawa ke kandang, atau ambil/tukar ayam dari kandang (hanya satu yang dibawa)."""
    from scenes import Menu
    st = scene.st
    a = ayamku(st)
    kd = kandang(st)
    hari = st["day"]
    opts = []
    if a:
        opts.append((f"Titipkan {a['nama']} di kandang", "titip"))
    for i, k in enumerate(kd):
        aksi = "Tukar dengan" if a else "Bawa"
        opts.append((f"{aksi} {k['nama']} ({nama_jenis(k)}, kekuatan {k['kuat']})", "ambil:%d" % i))
    lapar = [k for k in kd if k.get("pakan") != hari]
    if lapar:
        opts.append((f"Beri jagung semua ayam di kandang ({rupiah(PAKAN * len(lapar))})", "pakan_kandang",
                     st["money"] >= PAKAN * len(lapar)))
    opts.append(("Batal", None))
    info = ["Ayam yang dibawa: " + (f"{a['nama']} (kekuatan {a['kuat']})" if a else "tidak ada"),
            "Hanya satu ayam yang bisa dibawa merantau. Yang lain aman di kandang rumah."]

    def pick(v):
        if v == "titip":
            kd.append(st.pop("ayam"))
            st["ayam"] = None
            scene.toast(f"{a['nama']} masuk kandang. Ibu yang bantu jaga.")
        elif v and v.startswith("ambil:"):
            k = kd.pop(int(v.split(":")[1]))
            if a:
                kd.append(a)
            st["ayam"] = k
            scene.toast(f"{k['nama']} ikut denganmu" + (f", {a['nama']} istirahat di kandang." if a else "."))
        elif v == "pakan_kandang":
            for k in lapar:
                st["money"] -= PAKAN
                k["pakan"] = hari
                k["kuat"] = min(KUAT_MAX, k["kuat"] + 1)
            scene.toast(f"{len(lapar)} ayam di kandang makan jagung. Kekuatan masing-masing +1.")
    scene.menu = Menu("KANDANG AYAM", opts, pick, lambda: None, info, width=1000)


def nama_jenis(a):
    return next((j["nama"] for j in JENIS if j["id"] == a.get("jenis")), "Ayam")


def di_kalangan(scene):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    f["ayam_kenal"] = True
    kota = st.get("city") if st.get("city") in KALANGAN else "desa"
    K = KALANGAN[kota]
    raja = K["lawan"][-1]
    kunci = "kalangan_kenal" if kota == "desa" else "kalangan_kenal_" + kota
    a = ayamku(st)
    if not f.get(kunci):
        f[kunci] = True
        if raja.get("asep"):
            baris = [("Kang Asep", "[senyum]Lho, orang Rejoso? Saya juga lahir di Rejoso, merantau ke sini dua puluh tahun lalu."),
                     ("Kang Asep", "Orang sini manggil saya Raja Kalangan Nusantara. Tanding persahabatan, tanpa taruhan."),
                     ("Kang Asep", f"Kalahkan dulu {len(K['lawan']) - 1} jagoan di sini. "
                                   "Lalu jadilah juara di SEMUA kalangan lain."),
                     ("Kang Asep", "[ketawa]Baru boleh menantang Raja Brewok, ayam saya. Belum pernah kalah, lho!")]
        else:
            baris = [(raja["pemilik"], f"[senyum]Selamat datang di {K['nama']}! Saya {raja['pemilik']}, raja kalangan sini."),
                     (raja["pemilik"], "Di sini tanding persahabatan. Tidak ada taruhan, hadiahnya kecil dari kas panitia."),
                     (raja["pemilik"], f"Kalahkan dulu {len(K['lawan']) - 1} jagoan di sini, "
                                       f"baru boleh menantang {raja['ayam']}, ayam saya."),
                     ("", "Kabarnya raja terakhir, Kang Asep, ada di Kalangan Balikpapan.")]
        scene.say(baris, lambda: di_kalangan(scene))
        return
    lw, i = lawan_berikut(st, kota)
    n = len(K["lawan"])
    juara = i >= n
    opts = []
    kunci_asep = lw.get("asep") and not juara and not boleh_asep(st)
    if a:
        siap = st["energy"] >= ENERGI_TANDING
        if juara:
            opts.append((f"Tanding ulang lawan {raja['pemilik']} (latihan, tanpa hadiah)", "ulang", siap))
        else:
            label = ("TANTANG RAJA KALANGAN: " if lw.get("raja") else "Tanding: ") + \
                f"{lw['ayam']} milik {lw['pemilik']} (kekuatan {lw['kuat']})"
            opts.append((label, "tanding", siap and not kunci_asep))
    opts.append(("Batal", None))
    if juara:
        status = f"Kamu sudah Raja {K['nama']}!"
    else:
        status = f"Jagoan dikalahkan: {min(i, n - 1)}/{n - 1}" + (f" - giliran {raja['pemilik']}!" if i >= n - 1 else "")
    info = [f"Ayammu: {a['nama']}  kekuatan {a['kuat']}/{KUAT_MAX}  (menang {a['menang']}, kalah {a['kalah']})"
            if a else "Kamu belum membawa ayam jago. Beli dulu, atau ambil dari kandang rumah Rejoso.",
            f"Butuh {ENERGI_TANDING} energi. " + status]
    if kunci_asep:
        kurang = [KALANGAN[k]["nama"].replace("Kalangan ", "") for k in KOTA_URUT
                  if k != "balikpapan" and k not in juara_kota(st)]
        info.append("Kang Asep menunggu juara semua kalangan. Belum: " + ", ".join(kurang))
    info.append(f"Gelar raja: {len(juara_kota(st))}/{len(KOTA_URUT)} kalangan")

    def pick(v):
        if v in ("tanding", "ulang"):
            mulai(scene, raja if v == "ulang" else lw, v == "ulang")
    scene.menu = Menu(K["nama"].upper().replace("KALANGAN", "KALANGAN AYAM"), opts, pick, lambda: None, info,
                      width=1000)


def mulai(scene, lw, ulang=False):
    st = scene.st
    st["energy"] = max(0, st["energy"] - ENERGI_TANDING)
    g = scene.game
    kota = st.get("city") if st.get("city") in KALANGAN else "desa"
    g.change(AduAyamScene(g, st["ayam"], lw, lambda r: selesai(scene, lw, r, ulang),
                          KALANGAN[kota]["nama"].upper()))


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
        hadiah = 0 if ulang else lw["hadiah"]              # tanding ulang = latihan: tanpa uang & reputasi
        st["money"] += hadiah
        st["rep"] += 0 if ulang else 1
        kota = st.get("city") if st.get("city") in KALANGAN else "desa"
        if not ulang:
            k = f.setdefault("kalangan_kota", {})
            menang_kota(st, kota)
            k[kota] = k.get(kota, 0) + 1
            if kota == "desa":
                f["kalangan_menang"] = k[kota]
        if lw.get("asep") and not ulang and not f.get("raja_nusantara"):
            f["raja_nusantara"] = True
            f["raja_kalangan"] = True
            st["rep"] += 5
            from scenes import DialogScene
            g.change(DialogScene(g, [
                ("pasar", "", "Raja Brewok mundur, lalu lari ke pelukan Kang Asep. Penonton terdiam... lalu bersorak.",
                 {"tokoh": ["Kang Asep", "{N}", "Pak Darmo", "Cak Mat"], "suasana": "senang", "mood": {"Kang Asep": "takut"}}),
                ("pasar", "Kang Asep", "[kaget]Raja Brewok... kalah? Dua puluh tahun saya di kalangan, baru sekarang!"),
                ("pasar", "Kang Asep", f"[ketawa]Hahaha! Hebat! Anak Rejoso juga! Mulai hari ini, kamu dan {a['nama']} "
                                       "Raja Kalangan Nusantara!",
                 {"tokoh": ["Kang Asep", "{N}", "Pak Darmo", "Cak Mat"], "suasana": "senang"}),
                ("pasar", "", f"Hadiah {rupiah(hadiah)} dari kas panitia. Reputasi +6. Namamu jadi buah bibir se-Nusantara.")],
                lambda: g.change(CityScene(g))))
            return
        if lw.get("raja") and not ulang:
            st["rep"] += 2
            scene.result("RAJA KALANGAN!", [f"{a['nama']} mengalahkan {lw['ayam']} milik {lw['pemilik']}!",
                                            f"Kamu kini Raja {KALANGAN[kota]['nama']}. Hadiah {rupiah(hadiah)}. Reputasi +3.",
                                            f"Gelar raja: {len(juara_kota(st))}/{len(KOTA_URUT)}. "
                                            "Raja terakhir, Kang Asep, menunggu di Balikpapan."])
            return
        scene.result("MENANG!", [f"{a['nama']} mengalahkan {lw['ayam']} milik {lw['pemilik']}!",
                                 "Tanding latihan: tanpa hadiah." if ulang else
                                 f"Hadiah kecil dari panitia {rupiah(hadiah)}. Reputasi +1."])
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

    def __init__(self, game, ayam, lawan, done, spanduk="KALANGAN REJOSO"):
        super().__init__(game)
        self.done = done
        self.spanduk = spanduk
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
        pintar = min(1.3, b.kuat / 26)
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
        text(scr, self.spanduk, 160 * S, 51 * S, 30, (250, 236, 190), "center", shadow=False)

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
    tx, ty = jejak[0] if len(jejak) > 12 else (scene.x - 10, scene.y + 2)
    # posisi ayam mengejar titik jejak dengan halus (bukan melompat dari titik ke titik)
    sx, sy = scene.__dict__.get("_ayam_xy") or (tx, ty)
    if math.hypot(tx - sx, ty - sy) > 160:                   # pindah lokasi/teleport: langsung di belakang pemain
        sx, sy = tx, ty
    nx, ny = sx + (tx - sx) * 0.16, sy + (ty - sy) * 0.16
    laju = math.hypot(nx - sx, ny - sy)
    scene._ayam_xy = (nx, ny)
    d = scene.__dict__.get("_ayam_d", 1)
    if abs(nx - sx) > 0.12:                                  # hadap berubah hanya kalau benar-benar bergerak ke samping
        d = 1 if nx > sx else -1
    elif laju < 0.05 and abs(scene.x - nx) > 6:              # diam: menoleh ke arah pemain
        d = 1 if scene.x > nx else -1
    scene._ayam_d = d
    fase = scene.__dict__.get("_ayam_fase", 0.0) + laju * 0.55
    scene._ayam_fase = fase
    if laju > 2.0:
        pose = "lari"
    elif laju > 0.18:
        pose = "jalan"
    else:
        pose = "patuk" if (scene.t // 40) % 4 == 0 else "diam"
    x, y = nx, ny
    return (y * F, lambda: gambar_ayam(view, x * F - cx, y * F - cy, 2.0, tuple(a["warna"]), tuple(a["ekor"]), d,
                                       pose, scene.t, fase=fase))


# ================================================================== kandang di samping rumah & ayam khas tiap kota
def _kawanan(scene, kunci, n, kotak, rng):
    """Keadaan ayam-ayam yang mondar-mandir di dalam kotak (x0, y0, x1, y1) piksel dunia. Disimpan di scene."""
    semua = scene.__dict__.setdefault("_kawanan", {})
    kw = semua.get(kunci)
    x0, y0, x1, y1 = kotak
    if kw is None or len(kw) != n:
        kw = [{"x": rng.uniform(x0, x1), "y": rng.uniform(y0, y1), "tx": None, "ty": None, "d": rng.choice((1, -1)),
               "fase": 0.0, "tunggu": rng.randint(0, 120), "pose": "diam", "kokok": 0} for _ in range(n)]
        semua[kunci] = kw
    for a in kw:
        if a["tx"] is None:
            a["tunggu"] -= 1
            a["pose"] = "patuk" if (a["tunggu"] // 25) % 3 == 0 else "diam"
            if a["tunggu"] <= 0:
                a["tx"], a["ty"] = random.uniform(x0, x1), random.uniform(y0, y1)
            if a["kokok"] > 0:
                a["kokok"] -= 1
                a["pose"] = "kepak" if a["kokok"] > 70 else "diam"
            elif random.random() < 0.0012:
                a["kokok"] = 110
            continue
        dx, dy = a["tx"] - a["x"], a["ty"] - a["y"]
        jr = math.hypot(dx, dy)
        laju = 1.1
        if jr <= laju:
            a["x"], a["y"], a["tx"] = a["tx"], a["ty"], None
            a["tunggu"] = random.randint(60, 220)
            continue
        a["x"] += dx / jr * laju
        a["y"] += dy / jr * laju
        if abs(dx) > 2:
            a["d"] = 1 if dx > 0 else -1
        a["fase"] += laju * 0.3
        a["pose"] = "jalan"
    return kw


def _gambar_kawanan(view, kw, daftar, cx, cy, t, out, s=2.0):
    for a, (warna, ekor) in zip(kw, daftar):
        def gb(a=a, warna=warna, ekor=ekor):
            gambar_ayam(view, a["x"] - cx, a["y"] - cy, s, warna, ekor, a["d"], a["pose"], t, fase=a["fase"])
            if a["kokok"] > 40:
                from engine import text
                text(view, "Kukuruyuk!", int(a["x"] - cx), int(a["y"] - cy - 44), 18, (255, 240, 200), "center")
        out.append((a["y"], gb))


KANDANG_W, KANDANG_H = 170, 66


def _pagar(view, x, y, w, h, t, depan):
    """Pagar bambu kandang. depan=False: sisi belakang + rumah ayam; depan=True: sisi depan (menutupi kaki ayam)."""
    bambu, gelap = (196, 168, 96), (120, 96, 48)
    if not depan:
        pygame.draw.rect(view, (150, 120, 70), (x, y, w, h))                   # tanah kandang
        for i in range(14):                                                   # jerami & jagung
            px = x + 8 + (i * 37) % (w - 16)
            py = y + 8 + (i * 23) % (h - 14)
            pygame.draw.line(view, (214, 190, 110), (px, py), (px + 6, py + 2), 2)
        pygame.draw.circle(view, (240, 200, 60), (x + w - 30, y + h - 18), 2)
        pygame.draw.circle(view, (240, 200, 60), (x + w - 24, y + h - 14), 2)
        # rumah ayam (kotak panggung beratap rumbia) di pojok kiri belakang
        hx, hy = x + 6, y - 46
        pygame.draw.rect(view, (40, 28, 18), (hx - 1, hy + 13, 58, 36))
        pygame.draw.rect(view, (150, 104, 60), (hx, hy + 14, 56, 34))
        for k in range(hx + 6, hx + 56, 8):
            pygame.draw.line(view, (120, 82, 46), (k, hy + 14), (k, hy + 47))
        pygame.draw.rect(view, (30, 20, 14), (hx + 20, hy + 26, 16, 22), border_top_left_radius=8, border_top_right_radius=8)
        pygame.draw.polygon(view, (40, 28, 18), [(hx - 8, hy + 16), (hx + 28, hy - 4), (hx + 64, hy + 16)])
        pygame.draw.polygon(view, (176, 140, 70), [(hx - 5, hy + 14), (hx + 28, hy - 1), (hx + 61, hy + 14)])
        for k in range(6):
            pygame.draw.line(view, (140, 108, 50), (hx + 4 + k * 10, hy + 13), (hx + 14 + k * 8, hy + 3))
        pygame.draw.line(view, gelap, (hx + 36, hy + 48), (hx + 50, hy + 60), 3)           # tangga
        # pagar belakang
        pygame.draw.line(view, gelap, (x, y), (x + w, y), 4)
        pygame.draw.line(view, bambu, (x, y - 1), (x + w, y - 1), 2)
        return
    yb = y + h
    for k in range(x, x + w + 1, 12):                                         # tiang depan & samping
        pygame.draw.line(view, gelap, (k, yb - 22), (k, yb), 4)
        pygame.draw.line(view, bambu, (k, yb - 22), (k, yb), 2)
    for yy in (yb - 18, yb - 8):
        pygame.draw.line(view, gelap, (x, yy), (x + w, yy), 4)
        pygame.draw.line(view, bambu, (x, yy - 1), (x + w, yy - 1), 2)
    for sx in (x, x + w):
        pygame.draw.line(view, gelap, (sx, y), (sx, yb), 4)
        pygame.draw.line(view, bambu, (sx, y), (sx, yb), 2)
    # tempat minum & papan nama
    pygame.draw.rect(view, (70, 110, 150), (x + w - 46, yb - 30, 20, 8), border_radius=3)


def hiasan(scene, view, cx, cy, F):
    """Item gambar (y, fungsi) untuk kandang ayam di samping Rumah Keluarga Rejoso dan ayam khas di tiap kota."""
    import hdworld as hw
    st = scene.st
    out = []
    t = scene.t
    for b in scene.isl.buildings:
        bid = b["b"].get("id")
        kota = b["city"]
        if bid == "rumah" and kota == "desa":
            x = b["x"] * hw.TS + 150                       # di halaman rumput seberang jalan depan rumah
            y = (b["y"] + b["h"]) * hw.TS + 164
            if x > cx + hw.VW + 60 or x + KANDANG_W < cx - 60 or y > cy + hw.VH + 80 or y + KANDANG_H < cy - 80:
                continue
            kd = kandang(st)[:5]
            if kd:
                daftar = [(tuple(k["warna"]), tuple(k["ekor"])) for k in kd]
            else:                                          # kandang kosong: ayam kampung piaraan Ibu
                daftar = [((176, 92, 48), (40, 60, 44)), ((210, 190, 160), (120, 90, 60))]
            kw = _kawanan(scene, "kandang%d" % len(daftar),
                          len(daftar), (x + 70, y + 26, x + KANDANG_W - 16, y + KANDANG_H - 6), random.Random(1))
            px, py = x - cx, y - cy
            out.append((y, lambda px=px, py=py: _pagar(view, px, py, KANDANG_W, KANDANG_H, t, False)))
            _gambar_kawanan(view, kw, daftar, cx, cy, t, out)
            out.append((y + KANDANG_H + 1, lambda px=px, py=py: _pagar(view, px, py, KANDANG_W, KANDANG_H, t, True)))
        elif b["type"] == "warung" and kota in KALANGAN and kota != "desa":
            j = jual_di(kota)[0]
            x = b["x"] * hw.TS - 90
            y = (b["y"] + b["h"]) * hw.TS + 10
            if x > cx + hw.VW + 60 or x + 120 < cx - 60 or y > cy + hw.VH + 80 or y + 40 < cy - 80:
                continue
            daftar = [(j["warna"], j["ekor"])] * 2
            kw = _kawanan(scene, "kota_" + kota, 2, (x, y, x + 110, y + 30), random.Random(hash(kota) & 255))
            _gambar_kawanan(view, kw, daftar, cx, cy, t, out)
    return out
