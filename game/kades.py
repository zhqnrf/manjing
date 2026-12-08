"""Jalur Kepala Desa -> Walikota.

Balai Desa Rejoso: Pak Kades pensiun dan warga memintamu mencalonkan diri (Pilkades). Kampanye beberapa hari,
lalu hari pemilihan. Menang -> kamu Kepala Desa: kelola Dana Desa (cair tiap 7 hari), bangun program, dengar
masalah warga. Desa makmur dan warga puas -> maju Pilwalkot Tanjung Rejo. Tiga ending:
  "kades"    Kades Rejoso          : mengabdi sampai akhir masa jabatan.
  "walikota" Dari Rejoso ke Balai Kota : menang Pilwalkot.
  "korupsi"  Kursi Panas            : dua kali menerima uang haram -> ditangkap.
Semua data di st["kades"] (ikut tersimpan di profil)."""
import random

from engine import rupiah

BIAYA_DAFTAR = 2000000
DANA_DESA = 60000000          # cair tiap 7 hari ke kas desa
SILTAP = 3000000              # gaji kades tiap 7 hari, masuk uang pemain
SIKLUS = 7
MIN_KAMPANYE = 3
WALI_MIN_HARI = 10            # lama menjabat sebelum boleh maju walikota / mengakhiri masa jabatan
KOTA = "Tanjung Rejo"

PROGRAM = [
    # id, nama, biaya, sejahtera, puas, catatan
    ("jalan", "Cor jalan desa", 40000000, 8, 7, "Hasil panen cepat sampai ke pasar."),
    ("irigasi", "Perbaiki irigasi sawah", 35000000, 10, 4, "Sawah bisa tanam dua kali setahun."),
    ("posyandu", "Posyandu & ambulans desa", 25000000, 6, 9, "Ibu hamil dan balita terpantau."),
    ("bumdes", "Modal BUMDes (gudang cabai)", 30000000, 8, 4, "Kas desa +Rp 10 juta tiap Dana Desa cair."),
    ("internet", "Wi-Fi balai desa", 20000000, 5, 7, "Anak-anak belajar & jualan online."),
    ("paud", "Gedung PAUD", 30000000, 7, 8, "Anak kecil sekolah dekat rumah."),
]
BLT = ("blt", "Bantuan Langsung Tunai", 20000000, 2, 10, "Bisa diulang. Warga senang, tapi cuma sebentar.")


def data(st):
    d = st.get("kades")
    if not isinstance(d, dict):
        d = st["kades"] = {}
    for k, v in (("fase", ""), ("suara", 0), ("aksi", []), ("aksi_hari", -1), ("kalah_hari", -99), ("tolak_hari", -1),
                 ("kas", 0), ("sejahtera", 30), ("puas", 55), ("program", []), ("mulai", 0), ("cair", 0),
                 ("korupsi", 0), ("masalah", []), ("masalah_hari", -1), ("w_suara", 0), ("w_aksi", []),
                 ("w_aksi_hari", -1), ("w_kalah", False)):
        d.setdefault(k, v)
    return d


def fase(st):
    return data(st)["fase"] if isinstance(st.get("kades"), dict) else ""


def jabatan_nama(st):
    """Label untuk chip pekerjaan / ringkasan."""
    f = fase(st)
    if f in ("jabat", "wali"):
        return "Kepala Desa Rejoso"
    return ""


def bisa_calon(st):
    f = st["flags"]
    return bool(f.get("bab2") and st.get("debt", 0) <= 0 and st.get("rep", 0) >= 12 and st.get("mq", 0) >= 11)


def _klem(v):
    return max(0, min(100, int(v)))


def hari_jabat(st):
    return st["day"] - data(st)["mulai"]


# ================================================================== pintu masuk dari Balai Desa
def at_balai(scene):
    """Dipanggil dari Balai Desa. True kalau balai ditangani di sini."""
    st = scene.st
    d = data(st)
    if d["fase"] == "pejabat":
        import politik
        return politik.at_balai_desa(scene)
    if d["fase"] == "calon":
        menu_kampanye(scene)
        return True
    if d["fase"] == "jabat":
        tick(st)
        if d["korupsi"] >= 2:
            ditangkap(scene)
            return True
        menu_kantor(scene)
        return True
    if d["fase"] == "wali":
        tick(st)
        if d["korupsi"] >= 2:
            ditangkap(scene)
            return True
        menu_wali(scene)
        return True
    if bisa_daftar(st):
        import rumah_ibu
        if rumah_ibu.bisa_ending(st):            # tawaran BUMDes Pak Kades yang muncul; Pilkades jadi pilihan di sana
            return False
        tawaran(scene)
        return True
    return False


def bisa_daftar(st):
    d = data(st)
    return d["fase"] == "" and bisa_calon(st) and d["tolak_hari"] != st["day"] and st["day"] - d["kalah_hari"] >= 10


