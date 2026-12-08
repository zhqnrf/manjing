"""Kisah tambahan: pamitan di pelabuhan, Pak Sarip di kapal, Dimas & judi online,
Dinda dan lomba, dilema lembur, Mbak Ayu di Nusa Indah, liburan keluarga, epilog ending."""
import random

from engine import rupiah


def _menu(scene, title, opts, pick, info=None):
    from scenes import Menu
    scene.menu = Menu(title, opts, pick, None, info or [], width=980)


def rel(st):
    return st.setdefault("rel", {"rani": 45, "laras": 0})


# ================================================================== BAB 1
def pamitan(scene, then):
    """Adegan pamit di Pelabuhan Rejoso sebelum kapal pertama."""
    st = scene.st
    f = st["flags"]
    if f.get("pamitan"):
        then()
        return
    f["pamitan"] = True
    lines = [
        ("", "Pelabuhan Rejoso. Ibu dan Dinda ikut mengantar sampai ujung dermaga. Kapal feri membunyikan klakson panjang."),
        ("Ibu", "[senyum][item:bekal]Ini, Nak. Nasi bungkus, telur balado, sama sambal teri kesukaanmu. Buat di kapal."),
        ("{N}", "[senyum]Bu, Ibu bawa dagangan buat ke pasar aja. Aku sudah beli bekal."),
        ("Ibu", "[senyum]Bekal dari Ibu beda. Ada doanya. (tersenyum, matanya basah)"),
        ("Dinda", "[senyum][item:gelang]Kak! Ini... gelang dari manik-manik. Dinda bikin semalam. Biar Kakak inget pulang."),
        ("{N}", "[senyum]Kakak pasti pulang, Din. Kamu yang rajin sekolah. Jagain Ibu."),
        "BAYU",
        ("{N}", "[sedih]Bapak mana, Bu?"),
        ("Ibu", "[sedih]...Bapakmu belum pulang dari semalam. Sudah, jangan dipikirkan."),
        ("{N}", "[sedih](Bahkan di hari ini pun, Bapak tidak ada.)"),
        ("Ibu", "[senyum]Nak, di rantau jangan lupa salat. Jangan ikut-ikutan orang. Kalau capek, telepon Ibu."),
        ("", "Kapal menjauh. Ibu dan Dinda melambai sampai jadi titik kecil di ujung dermaga."),
        ("", "Kamu mendapat: Gelang Manik dari Dinda."),
    ]
    import teman
    k = lines.index("BAYU")
    ada_bayu = bool(teman.pamitan_lines(st))
    lines[k:k + 1] = teman.pamitan_lines(st)
    # keluarga berdiri di dermaga (kalau adegan di peta pulau)
    ex = getattr(scene, "extras", None)
    if ex is not None:
        import world
        px, py = scene.x, scene.y
        near = scene.isl.free_near
        i_wave = len(lines) - 2
        ibu = near(px - 28, py)
        din = near(px - 52, py + 6)
        ex[:] = [
            {"name": "Ibu", "mood": "sedih", "lk": world.LOOKS["Ibu"], "x": ibu[0] - 30, "y": ibu[1], "tx": ibu[0], "ty": ibu[1],
             "dir": "kanan", "face": "kanan", "wave": i_wave},
            {"name": "Dinda", "lk": world.LOOKS["Dinda"], "x": din[0] - 30, "y": din[1], "tx": din[0], "ty": din[1],
             "dir": "kanan", "face": "kanan", "wave": i_wave},
        ]
        if ada_bayu:
            import gender
            by = near(px - 74, py - 2)
            ex.append({"name": gender.cast("Bayu"), "lk": world.LOOKS[gender.cast("Bayu")], "x": by[0] - 140, "y": by[1], "tx": by[0],
                       "ty": by[1], "dir": "kanan", "face": "kanan", "at": k, "wave": i_wave})
        scene.dir = "kiri"

    def done():
        if ex is not None:
            ex[:] = []
        then()
    scene.say(lines, done)


