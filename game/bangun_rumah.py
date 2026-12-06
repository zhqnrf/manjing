"""Bab 6: Membangun Rumah. Membayar rumah di Tanah Kavling tidak langsung tamat: rumah dibangun bertahap
(batu pertama -> fondasi -> dinding -> atap -> cat & finishing -> jadi), sekitar 2 hari per tahap.
Kabar datang lewat HP (Pak Karyo, mandor; dan Ibu). Di tengah jalan ada kejadian yang harus diputuskan
(harga semen naik, gotong royong warga, hujan deras). Kalau pulang, kamu bisa melihat dan membantu tukang.
Rumah jadi -> pulang ke Rejoso untuk syukuran pindahan, lalu ending panjang (syukuran + epilog bertahun-tahun)."""
from engine import rupiah
from sprites import make_look
import world

world.LOOKS.setdefault("Pak Karyo", make_look(skin=(170, 118, 80), hair=(40, 36, 34), shirt=(230, 140, 40),
                                              pants=(70, 60, 50), hat="helm", hatc=(250, 210, 40), mustache=True))

HARI_PER_TAHAP = 2
TAHAP = ["Peletakan batu pertama", "Fondasi", "Dinding bata", "Rangka & atap", "Cat & finishing", "Rumah jadi"]
JADI = len(TAHAP) - 1
KABAR = {
    1: ("Pak Karyo", "Fondasi sudah dicor, Mas. Kuat, insya Allah sampai cucu-cucu."),
    2: ("Pak Karyo", "Dinding bata sudah setinggi dada. Ibu tiap sore bawakan teh manis buat tukang."),
    3: ("Pak Karyo", "Rangka atap naik hari ini. Genteng merahnya pilihan Ibu."),
    4: ("Ibu", "Nak, rumahnya lagi dicat. Ibu sampai nggak bisa tidur, rasanya kayak mimpi."),
    5: ("Pak Karyo", "RUMAH JADI, Mas! Kunci saya titipkan ke Ibu. Pulanglah, kita syukuran."),
}
# kejadian: tahap dicapai -> nama event
KEJADIAN = {1: "rumah_semen", 2: "rumah_gotong", 3: "rumah_hujan"}


def sedang(st):
    f = st["flags"]
    return f.get("rumah_bangun") and not f.get("rumah_jadi")


def tahap(st):
    return st["flags"].get("rumah_tahap", 0)


def siap(st):
    return sedang(st) and tahap(st) >= JADI


def mulai(scene):
    """Dipanggil setelah membayar rumah di Tanah Kavling."""
    st = scene.st
    f = st["flags"]
    f["rumah_bangun"] = True
    f["rumah_mulai"] = st["day"]
    f["rumah_tahap"] = 0
    untuk = "Bapak-Ibu" if f.get("rumah_ibu") else ("keluarga kecilmu" if f.get("married") else "keluarga")
    scene.say([("", "Pagi itu, Pak Kades, Pak RT, dan beberapa tetangga berkumpul di Tanah Kavling."),
               ("Pak Kades", "[senyum]Bismillah. Batu pertama ini diletakkan oleh anak Rejoso yang pulang membawa hasil."),
               ("", "Kamu meletakkan bata pertama. Ibu menutup mulutnya dengan ujung kerudung, matanya basah."),
               ("Pak Karyo", "[senyum]Saya Karyo, mandornya. Kira-kira sepuluh hari, Mas, kalau cuaca bersahabat."),
               ("Pak Karyo", "Mas kerja saja seperti biasa. Kabarnya saya kirim lewat HP. Kalau pulang, mampir lihat, ya."),
               ("", f"BAB 6: MEMBANGUN RUMAH untuk {untuk}. Tahap: {TAHAP[0]}.")])


