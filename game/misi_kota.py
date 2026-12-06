"""Misi sampingan kota (gelombang 2), lewat warung & pengunjungnya:
- Motor Kang Dadan (Bandung): motor ojolnya mogok -> cari onderdil murah lewat Cak Sapi'i di Surabaya -> kembali ke Bandung.
- Gaji Bang Roni (Jakarta): upah 2 bulan ditahan mandor -> bantu tulis surat pengaduan (Skill >= 2) -> 3 hari kemudian kabar.
- Perahu Pak Made (Nusa Indah): perahu bocor -> tambal (uang atau tenaga) -> besoknya ikut melaut.
- Kawan Lama Julak Ijai (Samarinda): cari Om Benny, kawan tongkangnya dulu, di Balikpapan -> pertemukan lewat telepon.
Hadiah ringan (reputasi, energi, sedikit uang) supaya tidak merusak keseimbangan cerita utama."""
from engine import rupiah

ONDERDIL = 150000
TAMBAL = 250000


def opsi_warung(st, kota):
    f = st["flags"]
    out = []
    if kota == "bandung":
        if f.get("ngobrol_bandung", 0) >= 3 and not f.get("mk_dadan"):
            out.append(("Kang Dadan menendang-nendang motornya...", "mk_dadan_mulai"))
        if f.get("mk_dadan") == 2:
            out.append(("Bawa onderdil untuk Kang Dadan", "mk_dadan_selesai"))
    if kota == "surabaya" and f.get("mk_dadan") == 1:
        out.append(("Tanya Cak Sapi'i soal onderdil murah", "mk_dadan_sapii"))
    if kota == "jakarta" and f.get("ngobrol_jakarta", 0) >= 2 and not f.get("mk_roni"):
        out.append(("Bang Roni kelihatan kesal", "mk_roni_mulai"))
    if kota == "nusa":
        if f.get("ngobrol_nusa", 0) >= 2 and not f.get("mk_made"):
            out.append(("Pak Made: perahunya bocor", "mk_made_mulai"))
        if f.get("mk_made") == 1 and st["day"] > f.get("mk_made_day", 999):
            out.append(("Ikut Pak Made melaut subuh ini", "mk_made_laut"))
    if kota == "samarinda" and f.get("ngobrol_samarinda", 0) >= 2 and not f.get("mk_ijai"):
        out.append(("Julak Ijai mencari kawan lama", "mk_ijai_mulai"))
    if kota == "balikpapan" and f.get("mk_ijai") == 1:
        out.append(("Tanya Om Benny soal Julak Ijai", "mk_ijai_benny"))
    return out


