"""Tokoh utama cowok / cewek.

Cowok (l): cerita asli (pacar Rani, jodoh Laras, Bapak menjadikanmu penjamin pinjol).
Cewek (p): pacar Reza, jodoh Bagas, Bapak mau menjodohkanmu dengan Juragan Harto
demi melunasi utang. Teks lain diubah otomatis lewat tx()."""
import re

CUR = "l"                       # jenis kelamin profil yang sedang dimainkan

CAST_P = {"Rani": "Reza", "Laras": "Bagas", "Bayu": "Wulan"}
DEFAULT_NAME = {"l": "Yudi", "p": "Cika"}

# kalimat khusus yang harus ditulis ulang untuk tokoh cewek (dicek sebelum ganti nama)
SENTENCES_P = [
    ("Berarti tahun ini kita lamaran, kan? Mama udah nanya terus.",
     "Berarti tahun ini aku ngelamar kamu, kan? Mamaku udah nanya terus."),
    ("Mama minta mahar 30 juta. Katanya biar nggak malu sama keluarga besar.",
     "Mamaku mau resepsi 30 juta. Katanya keluargamu harus nanggung separuh."),
    ("Mama udah nerima lamaran orang lain. Dia PNS. Keluarganya... nggak ribet.",
     "Mama udah ngenalin aku ke anak temannya. Dia PNS. Keluarganya... nggak ribet."),
    ("Keluargaku minta mahar 30 juta dan resepsi di gedung.",
     "Keluargaku mau resepsi di gedung, 30 juta, separuhnya kamu. Habis nikah kamu berhenti kerja, "
     "nggak usah kirim uang ke keluargamu lagi."),
    ("Laki-laki yang sayang ibunya", "Perempuan yang sayang ibunya"),
    ("Kamu jadi laki-laki yang lebih baik dari Bapak", "Kamu jadi orang yang jauh lebih baik dari Bapak"),
    ("Nggak akan pergi seperti ayahmu", "Nggak akan pergi seperti ayahmu"),
    ("aku mau jadi bapak", "aku mau jadi ibu"),
    ("Anaknya Mbakyu! Sudah besar kamu, Le!", "Anaknya Mbakyu! Sudah gede kamu, Nduk!"),
    ("Sayang! Selamat", "Sayang! Selamat"),
    ("Aku capek sama cowok yang nggak punya masa depan", "Aku capek sama cewek yang nggak punya masa depan"),
    ("bersama lelaki berjam tangan emas", "bersama perempuan bergaun mahal"),
    ("Pacar temenku aja beliin HP baru", "Pacar temenku aja dibeliin HP baru sama cowoknya"),
    ("Mbak, saya cuma melayani pembeli", "Mas Reza, saya cuma melayani pembeli"),     # Bagas ke Reza
    # tokoh cewek tidak melamar: dia yang dilamar Bagas (lihat propose_lines_p)
    ("LAMAR LARAS (", "TERIMA LAMARAN LARAS ("),
    ("Lamar Laras di kedai!", "Temui Laras di kedai: dia mau melamarmu!"),
    ("Sebelum melamar: ", "Sebelum dilamar: "),
    ("Misi baru: Melamar Laras!", "Misi baru: Dilamar Laras!"),
    ("Bab 4: Melamar Laras", "Bab 4: Dilamar Laras"),
    ("lalu lamar Laras di kedai.", "lalu temui Laras di kedai, dia mau melamarmu."),
]
_WORDS_P = [
    (re.compile(r"\bRani\b"), "Reza"),
    (re.compile(r"\bLaras\b"), "Bagas"),
    (re.compile(r"\bBayu\b"), "Wulan"),
    (re.compile(r"\bBay\b"), "Lan"),
    (re.compile(r"\bBAYU\b"), "WULAN"),
    (re.compile(r"\bMas\b(?=\s*(?:[,.!?)]|\.\.\.|$))"), "Mbak"),
    (re.compile(r"\bLe\b(?=[,.!?]|$)"), "Nduk"),
    (re.compile(r"\bbro\b"), "sis"),
    (re.compile(r"\bBro\b"), "Sis"),
    (re.compile(r"\bLARAS\b"), "BAGAS"),
    (re.compile(r"\bRANI\b"), "REZA"),
    (re.compile(r"\bRan\b"), "Za"),                     # panggilan pendek Rani -> Reza ("Ran, cukup." -> "Za, cukup.")
]
_memo = {}


