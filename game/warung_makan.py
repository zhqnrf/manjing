"""Warung di tiap kota: bukan cuma tempat kerja. Bisa makan / ngopi (menu khas warung itu, harga sesuai kota,
energi naik, maks 2x sehari) dan ngobrol dengan pengunjung (3 orang khas tiap kota, cerita bergiliran,
sekali per hari per warung: hati senang, energi +3)."""
import random

from engine import rupiah
from sprites import make_look
import world

MAKAN_PER_HARI = 2
# harga dasar: minuman / makanan; dikali faktor kota
HARGA = {"minum": 6000, "makan": 15000}
JENIS_MINUM = ("cangkir", "gelas", "kelapa")
KOTA_KALI = {"desa": 0.7, "bandung": 1.0, "jakarta": 1.3, "surabaya": 1.0, "nusa": 1.2, "samarinda": 1.1,
             "balikpapan": 1.2, "tanjung": 0.9, "makassar": 1.1}
ENERGI = {"minum": 8, "makan": 18}

# pengunjung tiap kota: (nama, look, [obrolan berupa daftar (pembicara, teks)])
_L = make_look
PENGUNJUNG = {
    "desa": [
        ("Pak Tarno", _L(skin=(176, 124, 84), shirt=(110, 120, 80), pants=(60, 50, 40), hat="topi", hatc=(200, 180, 120), mustache=True), [
            [("Pak Tarno", "Musim ini padinya bagus, Le. Tapi harga gabah ya gitu-gitu aja."),
             ("Pak Tarno", "[ketawa]Petani itu kayak kopi tubruk: pahit di atas, manisnya ngendap di bawah. Harus sabar.")],
            [("Pak Tarno", "Kamu yang merantau itu, ya? Anakku juga di Surabaya, kerja di pelabuhan."),
             ("Pak Tarno", "[senyum]Kalau ketemu, bilang Bapaknya sehat. Suruh telepon Ibunya.")],
            [("Pak Tarno", "Hati-hati di kota. Jangan gampang percaya sama orang yang terlalu ramah di terminal."),
             ("Pak Tarno", "Copet itu nggak pakai seragam.")]]),
        ("Mbak Sri", _L(skin=(214, 162, 120), hair=(40, 28, 22), shirt=(200, 90, 120), pants=(70, 50, 80),
                        style="kuncir", skirt=True), [
            [("Mbak Sri", "Aku jualan jamu keliling. Pagi-pagi udah muter tiga dusun."),
             ("Mbak Sri", "[ketawa]Capek? Ya capek. Tapi kalau nggak capek, nggak ada uang. Hehe.")],
            [("Mbak Sri", "Dengar-dengar Bang Jali di kalangan belakang pasar ayamnya galak banget."),
             ("Mbak Sri", "Kalau mau nantang, kasih pakan dulu ayammu. Jangan modal nekat.")],
            [("Mbak Sri", "[senyum]Ibumu itu orang paling sabar sekampung. Jaga baik-baik, ya.")]]),
        ("Mas Didik", _L(skin=(190, 136, 96), shirt=(60, 90, 160), pants=(40, 40, 60), top="kemeja"), [
            [("Mas Didik", "Aku guru honorer di SD. Gajiku sebulan kalah sama tukang parkir di kota."),
             ("Mas Didik", "[senyum]Tapi tiap anak bisa baca, rasanya kayak dapat bonus.")],
            [("Mas Didik", "Adikmu, Dinda, pinter lho. Kalau bisa, sekolahkan sampai tinggi.")],
            [("Mas Didik", "Kursus di Pusat Karir kota itu bagus. Sertifikat bikin gaji naik. Jangan malas belajar.")]]),
    ],
    "bandung": [
        ("Kang Dadan", _L(skin=(196, 146, 104), shirt=(40, 120, 80), pants=(40, 40, 50), hat="topi", hatc=(30, 30, 30)), [
            [("Kang Dadan", "Punten. Saya ojol, istirahat sebentar. Dari subuh belum dapat orderan gede."),
             ("Kang Dadan", "[ketawa]Tips dari saya: jam pulang kantor itu panen. Tapi macetnya juga panen.")],
            [("Kang Dadan", "Bandung itu dingin, tapi hidupnya panas. Kontrakan mahal, harus pinter-pinter.")],
            [("Kang Dadan", "Abah Engkus di belakang warung ini rajanya adu ayam. Ayam Sentulnya kayak hantu, cepat pisan!")]]),
        ("Teh Rina", _L(skin=(226, 180, 140), hair=(50, 30, 24), shirt=(240, 180, 200), pants=(60, 60, 90),
                        style="gondrong", skirt=True), [
            [("Teh Rina", "Aku mahasiswi rantau dari Garut. Ngerjain skripsi sambil jaga konter pulsa."),
             ("Teh Rina", "[senyum]Uang kiriman orang tua? Malu ah, aku cari sendiri.")],
            [("Teh Rina", "Kedai Kue Laras itu enak banget kue lumpurnya. Pemiliknya juga ramah.")],
            [("Teh Rina", "[sedih]Kadang kangen rumah. Tapi kalau pulang sekarang, rasanya kalah sebelum perang.")]]),
        ("Mang Ujang", _L(skin=(170, 120, 80), shirt=(150, 150, 160), pants=(60, 62, 74), mustache=True), [
            [("Mang Ujang", "Ayam saya, Si Jalu Ciamis, kalah lagi kemarin. Hehe, nggak apa-apa, yang penting silaturahmi."),
             ("Mang Ujang", "Di kalangan nggak ada taruhan. Hadiahnya kecil. Main buat gengsi saja.")],
            [("Mang Ujang", "Dulu saya kerja di pabrik tekstil. Di-PHK, sekarang jualan cilok. Rezeki mah ada aja.")],
            [("Mang Ujang", "[ketawa]Kalau ke Jakarta, jangan kaget. Di sana orang jalan aja kayak dikejar utang.")]]),
    ],
    "jakarta": [
        ("Bang Roni", _L(skin=(180, 128, 88), shirt=(220, 120, 40), pants=(40, 40, 50), hat="helm", hatc=(230, 120, 30)), [
            [("Bang Roni", "Gue kuli bangunan proyek apartemen sebelah. Yang beli nanti orang yang gajinya sepuluh kali gue."),
             ("Bang Roni", "[ketawa]Tapi warteg Mas Joko tetap paling enak se-Jakarta. Orek tempenya juara.")],
            [("Bang Roni", "Jakarta itu keras, Bro. Tapi yang tahan, pulangnya bawa cerita.")],
            [("Bang Roni", "Hati-hati pinjol. Temen gue pinjem dua juta, setahun jadi dua puluh. Kagak masuk akal.")]]),
        ("Mbak Tari", _L(skin=(220, 170, 130), hair=(30, 24, 20), shirt=(80, 80, 120), pants=(40, 40, 50),
                          style="kuncir", top="kemeja"), [
            [("Mbak Tari", "Aku admin kantor di Sudirman. Makan siang di warteg biar hemat, biar bisa kirim ke kampung."),
             ("Mbak Tari", "[senyum]Orang kira kerja di gedung tinggi pasti kaya. Padahal cicilan kos aja udah separuh gaji.")],
            [("Mbak Tari", "Kalau mau kerja kantoran, rajin ikut kursus. HRD suka lihat sertifikat.")],
            [("Mbak Tari", "[sedih]Macet tiga jam sehari. Kalau dihitung, setahun aku tinggal di dalam bus.")]]),
        ("Bang Rojali", _L(skin=(160, 110, 74), shirt=(120, 30, 30), pants=(30, 30, 40), hat="peci", mustache=True), [
            [("Bang Rojali", "Ayam gue, Jawara Betawi, belum pernah kalah di kalangan sini. Mau coba? Kalahin dulu jagoan-jagoannya."),
             ("Bang Rojali", "[ketawa]Hadiahnya kecil, ye. Ini buat gengsi, bukan buat kaya.")],
            [("Bang Rojali", "Gue lahir di Kemayoran. Dulu masih ada sawah. Sekarang semua jadi gedung.")],
            [("Bang Rojali", "Orang rantau yang sopan, gue hormatin. Yang sombong, ya biar Jakarta yang ngajarin.")]]),
    ],
    "surabaya": [
        ("Cak Sapi'i", _L(skin=(170, 118, 80), shirt=(60, 60, 70), pants=(40, 40, 50), hat="topi", hatc=(200, 40, 40)), [
            [("Cak Sapi'i", "Aku sopir truk ekspedisi, Surabaya-Banyuwangi. Seminggu di jalan, sehari di rumah."),
             ("Cak Sapi'i", "[ketawa]Rawon Cak Mat ini obat capekku. Kuahnya hitam, tapi hatiku jadi terang!")],
            [("Cak Sapi'i", "Arek Suroboyo itu ngomongnya keras, tapi hatinya baik. Jangan tersinggung, ya.")],
            [("Cak Sapi'i", "Pelabuhan Perak butuh orang terus. Kerja keras, tapi bayarannya jujur.")]]),
        ("Ning Ayuk", _L(skin=(210, 160, 116), hair=(36, 26, 20), shirt=(250, 200, 80), pants=(70, 50, 40),
                         style="kuncir", skirt=True), [
            [("Ning Ayuk", "Aku jualan lontong balap di depan stasiun. Langganan pertamaku tukang becak, sampai sekarang."),
             ("Ning Ayuk", "[senyum]Usaha kecil itu yang penting konsisten. Hujan, panas, tetap buka.")],
            [("Ning Ayuk", "Pak Haji Mansur di kalangan sini ayamnya galak. Macan Kenjeran namanya. Sudah tiga tahun nggak kalah.")],
            [("Ning Ayuk", "[ketawa]Kamu kurus banget. Makan yang banyak, rantau itu butuh tenaga!")]]),
        ("Pak Bambang", _L(skin=(196, 146, 104), shirt=(220, 220, 230), pants=(50, 50, 60), top="kemeja",
                           glasses=True), [
            [("Pak Bambang", "Saya pensiunan pegawai pelabuhan. Tiap pagi ke sini, baca koran, ngopi, ngobrol."),
             ("Pak Bambang", "[senyum]Pensiun itu enak kalau mudanya rajin nabung. Ingat itu.")],
            [("Pak Bambang", "Dulu saya juga perantau, dari Madiun. Empat puluh tahun lalu, cuma bawa tas kain.")],
            [("Pak Bambang", "Jangan malu mulai dari bawah. Direktur saya dulu mulainya jadi kuli angkut.")]]),
    ],
    "nusa": [
        ("Pak Made", _L(skin=(160, 112, 76), shirt=(240, 240, 240), pants=(60, 60, 60), hat="peci", hatc=(240, 240, 240)), [
            [("Pak Made", "Saya nelayan. Subuh berangkat, siang pulang. Kalau ombak besar, ya libur, ngopi saja."),
             ("Pak Made", "[ketawa]Laut itu bos paling jujur. Kalau malas, dia nggak kasih ikan.")],
            [("Pak Made", "Turis banyak datang, tapi yang untung besar orang dari luar. Kami jaga pantainya saja.")],
            [("Pak Made", "Pak Lalu di kalangan sini, ayamnya namanya Raja Segara. Sering juara.")]]),
        ("Kak Nadia", _L(skin=(226, 176, 136), hair=(80, 50, 30), shirt=(60, 180, 200), pants=(200, 190, 160),
                         style="gondrong"), [
            [("Kak Nadia", "Aku pemandu wisata. Bisa tiga bahasa, belajar dari turis langsung."),
             ("Kak Nadia", "[senyum]Rantau itu bukan cuma kerja. Belajar juga. Tiap orang yang kamu temui itu guru.")],
            [("Kak Nadia", "Mbak Ayu pemilik kafe pantai itu, dulunya kerja di pabrik Jakarta. Ceritanya bikin nangis.")],
            [("Kak Nadia", "[ketawa]Senja di sini paling cantik se-Nusantara. Jangan pulang sebelum lihat.")]]),
        ("Bli Komang", _L(skin=(170, 120, 84), shirt=(200, 120, 60), pants=(50, 40, 30)), [
            [("Bli Komang", "Saya tukang ukir. Satu patung bisa sebulan. Dijual murah ke pengepul, di kota harganya sepuluh kali lipat.")],
            [("Bli Komang", "[senyum]Kerja pakai tangan itu bikin sabar. Kerja pakai hati bikin bahagia.")],
            [("Bli Komang", "Kalau mau beli ayam, di sini ada ayam Bali. Badannya kecil, tapi nyalinya besar.")]]),
    ],
    "samarinda": [
        ("Julak Ijai", _L(skin=(170, 118, 80), shirt=(60, 120, 90), pants=(40, 40, 40), hat="peci", mustache=True), [
            [("Julak Ijai", "Ulun dulu kerja di kapal tongkang batu bara. Bulan-bulanan di sungai Mahakam."),
             ("Julak Ijai", "[ketawa]Nasi kuning Julak Amat ini yang bikin ulun ingat pulang.")],
            [("Julak Ijai", "Sungai Mahakam itu besar. Hati-hati, arusnya nggak kelihatan dari atas.")],
            [("Julak Ijai", "Haji Udin di kalangan sini ayamnya, Pesut Emas, terkenal sampai Balikpapan.")]]),
        ("Dayang Lia", _L(skin=(222, 174, 132), hair=(30, 24, 20), shirt=(160, 90, 180), pants=(60, 50, 70),
                          style="kuncir", skirt=True), [
            [("Dayang Lia", "Aku jualan amplang. Kerupuk ikan pipih ini oleh-oleh wajib dari Samarinda."),
             ("Dayang Lia", "[senyum]Bisnis kecil, tapi bisa nyekolahin dua adikku.")],
            [("Dayang Lia", "Tenun sarung Samarinda itu mahal karena dikerjakan berminggu-minggu. Hargai kerja tangan, ya.")],
            [("Dayang Lia", "[ketawa]Banyak perantau dari Jawa di sini. Kamu nggak bakal kesepian.")]]),
        ("Pak Herman", _L(skin=(200, 150, 106), shirt=(240, 180, 40), pants=(40, 40, 50), hat="helm", hatc=(250, 200, 40)), [
            [("Pak Herman", "Saya mandor tambang. Gajinya besar, tapi kerjanya jauh di hutan. Pulang sebulan sekali.")],
            [("Pak Herman", "[sedih]Anak saya bilang, 'Ayah kayak tamu.' Itu yang paling sakit.")],
            [("Pak Herman", "Uang bisa dicari. Waktu sama keluarga nggak bisa dibeli. Ingat itu, Nak.")]]),
    ],
    "balikpapan": [
        ("Om Benny", _L(skin=(150, 104, 70), shirt=(220, 80, 40), pants=(40, 40, 60), hat="helm", hatc=(240, 240, 240)), [
            [("Om Benny", "Beta dari Ambon, kerja di kilang minyak. Shift dua belas jam, panasnya minta ampun."),
             ("Om Benny", "[ketawa]Soto Banjar Acil Imah ini penyelamat. Kuahnya bening, tapi tenaganya mantap!")],
            [("Om Benny", "Kalau mau kerja di kilang, sertifikat K3 itu wajib. Keselamatan nomor satu.")],
            [("Om Benny", "Kang Asep di kalangan sini rajanya semua raja. Dia cuma mau lawan juara semua kota. Hebat!")]]),
        ("Acil Rahmah", _L(skin=(216, 166, 124), hair=(40, 28, 22), shirt=(120, 70, 160), pants=(60, 50, 70),
                           hat="hijab", hatc=(120, 70, 160), skirt=True), [
            [("Acil Rahmah", "Aku buka laundry kecil. Pelangganku pekerja kilang semua. Bajunya bau minyak, hehe."),
             ("Acil Rahmah", "[senyum]Kota ini rapi, aman. Cocok buat perantau yang mau serius.")],
            [("Acil Rahmah", "Kue bingka itu kue khas sini. Coba yang pandan, legit.")],
            [("Acil Rahmah", "[ketawa]Kang Asep itu orang Rejoso juga, lho. Dua puluh tahun merantau di sini.")]]),
        ("Mas Yoga", _L(skin=(204, 154, 110), shirt=(70, 110, 170), pants=(40, 40, 50), top="kemeja", glasses=True), [
            [("Mas Yoga", "Aku insinyur baru, lulusan Surabaya. Ditempatkan di sini. Awalnya takut, sekarang betah."),
             ("Mas Yoga", "[senyum]Rantau pertama itu yang paling berat. Setelahnya, kamu jadi orang yang beda.")],
            [("Mas Yoga", "Gaji besar di sini cepat habis kalau gaya hidupnya ikut besar. Aku catat semua pengeluaran.")],
            [("Mas Yoga", "Ibuku kirim sambal teri tiap bulan lewat kapal. Rasanya kayak dipeluk dari jauh.")]]),
    ],
}
for _kota, _ls in PENGUNJUNG.items():
    for _nm, _lk, _ in _ls:
        world.LOOKS.setdefault(_nm, _lk)


