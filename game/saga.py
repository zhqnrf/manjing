"""Bab 2-5: Sandwich generation. Utang pinjol Bapak, SPP adik, Ibu di pasar,
pacar yang mendesak (Rani), lalu Laras: kedai kue, menikah, membangun rumah, punya anak.

Langkah misi utama melanjutkan story.MAIN (indeks 9 dst).
"""
import random

from engine import rupiah
import world
import story

GAJI = {1: 600000, 2: 750000, 3: 1100000, 4: 1400000}
PINJOL_AWAL = 2500000
BUNGA = 0.01              # per hari
SPP = 250000
SPP_TIAP = 10
NIKAH = 3000000
RUMAH = 8000000
DC_BATAS = 3500000        # utang segini -> debt collector datang ke kos

MAIN2 = [
    ("Bab 2: Beban di Pundak", "Lunasi utang pinjol Bapak (HP: tekan H). Jangan lupa SPP Dinda tiap 10 hari."),
    ("Bab 3: Rani Minta Kepastian", "Temui Rani di Alun-Alun Bandung. Dia ingin bicara serius."),
    ("Bab 3: Hati yang Patah", "Pergi ke Kedai Kue Laras di Bandung. Mungkin secangkir kopi bisa menghibur."),
    ("Bab 4: Laras", "Dekat dengan Laras: ngobrol, bantu kedainya, kencan. (Hati Laras {L}/100)"),
    ("Bab 4: Melamar Laras", "Siapkan biaya nikah " + rupiah(NIKAH) + ", utang harus lunas, lalu lamar Laras di kedai."),
    ("Bab 5: Rumah Impian", "Kumpulkan " + rupiah(RUMAH) + " lalu bangun rumah di Tanah Kavling (Desa Sukamaju)."),
]

LOOKS = {}


def chapter(st):
    return 1 if not st.get("job") else 2


def quest(st):
    i = st.get("mq", 0) - 9
    if 0 <= i < len(MAIN2):
        t, d = MAIN2[i]
        return t, d.replace("{L}", str(st.get("rel", {}).get("laras", 0)))
    return None


def all_main(st):
    """Semua langkah (Bab 1 + Bab 2-5) untuk Buku Catatan."""
    out = list(story.MAIN)
    for t, d in MAIN2:
        out.append((t, d.replace("{L}", str(st.get("rel", {}).get("laras", 0)))))
    return out


def objective(st):
    mq = st.get("mq", 0)
    debt = st.get("debt", 0)
    rel = st.get("rel", {})
    if mq == 9:
        spp = st.get("spp_due", 0) - st["day"]
        extra = f" SPP Dinda {spp} hari lagi." if 0 <= spp <= 3 and not st["flags"].get("spp_lunas") else ""
        return f"Lunasi utang pinjol Bapak: {rupiah(debt)} (bunga 1%/hari). Bayar lewat HP (H).{extra}"
    if mq == 10:
        return "Rani mengajak ketemu di Alun-Alun Bandung."
    if mq == 11:
        return "Hatimu hancur. Jalan-jalan ke Kedai Kue Laras di Bandung."
    if mq == 12:
        return f"Dekat dengan Laras: ngobrol, bantu kedai, kencan. Hati Laras {rel.get('laras', 0)}/100."
    if mq == 13:
        need = []
        if debt > 0:
            need.append(f"lunasi utang {rupiah(debt)}")
        if st["money"] < NIKAH:
            need.append(f"kumpulkan {rupiah(NIKAH)}")
        return ("Lamar Laras di Kedai Kue Laras!" if not need else "Sebelum melamar: " + ", ".join(need) + ".")
    if mq == 14:
        if st["money"] < RUMAH:
            return f"Tabung untuk rumah: {rupiah(st['money'])} / {rupiah(RUMAH)}. Gaji tiap 7 hari + kerja sampingan."
        return "Uang cukup! Bangun rumah di Tanah Kavling, Desa Sukamaju."
    return "Hidup terus berjalan."