def tawaran(scene):
    st = scene.st
    d = data(st)
    import saga
    ulang = d["kalah_hari"] > 0

    def pick(v):
        if v == "daftar":
            if st["money"] < BIAYA_DAFTAR:
                scene.say([("Pak Kades", f"Pendaftaran calon butuh {rupiah(BIAYA_DAFTAR)} untuk berkas dan saksi. "
                                         "Kumpulkan dulu, Bapak tunggu.")])
                return
            st["money"] -= BIAYA_DAFTAR
            d.update(fase="calon", suara=_klem(25 + min(20, st.get("rep", 0))), aksi=[], aksi_hari=-1)
            scene.say([("Pak Kades", "[senyum]Bismillah. Mulai hari ini kamu resmi calon Kepala Desa Rejoso."),
                       ("Pak Kades", "Lawanmu Pak Harjo, juragan beras. Uangnya banyak, tapi warga belum tentu suka."),
                       ("Pak Kades", f"Kampanye dulu, minimal {MIN_KAMPANYE} kegiatan. Satu kegiatan per hari. "
                                     "Kalau sudah siap, datang ke balai untuk hari pemilihan."),
                       ("", f"Biaya pendaftaran {rupiah(BIAYA_DAFTAR)}. Misi baru: Pilkades Rejoso.")])
        else:
            d["tolak_hari"] = st["day"]
            scene.say([("Pak Kades", "[senyum]Nggak apa-apa. Pintu balai selalu terbuka. Pikirkan baik-baik.")])

    opts = [(f"Daftar calon Kepala Desa ({rupiah(BIAYA_DAFTAR)})", "daftar"), ("Nanti dulu", "nanti")]
    lines = ([("Pak Kades", "{N}, Pilkades periode baru dibuka lagi. Warga masih menyebut namamu."),
              ("Pak Kades", "Kalah sekali itu biasa. Bapak dulu juga kalah sebelum jadi kades.")] if ulang else
             [("Pak Kades", "{N}, duduk sini. Bapak mau bicara serius."),
              ("Pak Kades", "Masa jabatan Bapak habis bulan ini. Bapak sudah tua, sudah waktunya istirahat."),
              ("Pak Kades", "Warga, Pak Darmo, ibu-ibu pengajian, semua menyebut satu nama: kamu."),
              ("Pak Kades", "Anak yang merantau, kerja jujur, lunasi utang, dan masih ingat pulang. Itu yang desa ini butuh."),
              ("{N}", "(Kepala desa? Aku?)")])
    scene.say(lines, lambda: saga._menu(scene, "PILKADES REJOSO", opts, pick,
                                        ["Menang Pilkades membuka jalur Kepala Desa, lalu Walikota."]))


# ================================================================== kampanye Pilkades
KAMPANYE = [
    ("sawah", "Blusukan ke sawah, dengar keluhan petani", 8,
     [("Pak Darmo", "Air irigasi macet tiga musim, {N}. Kami tanam sekali setahun saja."),
      ("{N}", "Kalau saya terpilih, irigasi yang pertama saya urus, Pak."),
      ("Pak Darmo", "[senyum]Bapak pegang omonganmu. Keluarga Bapak ada sebelas suara.")]),
    ("pasar", "Ngobrol dengan pedagang di Pasar Desa", 7,
     [("Mbok Darmi", "Jalan ke pasar itu kalau hujan jadi kubangan. Dagangan sering nggak sampai."),
      ("{N}", "Jalan desa harus dicor. Saya catat, Mbok."),
      ("Mbok Darmi", "[ketawa]Yang lain cuma bagi kaos. Kamu malah bawa buku catatan.")]),
    ("pemuda", "Kumpulkan pemuda di pos ronda", 6,
     [("Bayu", "Anak muda di sini bingung, {N}. Mau kerja harus ke kota semua."),
      ("{N}", "Kita bikin BUMDes sama Wi-Fi balai. Jualan dari desa juga bisa."),
      ("Bayu", "[senyum]Oke, aku yang kerahkan anak-anak karang taruna.")]),
    ("debat", "Debat calon melawan Pak Harjo", 0, None),
    ("makelar", "Temui 'tim sukses' yang menawarkan suara", 0, None),
]

DEBAT = [
    ("Moderator: Apa yang pertama dilakukan kalau Dana Desa cair?",
     [("Umumkan rinciannya di papan balai, lalu musyawarah warga.", 6),
      ("Langsung bangun gapura besar biar desa kelihatan maju.", -2),
      ("Bagi rata ke semua warga, biar adil.", 2)]),
    ("Pak Harjo: Anak kemarin sore tahu apa soal desa?",
     [("Saya pernah pergi, makanya saya tahu apa yang kurang di sini.", 6),
      ("Bapak sendiri tahu apa selain jual beras?", -3),
      ("(Diam saja, senyum)", 1)]),
    ("Moderator: Bagaimana membuat pemuda tidak perlu merantau?",
     [("BUMDes, internet desa, dan pelatihan usaha.", 6),
      ("Larang saja mereka merantau.", -4),
      ("Itu urusan pemerintah pusat.", 0)]),
]