def jenis(item):
    return "minum" if item[1] in JENIS_MINUM else "makan"


def harga(st, item):
    k = KOTA_KALI.get(st.get("city"), 1.0)
    return int(round(HARGA[jenis(item)] * k / 500.0)) * 500


def makan_hari_ini(st):
    f = st["flags"]
    if f.get("warung_makan_day") != st["day"]:
        f["warung_makan_day"], f["warung_makan_n"] = st["day"], 0
    return f["warung_makan_n"]


def menu_warung(scene, b, kerja):
    """Menu utama warung kota: makan/ngopi, ngobrol, kerja (+ ayam kalau ada)."""
    from scenes import Menu
    import ayam
    st = scene.st
    kota = st.get("city")
    sisa = MAKAN_PER_HARI - makan_hari_ini(st)
    opts = [(f"Makan & ngopi (sisa {sisa}x hari ini)", "makan", sisa > 0),
            ("Ngobrol dengan pengunjung", "ngobrol", kota in PENGUNJUNG and st["slot"] < 3),
            (("Mbak Ayu: bantu kafe, ngobrol, liburan" if b.get("owner") == "Mbak Ayu"
              and st["flags"].get("met_" + b["id"]) else "Jaga warung (kerja)"), "kerja")]
    ayam_ok = kota != "desa" and kota in ayam.KALANGAN and (st["flags"].get("ayam_kenal") or st.get("ayam")
                                                            or st.get("kandang"))
    if ayam_ok:
        opts += ayam.opsi_pasar(st)
    import sampingan
    import misi_kota
    import politik
    opts = [(lbl, v) for lbl, v in politik.opsi_warung(st, kota) + sampingan.opsi_warung(st, kota)
            + misi_kota.opsi_warung(st, kota)] + opts
    opts.append(("Batal", None))
    info = ["Isi perut, dengar cerita orang, atau bantu jaga warung."]
    if ayam_ok:
        info.append(f"Di {ayam.KALANGAN[kota]['tempat']} ada {ayam.KALANGAN[kota]['nama']}.")

    def pilih(v):
        if v == "makan":
            menu_makan(scene, b)
        elif v == "ngobrol":
            ngobrol(scene, b)
        elif v == "kerja":
            kerja()
        elif v and v.startswith("sq_"):
            import sampingan
            sampingan.pilih(scene, v)
        elif v and v.startswith("pol_"):
            import politik
            politik.pilih_warung(scene, v)
        elif v and v.startswith("mk_"):
            import misi_kota
            misi_kota.pilih(scene, v)
        elif v:
            ayam.pilih_pasar(scene, v)
    scene.menu = Menu(b["name"].upper(), opts, pilih, lambda: None, info)