def target(st):
    mq = st.get("mq", 0)
    if mq == 9:
        return None
    if mq == 10:
        return ("bandung", "alun", "Temui Rani")
    if mq in (11, 12, 13):
        return ("bandung", "kedai", "Kedai Kue Laras")
    if mq == 14:
        return ("desa", "kavling", "Tanah Kavling")
    return None


# ------------------------------------------------------------------ mulai bab 2
def start(st, company):
    st["mq"] = 9
    st["debt"] = PINJOL_AWAL
    st["salary_day"] = st["day"] + 7
    st["spp_due"] = st["day"] + 5
    st.setdefault("rel", {"rani": 45, "laras": 0})
    st["flags"]["bab2"] = True
    return [
        ("", f"Kamu diterima jadi {company['pos']} di {company['name']}! Gaji {rupiah(GAJI[company['tier']])} tiap 7 hari."),
        ("", "Malamnya, HP berdering. Ibu menelepon sambil menahan tangis."),
        ("Ibu", "Nak... Ibu senang sekali kamu dapat kerja. Tapi... Ibu harus jujur."),
        ("Ibu", "Bapakmu pinjam uang di aplikasi pinjol. Sudah " + rupiah(PINJOL_AWAL) + ". Bunganya naik tiap hari."),
        ("Ibu", "Penagihnya sudah telepon tetangga, ngancam mau datang. Ibu malu, Nak..."),
        ("{N}", "(Gajiku belum turun, utang Bapak sudah segini...)"),
        ("Bapak", "Halah, itu cuma sedikit! Kamu kan sudah kerja di kota. Bayarin lah, anak harus berbakti!"),
        ("Dinda", "Kak, maaf ya... SPP Dinda juga belum dibayar. Dinda pengen bantu, tapi Dinda masih sekolah."),
        ("Rani", "Sayang, selamat ya udah kerja! Berarti tahun ini kita nikah, kan? Aku udah bilang ke keluargaku lho."),
        ("", "BAB 2: BEBAN DI PUNDAK. Tekan H untuk membuka HP: bayar utang, SPP, kirim uang, dan chat."),
    ]


# ------------------------------------------------------------------ hari baru
def new_day(st):
    """Dipanggil tiap pagi setelah bab 2 dimulai."""
    out = []
    f = st["flags"]
    rel = st.setdefault("rel", {"rani": 45, "laras": 0})
    if st.get("debt", 0) > 0:
        bunga = int(st["debt"] * BUNGA) // 1000 * 1000
        st["debt"] += bunga
        out.append(f"Bunga pinjol Bapak bertambah {rupiah(bunga)}. Total utang {rupiah(st['debt'])}.")
    if st["day"] >= st.get("salary_day", 9999):
        g = GAJI[world.COMPANIES[st["job"]]["tier"]]
        st["money"] += g
        st["salary_day"] = st["day"] + 7
        out.append(f"GAJIAN! {rupiah(g)} masuk ke rekening. Gaji berikutnya 7 hari lagi.")
    if st["day"] == st.get("spp_due", 9999):
        if not f.get("spp_lunas"):
            st["rep"] = max(0, st["rep"] - 2)
            out.append("SPP Dinda belum dibayar! Dinda dipanggil wali kelas. Reputasi -2.")
            st.setdefault("events", []).append("spp_telat")
        f["spp_lunas"] = False
        st["spp_due"] = st["day"] + SPP_TIAP
    r = random.random()
    mq = st.get("mq", 0)
    if mq <= 13 and r < 0.28 and not f.get("bapak_today"):
        st.setdefault("events", []).append("bapak_minta")
    elif st.get("debt", 0) > 0 and r < 0.5:
        out.append("Pesan dari nomor tak dikenal: \"BAYAR HUTANG BAPAK ANDA ATAU KAMI DATANG KE RUMAH!\"")
    if st.get("debt", 0) >= DC_BATAS and not f.get("dc_day") == st["day"]:
        st.setdefault("events", []).append("dc")
    if mq in (9, 10) and random.random() < 0.4:
        rel["rani"] = max(0, rel.get("rani", 45) - 3)
        out.append(random.choice([
            "Rani: \"Temenku udah pada nikah semua. Kamu kapan?\"",
            "Rani: \"Mama nanya terus, kapan kamu lamar aku. Resepsinya minimal di gedung ya.\"",
            "Rani: \"Kok kamu kirim uang terus ke keluarga? Buat kita kapan?\"",
        ]))
    if mq == 10 and st["day"] >= f.get("rani_deadline", 999):
        st.setdefault("events", []).append("rani_putus")
    if mq >= 12 and random.random() < 0.35:
        out.append(random.choice([
            "Laras: \"Pagi! Hari ini aku bikin kue lumpur, mampir ya kalau sempat.\"",
            "Laras: \"Semangat kerjanya. Jangan lupa makan, ya.\"",
            "Dinda: \"Kak, Dinda dapat juara 2 di kelas! Makasih udah bayarin SPP.\"",
        ]))
    return out


