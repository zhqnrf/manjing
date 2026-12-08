"""Karier politik setelah Kepala Desa: Walikota Tanjung Rejo -> Gubernur Kepulauan Rejoso -> Presiden RI.

Tiap jabatan punya kantor di peta (Balai Kota & Kantor Gubernur di Kota Tanjung Rejo, Istana Negara di Jakarta),
anggaran yang cair tiap 7 hari, program, masalah harian, dan (presiden) kebijakan negara. Desa sejahtera & warga
puas -> maju ke pemilihan berikutnya. Kampanye blusukan lewat warung di kota-kota wilayah pemilihan.
Ending: walikota, gubernur, presiden (purna tugas), lengser (presiden dijatuhkan rakyat), korupsi (kades.py).
Data di st["kades"]["pol"]."""
import random

from engine import rupiah
import kades

SIKLUS = 7
MIN_HARI = 10
T = 1000000000000        # triliun
M = 1000000000           # miliar
J = 1000000              # juta

LEVELS = {
    "walikota": {
        "kota": "tanjung", "kantor": "balaikota", "judul": "BALAI KOTA TANJUNG REJO", "gelar": "Walikota Tanjung Rejo",
        "sapa": "Pak/Bu Wali", "staf": "Sekda", "kas": 2 * M, "gaji": 25 * J, "naik": "gubernur", "ending": "walikota",
        "anggaran": "APBD kota",
        "program": [
            ("drainase", "Saluran air anti-banjir", 1500 * J, 8, 8, "Rob dan banjir tahunan surut dalam sehari."),
            ("pasar", "Revitalisasi Pasar Besar", 1200 * J, 7, 9, "Lapak bersih, atap rapat, retribusi tetap murah."),
            ("angkot", "Angkot listrik tarif Rp 2.000", 1000 * J, 6, 8, "Buruh dan pelajar hemat ongkos."),
            ("rsud", "RSUD tipe B", 2000 * J, 8, 9, "Warga tidak perlu menyeberang pulau untuk operasi."),
            ("umkm", "Kredit UMKM tanpa bunga", 1000 * J, 9, 5, "Warung dan bengkel kecil bisa tambah modal."),
            ("taman", "Taman kota & ruang terbuka", 600 * J, 4, 7, "Anak-anak punya tempat main, lansia punya tempat jalan pagi."),
        ],
        "masalah": [
            ("rob", [("Sekda", "Pak/Bu Wali, air rob masuk tiga kelurahan pesisir!")],
             [("Pompa darurat & dapur umum (Rp 300 juta)", 4, 8, -300 * J, 0, 0, "Dalam dua hari air surut. Warga memotret Walikota ikut angkat karung pasir."),
              ("Tunggu surut sendiri", -4, -9, 0, 0, 0, "Rob bertahan seminggu. Video warga mengungsi viral.")]),
            ("pkl", [("Sekda", "Pedagang kaki lima memenuhi trotoar. Pemilik toko protes.")],
             [("Relokasi ke pasar baru, lapak gratis setahun", 3, 7, -200 * J, 0, 0, "PKL pindah tanpa ribut. Trotoar lega."),
              ("Gusur dengan Satpol PP", 1, -8, 0, 0, 0, "Bentrok kecil terjadi. Pedagang menangis di depan kamera.")]),
            ("tender", [("Kontraktor", "Proyek jalan lingkar biar perusahaan saya. Ada Rp 300 juta untuk Walikota.")],
             [("Tolak. Tender terbuka online.", 2, 6, 0, 0, 0, "Tender diikuti sebelas perusahaan. Harga proyek turun 20%."),
              ("Terima", -4, 0, 0, 1, 300 * J, "Amplopnya masuk rekening adik iparmu. Jalan lingkarnya bergelombang.")]),
            ("ojol", [("Sekda", "Ratusan ojol dan sopir angkot demo soal rebutan penumpang.")],
             [("Duduk bersama, bagi zona & jam", 3, 7, 0, 0, 0, "Kesepakatan ditandatangani di trotoar balai kota."),
              ("Larang ojol masuk kota", -2, -6, 0, 0, 0, "Ribuan pengemudi kehilangan penghasilan.")]),
            ("pungli", [("Warga", "Urus izin usaha di dinas dimintai 'uang rokok' sejuta, Pak/Bu Wali.")],
             [("Sidak & pecat oknumnya, izin jadi online", 4, 8, 0, 0, 0, "Izin usaha sekarang selesai tiga hari tanpa biaya."),
              ("Biarkan, sudah biasa", -3, -7, 0, 0, 0, "Pengusaha kecil memilih tidak mengurus izin.")]),
        ],
    },
    "gubernur": {
        "kota": "tanjung", "kantor": "kantor_gub", "judul": "KANTOR GUBERNUR KEPULAUAN REJOSO",
        "gelar": "Gubernur Kepulauan Rejoso", "sapa": "Pak/Bu Gubernur", "staf": "Sekda", "kas": 15 * M, "gaji": 60 * J,
        "naik": "presiden", "ending": "gubernur", "anggaran": "APBD provinsi",
        "program": [
            ("kapal", "Kapal perintis antarpulau", 8 * M, 8, 9, "Pulau terluar dapat kapal dua kali seminggu."),
            ("jembatan", "Jembatan Rejoso-Tanjung", 12 * M, 10, 8, "Desa Rejoso dan Tanjung Rejo tersambung jalan darat."),
            ("listrik", "Listrik 24 jam ke pulau kecil", 6 * M, 8, 8, "Malam di pulau kecil tidak gelap lagi."),
            ("beasiswa", "Beasiswa kuliah anak nelayan & petani", 4 * M, 7, 9, "Seribu anak pulau kuliah gratis."),
            ("ikan", "Pelabuhan & cold storage ikan", 5 * M, 9, 6, "Ikan nelayan tidak busuk sebelum terjual."),
            ("wisata", "Promosi wisata bahari", 3 * M, 6, 6, "Turis mulai datang ke pantai-pantai provinsi."),
        ],
        "masalah": [
            ("tenggelam", [("Sekda", "Kapal penumpang tenggelam di selat! Puluhan orang belum ditemukan.")],
             [("Pimpin SAR langsung & santuni keluarga (Rp 2 miliar)", 3, 9, -2 * M, 0, 0, "Semua penumpang ditemukan. Aturan kelaikan kapal diperketat."),
              ("Serahkan ke basarnas pusat", -3, -8, 0, 0, 0, "Pencarian lambat. Keluarga korban berdemo di kantor gubernur.")]),
            ("pasir", [("Pengusaha", "Izin tambang pasir laut, Pak/Bu. Ada Rp 2 miliar untuk 'operasional'.")],
             [("Tolak. Laut itu dapur nelayan.", 3, 7, 0, 0, 0, "Nelayan memasang spanduk terima kasih di dermaga."),
              ("Terima", -6, -2, 0, 1, 2 * M, "Kapal keruk datang. Tiga bulan kemudian pantai abrasi.")]),
            ("bbm", [("Nelayan", "Solar di pulau kecil dua kali harga Jawa. Kami nggak bisa melaut.")],
             [("Bangun SPBU nelayan satu harga (Rp 3 miliar)", 6, 8, -3 * M, 0, 0, "Harga solar pulau sama dengan di kota."),
              ("Itu urusan Pertamina", -2, -6, 0, 0, 0, "Separuh perahu nelayan menganggur di dermaga.")]),
            ("titipan", [("Sekda", "Anak beberapa pejabat minta masuk daftar beasiswa, padahal orang tuanya mampu.")],
             [("Tolak. Seleksi ulang secara terbuka.", 3, 8, 0, 0, 0, "Daftar penerima diumumkan online. Anak nelayan juara olimpiade masuk."),
              ("Loloskan saja", -3, -5, 0, 1, 0, "Seorang wartawan mulai mengumpulkan nama-nama itu.")]),
            ("dbd", [("Kepala Dinas", "Wabah demam berdarah di tiga kabupaten, rumah sakit penuh.")],
             [("Fogging, tenda darurat, dokter relawan (Rp 1 miliar)", 4, 8, -M, 0, 0, "Wabah reda dalam dua minggu."),
              ("Imbau warga 3M saja", -3, -6, 0, 0, 0, "Kasus terus naik sebulan.")]),
        ],
    },
    "presiden": {
        "kota": "jakarta", "kantor": "istana", "judul": "ISTANA NEGARA", "gelar": "Presiden Republik Indonesia",
        "sapa": "Bapak/Ibu Presiden", "staf": "Mensesneg", "kas": 500 * T, "gaji": 62 * J, "naik": None,
        "ending": "presiden", "anggaran": "APBN",
        "program": [
            ("tol_laut", "Tol laut & pelabuhan seluruh pulau", 300 * T, 10, 7, "Harga semen di Papua sama dengan di Jawa."),
            ("bpjs", "Berobat gratis untuk semua (BPJS)", 250 * T, 7, 10, "Tidak ada lagi yang menjual sawah untuk biaya rumah sakit."),
            ("sekolah", "Sekolah gratis sampai SMA + makan siang", 220 * T, 8, 10, "Anak-anak sekolah dengan perut kenyang."),
            ("pangan", "Lumbung pangan & irigasi nasional", 180 * T, 10, 6, "Indonesia berhenti impor beras."),
            ("energi", "Listrik tenaga surya & angin", 200 * T, 8, 6, "Tagihan listrik turun, udara kota lebih bersih."),
            ("internet", "Internet cepat sampai desa terpencil", 120 * T, 7, 8, "Anak di pulau terluar ikut kelas daring."),
            ("rs", "Rumah sakit di setiap kabupaten", 160 * T, 8, 9, "Dokter spesialis sampai ke pelosok."),
        ],
        "masalah": [
            ("gempa", [("Mensesneg", "Gempa 7,2 dan tsunami di pesisir Sulawesi. Ribuan warga mengungsi.")],
             [("Tetapkan bencana nasional, Presiden turun langsung (Rp 40 T)", 4, 10, -40 * T, 0, 0, "Kamu tidur di tenda pengungsian dua malam. Rakyat melihatnya."),
              ("Serahkan ke pemda", -6, -10, 0, 0, 0, "Bantuan terlambat. Pengungsi menjarah toko karena lapar.")]),
            ("beras", [("Menteri Pertanian", "Harga beras naik 40%. Ibu-ibu antre di pasar.")],
             [("Operasi pasar & sikat penimbun (Rp 15 T)", 5, 9, -15 * T, 0, 0, "Gudang penimbun digerebek. Harga turun dalam seminggu."),
              ("Impor beras besar-besaran", -2, 2, -10 * T, 0, 0, "Harga turun, tapi petani menjerit saat panen.")]),
            ("demo", [("Mensesneg", "Ribuan mahasiswa demo di depan Istana menolak RUU yang dinilai titipan.")],
             [("Temui mahasiswa, tunda RUU-nya", 2, 9, 0, 0, 0, "Kamu berdiri di atas mobil komando dan mendengarkan. Demo bubar damai."),
              ("Kerahkan aparat", -3, -12, 0, 0, 0, "Gas air mata, puluhan luka. Kepercayaan rakyat anjlok.")]),
            ("menteri", [("KPK", "Seorang menteri tertangkap tangan menerima suap ekspor. Dia teman kampanyemu.")],
             [("Pecat & serahkan ke KPK", 3, 10, 0, 0, 0, "'Tidak ada teman dalam korupsi,' katamu di depan wartawan."),
              ("Lindungi, intervensi kasusnya", -4, -6, 0, 1, 0, "Kasusnya mendadak lambat. Beberapa penyidik mencatat namamu.")]),
            ("tambang", [("Konglomerat", "Izin tambang nikel di hutan lindung. Ada Rp 1 triliun untuk 'yayasan' Bapak/Ibu.")],
             [("Tolak. Hutan lindung tetap dilindungi.", 4, 7, 0, 0, 0, "Masyarakat adat menari di depan Istana."),
              ("Terima", -8, -3, 0, 1, T, "Rekening yayasan menggemuk. Sungai di hilir mulai keruh.")]),
            ("kapal_asing", [("Panglima TNI", "Kapal ikan asing mencuri di perairan Natuna, dikawal kapal patroli negaranya.")],
             [("Tangkap & tenggelamkan kapal pencuri (Rp 5 T)", 4, 10, -5 * T, 0, 0, "Nelayan Natuna mengibarkan bendera di perahunya."),
              ("Protes diplomatik saja", 0, -5, 0, 0, 0, "Kapal-kapal itu kembali minggu depan.")]),
            ("rupiah", [("Menteri Keuangan", "Rupiah melemah tajam. Harga barang impor naik.")],
             [("Wajibkan devisa ekspor masuk dalam negeri & beli produk lokal", 6, 6, 0, 0, 0, "Rupiah menguat perlahan. UMKM kebanjiran pesanan."),
              ("Habiskan cadangan devisa (Rp 60 T)", 1, 3, -60 * T, 0, 0, "Rupiah tertahan sebentar, lalu melemah lagi.")]),
        ],
    },
}