def menu_makan(scene, b):
    from scenes import Menu
    import menu_warung as mw
    st = scene.st
    m = mw.MENUS.get(b["id"])
    barang = m[2] if m else [("Kopi", "cangkir"), ("Teh Manis", "cangkir"), ("Nasi Rames", "piring"), ("Gorengan", "gorengan")]
    opts = []
    for it in barang:
        h = harga(st, it)
        opts.append((f"{it[0]}  {rupiah(h)}  (energi +{ENERGI[jenis(it)]})", it[0], st["money"] >= h))
    opts.append(("Batal", None))

    def pilih(v):
        if not v:
            return
        it = next(i for i in barang if i[0] == v)
        h = harga(st, it)
        st["money"] -= h
        e = ENERGI[jenis(it)]
        st["energy"] = min(100, st["energy"] + e)
        f = st["flags"]
        makan_hari_ini(st)
        f["warung_makan_n"] += 1
        st["stats"]["jajan"] = st["stats"].get("jajan", 0) + 1
        scene.sfx.play("coin")
        kata = random.choice(["Hangat, pas di hati.", "Enaknya bikin lupa capek.", "Rasanya kayak masakan rumah.",
                              "Sederhana, tapi pas."]) if jenis(it) == "makan" else \
            random.choice(["Seruput pelan-pelan sambil lihat orang lalu-lalang.", "Segar, mata langsung melek.",
                           "Diminum sambil ngobrol, waktunya jadi pelan."])
        scene.toast(f"{v} {rupiah(h)}. {kata} Energi +{e}.")
    scene.menu = Menu("MAKAN & NGOPI", opts, pilih, lambda: None,
                      [f"Harga di {world.CITIES[st['city']]['name']}. Maksimal {MAKAN_PER_HARI}x sehari."])


