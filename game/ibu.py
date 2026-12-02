"""Obrolan dengan Ibu: urut per tahap cerita, tiap obrolan sekali lalu diulang acak."""
import random

IBU_DESA = [
    [("Ibu", "Dulu waktu kamu kecil, kamu suka ikut Ibu ke pasar subuh-subuh. Tidur di atas karung bawang."),
     ("Ibu", "Bangun-bangun minta kue cucur. Sekarang sudah mau merantau. Cepat sekali waktu."),
     ("{N}", "Aku masih suka kue cucur, Bu."),
     ("Ibu", "Nanti Ibu bikinkan sebelum kamu berangkat. Yang banyak.")],
    [("{N}", "Bu, dulu Bapak itu orangnya gimana?"),
     ("Ibu", "[senyum](tersenyum kecil) Bapakmu dulu tukang perahu paling rajin di Rejoso. Suaranya bagus kalau mengaji."),
     ("Ibu", "[senyum]Ibu kenal dia di pasar ikan. Dia selalu kasih Ibu ikan yang paling segar, nggak mau dibayar."),
     ("Ibu", "Terus perahunya karam. Utang menumpuk. Teman-temannya ngajak main kartu... sejak itu dia berubah."),
     ("{N}", "Ibu masih sayang Bapak?"),
     ("Ibu", "[sedih]...Ibu sayang Bapakmu yang dulu. Ibu masih nunggu dia pulang. Yang dulu itu.")],
    [("Ibu", "Nak, sini. Ibu ajari bikin sambal teri. Di rantau nggak ada yang masakin."),
     ("Ibu", "Terinya digoreng dulu sampai kering. Cabainya jangan diblender, diulek. Rasanya beda."),
     ("{N}", "Kenapa beda, Bu?"),
     ("Ibu", "Karena diulek pakai sabar. Semua yang dikerjakan pakai sabar itu rasanya lebih enak. Termasuk hidup.")],
    [("Ibu", "Kamu takut merantau?"),
     ("{N}", "...Sedikit, Bu. Takut gagal. Takut nggak bisa kirim uang."),
     ("Ibu", "[sedih]Ibu juga takut. Takut kamu sakit nggak ada yang ngurus. Takut kamu kesepian."),
     ("Ibu", "Tapi takut itu tandanya kita sayang. Bawa takutnya, tapi jangan biarkan dia yang nyetir."),
     ("{N}", "(Ibu tidak pernah sekolah tinggi. Tapi kata-katanya selalu kena.)")],
    [("Ibu", "Uang yang kamu kumpulkan jangan dikasih ke Bapakmu, ya. Seribu pun jangan."),
     ("{N}", "Kalau Bapak maksa?"),
     ("Ibu", "Bilang Ibu yang pegang. Biar Ibu yang dimarahi. Ibu sudah kebal."),
     ("{N}", "Bu... Ibu nggak boleh terus begitu."),
     ("Ibu", "[senyum](mengusap kepalamu) Nanti, kalau kamu sudah berhasil, baru Ibu berhenti. Sekarang biar Ibu dulu.")],
]
IBU_RANTAU = [
    [("Ibu", "Kamu kurusan, Nak. Di sana makan apa? Jangan bohong sama Ibu."),
     ("{N}", "Nasi, Bu... sama gorengan. Kadang mi."),
     ("Ibu", "[senyum]Ya Allah. Ini, bawa rendang sama abon. Ibu sudah siapkan dari kemarin."),
     ("{N}", "Kok Ibu tahu aku pulang?"),
     ("Ibu", "[sedih]Ibu selalu siapkan. Tiap hari. Siapa tahu kamu pulang.")],
    [("Ibu", "Gimana kota? Ramai ya? Orangnya baik-baik?"),
     ("{N}", "Ada yang baik, ada yang nyopet. Hehe. Tapi aku punya teman, Dimas. Dia banyak bantu."),
     ("Ibu", "Syukurlah. Orang baik itu rezeki juga, Nak. Kadang lebih berharga dari uang."),
     ("Ibu", "Bawakan oleh-oleh keripik buat Dimas, ya. Bilang dari Ibu.")],
    [("Ibu", "Dinda tiap malam lihat peta di buku IPS. Nunjuk-nunjuk Pulau Jawa: Kakak di sini, Bu."),
     ("Ibu", "Kalau hujan deras, dia tanya: di Jawa hujan juga nggak? Kakak bawa payung nggak?"),
     ("{N}", "(Aku tidak pernah bawa payung. Tapi mulai besok aku akan beli.)")],
    [("Ibu", "Jangan malu kerja apa saja, ya. Angkat karung, cuci piring, semuanya halal."),
     ("Ibu", "Ibu jualan sayur tiga puluh tahun. Pernah diusir petugas, pernah dagangan busuk semua."),
     ("Ibu", "[senyum]Tapi nggak sekalipun Ibu malu. Yang bikin malu itu cuma mencuri dan menyerah.")],
]
IBU_KERJA = [
    [("Ibu", "Gimana kantornya? Atasanmu galak?"),
     ("{N}", "Lumayan, Bu. Kerjaannya banyak, tapi gajinya tetap tiap minggu."),
     ("Ibu", "Alhamdulillah. Ibu cerita ke semua orang di pasar: anak Ibu kerja kantoran! Pakai kemeja!"),
     ("Ibu", "[ketawa]Bu Sum sampai bosan dengarnya. Hehe.")],
    [("Ibu", "[sedih]Nak... utang Bapakmu itu bukan utangmu. Kamu nggak wajib."),
     ("{N}", "Tapi penagihnya datang ke Ibu, ke sekolah Dinda. Kalau bukan aku, siapa?"),
     ("Ibu", "(lama diam) Maafkan Ibu, Nak. Ibu yang dulu memilih dia. Kamu yang menanggung."),
     ("{N}", "Bu, jangan bilang begitu. Kalau Ibu nggak nikah sama Bapak, aku nggak ada. Dinda nggak ada."),
     ("Ibu", "[ketawa](menangis sambil tertawa) Kamu ini... pintar sekali bikin Ibu nangis.")],
    [("Ibu", "[sedih]Ibu tahu kamu capek. Matamu itu matanya orang kurang tidur."),
     ("Ibu", "Jangan semuanya kamu pikul sendiri. Ibu masih kuat jualan. Dinda sudah bisa jualan cireng."),
     ("{N}", "Aku anak paling tua, Bu."),
     ("Ibu", "Anak paling tua juga anak, Nak. Juga boleh capek. Juga boleh nangis di pangkuan Ibunya."),
     ("", "Kamu merebahkan kepala di pangkuan Ibu, seperti waktu kecil. Ibu mengusap rambutmu sambil bersenandung.")],
    [("Ibu", "Pacarmu gimana? Kapan dikenalkan ke Ibu?"),
     ("{N}", "...Rumit, Bu."),
     ("Ibu", "Cinta itu bukan soal pesta, Nak. Cari yang mau ikut susah. Yang senang-senang semua orang mau."),
     ("Ibu", "Bapakmu dulu juga ikut susah sama Ibu. Sayangnya dia berhenti di tengah jalan.")],
    [("Ibu", "[senyum]Kemarin Ibu mimpi. Kamu pulang bawa rumah. Dicat kuning, ada pohon mangga di depan."),
     ("{N}", "Kenapa kuning, Bu?"),
     ("Ibu", "[senyum]Biar kelihatan dari jauh. Biar kalau kamu pulang dari rantau, langsung tahu: itu rumah kita."),
     ("{N}", "(Aku akan bangun rumah itu. Cat kuning. Pohon mangga. Janji.)")],
    [("Ibu", "Nak, kamu ingat nggak waktu kelas dua SD kamu hilang di pasar malam?"),
     ("Ibu", "[ketawa]Ibu cari sampai jam sebelas. Ternyata kamu tidur di gerobak tukang bakso, pegang uang seribu buat beli balon."),
     ("{N}", "Hehe, aku nggak ingat, Bu."),
     ("Ibu", "[senyum]Ibu ingat semuanya. Itu tugas Ibu: mengingat, biar kamu bebas lupa dan terus jalan.")],
]