def menu_kampanye(scene):
    st = scene.st
    d = data(st)
    import saga
    sisa = [k for k in KAMPANYE if k[0] not in d["aksi"]]
    opts = []
    if d["aksi_hari"] != st["day"]:
        opts += [(k[1], k[0]) for k in sisa]
    if len(d["aksi"]) >= MIN_KAMPANYE:
        opts.append(("HARI PEMILIHAN: mulai pencoblosan", "coblos"))
    opts.append(("Kembali", "kembali"))
    info = [f"Dukungan sementara (survei warga): {d['suara']}%",
            f"Kegiatan kampanye: {len(d['aksi'])} (minimal {MIN_KAMPANYE})"]
    if d["aksi_hari"] == st["day"]:
        info.append("Hari ini sudah kampanye. Lanjut besok.")
    saga._menu(scene, "KAMPANYE PILKADES", opts, lambda v: pilih_kampanye(scene, v), info)


def pilih_kampanye(scene, v):
    st = scene.st
    d = data(st)
    if v == "kembali":
        return
    if v == "coblos":
        pemilihan(scene)
        return
    if st.get("energy", 100) < 15:
        scene.say([("{N}", "(Badanku capek. Istirahat dulu, kampanye besok.)")])
        return
    st["energy"] = max(0, st.get("energy", 100) - 15)
    d["aksi_hari"] = st["day"]
    d["aksi"].append(v)
    if v == "debat":
        debat(scene, DEBAT, "suara", "DEBAT CALON KADES", lambda: menu_kampanye(scene))
        return
    if v == "makelar":
        makelar(scene)
        return
    k = next(k for k in KAMPANYE if k[0] == v)
    d["suara"] = _klem(d["suara"] + k[2])
    scene.say(k[3] + [("", f"Dukungan warga naik +{k[2]}%.")])


def debat(scene, soal, kunci, judul, lanjut, i=0):
    st = scene.st
    d = data(st)
    import saga
    if i >= len(soal):
        scene.say([("", f"Debat selesai. Dukungan sekarang {d[kunci]}%.")], lanjut)
        return
    tanya, jawab = soal[i]
    acak = list(jawab)
    random.Random(st["day"] * 7 + i).shuffle(acak)

    def pick(v):
        nilai = acak[v][1]
        d[kunci] = _klem(d[kunci] + nilai)
        reaksi = ("[senyum]Penonton bertepuk tangan." if nilai >= 5 else
                  "Penonton saling pandang." if nilai >= 0 else "Penonton bersorak mengejek.")
        scene.say([("", reaksi)], lambda: debat(scene, soal, kunci, judul, lanjut, i + 1))
    saga._menu(scene, judul, [(j[0], n) for n, j in enumerate(acak)], pick, [tanya])


def makelar(scene):
    st = scene.st
    d = data(st)
    import saga

    def pick(v):
        if v == "terima":
            d["suara"] = _klem(d["suara"] + 12)
            d["korupsi"] += 1
            st["money"] = max(0, st["money"] - 1000000)
            scene.say([("", "Kamu menyerahkan Rp 1.000.000. Malam itu amplop-amplop beredar atas namamu."),
                       ("{N}", "(Semua calon juga begini... kan?)"),
                       ("", "Dukungan naik +12%. Tapi ada yang mencatat.")])
        else:
            d["suara"] = _klem(d["suara"] + 4)
            st["rep"] = st.get("rep", 0) + 1
            scene.say([("{N}", "Saya nggak beli suara, Mas. Kalau warga nggak mau pilih saya, ya sudah."),
                       ("", "Kabar penolakanmu menyebar di warung. Dukungan +4%, Reputasi +1.")])
    scene.say([("Tim Sukses", "Mas, Mbak, mau aman? Satu juta saja, saya jamin seratus suara. Amplop 'serangan fajar'."),
               ("Tim Sukses", "Pak Harjo sudah bagi dua juta. Masa calon kita kalah modal?")],
              lambda: saga._menu(scene, "SERANGAN FAJAR", [
                  ("Tolak. Saya nggak beli suara.", "tolak"),
                  ("Terima: bayar Rp 1.000.000 (dukungan +12%)", "terima")], pick,
                  ["Politik uang itu tindak pidana."]))


def pemilihan(scene):
    st = scene.st
    d = data(st)
    rng = random.Random(st["day"] * 31 + len(st.get("name", "")))
    kita = _klem(d["suara"] + rng.randint(-3, 3))
    harjo = 100 - kita
    total = 1840
    a = round(total * kita / 100)
    b = total - a
    lines = [("balai", "", "Hari pemilihan. TPS di Balai Desa ramai sejak pagi. Ibu mencoblos paling awal.",
              {"tokoh": ["Ibu", "Pak Kades"]}),
             ("balai", "Pak Kades", f"Hasil penghitungan: Pak Harjo {b} suara."),
             ("balai", "Pak Kades", f"{st.get('name', 'Yudi')}: {a} suara.")]
    from scenes import DialogScene
    g = scene.game
    kembali = type(scene)
    if a > b:
        d.update(fase="jabat", mulai=st["day"], cair=st["day"], kas=DANA_DESA, sejahtera=30, puas=60)
        st["rep"] = st.get("rep", 0) + 3
        lines += [("balai", "Pak Kades", "[ketawa]Selamat, Kepala Desa Rejoso yang baru!"),
                  ("balai", "Ibu", "[senyum]Nak... Bapakmu dulu cuma jadi bahan omongan desa. Sekarang anaknya yang memimpin."),
                  ("balai", "", "Kamu dilantik. Dana Desa pertama cair: Rp 60.000.000 masuk kas desa. "
                                "Kelola lewat Balai Desa. Reputasi +3.")]
    else:
        d.update(fase="", kalah_hari=st["day"], aksi=[], suara=0)
        lines += [("balai", "Pak Kades", "Pak Harjo menang. Selisihnya tipis."),
                  ("balai", "Ibu", "[senyum]Kalah sekali itu bukan akhir, Nak. Ibu bangga kamu berani maju."),
                  ("balai", "", "Pilkades bisa diikuti lagi periode berikutnya (10 hari lagi).")]
    g.change(DialogScene(g, lines, lambda: g.change(kembali(g))))


