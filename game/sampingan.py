"""Misi sampingan lewat warung & pengunjungnya (muncul sebagai pilihan tambahan di menu warung kota).
- Anak Pak Tarno: Rejoso -> cari Agus di Surabaya -> kabari Pak Tarno.
- Skripsi Teh Rina: Bandung -> isi kuesioner dengan ngobrol di 3 kota lain -> serahkan (skill +1).
- Buku untuk SD Rejoso: sumbang buku lewat Mas Didik -> 3 hari kemudian surat dari murid-murid."""
from engine import rupiah
from sprites import make_look
import world

world.LOOKS.setdefault("Agus", make_look(skin=(168, 116, 78), shirt=(90, 90, 100), pants=(50, 46, 40), hat="topi",
                                         hatc=(60, 60, 60)))
BUKU = 200000
TANGGAP_RINA = 3


def opsi_warung(st, kota):
    """Pilihan misi sampingan yang muncul di menu warung kota ini: [(label, id)]."""
    f = st["flags"]
    out = []
    if kota == "desa":
        if f.get("ngobrol_desa", 0) >= 1 and not f.get("sq_tarno"):
            out.append(("Pak Tarno kelihatan murung...", "sq_tarno_mulai"))
        if f.get("sq_tarno") == 2:
            out.append(("Kabari Pak Tarno soal Agus", "sq_tarno_kabar"))
        if f.get("ngobrol_desa", 0) >= 3 and not f.get("sq_buku"):
            out.append(("Mas Didik cari donatur buku", "sq_buku"))
    if kota == "surabaya" and f.get("sq_tarno") == 1:
        out.append(("Cari Agus, anak Pak Tarno, di pelabuhan", "sq_tarno_cari"))
    if kota == "bandung":
        if f.get("ngobrol_bandung", 0) >= 2 and not f.get("sq_rina"):
            out.append(("Teh Rina butuh responden skripsi", "sq_rina_mulai"))
        if f.get("sq_rina") == 1 and len(f.get("sq_rina_kota", [])) >= TANGGAP_RINA:
            out.append(("Serahkan kuesioner ke Teh Rina", "sq_rina_selesai"))
    return out


def catat_ngobrol(st, kota):
    """Dipanggil tiap ngobrol di warung: kuesioner Teh Rina terisi di kota lain."""
    f = st["flags"]
    if f.get("sq_rina") == 1 and kota != "bandung":
        ls = f.setdefault("sq_rina_kota", [])
        if kota not in ls:
            ls.append(kota)
            return f"Kuesioner Teh Rina terisi: {len(ls)}/{TANGGAP_RINA}."
    return None