def tx(s):
    """Ubah teks sesuai jenis kelamin tokoh utama yang sedang dimainkan."""
    if CUR != "p" or not s:
        return s
    got = _memo.get(s)
    if got is not None:
        return got
    out = s
    for a, b in SENTENCES_P:
        out = out.replace(a, b)
    for pat, rep in _WORDS_P:
        out = pat.sub(rep, out)
    if JODOH != "Bagas":                                 # pasangan acak: ganti nama di semua kalimat
        out = re.sub(r"\bBagas\b", JODOH, out)
        out = re.sub(r"\bBAGAS\b", JODOH.upper(), out)
    if len(_memo) > 4000:
        _memo.clear()
    _memo[s] = out
    return out


def cast(name):
    return CAST_P.get(name, name) if CUR == "p" else name


def is_p(st=None):
    return (st or {}).get("gender", CUR) == "p"


# ----------------------------------------------------------------- tampilan pemain
LOOK_L = dict(skin=(214, 160, 112), hair=(28, 22, 22), shirt=(236, 236, 232), pants=(42, 52, 84),
              style="rapi", top="kemeja")
LOOK_P = dict(skin=(224, 172, 128), hair=(40, 26, 24), shirt=(240, 236, 228), pants=(60, 70, 110),
              style="kuncir", top="kemeja", skirt=True)
PORTRAIT_P = {"skin": (226, 174, 130), "hair": (44, 30, 30), "hairstyle": "gondrong", "cloth": (240, 236, 228),
              "top": "kemeja", "face_w": 18}


JODOH_P = ["Bagas", "Arya", "Fajar", "Rizky"]       # calon pasangan tokoh cewek (dipilih acak)
JODOH = "Bagas"


def apply(st):
    """Pasang tampilan & teks untuk profil ini (dipanggil tiap ganti state)."""
    global CUR, JODOH
    g = (st or {}).get("gender", "l")
    j = (st or {}).get("jodoh") or "Bagas"
    if g == CUR and j == JODOH and st is not None and getattr(apply, "_done", False):
        import baju
        baju.terapkan(st)                          # baju yang dipakai profil ini
        return
    apply._done = True
    CUR = g
    JODOH = j
    CAST_P["Laras"] = j
    _memo.clear()
    import data
    from sprites import make_look
    look = make_look(**(LOOK_P if g == "p" else LOOK_L))
    data.PLAYER_LOOK.clear()
    data.PLAYER_LOOK.update(look)
    import portrait
    portrait.set_player_spec(PORTRAIT_P if g == "p" else None)
    if st:
        import baju
        baju.terapkan(st)