# ================================================================== kantor desa
def tick(st):
    """Dana Desa cair & gaji kades tiap 7 hari (dihitung saat datang ke balai)."""
    d = data(st)
    pesan = []
    while st["day"] - d["cair"] >= SIKLUS:
        d["cair"] += SIKLUS
        tambah = DANA_DESA + (10000000 if "bumdes" in d["program"] else 0)
        d["kas"] += tambah
        st["money"] += SILTAP
        d["puas"] = _klem(d["puas"] - 3)          # janji lama mulai ditagih
        pesan.append(tambah)
    d["_cair_baru"] = pesan
    return pesan


def bisa_wali(st):
    d = data(st)
    return hari_jabat(st) >= WALI_MIN_HARI and d["sejahtera"] >= 70 and d["puas"] >= 70


def bisa_purna(st):
    d = data(st)
    return hari_jabat(st) >= WALI_MIN_HARI and d["sejahtera"] >= 50


def info_desa(st):
    d = data(st)
    return [f"Kas desa {rupiah(d['kas'])} | Sejahtera {d['sejahtera']} | Kepuasan warga {d['puas']}",
            f"Hari menjabat {hari_jabat(st)} | Dana Desa berikutnya {SIKLUS - (st['day'] - d['cair'])} hari lagi"]


def menu_kantor(scene):
    st = scene.st
    d = data(st)
    import saga
    baru = d.pop("_cair_baru", [])
    opts = [("Bangun program desa", "program"),
            ("Dengar masalah warga" + ("" if d["masalah_hari"] != st["day"] else " (sudah hari ini)"), "masalah"),
            ("Laporan desa", "laporan")]
    if bisa_wali(st):
        opts.append((f"Maju Pilwalkot {KOTA}", "wali"))
    if bisa_purna(st):
        opts.append(("Mengabdi sampai akhir masa jabatan (ENDING Kades)", "purna"))
    opts.append(("Kembali", "kembali"))
    info = info_desa(st)
    if not bisa_wali(st):
        info.append(f"Syarat maju walikota: menjabat {WALI_MIN_HARI} hari, sejahtera & kepuasan 70.")

    def buka():
        saga._menu(scene, "KANTOR KEPALA DESA REJOSO", opts, lambda v: pilih_kantor(scene, v), info)
    if baru:
        scene.say([("Sekdes", f"Pak/Bu Kades, Dana Desa cair: {rupiah(sum(baru))} masuk kas desa. "
                              f"Gaji kades {rupiah(SILTAP * len(baru))} sudah ditransfer.")], buka)
    else:
        buka()


def pilih_kantor(scene, v):
    st = scene.st
    if v == "program":
        menu_program(scene)
    elif v == "masalah":
        masalah(scene)
    elif v == "laporan":
        laporan(scene)
    elif v == "wali":
        mulai_wali(scene)
    elif v == "purna":
        import saga

        def akhir(x):
            if x == "ya":
                saga.ending(scene, "kades")
            else:
                menu_kantor(scene)
        saga._menu(scene, "AKHIRI CERITA?", [("Ya, mengabdi untuk Rejoso sampai akhir (TAMAT)", "ya"),
                                             ("Belum", "belum")], akhir, ["Memilih ini akan menamatkan cerita."])


def menu_program(scene):
    st = scene.st
    d = data(st)
    import saga
    opts = []
    for p in PROGRAM + [BLT]:
        pid, nama, biaya = p[0], p[1], p[2]
        if pid in d["program"] and pid != "blt":
            opts.append((f"{nama} (sudah dibangun)", pid, False))
        else:
            opts.append((f"{nama} - {rupiah(biaya)}", pid, d["kas"] >= biaya))
    opts.append(("Kembali", "kembali"))

    def pick(v):
        if v == "kembali":
            menu_kantor(scene)
            return
        p = next(p for p in PROGRAM + [BLT] if p[0] == v)
        if d["kas"] < p[2]:
            scene.say([("Sekdes", "Kas desa belum cukup, Pak/Bu. Tunggu Dana Desa berikutnya.")])
            return
        d["kas"] -= p[2]
        if v != "blt":
            d["program"].append(v)
        d["sejahtera"] = _klem(d["sejahtera"] + p[3])
        d["puas"] = _klem(d["puas"] + p[4])
        scene.sfx.play("coin") if hasattr(scene, "sfx") else None
        scene.say([("", f"{p[1]} selesai dikerjakan warga secara gotong royong. {p[5]}"),
                   ("", f"Sejahtera +{p[3]}, kepuasan warga +{p[4]}. Kas desa sisa {rupiah(d['kas'])}.")],
                  lambda: menu_program(scene))
    saga._menu(scene, "PROGRAM DESA", opts, pick, info_desa(st)[:1])