# ------------------------------------------------------------------ HP
def hp_menu(scene):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    debt = st.get("debt", 0)
    opts = []
    if debt > 0:
        opts.append((f"Bayar pinjol Rp 200.000 (sisa {rupiah(debt)})", "debt200", st["money"] >= 200000))
        opts.append((f"Lunasi semua pinjol {rupiah(debt)}", "debtall", st["money"] >= debt))
    if not f.get("spp_lunas"):
        opts.append((f"Bayar SPP Dinda {rupiah(SPP)} (jatuh tempo hari {st.get('spp_due')})", "spp",
                     st["money"] >= SPP))
    opts.append(("Kirim Rp 100.000 untuk Ibu jualan", "ibu", st["money"] >= 100000))
    mq = st.get("mq", 0)
    if mq in (9, 10) and not f.get("chat_rani_" + str(st["day"])):
        opts.append(("Chat Rani", "rani"))
    if mq >= 12 and not f.get("chat_laras_" + str(st["day"])):
        opts.append(("Chat Laras", "laras"))
    opts.append(("Tutup HP", "no"))
    info = [f"Saldo {rupiah(st['money'])}.  Utang pinjol {rupiah(debt)}.  Gaji berikutnya hari ke-{st.get('salary_day', '-')}."]

    def pick(v):
        rel = st.setdefault("rel", {"rani": 45, "laras": 0})
        if v == "debt200":
            pay_debt(scene, 200000)
        elif v == "debtall":
            pay_debt(scene, debt)
        elif v == "spp":
            st["money"] -= SPP
            f["spp_lunas"] = True
            scene.sfx.play("coin")
            scene.say([("Dinda", "Makasih, Kak! Dinda janji belajar yang rajin. Nanti Dinda yang gantian bantu Kakak.")])
        elif v == "ibu":
            st["money"] -= 100000
            st["rep"] += 1
            scene.sfx.play("coin")
            scene.say([("Ibu", "Ya Allah, Nak... Ibu bisa beli dagangan lagi. Jaga dirimu di sana, ya. (Reputasi +1)")])
        elif v == "rani":
            f["chat_rani_" + str(st["day"])] = True
            rel["rani"] = rel.get("rani", 45) + 2
            scene.say([("Rani", random.choice([
                "Aku lihat cincin bagus di mal, cuma 8 juta. Kode keras ya, Sayang.",
                "Kamu sibuk terus sama urusan bapakmu. Aku kapan diprioritaskan?",
                "Minggu depan temenku resepsi di hotel. Aku mau yang lebih mewah dari itu."]))])
        elif v == "laras":
            f["chat_laras_" + str(st["day"])] = True
            rel["laras"] = min(100, rel.get("laras", 0) + 5)
            scene.say([("Laras", random.choice([
                "Hari ini kedai ramai! Ada pesanan 50 kotak kue buat arisan. (Hati Laras +5)",
                "Aku baca pesanmu sambil senyum-senyum sendiri, lho. (Hati Laras +5)",
                "Nggak apa-apa nggak punya banyak uang. Yang penting jujur dan mau berusaha. (Hati Laras +5)"]))])
            check_progress(scene)
    return Menu("HP", opts, pick, lambda: None, info, width=980)


