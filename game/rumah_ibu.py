"""Rumah Keluarga di Rejoso bisa diperbaiki & diisi sedikit demi sedikit dari gaji merantau:
tambal atap, kasur baru, TV untuk Ibu, kulkas, kebun sayur. Tiap perbaikan punya manfaat kecil dan
terlihat di dalam rumah. Kalau semuanya sudah, Pak Kades menawari pulang membangun desa (ending "desa")."""
import math

import pygame

from engine import rupiah

PERBAIKAN = [
    # id, nama menu, harga, kalimat Ibu sesudahnya, manfaat (ditampilkan di menu)
    ("atap", "Tambal atap yang bocor", 1500000,
     "[nangis]Ya Allah, Nak... Ibu nggak perlu taruh ember tiap hujan lagi. Malam ini Ibu bisa tidur nyenyak.",
     "Ibu tidak lagi menadah bocor. Reputasi +2."),
    ("kasur", "Kasur baru yang empuk", 700000,
     "[senyum]Kasur lama itu sudah kempes sejak Bapak masih di rumah. Ini empuk sekali!",
     "Tidur di rumah memulihkan lelah lebih banyak."),
    ("tv", "TV untuk Ibu & Dinda", 1800000,
     "[ketawa]TV baru! Dinda, sini! Sekarang Ibu nggak perlu numpang nonton sinetron di rumah Bu RT.",
     "Ibu & Dinda senang. Reputasi +1."),
    ("kulkas", "Kulkas kecil", 2000000,
     "[senyum]Sayurnya bisa awet seminggu. Ibu bisa bikin bekal buat kamu tiap pulang.",
     "Ambil bekal Ibu dari kulkas: energi +20, sekali sehari."),
    ("kebun", "Kebun sayur di belakang rumah", 400000,
     "[senyum]Cabai, kangkung, tomat. Nanti Ibu jual sebagian ke pasar. Lumayan buat jajan Dinda.",
     "Petik sayur tiap 3 hari, jual ke pasar Rp 60.000."),
]
HARGA = {p[0]: p[2] for p in PERBAIKAN}
BEKAL_ENERGI = 20
JUAL_SAYUR = 60000


def punya(st, pid):
    return bool(st["flags"].get("ibu_" + pid))


def jumlah(st):
    return sum(1 for p in PERBAIKAN if punya(st, p[0]))


def lengkap(st):
    return jumlah(st) == len(PERBAIKAN)


def opsi_rumah(st):
    """Opsi tambahan di menu RUMAH."""
    f = st["flags"]
    out = []
    if jumlah(st) < len(PERBAIKAN):
        out.append((f"Perbaiki & isi rumah ({jumlah(st)}/{len(PERBAIKAN)})", "ibu_perbaiki"))
    if punya(st, "kulkas") and f.get("ibu_bekal_day") != st["day"]:
        out.append((f"Ambil bekal Ibu dari kulkas (energi +{BEKAL_ENERGI})", "ibu_bekal"))
    if punya(st, "kebun"):
        siap = st["day"] - f.get("ibu_kebun_day", -99) >= 3
        out.append(("Petik sayur di kebun" + ("" if siap else " (belum berbuah)"), "ibu_kebun", siap))
    return out


def pilih(scene, v):
    """Kembalikan True kalau v ditangani di sini."""
    st = scene.st
    f = st["flags"]
    if v == "ibu_perbaiki":
        menu_perbaiki(scene)
    elif v == "ibu_bekal":
        f["ibu_bekal_day"] = st["day"]
        st["energy"] = min(100, st["energy"] + BEKAL_ENERGI)
        scene.say([("Ibu", "[senyum]Ini nasi, telur balado, sama sambal teri. Dihabiskan, ya. Jangan beli jajan di jalan."),
                   ("", f"Energi +{BEKAL_ENERGI}.")])
    elif v == "ibu_kebun":
        f["ibu_kebun_day"] = st["day"]
        f["ibu_kebun_n"] = f.get("ibu_kebun_n", 0) + 1
        st["money"] += JUAL_SAYUR
        scene.sfx.play("coin")
        scene.say([("", "Kamu memetik cabai, kangkung, dan tomat bersama Dinda. Bu Sum dari pasar langsung memborong."),
                   ("Dinda", "[ketawa]Kak, cabainya pedes banget! Dinda kena matanya!"),
                   ("", f"Uang +{rupiah(JUAL_SAYUR)}.")])
    else:
        return False
    return True


