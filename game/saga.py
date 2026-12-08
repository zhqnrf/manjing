"""Bab 2-5: Sandwich Generation.

Tokohmu tulang punggung keluarga: Bapak terjerat pinjol & judi, Ibu berjualan di pasar,
Dinda masih sekolah. Rani mendesak menikah. Lalu Laras, pemilik kedai kue kecil.
Langkah misi utama melanjutkan story.MAIN (indeks 9 dst). Banyak ending (lihat ENDINGS).
"""
import random

from engine import rupiah, save_game
import world
import story

GAJI = {1: 850000, 2: 1050000, 3: 1500000, 4: 1950000}
PINJOL_AWAL = 2500000
BUNGA = 0.005
SPP = 250000
SPP_TIAP = 10
NIKAH = 3000000
RUMAH = 8000000
KURANG_DIKIT = 500000


def harga_rumah(st):
    """Tokoh cewek yang memilih tetap pacaran: kekasihnya diam-diam melunasi separuh harga rumah."""
    return RUMAH // 2 if (st or {}).get("flags", {}).get("tetap_pacaran") else RUMAH       # sudah di desa & kurang segini: tutup kekurangannya di desa saja
DC_BATAS = 3500000
PINJOL_KALAH = 10000000
CINCIN = 600000
JOBS = {  # judul minigame kantor
    "gudang": ("ANGKAT & SUSUN KARDUS", "Susun kardus rapi di rak!"),
    "barista": ("RACIK KOPI SUSU", "Tuang susu pas di garis hijau!"),
    "ekspedisi": ("SORTIR PAKET", "Pindai barcode paket tepat waktu!"),
    "admin": ("PERBAIKI KOMPUTER KANTOR", "Ketik perintah pas di zona hijau!"),
    "bank": ("HITUNG UANG NASABAH", "Hitung lembar uang tanpa salah!"),
    "hotel": ("LAYANI TAMU HOTEL", "Cek-in tamu dengan ramah & cepat!"),
    "galangan": ("LAS LAMBUNG KAPAL", "Jaga nyala las tetap stabil!"),
    "tambang_op": ("OPERASIKAN EKSKAVATOR", "Tuang muatan pas di atas bak truk!"),
    "kilang": ("CEK TEKANAN PIPA KILANG", "Putar katup pas di zona hijau!"),
    "sawit_m": ("ATUR REGU PANEN", "Catat tandan masuk tanpa salah!"),
}

ENDINGS = [
    ("pulang", "Pulang Kampung", "Gagal mendapat kerja tetap dalam 21 hari."),
    ("rani", "Pesta Semalam, Utang Seumur Hidup", "Menuruti Rani dan meminjam pinjol untuk resepsi."),
    ("pinjol", "Lingkaran Pinjol", "Utang keluarga dibiarkan menumpuk sampai Rp 10 juta."),
    ("dipecat", "Kehilangan Pekerjaan", "Terlalu sering tidak masuk kerja."),
    ("jodoh", "Istri Kedua Juragan", "(Tokoh cewek) Menerima perjodohan demi utang Bapak."),
    ("berbakti", "Anak Berbakti", "Menunda menikah demi membangun rumah untuk Ibu."),
    ("pacaran", "Rumah dari Cinta", "(Tokoh cewek) Tetap pacaran, membangun rumah Bapak-Ibu bersama kekasih yang setia menunggu."),
    ("rumah", "Rumah Impian", "Menikah dengan Laras dan membangun rumah sendiri."),
    ("juragan", "Juragan Kue Rejoso", "Resign dan membesarkan kedai bersama Laras."),
    ("utuh", "Keluarga Utuh", "Rumah impian, dan Bapak akhirnya berubah. Ending terbaik."),
    ("bucin", "Bucin Sampai Bangkrut", "Menuruti semua mau Rani sampai uang, kerja, dan keluarga berantakan."),
    ("darah", "Darah di Pos Ronda", "Meluapkan amarah pada Bapak di pos ronda. Ending tercepat & paling kelam."),
    ("pundak", "Pundak yang Terlalu Berat", "Menanggung semuanya tanpa pernah istirahat, sampai tubuh menyerah."),
    ("serumah", "Satu Atap, Tiga Generasi", "Rumah impian jadi, lalu mengajak Ibu & Dinda tinggal bersama."),
    ("singgah", "Rumah Singgah Perantau", "Menjadikan rumah baru tempat singgah gratis anak desa yang mau merantau."),
    ("rantau", "Merantau Lagi, Berdua", "Menitipkan rumah pada Ibu dan kembali mengejar mimpi di kota bersama Laras."),
    ("desa", "Pulang Membangun Rejoso", "Memperbaiki seluruh rumah Ibu, lalu menerima tawaran Pak Kades memimpin BUMDes."),
]
import kades as _kades                                  # jalur Kepala Desa -> Walikota
ENDINGS += _kades.ENDINGS
import politik as _politik                              # walikota -> gubernur -> presiden
ENDINGS += _politik.ENDINGS

# clue di Galeri untuk ending yang belum terbuka (cukup mengarahkan, tidak membongkar semuanya)
CLUE = {
    "pulang": "Clue: 21 hari pertama tanpa kerja tetap... kapal pulang sudah menunggu.",
    "rani": "Clue: di Alun-Alun Bandung, Rani minta pesta mewah. Bagaimana kalau kamu menurutinya?",
    "pinjol": "Clue: biarkan utang Bapak berbunga terus sampai Rp 10 juta.",
    "dipecat": "Clue: dua minggu berturut-turut hampir tidak pernah masuk kerja.",
    "jodoh": "Clue: main sebagai tokoh cewek. Juragan Harto datang melamar demi utang Bapak.",
    "berbakti": "Clue: saat siap melamar Laras di kedai, pilih menunda demi rumah Ibu.",
    "pacaran": "Clue: tokoh cewek, tunda menikah dan bangun rumah Bapak-Ibu dulu. Kekasihmu setia menunggu.",
    "rumah": "Clue: menikah dengan Laras, bangun rumah di Tanah Kavling, lalu pilih tinggal berdua.",
    "juragan": "Clue: sering bantu kedai Laras setelah menikah, lalu resign dari kantor.",
    "utuh": "Clue: berkali-kali tegas menolak uang judi Bapak. Mungkin Bapak bisa berubah.",
    "bucin": "Clue: turuti SEMUA permintaan Rani, berkali-kali, apa pun akibatnya.",
    "darah": "Clue: Pos Ronda Rejoso, sore atau malam. Amarah pada Bapak yang meledak.",
    "pundak": "Clue: kerja terus sampai energi habis, jarang makan, tidak pernah pulang ke rumah Ibu.",
    "serumah": "Clue: setelah syukuran rumah impian, rumah itu bisa untuk lebih banyak orang. Ibu dan Dinda, misalnya.",
    "singgah": "Clue: setelah syukuran, ingat dulu kamu tidur di emperan masjid kota. Anak desa lain butuh tempat singgah.",
    "rantau": "Clue: setelah syukuran, titipkan rumah ke Ibu. Kota masih memanggil, kali ini berdua.",
    "desa": "Clue: perbaiki semua isi rumah Ibu di Rejoso, jaga reputasi, lalu temui Pak Kades.",
}
CLUE.update(_kades.CLUE)
CLUE.update(_politik.CLUE)

MAIN2 = [
    ("Bab 2: Beban di Pundak", "Masuk kerja tiap hari & lunasi utang pinjol Bapak (HP: tombol H)."),
    ("Bab 3: Rani Minta Kepastian", "Temui Rani di Alun-Alun Bandung. Dia ingin bicara serius."),
    ("Bab 3: Hati yang Patah", "Pergi ke Kedai Kue Laras di Bandung. Mungkin secangkir kopi bisa menghibur."),
    ("Bab 4: Laras", "Dekat dengan Laras: ngobrol, bantu kedai, kencan, chat. (Hati Laras {L}/100)"),
    ("Bab 4: Melamar Laras", "Utang lunas & biaya nikah " + rupiah(NIKAH) + ", lalu lamar Laras di kedai."),
    ("Bab 5: Rumah Impian", "Kumpulkan " + rupiah(RUMAH) + " lalu bangun rumah di Tanah Kavling (Desa Rejoso)."),
]


def rel(st):
    return st.setdefault("rel", {"rani": 45, "laras": 0})


def all_main(st):
    out = list(story.MAIN)
    for t, d in MAIN2:
        out.append((t, d.replace("{L}", str(rel(st).get("laras", 0)))))
    return out


def base_salary(st):
    g = GAJI[world.COMPANIES[st["job"]]["tier"]]
    import jabatan
    return int(round(g * jabatan.kali(st) / 1000)) * 1000


def job_building(st):
    """Tempat kerja = gedung perusahaanmu sendiri (bukan Pusat Karir)."""
    c = world.COMPANIES[st["job"]]
    bid = "kantor_" + st["job"]
    for b in world.CITIES[c["city"]]["buildings"]:
        if b["id"] == bid:
            return c["city"], bid
    for b in world.CITIES[c["city"]]["buildings"]:
        if b["type"] == "karir":
            return c["city"], b["id"]
    return None, None


def job_scene(scene, job, done):
    """Minigame kerja sesuai pekerjaan. done(r) menerima r dengan kunci 'frac' (0..1)."""
    g = scene.game
    title, hint = JOBS[job]
    import jabatan
    js = jabatan.buat_scene(g, scene.st, done)      # Supervisor ke atas: tugas sesuai jabatan (awasi tim, rapat)
    if js is not None:
        return js
    from minigames import TimingScene
    if job == "barista":
        from minigames4 import CoffeeScene
        return CoffeeScene(g, done, 1.0)
    if job in ("gudang", "ekspedisi"):
        from minigames2 import SortirScene

        def d2(r):
            r["frac"] = r["perfect"] / max(25, r["perfect"] + r["miss"])
            done(r)
        return SortirScene(g, d2, 0.6)
    if job == "admin":
        from minigames3 import TypingScene

        def d3(r):
            r["frac"] = min(1.0, r["words"] / 18) * r["acc"]
            done(r)
        return TypingScene(g, d3, "Admin IT")
    kind = {"tambang_op": "tambang", "sawit_m": "sawit", "galangan": "bengkel", "kilang": "bengkel"}.get(job, "kantor")
    return TimingScene(g, title, hint, kind, 8000, done)


def objective(st):
    f = st["flags"]
    mq = st.get("mq", 0)
    debt = st.get("debt", 0)
    work = ""                         # pengingat kerja ada di chip status kerja (bawah strip Tujuan)
    if f.get("bab2") and not st.get("job") and not f.get("resign"):
        work = " Kamu menganggur: lamar kerja baru di Pusat Karir."
    if mq == 9:
        return f"Lunasi utang Bapak {rupiah(debt)} (bunga 0,5%/hari) lewat HP (H).{work}"
    if mq == 10:
        if f.get("rani_met_10"):
            return "Rani minta waktu berpikir. Tunggu kabarnya besok pagi (tidur dulu)." + work
        return "Rani mengajak ketemu di Alun-Alun Bandung." + work
    if mq == 11:
        return "Hatimu hancur. Jalan-jalan ke Kedai Kue Laras di Bandung."
    if mq == 12:
        return f"Dekat dengan Laras. Hati Laras {rel(st).get('laras', 0)}/100.{work}"
    if mq == 13:
        need = []
        if debt > 0:
            need.append(f"lunasi utang {rupiah(debt)}")
        if st["money"] < NIKAH:
            need.append(f"kumpulkan {rupiah(NIKAH)}")
        return "Lamar Laras di kedai!" if not need else "Sebelum melamar: " + ", ".join(need) + "." + work
    if mq == 14:
        import bangun_rumah
        if bangun_rumah.siap(st):
            return "Rumah sudah jadi! Syukuran di Tanah Kavling, Desa Rejoso, kapan pun kamu siap (syukuran = tamat)."
        if bangun_rumah.sedang(st):
            k = bangun_rumah.tahap(st)
            return (f"Bab 6: rumah sedang dibangun. Tahap {k + 1}/{bangun_rumah.JADI + 1}: {bangun_rumah.TAHAP[k]}. "
                    f"Tetap kerja; kabar datang lewat HP.{work}")
        who = "Ibu" if f.get("rumah_ibu") else "kalian"
        if st["money"] < harga_rumah(st):
            return f"Tabung untuk rumah {who}: {rupiah(st['money'])} / {rupiah(harga_rumah(st))}.{work}"
        import story
        jalan = story.ongkos(st["city"], "desa")
        if st["city"] != "desa" and st["money"] < harga_rumah(st) + jalan + 50000:
            return (f"Tabungan rumah cukup, tapi sisakan ongkos pulang ke desa (± {rupiah(jalan + 50000)}). "
                    f"Kerja sedikit lagi.{work}")
        return f"Uang cukup! Bangun rumah {who} di Tanah Kavling, Desa Rejoso."
    return "Hidup terus berjalan."