def pilih(scene, v):
    from saga import _menu
    st = scene.st
    f = st["flags"]
    if v == "mk_dadan_mulai":
        def pick(x):
            if x == "ya":
                f["mk_dadan"] = 1
                scene.say([("Kang Dadan", "[senyum]Serius? Hatur nuhun! Katanya sopir truk di Surabaya tahu tempat onderdil murah."),
                           ("", "Misi sampingan baru: Motor Kang Dadan. Tanya Cak Sapi'i di warung Surabaya.")])
        scene.say([("Kang Dadan", "[marah]Mogok lagi! Rantainya putus, businya mati. Di bengkel sini mahal pisan."),
                   ("Kang Dadan", "[sedih]Tanpa motor, saya nggak narik. Nggak narik, anak saya nggak jajan."),
                   ("Kang Dadan", "Kamu kan sering ke Surabaya? Katanya di sana onderdil bekas bagus, separuh harga.")],
                  lambda: _menu(scene, "MOTOR KANG DADAN", [("Nanti saya carikan, Kang", "ya"), ("Maaf, Kang", "no")], pick))
    elif v == "mk_dadan_sapii":
        def pick(x):
            if x == "beli":
                st["money"] -= ONDERDIL
                f["mk_dadan"] = 2
                scene.say([("Cak Sapi'i", "[ketawa]Rantai, busi, kampas rem. Bekas, tapi wis tak tes kabeh. Dijamin!"),
                           ("", f"Uang -{rupiah(ONDERDIL)}. Bawa onderdil ke Kang Dadan di warung Bandung.")])
        scene.say([("Cak Sapi'i", "Onderdil motor ojol? Lha, iku gampang. Kenalanku di Pasar Loak Dupak."),
                   ("Cak Sapi'i", "Sak paket rantai, busi, kampas rem: seratus lima puluh ewu. Di bengkel Bandung bisa tiga ratus.")],
                  lambda: _menu(scene, "ONDERDIL MURAH", [(f"Beli onderdil ({rupiah(ONDERDIL)})", "beli",
                                                           st["money"] >= ONDERDIL), ("Nanti saja", "no")], pick))
    elif v == "mk_dadan_selesai":
        f["mk_dadan"] = 3
        st["rep"] += 2
        st["money"] += 50000
        scene.say([("", "Kalian berdua jongkok di samping motor sampai tangan hitam oli. Mesin akhirnya menyala."),
                   ("Kang Dadan", "[ketawa]Hidup! Hidup lagi! Ya Allah, hatur nuhun pisan."),
                   ("Kang Dadan", "[senyum]Ini lima puluh ribu, bukan bayar onderdil, cuma tanda terima kasih. Jangan ditolak."),
                   ("Kang Dadan", "Kapan pun kamu di Bandung dan butuh tumpangan, telepon saya. Gratis seumur hidup."),
                   ("", "Misi sampingan selesai: Motor Kang Dadan. Reputasi +2, uang +Rp 50.000.")])
    elif v == "mk_roni_mulai":
        def pick(x):
            if x == "tulis":
                f["mk_roni"] = 1
                f["mk_roni_day"] = st["day"]
                st["energy"] = max(0, st["energy"] - 10)
                scene.say([("", "Kamu meminjam kertas dari Mas Joko dan menulis surat pengaduan rapi: tanggal, jam kerja, nama mandor."),
                           ("Bang Roni", "[kaget]Ini... kayak surat orang kantoran beneran. Gue bawa ke Disnaker besok pagi."),
                           ("", "Energi -10. Kabarnya akan datang beberapa hari lagi.")])
            elif x == "uang":
                st["money"] -= 100000
                f["mk_roni"] = 9
                scene.say([("Bang Roni", "[sedih]Makasih, Bro. Buat beras seminggu. Tapi gaji gue tetap nyangkut...")])
        bisa = st.get("skill", 0) >= 2
        scene.say([("Bang Roni", "[marah]Dua bulan, Bro! Dua bulan gaji gue sama dua puluh temen ditahan mandor."),
                   ("Bang Roni", "[sedih]Katanya nunggu termin dari kontraktor. Tapi mobilnya baru. Anak gue di kampung nunggu kiriman."),
                   ("Bang Roni", "Kata orang bisa ngadu ke Disnaker. Tapi gue nggak bisa bikin surat. Lo kan anak kursusan?")],
                  lambda: _menu(scene, "GAJI BANG RONI", [
                      ("Bantu tulis surat pengaduan" + ("" if bisa else " (butuh Skill 2)"), "tulis", bisa),
                      ("Kasih Rp 100.000 buat makan", "uang", st["money"] >= 100000),
                      ("Maaf, Bang", "no")], pick))
    elif v == "mk_made_mulai":
        def pick(x):
            if x in ("uang", "tenaga"):
                f["mk_made"] = 1
                f["mk_made_day"] = st["day"]
                if x == "uang":
                    st["money"] -= TAMBAL
                    teks = f"Kamu membelikan damar dan papan baru. Uang -{rupiah(TAMBAL)}."
                else:
                    st["energy"] = max(0, st["energy"] - 30)
                    teks = "Seharian kamu ikut mengangkat perahu, mengikis, dan menambal. Energi -30."
                scene.say([("", teks),
                           ("Pak Made", "[senyum]Suksma, Nak. Besok subuh ikut melaut, ya. Kamu harus lihat matahari terbit dari tengah laut."),
                           ("", "Misi sampingan baru: Perahu Pak Made. Datang lagi ke warung Nusa Indah besok.")])
        scene.say([("Pak Made", "[sedih]Perahu saya bocor di lambung. Kena karang waktu ombak besar kemarin."),
                   ("Pak Made", "[sedih]Kalau nggak ditambal, saya nggak melaut. Kalau nggak melaut... ya, dapur nggak ngebul.")],
                  lambda: _menu(scene, "PERAHU PAK MADE", [
                      (f"Belikan bahan tambal ({rupiah(TAMBAL)})", "uang", st["money"] >= TAMBAL),
                      ("Bantu tambal sendiri (-30 energi)", "tenaga", st["energy"] >= 30),
                      ("Maaf, Pak", "no")], pick))
    elif v == "mk_made_laut":
        f["mk_made"] = 2
        st["energy"] = min(100, st["energy"] + 20)
        st["money"] += 120000
        st["rep"] += 2
        scene.say([("", "Subuh. Perahu kecil itu membelah ombak. Langit oranye pelan-pelan, lalu matahari naik dari laut."),
                   ("Pak Made", "[ketawa]Tarik! Tarik! Wah, kakap merah! Rezekimu ini, Nak!"),
                   ("{N}", "[senyum](Aku sudah lupa kapan terakhir kali melihat langit tanpa memikirkan uang.)"),
                   ("Pak Made", "[senyum]Separuh hasil tangkapan buatmu. Sudah saya jual di pelelangan."),
                   ("", "Misi sampingan selesai: Perahu Pak Made. Uang +Rp 120.000, energi +20, reputasi +2.")])
    elif v == "mk_ijai_mulai":
        def pick(x):
            if x == "ya":
                f["mk_ijai"] = 1
                scene.say([("Julak Ijai", "[senyum]Namanya Benny. Orang Ambon. Kabarnya kerja di kilang Balikpapan."),
                           ("", "Misi sampingan baru: Kawan Lama Julak Ijai. Cari Om Benny di warung Balikpapan.")])
        scene.say([("Julak Ijai", "[sedih]Dua puluh tahun lalu ulun kerja di tongkang. Tongkang kami karam di muara."),
                   ("Julak Ijai", "[sedih]Ada kawan yang tarik ulun dari air. Benny namanya. Ulun belum sempat bilang terima kasih."),
                   ("Julak Ijai", "Umur ulun sudah tua. Kalau kamu ke Balikpapan... tolong tanyakan, ya.")],
                  lambda: _menu(scene, "KAWAN LAMA JULAK IJAI", [("Saya carikan, Julak", "ya"), ("Maaf, Julak", "no")], pick))
    elif v == "mk_ijai_benny":
        f["mk_ijai"] = 2
        st["rep"] += 3
        scene.say([("Om Benny", "[kaget]Ijai? Ijai yang dulu nyaris tenggelam di muara Mahakam? Dia masih hidup?"),
                   ("", "Kamu menelepon Julak Ijai dan menyerahkan HP-mu. Om Benny lama terdiam sebelum bicara."),
                   ("Om Benny", "[nangis]Ijai... ini beta. Benny. Beta kira ose sudah lupa..."),
                   ("", "Dua lelaki tua menangis dan tertawa bergantian di telepon. Pulsamu habis, tapi tidak apa-apa."),
                   ("Om Benny", "[senyum]Bulan depan beta ke Samarinda. Kita makan nasi kuning sama-sama. Terima kasih, Nak."),
                   ("", "Misi sampingan selesai: Kawan Lama Julak Ijai. Reputasi +3.")])