def ngobrol(scene, b):
    """Ngobrol dengan salah satu pengunjung; cerita bergiliran supaya tidak berulang."""
    from scenes import DialogScene
    st = scene.st
    f = st["flags"]
    kota = st.get("city")
    ls = PENGUNJUNG[kota]
    k = f.get("ngobrol_" + kota, 0)
    f["ngobrol_" + kota] = k + 1
    nama, _, cerita = ls[k % len(ls)]
    obrolan = cerita[(k // len(ls)) % len(cerita)]
    hari_ini = f.get("ngobrol_day_" + kota) != st["day"]
    f["ngobrol_day_" + kota] = st["day"]
    lain = [n for n, _, _ in ls if n != nama][:1]
    adegan = {"tokoh": [nama, "{N}"] + lain}
    lines = [("warung", "", f"Kamu duduk di bangku panjang {b['name']}. {nama} menggeser gelasnya, memberi tempat.", adegan)]
    for sp, tx in obrolan:
        lines.append(("warung", sp, tx, adegan))
    if hari_ini:
        st["energy"] = min(100, st["energy"] + 3)
        st["stats"]["ngobrol"] = st["stats"].get("ngobrol", 0) + 1
        lines.append(("warung", "", "Obrolan ringan bikin hati enteng. Energi +3.", adegan))
    else:
        lines.append(("warung", "", "Kalian ngobrol sebentar lagi, lalu kamu pamit.", adegan))
    import sampingan
    catat = sampingan.catat_ngobrol(st, kota)
    if catat:
        lines.append(("warung", "", "Sambil ngobrol kamu mengisi kuesioner Teh Rina. " + catat, adegan))
    g = scene.game
    from city import CityScene
    g.change(DialogScene(g, lines, lambda: g.change(CityScene(g))))