def laporan(scene):
    st = scene.st
    d = data(st)
    sudah = [p[1] for p in PROGRAM if p[0] in d["program"]]
    scene.say([("Sekdes", f"Kas desa {rupiah(d['kas'])}. Tingkat kesejahteraan {d['sejahtera']}, kepuasan warga {d['puas']}."),
               ("Sekdes", "Program yang sudah jalan: " + (", ".join(sudah) if sudah else "belum ada.")),
               ("Sekdes", f"Bapak/Ibu sudah menjabat {hari_jabat(st)} hari.")], lambda: menu_kantor(scene))


# ------------------------------------------------------------------ masalah warga
# id, pembuka, [(teks pilihan, sejahtera, puas, kas, korupsi, uang pemain, tanggapan)]
MASALAH = [
    ("banjir", [("Pak Darmo", "Pak/Bu Kades! Tanggul sungai jebol, sawah RT 3 kebanjiran!")],
     [("Kerahkan warga & pakai kas desa (Rp 15 juta)", 4, 8, -15000000, 0, 0, "Tanggul selesai dalam dua hari. Panen RT 3 selamat."),
      ("Tunggu bantuan kabupaten", -4, -8, 0, 0, 0, "Bantuan datang seminggu kemudian. Separuh padi busuk.")]),
    ("kontraktor", [("Kontraktor", "Proyek jalan biar saya yang pegang, Pak/Bu. Ada 'terima kasih' Rp 15 juta buat Kades.")],
     [("Tolak. Proyek lewat lelang terbuka.", 2, 5, 0, 0, 0, "Kontraktor pergi sambil menggerutu. Warga yang tahu memujimu."),
      ("Terima amplopnya", -3, 0, 0, 1, 15000000, "Amplop tebal itu masuk saku. Jalan yang dibangun cepat retak.")]),
    ("warisan", [("Warga", "Kades, dua saudara ribut tanah warisan. Sudah mau bawa golok!")],
     [("Mediasi di balai, panggil tokoh agama", 2, 7, 0, 0, 0, "Setelah tiga jam, mereka bersalaman. Ustadz Hasan memujimu."),
      ("Suruh selesaikan sendiri", 0, -6, 0, 0, 0, "Mereka akhirnya lapor polisi. Desa jadi bahan gunjingan.")]),
    ("bansos", [("Sekdes", "Bantuan sembako kabupaten datang 200 paket. Bisa 'disisihkan' 30 paket buat dijual lagi, lho.")],
     [("Bagikan semua sesuai data warga miskin", 3, 6, 0, 0, 0, "Semua paket sampai ke yang berhak. Bu RT mengecek satu per satu."),
      ("Sisihkan 30 paket, jual lagi", -2, -2, 0, 1, 4500000, "Uang hasil jualan masuk saku. Beberapa janda tidak kebagian.")]),
    ("sampah", [("Mbok Darmi", "Sungai depan pasar penuh sampah plastik, Kades. Bau sekali.")],
     [("Bikin bank sampah (kas Rp 5 juta)", 4, 5, -5000000, 0, 0, "Ibu-ibu menukar plastik jadi tabungan. Sungai bersih lagi."),
      ("Pasang larangan buang sampah saja", 0, 1, 0, 0, 0, "Papan larangan dipasang. Sampah berkurang sedikit.")]),
    ("pemuda", [("Bayu", "Anak-anak karang taruna mau bikin turnamen voli antardesa. Butuh dana Rp 8 juta.")],
     [("Dukung dari kas desa", 2, 6, -8000000, 0, 0, "Rejoso juara dua. Pemuda desa jadi rajin ke balai."),
      ("Tolak, kas buat yang penting saja", 0, -3, 0, 0, 0, "Anak-anak kecewa, tapi mengerti.")]),
    ("sekolah", [("Guru SD", "Atap kelas lima bocor, Kades. Anak-anak belajar sambil pakai payung.")],
     [("Perbaiki sekarang (kas Rp 10 juta)", 3, 7, -10000000, 0, 0, "Seminggu kemudian, kelas lima kering dan terang."),
      ("Ajukan ke dinas pendidikan", 0, -2, 0, 0, 0, "Pengajuan masuk antrean tahun depan.")]),
]