# Obrolan Bab 2 (sudah kerja / pernah kerja): tiap topik punya syarat keadaan cerita
IBU_LUNAS = [
    [("Ibu", "[senyum]Nak, sejak utangnya lunas, penagih nggak pernah datang ke pasar lagi."),
     ("Ibu", "[senyum]Ibu sekarang bisa jualan sambil ngobrol, nggak deg-degan tiap ada motor berhenti."),
     ("{N}", "Alhamdulillah, Bu. Itu yang aku mau dari dulu."),
     ("Ibu", "(memegang tanganmu) Terima kasih, Nak. Ibu nggak akan pernah lupa.")],
    [("Ibu", "Uang gajimu sekarang ditabung, ya. Jangan habis buat orang lain terus."),
     ("{N}", "Iya, Bu. Sekarang aku mulai nabung buat masa depan."),
     ("Ibu", "[senyum]Nah, gitu. Utang sudah lewat. Sekarang giliran kamu yang hidup.")],
    [("Ibu", "[ketawa]Tadi Bu Sum nanya, 'Utang suamimu sudah beres, Yu?' Ibu jawab: sudah, dibayar anak Ibu!"),
     ("Ibu", "[ketawa]Dia diam aja. Biasanya dia yang paling rajin nyebar gosip."),
     ("{N}", "Hehe, Ibu ini.")],
]
IBU_UTANG = [
    [("Ibu", "[sedih]Nak... utang Bapakmu itu bukan utangmu. Kamu nggak wajib."),
     ("{N}", "Tapi penagihnya datang ke Ibu, ke sekolah Dinda. Kalau bukan aku, siapa?"),
     ("Ibu", "(lama diam) Maafkan Ibu, Nak. Ibu yang dulu memilih dia. Kamu yang menanggung."),
     ("{N}", "Bu, jangan bilang begitu. Kalau Ibu nggak nikah sama Bapak, aku nggak ada. Dinda nggak ada."),
     ("Ibu", "[ketawa](menangis sambil tertawa) Kamu ini... pintar sekali bikin Ibu nangis.")],
    [("Ibu", "[sedih]Penagih kemarin datang lagi, Nak. Ibu bilang anak Ibu lagi nyicil."),
     ("Ibu", "Mereka pergi. Tapi tetangga pada ngelihatin."),
     ("{N}", "Sabar, Bu. Sedikit lagi lunas. Aku janji."),
     ("Ibu", "Ibu percaya. Yang penting kamu jangan sampai ikut pinjam ke aplikasi itu, ya.")],
]
IBU_RANI = [
    [("Ibu", "Pacarmu gimana? Kapan dikenalkan ke Ibu?"),
     ("{N}", "...Rumit, Bu."),
     ("Ibu", "Cinta itu bukan soal pesta, Nak. Cari yang mau ikut susah. Yang senang-senang semua orang mau."),
     ("Ibu", "Bapakmu dulu juga ikut susah sama Ibu. Sayangnya dia berhenti di tengah jalan.")],
]
IBU_PUTUS = [
    [("Ibu", "[sedih]Dinda cerita, kamu sama Rani sudah selesai?"),
     ("{N}", "Iya, Bu. Dia nggak sanggup sama keadaan kita."),
     ("Ibu", "Nggak apa-apa, Nak. Jodoh itu yang mau jalan bareng waktu jalannya becek."),
     ("Ibu", "[senyum]Kamu nggak kurang apa-apa. Waktunya saja yang belum.")],
]
IBU_LARAS = [
    [("Ibu", "[senyum]Siapa itu Laras? Dinda bilang kamu sering cerita soal kedai kue."),
     ("{N}", "Teman, Bu. ...Teman yang baik."),
     ("Ibu", "[ketawa]Teman kok mukamu merah. Ajak ke sini kapan-kapan. Ibu mau kenal."),
     ("Ibu", "Kalau dia mau dengerin ceritamu soal Bapak tanpa lari, dia orang baik.")],
    [("Ibu", "Laras itu jualan kue sendiri? Dari nol?"),
     ("{N}", "Iya, Bu. Pernah bangkrut, mulai lagi dari sepeda dan termos."),
     ("Ibu", "[senyum]Perempuan kuat. Ibu suka. Jaga dia baik-baik, ya.")],
]
IBU_NIKAH = [
    [("Ibu", "[senyum]Laras kemarin telepon Ibu, nanya resep sambal teri. Menantu Ibu rajin!"),
     ("{N}", "Dia pengen bisa masak kayak Ibu."),
     ("Ibu", "[ketawa]Bilang ke dia: kuncinya diulek pakai sabar. Kayak ngadepin kamu.")],
    [("Ibu", "Kapan Ibu dapat cucu? Hehe, bercanda. Kalian bahagia dulu saja."),
     ("{N}", "Bu..."),
     ("Ibu", "[senyum]Rumah tangga itu kerja sama, Nak. Jangan pernah pulang dengan marah.")],
]


