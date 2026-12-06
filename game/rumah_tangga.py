"""Masa awal pernikahan yang bertahap (dulu: 3 hari setelah nikah langsung hamil, hari ke-6 Lebaran).
Urutan sekarang, dihitung dari hari akad:
  +2 bulan madu sederhana, +5 ribut kecil soal uang (pilihan), +8 berkunjung ke Bu Wati (mertua),
  +10 Lebaran, +15 kabar hamil, +19 masa ngidam.
Satu kejadian per pagi. Teks memakai "Laras" (tokoh cewek otomatis jadi pasangannya lewat gender.tx)."""
import gender

BEATS = [(2, "bulan_madu"), (5, "ribut_uang"), (8, "mertua"), (10, "lebaran"), (15, "hamil"), (19, "ngidam")]


def new_day(st, ev):
    f = st["flags"]
    if not f.get("married"):
        return
    lama = st["day"] - f.get("married_day", st["day"])
    for d, key in BEATS:
        if lama >= d and not f.get("beat_" + key):
            f["beat_" + key] = True
            ev.append(key)
            return                                       # satu kejadian rumah tangga per pagi


def event(scene, ev):
    """Kejadian rumah tangga baru (hamil & lebaran tetap di saga.run_event)."""
    from saga import _menu, rel
    st = scene.st
    cewe = gender.is_p(st)
    r_ = rel(st)
    if ev == "bulan_madu":
        st["energy"] = min(100, st["energy"] + 10)
        scene.say([("", "Tidak ada hotel, tidak ada pesawat. Bulan madu kalian: naik motor ke pantai dekat kota, bawa bekal nasi bungkus."),
                   ("Laras", "[ketawa]Ini bulan madu termurah sedunia. Tapi pantainya punya kita berdua."),
                   ("{N}", "[senyum]Nanti kalau sudah ada rezeki, kita ke Nusa Indah. Janji."),
                   ("Laras", "[senyum]Nggak usah janji yang jauh-jauh. Pegang tanganku sampai matahari tenggelam aja dulu."),
                   ("", "Energi +10. Hari itu terasa sangat panjang, dengan cara yang baik.")])
    elif ev == "ribut_uang":
        def pick(v):
            if v == "catat":
                r_["laras"] = min(100, r_.get("laras", 0) + 5)
                st["flags"]["catat_uang"] = True
                scene.say([("", "Malam itu kalian duduk di lantai dengan buku tulis Dinda yang tidak terpakai."),
                           ("Laras", "[senyum]Kiriman ke Ibu tetap jalan. Tapi kita juga sisihkan buat tabungan rumah. Adil, kan?"),
                           ("{N}", "Adil. Maaf ya, tadi aku ketus."),
                           ("", "Kalian berbaikan. Tabungan rumah jadi lebih teratur. Hati Laras +5.")])
            else:
                r_["laras"] = max(0, r_.get("laras", 0) - 8)
                scene.say([("", "Kamu diam dan keluar rumah. Laras menunggu sampai larut, lalu tidur sambil memunggungimu."),
                           ("", "Paginya sarapan sudah tersedia, tapi tidak ada yang bicara. Hati Laras -8.")])
        scene.say([("", "Pertengkaran pertama kalian datang dari hal sepele: struk transfer di saku celana."),
                   ("Laras", "[sedih]Kamu kirim uang ke Ibu lagi? Aku nggak marah soal kirimnya. Aku marah karena nggak dikasih tahu."),
                   ("Laras", "[sedih]Kita ini sekarang satu rumah. Masa aku tahunya dari struk?")],
                  lambda: _menu(scene, "PERTENGKARAN PERTAMA", [("Duduk bareng, bikin catatan keuangan berdua", "catat"),
                                                                ("Diam saja, keluar rumah", "diam")], pick,
                                ["Rumah tangga diuji dari hal-hal kecil."]))
    elif ev == "mertua":
        r_["laras"] = min(100, r_.get("laras", 0) + 4)
        scene.say([("", "Hari Minggu kalian berkunjung ke rumah Bu Wati. Rumahnya kecil, penuh foto masa kecil Laras."),
                   ("Bu Wati", "[senyum]Masuk, Nak. Ibu masak sayur asem. Kata Laras itu kesukaanmu."),
                   ("Bu Wati", "[sedih]Ayah Laras meninggal waktu dia SMP. Sejak itu dia yang paling kuat di rumah ini."),
                   ("Bu Wati", "[senyum]Sekarang Ibu tenang. Dia sudah punya tempat bersandar."),
                   ("{N}", "(Ternyata kami sama. Sama-sama tumbuh terlalu cepat.)"),
                   ("", "Kalian pulang membawa rantang penuh lauk. Hati Laras +4.")])
    elif ev == "ngidam":
        st["energy"] = max(0, st["energy"] - 10)
        if cewe:
            scene.say([("", "Jam dua pagi. Kamu terbangun dengan satu keinginan yang tidak bisa ditawar: rujak cingur."),
                       ("Laras", "[kaget]Jam segini? Rujak cingur? Di mana belinya, Sayang?"),
                       ("{N}", "[sedih]Pokoknya mau. Kalau nggak, nanti anaknya ileran."),
                       ("", "Laras berkeliling kota naik motor sampai subuh. Pulang membawa rujak cingur... dari warung yang baru buka."),
                       ("", "Kamu makan dua suap, lalu tertidur. Laras tertawa sampai menangis. Energi -10.")])
        else:
            scene.say([("", "Jam dua pagi. Laras membangunkanmu dengan wajah serius."),
                       ("Laras", "[sedih]Sayang... aku pengen mangga muda. Yang asem banget. Sekarang."),
                       ("{N}", "[kaget]Jam segini? Mangga muda?"),
                       ("", "Kamu berkeliling kota naik motor sampai subuh. Akhirnya dapat dari pohon tetangga, setelah izin sambil malu-malu."),
                       ("", "Laras makan dua potong, lalu tertidur pulas. Kamu begadang sampai pagi. Energi -10.")])