# ----------------------------------------------------------------- adegan pembuka
def opening(st):
    """Bapak pulang marah-marah dan menyuruhmu ikut bayar utangnya (di dalam rumah, beranimasi)."""
    if is_p(st):
        return [
            ("rumah", "", "Malam itu, Ibu dan {N} menghitung uang dagangan di meja. Lalu pintu didobrak dari luar.",
             [("masuk", "Bapak")]),
            ("rumah", "Bapak", "{N}! Mana uang hasil jualan Ibumu?! Bapak butuh sekarang!", [("tunjuk", "Bapak")]),
            ("rumah", "Ibu", "Pak, itu buat modal besok... buat SPP Dinda...", [("gemetar", "Ibu")]),
            ("rumah", "Bapak", "DIAM! (menendang ember sampai terguling) Utang Bapak di aplikasi sudah dua setengah juta!",
             [("tendang", "Bapak")]),
            ("rumah", "Bapak", "Penagihnya tadi datang ke pangkalan. Bapak dipermalukan di depan semua orang!",
             [("mondar", "Bapak")]),
            ("rumah", "{N}", "Itu utang Bapak sendiri. Buat judi, kan?", []),
            ("rumah", "Bapak", "Kurang ajar! (menggebrak meja) Kamu itu anak perempuan, harusnya nurut!",
             [("gebrak", "Bapak")]),
            ("rumah", "Bapak", "Juragan Harto mau bantu lunasi semuanya. Asal kamu mau jadi istri keduanya.",
             [("tunjuk", "Bapak")]),
            ("rumah", "Ibu", "[marah]PAK! Dia anakmu, bukan barang dagangan!", [("diam", "Ibu"), ("dekati:{N}", "Ibu")]),
            ("rumah", "Bapak", "Terserah! Pilih: kawin sama Harto, atau kamu kerja dan bayar utang Bapak!",
             [("tunjuk", "Bapak")]),
            ("rumah", "", "Bapak pergi lagi dan membanting pintu. Dinda menangis di balik tirai.",
             [("pergi", "Bapak"), ("nangis", "Dinda")]),
            ("rumah", "Ibu", "[sedih](memeluk {N}) Ibu nggak akan biarkan kamu dijual, Nak. Sampai kapan pun.",
             [("peluk:{N}", "Ibu"), ("nangis", "Ibu")]),
            ("rumah", "{N}", "(Aku tidak akan dijual. Aku akan cari kerja sendiri, bayar semuanya dengan tanganku.)", []),
        ]
    return [
        ("rumah", "", "Malam itu, Ibu dan {N} sedang makan malam. Lalu pintu didobrak dari luar.", [("masuk", "Bapak")]),
        ("rumah", "Bapak", "{N}! Kamu sudah lulus SMK kok masih di rumah?! Makan, tidur, numpang!", [("tunjuk", "Bapak")]),
        ("rumah", "Ibu", "[sedih]Pak, pelan-pelan... anak-anak sudah tidur.", [("gemetar", "Ibu")]),
        ("rumah", "Bapak", "Utang Bapak di aplikasi sudah dua setengah juta! Penagihnya telepon tiap jam!",
         [("mondar", "Bapak")]),
        ("rumah", "{N}", "Utang buat apa, Pak? Judi lagi?", []),
        ("rumah", "Bapak", "(menggebrak meja sampai gelas pecah) Jangan kurang ajar! Bapak yang besarkan kamu!",
         [("gebrak", "Bapak")]),
        ("rumah", "Bapak", "Kamu anak laki-laki pertama. Tanggung jawabmu bayar utang keluarga! Itu kewajibanmu!",
         [("tunjuk", "Bapak")]),
        ("rumah", "Bapak", "(menendang ember) Kalau nggak sanggup, jangan ngaku anak Bapak!", [("tendang", "Bapak")]),
        ("rumah", "", "Bapak membanting pintu dan pergi lagi ke pangkalan. Dinda mengintip dari balik tirai, menangis.",
         [("pergi", "Bapak"), ("nangis", "Dinda")]),
        ("rumah", "", "Ibu memunguti pecahan gelas dengan tangan gemetar.", [("diam", "Ibu"), ("pungut", "Ibu")]),
        ("rumah", "Ibu", "Maafkan Bapakmu, Nak... dia dulu tidak begitu.", [("nangis", "Ibu")]),
        ("rumah", "{N}", "(Aku akan pergi. Bukan untuk Bapak. Untuk Ibu dan Dinda.)", [("dekati:Ibu", "{N}")]),
    ]


# ----------------------------------------------------------------- kejadian khusus
def dijodohkan(scene):
    """Cewek: Bapak memaksa menikah dengan Juragan Harto."""
    import saga
    st = scene.st
    f = st["flags"]

    def pick(v):
        if v == "tolak":
            f["tolak_harto"] = True
            st["rep"] += 2
            scene.say([("{N}", "Pak. Aku bukan alat bayar utang. Aku kerja. Aku yang akan cicil utang Bapak."),
                       ("Bapak", "Anak tidak tahu diri! Mulai hari ini jangan pulang ke rumah ini!"),
                       ("Ibu", "[marah](merebut telepon) Kalau anakku tidak boleh pulang, Ibu juga ikut pergi, Pak!"),
                       ("", "Untuk pertama kalinya, Bapak terdiam. Lalu sambungan terputus."),
                       ("Ibu", "(pesan, larut malam) Nak, Ibu nggak akan biarkan kamu dijual. Sampai kapan pun."),
                       ("", "Reputasi +2.")], lambda: saga.check_progress(scene))
        else:
            saga.ending(scene, "jodoh")
    scene.say([("Bapak", "(telepon) {N}! Juragan Harto datang tadi. Bawa seserahan. Dia serius."),
               ("Bapak", "Utang Bapak lunas semua, Ibumu dapat kios baru di pasar. Kamu tinggal bilang iya!"),
               ("{N}", "Juragan Harto umurnya enam puluh, Pak! Istrinya sudah dua!"),
               ("Bapak", "Terus kenapa?! Hidupmu enak, keluargamu selamat! Jangan egois!")],
              lambda: saga._menu(scene, "DIJODOHKAN DENGAN JURAGAN HARTO", [
                  ("Tolak dengan tegas", "tolak"),
                  ("Terima, demi utang keluarga", "terima")], pick,
                  ["Utang di pundakmu berat. Tapi ini hidupmu sendiri."]))