# kampanye menuju jabatan berikutnya
WILAYAH = {
    "gubernur": {"rejoso": ("Desa Rejoso", ["desa"]), "tanjung": ("Kota Tanjung Rejo", ["tanjung"])},
    "presiden": {"jawa": ("Pulau Jawa", ["jakarta", "bandung", "surabaya"]),
                 "kalimantan": ("Kalimantan", ["balikpapan", "samarinda"]),
                 "sulawesi": ("Sulawesi", ["makassar"]), "nusa": ("Nusa Tenggara", ["nusa"]),
                 "kepulauan": ("Kepulauan Rejoso", ["desa", "tanjung"])},
}
MIN_WILAYAH = {"gubernur": 2, "presiden": 4}
DEBAT = {
    "gubernur": [
        ("Moderator: Provinsi kepulauan ini terpisah laut. Apa jawaban Anda?",
         [("Kapal perintis & jembatan. Laut harus jadi penghubung, bukan pemisah.", 7),
          ("Pindahkan warga pulau kecil ke kota.", -5), ("Tunggu bantuan pusat.", 0)]),
        ("Lawan: Walikota satu kota mau pimpin satu provinsi?",
         [("Tanjung Rejo tidak banjir lagi. Itu bukti, bukan janji.", 7),
          ("Bapak sendiri dua periode di DPRD tidak berbuat apa-apa.", 0), ("Saya akan belajar.", 1)]),
        ("Moderator: Bagaimana mencegah korupsi di pemprov?",
         [("Anggaran & tender online, siapa pun bisa cek.", 7),
          ("Gaji pegawai dinaikkan, pasti tidak korupsi.", 1), ("Korupsi itu budaya, susah.", -5)]),
    ],
    "presiden": [
        ("Moderator: Apa visi Anda untuk Indonesia?",
         [("Indonesia sentris, bukan Jawa sentris. Desa dan pulau terluar dibangun dulu.", 8),
          ("Indonesia jadi macan Asia dalam lima tahun.", 1), ("Melanjutkan program presiden sebelumnya.", 2)]),
        ("Capres petahana: Anda anak desa, tidak paham geopolitik.",
         [("Saya paham harga beras, ongkos kapal, dan rasanya utang rentenir. Itu politik rakyat.", 8),
          ("Bapak paham geopolitik tapi harga cabai pun tidak tahu.", 1), ("(Tersenyum, tidak menjawab)", 0)]),
        ("Moderator: Bagaimana memberantas korupsi?",
         [("Perkuat KPK, rampas aset koruptor, dan saya duluan yang lapor harta.", 8),
          ("Hukuman mati untuk koruptor.", 2), ("Korupsi itu urusan penegak hukum.", -4)]),
    ],
}
SPONSOR = {
    "gubernur": ("Pengusaha Tambang", "Dana kampanye Rp 5 miliar dari kami. Nanti izin tambang pasir dipermudah, ya.", 5 * M),
    "presiden": ("Konglomerat", "Kami siapkan Rp 2 triliun untuk iklan & saksi. Asal proyek kereta cepat jatuh ke kami.", 2 * T),
}
JUDUL_PILIH = {"gubernur": "PILGUB KEPULAUAN REJOSO", "presiden": "PILPRES REPUBLIK INDONESIA"}
KEBIJAKAN = [
    ("pajak_kaya", "Naikkan pajak orang super kaya", 40 * T, 3, 2, "Kas negara bertambah. Para konglomerat mengeluh di TV."),
    ("subsidi", "Alihkan subsidi BBM ke pupuk & nelayan", 60 * T, 5, -4, "Bensin naik sedikit, tapi petani dan nelayan terbantu."),
    ("ruu_aset", "Sahkan UU Perampasan Aset koruptor", 20 * T, 4, 8, "Aset koruptor disita dan masuk kas negara."),
    ("upah", "Naikkan upah minimum nasional 10%", -10 * T, 5, 7, "Buruh bersorak. Sebagian pengusaha kecil kerepotan."),
    ("hemat", "Pangkas perjalanan dinas & mobil mewah pejabat", 15 * T, 2, 7, "Menteri-menteri sekarang naik mobil listrik biasa."),
]