def sarip_lines(st):
    """Kenalan dengan Pak Sarip di dek kapal; dipasang sebelum adegan copet."""
    f = st["flags"]
    if f.get("sarip_titip") or not f.get("merantau"):
        return []
    f["sarip_titip"] = True
    return [
        ("", "Di dek kapal, seorang bapak tua bercaping duduk di sebelahmu, mengupas jeruk."),
        ("Pak Sarip", "[senyum]Pertama kali nyeberang, Le? Kelihatan dari tasmu. Diikat rafia tiga lapis."),
        ("{N}", "Hehe, iya, Pak. Mau cari kerja di Jawa."),
        ("Pak Sarip", "Saya dulu juga begitu. Empat puluh tahun lalu. Sekarang saya bolak-balik jualan ikan asin."),
        ("Pak Sarip", "Pesan saya satu: jangan malu kerja kasar, tapi jangan mau kerja haram. Itu saja."),
        ("Pak Sarip", "Oh ya... boleh saya titip surat? Buat anak saya, Yusuf, di Jakarta."),
        ("Pak Sarip", "[sedih]Sudah tiga Lebaran dia nggak pulang. Nomornya ganti. Saya cuma tahu dia kerja dekat Kantor Pos Jakarta."),
        ("{N}", "Boleh, Pak. Nanti saya antar."),
        ("", "Misi sampingan baru: Titipan Pak Sarip."),
    ]


def at_kantorpos(scene, b):
    """Kantor Pos Jakarta: antar surat Pak Sarip ke Yusuf. True kalau ditangani."""
    st = scene.st
    f = st["flags"]
    if st["city"] != "jakarta" or not f.get("sarip_titip") or f.get("sarip_done"):
        return False
    f["sarip_done"] = True
    st["money"] += 100000
    st["rep"] += 2
    scene.say([
        ("{N}", "Permisi, Mbak. Kenal yang namanya Yusuf? Anak Pak Sarip dari Rejoso?"),
        ("Petugas", "Yusuf kurir? Itu dia, yang lagi nyortir paket."),
        ("Yusuf", "Saya Yusuf. Ada apa, Mas?"),
        ("{N}", "Ada surat dari bapakmu. Dititip di kapal."),
        ("", "Yusuf membaca suratnya pelan. Tangannya gemetar."),
        ("Yusuf", "[sedih]\"Le, Bapak nggak minta apa-apa. Bapak cuma mau dengar suaramu.\""),
        ("Yusuf", "Saya malu, Mas. Saya pernah janji pulang bawa uang banyak. Ternyata hidup di sini berat."),
        ("{N}", "Bapakmu nggak nunggu uang. Dia nunggu kamu."),
        ("Yusuf", "[sedih](menangis) Lebaran ini saya pulang. Pasti. Ini, Mas, sekadar ongkos. Jangan ditolak."),
        ("", "Uang +Rp 100.000, Reputasi +2. Misi Titipan Pak Sarip selesai."),
    ])
    return True


# ================================================================== Nusa Indah
AYU = [
    [("Mbak Ayu", "Kamu dari Rejoso? Wah, tetangga pulau! Aku dulu sepuluh tahun di Jakarta, kerja di pabrik garmen."),
     ("Mbak Ayu", "Shift malam, lembur, tidur di mes berdelapan. Gajinya kukirim semua ke rumah."),
     ("{N}", "Terus kenapa pulang, Mbak?")],
    [("Mbak Ayu", "[sedih]Ibuku sakit. Aku pulang buat jaga. Waktu itu rasanya kayak kalah. Semua orang nanya: kok balik?"),
     ("Mbak Ayu", "Tapi tiap sore aku duduk di pantai ini. Lihat turis datang, bingung cari makan."),
     ("Mbak Ayu", "Jadi aku masak. Satu meja, dua meja... sekarang kafe ini.")],
    [("Mbak Ayu", "[sedih]Ibuku meninggal dua tahun lalu. Sempat makan di kafe ini tiap hari, duduk di meja dekat jendela itu."),
     ("Mbak Ayu", "[senyum]Merantau itu bukan soal pergi sejauh mungkin, {N}. Tapi soal tahu kapan harus pulang."),
     ("{N}", "(Aku harus ingat ini.)"),
     ("Mbak Ayu", "[ketawa]Nanti kalau sudah sukses, ajak keluargamu liburan ke sini. Homestay gratis buat tetangga pulau!")],
]