def new_day(st, ev):
    f = st["flags"]
    if f.get("mk_roni") == 1 and st["day"] >= f.get("mk_roni_day", 999) + 3:
        f["mk_roni"] = 2
        ev.append("mk_roni_kabar")


def event(scene, ev):
    if ev == "mk_roni_kabar":
        st = scene.st
        st["rep"] += 3
        st.setdefault("phone", []).append([st["day"], "Bang Roni", "GAJI CAIR BRO!!! Disnaker turun tangan. Makasih!!!"])
        scene.say([("", "HP bergetar. Pesan suara dari Bang Roni, latarnya ramai sorak-sorai."),
                   ("Bang Roni", "[ketawa]Bro! Gaji dua bulan cair! Dua puluh orang! Mandornya dipanggil Disnaker!"),
                   ("Bang Roni", "[senyum]Anak-anak bilang mau traktir lo di warteg Mas Joko. Orek tempe sepuasnya!"),
                   ("", "Misi sampingan selesai: Gaji Bang Roni. Reputasi +3.")])


def side_quests(st):
    f = st["flags"]
    out = []
    if f.get("mk_dadan"):
        lk = {1: "Tanya Cak Sapi'i di warung Surabaya.", 2: "Bawa onderdil ke warung Bandung.", 3: "Selesai."}
        out.append(("Motor Kang Dadan", lk[f["mk_dadan"]], f["mk_dadan"] >= 3))
    if f.get("mk_roni") in (1, 2):
        out.append(("Gaji Bang Roni", "Tunggu kabar dari Disnaker." if f["mk_roni"] == 1 else "Selesai.", f["mk_roni"] == 2))
    if f.get("mk_made"):
        out.append(("Perahu Pak Made", "Datang lagi ke warung Nusa Indah besok untuk melaut." if f["mk_made"] == 1
                    else "Selesai.", f["mk_made"] >= 2))
    if f.get("mk_ijai"):
        out.append(("Kawan Lama Julak Ijai", "Cari Om Benny di warung Balikpapan." if f["mk_ijai"] == 1 else "Selesai.",
                    f["mk_ijai"] >= 2))
    return out


def epilog(st):
    f = st["flags"]
    out = []
    if f.get("mk_dadan") == 3:
        out.append(("kota", "", "Setiap kali kamu ke Bandung, Kang Dadan sudah menunggu di terminal. \"Gratis seumur hidup,\" katanya."))
    if f.get("mk_roni") == 2:
        out.append(("kota", "", "Bang Roni sekarang jadi mandor. Mandor yang gajinya selalu dibayar tepat waktu."))
    if f.get("mk_made") == 2:
        out.append(("kafe", "", "Perahu Pak Made kini dicat baru. Di lambungnya tertulis kecil: \"Kakap Merah\"."))
    if f.get("mk_ijai") == 2:
        out.append(("kota", "", "Julak Ijai dan Om Benny bertemu lagi. Foto mereka berdua di warung nasi kuning dikirim ke HP-mu."))
    return out