def menu_perbaiki(scene):
    from scenes import Menu
    st = scene.st
    opts = []
    for pid, nama, harga, _, manfaat in PERBAIKAN:
        if not punya(st, pid):
            opts.append((f"{nama} ({rupiah(harga)})", pid, st["money"] >= harga))
    opts.append(("Batal", "no"))

    def pick(v):
        p = next((p for p in PERBAIKAN if p[0] == v), None)
        if p is None:
            return
        pid, nama, harga, kata, manfaat = p
        st["money"] -= harga
        st["flags"]["ibu_" + pid] = True
        if pid == "atap":
            st["rep"] += 2
        elif pid == "tv":
            st["rep"] += 1
        scene.sfx.play("coin")
        lines = [("", f"{nama}: selesai. Tukang dari desa sebelah mengerjakannya dalam sehari."),
                 ("Ibu", kata), ("", manfaat)]
        if lengkap(st):
            lines += [("Ibu", "[nangis]Rumah ini sekarang rasanya kayak rumah baru, Nak. Bapakmu pasti malu lihatnya."),
                      ("", "Rumah Ibu lengkap! Kabarnya sampai ke Balai Desa. Pak Kades ingin bicara denganmu.")]
        scene.say(lines)
    info = [f"Uang: {rupiah(st['money'])}"] + [f"- {p[1]}: {p[4]}" for p in PERBAIKAN if not punya(st, p[0])][:3]
    scene.menu = Menu("PERBAIKI RUMAH IBU", opts, pick, lambda: None, info)


def tidur(st):
    """Dipanggil sesudah tidur di rumah. Kasur baru: lelah turun 1 lagi."""
    f = st["flags"]
    if punya(st, "kasur") and f.get("lelah", 0) > 0:
        f["lelah"] -= 1
    return ["Kasur baru empuk sekali. Badanmu benar-benar segar."] if punya(st, "kasur") else []


def ngobrol(st):
    """Baris tambahan saat ngobrol dengan Ibu."""
    if not punya(st, "atap"):
        return []
    import random
    pil = [("Ibu", "[senyum]Semalam hujan deras. Ibu sampai lupa, sekarang atapnya nggak bocor lagi.")]
    if punya(st, "tv"):
        pil.append(("Dinda", "[ketawa]Kak, tadi malam Ibu nangis nonton sinetron. Padahal katanya nggak suka!"))
    if punya(st, "kebun"):
        pil.append(("Ibu", "[senyum]Tomat di kebun mulai merah. Bu Sum sudah pesan dua kilo."))
    return [random.choice(pil)]