# ================================================================== data
def data(st):
    d = kades.data(st)
    p = d.get("pol")
    if not isinstance(p, dict):
        p = d["pol"] = {}
    p.setdefault("lvl", None)
    p.setdefault("lv", {})
    p.setdefault("c", None)
    p.setdefault("kunjungan", {})
    return p


def level(st):
    return data(st)["lvl"] if isinstance(st.get("kades"), dict) and isinstance(st["kades"].get("pol"), dict) else None


def lv(st, nama=None):
    p = data(st)
    nama = nama or p["lvl"]
    x = p["lv"].setdefault(nama, {})
    for k, v in (("kas", 0), ("sejahtera", 40), ("puas", 60), ("program", []), ("kebijakan", []), ("masalah", []),
                 ("masalah_hari", -1), ("mulai", 0), ("cair", 0)):
        x.setdefault(k, v)
    return x


def gelar(st):
    l_ = level(st)
    return LEVELS[l_]["gelar"] if l_ else ""


def hari_jabat(st):
    return st["day"] - lv(st)["mulai"]


def _klem(v):
    return max(0, min(100, int(v)))


def lantik(st, nama):
    """Mulai menjabat level `nama`: anggaran pertama langsung cair."""
    p = data(st)
    p["lvl"] = nama
    p["c"] = None
    x = lv(st, nama)
    cfg = LEVELS[nama]
    x.update(kas=cfg["kas"], mulai=st["day"], cair=st["day"], sejahtera=40, puas=65, program=[], kebijakan=[],
             masalah=[], masalah_hari=-1)
    kades.data(st)["fase"] = "pejabat"