def pilih(scene, v):
    from saga import _menu
    st = scene.st
    f = st["flags"]
    if v == "sq_tarno_mulai":
        def pick(x):
            if x == "ya":
                f["sq_tarno"] = 1
                scene.say([("Pak Tarno", "[senyum]Matur nuwun, Le. Namanya Agus. Badannya kurus, ada tahi lalat di pipi kiri."),
                           ("", "Misi sampingan baru: Anak Pak Tarno. Cari Agus di warung Surabaya.")])
        scene.say([("Pak Tarno", "[sedih]Le... kamu kan sering ke kota. Anakku, Agus, kerja di pelabuhan Surabaya."),
                   ("Pak Tarno", "[sedih]Enam bulan nggak ada kabar. Nomornya mati. Ibunya tiap malam nangis."),
                   ("Pak Tarno", "Kalau kamu ke Surabaya... tolong cari, ya. Cukup tahu dia masih sehat.")],
                  lambda: _menu(scene, "ANAK PAK TARNO", [("Insya Allah saya carikan, Pak", "ya"),
                                                          ("Maaf, Pak, saya belum ke sana", "no")], pick))
    elif v == "sq_tarno_cari":
        def pick(x):
            f["sq_tarno"] = 2
            if x == "uang":
                st["money"] -= 100000
                st["rep"] += 1
                scene.say([("", "Kamu menyelipkan seratus ribu ke tangannya, lalu menyodorkan HP-mu."),
                           ("Agus", "[nangis](menelepon) ...Pak? Ini Agus, Pak. Maaf... maaf Agus nggak kabar-kabar..."),
                           ("", "Dari seberang terdengar isak yang lama tertahan. Reputasi +1."),
                           ("", "Kabari Pak Tarno di warung Rejoso saat kamu pulang.")])
            else:
                scene.say([("{N}", "Gus, Bapakmu nggak butuh uangmu. Bapakmu cuma butuh suaramu."),
                           ("Agus", "[sedih]...Nanti aku telepon. Janji."),
                           ("", "Kabari Pak Tarno di warung Rejoso saat kamu pulang.")])
        scene.say([("", "Dari mulut ke mulut, kamu menemukan Agus di gudang pelabuhan, sedang memanggul karung."),
                   ("Agus", "[kaget]Dari Rejoso? Bapak nyuruh kamu nyari aku?"),
                   ("Agus", "[sedih]Aku dipecat dari kapal tiga bulan lalu. Sekarang kuli serabutan. Malu, Mas. Malu sama Bapak."),
                   ("Agus", "[sedih]Aku janji pulang bawa sukses. Sekarang mau pulang bawa apa?")],
                  lambda: _menu(scene, "AGUS DI PELABUHAN", [
                      ("Beri Rp 100.000 & pinjamkan HP untuk telepon Bapaknya", "uang", st["money"] >= 100000),
                      ("Bujuk dia supaya menelepon Bapaknya", "bujuk")], pick))
    elif v == "sq_tarno_kabar":
        f["sq_tarno"] = 3
        st["rep"] += 2
        st["energy"] = min(100, st["energy"] + 15)
        scene.say([("Pak Tarno", "[nangis]Agus sudah telepon, Le. Dia bilang mau pulang Lebaran nanti. Kerja apa saja di sini."),
                   ("Pak Tarno", "[senyum]Ibunya sudah bisa tidur lagi. Ini, bawa beras sekarung kecil. Hasil sawah sendiri."),
                   ("{N}", "(Ternyata bukan cuma aku yang takut pulang dengan tangan kosong.)"),
                   ("", "Misi sampingan selesai: Anak Pak Tarno. Reputasi +2, energi +15 (nasi dari beras Pak Tarno).")])
    elif v == "sq_buku":
        def pick(x):
            if x == "ya":
                st["money"] -= BUKU
                f["sq_buku"] = 1
                f["sq_buku_day"] = st["day"]
                scene.say([("Mas Didik", "[senyum]Alhamdulillah! Saya belikan buku cerita dan atlas di kota kecamatan."),
                           ("", f"Uang -{rupiah(BUKU)}. Kabarnya akan datang beberapa hari lagi.")])
            else:
                f["sq_buku"] = 9
                scene.say([("Mas Didik", "[senyum]Nggak apa-apa. Doakan saja anak-anak rajin baca.")])
        scene.say([("Mas Didik", "Perpustakaan SD kita cuma satu lemari. Bukunya terbitan tahun sembilan puluhan."),
                   ("Mas Didik", "[sedih]Anak-anak baca buku yang sama berulang-ulang sampai sampulnya lepas."),
                   ("Mas Didik", f"Saya kumpulkan donasi buat beli buku baru. Seikhlasnya, tapi kalau bisa {rupiah(BUKU)}...")],
                  lambda: _menu(scene, "BUKU UNTUK SD REJOSO", [(f"Sumbang {rupiah(BUKU)}", "ya", st["money"] >= BUKU),
                                                                ("Maaf, belum bisa", "no")], pick))
    elif v == "sq_rina_mulai":
        def pick(x):
            if x == "ya":
                f["sq_rina"] = 1
                f["sq_rina_kota"] = []
                scene.say([("Teh Rina", "[ketawa]Hatur nuhun pisan! Cukup ngobrol sama pengunjung warung di kota lain, catat jawabannya."),
                           ("", f"Misi sampingan baru: Skripsi Teh Rina. Ngobrol di warung {TANGGAP_RINA} kota lain.")])
        scene.say([("Teh Rina", "[sedih]Skripsiku soal perantau. Aku butuh responden dari kota-kota lain, tapi nggak punya ongkos."),
                   ("Teh Rina", "Kamu kan sering pindah kota. Mau bantu isi kuesioner? Cuma tanya-tanya di warung.")],
                  lambda: _menu(scene, "SKRIPSI TEH RINA", [("Boleh, sekalian jalan", "ya"), ("Lain kali, ya", "no")], pick))
    elif v == "sq_rina_selesai":
        f["sq_rina"] = 2
        st["skill"] = st.get("skill", 0) + 1
        st["rep"] += 1
        scene.say([("Teh Rina", "[ketawa]Lengkap! Ya ampun, jawabannya bagus-bagus. Ada yang sampai nangis cerita, katamu?"),
                   ("Teh Rina", "[senyum]Sebagai balasan, sini aku ajarin rumus-rumus spreadsheet. Pasti kepakai di kantor."),
                   ("", "Misi sampingan selesai: Skripsi Teh Rina. Skill +1, Reputasi +1.")])


def new_day(st, ev):
    f = st["flags"]
    if f.get("sq_buku") == 1 and st["day"] >= f.get("sq_buku_day", 999) + 3:
        f["sq_buku"] = 2
        ev.append("sq_buku_surat")


def event(scene, ev):
    if ev == "sq_buku_surat":
        st = scene.st
        st["rep"] += 3
        st.setdefault("phone", []).append([st["day"], "Mas Didik", "Ada titipan surat dari anak-anak kelas 3 untukmu."])
        scene.say([("", "HP bergetar. Mas Didik mengirim foto selembar kertas bergaris, tulisan tangan anak-anak."),
                   ("", "\"Terima kasih Kakak. Sekarang kami punya buku dinosaurus. Kalau besar aku mau merantau kayak Kakak, "
                        "tapi pulang bawa buku juga.\""),
                   ("", "Di bawahnya ada gambar rumah, matahari, dan dua puluh tiga tanda tangan miring-miring."),
                   ("", "Misi sampingan selesai: Buku untuk SD Rejoso. Reputasi +3.")])


def side_quests(st):
    f = st["flags"]
    out = []
    if f.get("sq_tarno"):
        langkah = {1: "Cari Agus di warung Surabaya.", 2: "Kabari Pak Tarno di warung Rejoso.", 3: "Selesai."}
        out.append(("Anak Pak Tarno", langkah[f["sq_tarno"]], f["sq_tarno"] >= 3))
    if f.get("sq_rina"):
        n = len(f.get("sq_rina_kota", []))
        out.append(("Skripsi Teh Rina", f"Ngobrol di warung kota lain: {min(n, TANGGAP_RINA)}/{TANGGAP_RINA}, "
                                        "lalu serahkan di warung Bandung.", f["sq_rina"] >= 2))
    if f.get("sq_buku") in (1, 2):
        out.append(("Buku untuk SD Rejoso", "Tunggu kabar dari Mas Didik." if f["sq_buku"] == 1 else "Selesai.",
                    f["sq_buku"] == 2))
    return out