def penjamin(scene):
    """Cowok: Bapak diam-diam memakai KTP-mu jadi penjamin pinjol baru."""
    import saga
    st = scene.st
    f = st["flags"]

    def pick(v):
        if v == "lapor":
            f["lapor_ojk"] = True
            st["rep"] += 2
            scene.say([("", "Kamu melapor ke layanan pengaduan dan memblokir data KTP-mu. Pinjaman itu dibatalkan."),
                       ("Bapak", "Kamu laporkan bapakmu sendiri?! Mau Bapak masuk penjara?!"),
                       ("{N}", "Bapak yang pakai namaku tanpa izin. Aku cuma menutup pintu, Pak. Bukan memenjarakan."),
                       ("", "Reputasi +2. Utang tidak bertambah.")], lambda: saga.check_progress(scene))
        else:
            st["debt"] = st.get("debt", 0) + 1000000
            scene.say([("", "Kamu diam. Utang atas namamu bertambah Rp 1.000.000."),
                       ("{N}", "(Lagi-lagi aku yang menanggung. Sampai kapan?)")], lambda: saga.check_progress(scene))
    scene.say([("", "SMS masuk: \"Selamat! Pinjaman Rp 1.000.000 Anda sebagai PENJAMIN telah disetujui.\""),
               ("{N}", "Penjamin? Aku nggak pernah daftar apa-apa!"),
               ("Bapak", "[normal](telepon) Oh, itu. Bapak pinjam KTP-mu waktu kamu pulang. Kamu kan anak laki-laki, wajar."),
               ("Bapak", "[ketawa]Tenang, nanti Bapak bayar. Kalau menang.")],
              lambda: saga._menu(scene, "KTP-MU DIPAKAI BAPAK", [
                  ("Laporkan & blokir data KTP", "lapor"),
                  ("Diam saja, tanggung utangnya (+Rp 1 juta)", "diam")], pick))


HAMIL_P = [("Bagas", "[sedih]Sayang, kamu pucat banget seminggu ini. Kita ke bidan, ya."),
           ("", "Bidan tersenyum sambil menunjukkan hasil tes. Dua garis merah."),
           ("{N}", "Aku... hamil? Ya Allah... aku mau jadi ibu!"),
           ("Bagas", "[ketawa](berlutut, memelukmu) Mulai hari ini kamu nggak boleh angkat galon. Aku yang angkat semuanya."),
           ("{N}", "(Anak ini tidak akan pernah melihat ibunya dibentak. Aku janji.)"),
           ("Ibu", "[ketawa](di telepon, menangis bahagia) Ibu mau jadi nenek! Nanti Ibu yang ajari kamu bikin bubur bayi!")]