def tick(st):
    x = lv(st)
    cfg = LEVELS[level(st)]
    cair = 0
    while st["day"] - x["cair"] >= SIKLUS:
        x["cair"] += SIKLUS
        x["kas"] += cfg["kas"]
        st["money"] += cfg["gaji"]
        x["puas"] = _klem(x["puas"] - 3)
        cair += 1
    return cair


def info(st):
    x = lv(st)
    cfg = LEVELS[level(st)]
    return [f"Kas {cfg['anggaran']} {rupiah(x['kas'])}",
            f"Sejahtera {x['sejahtera']} | Kepuasan rakyat {x['puas']} | Hari menjabat {hari_jabat(st)}"]


def bisa_naik(st):
    x = lv(st)
    return LEVELS[level(st)]["naik"] and hari_jabat(st) >= MIN_HARI and x["sejahtera"] >= 70 and x["puas"] >= 70


def bisa_purna(st):
    return hari_jabat(st) >= MIN_HARI and lv(st)["sejahtera"] >= 50


# ================================================================== kantor di peta
def at_kantor(scene, b):
    """Balai Kota / Kantor Gubernur / Istana. True kalau ditangani."""
    st = scene.st
    bid = b.get("id")
    l_ = level(st)
    milik = next((n for n, c in LEVELS.items() if c["kantor"] == bid), None)
    if milik is None:
        return False
    if l_ != milik:
        cfg = LEVELS[milik]
        if milik == "presiden":
            teks = "Istana Negara. Tanpa undangan, Anda tidak bisa masuk. Silakan foto di depan pagar saja."
        else:
            teks = f"Ini {cfg['judul'].title()}. Ada keperluan apa? Pelayanan warga di loket depan, ya."
        if l_:
            teks = f"{LEVELS[l_]['sapa']}, kantor {LEVELS[l_]['gelar']} bukan di sini, tapi di {kantor_nama(l_)}."
        scene.say([(b.get("owner") or "Satpam", teks)])
        return True
    tick(st)
    if kades.data(st)["korupsi"] >= 2:
        kades.ditangkap(scene)
        return True
    if l_ == "presiden" and lv(st)["puas"] <= 15:
        lengser(scene)
        return True
    menu_kantor(scene)
    return True