def target(st):
    f = st["flags"]
    mq = st.get("mq", 0)
    if f.get("cincin_janji") and not f.get("cincin_tebus") and mq >= 10:
        import story
        bekal = 0 if st["city"] == "desa" else story.ongkos(st["city"], "desa") + 50000   # jangan tiba dengan uang kurang
        if st["money"] >= CINCIN + bekal:
            return ("desa", "pasar", "Tebus cincin Ibu")
    import bangun_rumah
    if bangun_rumah.siap(st):                       # rumah jadi: pulang syukuran dulu
        return ("desa", "kavling", "Syukuran rumah baru")
    dibangun = bangun_rumah.sedang(st)
    working = st.get("job") and not f.get("resign")
    here = st["city"]
    day = str(st["day"])
    buka = st["slot"] < 3
    siap_lamar = st.get("debt", 0) <= 0 and st["money"] >= NIKAH
    # sudah di Bandung & kedai buka: urusan hati didahulukan (kereta ke kantor makan 2 waktu, kerja hari ini
    # sudah pasti terlewat; dulu GPS bolak-balik Bandung-kota kerja tanpa pernah sampai ke kedai)
    if here == "bandung" and buka and (mq == 11 or (mq == 12 and not f.get("laras_talk_" + day))
                                       or (mq == 13 and siap_lamar)):
        return ("bandung", "kedai", "Kedai Kue Laras")
    if mq == 14 and not dibangun and here == "desa" and st["money"] >= harga_rumah(st):      # sudah di desa: bangun dulu, jangan balik kerja
        return ("desa", "kavling", "Bangun rumah di Tanah Kavling")
    if mq == 14 and not dibangun and here == "desa" and st["money"] >= harga_rumah(st) - KURANG_DIKIT and st["slot"] < 3:
        # tinggal sedikit lagi: cari kekurangannya di desa, jangan bolak-balik ke kota (ongkos habis di jalan)
        return ("desa", "sawah", f"Kurang {rupiah(harga_rumah(st) - st['money'])} lagi: bantu panen di desa")
    if working and st["slot"] < 2 and f.get("work_day") != st["day"]:
        city, bid = job_building(st)
        pos = world.COMPANIES[st["job"]]["pos"]
        lab = f"Masuk kerja ({pos})" if city == here else f"Ke {world.CITIES[city]['name']}: kerja jadi {pos}"
        return (city, bid, lab)
    if mq == 10 and not f.get("rani_met_10"):
        return ("bandung", "alun", "Temui Rani")
    jauh = working and job_building(st)[0] != "bandung"
    # kantor di luar Bandung: ke kedai hanya sesudah kerja hari ini (tiba besok pagi, ngobrol, lalu balik kerja);
    # tanpa syarat ini pemain yang baru pulang dari kedai disuruh balik lagi dan tidak pernah masuk kerja
    sudah_kerja = f.get("work_day") == st["day"]
    if here == "bandung":
        ke_kedai = mq == 11 or (mq in (12, 13) and not jauh)
    else:
        ke_kedai = mq == 11 or (mq == 12 and (not jauh or sudah_kerja)) or (mq == 13 and (siap_lamar or not jauh))
    if ke_kedai:
        return ("bandung", "kedai", "Kedai Kue Laras")
    if mq == 14:
        import story
        import bangun_rumah
        if bangun_rumah.siap(st):
            return ("desa", "kavling", "Syukuran rumah baru")
        if bangun_rumah.sedang(st):
            pass                                   # rumah dibangun: tetap kerja (lihat di bawah)
        elif st["money"] >= harga_rumah(st) + story.ongkos(here, "desa") + 50000:     # cukup untuk rumah + ongkos pulang
            return ("desa", "kavling", "Bangun rumah di Tanah Kavling")
        if f.get("resign"):                        # pengusaha kue: tabungan dari kedai
            return ("bandung", "kedai", "Kelola kedai, tabung untuk rumah")
        if not working:
            return ("desa", "kavling", "Tanah Kavling")
        # masih menabung: jangan bolak-balik ke desa tiap sore (perjalanan menghabiskan hari kerja)
    if working:                     # sore/malam: istirahat supaya besok bisa masuk kerja
        city = st["city"]
        lodging = world.CITIES[city].get("lodging", 30000)
        urut = ("rumah", "kos", "masjid") if st["money"] >= lodging * 2 else ("rumah", "masjid", "kos")
        bid = next((b["id"] for t in urut for b in world.CITIES[city]["buildings"]
                    if b["type"] == t and not (t == "kos" and b.get("owner") == "Paman Darto"
                                               and not st["flags"].get("paman"))), None)
        if bid:
            return (city, bid, "Istirahat, besok kerja")
    return None


# ================================================================== mulai bab 2
def start(st, company):
    st["mq"] = 9
    st["debt"] = PINJOL_AWAL
    st["salary_day"] = st["day"] + 7
    st["spp_due"] = st["day"] + 5
    st["b2"] = st["day"]
    st["work_days"] = 0
    st["work_total"] = 0
    rel(st)
    st["flags"]["bab2"] = True
    return [
        ("", f"Kamu diterima jadi {company['pos']} di {company['name']}!"),
        ("", f"Gaji {rupiah(GAJI[company['tier']])} per minggu, dihitung dari hari kamu masuk kerja (5 hari = penuh)."),
        ("{N}", "(Akhirnya... Ibu pasti senang.)"),
        ("", "Malamnya, HP berdering. Ibu. Suaranya bergetar."),
        ("Ibu", "Nak... Ibu senang sekali dengar kabarmu. Tapi Ibu harus jujur, Ibu nggak bisa nutupin lagi."),
        ("Ibu", "Bapakmu pinjam uang di aplikasi. Bukan cuma satu. Totalnya " + rupiah(PINJOL_AWAL) + "."),
        ("Ibu", "[sedih]Penagihnya telepon semua tetangga. Fotomu juga disebar, Nak. Katanya kamu penjaminnya."),
        ("{N}", "Aku?! Aku bahkan nggak tahu, Bu!"),
        ("Bapak", "Ah, ribut amat. Itu buat modal usaha. Nanti juga balik!"),
        ("Ibu", "(lirih) Usaha apa, Pak... Itu buat judi di HP..."),
        ("Bapak", "Diam kamu! ...Pokoknya kamu sudah kerja, Nak. Anak itu harus berbakti sama orang tua."),
        ("", "Telepon ditutup. Lalu sebuah pesan masuk."),
        ("Dinda", "Kak, maaf ganggu. SPP Dinda nunggak, wali kelas udah nanya. Dinda malu minta, tapi..."),
        ("Dinda", "Dinda pengen bantu Kakak. Tapi Dinda masih SMA. Maaf ya, Kak."),
        ("", "Pesan berikutnya. Dari Rani."),
        ("Rani", "[ketawa]Sayang! Selamat ya udah kerja tetap! Berarti tahun ini kita lamaran, kan? Mama udah nanya terus."),
        ("{N}", "(Gaji pertama belum turun, tapi semua orang sudah menagih.)"),
        ("", "BAB 2: BEBAN DI PUNDAK"),
        ("", "Masuk kerja di gedung kantormu tiap Pagi/Siang (ikuti panah GPS). Tekan H untuk HP: bayar utang, SPP, kirim uang, chat."),
    ]


# ================================================================== kantor
def at_kantor(scene, b):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    if f.get("resign"):
        scene.say([("", "Kamu sudah resign. Sekarang kamu fokus membesarkan kedai bersama Laras.")])
        return
    title, hint = JOBS[st["job"]]
    done_today = f.get("work_day") == st["day"]
    import jabatan
    tg = {"awasi": " - awasi tim", "awasi_divisi": " - awasi divisi", "rapat": " - pimpin rapat"}.get(
        jabatan.tugas(jabatan.level(st), st["day"]), "")
    opts = [(f"Masuk kerja{tg} (Pagi & Siang, -35 energi)", "kerja",
             st["slot"] < 2 and st["energy"] >= 35 and not done_today)]
    if st.get("mq") == 14 and f.get("married") and st.get("kedai_help", 0) >= 6 and not f.get("rumah_ibu"):
        opts.append(("Resign & kelola kedai bersama Laras", "resign"))
    opts.append(("Resign dari pekerjaan ini", "keluar"))
    opts.append(("Batal", "no"))
    info = [f"Jabatan: {jabatan.nama(st, world.COMPANIES[st['job']]['pos'])}. Gaji pokok {rupiah(base_salary(st))}/minggu.",
            f"Minggu ini masuk {st.get('work_days', 0)}/5 hari. Total {st.get('work_total', 0)} hari kerja.",
            jabatan.syarat_berikut(st)]
    if done_today:
        info.append("Hari ini kamu sudah masuk kerja.")

    def pick(v):
        if v == "kerja":
            from minigames import TimingScene
            if not f.get("kantor_1"):
                f["kantor_1"] = True
                style = world.KANTOR_STYLE.get(st["job"], "kantor")
                first = {
                    "kafe": ("[senyum]Selamat datang di hari pertama! Ini apronmu. Mesin kopinya di sebelah sana.",
                             "(Apron sendiri, namaku tersulam di dadanya. Ibu, aku berhasil.)"),
                    "gudang": ("[senyum]Selamat datang di hari pertama! Ini rompi dan sarung tanganmu. Rak A sampai F tanggung jawabmu.",
                               "(Rompi dengan namaku sendiri. Ibu, aku berhasil.)"),
                    "pabrik": ("[senyum]Selamat datang di hari pertama! Ini helm dan seragammu. Keselamatan nomor satu.",
                               "(Helm dengan namaku sendiri. Ibu, aku berhasil.)"),
                    "hotel": ("[senyum]Selamat datang di hari pertama! Ini seragam dan papan namamu. Senyum ke tamu, ya.",
                              "(Papan nama dengan namaku sendiri. Ibu, aku berhasil.)"),
                }.get(style, ("[senyum]Selamat datang di hari pertama! Ini meja kerjamu.",
                              "(Meja sendiri. Kursi sendiri. Ibu, aku berhasil.)"))
                scene.say([("HRD", first[0]),
                           ("HRD", "Di sini kita kerja tim. Jujur, tepat waktu, dan jangan malu bertanya."),
                           ("{N}", "[senyum]" + first[1])],
                          lambda: scene.game.change(job_scene(scene, st["job"], lambda r: work_done(scene, r))))
                return
            scene.game.change(job_scene(scene, st["job"], lambda r: work_done(scene, r)))
        elif v == "keluar":
            c = world.COMPANIES[st["job"]]

            def yakin(w):
                if w != "ya":
                    return
                gaji = int(base_salary(st) * min(st.get("work_days", 0), 5) / 5)
                st["money"] += gaji
                st["job"] = None
                st["work_days"] = 0
                f["nganggur"] = st["day"]
                save_game(st)
                scene.say([("HRD", "Baik, surat pengunduran dirimu kami terima. Terima kasih atas kerjanya selama ini."),
                           ("HRD", f"Sisa gaji minggu ini {rupiah(gaji)} sudah kami transfer."),
                           ("{N}", "(Sekarang aku harus cari kerja baru. Utang dan kebutuhan rumah tetap jalan.)"),
                           ("", "Kamu menganggur. Lamar kerja baru di Pusat Karir (Pagi/Siang).")])
            scene.menu = Menu("YAKIN RESIGN?", [("Ya, resign dari " + c["name"], "ya"), ("Tidak jadi", "tidak")],
                              yakin, lambda: None,
                              ["Gaji berhenti. Sisa gaji minggu ini dibayar. Cari kerja baru di Pusat Karir.",
                               "Bunga utang & kebutuhan keluarga tetap berjalan."])
        elif v == "resign":
            f["resign"] = True
            scene.say([("HRD", "Sayang sekali. Tapi saya doakan usahamu sukses."),
                       ("Laras", "Kamu yakin? ...Ya Allah, makasih sudah percaya sama mimpiku. Kita besarkan bareng, ya!"),
                       ("", "Mulai sekarang, bantu jaga kedai memberi hasil penuh. Gaji kantor berhenti.")])
    scene.menu = Menu("KANTOR - " + world.COMPANIES[st["job"]]["name"].upper(), opts, pick, lambda: None, info,
                      width=1000)