def _bab2_topics(st):
    """Topik obrolan Ibu yang cocok dengan keadaan cerita saat ini (id, baris)."""
    f = st["flags"]
    mq = st.get("mq", 0)
    out = []
    if st.get("job"):
        out.append(("kantor", IBU_KERJA[0]))
    out += [("capek", IBU_KERJA[2]), ("pasar_malam", IBU_KERJA[5])]
    if not f.get("rumah_jadi"):
        out.append(("rumah_kuning", IBU_KERJA[4]))
    if st.get("debt", 0) > 0:
        out += [("utang%d" % i, c) for i, c in enumerate(IBU_UTANG)]
    elif mq >= 10:
        out += [("lunas%d" % i, c) for i, c in enumerate(IBU_LUNAS)]
    if mq in (9, 10) and not f.get("rani_putus"):
        out += [("rani%d" % i, c) for i, c in enumerate(IBU_RANI)]
    if f.get("rani_putus") and mq in (11, 12):
        out += [("putus%d" % i, c) for i, c in enumerate(IBU_PUTUS)]
    if mq >= 12 and not f.get("married") and f.get("laras_met"):
        out += [("laras%d" % i, c) for i, c in enumerate(IBU_LARAS)]
    if f.get("married"):
        out += [("nikah%d" % i, c) for i, c in enumerate(IBU_NIKAH)]
    return out


