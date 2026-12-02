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


def talk(st):
    """Obrolan berikutnya dengan Ibu sesuai tahap cerita (+10 energi, sekali sehari)."""
    f = st["flags"]
    import phone
    phone.bump(st, "ibu", 4, "ngobrol")
    mq = st.get("mq", 0)
    if st.get("job"):
        pool, key = IBU_KERJA, "ibu_k"
    elif mq >= 3:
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