def pay_debt(scene, amount):
    st = scene.st
    amount = min(amount, st.get("debt", 0))
    st["money"] -= amount
    st["debt"] -= amount
    scene.sfx.play("coin")
    if st["debt"] <= 0:
        st["debt"] = 0
        scene.say([("", "Pembayaran terakhir terkirim. Notifikasi masuk: \"PINJAMAN ANDA LUNAS\"."),
                   ("Ibu", "Alhamdulillah... Nak, Ibu nggak tahu harus ngomong apa. Terima kasih."),
                   ("Bapak", "Ya sudah, memang tugasmu. ...Jangan bilang-bilang tetangga, ya."),
                   ("{N}", "(Bahkan sekarang pun, Bapak tidak minta maaf.)"),
                   ("", "Utang lunas! Reputasi +3.")], lambda: check_progress(scene))
        st["rep"] += 3
    else:
        scene.toast(f"Cicilan {rupiah(amount)} terkirim. Sisa utang {rupiah(st['debt'])}.")


def check_progress(scene):
    st = scene.st
    f = st["flags"]
    rel = st.setdefault("rel", {"rani": 45, "laras": 0})
    if st.get("mq") == 9 and st.get("debt", 1) <= 0:
        st["mq"] = 10
        f["rani_deadline"] = st["day"] + 3
        scene.toast("Misi baru: Rani Minta Kepastian.")
    if st.get("mq") == 12 and rel.get("laras", 0) >= 100:
        st["mq"] = 13
        scene.toast("Laras juga sayang kamu. Misi baru: Melamar Laras!")


# ------------------------------------------------------------------ kejadian tertunda
def run_event(scene, ev):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    rel = st.setdefault("rel", {"rani": 45, "laras": 0})
    if ev == "bapak_minta":
        f["bapak_today"] = st["day"]
        amt = random.choice([150000, 200000, 300000])

        def pick(v):
            if v == "kasih":
                st["money"] -= amt
                if random.random() < 0.5:
                    st["debt"] = st.get("debt", 0) + 400000
                    scene.say([("", "Seminggu kemudian kamu tahu: uang itu habis untuk judi online, "
                                    "dan Bapak pinjam lagi di aplikasi lain. Utang +" + rupiah(400000) + ".")])
                else:
                    scene.say([("Bapak", "Nah gitu, baru anak Bapak.")])
            else:
                scene.say([("Bapak", "Dasar anak durhaka! Sudah dibesarkan, pelit sama orang tua!"),
                           ("Ibu", "(pesan) Nak, jangan dengarkan Bapak. Kamu sudah melakukan yang terbaik."),
                           ("{N}", "(Menolak itu berat. Tapi aku harus.)")])
        scene.say([("Bapak", f"Nak, Bapak butuh {rupiah(amt)}. Buat... urusan. Pokoknya penting!"),
                   ("{N}", "(Bapak tidak pernah bilang buat apa.)")],
                  lambda: setattr(scene, "menu", Menu("BAPAK MINTA UANG", [
                      (f"Kasih {rupiah(amt)}", "kasih", st["money"] >= amt), ("Tolak dengan tegas", "tolak")],
                      pick, None, ["Bapak sering memakai uang untuk hal yang tidak jelas."], width=900)))
    elif ev == "dc":
        f["dc_day"] = st["day"]

        def pick(v):
            if v == "lawan":
                from fight import FightScene
                import data
                lv = 2
                scene.game.change(FightScene(scene.game, data.player_fighter(st), data.fighter("dc"), cpu=True,
                                             on_end=lambda w: dc_done(scene, w), level=lv, arena="gang"))
            else:
                pay = min(st["money"], 300000)
                st["money"] -= pay
                st["debt"] = max(0, st["debt"] - pay)
                scene.say([("Debt Collector", f"Nah, {rupiah(pay)} dulu. Minggu depan saya datang lagi!")])
        scene.say([("", "Pintu kos digedor keras-keras. Dua pria berjaket kulit berdiri di depan."),
                   ("Debt Collector", "Mana bapakmu?! Utangnya udah " + rupiah(st.get("debt", 0)) + "! Bayar sekarang!")],
                  lambda: setattr(scene, "menu", Menu("DEBT COLLECTOR", [
                      ("Bayar seadanya (maks Rp 300.000)", "bayar"), ("Usir mereka (gelut)", "lawan")],
                      pick, None, ["Kalau utang terus menumpuk, mereka akan datang lagi."], width=900)))
    elif ev == "spp_telat":
        scene.say([("Dinda", "Kak... tadi Dinda dipanggil ke ruang guru. Malu banget. Dinda nggak apa-apa kok."),
                   ("{N}", "(Maafkan Kakak, Dik. Lain kali jangan sampai telat.)")])
    elif ev == "rani_putus":
        st["mq"] = 11
        rel["rani"] = 0
        scene.say([("Rani", "Aku udah nunggu dua tahun. Kamu selalu bilang 'nanti'."),
                   ("Rani", "Ada yang melamarku. Dia mapan, keluarganya nggak punya utang. Maaf."),
                   ("{N}", "Rani... aku lagi berjuang. Buat keluargaku, buat kita juga."),
                   ("Rani", "Aku nggak mau ikut menanggung bapakmu. Kita putus."),
                   ("", "Telepon terputus. Malam itu terasa sangat panjang."),
                   ("", "BAB 3: HATI YANG PATAH. Mungkin kamu butuh udara segar... dan secangkir kopi.")])