def kantor_nama(l_):
    import world
    cfg = LEVELS[l_]
    b = next((b for b in world.CITIES[cfg["kota"]]["buildings"] if b["id"] == cfg["kantor"]), None)
    return f"{b['name']}, {world.CITIES[cfg['kota']]['name']}" if b else cfg["judul"].title()


def at_balai_desa(scene):
    """Balai Desa Rejoso saat kamu sudah pejabat: sapaan + arah kantor."""
    st = scene.st
    l_ = level(st)
    if not l_:
        return False
    scene.say([("Pak Kades", f"[senyum]Lho, {LEVELS[l_]['sapa']} mampir ke balai lama! Bayu sekarang yang pegang desa."),
               ("Pak Kades", f"Kantormu sekarang di {kantor_nama(l_)}. Jangan lupa pulang, ya.")])
    return True


def menu_kantor(scene):
    st = scene.st
    p = data(st)
    l_ = p["lvl"]
    cfg = LEVELS[l_]
    import saga
    x = lv(st)
    opts = [("Bangun program", "program"),
            ("Selesaikan masalah hari ini" + (" (sudah)" if x["masalah_hari"] == st["day"] else ""), "masalah")]
    if l_ == "presiden":
        opts.append(("Kebijakan negara", "kebijakan"))
    opts.append(("Laporan", "laporan"))
    c = p["c"]
    if c:
        opts += kampanye_opsi(st)
    elif bisa_naik(st):
        opts.append((f"Maju {JUDUL_PILIH[cfg['naik']].title()}", "naik"))
    if bisa_purna(st) and not c:
        opts.append((f"Akhiri masa jabatan dengan hormat (ENDING {cfg['gelar'].split()[0]})", "purna"))
    opts.append(("Kembali", "kembali"))
    inf = info(st)
    if c:
        inf.append(f"Kampanye {JUDUL_PILIH[c['ke']].title()}: dukungan {c['suara']}%, "
                   f"wilayah {len(c['wilayah'])}/{MIN_WILAYAH[c['ke']]}")
    elif cfg["naik"] and not bisa_naik(st):
        inf.append(f"Syarat maju: menjabat {MIN_HARI} hari, sejahtera & kepuasan 70.")
    saga._menu(scene, cfg["judul"], opts, lambda v: pilih(scene, v), inf)


def pilih(scene, v):
    st = scene.st
    if v == "program":
        menu_program(scene)
    elif v == "masalah":
        masalah(scene)
    elif v == "kebijakan":
        menu_kebijakan(scene)
    elif v == "laporan":
        laporan(scene)
    elif v == "naik":
        mulai_kampanye(scene)
    elif v == "purna":
        import saga
        cfg = LEVELS[level(st)]

        def akhir(x):
            if x == "ya":
                saga.ending(scene, cfg["ending"])
            else:
                menu_kantor(scene)
        saga._menu(scene, "AKHIRI CERITA?", [(f"Ya, purna tugas sebagai {cfg['gelar']} (TAMAT)", "ya"),
                                             ("Belum", "belum")], akhir, ["Memilih ini akan menamatkan cerita."])
    elif v and v.startswith("k_"):
        pilih_kampanye(scene, v[2:])


def menu_program(scene):
    st = scene.st
    x = lv(st)
    cfg = LEVELS[level(st)]
    import saga
    opts = []
    for pr in cfg["program"]:
        if pr[0] in x["program"]:
            opts.append((f"{pr[1]} (sudah)", pr[0], False))
        else:
            opts.append((f"{pr[1]} - {rupiah(pr[2])}", pr[0], x["kas"] >= pr[2]))
    opts.append(("Kembali", "kembali"))

    def pick(v):
        if v == "kembali":
            menu_kantor(scene)
            return
        pr = next(p for p in cfg["program"] if p[0] == v)
        if x["kas"] < pr[2]:
            scene.say([(cfg["staf"], "Anggarannya belum cukup. Tunggu pencairan berikutnya.")])
            return
        x["kas"] -= pr[2]
        x["program"].append(v)
        x["sejahtera"] = _klem(x["sejahtera"] + pr[3])
        x["puas"] = _klem(x["puas"] + pr[4])
        scene.say([("", f"{pr[1]}: selesai. {pr[5]}"),
                   ("", f"Sejahtera +{pr[3]}, kepuasan +{pr[4]}. Sisa kas {rupiah(x['kas'])}.")],
                  lambda: menu_program(scene))
    saga._menu(scene, "PROGRAM " + cfg["gelar"].upper(), opts, pick, info(st)[:1])