def at_ayu(scene, b, start):
    """Kafe Pantai Senja: bantu kafe, ngobrol, atau liburan keluarga."""
    st = scene.st
    f = st["flags"]
    n = f.get("ayu_n", 0)
    day = str(st["day"])
    opts = [("Bantu jaga kafe (kerja)", "kerja")]
    if n < len(AYU) and f.get("ayu_talk") != day:
        opts.append(("Ngobrol dengan Mbak Ayu", "talk"))
    if n >= len(AYU) and f.get("married") and not f.get("liburan"):
        opts.append(("Ajak keluarga liburan ke Nusa Indah (Rp 500.000)", "liburan", st["money"] >= 500000))
    opts.append(("Batal", "no"))

    def pick(v):
        if v == "kerja":
            start()
        elif v == "talk":
            f["ayu_n"] = n + 1
            f["ayu_talk"] = day
            extra = [("", "Reputasi +1.")]
            st["rep"] += 1
            scene.say(AYU[n] + extra)
        elif v == "liburan":
            st["money"] -= 500000
            liburan(scene)
    _menu(scene, "KAFE PANTAI SENJA", opts, pick, ["Kafe kecil di bibir pantai milik Mbak Ayu."])


def liburan(scene):
    st = scene.st
    f = st["flags"]
    f["liburan"] = True
    st["rep"] += 3
    lines = [
        ("", "Akhir pekan panjang. Kalian berlima naik kapal ke Nusa Indah."),
        ("Ibu", "[senyum]Ya Allah... airnya bening sekali. Ibu seumur hidup belum pernah lihat laut sebiru ini."),
        ("Dinda", "[ketawa]Kak Laras! Ayo foto di dermaga! Kak, pegang HP-nya!"),
        ("Laras", "[senyum]Aku bawa kue lumpur sekotak. Buat Mbak Ayu juga, katanya dulu kamu sering diceritain."),
        ("Mbak Ayu", "Jadi ini keluargamu, {N}! Selamat datang. Homestay-nya gratis, sesuai janji."),
    ]
    if f.get("bapak_berubah"):
        lines.append(("Bapak", "[sedih](duduk di pasir, lama diam) Bapak dulu janji ngajak Ibumu ke tempat begini. Tiga puluh tahun lalu."))
        lines.append(("Ibu", "[senyum]Telat, Pak. Tapi nggak apa-apa. Yang penting sampai."))
    lines += [
        ("", "Malamnya, Ibu duduk di sebelahmu, menatap ombak."),
        ("Ibu", "Nak, dulu Ibu takut kamu merantau. Takut kamu jadi keras, lupa rumah."),
        ("Ibu", "[senyum]Ternyata kamu malah bawa rumah ini ke mana-mana."),
        ("{N}", "(Gelang manik dari Dinda masih kupakai. Sudah pudar, tapi masih utuh.)"),
        ("", "Liburan keluarga selesai. Reputasi +3. Kenangan ini akan muncul di ending."),
    ]
    scene.say(lines)


# ================================================================== Bab 2+ : kejadian
EVENTS = ("dimas_judi", "dimas_lanjut", "dinda_lomba", "dinda_beasiswa", "ibu_telepon", "rumah_bocor")