def new_day(st, ev, out):
    """Tiap pagi: pembangunan maju sesuai hari yang berlalu; kabar & kejadian di tiap tahap."""
    if not sedang(st):
        return
    f = st["flags"]
    lama = st["day"] - f.get("rumah_mulai", st["day"])
    target = min(JADI, lama // HARI_PER_TAHAP)
    while tahap(st) < target:
        f["rumah_tahap"] = tahap(st) + 1
        k = tahap(st)
        siapa, kata = KABAR[k]
        st.setdefault("phone", []).append([st["day"], siapa, kata])
        out.append(f"Rumah: {TAHAP[k]}" + ("! Pulang ke Rejoso untuk syukuran." if k >= JADI else "."))
        if k in KEJADIAN and not f.get("beat_" + KEJADIAN[k]):
            f["beat_" + KEJADIAN[k]] = True
            ev.append(KEJADIAN[k])
            break                                    # satu kejadian per pagi


def tunda(st, hari):
    st["flags"]["rumah_mulai"] = st["flags"].get("rumah_mulai", st["day"]) + hari


def percepat(st, hari):
    st["flags"]["rumah_mulai"] = st["flags"].get("rumah_mulai", st["day"]) - hari


def event(scene, ev):
    """Kejadian di tengah pembangunan (dipanggil dari saga.run_event)."""
    from saga import _menu
    st = scene.st
    f = st["flags"]
    if ev == "rumah_semen":
        biaya = 400000

        def pick(v):
            if v == "bayar":
                st["money"] -= biaya
                scene.say([("Pak Karyo", "[senyum]Siap, Mas. Truk semen datang sore ini. Pekerjaan jalan terus."),
                           ("", f"Uang -{rupiah(biaya)}. Pembangunan tetap sesuai jadwal.")])
            else:
                tunda(st, 2)
                scene.say([("Pak Karyo", "Ya sudah, kita tunggu harga turun. Tukang saya suruh pulang dulu dua hari."),
                           ("", "Pembangunan mundur 2 hari.")])
        scene.say([("", "HP berdering. Pak Karyo, mandor rumahmu."),
                   ("Pak Karyo", "[sedih]Mas, harga semen naik. Uang yang kemarin kurang empat ratus ribu."),
                   ("Pak Karyo", "Kalau ditunggu, mungkin minggu depan turun. Tapi tukang nganggur, mundur dua hari.")],
                  lambda: _menu(scene, "HARGA SEMEN NAIK", [(f"Tambah {rupiah(biaya)}", "bayar", st["money"] >= biaya),
                                                            ("Tunggu harga turun (mundur 2 hari)", "tunda")], pick,
                                ["Membangun rumah jarang pas anggaran."]))
    elif ev == "rumah_gotong":
        def pick(v):
            if v == "konsumsi":
                st["money"] -= 150000
                st["rep"] += 1
                percepat(st, 1)
                scene.say([("Ibu", "[senyum](telepon) Nak, nasi bungkusnya sampai. Bapak-bapak makan lahap sekali!"),
                           ("", "Uang -Rp 150.000. Reputasi +1. Dinding selesai sehari lebih cepat.")])
            else:
                st["rep"] = max(0, st["rep"] - 1)
                scene.say([("Ibu", "(telepon) Nggak apa-apa, Nak. Ibu bikinin teh saja."),
                           ("", "Beberapa warga pulang lebih awal. Reputasi -1.")])
        scene.say([("Ibu", "[senyum](telepon) Nak! Minggu ini warga mau gotong royong bantu pasang bata. Pak RT yang ngajak."),
                   ("Ibu", "Biasanya yang punya rumah nyediain makan. Ibu bisa masak, tapi berasnya kurang...")],
                  lambda: _menu(scene, "GOTONG ROYONG WARGA", [("Kirim uang konsumsi (Rp 150.000)", "konsumsi",
                                                                st["money"] >= 150000),
                                                               ("Maaf, Bu, uangnya belum ada", "tidak")], pick,
                                ["Gotong royong mempercepat pembangunan 1 hari."]))
    elif ev == "rumah_hujan":
        biaya = 250000

        def pick(v):
            if v == "terpal":
                st["money"] -= biaya
                scene.say([("Pak Karyo", "Terpal sudah dipasang. Kayunya aman, Mas."),
                           ("", f"Uang -{rupiah(biaya)}. Atap tetap sesuai jadwal.")])
            else:
                tunda(st, 1)
                scene.say([("Pak Karyo", "[sedih]Kayu yang basah harus dijemur dulu. Mundur sehari, Mas."),
                           ("", "Pembangunan mundur 1 hari.")])
        scene.say([("", "Malam itu hujan turun deras sekali, bahkan sampai kota tempatmu bekerja."),
                   ("Pak Karyo", "(telepon) Mas, rangka atap belum ditutup. Kayunya bisa basah semua."),
                   ("Pak Karyo", "Kalau beli terpal besar sekarang, aman. Kalau nggak, besok kayunya dijemur dulu.")],
                  lambda: _menu(scene, "HUJAN DERAS", [(f"Beli terpal & paku tambahan ({rupiah(biaya)})", "terpal",
                                                        st["money"] >= biaya),
                                                       ("Biarkan, jemur besok (mundur 1 hari)", "biar")], pick))


def at_kavling(scene, b):
    """Tanah Kavling saat rumah sedang dibangun / sudah jadi tapi belum syukuran."""
    from saga import _menu, ending, ending_rumah
    st = scene.st
    f = st["flags"]
    k = tahap(st)
    if k >= JADI:
        def pick(v):
            if v == "nanti":
                scene.say([("Ibu", "[senyum]Ya sudah, Nak. Rumahnya nggak ke mana-mana. Ibu yang jaga kuncinya."),
                           ("", "Kapan pun siap, datang lagi ke Tanah Kavling untuk syukuran.")])
                return
            if v == "syukuran":
                f["rumah_jadi"] = True
                eid = ending_rumah(st)
                if eid == "rumah":                   # keluarga kecil biasa: pilih mau jadi apa rumah ini
                    pilih_cabang(scene)
                else:
                    ending(scene, eid)
        scene.say([("", "Rumah itu berdiri. Catnya masih wangi. Ibu menunggu di teras sambil memegang kunci."),
                   ("Ibu", "[nangis](terharu) Nak... ini rumah kita. Ayo, kita syukuran dulu sebelum masuk.")],
                  lambda: _menu(scene, "RUMAH SUDAH JADI", [
                      ("Gelar syukuran pindahan (TAMAT)", "syukuran"),
                      ("Nanti dulu, masih mau merantau & kerja", "nanti")], pick,
                      ["Syukuran akan menutup kisah rantaumu.",
                       "Belum siap? Pilih 'Nanti dulu': rumah tetap menunggu, datang lagi kapan saja."]))
        return
    day = str(st["day"])
    sisa = max(0, (JADI * HARI_PER_TAHAP) - (st["day"] - f.get("rumah_mulai", st["day"])))
    keadaan = {0: "Patok dan benang sudah terpasang. Tumpukan bata menunggu.",
               1: "Fondasi batu kali sudah dicor. Besi-besi menjulang seperti pagar.",
               2: "Dinding bata merah berdiri setengah. Bau semen basah di mana-mana.",
               3: "Rangka atap kayu sudah naik. Tukang bersiul di atas sana.",
               4: "Dinding sedang dicat. Ibu memilih warna sendiri."}[k]

    def pick(v):
        if v == "bantu":
            f["rumah_bantu_" + day] = True
            st["energy"] = max(0, st["energy"] - 30)
            percepat(st, 1)
            scene.next_slot()
            scene.say([("", "Kamu mengangkat bata dan mengaduk semen bersama tukang sampai sore."),
                       ("Pak Karyo", "[ketawa]Wah, tangan anak kantoran ternyata kuat juga!"),
                       ("", "Energi -30. Pembangunan maju 1 hari.")])
    scene.say([("", f"Tanah Kavling. Tahap: {TAHAP[k]}. {keadaan}"),
               ("Pak Karyo", f"[senyum]Kira-kira {sisa} hari lagi, Mas. Doakan cuaca bagus.")],
              lambda: _menu(scene, "RUMAH DIBANGUN", [
                  ("Bantu tukang seharian (-30 energi, lebih cepat 1 hari)", "bantu",
                   st["energy"] >= 30 and st["slot"] < 3 and not f.get("rumah_bantu_" + day)),
                  ("Lihat-lihat saja", "no")], pick, [f"Tahap {k + 1}/{JADI + 1}: {TAHAP[k]}"]))


CABANG = [
    ("rumah", "Tinggal berdua dengan Laras, membesarkan Bima di rumah impian"),
    ("serumah", "Ajak Ibu & Dinda pindah: satu atap, tiga generasi"),
    ("singgah", "Jadikan kamar depan rumah singgah gratis untuk anak desa yang mau merantau"),
    ("rantau", "Titipkan rumah ke Ibu, merantau lagi bersama Laras mengejar mimpi di kota"),
]


def pilih_cabang(scene):
    """Ending rumah bercabang: setelah kunci diterima, pilih mau dijadikan apa rumah ini."""
    from saga import _menu, ending
    scene.say([("Laras", "[senyum]Rumahnya sudah jadi. Terus... mau kita apakan rumah ini?"),
               ("{N}", "(Banyak yang bisa dilakukan dengan sebuah rumah. Pilih baik-baik.)")],
              lambda: _menu(scene, "RUMAH INI MAU JADI APA?", [(t, e) for e, t in CABANG],
                            lambda v: ending(scene, v), ["Tiap pilihan membuka ending yang berbeda."]))


def syukuran(st, eid):
    """Adegan syukuran pindahan: pembuka ending rumah (ikut tampil saat ditonton ulang di galeri)."""
    f = st["flags"]
    nikah = eid in ("rumah", "juragan", "utuh", "serumah", "singgah", "rantau") or f.get("married")
    pasangan = ["Laras"] if nikah or eid == "pacaran" else []
    bapak = ["Bapak"] if eid == "utuh" or f.get("bapak_berubah") else []
    keluarga = ["Ibu", "{N}", "Dinda"] + pasangan
    lines = [
        ("desa", "", "Hari Minggu pagi. Tenda biru dipasang di depan rumah baru. Tetangga berdatangan membawa piring dan senyum.",
         {"tokoh": ["Pak RT", "Mbok Darmi", "{N}", "Ibu", "Pak Darmo"], "suasana": "senang"}),
        ("desa", "Mbok Darmi", "[ketawa]Ya Allah, anaknya Mbakyu! Dulu berangkat pakai sandal jepit, sekarang pulang bikin rumah!",
         {"tokoh": ["Mbok Darmi", "{N}", "Ibu"], "suasana": "senang"}),
        ("desa", "Pak Darmo", "[senyum]Saya ingat hari kamu naik kapal. Kamu pegang tali tas kenceng sekali, kayak takut ditinggal.",
         {"tokoh": ["Pak Darmo", "{N}", "Cak Mat"], "suasana": "senang"}),
        ("rumah_baru", "", "Tumpeng nasi kuning diletakkan di tengah ruang tamu yang masih kosong. Lantainya masih dingin.",
         {"tokoh": keluarga + ["Ustadz Hasan"], "suasana": "senang"}),
        ("rumah_baru", "Ustadz Hasan", "[senyum]Rumah ini dibangun dari keringat dan doa. Semoga jadi tempat pulang yang tenang.",
         {"tokoh": ["Ustadz Hasan", "Pak Kades", "{N}", "Ibu"], "suasana": "senang"}),
        ("rumah_baru", "Ibu", "[nangis](memotong pucuk tumpeng, tangannya gemetar) Pucuknya buat kamu, Nak. Yang paling capek.",
         {"tokoh": keluarga, "suasana": "senang", "mood": {"Ibu": "sedih"}}),
        ("rumah_baru", "{N}", "[sedih](Dulu aku tidur di emperan masjid kota. Makan sekali sehari. Ditipu, kecopetan, dipukuli.)"),
        ("rumah_baru", "{N}", "[senyum](Semua itu ternyata jalan pulang.)"),
        ("rumah_baru", "Dinda", "[ketawa]Kak! Kamar Dinda yang ada jendelanya, ya! Dinda mau belajar sambil lihat sawah!",
         {"tokoh": ["Dinda", "{N}", "Ibu"], "suasana": "senang"}),
    ]
    if bapak:
        lines.append(("rumah_baru", "Bapak", "[sedih](berdiri di pintu, ragu) Bapak... boleh masuk?",
                      {"tokoh": ["Bapak", "{N}", "Ibu"], "mood": {"Ibu": "sedih"}}))
        lines.append(("rumah_baru", "{N}", "[senyum]Masuk, Pak. Ini rumah Bapak juga.",
                      {"tokoh": ["Bapak", "{N}", "Ibu"], "suasana": "senang"}))
    if pasangan:
        lines.append(("rumah_baru", "Laras", "[senyum](berbisik) Kamu tahu? Rumah ini paling indah justru waktu masih kosong begini. "
                                            "Semua kemungkinan masih ada.",
                      {"tokoh": ["Laras", "{N}"], "suasana": "senang"}))
    lines += [
        ("desa", "", "Sore hari, setelah tamu pulang, kamu duduk sendirian di teras. Lampu-lampu rumah tetangga menyala satu-satu.",
         {"tokoh": ["{N}"], "suasana": "senang"}),
        ("desa", "Bayu", "[ketawa](datang membawa dua gelas kopi) Nggak nyangka. Anak yang dulu nangis waktu layangannya putus, punya rumah.",
         {"tokoh": ["Bayu", "{N}"], "suasana": "senang"}),
        ("desa", "{N}", "[senyum]Aku juga nggak nyangka, Bay. Rasanya kayak baru kemarin kita mancing di bawah jembatan bambu.",
         {"tokoh": ["Bayu", "{N}"], "suasana": "senang"}),
        ("desa", "", "Malam pertama di rumah baru. Hujan turun pelan. Dan untuk pertama kalinya, atapnya tidak bocor.",
         {"tokoh": keluarga, "suasana": "senang"}),
    ]
    return lines


# epilog tambahan: disisipkan sebelum kalimat penutup tiap ending rumah
EPILOG = {
    "rumah": [
        ("balai", "", "Lima tahun kemudian. Balai desa Rejoso penuh anak muda yang mau merantau.",
         {"tokoh": ["Pak Kades", "{N}"], "suasana": "senang"}),
        ("balai", "{N}", "[senyum]Merantau itu boleh. Tapi jangan malu mulai dari bawah, dan jangan pernah pinjam pinjol.",
         {"tokoh": ["Pak Kades", "{N}"], "suasana": "senang"}),
        ("rumah_baru", "", "Bima masuk SD. Di hari pertama, dia menggambar rumah kuning dengan tulisan: 'RUMAH AYAH DAN IBU'.",
         {"tokoh": ["Laras", "Bima", "{N}"], "suasana": "senang"}),
    ],
    "serumah": [
        ("desa", "", "Seminggu kemudian, gerobak sapi Pak Darmo mengangkut lemari tua, kompor, dan kandang ayam Ibu ke rumah baru.",
         {"tokoh": ["Ibu", "{N}", "Dinda", "Pak Darmo"], "suasana": "senang"}),
        ("desa", "Ibu", "[sedih]Nak, Ibu nggak mau merepotkan. Rumah ini buat keluarga kecilmu..."),
        ("desa", "Laras", "[senyum]Bu, keluarga kecil kami itu termasuk Ibu. Kamar paling terang sudah kami siapkan.",
         {"tokoh": ["Laras", "Ibu", "{N}"], "suasana": "senang"}),
        ("rumah_baru", "", "Pagi-pagi rumah sudah ramai. Ibu dan Laras rebutan dapur. Dinda rebutan kamar mandi.",
         {"tokoh": ["Ibu", "Laras", "Dinda", "{N}"], "suasana": "senang"}),
        ("rumah_baru", "Dinda", "[ketawa]Kak! Ibu sama Kak Laras berantem soal sambal! Ibu bilang kurang terasi, Kak Laras bilang kebanyakan!"),
        ("rumah_baru", "", "Bima lahir di musim hujan. Neneknya yang pertama menggendong, sambil melantunkan selawat pelan.",
         {"tokoh": ["Ibu", "Bima", "Laras", "{N}"], "suasana": "senang"}),
        ("rumah_baru", "Ibu", "[nangis]Dulu Ibu membesarkan kamu sendirian. Sekarang Ibu membesarkan cucu rame-rame. Ibu nggak sepi lagi."),
        ("rumah_baru", "", "Lima tahun kemudian, foto keluarga di ruang tamu memuat tiga generasi. Tidak ada yang tersisa di luar bingkai.",
         {"tokoh": ["Ibu", "Laras", "{N}", "Bima", "Dinda"], "suasana": "senang", "foto": True}),
        ("rumah_baru", "{N}", "[senyum](Rumah yang kubangun ternyata bukan untuk dua orang. Rumah ini untuk semua yang pernah menungguku pulang.)",
         {"tokoh": ["Ibu", "Laras", "{N}", "Bima", "Dinda"], "suasana": "senang"}),
    ],
    "singgah": [
        ("rumah_baru", "", "Sebulan kemudian, papan kayu kecil dipaku di samping pintu: RUMAH SINGGAH PERANTAU. GRATIS. BAWA NIAT BAIK.",
         {"tokoh": ["Laras", "{N}"], "suasana": "senang"}),
        ("rumah_baru", "Laras", "[ketawa]Yakin? Nanti rumah kita jadi kayak terminal."),
        ("rumah_baru", "{N}", "[senyum]Dulu aku tidur di emperan masjid karena nggak ada yang kenal. Biar anak Rejoso nggak ngalamin itu."),
        ("desa", "", "Tamu pertama: Ujang, 18 tahun, mau ke Jakarta. Kamu ajari dia cara cari kerja, cara hemat, dan cara menolak pinjol.",
         {"tokoh": ["{N}", "Bayu"], "suasana": "senang"}),
        ("balai", "{N}", "[senyum]Jangan malu mulai dari bawah. Jangan pernah tanda tangan sesuatu yang belum kamu baca. Dan telepon ibumu tiap minggu.",
         {"tokoh": ["Pak Kades", "{N}"], "suasana": "senang"}),
        ("rumah_baru", "", "Tiga tahun kemudian, sudah empat puluh anak desa singgah. Ada yang jadi perawat, sopir bus, guru, pemilik bengkel.",
         {"tokoh": ["Laras", "{N}", "Bima"], "suasana": "senang"}),
        ("rumah_baru", "", "Setiap Lebaran, mereka pulang membawa oleh-oleh dan berfoto di depan papan kayu yang catnya mulai pudar.",
         {"tokoh": ["Laras", "{N}", "Bima", "Ibu", "Dinda"], "suasana": "senang", "foto": True}),
        ("rumah_baru", "{N}", "[senyum](Aku dulu sendirian di kota orang. Sekarang tidak ada anak Rejoso yang harus sendirian.)",
         {"tokoh": ["Laras", "{N}"], "suasana": "senang"}),
    ],
    "rantau": [
        ("rumah_baru", "", "Kuncinya kamu serahkan pada Ibu. Rumah ini akan menunggu, seperti Ibu dulu menunggumu.",
         {"tokoh": ["Ibu", "{N}", "Laras"], "suasana": "senang", "mood": {"Ibu": "sedih"}}),
        ("rumah_baru", "Ibu", "[senyum]Pergi, Nak. Kali ini Ibu nggak khawatir. Kamu sudah tahu jalan pulang."),
        ("kapal", "", "Untuk kedua kalinya kamu naik kapal. Bukan dek paling bawah. Dan kali ini, ada yang menggenggam tanganmu.",
         {"tokoh": ["Laras", "{N}"], "suasana": "senang"}),
        ("kedai", "", "Di Bandung, Laras membuka cabang kedai kedua. Kamu naik jabatan jadi kepala bagian.",
         {"tokoh": ["Laras", "{N}"], "suasana": "senang"}),
        ("kedai", "Laras", "[ketawa]Kue lapis Rejoso habis lagi! Orang kota ternyata kangen rasa kampung."),
        ("kantor", "", "Tiga tahun kemudian, kamu yang mewawancarai pelamar baru. Seorang anak muda gemetar memegang map lusuh.",
         {"tokoh": ["{N}", "HRD"], "suasana": "senang"}),
        ("kantor", "{N}", "[senyum](Aku kenal tatapan itu. Aku pernah jadi dia.) Kamu diterima. Mulai Senin, ya."),
        ("rumah_baru", "", "Setiap Lebaran kalian pulang ke rumah kuning di Rejoso. Ibu selalu sudah menyapunya sejak subuh.",
         {"tokoh": ["Ibu", "Laras", "{N}", "Bima", "Dinda"], "suasana": "senang", "foto": True}),
        ("rumah_baru", "{N}", "[senyum](Merantau bukan lari dari rumah. Merantau itu cara lain untuk pulang.)",
         {"tokoh": ["Ibu", "Laras", "{N}"], "suasana": "senang"}),
    ],
    "utuh": [
        ("masjid", "", "Setahun kemudian, Bapak jadi muazin cadangan di masjid desa. Suaranya serak, tapi tidak pernah absen subuh.",
         {"tokoh": ["Bapak", "Ustadz Hasan"], "aku": False, "suasana": "senang"}),
        ("pasar", "Ibu", "[ketawa]Bapakmu sekarang tiap pagi ngantar Ibu ke pasar. Kayak pacaran lagi, malu Ibu!",
         {"tokoh": ["Ibu", "Bapak", "{N}"], "suasana": "senang"}),
        ("balai", "", "Lima tahun kemudian, kamu mengajar kelas literasi keuangan di balai desa. Bapak duduk paling depan.",
         {"tokoh": ["Bapak", "{N}", "Pak Kades"], "suasana": "senang"}),
    ],
    "juragan": [
        ("pasar", "", "Lima tahun kemudian. Kue Rejoso dijual sampai Balikpapan. Separuh karyawannya ibu-ibu desa sendiri.",
         {"tokoh": ["Ibu", "Mbok Darmi", "{N}", "Laras"], "suasana": "senang"}),
        ("balai", "{N}", "[senyum]Dulu aku pergi karena di desa nggak ada kerja. Sekarang aku pulang buat bikin kerja.",
         {"tokoh": ["Pak Kades", "{N}", "Laras"], "suasana": "senang"}),
    ],
    "berbakti": [
        ("rumah_baru", "", "Tiga tahun kemudian. Dinda wisuda. Toganya kebesaran, senyumnya lebih besar lagi.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
        ("rumah_baru", "Dinda", "[nangis]Ini buat Kakak. (menyerahkan amplop) Gaji pertama Dinda. Giliran Dinda yang jaga Ibu.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
        ("desa", "", "Kamu mulai menulis surat untuk dirimu sendiri: 'Sekarang giliranmu bahagia.'",
         {"tokoh": ["{N}"], "suasana": "senang"}),
    ],
    "pacaran": [
        ("masjid", "", "Setahun kemudian, Laras datang bersama ibunya. Kali ini bukan bawa kue. Bawa cincin.",
         {"tokoh": ["Laras", "Bu Wati", "{N}", "Ibu"], "suasana": "senang"}),
        ("rumah_baru", "Ibu", "[nangis]Rumah ini dibangun anak Ibu, dan dilamar di teras rumah ini juga. Ibu bahagia sekali.",
         {"tokoh": ["Laras", "{N}", "Ibu", "Dinda"], "suasana": "senang"}),
    ],
}


def dobel(ln):
    """Baris lama END_TEXT yang kini dobel dengan alur Bab 6: akad nikah (pemain sudah menikah sebelum membangun rumah)
    dan pengumuman 'Enam/Delapan bulan kemudian rumah berdiri' (sudah diganti pembangunan bertahap + syukuran)."""
    bg, _, tx = ln[0], ln[1], ln[2]
    if bg == "masjid":
        return True
    return tx.startswith(("Enam bulan kemudian", "Delapan bulan kemudian")) or tx.startswith("Selamat datang di rumah kita")