def gambar(low, st, t, night):
    """Gambar isi rumah di latar 320x180 interior Rumah Keluarga."""
    if not punya(st, "atap"):                   # ember menadah bocor
        x, y = 232, 128
        pygame.draw.polygon(low, (70, 110, 160), [(x - 7, y - 9), (x + 7, y - 9), (x + 5, y), (x - 5, y)])
        pygame.draw.line(low, (40, 60, 90), (x - 7, y - 9), (x + 7, y - 9))
        pygame.draw.arc(low, (40, 60, 90), (x - 6, y - 15, 12, 10), 0, math.pi)
        k = (t * 2) % 90
        pygame.draw.rect(low, (150, 190, 230), (x, 28 + k, 1, 3))
        pygame.draw.circle(low, (110, 82, 60), (x, 27), 5)          # noda bocor di plafon
    if punya(st, "kulkas"):
        x, y = 146, 66
        pygame.draw.rect(low, (40, 40, 48), (x - 1, y - 1, 24, 60))
        pygame.draw.rect(low, (226, 232, 236), (x, y, 22, 58))
        pygame.draw.line(low, (150, 160, 170), (x, y + 20), (x + 21, y + 20))
        pygame.draw.rect(low, (130, 140, 150), (x + 17, y + 6, 2, 9))
        pygame.draw.rect(low, (130, 140, 150), (x + 17, y + 25, 2, 14))
        pygame.draw.rect(low, (230, 80, 80), (x + 4, y + 28, 5, 5))           # magnet
        pygame.draw.rect(low, (250, 210, 70), (x + 9, y + 34, 5, 4))
    if punya(st, "tv"):
        x, y = 190, 104
        pygame.draw.rect(low, (40, 26, 18), (x - 1, y - 1, 42, 22))
        pygame.draw.rect(low, (120, 80, 50), (x, y, 40, 20))                  # bufet
        pygame.draw.line(low, (90, 60, 36), (x + 20, y + 2), (x + 20, y + 18))
        pygame.draw.rect(low, (20, 20, 24), (x + 5, y - 22, 30, 21))
        warna = [(90, 160, 220), (220, 150, 80), (120, 200, 120)][(t // 50) % 3]
        pygame.draw.rect(low, warna, (x + 7, y - 20, 26, 16))
        pygame.draw.rect(low, (250, 250, 250), (x + 12, y - 15, 6, 6))
        pygame.draw.rect(low, (30, 30, 34), (x + 17, y - 1, 6, 1))
    if punya(st, "kebun"):                    # pot cabai di depan jendela
        for i, x in enumerate((48, 64)):
            pygame.draw.rect(low, (170, 90, 60), (x - 5, 66, 10, 7))
            pygame.draw.line(low, (60, 130, 60), (x, 66), (x, 58), 2)
            pygame.draw.circle(low, (70, 150, 70), (x - 3, 59), 3)
            pygame.draw.circle(low, (70, 150, 70), (x + 3, 61), 3)
            pygame.draw.rect(low, (220, 40, 40), (x + (2 if i else -2), 62, 2, 3))
    if punya(st, "kasur"):                    # kasur baru digulung bersandar di dinding
        pygame.draw.rect(low, (60, 40, 60), (278, 96, 22, 28), border_radius=4)
        pygame.draw.rect(low, (180, 140, 200), (279, 97, 20, 26), border_radius=4)
        for yy in range(101, 122, 5):
            pygame.draw.line(low, (150, 110, 170), (280, yy), (297, yy))


def epilog(st):
    if not jumlah(st):
        return []
    if lengkap(st):
        return [("rumah", "Ibu", "[senyum]Rumah gedek ini sekarang beratap rapat, ada TV, kulkas, dan kebun cabai. "
                 "Ibu nggak pernah malu lagi kalau ada tamu.")]
    return [("rumah", "", "Rumah Ibu di Rejoso sedikit demi sedikit kamu perbaiki dari gaji merantau. Ibu menyimpan semua notanya.")]


# ================================================================== ending baru: Pulang Membangun Rejoso
def bisa_ending(st):
    f = st["flags"]
    return (lengkap(st) and f.get("bab2") and st.get("debt", 0) <= 0 and st.get("rep", 0) >= 12
            and st.get("mq", 0) >= 11 and not f.get("rumah_jadi") and not f.get("desa_tolak_day") == st["day"])


def at_balai(scene):
    """Dipanggil dari Balai Desa. Kembalikan True kalau tawaran Pak Kades ditampilkan."""
    st = scene.st
    if not bisa_ending(st):
        return False
    import saga

    def pick(v):
        if v == "terima":
            saga.ending(scene, "desa")
        elif v == "kades":
            import kades
            kades.tawaran(scene)
        else:
            st["flags"]["desa_tolak_day"] = st["day"]
            import kades
            kades.data(st)["tolak_hari"] = st["day"]         # hari ini juga tidak ditawari Pilkades lagi
            scene.say([("Pak Kades", "[senyum]Nggak apa-apa. Tawaran Bapak tidak ada kedaluwarsanya. Pintu balai ini selalu terbuka.")])
    scene.say([("Pak Kades", "{N}! Bapak lihat rumah ibumu. Atap baru, kebun cabai, sampai Bu RT iri."),
               ("Pak Kades", "Desa ini butuh anak muda yang sudah lihat dunia luar dan masih mau pulang."),
               ("Pak Kades", "Desa dapat dana BUMDes. Bapak mau kamu yang pegang: koperasi tani, gudang cabai, internet desa."),
               ("Pak Kades", "Gajinya tidak sebesar di kota. Tapi kamu tidur di rumah sendiri, makan masakan ibumu."),
               ("{N}", "(Pulang untuk selamanya. Kali ini bukan karena kalah.)")],
              lambda: saga._menu(scene, "TAWARAN PAK KADES", [
                  ("Terima: pulang dan bangun Desa Rejoso (ENDING)", "terima")] + _opsi_kades(st) + [
                  ("Belum sekarang, masih ada urusan di rantau", "tunda")], pick,
                  ["Memilih pulang akan menamatkan cerita."]))
    return True


def _opsi_kades(st):
    import kades
    return [("Bapak pensiun? Saya mau nyalon Kepala Desa saja", "kades")] if kades.bisa_daftar(st) else []


END_TEXT = [
    ("balai", "", "Sebulan kemudian, papan baru dipasang di depan Balai Desa: BUMDES REJOSO MAKMUR.",
     {"tokoh": ["Pak Kades", "{N}"], "suasana": "senang"}),
    ("balai", "Pak Kades", "[ketawa]Ketua BUMDes termuda se-kabupaten! Jangan bikin Bapak malu, ya."),
    ("pasar", "", "Cabai petani Rejoso tidak lagi dijual murah ke tengkulak. Gudang desa menampung, koperasi menjual langsung ke kota.",
     {"tokoh": ["Ibu", "{N}"], "suasana": "senang"}),
    ("pasar", "Ibu", "[senyum]Bu Sum bilang, sekarang harga cabai Rejoso yang nentuin pasar. Anak Ibu yang bikin."),
    ("warung", "", "Kamu pasang internet di balai desa. Anak-anak belajar di sana tiap sore. Dinda yang mengajari mereka.",
     {"tokoh": ["Dinda", "{N}"], "suasana": "senang"}),
    ("warung", "Dinda", "[ketawa]Kak, tiga anak kelas enam minta diajari bikin video. Katanya mau jualan keripik online!"),
    ("desa", "", "Dua tahun kemudian, pemuda Rejoso yang merantau mulai pulang satu per satu. Ada pekerjaan di desa sendiri.",
     {"tokoh": ["{N}", "Ibu", "Dinda"], "suasana": "senang"}),
    ("desa", "{N}", "[senyum](Dulu aku pergi karena di sini tidak ada apa-apa. Sekarang aku pulang untuk membuat sesuatu.)"),
    ("rumah", "Ibu", "[senyum]Nak, dulu Ibu takut kamu nggak pulang. Ternyata kamu pulang bawa satu desa.",
     {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
    ("rumah", "", "Malam itu hujan deras. Atap rumah Ibu tidak bocor setetes pun.",
     {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
]
BODY = "{N} memperbaiki rumah Ibu, lalu pulang memimpin BUMDes dan menghidupkan Desa Rejoso. Ending membangun desa."