def masalah(scene):
    st = scene.st
    d = data(st)
    import saga
    if d["masalah_hari"] == st["day"]:
        scene.say([("Sekdes", "Hari ini tidak ada laporan lagi, Pak/Bu. Besok pasti ada.")], lambda: menu_kantor(scene))
        return
    sisa = [m for m in MASALAH if m[0] not in d["masalah"]] or MASALAH
    m = random.Random(st["day"] * 13 + len(d["masalah"])).choice(sisa)
    d["masalah_hari"] = st["day"]
    d["masalah"].append(m[0])

    def pick(i):
        _, sj, ps, kas, kor, uang, teks = m[2][i]
        if kas < 0 and d["kas"] < -kas:
            sj, ps, kas = -2, -6, 0
            teks = "Kas desa tidak cukup. Masalahnya dibiarkan berlarut, warga kecewa."
        d["sejahtera"] = _klem(d["sejahtera"] + sj)
        d["puas"] = _klem(d["puas"] + ps)
        d["kas"] += kas
        d["korupsi"] += kor
        st["money"] += uang
        scene.say([("", teks), ("", f"Sejahtera {sj:+d}, kepuasan warga {ps:+d}.")], lambda: menu_kantor(scene))
    scene.say(m[1], lambda: saga._menu(scene, "MASALAH WARGA", [(o[0], i) for i, o in enumerate(m[2])], pick,
                                       info_desa(st)[:1]))


# ================================================================== Pilwalkot
KAMPANYE_W = [
    ("kecamatan", "Kampanye keliling kecamatan", 7,
     [("", "Kamu datang ke dua belas desa dengan motor. Orang-orang sudah dengar soal irigasi Rejoso."),
      ("Warga", "Ini kades yang jalannya dicor itu? Desa saya juga mau begitu!")]),
    ("pasar_kota", "Blusukan ke Pasar Besar Tanjung Rejo", 6,
     [("Pedagang", "Retribusi naik terus, Pak/Bu. Lapak becek, atap bocor."),
      ("{N}", "Pasar rakyat harus bersih dan murah. Itu janji saya.")]),
    ("debat_w", "Debat calon walikota (disiarkan TV lokal)", 0, None),
    ("mahar", "Tawaran 'mahar' partai besar", 0, None),
]
DEBAT_W = [
    ("Moderator: Apa bukti kemampuan Anda memimpin kota?",
     [("Rejoso: irigasi, jalan, BUMDes, semua dengan laporan terbuka.", 7),
      ("Saya punya banyak teman pejabat.", -3),
      ("Saya masih muda dan semangat.", 2)]),
    ("Petahana: Desa dan kota itu beda. Kota itu rumit.",
     [("Rumit kalau tidak mau dengar warga. Saya terbiasa mendengar.", 7),
      ("Bapak lima tahun di sini, banjirnya tetap.", 1),
      ("Betul, saya akan banyak belajar dari Bapak.", 0)]),
    ("Moderator: Satu program prioritas pertama?",
     [("Saluran air & pasar rakyat, anggaran dibuka online.", 7),
      ("Bangun tugu kota yang megah.", -4),
      ("Kenaikan gaji pegawai pemkot.", 0)]),
]