def dc_done(scene, winner):
    st = scene.st
    if winner == 0:
        st["rep"] += 1
        scene.result("PENAGIH KABUR", ["Mereka lari terbirit-birit. Tapi utangnya tetap harus dibayar.",
                                       "Reputasi +1. Bayar cicilan lewat HP (H)."])
    else:
        lost = min(st["money"], 300000)
        st["money"] -= lost
        st["debt"] = max(0, st.get("debt", 0) - lost)
        scene.result("KALAH...", [f"Mereka merampas {rupiah(lost)} (dihitung sebagai cicilan).",
                                  "Badan memar. Kamu harus lebih kuat lagi."], good=False)


# ------------------------------------------------------------------ tempat baru
def at_pasar(scene, b):
    from scenes import Menu
    st = scene.st
    if st["slot"] >= 3:
        scene.toast("Pasar sudah tutup. Ibu sudah pulang ke rumah.")
        return

    def pick(v):
        if v == "bantu":
            from minigames import WarungScene
            scene.game.change(WarungScene(scene.game, lambda r: pasar_done(scene, r), 0.8))
        elif v == "ngobrol":
            scene.say([("Ibu", random.choice([
                "Dagangan sayur lagi ramai, Nak. Alhamdulillah, cukup buat makan.",
                "Bapakmu... ya begitulah. Ibu cuma bisa doa. Kamu jangan ikut-ikutan, ya.",
                "Kalau capek, pulang. Rumah ini selalu terbuka buat kamu.",
                "Dinda tiap malam belajar. Katanya mau jadi guru, biar bisa bantu Kakak."]))])
    scene.menu = Menu("PASAR DESA", [("Bantu Ibu jualan", "bantu", st["energy"] >= 20),
                                     ("Ngobrol dengan Ibu", "ngobrol"), ("Batal", "no")], pick, lambda: None,
                      ["Ibu berjualan sayur dan bumbu dapur di sini setiap hari."])


def pasar_done(scene, r):
    st = scene.st
    st["money"] += r["money"]
    st["energy"] = max(0, st["energy"] - 20)
    st["rep"] += 1
    scene.next_slot()
    scene.result("BANTU IBU SELESAI", [f"Melayani {r['served']} pembeli. Ibu memaksamu bawa {rupiah(r['money'])}.",
                                      "Ibu: \"Ambil, Nak. Ini rezekimu juga.\" Reputasi +1."])