def talk(st):
    """Obrolan berikutnya dengan Ibu sesuai tahap cerita (+10 energi, sekali sehari)."""
    f = st["flags"]
    import phone
    phone.bump(st, "ibu", 4, "ngobrol")
    mq = st.get("mq", 0)
    if st.get("job") or f.get("bab2"):
        topics = _bab2_topics(st)
        seen = f.setdefault("ibu_seen", [])
        fresh = [t for t in topics if t[0] not in seen]
        # topik keadaan terbaru didahulukan (lunas, putus, Laras, nikah) baru obrolan umum
        order = ("lunas", "putus", "laras", "nikah", "utang", "rani", "kantor", "capek", "rumah", "pasar")
        fresh.sort(key=lambda t: next((i for i, p in enumerate(order) if t[0].startswith(p)), 99))
        if fresh:
            tid, conv = fresh[0]
            seen.append(tid)
        else:
            tid, conv = random.choice(topics)
        lines = list(conv)
    else:
        if mq >= 4:                       # obrolan rantau menyebut Dimas: setelah bertemu Dimas
            pool, key = IBU_RANTAU, "ibu_r"
        else:
            pool, key = IBU_DESA, "ibu_d"
        n = f.get(key, 0)
        if n < len(pool):
            f[key] = n + 1
            lines = list(pool[n])
        else:
            lines = list(random.choice(pool))
    day = str(st["day"])
    if f.get("ibu_talk_day") != day:
        f["ibu_talk_day"] = day
        st["energy"] = min(100, st["energy"] + 10)
        lines.append(("", "Hatimu terasa lebih ringan. Energi +10."))
    return lines
