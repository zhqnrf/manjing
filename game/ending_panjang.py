"""Lanjutan ending (selain ending rumah, yang sudah punya syukuran & epilog di bangun_rumah).
Setiap ending ditambah babak "sesudahnya": berbulan-bulan sampai bertahun-tahun kemudian, supaya akhir cerita
tidak terasa terpotong. Ending buruk tetap buruk, tapi ditutup dengan secercah pelajaran / harapan.
Teks memakai nama tokoh cowok (Laras, Rani, Bayu); gender.tx menukarnya untuk tokoh cewek."""

S = "sedih"
B = "senang"


def _t(*tokoh, suasana=None, **kw):
    d = {"tokoh": list(tokoh)}
    if suasana:
        d["suasana"] = suasana
    d.update(kw)
    return d


LANJUT = {
    "pulang": [
        ("desa", "", "Minggu pertama di rumah, kamu hampir tidak keluar kamar. Malu ketemu tetangga.",
         _t("{N}", suasana=S)),
        ("warung", "Bayu", "[ketawa]Heh, perantau gagal! Sini ngopi. Aku juga pernah pulang dari Batam cuma bawa sandal jepit.",
         _t("Bayu", "{N}", suasana=B)),
        ("warung", "Bayu", "[senyum]Gagal sekali itu biaya sekolah. Yang mahal itu kalau berhenti mencoba.",
         _t("Bayu", "{N}")),
        ("pasar", "", "Kamu mulai bantu Ibu di pasar tiap subuh, sambil mengulang materi kursus dari buku catatan lusuh.",
         _t("Ibu", "{N}", suasana=B)),
        ("balai", "", "Malamnya kamu mengajari anak-anak desa mengetik di komputer balai yang sudah tua. Gratis.",
         _t("Pak Kades", "{N}", "Dinda", suasana=B)),
        ("balai", "Pak Kades", "[senyum]Kamu tahu? Ada tiga anak yang sekarang bisa bikin surat lamaran sendiri. Karena kamu.",
         _t("Pak Kades", "{N}")),
        ("kapal", "", "Setahun kemudian. Kapal yang sama, dek yang sama. Tapi kali ini tasmu berisi map lamaran yang rapi.",
         _t("{N}", suasana=B)),
        ("kapal", "Ibu", "[senyum](telepon) Nak, Ibu nggak minta kamu sukses. Ibu cuma minta kamu kabari tiap malam. Janji?",
         _t("{N}")),
        ("kapal", "{N}", "[senyum](Janji, Bu. Kali ini aku tahu caranya. Kali ini aku tidak sendirian.)",
         _t("{N}", suasana=B)),
    ],
    "rani": [
        ("kontrakan", "", "Rani pergi tanpa pamit. Yang tertinggal di kontrakan cuma gaun resepsi dan tumpukan surat tagihan.",
         _t("{N}", suasana=S)),
        ("kos", "", "Kamu pindah ke kamar kos tiga kali tiga meter. Kerja ojol dari subuh, jaga warnet sampai tengah malam.",
         _t("{N}", suasana=S)),
        ("kos", "Ibu", "[sedih](telepon) Nak... penagih telepon Ibu lagi. Ibu bilang Ibu nggak tahu kamu di mana.",
         _t("{N}", mood={"{N}": "sedih"})),
        ("kos", "{N}", "[nangis]Maaf, Bu. Aku yang salah. Aku pikir pesta itu bikin semua orang bahagia.",
         _t("{N}", suasana=S)),
        ("pasar", "", "Di Rejoso, Bapak mendengar kabarnya. Untuk pertama kalinya Bapak diam lama, lalu menyalakan rokok tanpa bicara.",
         _t("Bapak", "Ibu", aku=False, suasana=S)),
        ("kos", "", "Empat tahun kemudian. Cicilan terakhir lunas. Kamu menatap layar HP lama sekali, lalu menghapus aplikasinya.",
         _t("{N}")),
        ("desa", "Dinda", "[senyum]Kak, nggak apa-apa pulang. Rumah ini nggak pernah nanya Kakak bawa apa.",
         _t("Dinda", "{N}", "Ibu", mood={"{N}": "sedih"})),
        ("desa", "{N}", "[sedih](Satu malam pesta, empat tahun membayar. Aku tidak akan lupa harganya.)",
         _t("{N}", suasana=S)),
    ],
    "pinjol": [
        ("kos", "", "Berbulan-bulan kamu tidak berani mengangkat telepon. Setiap nada dering terdengar seperti ancaman.",
         _t("{N}", suasana="takut")),
        ("balai", "", "Suatu hari Pak Kades mengumpulkan warga: ada penyuluhan dari lembaga bantuan hukum soal pinjol ilegal.",
         _t("Pak Kades", "Ibu", "{N}")),
        ("balai", "Pak Kades", "Pinjol tanpa izin itu melanggar. Ancaman dan sebar foto itu bisa dilaporkan. Jangan diam sendirian.",
         _t("Pak Kades", "Ibu", "{N}")),
        ("balai", "", "Untuk pertama kalinya kamu berani melapor. Sebagian tagihan ilegal dihentikan. Sisanya kamu cicil pelan-pelan.",
         _t("{N}", "Ibu", suasana=B)),
        ("gudang", "Dinda", "[sedih]Kak, Dinda sudah dua tahun di pabrik. Dinda kangen sekolah. Tapi Dinda nggak nyesel.",
         _t("Dinda", "{N}", suasana=S)),
        ("desa", "", "Tiga tahun kemudian, utang itu akhirnya lunas. Dinda ikut kejar paket C di malam hari.",
         _t("Dinda", "Ibu", "{N}")),
        ("desa", "Ibu", "[senyum]Lapak Ibu memang sudah nggak ada. Tapi Ibu masih punya kalian. Itu cukup.",
         _t("Ibu", "Dinda", "{N}")),
        ("desa", "{N}", "[sedih](Uang yang hilang bisa dicari lagi. Tahun-tahun Dinda yang hilang... tidak bisa.)",
         _t("{N}", suasana=S)),
    ],
    "dipecat": [
        ("kos", "", "Seminggu kemudian kamu akhirnya menelepon Ibu dan menceritakan semuanya. Suaramu pecah di tengah kalimat.",
         _t("{N}", suasana=S)),
        ("kos", "Ibu", "[senyum](telepon) Nak, Bapakmu dulu juga dipecat. Bedanya, kamu berani bilang. Itu sudah lebih baik.",
         _t("{N}")),
        ("kota", "", "Kamu mulai lagi dari bawah: kerja harian di gudang, angkat kardus dari pagi sampai sore.",
         _t("{N}")),
        ("kota", "Dimas", "[senyum]Bro, di gudangku ada lowongan admin. Tapi janji, nggak bolos lagi. Aku yang jamin kamu.",
         _t("Dimas", "{N}", suasana=B)),
        ("kantor", "", "Setahun kemudian. Kartu absensimu penuh, tanpa satu pun tanda merah. Kepala gudang menyalamimu.",
         _t("HRD", "{N}", suasana=B)),
        ("kantor", "HRD", "Kontrakmu kami perpanjang. Kami dengar ceritamu dulu. Orang yang pernah jatuh biasanya lebih hati-hati.",
         _t("HRD", "{N}")),
        ("kos", "{N}", "[senyum](Aku tidak bisa memadamkan semua api sendirian. Aku harus belajar memilih, dan minta tolong.)",
         _t("{N}", suasana=B)),
    ],
    "jodoh": [
        ("juragan", "", "Tahun-tahun berlalu di rumah besar itu. Sepi, rapi, dan dingin seperti etalase toko emas.",
         _t("{N}", suasana=S)),
        ("dapur", "", "Satu-satunya tempat kamu merasa bebas adalah dapur. Diam-diam kamu belajar membuat kue dari buku resep lama.",
         _t("{N}", "Dinda")),
        ("dapur", "Dinda", "[senyum]Kak, kue Kakak enak. Dinda jual di sekolah, ya? Uangnya Kakak tabung sendiri.",
         _t("Dinda", "{N}", suasana=B)),
        ("desa", "", "Dinda kuliah dari uang kue itu. Juragan tidak pernah tahu. Itu rahasia kecil kalian berdua.",
         _t("Dinda", "Ibu", aku=False, suasana=B)),
        ("desa", "Ibu", "[nangis]Nak, maafin Ibu. Ibu dulu nggak cukup kuat untuk bilang 'jangan'.",
         _t("Ibu", "{N}", suasana=S)),
        ("desa", "{N}", "[sedih]Bukan salah Ibu. Aku yang memilih. Tapi Dinda... Dinda harus bisa memilih sendiri nanti.",
         _t("Ibu", "{N}", "Dinda")),
        ("balai", "Dinda", "[senyum](bertahun kemudian, di balai desa) Hari ini Dinda resmi jadi guru. Kakak yang ngajarin Dinda berani.",
         _t("Dinda", "{N}", "Ibu", suasana=B)),
    ],
    "bucin": [
        ("desa", "", "Ibu tidak memarahimu. Ibu cuma menyiapkan nasi hangat dan sambal teri, seperti waktu kamu kecil.",
         _t("Ibu", "{N}", "Dinda", suasana=S)),
        ("desa", "Ibu", "[sedih]Nak, sayang sama orang itu boleh. Tapi jangan sampai lupa sayang sama dirimu sendiri.",
         _t("Ibu", "{N}")),
        ("warung", "Bayu", "[sedih]Aku sudah bilang dari dulu, bro. Tapi ya sudah. Mulai lagi dari nol. Aku temenin.",
         _t("Bayu", "{N}")),
        ("pasar", "", "Kamu kerja apa saja di desa: angkut karung di pasar, bantu panen, jaga warung Bayu malam hari.",
         _t("{N}")),
        ("kos", "", "Setahun kemudian. Sebuah pesan masuk dari nomor lama: 'Hai. Apa kabar? Aku lagi butuh bantuan...' Dari Rani.",
         _t("{N}")),
        ("kos", "{N}", "[senyum](Aku membaca pesan itu lama sekali. Lalu aku menghapusnya. Kali ini tanpa rasa bersalah.)",
         _t("{N}", suasana=B)),
        ("desa", "", "Dua tahun kemudian utang itu lunas. Kamu menabung pelan-pelan, dan belajar berkata 'tidak'.",
         _t("Ibu", "{N}", "Dinda")),
    ],
    "darah": [
        ("penjara", "", "Hari-hari di rumah tahanan berjalan lambat. Setiap Kamis, Ibu datang membawa rantang dan wajah yang makin tua.",
         _t("Ibu", "{N}", suasana=S)),
        ("penjara", "Ibu", "[sedih]Ibu sudah maafin kamu, Nak. Sekarang tinggal kamu yang harus belajar memaafkan dirimu sendiri.",
         _t("Ibu", "{N}", suasana=S)),
        ("penjara", "Ustadz Hasan", "[sedih]Amarah itu api. Yang dibakarnya justru tangan yang memegangnya. Kita mulai dari tobat, ya.",
         _t("Ustadz Hasan", "{N}")),
        ("desa", "", "Di luar, Dinda dan Ibu menumpang di rumah Mbok Darmi. Dinda putus sekolah, berjualan gorengan keliling.",
         _t("Dinda", "Ibu", "Mbok Darmi", aku=False, suasana=S)),
        ("penjara", "", "Bertahun-tahun kemudian. Gerbang besi terbuka. Rambutmu mulai beruban. Tidak ada yang menjemput selain Dinda.",
         _t("Dinda", "{N}", suasana=S)),
        ("makam", "", "Hal pertama yang kamu lakukan: ziarah ke makam Bapak. Kamu duduk lama sekali, tanpa kata.",
         _t("{N}", "Dinda", suasana=S)),
        ("makam", "{N}", "[nangis]Pak... maaf. Aku marah karena Bapak menghancurkan keluarga. Lalu aku melakukan hal yang sama.",
         _t("{N}", "Dinda", suasana=S)),
        ("makam", "Dinda", "[sedih]Ayo pulang, Kak. Ibu nunggu. Kita mulai lagi pelan-pelan.",
         _t("Dinda", "{N}", suasana=S)),
    ],
    "pundak": [
        ("layat", "", "Tujuh hari tahlilan. Rumah kecil itu tidak pernah sepi. Tetangga datang membawa beras, gula, dan doa.",
         _t("Ibu", "Dinda", "Mbok Darmi", aku=False, suasana=S)),
        ("desa", "", "Sebulan kemudian, Bapak datang ke rumah. Bukan untuk minta uang. Ia membawa cangkul dan memperbaiki atap yang bocor.",
         _t("Bapak", "Ibu", aku=False, suasana=S)),
        ("desa", "Bapak", "[nangis]HP judi itu sudah Bapak buang. Terlambat... Bapak tahu. Tapi biar sisa umur Bapak buat kalian.",
         _t("Bapak", "Ibu", "Dinda", aku=False, suasana=S)),
        ("balai", "", "Setahun kemudian. Dinda lulus SMA dengan nilai terbaik. Di bangku keluarga, ada satu kursi yang sengaja dikosongkan.",
         _t("Dinda", "Ibu", "Bapak", "Pak Kades", aku=False, suasana=S)),
        ("balai", "Dinda", "[nangis](pidato kelulusan) Kakakku pernah bilang: setiap capek, ingat Ibu. Hari ini aku ingat Kakak.",
         _t("Dinda", "Ibu", "Bapak", aku=False, suasana=S)),
        ("warung", "Bayu", "[sedih]Aku pasang fotomu di warung, bro. Tiap ada perantau muda pamit, aku bilang: jangan lupa istirahat.",
         _t("Bayu", aku=False, suasana=S)),
        ("makam", "", "Di nisan sederhana itu kini ada sebuah gelang manik, dililitkan Dinda setiap kali datang.",
         _t("Ibu", "Dinda", aku=False, suasana=S)),
    ],
}


def sisip(eid, lines):
    """Babak lanjutan disambung setelah adegan ending aslinya."""
    return list(lines) + list(LANJUT.get(eid, []))