def mulai_wali(scene):
    st = scene.st
    d = data(st)
    import saga

    def pick(v):
        if v != "maju":
            menu_kantor(scene)
            return
        d.update(fase="wali", w_suara=_klem(15 + d["sejahtera"] // 4 + d["puas"] // 4), w_aksi=[], w_aksi_hari=-1)
        scene.say([("Pak Kades", "[senyum]Bapak sudah duga. Rejoso terlalu kecil buat mimpimu."),
                   ("Ibu", "Ibu doakan. Tapi ingat, Nak, makin tinggi kursi, makin banyak godaan."),
                   ("", f"Kamu resmi calon Walikota {KOTA} jalur perseorangan. Kampanye lewat Balai Desa.")],
                  lambda: menu_wali(scene))
    scene.say([("Sekdes", f"Pak/Bu Kades, ada rombongan dari {KOTA}. Forum warga mau mengusung Bapak/Ibu jadi walikota."),
               ("Warga", "Desa kami lihat Rejoso berubah. Kami mau kota kami juga begitu.")],
              lambda: saga._menu(scene, "PILWALKOT " + KOTA.upper(), [
                  (f"Maju Pilwalkot {KOTA}", "maju"), ("Belum, Rejoso masih butuh saya", "belum")], pick,
                  [f"Perkiraan dukungan awal: {_klem(15 + d['sejahtera'] // 4 + d['puas'] // 4)}%"]))


def menu_wali(scene):
    st = scene.st
    d = data(st)
    import saga
    opts = []
    if d["w_aksi_hari"] != st["day"]:
        opts += [(k[1], k[0]) for k in KAMPANYE_W if k[0] not in d["w_aksi"]]
    if len(d["w_aksi"]) >= 3:
        opts.append(("HARI PENCOBLOSAN PILWALKOT", "coblos"))
    opts += [("Urus desa dulu (kantor kades)", "kantor"), ("Kembali", "kembali")]
    info = [f"Dukungan survei: {d['w_suara']}%  |  kegiatan {len(d['w_aksi'])} (minimal 3)"]
    if d["w_aksi_hari"] == st["day"]:
        info.append("Hari ini sudah kampanye. Lanjut besok.")
    saga._menu(scene, f"KAMPANYE WALIKOTA {KOTA.upper()}", opts, lambda v: pilih_wali(scene, v), info)


def pilih_wali(scene, v):
    st = scene.st
    d = data(st)
    if v == "kembali":
        return
    if v == "kantor":
        menu_kantor(scene)
        return
    if v == "coblos":
        pilwalkot(scene)
        return
    if st.get("energy", 100) < 20:
        scene.say([("{N}", "(Badanku remuk. Istirahat dulu, kampanye besok.)")])
        return
    st["energy"] = max(0, st.get("energy", 100) - 20)
    d["w_aksi_hari"] = st["day"]
    d["w_aksi"].append(v)
    if v == "debat_w":
        debat(scene, DEBAT_W, "w_suara", "DEBAT CALON WALIKOTA", lambda: menu_wali(scene))
        return
    if v == "mahar":
        import saga

        def pick(x):
            if x == "terima":
                d["w_suara"] = _klem(d["w_suara"] + 10)
                d["korupsi"] += 1
                d["kas"] = max(0, d["kas"] - 30000000)
                scene.say([("", "Kamu 'meminjam' Rp 30 juta kas desa untuk mahar. Partai besar mendukungmu."),
                           ("", "Dukungan +10%. Sekdes menatapmu lama tanpa berkata apa-apa.")])
            else:
                d["w_suara"] = _klem(d["w_suara"] + 4)
                scene.say([("{N}", "Saya maju dari warga, bukan dari mahar."),
                           ("", "Wartawan lokal memberitakan penolakanmu. Dukungan +4%.")])
        scene.say([("Utusan Partai", "Kursi walikota itu mahal. Partai kami bisa dukung, asal ada mahar Rp 30 juta."),
                   ("Utusan Partai", "Kas desa Rejoso kan gemuk? Pinjam dulu, nanti diganti setelah menang.")],
                  lambda: saga._menu(scene, "MAHAR POLITIK", [("Tolak", "tolak"),
                                                             ("Terima: pakai Rp 30 juta kas desa", "terima")], pick))
        return
    k = next(k for k in KAMPANYE_W if k[0] == v)
    d["w_suara"] = _klem(d["w_suara"] + k[2])
    scene.say(k[3] + [("", f"Dukungan naik +{k[2]}%.")])


def pilwalkot(scene):
    st = scene.st
    d = data(st)
    import saga
    if d["korupsi"] >= 2:
        ditangkap(scene)
        return
    rng = random.Random(st["day"] * 17 + 3)
    kita = _klem(d["w_suara"] + rng.randint(-3, 3))
    if kita > 50:
        st["flags"]["walikota_persen"] = kita
        import politik
        politik.lantik(st, "walikota")
        st["rep"] = st.get("rep", 0) + 3
        scene.say([("", f"Hitung cepat: {kita}%. Kamu menang Pilwalkot {KOTA}!"),
                   ("Ibu", "[nangis]Anak Ibu... jadi walikota."),
                   ("Pak Kades", "[ketawa]Desa Rejoso Bapak titipkan ke Bayu. Kamu urus kota sekarang."),
                   ("", f"Kantormu: {politik.kantor_nama('walikota')}. Naik kapal dari Dermaga Rejoso. "
                        "Kamu bisa mengakhiri cerita sebagai walikota di sana, atau terus naik.")])
        return
    d.update(fase="jabat", w_kalah=True)
    scene.say([("", f"Hasil hitung cepat: kamu {kita}%, petahana {100 - kita}%. Kamu kalah."),
               ("Pak Kades", "[senyum]Kursi kades ini tetap milikmu. Rejoso masih butuh kamu."),
               ("", "Kamu kembali memimpin Rejoso. Kamu bisa mengabdi sampai akhir masa jabatan (ENDING Kades).")],
              lambda: menu_kantor(scene))


def ditangkap(scene):
    import saga
    import politik
    jab = politik.gelar(scene.st) or "Kepala Desa Rejoso"
    scene.say([("", "Pagi itu dua mobil hitam berhenti di depan kantormu."),
               ("Penyidik", f"Saudara {jab}, Anda kami periksa terkait penyalahgunaan anggaran dan suap.")],
              lambda: saga.ending(scene, "korupsi"))


# ================================================================== ending
END_TEXT = {
    "kades": [
        ("balai", "", "Enam tahun kemudian. Hari terakhirmu sebagai Kepala Desa Rejoso.", {"tokoh": ["Pak Kades", "{N}"], "suasana": "senang"}),
        ("balai", "Pak Kades", "[senyum]Dulu Bapak serahkan desa yang jalannya lumpur. Kamu kembalikan desa yang jalannya cor."),
        ("pasar", "", "Pasar Desa sekarang ramai sampai sore. Cabai Rejoso dikirim ke tiga kota.", {"tokoh": ["Ibu", "{N}"], "suasana": "senang"}),
        ("pasar", "Mbok Darmi", "[ketawa]Kades yang dulu bawa buku catatan. Semua janjinya dicoret satu-satu, sudah dikerjakan."),
        ("desa", "", "Laporan Dana Desa Rejoso selalu ditempel di papan balai. Rejoso jadi Desa Antikorupsi terbaik se-provinsi.",
         {"tokoh": ["{N}", "Dinda"], "suasana": "senang"}),
        ("desa", "Dinda", "[senyum]Kak, anak-anak SD ditanya cita-cita. Separuh jawab: mau jadi kades kayak Kakak."),
        ("rumah", "Ibu", "[senyum]Nak, Ibu nggak pernah minta kamu jadi orang besar. Tapi Ibu senang kamu jadi orang yang berguna.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
        ("rumah", "", "Kamu menyerahkan kunci balai pada kades baru: Bayu, sahabatmu sejak kecil.",
         {"tokoh": ["Bayu", "{N}"], "suasana": "senang"}),
    ],
    "walikota": [
        ("balai", "", "Hari terakhir masa jabatanmu sebagai Walikota Tanjung Rejo. Staf balai kota berbaris di halaman.",
         {"tokoh": ["{N}", "Ibu"], "suasana": "senang"}),
        ("balai", "Ibu", "[nangis]Nak... Ibu cuma jualan di pasar. Lima tahun ini orang sekota memanggilmu Bapak/Ibu Walikota."),
        ("kantor", "", "Hari pertama di balai kota, kamu menempelkan anggaran kota di dinding lobi. Semua orang boleh membaca.",
         {"tokoh": ["{N}"], "suasana": "senang"}),
        ("kantor", "{N}", "(Di Rejoso aku belajar: warga tidak minta banyak. Mereka cuma mau didengar dan tidak dibohongi.)"),
        ("pasar", "", "Setahun kemudian, Pasar Besar Tanjung Rejo tidak becek lagi. Saluran air kota diperbaiki.",
         {"tokoh": ["{N}", "Pak Kades"], "suasana": "senang"}),
        ("pasar", "Pak Kades", "[ketawa]Bapak dulu cuma kasih surat pengantar merantau. Lihat sekarang!"),
        ("desa", "", "Setiap Jumat sore, kamu pulang ke Rejoso naik motor tanpa pengawal. Makan masakan Ibu, tidur di rumah sendiri.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
        ("rumah", "Dinda", "[senyum]Kak Walikota, piringnya cuci sendiri, ya. Di rumah ini Kakak tetap anak Ibu.",
         {"tokoh": ["Ibu", "{N}", "Dinda"], "suasana": "senang"}),
    ],
    "korupsi": [
        ("balai", "", "Penyidik membawa map tebal. Di dalamnya ada catatan amplop, paket sembako, dan kas desa yang hilang.",
         {"tokoh": ["{N}"], "suasana": "sedih"}),
        ("balai", "Pak Kades", "[sedih]Bapak yang mencalonkan kamu, Nak. Bapak yang salah menilai."),
        ("penjara", "", "Vonis: lima tahun penjara. Warga Rejoso yang dulu mencoblosmu menonton sidang lewat siaran TV lokal."),
        ("penjara", "Ibu", "[nangis]Ibu nggak minta kamu kaya, Nak. Ibu cuma minta kamu jujur."),
        ("desa", "", "Jalan desa yang dibangun kontraktormu retak sebelum setahun. Dana Desa Rejoso dibekukan dua tahun.",
         {"tokoh": ["Ibu", "Dinda"], "suasana": "sedih"}),
        ("desa", "Dinda", "[sedih]Di sekolah, teman-teman Dinda nggak mau duduk sebangku lagi."),
        ("penjara", "{N}", "(Dulu aku merantau supaya keluarga tidak jadi bahan omongan. Sekarang aku sendiri yang jadi omongannya.)"),
    ],
}

ENDINGS = [
    ("kades", "Kades Rejoso", "Menang Pilkades, membangun desa dengan jujur, dan mengabdi sampai akhir masa jabatan."),
    ("walikota", "Dari Rejoso ke Balai Kota", "Kepala desa teladan yang terpilih menjadi Walikota Tanjung Rejo."),
    ("korupsi", "Kursi Panas", "Menjadi kepala desa, lalu tergoda uang haram dan berakhir di penjara."),
]
CLUE = {
    "kades": "Clue: jaga reputasi, lunasi utang, lalu temui Pak Kades di Balai Desa saat Pilkades dibuka.",
    "walikota": "Clue: jadi kades yang jujur, buat desa sejahtera & warga puas, lalu maju Pilwalkot.",
    "korupsi": "Clue: saat berkuasa, terima tawaran uang haram lebih dari sekali.",
}
BODY = {
    "kades": "{N} terpilih menjadi Kepala Desa Rejoso dan membangun desanya dengan jujur sampai akhir masa jabatan.",
    "walikota": "Dari anak perantau menjadi kades teladan, {N} terpilih sebagai Walikota Tanjung Rejo. ENDING PUNCAK.",
    "korupsi": "{N} memegang kekuasaan, menerima uang haram, dan berakhir di penjara. Ending buruk.",
}