def new_day(st, since, ev, out):
    f = st["flags"]
    beats = [(5, "dimas_judi"), (6, "dinda_lomba"), (10, "rumah_bocor"), (12, "dimas_lanjut"),
             (15, "dinda_beasiswa")]
    for d, key in beats:
        if since >= d and not f.get("beat_" + key):
            if key == "dimas_lanjut" and not f.get("beat_dimas_judi"):
                continue
            if key == "dinda_beasiswa" and not f.get("dinda_juara"):
                continue
            f["beat_" + key] = True
            ev.append(key)
            break
    if random.random() < 0.15 and f.get("ibu_tel_day", -9) < st["day"] - 4:
        f["ibu_tel_day"] = st["day"]
        ev.append("ibu_telepon")
    if f.get("dimas_sembuh") and random.random() < 0.2:
        out.append(random.choice([
            "Dimas: \"Hari ke-" + str(st["day"]) + " tanpa judi, bro. Makasih udah nampar aku waktu itu.\"",
            "Dimas: \"Gaji pertamaku utuh! Kukirim ke emak semua. Rasanya beda.\"",
        ]))


def run_event(scene, ev):
    st = scene.st
    f = st["flags"]
    r_ = rel(st)
    if ev == "dimas_judi":
        def pick(v):
            if v == "pinjam":
                st["money"] -= 300000
                f["dimas_pinjam"] = True
                scene.say([("Dimas", "[ketawa]Makasih, bro! Sumpah minggu depan balik dua kali lipat!"),
                           ("{N}", "(Kalimat yang sama persis dengan Bapak. Perasaanku nggak enak.)")])
            elif v == "tegur":
                f["dimas_tegur"] = True
                st["rep"] += 1
                scene.say([("{N}", "Dim. Dengar aku. Bapakku hancur gara-gara ini. Keluargaku yang nanggung."),
                           ("{N}", "Aku nggak akan kasih uang. Tapi aku temani kamu. Hapus aplikasinya sekarang, di depanku."),
                           ("Dimas", "[sedih]...Kamu nggak ngerti, bro. Aku udah kalah delapan juta. Kalau berhenti, uangnya hilang."),
                           ("{N}", "Uangnya sudah hilang, Dim. Yang belum hilang itu kamu."),
                           ("", "Dimas lama diam. Lalu, dengan tangan gemetar, ia menekan \"hapus\"."),
                           ("Dimas", "Temani aku ke Ustadz Hasan, ya. Atau ke mana kek. Aku nggak kuat sendiri."),
                           ("", "Reputasi +1.")])
            else:
                f["dimas_cuek"] = True
                scene.say([("{N}", "Maaf, Dim. Aku lagi pusing urusan sendiri."),
                           ("Dimas", "[sedih]Oh. Iya. Santai, bro.")])
        scene.say([("", "Malam-malam, Dimas datang ke kosmu. Matanya merah, HP di tangannya terus menyala."),
                   ("Dimas", "[normal]Bro... pinjem tiga ratus. Buat modal. Tadi hampir jackpot, tinggal satu putaran lagi."),
                   ("{N}", "Judi online, Dim?"),
                   ("Dimas", "Bukan judi! Ini slot... ya, ini cuma permainan. Pokoknya pasti balik!")],
                  lambda: _menu(scene, "DIMAS MINTA PINJAMAN", [
                      ("Pinjamkan Rp 300.000", "pinjam", st["money"] >= 300000),
                      ("Tolak, tapi temani dia berhenti", "tegur"),
                      ("Tolak dan suruh pulang", "cuek")], pick,
                      ["Dimas yang dulu menolongmu di Bandung. Sekarang dia yang butuh pertolongan."]))
    elif ev == "dimas_lanjut":
        if f.get("dimas_tegur"):
            f["dimas_sembuh"] = True
            scene.say([("Dimas", "[ketawa]Bro! Dua minggu bersih! Aku ikut kelompok dukungan di masjid tiap Kamis."),
                       ("Dimas", "[senyum]Utangku masih ada, tapi aku nyicil pakai gaji, bukan pakai harapan."),
                       ("Dimas", "[senyum]Kalau suatu hari kamu butuh tenaga, panggil aku. Apa pun.")])
        elif f.get("dimas_pinjam"):
            f["dimas_kabur"] = True
            scene.say([("", "Kabar dari Bu Ratna: Dimas pergi dari kos tengah malam. Menunggak tiga bulan."),
                       ("", "Uangmu tidak pernah kembali. Nomornya tidak aktif."),
                       ("{N}", "(Aku memberinya uang, padahal yang dia butuhkan adalah seseorang yang bilang tidak.)")])
        else:
            f["dimas_kabur"] = True
            scene.say([("", "Kabar dari Bu Ratna: Dimas pergi dari kos tengah malam. Katanya dikejar penagih."),
                       ("{N}", "(Waktu itu dia datang padaku. Dan aku menutup pintu.)")])
    elif ev == "dinda_lomba":
        def pick(v):
            if v == "nonton":
                st["money"] -= 150000
                f["dinda_juara"] = True
                st["work_days"] = max(0, st.get("work_days", 0) - 1)
                scene.say([("", "Kamu izin kerja sehari dan naik kapal malam pulang ke kota kabupaten."),
                           ("", "Aula sekolah penuh. Dinda berdiri di panggung, menjawab soal terakhir."),
                           ("Dinda", "[senyum](melihatmu di kursi belakang, langsung tersenyum lebar)"),
                           ("", "JUARA SATU! Tim SMA Rejoso juara cerdas cermat tingkat kabupaten!"),
                           ("Dinda", "[ketawa]Kak! Kakak dateng! Dinda kira Kakak sibuk kerja! (memeluk, menangis)"),
                           ("Ibu", "[senyum]Dinda dari tadi lihat pintu terus. Nungguin kamu."),
                           ("", "Sehari kerja hilang dari hitungan gaji minggu ini. Tapi ada yang lebih penting.")])
            elif v == "kirim":
                st["money"] -= 150000
                f["dinda_juara"] = True
                f["dinda_sendiri"] = True
                scene.say([("{N}", "(Telepon) Din, Kakak nggak bisa izin. Uang ongkos sudah Kakak kirim, ya."),
                           ("Dinda", "[sedih]Iya, Kak... nggak apa-apa. Dinda ngerti kok."),
                           ("", "Malamnya: \"KAK!!! DINDA JUARA SATU!!!\" disertai foto piala yang sedikit buram."),
                           ("{N}", "(Aku senang. Tapi aku tidak ada di sana.)")])
            else:
                f["dinda_batal"] = True
                r_["dinda"] = r_.get("dinda", 50) - 10
                scene.say([("{N}", "Din, maaf. Bulan ini berat. Kakak belum bisa."),
                           ("Dinda", "[sedih]...Iya, Kak. Nanti tahun depan masih ada lomba lagi kok."),
                           ("Ibu", "[sedih](pesan) Dinda nggak nangis di depan Ibu. Tapi bantalnya basah tadi pagi.")])
        scene.say([("Dinda", "[ketawa](telepon) Kak! Dinda kepilih wakil sekolah buat lomba cerdas cermat kabupaten!"),
                   ("Dinda", "Tapi... ongkos sama seragam lombanya Rp 150.000. Sekolah cuma nanggung separuh."),
                   ("Dinda", "[senyum]Lombanya Sabtu. Kakak bisa nonton nggak? Hehe, nggak usah juga nggak apa-apa..."),
                   ("Atasan", "(di waktu yang sama) Sabtu ini ada lembur stok opname. Yang datang dapat nilai bagus.")],
                  lambda: _menu(scene, "SABTU: LOMBA DINDA ATAU KERJA?", [
                      ("Pulang nonton Dinda (Rp 150.000, izin kerja)", "nonton", st["money"] >= 150000),
                      ("Kirim uang saja, tetap kerja", "kirim", st["money"] >= 150000),
                      ("Bilang belum bisa", "batal")], pick))
    elif ev == "dinda_beasiswa":
        f["dinda_beasiswa"] = True
        st["spp_due"] = 99999
        f["spp_lunas"] = True
        lines = [("Dinda", "[ketawa]KAK! Dinda dapat beasiswa prestasi dari kabupaten! Gara-gara juara cerdas cermat!"),
                 ("Dinda", "[ketawa]SPP Dinda gratis sampai lulus! Kakak nggak usah bayar lagi!")]
        if f.get("dinda_sendiri"):
            lines.append(("Dinda", "[senyum]Lain kali kalau Dinda lomba lagi, Kakak nonton ya. Janji?"))
            lines.append(("{N}", "Janji, Din."))
        else:
            lines.append(("Dinda", "[senyum]Pas di panggung, Dinda lihat Kakak di belakang. Itu yang bikin Dinda berani jawab."))
        lines.append(("", "SPP Dinda tidak perlu dibayar lagi."))
        scene.say(lines)
    elif ev == "rumah_bocor":
        def pick(v):
            if v == "kirim":
                st["money"] -= 250000
                f["genteng"] = True
                st["rep"] += 1
                scene.say([("Ibu", "[senyum](pesan) Gentengnya sudah diganti Pak Darmo. Semalam hujan deras, Ibu tidur nyenyak."),
                           ("", "Reputasi +1.")])
            else:
                scene.say([("Ibu", "Ya sudah, Nak. Ibu tadah pakai ember. Sudah biasa kok."),
                           ("{N}", "(Sudah biasa. Itu kalimat yang paling kubenci.)")])
        scene.say([("Ibu", "(video call, gelap) Nak, maaf ganggu. Atap dapur ambrol semalam kena hujan."),
                   ("Dinda", "[senyum]Buku-buku Dinda basah semua, Kak. Tapi udah dijemur kok!"),
                   ("Ibu", "Kata Pak Darmo, ganti genteng sama kayu Rp 250.000. Nggak usah buru-buru...")],
                  lambda: _menu(scene, "ATAP RUMAH BOCOR", [
                      ("Kirim Rp 250.000 untuk perbaikan", "kirim", st["money"] >= 250000),
                      ("Belum bisa sekarang", "nanti")], pick))
    elif ev == "ibu_telepon":
        scene.say(random.choice([
            [("Ibu", "(telepon) Sudah makan, Nak? Jangan cuma mi instan. Beli sayur, biar nggak sariawan."),
             ("{N}", "Sudah, Bu. Tadi makan pecel."),
             ("{N}", "(Sebenarnya cuma gorengan dua biji. Tapi Ibu tidak perlu tahu.)")],
            [("Ibu", "(telepon) Tadi Ibu ketemu Pak Kades di pasar. Katanya kamu anak paling rajin di desa."),
             ("Ibu", "[ketawa]Ibu senyum-senyum sendiri sampai pembeli bingung.")],
            [("Dinda", "[ketawa](telepon) Kak, Ibu masak rendang! Katanya buat syukuran kecil karena Kakak kerja."),
             ("Dinda", "[ketawa]Kakak nggak ada, jadi bagian Kakak Dinda makan ya. Hehe."),
             ("{N}", "Habisin, Din. Kakak makan di sini aja.")],
            [("Ibu", "[sedih](telepon, lirih) Nak... kalau kamu capek, pulang saja. Ibu nggak apa-apa makan seadanya."),
             ("{N}", "Aku nggak capek, Bu. Sungguh."),
             ("{N}", "(Aku capek sekali. Tapi aku belum boleh berhenti.)")],
        ]))