def at_kedai(scene, b):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    mq = st.get("mq", 0)
    rel = st.setdefault("rel", {"rani": 45, "laras": 0})
    if not f.get("laras_met"):
        f["laras_met"] = True
        if mq == 11:
            st["mq"] = 12
        scene.say([("Laras", "Selamat datang! Mau kopi atau kue? ...Mas kelihatan capek banget."),
                   ("{N}", "Kopi hitam satu. Hari ini... berat."),
                   ("Laras", "Kopi ini aku traktir. Kadang yang kita butuhin cuma didengar."),
                   ("", "Kalian mengobrol sampai kedai tutup. Namanya Laras. Kedai ini dia rintis sendiri dari nol."),
                   ("Laras", "Mampir lagi ya. Aku butuh orang buat nyicip resep baru, hehe.")])
        return
    if st["slot"] >= 3:
        scene.toast("Kedai sudah tutup.")
        return
    day = str(st["day"])
    opts = [("Ngobrol dengan Laras", "ngobrol", not f.get("laras_talk_" + day)),
            ("Bantu jaga kedai", "bantu", st["energy"] >= 20),
            ("Ajak kencan (Rp 75.000)", "kencan", st["money"] >= 75000 and not f.get("laras_date_" + day))]
    if mq == 13:
        ok = st.get("debt", 0) <= 0 and st["money"] >= NIKAH
        opts.insert(0, (f"LAMAR LARAS ({rupiah(NIKAH)})", "lamar", ok))
    opts.append(("Batal", "no"))

    def pick(v):
        if v == "ngobrol":
            f["laras_talk_" + day] = True
            rel["laras"] = min(100, rel.get("laras", 0) + 8)
            scene.say([("Laras", random.choice([
                "Dulu aku jualan kue keliling pakai sepeda. Sekarang alhamdulillah punya kedai kecil ini.",
                "Aku salut sama kamu. Nanggung keluarga itu nggak gampang.",
                "Mimpiku? Punya kedai yang ramai, terus... punya keluarga kecil yang hangat.",
                "Bapakmu jahat ya? Nggak apa-apa cerita. Aku dengerin."])), ("", "Hati Laras +8.")],
                lambda: check_progress(scene))
        elif v == "bantu":
            from minigames import WarungScene
            scene.game.change(WarungScene(scene.game, lambda r: kedai_done(scene, r), 1.0))
        elif v == "kencan":
            f["laras_date_" + day] = True
            st["money"] -= 75000
            rel["laras"] = min(100, rel.get("laras", 0) + 15)
            scene.next_slot()
            scene.say([("", random.choice([
                "Kalian makan bakso di pinggir alun-alun, lalu jalan kaki sambil tertawa.",
                "Kalian nonton layar tancap di lapangan. Laras menyandarkan kepalanya di bahumu.",
                "Kalian naik motor keliling kota sore-sore. Langitnya oranye, hatimu hangat."])),
                ("Laras", "Makasih ya, hari ini seneng banget."), ("", "Hati Laras +15.")],
                lambda: check_progress(scene))
        elif v == "lamar":
            propose(scene)
    scene.menu = Menu("KEDAI KUE LARAS", opts, pick, lambda: None,
                      [f"Hati Laras: {rel.get('laras', 0)}/100"] if mq >= 12 else None)


def kedai_done(scene, r):
    st = scene.st
    rel = st.setdefault("rel", {"rani": 45, "laras": 0})
    st["energy"] = max(0, st["energy"] - 20)
    rel["laras"] = min(100, rel.get("laras", 0) + 20)
    st["money"] += r["money"] // 2
    scene.next_slot()
    check_progress(scene)
    scene.result("BANTU KEDAI LARAS", [f"Kedai ramai! {r['served']} pembeli dilayani.",
                                      f"Laras membagi hasil {rupiah(r['money'] // 2)}. Hati Laras +20."])


def propose(scene):
    from scenes import DialogScene
    st = scene.st
    g = scene.game
    st["money"] -= NIKAH
    st["mq"] = 14
    st["flags"]["married"] = True
    lines = [
        ("kota", "{N}", "Laras... aku bukan orang kaya. Aku masih menanggung keluargaku."),
        ("kota", "{N}", "Tapi aku janji akan berusaha setiap hari. Maukah kamu menikah denganku?"),
        ("kota", "Laras", "...Aku nggak butuh orang kaya. Aku butuh orang yang mau berjuang bareng. Iya, aku mau!"),
        ("desa", "", "Sebulan kemudian, di Desa Sukamaju. Akad nikah sederhana di Masjid Al-Ikhlas."),
        ("desa", "Ibu", "Nak... Ibu bahagia sekali. Laras, titip anak Ibu, ya."),
        ("desa", "Dinda", "Kak Laras! Selamat datang di keluarga kami!"),
        ("desa", "Bapak", "...Ya. Selamat."),
        ("desa", "", "Bapak tidak banyak bicara. Tapi hari itu, untuk pertama kalinya, Bapak tidak minta apa-apa."),
        ("desa", "", "BAB 5: RUMAH IMPIAN. Kalian masih mengontrak kamar kecil. Saatnya menabung untuk rumah sendiri."),
    ]
    from city import CityScene
    g.change(DialogScene(g, lines, lambda: g.change(CityScene(g))))