def propose_lines_p(bapak):
    lines = [
        ("kedai", "", "Malam itu, kedai sudah tutup. Lampu gantung masih menyala."),
        ("kedai", "Bagas", "[senyum]{N}. Aku cuma tukang roti. Tanganku bau mentega, tabunganku nggak banyak."),
        ("kedai", "Bagas", "[senyum]Tapi aku nggak akan pernah minta kamu berhenti kirim uang ke Ibumu. Keluargamu keluargaku juga."),
        ("kedai", "Bagas", "Maukah kamu menikah denganku?"),
        ("kedai", "{N}", "[senyum]...Kamu tahu itu satu-satunya kalimat yang aku butuhin? Iya. Aku mau."),
        ("kota", "", "Seminggu kemudian, Bagas dan ibunya, Bu Wati, datang melamar ke Desa Rejoso."),
        ("desa", "Bu Wati", "[senyum]Bu, kami datang dengan niat baik. Anak saya tidak punya banyak, tapi hatinya lurus."),
        ("desa", "Ibu", "[sedih]Bu Wati... buat saya itu sudah lebih dari cukup."),
        ("masjid", "", "Sebulan kemudian. Akad nikah di Masjid Al-Ikhlas, Desa Rejoso. Sederhana, tapi penuh."),
        ("masjid", "", "\"Saya terima nikahnya {N}...\" Suara Bagas bergetar. \"SAH!\" seru para saksi."),
        ("masjid", "", "Ibu duduk di sebelahmu, memegangi tanganmu erat-erat. Lalu bahunya mulai berguncang."),
        ("masjid", "Ibu", "(menangis tersedu-sedu) Anak perempuan Ibu... sudah jadi istri orang..."),
        ("masjid", "Ibu", "Dulu kamu Ibu gendong ke pasar subuh-subuh... sekarang..."),
        ("masjid", "", "Ibu tidak sanggup melanjutkan. Kamu memeluknya lama sekali, riasanmu luntur, kamu tidak peduli."),
        ("masjid", "{N}", "Bu, semua ini karena Ibu. Ibu yang dulu bilang aku bukan barang dagangan."),
        ("masjid", "Ibu", "(sambil terisak) Bagas... titip anak Ibu, ya. Dia keras kepala, tapi hatinya baik sekali."),
        ("masjid", "Bagas", "(ikut menangis) Iya, Bu. Mulai hari ini, Bagas juga anak Ibu."),
        ("masjid", "Dinda", "[ketawa]Kak Bagas! Selamat datang di keluarga kami! ...Aduh, Dinda jadi ikut nangis."),
    ]
    if bapak:
        lines += [("masjid", "", "Yang menjadi wali nikahmu... Bapak. Berkemeja bersih, suaranya parau."),
                  ("masjid", "Bapak", "[sedih](memelukmu) Maafkan Bapak, Nak. Bapak pernah mau menjualmu. Bapak malu seumur hidup."),
                  ("masjid", "", "Untuk pertama kalinya dalam hidupmu, kamu melihat Bapak menangis.")]
    else:
        lines += [("masjid", "", "Bapak tidak datang. Pak Kades yang menjadi wali hakim."),
                  ("masjid", "{N}", "(Tidak apa-apa, Pak. Aku tetap memaafkanmu. Tapi aku tidak akan menunggumu lagi.)")]
    lines.append(("kontrakan", "", "BAB 5: RUMAH IMPIAN. Kalian masih mengontrak kamar kecil. Saatnya menabung untuk rumah sendiri."))
    return lines


JODOH_END = [("juragan", "", "Pesta di rumah Juragan Harto berlangsung tiga hari tiga malam. Utang Bapak lunas.",
              {"tokoh": ["Juragan Harto", "{N}", "Bapak"],
               "mood": {"Juragan Harto": "senang", "Bapak": "senang", "{N}": "sedih"}}),
             ("juragan", "Bapak", "[ketawa]Hahaha! Lunas! Pinter kamu, Nak. Bapak bangga sekali.",
              {"tokoh": ["Juragan Harto", "{N}", "Bapak"], "mood": {"Juragan Harto": "senang", "{N}": "sedih"}}),
             ("juragan", "", "Kamu tinggal di rumah besar. Tidak boleh keluar tanpa izin. Tidak boleh bekerja.",
              {"tokoh": ["{N}"], "suasana": "sedih"}),
             ("dapur", "Dinda", "[sedih](berbisik di dapur) Kak... Kakak bahagia?",
              {"tokoh": ["Dinda", "{N}"], "suasana": "sedih"}),
             ("dapur", "{N}", "[senyum]Bahagia, Dek. Jangan bilang Ibu, ya... Kakak cuma kangen rumah.",
              {"tokoh": ["Dinda", "{N}"], "mood": {"Dinda": "sedih"}}),
             ("juragan", "{N}", "[sedih](Aku menyelamatkan keluarga dari utang. Tapi aku kehilangan diriku sendiri.)",
              {"tokoh": ["{N}"], "suasana": "sedih"})]