# ================================================================== misi sampingan
def side_quests(st):
    f = st["flags"]
    out = []
    if f.get("sarip_titip"):
        out.append(("Titipan Pak Sarip", "Antar surat Pak Sarip ke anaknya, Yusuf, di Kantor Pos Jakarta.",
                    bool(f.get("sarip_done"))))
    if st["flags"].get("visit_nusa") or f.get("ayu_n"):
        n = min(3, f.get("ayu_n", 0))
        out.append(("Cerita Mbak Ayu", f"Ngobrol dengan Mbak Ayu di Kafe Pantai Senja, Nusa Indah. {n}/3", n >= 3))
    if f.get("ayu_n", 0) >= 3:
        out.append(("Liburan Keluarga", "Setelah menikah, ajak keluarga liburan ke Nusa Indah (Kafe Pantai Senja).",
                    bool(f.get("liburan"))))
    if f.get("beat_dimas_judi"):
        out.append(("Dimas", "Dimas terjerat judi online." + (" Dia sudah berhenti." if f.get("dimas_sembuh") else ""),
                    bool(f.get("dimas_sembuh") or f.get("dimas_kabur"))))
    import sampingan
    out += sampingan.side_quests(st)
    import misi_kota
    out += misi_kota.side_quests(st)
    return out


# ================================================================== epilog ending
def epilog(st, eid):
    f = st["flags"]
    good = eid in ("berbakti", "rumah", "juragan", "utuh", "desa", "serumah", "singgah", "rantau", "kades", "walikota", "gubernur", "presiden")
    out = []
    if not good:
        if f.get("dimas_kabur") and eid == "pinjol":
            out.append(("kota", "", "Di antara para penagih, kamu melihat wajah yang kamu kenal. Dimas. Sekarang dia yang menagih."))
        return out
    if f.get("dimas_sembuh"):
        out.append(("desa", "Dimas", "Bro! Aku sekarang kepala gudang. Dua tahun bersih. Utang lunas. Makasih udah nggak ninggalin aku."))
    elif f.get("dimas_kabur"):
        out.append(("desa", "", "Tentang Dimas, kamu tidak pernah dengar kabarnya lagi. Kadang kamu masih menelepon nomornya."))
    if f.get("sarip_done"):
        out.append(("desa", "", "Setiap Lebaran, Pak Sarip dan Yusuf mampir membawa ikan asin. \"Dari tukang pos,\" kata Yusuf, tertawa."))
    if f.get("dinda_beasiswa"):
        out.append(("desa", "Dinda", "[senyum]Piala cerdas cermat itu masih Dinda pajang di ruang tamu. Di sebelahnya, foto Kakak."))
    import misi_kota
    out += misi_kota.epilog(st)
    import modif
    out += modif.epilog(st)
    import rumah_ibu
    out += rumah_ibu.epilog(st)
    import jabatan
    lv = jabatan.level(st)
    if lv >= jabatan.DIREKTUR:
        out.append(("kantor", "", "Di kantor, namamu tertulis di pintu ruang direktur. Setiap ada pelamar dari desa, kamu sendiri yang mewawancarainya."))
    elif lv >= 3:
        out.append(("kantor", "", f"Kariermu terus menanjak sampai jadi {jabatan.JENJANG[lv][0]}. Ibu menyimpan kartu namamu di dompetnya."))
    if f.get("sq_tarno") == 3:
        out.append(("desa", "", "Agus akhirnya pulang dan menggarap sawah bapaknya. Kalau ketemu, dia selalu menepuk bahumu: \"Kamu yang nemuin aku.\""))
    if f.get("sq_buku") == 2:
        out.append(("desa", "", "Perpustakaan SD Rejoso sekarang dua lemari. Di sampul dalam buku-buku itu ada cap kecil: sumbangan perantau."))
    if f.get("sq_rina") == 2:
        out.append(("kota", "", "Teh Rina lulus. Di halaman ucapan terima kasih skripsinya, ada namamu."))
    if f.get("liburan"):
        out.append(("desa", "Ibu", "[senyum]Foto liburan di Nusa Indah Ibu cetak besar. Tiap tamu datang, Ibu ceritakan lagi dari awal."))
    return out