def work_done(scene, r):
    st = scene.st
    f = st["flags"]
    f["work_day"] = st["day"]
    st["work_days"] = st.get("work_days", 0) + 1
    st["work_total"] = st.get("work_total", 0) + 1
    st["energy"] = max(0, st["energy"] - 35)
    st["slot"] = min(3, st["slot"] + 2)
    if st.get("bersih", 100) < 35:
        st["rep"] = max(0, st["rep"] - 1)
        bau = True
    else:
        bau = False
    frac = r.get("frac", r["perfect"] / 12)
    frac = max(0.0, min(1.0, frac))
    import jabatan
    bonus = int(int(frac * 12) * 5000 * jabatan.kali(st))      # bonus kinerja ikut naik bersama jabatan
    st["money"] += bonus + (r.get("money", 0) // 4 if "frac" in r else 0)
    lines = [f"Hari kerja selesai. Kinerja {int(frac * 100)}%.",
             f"Bonus kinerja {rupiah(bonus)}. Masuk minggu ini: {st['work_days']}/5 hari."]
    if "frac" in r and r.get("money"):
        lines.append(f"Tip & insentif: {rupiah(r['money'] // 4)}")
    if bau:
        lines.append("Rekan kerja menutup hidung... kamu belum mandi. Reputasi -1")
    if frac >= 0.75:
        st["rep"] += 1
        lines.append("Atasan memujimu di rapat. Reputasi +1")
    import jabatan
    lines += jabatan.cek_naik(st, frac)
    scene.result("PULANG KERJA", lines)


# ================================================================== hari baru
def new_day(st):
    out = []
    f = st["flags"]
    r_ = rel(st)
    ev = st.setdefault("events", [])
    since = st["day"] - st.get("b2", st["day"])
    if st.get("debt", 0) > 0:
        bunga = int(st["debt"] * BUNGA) // 1000 * 1000
        st["debt"] += bunga
        out.append(f"Bunga pinjol bertambah {rupiah(bunga)}. Utang sekarang {rupiah(st['debt'])}.")
        if st["debt"] >= PINJOL_KALAH:
            ev.append("end_pinjol")
    if st["day"] >= st.get("salary_day", 9999):
        st["salary_day"] = st["day"] + 7
        if not f.get("resign") and st.get("job"):
            wd = st.get("work_days", 0)
            pay = int(base_salary(st) * min(wd, 5) / 5) + max(0, wd - 5) * base_salary(st) // 10
            st["money"] += pay
            out.append(f"GAJIAN! Masuk {wd} hari minggu ini: {rupiah(pay)}.")
            st["work_days"] = 0
            if wd <= 1:                                    # hampir tidak pernah masuk seminggu ini
                st["zero_weeks"] = st.get("zero_weeks", 0) + 1
                if st["zero_weeks"] >= 2:
                    out.append("Atasan: \"Dua minggu berturut-turut kamu hampir tidak masuk. Cukup.\"")
                    ev.append("end_dipecat")
                else:
                    out.append(f"Atasan: \"Minggu ini kamu cuma masuk {wd} hari. PERINGATAN TERAKHIR: "
                               "minggu depan begini lagi, kamu dipecat.\"")
            else:
                st["zero_weeks"] = 0
    if st["day"] == st.get("spp_due", 9999):
        if not f.get("spp_lunas"):
            st["rep"] = max(0, st["rep"] - 2)
            out.append("SPP Dinda belum dibayar. Reputasi -2.")
            ev.append("spp_telat")
        f["spp_lunas"] = False
        st["spp_due"] = st["day"] + SPP_TIAP
    # alur cerita berurutan
    beats = [(2, "dinda_cireng"), (3, "jodoh_p" if st.get("gender") == "p" else "penjamin"),
             (4, "ibu_cincin"), (7, "ibu_sakit"), (9, "bapak_diusir")]
    for d, key in beats:
        if since >= d and not f.get("beat_" + key):
            f["beat_" + key] = True
            ev.append(key)
            break
    mq = st.get("mq", 0)
    if mq >= 12 and r_.get("laras", 0) >= 60 and not f.get("beat_kebakaran"):
        f["beat_kebakaran"] = True
        ev.append("kebakaran")
    import rumah_tangga                    # masa awal nikah bertahap: bulan madu ... hamil (+15) ... ngidam
    rumah_tangga.new_day(st, ev)
    if f.get("bapak_berubah_siap") and not f.get("beat_bapak_berubah") and mq >= 12:
        f["beat_bapak_berubah"] = True
        ev.append("bapak_berubah")
    import kisah
    kisah.new_day(st, since, ev, out)
    import bangun_rumah
    bangun_rumah.new_day(st, ev, out)
    import sampingan
    sampingan.new_day(st, ev)
    import misi_kota
    misi_kota.new_day(st, ev)
    # kejadian acak
    if mq <= 13 and not f.get("bapak_pergi") and random.random() < 0.25:
        ev.append("bapak_minta")
    elif st.get("debt", 0) > 0 and random.random() < 0.5:
        out.append("SMS: \"BAYAR HUTANG BAPAK ANDA. KAMI TAHU ALAMAT KOS ANDA.\"")
    # Rani: paling banyak satu ulah per hari (selama masih pacaran)
    if mq in (9, 10) and not f.get("rani_putus") and f.get("rani_ulah_day") != st["day"]:
        pilihan = []
        if since >= 5 and not f.get("rani_pinjol"):
            pilihan.append(("rani_pinjol", 0.35))
        if (r_.get("laras", 0) > 0 or any(k.startswith("laras_talk_") for k in f)) and not f.get("rani_cemburu"):
            pilihan.append(("rani_cemburu", 0.30))
        pilihan += [("rani_transfer", 0.22), ("rani_sakit", 0.12), ("rani_dugem", 0.18)]
        for nama, peluang in pilihan:
            if random.random() < peluang:
                f["rani_ulah_day"] = st["day"]
                ev.append(nama)
                break
    if st.get("debt", 0) >= DC_BATAS and f.get("dc_day") != st["day"]:
        ev.append("dc")
    if mq in (9, 10) and not f.get("rani_jujur") and random.random() < 0.45:
        r_["rani"] = max(0, r_.get("rani", 45) - 3)
        out.append(random.choice([
            "Rani: \"Motor temen-temenku udah pada dimodif. Cuma punyaku yang standar. Malu, tahu.\"",
            "Rani: \"Rokokku habis lagi. Kamu kan baru gajian, Sayang.\"",
            "Rani: \"Kamu kirim uang ke keluargamu terus. Buat kita kapan?\"",
        ] if cowo_toxic(st) else [
            "Rani: \"Temen-temenku udah pada nikah. Aku capek ditanya kapan.\"",
            "Rani: \"Mama minta mahar 30 juta. Katanya biar nggak malu sama keluarga besar.\"",
            "Rani: \"Kamu kirim uang ke keluargamu terus. Buat masa depan kita kapan?\"",
        ]))
    if mq == 10 and st["day"] >= f.get("rani_deadline", 999) and not f.get("rani_putus"):
        ev.append("rani_putus")
    if mq >= 12 and random.random() < 0.35:
        pilih = ["Dinda: \"Kak, Dinda masuk 3 besar di kelas! Makasih ya udah semangatin Dinda.\""]
        if f.get("married"):
            pilih += ["Laras: \"Sayang, bekal makan siangmu ketinggalan di meja. Aku antar, ya.\"",
                      "Ibu: \"Nak, salam buat Laras. Bilang Ibu kangen masakannya.\"",
                      "Laras: \"Kedai ramai hari ini! Nanti malam kita hitung tabungan rumah bareng, ya.\""]
        else:
            pilih += ["Laras: \"Pagi! Hari ini bikin kue lumpur pandan. Mampir ya kalau sempat.\"",
                      "Ibu: \"Nak, tadi dagangan Ibu laris. Ibu sisihkan sedikit buat kamu nikah nanti, hehe.\""]
        if st.get("job"):
            pilih.append("Laras: \"Jangan lupa makan siang. Kerja boleh capek, tapi jangan sakit.\"")
        else:
            pilih.append("Laras: \"Nggak apa-apa lagi cari kerja. Kamu pasti dapat yang lebih baik.\"")
        out.append(random.choice(pilih))
    return out


# ================================================================== HP
LARAS_CHAT = [
    "Dulu waktu aku 10 tahun, ayahku pergi dan nggak pernah pulang. Ibu yang jualan kue keliling buat kami.",
    "Resep kue lumpur di kedai itu resep almarhumah nenekku. Tiap bikin, rasanya kayak dipeluk nenek.",
    "Aku pernah bangkrut sekali. Ditipu supplier. Tapi aku mulai lagi dari sepeda dan termos.",
    "Kamu tahu kenapa aku nyaman sama kamu? Kamu nggak pernah malu cerita soal keluargamu.",
    "Mimpiku sederhana: kedai yang ramai, rumah kecil yang hangat, dan nggak ada yang pergi lagi.",
]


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
    opts.append(("Kirim Rp 100.000 untuk Ibu", "ibu", st["money"] >= 100000))
    opts.append(("Telepon Ibu", "telepon"))
    mq = st.get("mq", 0)
    if mq in (9, 10) and not f.get("chat_rani_" + str(st["day"])):
        opts.append(("Chat Rani", "rani"))
    if mq >= 12 and not f.get("chat_laras_" + str(st["day"])):
        opts.append(("Chat Laras", "laras"))
    opts.append(("Tutup HP", "no"))
    info = [f"Saldo {rupiah(st['money'])}.  Utang {rupiah(debt)}.  Gajian hari ke-{st.get('salary_day', '-')}"
            f"  (masuk kerja {st.get('work_days', 0)}/5)."]

    def pick(v):
        r_ = rel(st)
        if v == "debt200":
            pay_debt(scene, 200000)
        elif v == "debtall":
            pay_debt(scene, debt)
        elif v == "spp":
            st["money"] -= SPP
            f["spp_lunas"] = True
            scene.sfx.play("coin")
            scene.say([("Dinda", "Makasih, Kak. Dinda janji nggak akan sia-siain. Nanti Dinda yang gantian jagain Kakak.")])
        elif v == "telepon":
            import ibu
            scene.say([("", "Tuut... tuut... Halo? Assalamualaikum, Nak?")] + ibu.talk(st))
        elif v == "ibu":
            st["money"] -= 100000
            st["rep"] += 1
            f["kirim_ibu"] = f.get("kirim_ibu", 0) + 1
            scene.sfx.play("coin")
            scene.say([("Ibu", "Ya Allah, Nak... Ibu bisa kulakan lagi besok. Kamu sendiri sudah makan? (Reputasi +1)")])
        elif v == "rani":
            f["chat_rani_" + str(st["day"])] = True
            r_["rani"] = r_.get("rani", 45) + 2
            scene.say([("Rani", random.choice([
                "Aku lihat cincin di mal, 8 juta. Kode keras, ya.",
                "Kamu tuh baik. Tapi baik aja nggak cukup buat nikah, Sayang.",
                "Aku juga capek, tahu. Tiap hari Mama bandingin aku sama sepupuku yang udah nikah."]))])
        elif v == "laras":
            f["chat_laras_" + str(st["day"])] = True
            k = f.get("laras_chat_n", 0)
            f["laras_chat_n"] = k + 1
            r_["laras"] = min(100, r_.get("laras", 0) + 6)
            import phone
            msg = LARAS_CHAT[k] if k < len(LARAS_CHAT) else random.choice(phone.LARAS_RANDOM)
            scene.say([("Laras", msg), ("", "Hati Laras +6.")], lambda: check_progress(scene))
    return Menu("HP", opts, pick, lambda: None, info, width=1000)


def pay_debt(scene, amount):
    st = scene.st
    amount = min(amount, st.get("debt", 0))
    st["money"] -= amount
    st["debt"] -= amount
    scene.sfx.play("coin")
    if st["debt"] <= 0:
        st["debt"] = 0
        st["rep"] += 3
        scene.say([("", "Pembayaran terakhir terkirim. Notifikasi: \"PINJAMAN ANDA TELAH LUNAS\"."),
                   ("{N}", "(Lunas. Benar-benar lunas.)"),
                   ("Ibu", "Alhamdulillah... Nak, Ibu nggak tahu harus ngomong apa. Ibu cuma bisa doain kamu."),
                   ("Dinda", "KAKAK HEBAT! Dinda bangga banget punya Kakak!"),
                   ("Bapak", "Ya sudah. Memang sudah tugasmu."),
                   ("{N}", "(Bahkan sekarang pun, Bapak tidak bilang terima kasih.)"),
                   ("", "Utang lunas! Reputasi +3.")], lambda: check_progress(scene))
    else:
        scene.toast(f"Cicilan {rupiah(amount)} terkirim. Sisa utang {rupiah(st['debt'])}.")


def progress(st):
    """Majukan misi bila syaratnya terpenuhi (dari jalan mana pun utang jadi 0). Kembalikan pesan baru."""
    f = st["flags"]
    msgs = []
    if st.get("mq") == 9 and st.get("debt", 1) <= 0:
        st["debt"] = 0
        st["mq"] = 10
        f["rani_deadline"] = st["day"] + 3
        msgs.append("Utang lunas! Misi baru: Rani Minta Kepastian.")
    if st.get("mq") == 12 and rel(st).get("laras", 0) >= 100:
        st["mq"] = 13
        msgs.append("Laras juga menyayangimu. Misi baru: Melamar Laras!")
    if f.get("bapak_tolak", 0) >= 3 and st.get("debt", 1) <= 0:
        f["bapak_berubah_siap"] = True
    return msgs


def check_progress(scene):
    for m in progress(scene.st):
        scene.toast(m)


# ================================================================== kejadian
def _menu(scene, title, opts, pick, info=None):
    from scenes import Menu
    scene.menu = Menu(title, opts, pick, None, info or [], width=980)


def cowo_toxic(st):
    """Tokoh cewek: pacar toxic-nya cowok (Reza). Permintaannya rokok, modif motor, nongkrong."""
    import gender
    return gender.is_p(st)


RANI_BUCIN = 6          # sekian kali menuruti Rani -> ending 'Bucin Sampai Bangkrut'


def turuti_rani(scene):
    """Catat sekali lagi menuruti Rani; kalau sudah kebablasan, ending bucin."""
    f = scene.st["flags"]
    f["rani_turuti"] = f.get("rani_turuti", 0) + 1
    if f["rani_turuti"] >= RANI_BUCIN and not f.get("rani_putus"):
        scene.st.setdefault("events", []).append("end_bucin")


def pesan(st, who, txt):
    st.setdefault("phone", []).append([st["day"], who, txt])


def rani_transfer(scene):
    st = scene.st
    r_ = rel(st)
    amt = random.choice([75000, 100000, 150000])
    if cowo_toxic(st):                         # tokoh cewek: pacar toxic-nya Reza, mintanya rokok & modif motor
        alasan = random.choice(["rokokku habis, beliin dua bungkus ya", "mau modif motor, knalpot racing lagi diskon",
                                "velg motorku mau diganti biar keren", "bensin habis, mau nongkrong sama anak-anak motor",
                                "top up game, lagi ada event", "liquid vape-ku habis"])
    else:
        alasan = random.choice(["skincare-ku habis", "mau beli tas yang lagi diskon",
                                "temenku ulang tahun, malu kalau nggak kasih kado", "paket data habis, nggak bisa chat kamu"])
    pesan(st, "Rani", f"Sayang, transfer {rupiah(amt)} dong. {alasan.capitalize()}. Nanti aku ganti. Janji!")

    def pick(v):
        if v == "kirim":
            st["money"] -= amt
            r_["rani"] = min(100, r_.get("rani", 45) + 5)
            scene.say([("Rani", "[ketawa]Makasih, Sayang! Kamu emang paling ngerti aku. Muah!"),
                       ("", f"Uang -{rupiah(amt)}. Hati Rani +5. (Uangnya tidak pernah diganti.)")])
            turuti_rani(scene)
        else:
            r_["rani"] = max(0, r_.get("rani", 45) - 6)
            scene.say([("{N}", "Ran, aku lagi nabung buat lunasi utang Bapak. Bulan depan aja, ya."),
                       ("Rani", "[marah]Oh gitu. Pelit. Cewek temenku aja patungan modif motor pacarnya."
                        if cowo_toxic(st) else "[marah]Oh gitu. Pelit. Pacar temenku aja beliin HP baru."),
                       ("", "Rani tidak membalas chat seharian. Hati Rani -6.")])
    scene.say([("", "HP bergetar. Pesan dari Rani."),
               ("Rani", f"[senyum]Sayang, transfer {rupiah(amt)} dong. {alasan.capitalize()}. Nanti aku ganti. Janji!")],
              lambda: _menu(scene, "RANI MINTA TRANSFER", [(f"Kirim {rupiah(amt)}", "kirim", st["money"] >= amt),
                                                           ("Tolak dengan halus", "tolak")], pick,
                            ["Rani sudah sering minta, dan belum pernah mengganti."]))


def rani_sakit(scene):
    st = scene.st
    f = st["flags"]
    r_ = rel(st)
    pesan(st, "Rani", "Sayang... aku demam tinggi. Sendirian di kos. Ke sini sekarang ya, please.")

    def pick(v):
        if v == "datang":
            st["energy"] = max(0, st["energy"] - 30)
            st["money"] = max(0, st["money"] - 40000)
            f["lelah"] = f.get("lelah", 0) + 1
            r_["rani"] = min(100, r_.get("rani", 45) + 6)
            scene.say([("", "Kamu naik ojek tengah malam sambil bawa bubur, obat, dan buah. Rp 40.000 melayang."),
                       ("", "Pintu kos dibuka. Rani sehat walafiat, lagi main game online sambil ngerokok. Asbaknya penuh."
                        if cowo_toxic(st) else
                        "Pintu kos dibuka. Rani sehat walafiat, lagi nonton drama Korea sambil makan seblak."),
                       ("Rani", "[ketawa]Hehe, aku cuma kangen. Kalau nggak bilang sakit, kamu nggak bakal datang."),
                       ("", "Kamu pulang jam tiga pagi. Energi -30, kecapekan bertambah.")])
            turuti_rani(scene)
        else:
            r_["rani"] = max(0, r_.get("rani", 45) - 5)
            scene.say([("{N}", "Ran, minum obat dulu ya. Besok pagi sebelum kerja aku mampir bawa bubur."),
                       ("Rani", "[marah]Kamu nggak sayang aku! Kalau aku kenapa-kenapa gimana?!"),
                       ("", "Paginya, story Rani di media sosial: nongkrong di kafe sampai subuh. Hati Rani -5.")])
    scene.say([("", "Jam sebelas malam. HP berdering terus."),
               ("Rani", "[sedih]Sayang... aku demam tinggi. Sendirian di kos. Ke sini sekarang ya, please...")],
              lambda: _menu(scene, "RANI BILANG SAKIT", [("Datang malam ini juga", "datang"),
                                                         ("Besok pagi saja, sekarang istirahat", "tolak")], pick,
                            ["Besok kamu harus masuk kerja pagi."]))


def rani_pinjol(scene):
    st = scene.st
    f = st["flags"]
    r_ = rel(st)
    f["rani_pinjol"] = True
    jumlah = 1000000
    st["debt"] = st.get("debt", 0) + jumlah
    pesan(st, "PinjamCepat", f"Yth. {st.get('name')}, pinjaman Rp 1.000.000 atas nama Anda telah cair. Jatuh tempo 7 hari.")

    def pick(v):
        if v == "tegas":
            r_["rani"] = max(0, r_.get("rani", 45) - 20)
            st["rep"] += 1
            scene.say([("{N}", "Ran. Kamu pakai KTP-ku buat pinjol tanpa bilang. Itu bukan hal kecil."),
                       ("Rani", "[marah]Ih, lebay! Cuma sejuta! Nanti juga aku bayar... kalau ada."),
                       ("{N}", "Aku sudah menanggung utang Bapak. Aku nggak mau menanggung kebohongan juga."),
                       ("", "Rani menutup telepon. Utang +Rp 1.000.000 tetap atas namamu. Hati Rani -20, Reputasi +1.")])
        else:
            r_["rani"] = min(100, r_.get("rani", 45) + 3)
            scene.say([("{N}", "...Ya sudah, Ran. Nanti aku yang cicil."),
                       ("Rani", "[senyum]Tuh kan, kamu emang baik banget. Makanya aku sayang!"),
                       ("", "Utang +Rp 1.000.000 atas namamu. Kamu menelan semuanya sendirian.")])
            turuti_rani(scene)
    scene.say([("", "SMS masuk: \"Pinjaman Rp 1.000.000 atas nama Anda telah cair. Jatuh tempo 7 hari.\""),
               ("{N}", "[kaget]Pinjaman apa?! Aku nggak pernah daftar!"),
               ("Rani", "[senyum](telepon) Eh... iya, itu aku, Sayang. Aku pinjam KTP-mu yang kamu taruh di tasku. Buat bayar arisan."),
               ("Rani", "[senyum]Kan kamu udah kerja. Kamu aja yang bayar ya, Sayang? Please?")],
              lambda: _menu(scene, "PINJOL ATAS NAMAMU", [("Tegas: ini tidak boleh terjadi lagi", "tegas"),
                                                          ("Diam saja, bayar sendiri", "diam")], pick,
                            ["Utang Rp 1.000.000 sudah tercatat atas namamu (bunga harian)."]))


def rani_cemburu(scene):
    st = scene.st
    f = st["flags"]
    r_ = rel(st)
    f["rani_cemburu"] = True

    def pick(v):
        if v == "bela":
            r_["rani"] = max(0, r_.get("rani", 45) - 12)
            r_["laras"] = min(100, r_.get("laras", 0) + 5)
            scene.say([("{N}", "Ran, cukup. Laras nggak salah apa-apa. Aku cuma beli kue di sini."),
                       ("Rani", "[marah]Oh, jadi belain dia?! Oke! Lihat aja nanti!"),
                       ("Laras", "[sedih](pelan) Makasih ya... maaf jadi bikin ribut."),
                       ("", "Hati Rani -12, Hati Laras +5.")])
        else:
            r_["laras"] = max(0, r_.get("laras", 0) - 10)
            r_["rani"] = min(100, r_.get("rani", 45) + 4)
            scene.say([("{N}", "...Maaf, Ran. Ayo pulang."),
                       ("", "Kamu menunduk dan pergi. Di balik etalase, Laras merapikan kue dengan tangan gemetar."),
                       ("", "Hati Laras -10.")])
            turuti_rani(scene)
    scene.say([("", "Siang itu kamu mampir ke Kedai Kue Laras. Tiba-tiba pintu kedai terbanting."),
               ("Rani", "[marah]Oh, jadi ini?! Chat aku nggak dibales, tapi bisa ketawa-ketiwi di sini!"),
               ("Rani", "[marah]Dan kamu! Jualan kue apa jualan senyum?! Jangan dekat-dekat pacar orang!"),
               ("Laras", "[kaget]Mbak, saya cuma melayani pembeli..."),
               ("", "Semua pengunjung kedai menoleh. Suasana jadi sangat canggung.")],
              lambda: _menu(scene, "RANI CEMBURU", [("Bela Laras, minta Rani berhenti", "bela"),
                                                    ("Diam, ikut Rani pulang", "diam")], pick,
                            ["Laras tidak salah apa-apa."]))


def rani_dugem(scene):
    st = scene.st
    f = st["flags"]
    r_ = rel(st)
    cost = 150000

    def pick(v):
        if v == "ikut":
            turuti_rani(scene)
            buka_diskotik(scene, cost)
        else:
            r_["rani"] = max(0, r_.get("rani", 45) - 5)
            scene.say([("{N}", "Ran, besok aku masuk pagi. Utang Bapak juga belum lunas. Lain kali, ya."),
                       ("Rani", "[marah]Ih, ngebosenin! Ya udah, aku pergi sama temen-temen aja."),
                       ("", "Kamu tidur cukup malam ini. Hati Rani -5.")])
    scene.say([("Rani", "[ketawa](telepon, jam sepuluh malam) Sayaaang! Ke diskotik yuk, temen-temenku udah nunggu di Neon 99!"),
               ("Rani", "[ketawa]Nanti kamu yang bayarin ya, gajimu kan baru turun. Hehe."),
               ("{N}", "(Besok masuk kerja pagi... dan uangnya buat cicil utang.)")],
              lambda: _menu(scene, "RANI NGAJAK DUGEM", [(f"Ikut & bayarin ({rupiah(cost)})", "ikut", st["money"] >= cost),
                                                         ("Tolak, besok kerja", "tolak")], pick,
                            ["Ikut bikin Rani senang, tapi menguras uang, energi & badan.", "Di diskotik Rani terus pesan, kamu yang bayar."]))


DUGEM_BIAYA = 150000


def buka_diskotik(scene, cost=DUGEM_BIAYA):
    """Masuk Diskotik Neon 99 bersama Rani (atau Reza untuk tokoh cewek)."""
    import data
    import gender
    import world
    import diskotik
    from diskotik import DiskotikScene
    st = scene.st
    g = scene.game
    g.change(DiskotikScene(g, dugem_selesai(scene), gender.cast("Rani"), world.LOOKS.get(gender.cast("Rani")),
                           st["money"], cost, dict(data.PLAYER_LOOK),
                           diskotik.PESANAN_COWO if cowo_toxic(st) else diskotik.PESANAN))


def bisa_ajak_dugem(st):
    """Pemain boleh mengajak dugem duluan lewat chat: masih pacaran dengan Rani, belum dugem hari ini, uang cukup."""
    f = st["flags"]
    return (st.get("mq", 0) in (9, 10) and not f.get("rani_putus") and f.get("dugem_ajak_day") != st["day"]
            and st["money"] >= DUGEM_BIAYA)


def ajak_dugem(scene):
    """Dipanggil setelah Rani membalas ajakan dugem dari HP."""
    st = scene.st
    st["flags"]["dugem_ajak_day"] = st["day"]
    rel(st)["rani"] = min(100, rel(st).get("rani", 45) + 3)
    scene.say([("", "Jam sepuluh malam kamu menjemput Rani. Dandanannya sudah siap sejak sore, katanya."),
               ("Rani", "[ketawa]Tumben banget kamu yang ngajak! Gitu dong, Sayang. Nanti aku pesan yang enak-enak, ya."),
               ("{N}", "(Malam ini aku yang mau. Tapi dompetku tetap dompetku. Jangan kebablasan.)")],
              lambda: buka_diskotik(scene))


def dugem_selesai(scene):
    """Hasil malam di diskotik: tagihan dibayar, badan remuk; Rani senang kalau ditemani sampai subuh."""
    def done(r):
        st = scene.st
        f = st["flags"]
        r_ = rel(st)
        st["money"] = max(0, st["money"] - r["tagihan"])
        awal = r["pulang_awal"]
        st["energy"] = max(0, st["energy"] - (20 if awal else 40))
        st["rep"] = max(0, st["rep"] - 1)
        f["lelah"] = f.get("lelah", 0) + (1 if awal else 2)
        st["bersih"] = max(0, st.get("bersih", 100) - (15 if awal else 30))
        f["diskotik_n"] = f.get("diskotik_n", 0) + 1
        if awal:
            hati = -3
            kata = "Rani pulang diantar temannya. Chat terakhirnya: 'Kamu tuh nggak asik.'"
        else:
            hati = min(15, 5 + r["pas"] // 6) - (8 if r.get("habis") else 0)
            kata = ("Saldomu habis di tengah malam. Rani manyun sampai pagi." if r.get("habis") else
                    "Rani tertawa sepanjang jalan pulang. Kamu yang bayar semuanya.")
        r_["rani"] = max(0, min(100, r_.get("rani", 45) + hati))
        scene.result("MALAM DI DISKOTIK", [f"Tagihan {rupiah(r['tagihan'])}, pulang jam {r['jam']}. Joget pas {r['pas']} kali.",
                                           kata,
                                           f"Energi -{20 if awal else 40}, Reputasi -1, Hati Rani {hati:+d}. Besok kepalamu berat."],
                     good=False)
    return done


def run_event(scene, ev):
    import kisah
    import gender
    rani_ev = {"rani_dugem": rani_dugem, "rani_transfer": rani_transfer, "rani_sakit": rani_sakit,
               "rani_pinjol": rani_pinjol, "rani_cemburu": rani_cemburu}
    if ev in rani_ev:
        rani_ev[ev](scene)
        return
    if ev.startswith("mk_"):
        import misi_kota
        misi_kota.event(scene, ev)
        return
    if ev.startswith("sq_"):
        import sampingan
        sampingan.event(scene, ev)
        return
    if ev.startswith("rumah_"):
        import bangun_rumah
        bangun_rumah.event(scene, ev)
        return
    if ev in ("bulan_madu", "ribut_uang", "mertua", "ngidam", "hamil", "lebaran"):
        import rumah_tangga
        rumah_tangga.event(scene, ev)
        return
    if ev == "end_bucin":
        import akhir
        akhir.bucin(scene)
        return
    if ev == "jodoh_p":
        gender.dijodohkan(scene)
        return
    if ev == "penjamin":
        gender.penjamin(scene)
        return
    if ev in kisah.EVENTS:
        kisah.run_event(scene, ev)
        return
    st = scene.st
    f = st["flags"]
    r_ = rel(st)
    if ev == "bapak_minta":
        amt = random.choice([150000, 200000, 300000])

        def pick(v):
            if v == "kasih":
                st["money"] -= amt
                f["bapak_kasih"] = f.get("bapak_kasih", 0) + 1
                if random.random() < 0.55:
                    st["debt"] = st.get("debt", 0) + 400000
                    scene.say([("", "Tiga hari kemudian, notifikasi pinjol baru masuk atas nama Bapak. "
                                    "Uangmu habis di aplikasi judi. Utang +" + rupiah(400000) + ".")])
                else:
                    scene.say([("Bapak", "[ketawa]Nah gitu, baru anak Bapak.")])
            else:
                f["bapak_tolak"] = f.get("bapak_tolak", 0) + 1
                scene.say([("Bapak", "Anak durhaka! Dibesarkan susah payah, sekarang pelit sama orang tua!"),
                           ("{N}", "Pak, aku bukan pelit. Aku bayar utang Bapak, SPP Dinda, kebutuhan Ibu."),
                           ("{N}", "Tapi uang buat judi, aku nggak akan kasih. Itu bukan berbakti, Pak. Itu ikut menjerumuskan."),
                           ("Ibu", "(pesan, larut malam) Nak, Ibu dengar semuanya. Kamu benar. Ibu bangga.")],
                          lambda: check_progress(scene))
        scene.say([("Bapak", f"Nak, Bapak butuh {rupiah(amt)}. Penting! Jangan banyak tanya."),
                   ("{N}", "(Selalu \"penting\". Tidak pernah bilang untuk apa.)")],
                  lambda: _menu(scene, "BAPAK MINTA UANG", [(f"Kasih {rupiah(amt)}", "kasih", st["money"] >= amt),
                                                            ("Tolak dengan tegas", "tolak")], pick,
                                ["Menolak itu berat. Memberi pun belum tentu menolong."]))
    elif ev == "dinda_cireng":
        scene.say([("", "Kamu menelepon Dinda. Di belakang suaranya ramai anak-anak."),
                   ("{N}", "Dik, kamu di mana? Kok berisik?"),
                   ("Dinda", "[senyum]Eh... Dinda lagi jualan cireng di kantin, Kak. Titip ke Bu Kantin, untungnya lumayan."),
                   ("Dinda", "[ketawa]Tadi dapat dua puluh ribu! Dinda kirim ke Kakak, ya. Buat ongkos."),
                   ("{N}", "Dik... uangnya buat kamu jajan aja."),
                   ("Dinda", "[senyum]Nggak mau. Kakak udah nanggung semuanya. Dinda juga mau ikut nanggung, walau sedikit."),
                   ("", "Kamu menerima Rp 20.000. Nilainya kecil, tapi rasanya lebih berat dari gaji sebulan.")])
        st["money"] += 20000
    elif ev == "ibu_cincin":
        st["debt"] = max(0, st.get("debt", 0) - 400000)

        def pick(v):
            if v == "janji":
                f["cincin_janji"] = True
                scene.say([("{N}", "Bu, aku janji. Cincin itu akan kutebus. Itu cincin pernikahan Ibu."),
                           ("Ibu", "...Iya, Nak. Ibu tunggu. (Tebus cincin di Pasar Desa: " + rupiah(CINCIN) + ")")])
            else:
                scene.say([("{N}", "(Maafkan aku, Bu. Aku belum sanggup menjanjikan apa-apa.)")])
        scene.say([("", "Saat menelepon Ibu, kamu memperhatikan sesuatu di foto profil WhatsApp-nya yang baru."),
                   ("{N}", "Bu... cincin Ibu mana? Cincin kawin yang selalu Ibu pakai?"),
                   ("Ibu", "[sedih]...Ibu jual, Nak. Kemarin penagih datang ke pasar, teriak-teriak di depan lapak."),
                   ("Ibu", "Ibu malu. Ibu jual ke toko emas, empat ratus ribu. Langsung Ibu setor ke cicilan Bapak."),
                   ("{N}", "Bu..."),
                   ("Ibu", "[senyum]Nggak apa-apa. Cincin itu cuma benda. Yang penting kamu nggak usah nanggung semuanya sendiri."),
                   ("", "Utang berkurang Rp 400.000. Tapi dadamu terasa sesak.")],
                  lambda: _menu(scene, "CINCIN IBU", [("Janji akan menebus cincin Ibu", "janji"),
                                                       ("Diam saja", "diam")], pick))
    elif ev == "ibu_sakit":
        cost = 500000

        def pick(v):
            if v == "bayar":
                st["money"] -= cost
                f["ibu_dirawat"] = True
                scene.say([("", "Kamu langsung transfer dan pulang naik kapal malam itu juga."),
                           ("Ibu", "(lemas) Kamu jauh-jauh pulang... Ibu cuma kecapekan, Nak."),
                           ("{N}", "Bu, mulai sekarang jangan jualan dari subuh lagi. Biar aku yang kerja."),
                           ("Ibu", "[senyum]Iya, iya. Kamu persis almarhum kakekmu. Keras kepala kalau sayang.")])
            else:
                st["rep"] = max(0, st["rep"] - 2)
                f["ibu_telat"] = True
                scene.say([("Dinda", "[sedih]Kak... Ibu dirawat pakai uang pinjaman tetangga. Dinda yang jaga di puskesmas."),
                           ("{N}", "(Aku harus lebih kuat. Ini tidak boleh terulang.) Reputasi -2.")])
        scene.say([("Dinda", "[kaget]KAK! Ibu pingsan di pasar! Sekarang di puskesmas!"),
                   ("Dinda", "[sedih]Kata bidan kecapekan dan darah tinggi. Harus dirawat dua hari, biayanya lima ratus ribu..."),
                   ("Bapak", "(dari belakang) Bapak nggak punya uang. Kamu kan sudah kerja.")],
                  lambda: _menu(scene, "IBU SAKIT", [(f"Bayar biaya puskesmas {rupiah(cost)}", "bayar",
                                                      st["money"] >= cost), ("Belum ada uang", "nanti")], pick))
    elif ev == "bapak_diusir":
        f["bapak_pergi"] = True
        scene.say([("Dinda", "[sedih]Kak, Bapak diusir dari pos ronda sama warga. Ketahuan main judi online pakai HP orang."),
                   ("Dinda", "Sekarang Bapak tidur di rumah Pakde. Nggak mau pulang. Malu katanya."),
                   ("Ibu", "[normal]Biarkan dulu, Nak. Mungkin Bapakmu perlu jatuh dulu supaya bisa bangun."),
                   ("{N}", "(Untuk pertama kalinya, rumah terasa lebih tenang tanpa Bapak. Dan itu menyedihkan.)")])
    elif ev == "bapak_berubah":
        f["bapak_berubah"] = True
        scene.say([("", "Sebuah nomor asing menelepon. Ternyata Bapak, pakai HP Pakde."),
                   ("Bapak", "Nak... Bapak sudah dua bulan nggak main judi. Bapak kerja jadi kuli bangunan sama Pakde."),
                   ("Bapak", "Kamu benar. Waktu kamu menolak, Bapak marah. Tapi Bapak juga malu."),
                   ("Bapak", "Bapak minta maaf. Sama kamu, sama Ibumu, sama Dinda. Bapak nggak minta apa-apa lagi."),
                   ("{N}", "...Pak. Aku cuma mau Bapak pulang ke Ibu. Itu saja."),
                   ("", "Malam itu kamu menangis lama. Bukan karena sedih.")])
    elif ev == "dc":
        import fx
        from engine import SW, SH
        fx.boom(SW // 2, SH // 3, "BRAK! BRAK!", 1.1, (255, 90, 80))
        fx.shake(10)
        f["dc_day"] = st["day"]

        def pick(v):
            if v == "lawan":
                from fight import FightScene
                import data
                scene.game.change(FightScene(scene.game, data.player_fighter(st), data.fighter("dc"), cpu=True,
                                             on_end=lambda w: dc_done(scene, w), level=2, arena="gang"))
            else:
                pay = min(st["money"], 300000)
                st["money"] -= pay
                st["debt"] = max(0, st["debt"] - pay)
                scene.say([("Debt Collector", f"{rupiah(pay)} dulu. Minggu depan kami datang lagi. Ingat!")])
        scene.say([("", "Pintu kos digedor keras. Dua pria berjaket kulit berdiri di depan."),
                   ("Debt Collector", "Mana bapakmu?! Utang " + rupiah(st.get("debt", 0)) + "! Kamu penjaminnya!"),
                   ("", "Tetangga kos mengintip dari balik pintu. Pemilik kos menatapmu tajam.")],
                  lambda: _menu(scene, "DEBT COLLECTOR", [("Bayar seadanya (maks Rp 300.000)", "bayar"),
                                                          ("Usir mereka (gelut)", "lawan")], pick))
    elif ev == "spp_telat":
        scene.say([("Dinda", "[sedih]Kak, tadi Dinda dipanggil ke ruang BK. Disuruh berdiri di depan kelas. Nggak apa-apa kok."),
                   ("{N}", "(Maaf, Dik. Kakak janji nggak akan telat lagi.)")])
    elif ev == "rani_putus":
        f["rani_putus"] = True
        st["mq"] = 11
        r_["rani"] = 0
        scene.say([("Rani", "[sedih]Aku udah mikir tiga hari. Aku nggak tidur."),
                   ("Rani", "[sedih]Kamu orang baik. Tapi aku nggak sanggup nikah sama keluargamu. Utangnya, bapakmu..."),
                   ("Rani", "Mama udah nerima lamaran orang lain. Dia PNS. Keluarganya... nggak ribet."),
                   ("{N}", "Ran, tiga tahun kita..."),
                   ("Rani", "Maaf. Semoga kamu ketemu orang yang mau berjuang bareng kamu. Aku bukan orangnya."),
                   ("", "Telepon terputus. Kamu duduk di lantai kos sampai azan subuh."),
                   ("", "BAB 3: HATI YANG PATAH. Mungkin kamu butuh udara segar... dan secangkir kopi.")])
    elif ev == "kebakaran":
        import fx
        from engine import SW, SH
        fx.explode(SW // 2, SH // 2 - 60, 1.4)
        fx.smoke(SW // 2, SH // 2, 24, 1.6)
        def pick(v):
            if v == "dana":
                st["money"] -= 500000
                r_["laras"] = min(100, r_.get("laras", 0) + 20)
                scene.say([("Laras", "[kaget]Ini kebanyakan! ...Aku catat ya. Aku janji kembalikan. (Hati Laras +20)")],
                          lambda: check_progress(scene))
            else:
                st["energy"] = max(0, st["energy"] - 40)
                r_["laras"] = min(100, r_.get("laras", 0) + 20)
                scene.say([("", "Kamu mengecat ulang dinding kedai sampai larut malam, tangan penuh cat."),
                           ("Laras", "[senyum]Kamu tahu? Ini pertama kalinya ada orang yang tinggal waktu aku jatuh. (Hati Laras +20)")],
                          lambda: check_progress(scene))
        scene.say([("Laras", "(menelepon sambil menangis) Kedaiku... korsleting. Dapurnya kebakar."),
                   ("Laras", "[sedih]Oven, kulkas, semua. Aku nggak tahu harus mulai dari mana lagi."),
                   ("{N}", "Aku ke sana sekarang. Tunggu.")],
                  lambda: _menu(scene, "KEDAI LARAS TERBAKAR", [("Bantu dana Rp 500.000", "dana", st["money"] >= 500000),
                                                                ("Bantu bersih-bersih & cat ulang (-40 energi)", "tenaga")],
                                pick))
    elif ev in ("hamil", "lebaran"):                     # adegan penuh, lihat rumah_tangga.event
        import rumah_tangga
        rumah_tangga.event(scene, ev)
    elif ev == "end_pinjol":
        ending(scene, "pinjol")
    elif ev == "end_dipecat":
        ending(scene, "dipecat")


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
        import akhir
        akhir.cedera(st)
        scene.result("KALAH...", [f"Mereka merampas {rupiah(lost)} (dihitung cicilan).",
                                  "Badan memar. Kamu harus lebih kuat lagi."], good=False)


# ================================================================== tempat
def at_pasar(scene, b):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    if st["slot"] >= 3:
        scene.toast("Pasar sudah tutup. Ibu sudah pulang ke rumah.")
        return
    opts = [("Bantu Ibu jualan", "bantu", st["energy"] >= 20), ("Ngobrol dengan Ibu", "ngobrol")]
    import ayam
    opts += ayam.opsi_pasar(st)
    import modif
    opts += modif.opsi_pasar(st)
    if f.get("cincin_janji") and not f.get("cincin_tebus"):
        opts.insert(0, (f"Tebus cincin kawin Ibu di toko emas ({rupiah(CINCIN)})", "cincin", st["money"] >= CINCIN))
    opts.append(("Batal", "no"))

    def pick(v):
        if ayam.pilih_pasar(scene, v):
            return
        if v in ("ibu_jalan", "ibu_hadiah"):
            import modif
            modif.pilih_pasar(scene, v)
            return
        if v == "bantu":
            from minigames import WarungScene
            scene.game.change(WarungScene(scene.game, lambda r: pasar_done(scene, r), 0.8, mode="sayur"))
        elif v == "cincin":
            st["money"] -= CINCIN
            f["cincin_tebus"] = True
            st["rep"] += 2
            scene.say([("", "Kamu menebus cincin itu, lalu berjalan ke lapak Ibu dengan tangan gemetar."),
                       ("{N}", "Bu, tangannya sini."),
                       ("Ibu", "Apa sih, Nak... Ya Allah. Ini... cincin Ibu?!"),
                       ("Ibu", "(menangis di tengah pasar) Kamu ini... Ibu nggak minta, Nak... Ibu nggak minta..."),
                       ("", "Pedagang sebelah ikut menyeka mata. Reputasi +2.")])
        elif v == "ngobrol":
            import ibu
            scene.say(ibu.talk(st))
    scene.menu = Menu("PASAR DESA", opts, pick, lambda: None, ["Ibu berjualan sayur dan bumbu dapur di sini."])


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
    r_ = rel(st)
    if f.get("laras_met") and mq == 11:
        # sudah kenal Laras sebelum putus: kunjungan setelah patah hati tetap memajukan cerita
        st["mq"] = 12
        scene.say([("Laras", "[kaget]Eh, kamu. ...Matamu merah. Ada apa?"),
                   ("{N}", "Rani... kami udah selesai. Hari ini... berat."),
                   ("Laras", "Duduk dulu. Kopinya aku traktir. Kadang yang kita butuhin bukan nasihat, cuma didengerin."),
                   ("", "Kamu bercerita. Tentang utang Bapak, cincin Ibu, Dinda, Rani. Laras mendengarkan tanpa menyela."),
                   ("Laras", "[senyum]Kamu bukan orang gagal. Kamu orang yang lagi menanggung terlalu banyak sendirian."),
                   ("", "Misi baru: Dekat dengan Laras.")])
        return
    if not f.get("laras_met"):
        f["laras_met"] = True
        if mq != 11:                       # kenalan biasa (belum patah hati)
            scene.say([("Laras", "[senyum]Selamat datang di Kedai Kue Laras! Mau kopi atau kue?"),
                       ("{N}", "Kopi hitam satu, sama kue lumpurnya."),
                       ("Laras", "[senyum]Resep nenekku, lho. Kalau enak, mampir lagi, ya.")])
            return
        st["mq"] = 12
        scene.say([("Laras", "Selamat datang! Mau kopi atau kue? ...Mas, maaf, matanya merah. Habis nangis?"),
                   ("{N}", "Kopi hitam satu aja. Hari ini... berat."),
                   ("Laras", "Kopinya aku traktir. Kadang yang kita butuhin bukan nasihat, cuma didengerin."),
                   ("", "Kamu bercerita. Tentang utang Bapak, cincin Ibu, Dinda, Rani. Laras mendengarkan tanpa menyela."),
                   ("Laras", "[senyum]Kamu tahu? Kamu bukan orang gagal. Kamu orang yang lagi menanggung terlalu banyak sendirian."),
                   ("Laras", "[senyum]Mampir lagi, ya. Aku butuh orang buat nyicip resep baru. Hehe.")])
        return
    if st["slot"] >= 3:
        scene.toast("Kedai sudah tutup.")
        return
    day = str(st["day"])
    cewe = st.get("gender") == "p"              # tokoh cewek: Bagas yang ngajak & traktir, kamu pengertian ikut patungan
    biaya_kencan = 35000 if cewe else 75000
    opts = [("Ngobrol dengan Laras", "ngobrol", not f.get("laras_talk_" + day)),
            ("Bantu jaga kedai", "bantu", st["energy"] >= 20),
            (("Bagas ngajak kencan: ikut & patungan (Rp 35.000)" if cewe else "Ajak kencan (Rp 75.000)"), "kencan",
             st["money"] >= biaya_kencan and not f.get("laras_date_" + day))]
    if mq == 13:
        ok = st.get("debt", 0) <= 0 and st["money"] >= NIKAH
        opts.insert(0, (f"LAMAR LARAS ({rupiah(NIKAH)})", "lamar", ok))
        tunda = ("Belum siap menikah. Tetap pacaran, bangun rumah untuk Bapak-Ibu dulu" if st.get("gender") == "p"
                 else "Belum siap menikah. Bangun rumah untuk Ibu dulu")
        opts.insert(1, (tunda, "tunda", st.get("debt", 0) <= 0))
    opts.append(("Batal", "no"))

    def pick(v):
        if v == "ngobrol":
            f["laras_talk_" + day] = True
            r_["laras"] = min(100, r_.get("laras", 0) + 8)
            scene.say([("Laras", random.choice([
                "Pelanggan pertama kedai ini tukang parkir depan. Sampai sekarang dia masih tiap pagi ke sini.",
                "Aku salut sama kamu. Nanggung keluarga itu nggak gampang. Banyak yang kabur.",
                "Kamu pernah mikir nggak, kamu juga boleh capek? Boleh istirahat?",
                "Ceritain soal Dinda dong. Aku pengen kenal adikmu."])), ("", "Hati Laras +8.")],
                lambda: check_progress(scene))
        elif v == "bantu":
            from minigames import WarungScene
            scene.game.change(WarungScene(scene.game, lambda r: kedai_done(scene, r), 1.6 if f.get("resign") else 1.0,
                                          menu="kedai"))
        elif v == "kencan":
            f["laras_date_" + day] = True
            st["money"] -= biaya_kencan
            r_["laras"] = min(100, r_.get("laras", 0) + 15)
            scene.next_slot()
            if cewe:
                scene.say([("Laras", "[senyum](sambil melepas celemek) Kedai tutup sebentar lagi. Jalan, yuk? Aku yang traktir."),
                           ("{N}", "Patungan aja. Kamu kan lagi ngumpulin modal buat kedai."),
                           ("Laras", "[ketawa]Ya udah, separuh-separuh. Tapi es krimnya tetap aku yang bayar."),
                           ("", random.choice([
                               "Kalian makan bakso di pinggir alun-alun, lalu jalan kaki sambil tertawa sampai perut sakit.",
                               "Kalian nonton layar tancap di lapangan. Kamu menyandarkan kepala di bahu Laras.",
                               "Laras memboncengmu keliling kota sore-sore. Langitnya oranye, hatimu hangat."])),
                           ("Laras", "Makasih udah mau patungan. Jarang ada yang ngerti kayak kamu."),
                           ("", f"Kamu ikut patungan {rupiah(biaya_kencan)}. Hati Laras +15.")],
                          lambda: check_progress(scene))
                return
            scene.say([("", random.choice([
                "Kalian makan bakso di pinggir alun-alun, lalu jalan kaki sambil tertawa sampai perut sakit.",
                "Kalian nonton layar tancap di lapangan. Laras menyandarkan kepalanya di bahumu.",
                "Kalian naik motor keliling kota sore-sore. Langitnya oranye, hatimu hangat."])),
                ("Laras", "Makasih, ya. Udah lama aku nggak ketawa selepas ini."), ("", "Hati Laras +15.")],
                lambda: check_progress(scene))
        elif v == "lamar":
            propose(scene)
        elif v == "tunda" and st.get("gender") == "p":
            f["rumah_ibu"] = True
            f["tetap_pacaran"] = True
            st["mq"] = 14
            scene.say([("{N}", "Laras... aku sayang kamu. Tapi rumah Bapak-Ibu bocor, dindingnya retak. Aku mau bangun rumah untuk mereka dulu."),
                       ("{N}", "Aku belum siap menikah. Kamu... mau nunggu?"),
                       ("Laras", "[senyum]Nunggu? Aku bahkan mau bantu. Kita pacaran terus aja, nggak ada yang buru-buru."),
                       ("Laras", "[ketawa]Tapi jangan kaget kalau nanti aku ikut nyicil genteng, ya."),
                       ("", f"Tujuan baru: tabung {rupiah(RUMAH // 2)} untuk rumah Bapak-Ibu di Tanah Kavling. Laras diam-diam ikut menabung.")])
        elif v == "tunda":
            f["rumah_ibu"] = True
            st["mq"] = 14
            scene.say([("{N}", "Laras... aku sayang kamu. Tapi rumah Ibu bocor, dindingnya retak. Ibu tidur kedinginan."),
                       ("{N}", "Aku mau bangun rumah untuk Ibu dulu. Aku nggak tahu butuh berapa lama."),
                       ("Laras", "[senyum](tersenyum, matanya basah) Pergilah. Laki-laki yang sayang ibunya... aku percaya."),
                       ("Laras", "[sedih]Tapi jangan janji aku akan menunggu. Hidup nggak bisa ditebak."),
                       ("", "Tujuan baru: bangun rumah untuk Ibu di Tanah Kavling.")])
    scene.menu = Menu("KEDAI KUE LARAS", opts, pick, lambda: None,
                      [f"Hati Laras: {r_.get('laras', 0)}/100"] if mq >= 12 else None, width=980)


def kedai_done(scene, r):
    st = scene.st
    r_ = rel(st)
    st["energy"] = max(0, st["energy"] - 20)
    r_["laras"] = min(100, r_.get("laras", 0) + 20)
    st["kedai_help"] = st.get("kedai_help", 0) + 1
    share = r["money"] if st["flags"].get("resign") else r["money"] // 2
    st["money"] += share
    scene.next_slot()
    check_progress(scene)
    scene.result("BANTU KEDAI LARAS", [f"Kedai ramai! {r['served']} pembeli dilayani.",
                                      f"Bagian kamu {rupiah(share)}. Hati Laras +20."])


def propose(scene):
    from scenes import DialogScene
    st = scene.st
    f = st["flags"]
    g = scene.game
    st["money"] -= NIKAH
    st["mq"] = 14
    f["married"] = True
    f["married_day"] = st["day"]
    bapak = f.get("bapak_berubah")
    import gender
    if st.get("gender") == "p":
        from city import CityScene
        save_game(st)
        g.change(DialogScene(g, gender.propose_lines_p(bapak), lambda: g.change(CityScene(g))))
        return
    lines = [
        ("kedai", "", "Malam itu, kedai sudah tutup. Lampu gantung masih menyala."),
        ("kedai", "{N}", "Laras. Aku bukan orang kaya. Gajiku pas-pasan, keluargaku penuh masalah."),
        ("kedai", "{N}", "Tapi aku janji pulang setiap hari. Nggak akan pergi seperti ayahmu."),
        ("kedai", "{N}", "Maukah kamu menikah denganku?"),
        ("kedai", "Laras", "[senyum]...Kamu tahu itu satu-satunya janji yang aku butuhin? Iya. Aku mau."),
        ("kontrakan", "", "Seminggu kemudian, kamu bertemu ibunya Laras, Bu Wati, di rumah kontrakan mereka."),
        ("kontrakan", "Bu Wati", "Nak, Ibu nggak minta mahar mahal. Ibu cuma minta satu: jangan pernah tinggalkan anak Ibu."),
        ("kontrakan", "{N}", "[senyum]Saya janji, Bu. Demi Allah."),
        ("masjid", "", "Sebulan kemudian. Akad nikah di Masjid Al-Ikhlas, Desa Rejoso. Sederhana, tapi penuh."),
        ("masjid", "", "\"Saya terima nikahnya Laras...\" Suaramu bergetar. \"SAH!\" seru para saksi."),
        ("masjid", "", "Di saf perempuan paling depan, Ibu menutup mulutnya dengan ujung kerudung. Bahunya berguncang."),
        ("masjid", "Ibu", "(menangis tersedu-sedu) Anak Ibu... anak Ibu sudah menikah..."),
        ("masjid", "Ibu", "[sedih]Dulu kamu Ibu gendong ke pasar subuh-subuh... sekarang..."),
        ("masjid", "", "Ibu tidak sanggup melanjutkan. Kamu berlutut dan memeluknya lama sekali."),
        ("masjid", "{N}", "[sedih]Bu, semua ini karena Ibu. Karena Ibu nggak pernah menyerah sama aku."),
        ("masjid", "Ibu", "(sambil terisak) Laras... titip anak Ibu, ya. Dia keras kepala, tapi hatinya baik sekali."),
        ("masjid", "Laras", "(ikut menangis) Iya, Bu. Mulai hari ini, Laras juga anak Ibu."),
        ("masjid", "Dinda", "[ketawa]Kak Laras! Selamat datang di keluarga kami! ...Aduh, Dinda jadi ikut nangis."),
    ]
    if bapak:
        lines += [("masjid", "", "Di pintu masjid, seorang lelaki berkemeja bersih berdiri ragu. Bapak."),
                  ("masjid", "Bapak", "(memelukmu) Maafkan Bapak, Nak. Kamu jadi laki-laki yang lebih baik dari Bapak."),
                  ("masjid", "", "Untuk pertama kalinya dalam hidupmu, kamu melihat Bapak menangis.")]
    else:
        lines += [("masjid", "", "Kursi Bapak di barisan depan kosong. Ibu sempat menoleh ke pintu, berkali-kali."),
                  ("masjid", "{N}", "(Tidak apa-apa, Pak. Aku tetap memaafkanmu. Tapi aku tidak akan menunggumu lagi.)")]
    lines.append(("kontrakan", "", "BAB 5: RUMAH IMPIAN. Kalian masih mengontrak kamar kecil. Saatnya menabung untuk rumah sendiri."))
    from city import CityScene
    save_game(st)
    g.change(DialogScene(g, lines, lambda: g.change(CityScene(g))))


def ending_rumah(st):
    """Ending yang didapat saat syukuran rumah selesai, sesuai jalan cerita."""
    f = st["flags"]
    if f.get("rumah_ibu"):
        return "pacaran" if f.get("tetap_pacaran") else "berbakti"
    if f.get("resign"):
        return "juragan"
    if f.get("bapak_berubah"):
        return "utuh"
    return "rumah"


def at_kavling(scene, b):
    from scenes import Menu
    st = scene.st
    f = st["flags"]
    import bangun_rumah
    if f.get("rumah_jadi"):
        scene.say([("", "Rumah kecil bercat kuning itu berdiri kokoh.")])
        return
    if bangun_rumah.sedang(st):                    # Bab 6: rumah sedang dibangun / siap syukuran
        bangun_rumah.at_kavling(scene, b)
        return
    if st.get("mq", 0) < 14:
        scene.say([("", "Sebidang tanah kosong dengan papan: \"DIJUAL - hubungi Pak Kades\"."),
                   ("{N}", "(Suatu hari nanti, aku mau bangun rumah di sini.)")])
        return

    def pick(v):
        if v == "bangun":
            st["money"] -= harga_rumah(st)
            bangun_rumah.mulai(scene)               # tidak langsung tamat: dibangun bertahap, lalu syukuran
    who = "untuk Ibu" if f.get("rumah_ibu") else "untuk keluarga kecilmu"
    scene.menu = Menu("TANAH KAVLING", [(f"Bangun rumah {who} ({rupiah(harga_rumah(st))})", "bangun", st["money"] >= harga_rumah(st)),
                                        ("Batal", "no")], pick, lambda: None,
                      [f"Tabungan: {rupiah(st['money'])} / {rupiah(harga_rumah(st))}"])


def at_taman_rani(scene):
    st = scene.st
    f = st["flags"]
    f["rani_met_10"] = True

    def pick(v):
        if v == "turuti":
            ending(scene, "rani")
        else:
            f["rani_jujur"] = True
            f["rani_deadline"] = min(f.get("rani_deadline", 999), st["day"] + 1)    # jawaban Rani datang besok pagi
            scene.say([("{N}", "Ran, aku nggak bisa. Utang bapakku baru lunas. Aku nggak mau mulai rumah tangga dengan utang baru."),
                       ("Rani", "(diam lama) ...Kasih aku waktu mikir."),
                       ("", "Rani pergi tanpa menoleh. Kamu merasa sesuatu akan berakhir."),
                       ("", "Tujuan baru: tunggu kabar dari Rani. Jawabannya datang besok pagi.")],
                      lambda: scene.toast("Rani minta waktu berpikir. Kabarnya datang besok."))
    scene.say([("Rani", "[normal]Makasih udah datang. Aku mau ngomong jujur."),
               ("Rani", "Mama nangis tiap malam. Sepupuku nikah di hotel, Mama ditanya terus kapan giliranku."),
               ("Rani", "Aku juga capek ditekan. Aku bukan matre. Aku cuma... takut hidup susah kayak keluargamu."),
               ("Rani", "Keluargaku minta mahar 30 juta dan resepsi di gedung. Ada aplikasi pinjaman cepat, kok. Cair hari ini."),
               ("{N}", "(Pinjol. Lagi.)")],
              lambda: _menu(scene, "RANI MINTA KEPASTIAN", [
                  ("Turuti Rani: pinjam pinjol Rp 30 juta untuk pesta", "turuti"),
                  ("Jujur: aku belum mampu, aku nggak mau berutang lagi", "jujur")], pick,
                  ["Pilihan ini akan mengubah hidupmu."]))


# ================================================================== ending
END_TEXT = {
    "pacaran": [("rumah_baru", "", "Delapan bulan kemudian. Rumah bata bercat hijau berdiri di Desa Rejoso. Untuk Bapak dan Ibu.",
                 {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
                ("rumah_baru", "", "Tabunganmu baru separuh. Separuhnya lagi... ternyata sudah dilunasi diam-diam oleh Laras.",
                 {"tokoh": ["Laras", "{N}", "Ibu"], "suasana": "senang", "mood": {"{N}": "takut"}}),
                ("rumah_baru", "Laras", "[senyum]Jangan marah, ya. Anggap aja ini cicilan pertama janjiku. Aku tunggu sampai kamu siap.",
                 {"tokoh": ["Laras", "{N}", "Ibu"], "suasana": "senang"}),
                ("rumah_baru", "Ibu", "[nangis](terharu) Nak Laras... Ibu nggak tahu harus bilang apa. Atap ini nggak akan bocor lagi..."),
                ("rumah_baru", "Dinda", "[ketawa]Kak! Kapan nikahnya? Dinda udah siapin baju seragaman, lho!",
                 {"tokoh": ["Ibu", "Laras", "{N}", "Dinda"], "suasana": "senang"}),
                ("kedai", "", "Setiap Sabtu, kalian tetap kencan di kedai kecil itu. Tidak ada yang terburu-buru.",
                 {"tokoh": ["Laras", "{N}"], "suasana": "senang"}),
                ("kedai", "{N}", "[senyum](Aku memilih menolong keluargaku dulu. Ternyata aku tidak harus memilih sendirian.)",
                 {"tokoh": ["Laras", "{N}"], "suasana": "senang"})],
    "pulang": [("kapal", "", "Hari ke-21 lewat. Tabungan tinggal recehan. Kamu naik kapal pulang, dek paling bawah.",
                {"tokoh": ["{N}"], "suasana": "sedih"}),
               ("kapal", "{N}", "[sedih](Aku pamit ke Ibu dengan janji besar. Pulang-pulang cuma bawa tas yang sama.)"),
               ("desa", "", "Ibu sudah menunggu di dermaga sejak subuh. Ia tidak bertanya apa-apa. Ia langsung memelukmu.",
                {"tokoh": ["Ibu", "{N}", "Dinda"], "mood": {"Ibu": "sedih", "Dinda": "sedih", "{N}": "sedih"}}),
               ("desa", "Ibu", "[senyum]Nggak apa-apa, Nak. Pulang itu bukan kalah. Yang penting kamu sehat."),
               ("desa", "Dinda", "[senyum]Kak, nanti ajarin Dinda yang Kakak pelajari di kota, ya. Biar kita coba lagi bareng.",
                {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
               ("balai", "Pak Kades", "Tahun depan ada Job Fair lagi. Kursus yang rajin, lamar lebih awal. Desa ini bangga kamu berani mencoba.",
                {"tokoh": ["Pak Kades", "{N}"], "mood": {"{N}": "senang"}})],
    "rani": [("gedung", "", "Pinjaman cair dalam sepuluh menit. Resepsi digelar di gedung dengan 800 tamu.",
              {"tokoh": ["Rani", "{N}", "Ibu", "Dinda"], "suasana": "senang", "mood": {"Ibu": "sedih"}}),
             ("gedung", "Rani", "[ketawa]Makasih, Sayang! Semua orang bilang pestaku paling mewah tahun ini!"),
             ("gedung", "Ibu", "[sedih](berbisik) Nak... semua ini dibayar pakai apa?",
              {"tokoh": ["Rani", "{N}", "Ibu", "Dinda"], "mood": {"Rani": "senang", "{N}": "takut"}}),
             ("kontrakan", "", "Tiga bulan kemudian, cicilan menelan seluruh gajimu. Kulkas kosong, listrik nunggak.",
              {"tokoh": ["Rani", "{N}"], "suasana": "sedih"}),
             ("kontrakan", "Rani", "[marah]Masa uang belanja cuma segini? Aku nggak mau hidup susah!"),
             ("kontrakan", "", "Sejak malam itu Rani mulai jarang pulang.", {"tokoh": ["{N}"], "suasana": "sedih"}),
             ("kantor", "", "Setahun kemudian, penagih datang ke kantor dan berteriak di depan nasabah.",
              {"tokoh": ["Debt Collector", "{N}", "HRD"], "mood": {"Debt Collector": "marah", "HRD": "takut"}}),
             ("kantor", "Debt Collector", "[marah]Mana yang namanya {N}?! Utangnya sudah nunggak tiga bulan!"),
             ("kantor", "HRD", "Maaf. Kami tidak bisa mempertahankan karyawan dengan masalah seperti ini.",
              {"tokoh": ["Debt Collector", "{N}", "HRD"], "mood": {"Debt Collector": "marah", "{N}": "sedih"}}),
             ("kantor", "{N}", "[sedih](Aku melakukan hal yang sama dengan Bapak. Tepat sama.)",
              {"tokoh": ["{N}"], "suasana": "sedih"})],
    "pinjol": [("pasar", "", "Utang terus berlipat. Penagih datang ke lapak Ibu di pasar, membentak di depan pembeli.",
                {"tokoh": ["Debt Collector", "Ibu"], "aku": False, "mood": {"Debt Collector": "marah", "Ibu": "takut"}}),
               ("pasar", "Debt Collector", "[marah]Bu! Anak Ibu penjaminnya! Bayar sekarang, atau dagangan ini kami angkut!"),
               ("pasar", "Ibu", "[nangis]Ampun, Mas... ini modal jualan Ibu satu-satunya..."),
               ("desa", "", "Lapak Ibu terpaksa dijual. Dinda berhenti sekolah.",
                {"tokoh": ["Ibu", "Dinda"], "aku": False, "suasana": "sedih"}),
               ("desa", "Dinda", "[sedih]Nggak apa-apa, Bu. Dinda kerja aja. Biar Ibu nggak dimarahi orang lagi."),
               ("gudang", "", "Dinda bekerja di pabrik dari subuh sampai malam. Seragam sekolahnya disimpan di lemari.",
                {"tokoh": ["Dinda"], "aku": False, "suasana": "sedih"}),
               ("kos", "", "Di kota, HP-mu tidak berhenti berbunyi. Nomor tak dikenal. Ancaman. Fotomu disebar.",
                {"tokoh": ["{N}"], "suasana": "takut"}),
               ("kos", "{N}", "[sedih](Seharusnya aku melawan lebih awal. Seharusnya aku bilang tidak.)",
                {"tokoh": ["{N}"], "suasana": "sedih"})],
    "dipecat": [("kantor", "HRD", "Mohon maaf, dengan catatan kehadiran seperti ini, kontrak Anda tidak kami perpanjang.",
                 {"tokoh": ["HRD", "{N}"], "mood": {"{N}": "sedih"}}),
                ("kantor", "", "Rekan-rekan pura-pura sibuk. Tidak ada yang berani menatapmu.",
                 {"tokoh": ["HRD", "{N}"], "suasana": "sedih"}),
                ("kota", "", "Kamu membereskan meja dengan kardus bekas, lalu duduk lama di halte.",
                 {"tokoh": ["{N}"], "suasana": "sedih"}),
                ("kos", "Ibu", "[senyum](telepon) Nak, gimana kerjaannya? Ibu cerita ke tetangga, bangga sekali.",
                 {"tokoh": ["{N}"], "mood": {"{N}": "sedih"}}),
                ("kos", "{N}", "[sedih](Aku tidak sanggup bilang. Aku sibuk memadamkan api di mana-mana, sampai lupa menjaga yang paling penting.)")],
    "berbakti": [("rumah_baru", "", "Enam bulan kemudian, rumah kecil berdinding bata berdiri di kavling itu. Untuk Ibu.",
                  {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
                 ("rumah_baru", "Ibu", "[nangis](menangis haru) Rumah Ibu... nggak bocor lagi kalau hujan...",
                  {"tokoh": ["Ibu", "{N}", "Dinda"], "mood": {"{N}": "senang", "Dinda": "senang"}}),
                 ("rumah_baru", "Dinda", "[ketawa]Kak, Dinda diterima kuliah keguruan pakai beasiswa! Kakak nggak usah bayar apa-apa!",
                  {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
                 ("rumah_baru", "Ibu", "[senyum]Lihat, cincin Ibu masih Ibu pakai. Tiap Ibu lihat, Ibu ingat kamu.",
                  {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
                 ("kedai", "", "Kabar terakhir tentang Laras datang dari Dimas: kedainya buka cabang. Ia menikah dengan orang baik.",
                  {"tokoh": ["Laras", "Dimas"], "aku": False, "suasana": "senang"}),
                 ("rumah_baru", "{N}", "[senyum](Aku kehilangan sesuatu. Tapi Ibu tidur nyenyak malam ini. Aku tidak menyesal.)",
                  {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"})],
    "rumah": [("masjid", "", "Hari akad. Suaramu bergetar mengucap ijab kabul. 'Sah!' seru para saksi.",
               {"tokoh": ["Pak Kades", "Laras", "{N}", "Ustadz Hasan"], "suasana": "senang"}),
              ("masjid", "Ibu", "[nangis](terharu) Alhamdulillah... Ibu nggak nyangka bisa lihat hari ini, Nak...",
               {"tokoh": ["Ibu", "Laras", "{N}", "Dinda"], "mood": {"Laras": "senang", "{N}": "senang", "Dinda": "senang"}}),
              ("masjid", "Dimas", "[ketawa]Bro! Dulu kamu nyasar di terminal Bandung, kecopetan pula. Sekarang nikah duluan!",
               {"tokoh": ["Dimas", "Laras", "{N}", "Ibu"], "suasana": "senang"}),
              ("rumah_baru", "", "Enam bulan kemudian. Rumah kecil bercat kuning berdiri di Desa Rejoso.",
               {"tokoh": ["Laras", "{N}"], "suasana": "senang"}),
              ("rumah_baru", "Laras", "Selamat datang di rumah kita, Sayang. Kecil, tapi punya kita sendiri."),
              ("rumah_baru", "{N}", "[senyum](Dulu aku merantau membawa utang dan cemas. Sekarang aku pulang membawa rumah.)"),
              ("rumah_baru", "", "Dua tahun berlalu. Kedai Kue Laras punya dua cabang. Anak kalian, Bima, mulai belajar jalan.",
               {"tokoh": ["Laras", "Bima", "{N}"], "suasana": "senang"}),
              ("rumah_baru", "Dinda", "[ketawa]Kak! Dinda lulus kuliah keguruan! Gaji pertama Dinda buat kado ulang tahun Bima!",
               {"tokoh": ["Dinda", "Laras", "Bima", "{N}"], "suasana": "senang"}),
              ("pasar", "Ibu", "[senyum]Ibu sekarang nggak jualan dari subuh lagi. Tapi tetap ke pasar sama Bima, kangen teman-teman.",
               {"tokoh": ["Ibu", "Bima"], "aku": False, "suasana": "senang"}),
              ("rumah_baru", "", "Bapak tidak pernah benar-benar pulang. Tapi kamu sudah berdamai dengan itu.",
               {"tokoh": ["Laras", "Bima", "{N}"], "suasana": "senang"}),
              ("rumah_baru", "Laras", "[senyum]Bima, sini. Bilang ke Ayah: makasih sudah pulang.",
               {"tokoh": ["Laras", "Bima", "{N}"], "suasana": "senang"})],
    "juragan": [("dapur", "", "Dua tahun setelah kamu resign, Kedai Kue Laras punya lima cabang dan 23 karyawan.",
                 {"tokoh": ["Laras", "{N}", "Bu Siti"], "suasana": "senang"}),
                ("dapur", "Laras", "[senyum]Kamu ingat waktu dapur kita kebakar? Sekarang kita punya pabrik kue sendiri."),
                ("dapur", "{N}", "[senyum]Dulu aku cuma bantu jaga kedai biar Hati Laras naik. Sekarang malah jadi bos kue. Hehe."),
                ("rumah_baru", "", "Kalian membangun rumah di Desa Rejoso, tepat di samping dapur produksi pertama.",
                 {"tokoh": ["Laras", "{N}", "Ibu"], "suasana": "senang"}),
                ("dapur", "Ibu", "[ketawa]Ibu jadi kepala bagian rasa, katanya. Ibu cuma nyicip kue tiap pagi. Enak sekali pekerjaannya!",
                 {"tokoh": ["Ibu", "Laras", "{N}"], "suasana": "senang"}),
                ("kafe", "Dinda", "[senyum]Dinda yang pegang pembukuan sambil kuliah. Akhirnya Dinda bisa bantu Kakak beneran!",
                 {"tokoh": ["Dinda", "{N}"], "suasana": "senang"}),
                ("rumah_baru", "", "Bima, anak kalian, tumbuh di antara aroma mentega dan gula. Hidup tidak pernah terasa semanis ini.",
                 {"tokoh": ["Ibu", "Laras", "Bima", "{N}", "Dinda"], "suasana": "senang"}),
                ("kedai", "Dimas", "[ketawa]Pesanan kue lebaran buat kantorku lima ratus kotak, Juragan! Diskon teman, ya!",
                 {"tokoh": ["Dimas", "{N}", "Laras"], "suasana": "senang"})],
    "utuh": [("rumah_baru", "", "Enam bulan kemudian. Rumah kecil bercat kuning berdiri di Desa Rejoso.",
              {"tokoh": ["Bapak", "{N}", "Laras"], "suasana": "senang"}),
             ("rumah_baru", "Bapak", "[senyum]Ini atapnya Bapak yang pasang. Bapak sekarang tukang, lho. Halal."),
             ("rumah_baru", "Bapak", "[sedih]HP judi itu sudah Bapak buang ke sungai. Setahun ini, Bapak belajar jadi bapak lagi.",
              {"tokoh": ["Bapak", "{N}", "Laras"], "mood": {"{N}": "senang", "Laras": "senang"}}),
             ("klinik", "", "Dua tahun berlalu. Kedai Laras punya dua cabang. Bima lahir sehat, tangisnya kencang sekali.",
              {"tokoh": ["Ibu", "Laras", "Bima", "{N}"], "suasana": "senang"}),
             ("rumah_baru", "Bapak", "[senyum](menggendong Bima) Kakek janji, kamu nggak akan pernah malu punya kakek seperti ini lagi.",
              {"tokoh": ["Bapak", "Bima", "{N}", "Laras"], "suasana": "senang"}),
             ("rumah_baru", "Ibu", "[senyum]Lihat, Nak. Semua yang dulu hancur, pelan-pelan kita bangun lagi. Bersama-sama.",
              {"tokoh": ["Bapak", "Ibu", "{N}", "Bima", "Laras"], "suasana": "senang"}),
             ("rumah_baru", "Dinda", "[ketawa]Foto keluarga! Ayo semua merapat! Kak Laras, Bima, Ibu, Bapak... satu, dua, tiga!",
              {"tokoh": ["Bapak", "Ibu", "{N}", "Bima", "Laras", "Dinda"], "suasana": "senang", "foto": True})],
}


def putar_ulang(game, eid):
    """Galeri: tonton lagi satu ending yang sudah terbuka. Memakai keadaan contoh (tanpa profil),
    jadi simpanan pemain tidak berubah; selesai -> kembali ke galeri."""
    import engine
    import rumah_ibu
    nama, gen = "Yudi", "l"
    for st0 in engine.list_profiles().values():          # pakai nama & gender tokoh pemain kalau ada
        if st0:
            nama, gen = st0.get("name", nama), st0.get("gender", gen)
            break
    if eid == "jodoh":
        gen = "p"
        if nama == "Yudi":
            nama = "Sari"
    st = engine.new_state(nama, 1, None)
    st["gender"] = gen
    st.update(city="desa", mq=14, day=69, slot=0, money=9000000, job="bank", debt=0, b2=12, skill=10, rep=18)
    st["stats"].update(ojol=6, warung=9, menang=3, kalah=1, lamar=4, kerja=38, jalan=14)
    st["flags"].update(copet=True, merantau=True, bab2=True, married=True, rani_putus=True)
    if eid in ("darah", "rani", "pinjol", "dipecat", "jodoh", "bucin"):
        st.update(day=24, money=150000)
    if eid == "juragan":
        st["flags"]["resign"] = True
    if eid == "utuh":
        st["flags"]["bapak_berubah"] = True
    if eid == "berbakti":
        st["flags"]["rumah_ibu"] = True
    if eid == "desa":
        st["flags"].update({"ibu_" + p[0]: True for p in rumah_ibu.PERBAIKAN})
        st["flags"]["married"] = False
    if eid == "pacaran":
        st["gender"] = "p"
        st["jodoh"] = st.get("jodoh") or "Arya"
        st["flags"].update(rumah_ibu=True, tetap_pacaran=True, married=False)
        if nama == "Yudi":
            st["name"] = "Cika"
    game.state = st
    import gender
    gender.apply(st)                                  # nama & sosok pasangan sesuai gender sebelum adegan dibuat
    game.galeri_putar = True
    import city
    sc = city.CityScene(game)
    if eid == "pulang":
        st.update(mq=7, day=22, job=None)
        st["flags"]["bab2"] = False
        if not sc.lose_day_check():
            game.galeri_putar = False
        return
    ending(sc, eid)


def ending(scene, eid):
    from scenes import DialogScene, EndingScene
    if eid == "darah":
        import akhir
        akhir.darah(scene)
        return
    if eid == "bucin":
        import akhir
        akhir.bucin(scene)
        return
    if eid == "pundak":
        import akhir
        akhir.tragic(scene)
        return
    st = scene.st
    g = scene.game
    title, sub = next((t, s) for i, t, s in ENDINGS if i == eid)
    import rumah_ibu
    good = eid in ("berbakti", "rumah", "juragan", "utuh", "pacaran", "desa", "serumah", "singgah", "rantau", "kades", "walikota", "gubernur", "presiden")
    name = st.get("name", "Yudi")
    stars = {"utuh": "*****", "juragan": "****", "rumah": "****", "pacaran": "****", "berbakti": "***", "desa": "****",
             "serumah": "****", "singgah": "****", "rantau": "****", "kades": "****", "walikota": "****", "gubernur": "*****",
             "presiden": "*****"}.get(eid, "")
    body = {
        "rani": f"{name} memilih pesta daripada masa depan, dan mengulang jejak Bapak. Ending buruk.",
        "pinjol": f"Utang yang dibiarkan menelan seluruh keluarga {name}. Ending buruk.",
        "jodoh": f"{name} menerima perjodohan demi utang Bapak. Keluarga selamat, dirinya hilang. Ending buruk.",
        "dipecat": f"{name} kehilangan pekerjaan tetapnya. Ending buruk.",
        "berbakti": f"{name} membangun rumah untuk Ibu dan menyekolahkan adik, merelakan cintanya. Ending pahit-manis.",
        "rumah": f"{name} keluar dari lingkaran utang, menikahi Laras, dan membangun rumah sendiri.",
        "juragan": f"{name} dan Laras membangun usaha kue terbesar di Rejoso. Ending wirausaha.",
        "utuh": f"Rumah impian, keluarga kecil, dan Bapak yang akhirnya pulang sebagai orang baru. ENDING TERBAIK.",
        "pacaran": f"{name} membangun rumah untuk Bapak-Ibu, dan kekasihnya setia menunggu sambil ikut melunasinya. Ending manis.",
        "desa": rumah_ibu.BODY.replace("{N}", name),
        "kades": _kades.BODY["kades"].replace("{N}", name),
        "walikota": _kades.BODY["walikota"].replace("{N}", name),
        "korupsi": _kades.BODY["korupsi"].replace("{N}", name),
        "gubernur": _politik.BODY["gubernur"].replace("{N}", name),
        "presiden": _politik.BODY["presiden"].replace("{N}", name),
        "lengser": _politik.BODY["lengser"].replace("{N}", name),
        "serumah": f"{name} membangun rumah impian dan mengajak Ibu tinggal bersama. Tiga generasi, satu atap.",
        "singgah": f"{name} menjadikan rumahnya tempat singgah anak-anak Rejoso yang mau merantau. Tidak ada lagi yang sendirian.",
        "rantau": f"{name} menitipkan rumah pada Ibu dan kembali merantau bersama pasangannya. Kali ini tahu jalan pulang.",
        "pulang": f"Dua puluh satu hari berlalu tanpa kerja tetap. {name} pulang ke Desa Rejoso. "
                  "Coba lagi: kursus lebih rajin, kerja yang bagus, dan lamar lebih awal!",
    }[eid]
    import kisah
    lines = list(END_TEXT.get(eid, []))
    if eid == "desa":
        lines = list(rumah_ibu.END_TEXT)
    if eid in _kades.END_TEXT:
        lines = list(_kades.END_TEXT[eid])
    if eid in _politik.END_TEXT:
        lines = list(_politik.END_TEXT[eid])
    if eid == "jodoh":
        import gender
        lines = list(gender.JODOH_END)
    import bangun_rumah
    if eid in bangun_rumah.EPILOG:                # ending rumah: dibuka syukuran pindahan, ditutup epilog bertahun-tahun
        lines = [ln for ln in lines if not bangun_rumah.dobel(ln)]   # akad & "enam bulan kemudian, rumah berdiri" sudah lewat
        lines = bangun_rumah.syukuran(st, eid) + lines[:-1] + bangun_rumah.EPILOG[eid] + lines[-1:]
    import ending_panjang                         # ending lain: babak bertahun-tahun kemudian
    lines = ending_panjang.sisip(eid, lines)
    extra = kisah.epilog(st, eid)
    if extra:
        lines = lines[:-1] + extra + lines[-1:] if len(lines) > 1 else lines + extra
    end = lambda: g.change(EndingScene(g, good, f"{title}  {stars}", body, eid))
    from scenes import TransisiEnding
    if lines:
        ds = DialogScene(g, lines, end)
        ds.nada = None if good else "sedih"          # ending buruk: tokoh yang diam ikut murung
        ds.force_track = "bahagia" if good else "duka"
        g.change(TransisiEnding(g, good, title, lambda: g.change(ds)))
    else:
        g.change(TransisiEnding(g, good, title, end))