def at_kavling(scene, b):
    from scenes import Menu
    st = scene.st
    if st["flags"].get("rumah_jadi"):
        scene.say([("Laras", "Rumah kita. Kecil, tapi penuh cinta.")])
        return
    if st.get("mq", 0) < 14:
        scene.say([("", "Sebidang tanah kosong dengan papan: \"DIJUAL / DIBANGUN - hubungi Pak Kades\"."),
                   ("{N}", "(Suatu hari nanti, aku mau bangun rumah di sini.)")])
        return

    def pick(v):
        if v == "bangun":
            st["money"] -= RUMAH
            st["flags"]["rumah_jadi"] = True
            ending(scene)
    scene.menu = Menu("TANAH KAVLING", [(f"Bangun rumah ({rupiah(RUMAH)})", "bangun", st["money"] >= RUMAH),
                                        ("Batal", "no")], pick, lambda: None,
                      [f"Tabungan: {rupiah(st['money'])} / {rupiah(RUMAH)}"])


def ending(scene):
    from scenes import DialogScene, EndingScene
    st = scene.st
    g = scene.game
    lines = [
        ("desa", "", "Enam bulan kemudian. Rumah kecil bercat kuning berdiri di Desa Sukamaju."),
        ("desa", "Laras", "Selamat datang di rumah kita, Sayang."),
        ("desa", "", "Dua tahun berlalu..."),
        ("desa", "", "Kedai Kue Laras sekarang punya dua cabang. Pesanan kue untuk hajatan datang dari tiga kabupaten."),
        ("desa", "", "Kalian dikaruniai seorang anak laki-laki yang lucu. Namanya Bima."),
        ("desa", "Dinda", "Kak! Dinda lulus kuliah keguruan! Gaji pertama Dinda... buat kado ulang tahun Bima!"),
        ("desa", "Ibu", "Ibu sekarang nggak perlu jualan dari subuh lagi. Tapi Ibu tetap ke pasar, kangen teman-teman."),
        ("desa", "", "Bapak? Ia tetap Bapak. Tapi kamu sudah belajar memberi batas, tanpa berhenti menyayangi Ibu dan adikmu."),
        ("desa", "{N}", "Dulu aku pikir hidup ini cuma soal bertahan. Ternyata juga soal menemukan orang yang tepat."),
    ]
    body = (st.get("name", "Raka") + " berhasil keluar dari lingkaran utang keluarga, menyekolahkan adik, "
            "menikahi Laras, dan membangun rumah sendiri. Kedai Laras ramai, anak kalian tumbuh sehat. "
            "Generasi sandwich itu akhirnya menemukan rumahnya sendiri.")
    g.change(DialogScene(g, lines, lambda: g.change(EndingScene(g, True, "TAMAT - Rumah Impian ******", body))))


def at_taman_rani(scene):
    st = scene.st
    st["flags"]["rani_met_10"] = True
    scene.say([("Rani", "Akhirnya kamu datang. Aku mau to the point aja."),
               ("Rani", "Keluargaku minta mahar 30 juta dan resepsi di gedung. Kapan kamu siap?"),
               ("{N}", "Ran, utang bapakku baru lunas. Tabunganku belum ada. Kita nikah sederhana dulu, gimana?"),
               ("Rani", "Sederhana?! Aku malu sama temen-temenku. Kasih aku waktu mikir."),
               ("", "Rani pergi tanpa menoleh. Kamu merasa sesuatu akan berakhir.")])