def menu_kebijakan(scene):
    st = scene.st
    x = lv(st)
    import saga
    opts = [((f"{k[1]} (sudah)" if k[0] in x["kebijakan"] else k[1]), k[0], k[0] not in x["kebijakan"]) for k in KEBIJAKAN]
    opts.append(("Kembali", "kembali"))

    def pick(v):
        if v == "kembali":
            menu_kantor(scene)
            return
        k = next(k for k in KEBIJAKAN if k[0] == v)
        x["kebijakan"].append(v)
        x["kas"] = max(0, x["kas"] + k[2])
        x["sejahtera"] = _klem(x["sejahtera"] + k[3])
        x["puas"] = _klem(x["puas"] + k[4])
        scene.say([("Mensesneg", f"Keputusan Presiden ditandatangani: {k[1]}."), ("", k[5]),
                   ("", f"Kas {'+' if k[2] >= 0 else '-'}{rupiah(abs(k[2]))}, sejahtera {k[3]:+d}, kepuasan {k[4]:+d}.")],
                  lambda: menu_kebijakan(scene))
    saga._menu(scene, "KEBIJAKAN NEGARA", opts, pick, info(st))


def laporan(scene):
    st = scene.st
    x = lv(st)
    cfg = LEVELS[level(st)]
    sudah = [p[1] for p in cfg["program"] if p[0] in x["program"]]
    scene.say([(cfg["staf"], f"Kas {cfg['anggaran']} {rupiah(x['kas'])}. Sejahtera {x['sejahtera']}, kepuasan rakyat {x['puas']}."),
               (cfg["staf"], "Program berjalan: " + (", ".join(sudah) if sudah else "belum ada.")),
               (cfg["staf"], f"{cfg['sapa']} sudah menjabat {hari_jabat(st)} hari.")], lambda: menu_kantor(scene))


def masalah(scene):
    st = scene.st
    x = lv(st)
    cfg = LEVELS[level(st)]
    import saga
    if x["masalah_hari"] == st["day"]:
        scene.say([(cfg["staf"], "Masalah hari ini sudah ditangani. Besok pasti ada lagi.")], lambda: menu_kantor(scene))
        return
    sisa = [m for m in cfg["masalah"] if m[0] not in x["masalah"]] or cfg["masalah"]
    m = random.Random(st["day"] * 19 + len(x["masalah"])).choice(sisa)
    x["masalah_hari"] = st["day"]
    x["masalah"].append(m[0])

    def pick(i):
        _, sj, ps, kas, kor, uang, teks = m[2][i]
        if kas < 0 and x["kas"] < -kas:
            sj, ps, kas = -3, -7, 0
            teks = "Anggaran tidak cukup. Penanganan terlambat dan rakyat kecewa."
        x["sejahtera"] = _klem(x["sejahtera"] + sj)
        x["puas"] = _klem(x["puas"] + ps)
        x["kas"] += kas
        kades.data(st)["korupsi"] += kor
        st["money"] += uang
        scene.say([("", teks), ("", f"Sejahtera {sj:+d}, kepuasan {ps:+d}.")], lambda: menu_kantor(scene))
    scene.say(m[1], lambda: saga._menu(scene, "MASALAH HARI INI", [(o[0], i) for i, o in enumerate(m[2])], pick,
                                       info(st)[:1]))


