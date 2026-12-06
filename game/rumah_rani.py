"""Rumah Rani di Bandung (tokoh cewek: Rumah Reza, lewat gender.tx). Bisa didatangi selama masih pacaran:
ngobrol (sekali sehari), bawakan martabak, ajak dugem langsung dari rumahnya. Mamanya menilai pacar anaknya
dari isi dompet. Setelah putus / lewat Bab 3, rumahnya tertutup untukmu."""
import random

from engine import rupiah

MARTABAK = 50000
OBROL = [
    [("Rani", "[ketawa]Eh, kamu dateng! Masuk, masuk. Mama lagi nonton sinetron."),
     ("Mama Rani", "[senyum]Oh, ini pacarnya Rani. Kerja di mana, Nak? Gajinya berapa?"),
     ("{N}", "(Pertanyaan kedua langsung soal gaji.)"),
     ("Rani", "[ketawa]Mah, ih! Udah, ke teras aja yuk.")],
    [("Rani", "Lihat deh, temenku dilamar pakai cincin berlian. Di rooftop. Ada violinnya."),
     ("Rani", "[ketawa]Aku sih nggak minta apa-apa. Cuma ya... jangan malu-maluin aja nanti."),
     ("{N}", "(Nggak minta apa-apa, katanya.)")],
    [("Mama Rani", "Nak, Rani ini dari kecil nggak pernah susah. Papanya selalu kasih yang terbaik."),
     ("Mama Rani", "[senyum]Tante cuma mau anak Tante tetap hidup enak. Kamu ngerti maksud Tante, kan?"),
     ("{N}", "[sedih]...Ngerti, Tante.")],
    [("Rani", "[sedih]Kadang aku capek, tahu. Semua orang nuntut aku nikah sama orang mapan."),
     ("Rani", "[sedih]Kamu baik. Tapi aku takut, kalau sama kamu, aku harus hidup kayak Mamamu."),
     ("{N}", "(Untuk pertama kalinya, Rani terdengar jujur. Dan itu lebih sakit dari semua permintaannya.)")],
]


def pacaran(st):
    f = st["flags"]
    return st.get("mq", 0) in (9, 10) and not f.get("rani_putus")


def at_rumah(scene, b):
    from scenes import Menu
    import saga
    st = scene.st
    f = st["flags"]
    if f.get("rani_putus") or st.get("mq", 0) >= 11:
        scene.say([("", "Pagar rumah bercat pink itu terkunci. Mobil baru terparkir di garasi."),
                   ("Satpam", "Cari Mbak Rani? Lagi keluar sama pacarnya, Mas. Yang bawa mobil itu."),
                   ("{N}", "(Bukan rumahku lagi untuk diketuk.)")])
        return
    if st.get("mq", 0) < 9:
        scene.say([("", "Rumah bercat pink dengan pagar tinggi. Kata tetangga, ini rumah keluarga Rani."),
                   ("{N}", "(Nanti saja, kalau sudah janjian.)")])
        return
    if st["slot"] >= 3:
        scene.say([("Mama Rani", "[marah](dari balik pintu) Sudah malam, Nak! Rani sudah tidur. Besok lagi!")])
        return
    r_ = saga.rel(st)
    hari = str(st["day"])
    opts = [("Ngobrol dengan Rani", "ngobrol", not f.get("rani_rumah_" + hari)),
            (f"Bawakan martabak untuk Rani & Mamanya ({rupiah(MARTABAK)})", "martabak",
             st["money"] >= MARTABAK and not f.get("rani_martabak_" + hari))]
    if saga.bisa_ajak_dugem(st):
        opts.append((f"Ajak Rani dugem malam ini (kamu bayar, mulai {rupiah(saga.DUGEM_BIAYA)})", "dugem"))
    opts.append(("Pulang", "no"))

    def pick(v):
        if v == "ngobrol":
            f["rani_rumah_" + hari] = True
            k = f.get("rani_rumah_n", 0)
            f["rani_rumah_n"] = k + 1
            r_["rani"] = min(100, r_.get("rani", 45) + 3)
            scene.say(OBROL[k % len(OBROL)] + [("", "Hati Rani +3.")])
        elif v == "martabak":
            f["rani_martabak_" + hari] = True
            st["money"] -= MARTABAK
            r_["rani"] = min(100, r_.get("rani", 45) + 6)
            scene.sfx.play("coin")
            scene.say([("Mama Rani", random.choice(["[senyum]Wah, martabak! Yang telur atau manis? Dua-duanya? Nah, gitu dong.",
                                                    "[senyum]Martabak kok cuma satu kotak? Ya sudah, makasih ya, Nak."])),
                       ("Rani", "[ketawa]Makasih, Sayang! Mama jadi baik deh sama kamu. Lima menit."),
                       ("", f"Uang -{rupiah(MARTABAK)}. Hati Rani +6.")])
        elif v == "dugem":
            saga.ajak_dugem(scene)
    nama = b.get("name") or b.get("b", {}).get("name", "Rumah Rani")
    scene.menu = Menu(nama.upper(), opts, pick, lambda: None,
                      [f"Hati Rani {r_.get('rani', 45)}/100. Mamanya memperhatikan sepatumu dari atas sampai bawah."])