# ================================================================== kampanye Pilgub / Pilpres
def mulai_kampanye(scene):
    st = scene.st
    p = data(st)
    ke = LEVELS[p["lvl"]]["naik"]
    x = lv(st)
    awal = _klem(10 + x["sejahtera"] // 4 + x["puas"] // 4)
    p["c"] = {"ke": ke, "suara": awal, "wilayah": [], "debat": False, "sponsor": False}
    nama = {"gubernur": "Gubernur Kepulauan Rejoso", "presiden": "Presiden Republik Indonesia"}[ke]
    wil = ", ".join(w[0] for w in WILAYAH[ke].values())
    scene.say([("", f"Relawan dari berbagai daerah datang. Kamu resmi calon {nama}."),
               ("Ibu", "[senyum]Ibu nggak ngerti politik, Nak. Ibu cuma minta satu: jangan berubah jadi orang lain."),
               ("", f"Kampanye: blusukan di warung kota-kota wilayah ({wil}), minimal {MIN_WILAYAH[ke]} wilayah. "
                    "Debat dan hari pencoblosan lewat kantormu.")], lambda: menu_kantor(scene))


def kampanye_opsi(st):
    c = data(st)["c"]
    out = []
    if not c["debat"]:
        out.append(("Kampanye: debat capres/cagub (TV nasional)" if c["ke"] == "presiden" else "Kampanye: debat cagub", "k_debat"))
    if not c["sponsor"]:
        out.append(("Kampanye: temui calon donatur besar", "k_sponsor"))
    if c["debat"] and len(c["wilayah"]) >= MIN_WILAYAH[c["ke"]]:
        out.append((f"HARI PENCOBLOSAN {JUDUL_PILIH[c['ke']]}", "k_coblos"))
    return out


def pilih_kampanye(scene, v):
    st = scene.st
    c = data(st)["c"]
    import saga
    if v == "debat":
        c["debat"] = True
        kades.data(st)["_tmp_suara"] = c["suara"]
        kades.debat(scene, DEBAT[c["ke"]], "_tmp_suara", "DEBAT " + JUDUL_PILIH[c["ke"]], lambda: _selesai_debat(scene))
    elif v == "sponsor":
        c["sponsor"] = True
        siapa, kata, uang = SPONSOR[c["ke"]]

        def pick(x):
            if x == "terima":
                c["suara"] = _klem(c["suara"] + 12)
                kades.data(st)["korupsi"] += 1
                scene.say([("", f"Dana {rupiah(uang)} mengalir ke rekening tim. Baliho wajahmu ada di mana-mana."),
                           ("", "Dukungan +12%. Tapi utang budi itu dicatat.")], lambda: menu_kantor(scene))
            else:
                c["suara"] = _klem(c["suara"] + 4)
                scene.say([("{N}", "Saya mau menang tanpa utang budi ke siapa pun."),
                           ("", "Relawan patungan Rp 10.000-an. Media memberitakan 'kampanye receh'. Dukungan +4%.")],
                          lambda: menu_kantor(scene))
        scene.say([(siapa, kata)], lambda: saga._menu(scene, "DONATUR BESAR", [
            ("Tolak", "tolak"), (f"Terima {rupiah(uang)}", "terima")], pick, ["Utang budi dibayar dengan kebijakan."]))
    elif v == "coblos":
        pencoblosan(scene)


def _selesai_debat(scene):
    st = scene.st
    c = data(st)["c"]
    c["suara"] = kades.data(st).pop("_tmp_suara", c["suara"])
    menu_kantor(scene)


def opsi_warung(st, kota):
    """Blusukan kampanye / kunjungan kerja presiden di warung kota."""
    l_ = level(st)
    if not l_:
        return []
    p = data(st)
    c = p["c"]
    out = []
    if c:
        for wid, (nama, kotas) in WILAYAH[c["ke"]].items():
            if kota in kotas and wid not in c["wilayah"]:
                out.append((f"Blusukan kampanye ({nama})", "pol_blusukan_" + wid))
    if l_ == "presiden" and not c:
        for wid, (nama, kotas) in WILAYAH["presiden"].items():
            if kota in kotas and p["kunjungan"].get(wid, -99) + SIKLUS <= st["day"]:
                out.append((f"Kunjungan kerja Presiden ({nama})", "pol_kunker_" + wid))
    return out


def pilih_warung(scene, v):
    st = scene.st
    p = data(st)
    if v.startswith("pol_blusukan_"):
        wid = v[len("pol_blusukan_"):]
        c = p["c"]
        if st.get("energy", 100) < 15:
            scene.say([("{N}", "(Badanku remuk. Istirahat dulu.)")])
            return
        st["energy"] = max(0, st.get("energy", 100) - 15)
        c["wilayah"].append(wid)
        c["suara"] = _klem(c["suara"] + 7)
        nama = WILAYAH[c["ke"]][wid][0]
        scene.say([("", f"Kamu duduk di bangku warung, pesan kopi, dan mendengarkan. Warga {nama} berkerumun."),
                   ("Warga", random.choice(["Ini yang dari desa itu? Bajunya biasa saja, ya.",
                                            "Pak/Bu, harga pupuk tolong diurus!", "Foto dulu, foto! Buat ditunjukkan ke emak."])),
                   ("", f"Dukungan +7%. Wilayah kampanye {len(c['wilayah'])}/{MIN_WILAYAH[c['ke']]}.")])
    elif v.startswith("pol_kunker_"):
        wid = v[len("pol_kunker_"):]
        p["kunjungan"][wid] = st["day"]
        x = lv(st)
        x["puas"] = _klem(x["puas"] + 5)
        x["sejahtera"] = _klem(x["sejahtera"] + 1)
        nama = WILAYAH["presiden"][wid][0]
        scene.say([("", f"Kunjungan kerja ke {nama}. Kamu makan di warung bersama warga, tanpa karpet merah."),
                   ("Warga", "Presiden makan nasi bungkus di sini! Nggak nyangka."),
                   ("", "Kepuasan rakyat +5.")])


def pencoblosan(scene):
    st = scene.st
    p = data(st)
    c = p["c"]
    if kades.data(st)["korupsi"] >= 2:
        kades.ditangkap(scene)
        return
    rng = random.Random(st["day"] * 23 + 5)
    kita = _klem(c["suara"] + rng.randint(-3, 3))
    ke = c["ke"]
    from scenes import DialogScene
    g = scene.game
    kembali = type(scene)
    if kita > 50:
        lama = LEVELS[p["lvl"]]["gelar"]
        lantik(st, ke)
        st["rep"] = st.get("rep", 0) + 3
        cfg = LEVELS[ke]
        lines = [("balai" if ke == "gubernur" else "kantor", "", f"Hitung cepat: {kita}%. Kamu menang {JUDUL_PILIH[ke].title()}.",
                  {"tokoh": ["{N}", "Ibu"], "suasana": "senang"}),
                 ("balai" if ke == "gubernur" else "kantor", "Ibu",
                  "[nangis]Dulu Ibu takut kamu nggak pulang dari rantau. Sekarang kamu pulang bawa satu " +
                  ("provinsi." if ke == "gubernur" else "negara.")),
                 ("kantor", "", f"Dilantik sebagai {cfg['gelar']}. Jabatan {lama} diserahkan ke wakilmu. "
                                f"Kantor barumu: {kantor_nama(ke)}.", {"tokoh": ["{N}"], "suasana": "senang"})]
        g.change(DialogScene(g, lines, lambda: g.change(kembali(g))))
        return
    p["c"] = None
    scene.say([("", f"Hitung cepat: kamu {kita}%, lawan {100 - kita}%. Kamu kalah."),
               ("Ibu", "[senyum]Kalah pemilu itu bukan kalah hidup, Nak. Kamu masih punya rakyat yang kamu urus."),
               ("", f"Kamu tetap {LEVELS[p['lvl']]['gelar']}. Bisa mencoba lagi kalau syaratnya terpenuhi.")],
              lambda: menu_kantor(scene))


def lengser(scene):
    import saga
    scene.say([("Mensesneg", "Bapak/Ibu Presiden... jutaan orang turun ke jalan di seluruh provinsi. DPR mulai bicara pemakzulan."),
               ("{N}", "(Aku dulu janji mendengarkan. Kapan terakhir aku benar-benar mendengar?)")],
              lambda: saga.ending(scene, "lengser"))


# ================================================================== ending
END_TEXT = {
    "gubernur": [
        ("kantor", "", "Lima tahun kemudian. Hari terakhirmu sebagai Gubernur Kepulauan Rejoso.", {"tokoh": ["{N}"], "suasana": "senang"}),
        ("pasar", "", "Jembatan Rejoso-Tanjung ramai motor tiap pagi. Kapal perintis sampai ke pulau paling ujung.",
         {"tokoh": ["Ibu", "{N}"], "suasana": "senang"}),
        ("pasar", "Ibu", "[senyum]Sekarang ke pasar kota Ibu cukup naik motor, nggak perlu nunggu kapal."),
        ("desa", "", "Anak-anak nelayan yang dulu putus sekolah sekarang jadi guru, dokter, dan insinyur kapal.",
         {"tokoh": ["Dinda", "{N}"], "suasana": "senang"}),
        ("desa", "Dinda", "[senyum]Kak, aku lulus jadi dokter lewat beasiswa provinsi. Yang tanda tangan SK-nya Kakak sendiri."),
        ("rumah", "", "Kamu pulang ke Rejoso tanpa mobil dinas. Rumah Ibu masih yang dulu, cuma atapnya lebih rapat.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
    ],
    "presiden": [
        ("kantor", "", "Lima tahun kemudian. Upacara serah terima jabatan Presiden di Istana Negara.", {"tokoh": ["{N}", "Ibu"], "suasana": "senang"}),
        ("kantor", "Ibu", "[nangis]Nak... dulu Ibu jualan di pasar desa. Hari ini Ibu duduk di Istana."),
        ("kantor", "", "Indonesia berhenti impor beras. Anak-anak sekolah gratis sampai SMA. Pulau terluar dapat internet.",
         {"tokoh": ["{N}"], "suasana": "senang"}),
        ("kantor", "{N}", "(Aku cuma anak desa yang dulu nggak punya ongkos kapal. Ternyata itu bekal paling penting.)"),
        ("desa", "", "Hari pertama setelah lengser, kamu pulang ke Desa Rejoso naik kapal ekonomi.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
        ("desa", "Pak Kades", "[ketawa]Bapak kasih surat pengantar merantau ke anak ini. Dia pulang jadi mantan Presiden!"),
        ("rumah", "Dinda", "[senyum]Pak/Bu Mantan Presiden, piringnya tetap cuci sendiri, ya.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
    ],
    "lengser": [
        ("kantor", "", "Demo terbesar dalam sejarah memenuhi jalan di depan Istana. Kamu menonton dari jendela.",
         {"tokoh": ["{N}"], "suasana": "sedih"}),
        ("kantor", "", "Kamu mengundurkan diri lewat siaran langsung. Tanganmu gemetar memegang kertas pidato.",
         {"tokoh": ["{N}"], "suasana": "sedih"}),
        ("desa", "Ibu", "[sedih]Nak, pulang. Di sini kamu bukan presiden. Kamu anak Ibu.", {"tokoh": ["Ibu", "{N}"], "suasana": "sedih"}),
        ("desa", "{N}", "(Aku lupa bahwa kursi itu dipinjamkan rakyat. Bukan milikku.)"),
    ],
}
ENDINGS = [
    ("gubernur", "Gubernur Kepulauan", "Dari kades dan walikota, terpilih memimpin Provinsi Kepulauan Rejoso sampai purna tugas."),
    ("presiden", "Anak Desa di Istana", "Terpilih menjadi Presiden Republik Indonesia dan memimpin negara sampai purna tugas."),
    ("lengser", "Turun di Tengah Jalan", "Menjadi presiden, lalu kehilangan kepercayaan rakyat dan mundur."),
]
CLUE = {
    "gubernur": "Clue: jadi walikota yang disukai rakyat, lalu maju Pilgub dan blusukan di warung kota-kota provinsi.",
    "presiden": "Clue: dari gubernur, maju Pilpres. Blusukan ke warung di Jawa, Kalimantan, Sulawesi, dan pulau lain.",
    "lengser": "Clue: jadi presiden, lalu abaikan rakyat sampai kepuasan mereka habis.",
}
BODY = {
    "gubernur": "{N} memimpin Provinsi Kepulauan Rejoso dan menyambungkan pulau-pulaunya. Ending pemimpin daerah.",
    "presiden": "Anak perantau dari Desa Rejoso menjadi Presiden Republik Indonesia dan purna tugas dengan hormat. ENDING PUNCAK.",
    "lengser": "{N} sampai di kursi presiden, tapi berhenti mendengarkan rakyat dan turun di tengah jalan. Ending buruk.",
}
