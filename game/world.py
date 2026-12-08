"""Data dunia: kota, bangunan, lowongan, rute perjalanan, tokoh."""
from sprites import make_look

# ------------------------------------------------------------------ tokoh
LOOKS = {
    "Ibu": make_look(skin=(196, 146, 100), shirt=(120, 150, 90), pants=(90, 70, 50), hat="hijab",
                     hatc=(205, 200, 160), top="batik", skirt=True),
    "Pak Kades": make_look(skin=(186, 136, 96), shirt=(170, 120, 60), pants=(40, 40, 40), hat="peci",
                           top="batik", mustache=True, hair=(200, 200, 200)),
    "Pak Darmo": make_look(skin=(170, 115, 75), shirt=(90, 110, 80), pants=(70, 60, 45), hat="topi",
                           hatc=(200, 180, 120), mustache=True),
    "Mbok Darmi": make_look(skin=(180, 130, 90), shirt=(160, 90, 70), pants=(90, 60, 40), hat="hijab",
                            hatc=(110, 80, 60), apron=True, skirt=True),
    "Ustadz Hasan": make_look(skin=(200, 150, 105), shirt=(235, 235, 230), pants=(235, 235, 230),
                              hat="peci", top="kemeja", mustache=True),
    "Bu Ratna": make_look(skin=(222, 172, 126), shirt=(170, 80, 140), pants=(90, 50, 80), hat="hijab",
                          hatc=(120, 60, 100), skirt=True),
    "Bu Siti": make_look(skin=(204, 152, 106), shirt=(240, 170, 60), pants=(80, 60, 40), hat="hijab",
                         hatc=(60, 140, 90), apron=True),
    "Pak RT": make_look(skin=(190, 140, 100), shirt=(120, 90, 60), pants=(50, 50, 50), hat="peci",
                        hair=(200, 200, 200), top="kemeja", glasses=True),
    "Dimas": make_look(skin=(214, 164, 118), hair=(40, 28, 22), shirt=(60, 90, 160), pants=(70, 90, 120),
                       style="jabrik", top="jaket"),
    "Bang Jali": make_look(skin=(180, 125, 85), shirt=(30, 160, 80), pants=(40, 40, 40), hat="helm",
                           hatc=(30, 160, 80), top="jaket"),
    "Mas Joko": make_look(skin=(190, 135, 90), shirt=(230, 230, 230), pants=(60, 60, 60), hat="topi",
                          hatc=(200, 60, 60), apron=True, mustache=True),
    "Pak Haji Mamat": make_look(skin=(196, 146, 100), shirt=(240, 240, 235), pants=(60, 60, 70),
                                hat="peci", top="kemeja", glasses=True, hair=(210, 210, 210)),
    "Sari": make_look(skin=(236, 190, 145), shirt=(220, 60, 60), pants=(50, 50, 90), hat="hijab",
                      hatc=(80, 110, 200), top="seragam"),
    "Mas Bowo": make_look(skin=(200, 145, 100), shirt=(40, 60, 110), pants=(30, 30, 50), hat="topi",
                          hatc=(30, 40, 80), top="seragam"),
    "Paman Darto": make_look(skin=(160, 108, 70), shirt=(70, 100, 140), pants=(60, 60, 60),
                             mustache=True, top="kemeja", hair=(120, 120, 120)),
    "Cak Mat": make_look(skin=(176, 120, 80), shirt=(240, 240, 240), pants=(50, 50, 50), hat="peci",
                         apron=True),
    "Cak Kirun": make_look(skin=(168, 112, 74), shirt=(200, 100, 60), pants=(50, 50, 60),
                           style="keriting", top="belang", mustache=True),
    "HRD": make_look(skin=(230, 185, 140), shirt=(60, 70, 90), pants=(40, 40, 50), hair=(40, 30, 30),
                     style="rapi", top="kemeja", glasses=True),
    "Bapak": make_look(skin=(176, 124, 84), hair=(60, 56, 56), shirt=(150, 130, 100), pants=(60, 56, 50),
                       style="rapi", top="kemeja", mustache=True),
    "Dinda": make_look(skin=(218, 166, 120), shirt=(240, 240, 240), pants=(70, 90, 160), hat="hijab",
                       hatc=(240, 240, 240), top="seragam", skirt=True),
    "Rani": make_look(skin=(232, 186, 142), hair=(60, 36, 28), shirt=(220, 80, 140), pants=(40, 40, 60),
                      style="gondrong", top="kaos", skirt=True),
    "Laras": make_look(skin=(222, 172, 126), shirt=(250, 196, 120), pants=(120, 80, 60), hat="hijab",
                       hatc=(236, 140, 160), apron=True, skirt=True),
    "Debt Collector": make_look(skin=(170, 116, 78), hair=(20, 20, 22), shirt=(36, 34, 36), pants=(40, 40, 46),
                                style="pendek", top="jaket", mustache=True),
    "Reza": make_look(skin=(226, 178, 132), hair=(30, 24, 24), shirt=(40, 50, 70), pants=(30, 30, 40),
                      style="rapi", top="jaket"),
    "Bagas": make_look(skin=(206, 152, 106), hair=(40, 30, 26), shirt=(250, 196, 120), pants=(70, 60, 50),
                       style="keriting", apron=True),
    "Pak Sarip": make_look(skin=(168, 112, 74), shirt=(120, 140, 110), pants=(70, 60, 50), hat="topi",
                           hatc=(214, 186, 110), mustache=True),
    "Yusuf": make_look(skin=(190, 138, 96), hair=(30, 24, 22), shirt=(230, 120, 40), pants=(50, 50, 60),
                       style="pendek"),
    "Bu Wati": make_look(skin=(210, 160, 116), shirt=(150, 110, 160), pants=(90, 70, 90), hat="hijab",
                         hatc=(200, 180, 210), top="batik", skirt=True),
    "Petugas": make_look(skin=(200, 150, 105), shirt=(70, 110, 170), pants=(40, 40, 60), hat="topi",
                         hatc=(40, 60, 110), top="seragam"),
}

# ------------------------------------------------------------------ lowongan
COMPANIES = {
    "gudang": {"id": "gudang", "city": "bandung", "name": "PT Sinar Kardus Abadi", "pos": "Staf Gudang",
               "skill": 2, "rep": 2, "need": 2, "tier": 1},
    "barista": {"id": "barista", "city": "bandung", "name": "Kopi Senja Selamanya", "pos": "Barista",
                "skill": 3, "rep": 3, "need": 2, "tier": 2},
    "ekspedisi": {"id": "ekspedisi", "city": "jakarta", "name": "PT Kilat Ekspres", "pos": "Admin Logistik",
                  "skill": 4, "rep": 3, "need": 2, "tier": 2},
    "admin": {"id": "admin", "city": "jakarta", "name": "PT Rebahan Teknologi Nusantara", "pos": "Admin IT",
              "skill": 5, "rep": 4, "need": 3, "tier": 3},
    "bank": {"id": "bank", "city": "jakarta", "name": "Bank Nusa Makmur", "pos": "Teller",
             "skill": 7, "rep": 6, "need": 3, "tier": 4},
    "hotel": {"id": "hotel", "city": "surabaya", "name": "Hotel Pelangi Surabaya", "pos": "Resepsionis",
              "skill": 4, "rep": 4, "need": 2, "tier": 2},
    "galangan": {"id": "galangan", "city": "surabaya", "name": "PT Galangan Kapal Samudra",
                 "pos": "Teknisi Kapal", "skill": 6, "rep": 5, "need": 3, "tier": 3},
}

ENDINGS = {
    "gudang": "{N} resmi jadi staf gudang di Bandung. Kerjanya angkat kardus, tapi gajinya UMR dan ada BPJS. "
              "Bulan depan, {N} kirim uang pertamanya ke kampung.",
    "barista": "{N} sekarang meracik kopi di Bandung. Latte art-nya masih mirip awan, tapi pelanggan suka. "
               "Bu Siti bangga: 'Itu murid saya!'",
    "ekspedisi": "{N} jadi admin logistik di Jakarta. Ribuan paket lewat tangannya tiap hari, "
                 "pengalaman narik ojol ternyata berguna buat hafal jalan.",
    "admin": "Kursus selama ini terbayar. {N} jadi Admin IT di gedung ber-AC di Jakarta. "
             "Adiknya di kampung sekarang punya laptop bekas buat belajar.",
    "bank": "ENDING TERBAIK! {N} diterima jadi teller Bank Nusa Makmur. Seragam rapi, gaji tetap, "
            "masa depan cerah. Bapak bisa berobat, adik bisa lanjut kuliah.",
    "hotel": "{N} jadi resepsionis Hotel Pelangi Surabaya. Senyum ramahnya jadi andalan hotel, "
             "dan Paman Darto sering mampir minta diskon kamar.",
    "galangan": "{N} jadi teknisi di galangan kapal Surabaya. Tiap kapal yang berlayar, ada keringat "
                "{N} di dalamnya. Paman Darto menepuk pundaknya dengan bangga.",
}

# ------------------------------------------------------------------ kota
# type bangunan menentukan apa yang bisa dilakukan di sana
CITIES = {
    "desa": {
        "name": "Desa Rejoso", "w": 1040, "theme": "desa", "lodging": 0,
        "buildings": [
            {"id": "rumah", "type": "rumah", "name": "Rumah Keluarga", "x": 30, "w": 110},
            {"id": "pasar", "type": "pasar", "name": "Pasar Desa", "x": 0, "w": 110},
            {"id": "sawah", "type": "sawah", "name": "Sawah Pak Darmo", "x": 175, "w": 160},
            {"id": "warung_desa", "type": "warung", "name": "Warung Mbok Darmi", "x": 370, "w": 96,
             "owner": "Mbok Darmi", "pay": 0.7},
            {"id": "balai", "type": "balai", "name": "Balai Desa", "x": 500, "w": 128},
            {"id": "rumah_bayu", "type": "teman", "name": "Rumah Bayu", "x": 0, "w": 96, "owner": "Bayu"},
            {"id": "masjid", "type": "masjid", "name": "Masjid Al-Ikhlas", "x": 665, "w": 120},
            {"id": "terminal_desa", "type": "kapal", "name": "Pelabuhan Rejoso", "x": 830, "w": 170},
            {"id": "kavling", "type": "kavling", "name": "Tanah Kavling", "x": 0, "w": 140},
        ],
    },
    "bandung": {
        "name": "Bandung", "w": 1720, "theme": "bandung", "lodging": 35000,
        "buildings": [
            {"id": "terminal_bdg", "type": "terminal", "name": "Terminal Bandung", "x": 20, "w": 160},
            {"id": "kos_bdg", "type": "kos", "name": "Kos Bu Ratna", "x": 215, "w": 112, "owner": "Bu Ratna"},
            {"id": "warung_bdg", "type": "warung", "name": "Warung Bu Siti", "x": 360, "w": 96,
             "owner": "Bu Siti", "pay": 1.0},
            {"id": "ronda_bdg", "type": "ronda", "name": "Pos Ronda", "x": 485, "w": 56, "owner": "Pak RT"},
            {"id": "ojol_bdg", "type": "ojol", "name": "Pangkalan Ojol", "x": 570, "w": 112,
             "owner": "Bang Jali", "pay": 1.0},
            {"id": "kursus_bdg", "type": "kursus", "name": "Fotokopi Berkah", "x": 715, "w": 100,
             "cost": 25000, "gain": 1},
            {"id": "alun", "type": "taman", "name": "Alun-Alun Bandung", "x": 850, "w": 170},
            {"id": "rumah_rani", "type": "teman", "name": "Rumah Rani", "x": 0, "w": 96, "owner": "Rani"},
            {"id": "kedai", "type": "kedai", "name": "Kedai Kue Laras", "x": 0, "w": 100},
            {"id": "karir_bdg", "type": "karir", "name": "Pusat Karir Bandung", "x": 1055, "w": 150,
             "jobs": ["gudang", "barista"]},
            {"id": "gang_bdg", "type": "gang", "name": "Gang Senggol", "x": 1240, "w": 84,
             "boss": "ujang"},
            {"id": "stasiun_bdg", "type": "stasiun", "name": "Stasiun Bandung", "x": 1370, "w": 180},
            {"id": "masjid_bdg", "type": "masjid", "name": "Masjid Raya", "x": 1585, "w": 110},
        ],
    },
    "jakarta": {
        "name": "Jakarta", "w": 2120, "theme": "jakarta", "lodging": 55000,
        "buildings": [
            {"id": "stasiun_jkt", "type": "stasiun", "name": "Stasiun Jakarta", "x": 20, "w": 180},
            {"id": "kos_jkt", "type": "kos", "name": "Kos Pak Haji Mamat", "x": 235, "w": 112,
             "owner": "Pak Haji Mamat"},
            {"id": "warung_jkt", "type": "warung", "name": "Warteg Mas Joko", "x": 380, "w": 100,
             "owner": "Mas Joko", "pay": 1.25},
            {"id": "ojol_jkt", "type": "ojol", "name": "Pangkalan Ojol", "x": 515, "w": 112,
             "owner": "Bang Jali", "pay": 1.3},
            {"id": "blk", "type": "kursus", "name": "BLK Jakarta", "x": 660, "w": 140,
             "cost": 60000, "gain": 2},
            {"id": "karir_jkt", "type": "karir", "name": "Pusat Karir Jakarta", "x": 835, "w": 180,
             "jobs": ["ekspedisi", "admin", "bank"]},
            {"id": "pos_jkt", "type": "kantorpos", "name": "Kantor Pos", "x": 1050, "w": 112},
            {"id": "gang_jkt", "type": "gang", "name": "Gang Senen", "x": 1195, "w": 84, "boss": "codet"},
            {"id": "mal", "type": "mall", "name": "Mal Plaza Jakarta", "x": 1315, "w": 210},
            {"id": "satpam", "type": "ronda", "name": "Pos Satpam", "x": 1560, "w": 60, "owner": "Mas Bowo"},
            {"id": "terminal_jkt", "type": "terminal", "name": "Terminal Jakarta", "x": 1655, "w": 170},
            {"id": "priok", "type": "kapal", "name": "Pelabuhan Tanjung Priok", "x": 0, "w": 160},
            {"id": "masjid_jkt", "type": "masjid", "name": "Masjid Agung", "x": 1860, "w": 130},
        ],
    },
    "surabaya": {
        "name": "Surabaya", "w": 1760, "theme": "surabaya", "lodging": 45000,
        "buildings": [
            {"id": "stasiun_sby", "type": "stasiun", "name": "Stasiun Surabaya", "x": 20, "w": 180},
            {"id": "paman", "type": "kos", "name": "Rumah Paman Darto", "x": 235, "w": 118,
             "owner": "Paman Darto", "free": True},
            {"id": "warung_sby", "type": "warung", "name": "Depot Rawon Cak Mat", "x": 385, "w": 104,
             "owner": "Cak Mat", "pay": 1.1},
            {"id": "pelabuhan", "type": "pelabuhan", "name": "Pelabuhan Tanjung Perak", "x": 525, "w": 230},
            {"id": "ojol_sby", "type": "ojol", "name": "Pangkalan Ojol", "x": 790, "w": 112,
             "owner": "Bang Jali", "pay": 1.1},
            {"id": "kursus_sby", "type": "kursus", "name": "Kursus Cak Har", "x": 935, "w": 104,
             "cost": 35000, "gain": 1},
            {"id": "karir_sby", "type": "karir", "name": "Pusat Karir Surabaya", "x": 1075, "w": 150,
             "jobs": ["hotel", "galangan"]},
            {"id": "gang_sby", "type": "gang", "name": "Gang Arek", "x": 1260, "w": 84, "boss": "bogel"},
            {"id": "warkop", "type": "ronda", "name": "Warkop Cak Kirun", "x": 1380, "w": 100,
             "owner": "Cak Kirun"},
            {"id": "terminal_sby", "type": "terminal", "name": "Terminal Surabaya", "x": 1520, "w": 170},
            {"id": "kapal_sby", "type": "kapal", "name": "Terminal Kapal Surabaya", "x": 0, "w": 160},
        ],
    },
}

CITIES["nusa"] = {
    "name": "Nusa Indah", "w": 900, "theme": "pantai", "lodging": 40000,
    "buildings": [
        {"id": "homestay", "type": "kos", "name": "Homestay Pantai", "x": 0, "w": 110, "owner": "Mbak Ayu"},
        {"id": "kafe_pantai", "type": "warung", "name": "Kafe Pantai Senja", "x": 0, "w": 100, "owner": "Mbak Ayu",
         "pay": 1.2},
        {"id": "nelayan", "type": "nelayan", "name": "Dermaga Nelayan", "x": 0, "w": 160},
        {"id": "dermaga_nusa", "type": "kapal", "name": "Dermaga Nusa Indah", "x": 0, "w": 160},
    ],
}
LOOKS["Mbak Ayu"] = make_look(skin=(196, 140, 96), shirt=(90, 190, 200), pants=(60, 60, 90), style="kuncir",
                              hair=(40, 30, 26), top="kaos", skirt=True)

CITY_ORDER = ["desa", "bandung", "jakarta", "surabaya", "nusa"]

# kapal penyeberangan antar pulau: (biaya, lama dalam waktu, kendaraan)
FERRY = {
    frozenset(("desa", "surabaya")): (150000, 4, "Kapal"),
    frozenset(("desa", "jakarta")): (220000, 5, "Kapal"),
    frozenset(("desa", "nusa")): (170000, 4, "Kapal"),
    frozenset(("surabaya", "nusa")): (120000, 3, "Kapal"),
    frozenset(("jakarta", "nusa")): (200000, 5, "Kapal"),
    frozenset(("jakarta", "surabaya")): (180000, 4, "Kapal"),
}
BEKAL = 50000          # bekal makan saat pertama kali merantau

# posisi di peta Pulau Jawa (koordinat layar rendah 320x180)
MAP_POS = {"jakarta": (78, 72), "bandung": (104, 98), "desa": (178, 104), "surabaya": (262, 100)}

# (biaya, lama dalam waktu [pagi/siang/sore/malam], kendaraan)
ROUTES = {
    # kota-kota di Jawa dipisah hutan & pegunungan: pindah kota wajib naik kereta
    frozenset(("jakarta", "bandung")): (4000, 2, "Kereta"),
    frozenset(("bandung", "surabaya")): (4000, 3, "Kereta"),
    frozenset(("jakarta", "surabaya")): (4000, 4, "Kereta"),
}

# kendaraan pribadi: harga, kecepatan di peta (jalan kaki 1.25, lari 2.0), bensin per hari dipakai
KENDARAAN = {
    "motor": {"name": "Motor Bebek Bekas", "price": 2500000, "speed": 2.9, "bensin": 10000},
    "mobil": {"name": "Mobil Bekas", "price": 15000000, "speed": 3.6, "bensin": 35000},
}


def route(a, b, ferry=False):
    return (FERRY if ferry else ROUTES).get(frozenset((a, b)))


BOSSES = {
    "ujang": {"name": "Kang Ujang", "city": "bandung", "toll": 15000, "prize": 25000, "lvl": 1},
    "codet": {"name": "Bang Codet", "city": "jakarta", "toll": 25000, "prize": 40000, "lvl": 2},
    "bogel": {"name": "Cak Bogel", "city": "surabaya", "toll": 20000, "prize": 35000, "lvl": 3},
}

TIPS = {
    "Pak RT": [
        "HRD suka jawaban jujur dan sopan. Jangan ngelawak pas wawancara, Nak.",
        "Kursus di Fotokopi Berkah murah. Kalau mau cepat, BLK di Jakarta kasih +2 skill sekaligus.",
        "Kang Ujang di Gang Senggol itu cuma malam. Tangkis dulu (S), baru balas.",
        "Pusat Karir cuma buka Pagi dan Siang. Atur waktumu.",
    ],
    "Mas Bowo": [
        "Job Fair di Mal Plaza itu tiap hari ke-10 sampai 12. Datang pagi, bawa CV!",
        "Bank Nusa Makmur galak syaratnya: Skill 7, Reputasi 6. Tapi gajinya mantap.",
        "Bang Codet di Gang Senen lebih jago dari preman Bandung. Siapin combo: pukul, pukul, tendang.",
        "Kos di Jakarta mahal. Kalau bokek, tidur di masjid juga bisa, tapi energinya nggak penuh.",
    ],
    "Cak Kirun": [
        "Rek, galangan kapal butuh teknisi. Skill 6, Reputasi 5. Belajar di Kursus Cak Har!",
        "Kerja di pelabuhan capek, tapi bayarannya lumayan. Pencet Spasi pas di zona hijau.",
        "Cak Bogel itu preman paling kuat se-Jawa Timur. Hati-hati, Rek.",
        "Hotel Pelangi lagi cari resepsionis. Yang ramah dan rapi.",
    ],
}


# ------------------------------------------------------------------ Pulau Kalimantan (wilayah besar baru)
CITIES["balikpapan"] = {
    "name": "Balikpapan", "w": 2000, "theme": "surabaya", "lodging": 50000,
    "buildings": [
        {"id": "terminal_bpp", "type": "terminal", "name": "Terminal Batu Ampar", "x": 0, "w": 170},
        {"id": "mess_bpp", "type": "kos", "name": "Mess Karyawan Daeng Rudi", "x": 0, "w": 120, "owner": "Daeng Rudi"},
        {"id": "warung_bpp", "type": "warung", "name": "Warung Banjar Acil Imah", "x": 0, "w": 100,
         "owner": "Acil Imah", "pay": 1.2},
        {"id": "bengkel_bpp", "type": "bengkel", "name": "Bengkel Bang Udin", "x": 0, "w": 110, "owner": "Bang Udin"},
        {"id": "ojol_bpp", "type": "ojol", "name": "Pangkalan Ojol", "x": 0, "w": 112, "owner": "Bang Jali", "pay": 1.2},
        {"id": "blk_bpp", "type": "kursus", "name": "BLK Migas Balikpapan", "x": 0, "w": 140, "cost": 50000, "gain": 2},
        {"id": "karir_bpp", "type": "karir", "name": "Pusat Karir Balikpapan", "x": 0, "w": 170,
         "jobs": ["tambang_op", "kilang"]},
        {"id": "klinik_bpp", "type": "klinik", "name": "Klinik Sehat Borneo", "x": 0, "w": 130},
        {"id": "satpam_bpp", "type": "ronda", "name": "Pos Satpam Kilang", "x": 0, "w": 60, "owner": "Mas Teguh"},
        {"id": "tambang_bpp", "type": "tambang", "name": "Tambang Batu Bara", "x": 0, "w": 180},
        {"id": "mal_bpp", "type": "mall", "name": "Mal Balikpapan", "x": 0, "w": 190, "owner": "Mbak Dayang"},
        {"id": "masjid_bpp", "type": "masjid", "name": "Masjid Madinatul Iman", "x": 0, "w": 130},
        {"id": "semayang", "type": "kapal", "name": "Pelabuhan Semayang", "x": 0, "w": 160},
    ],
}
CITIES["samarinda"] = {
    "name": "Samarinda", "w": 1600, "theme": "bandung", "lodging": 40000,
    "buildings": [
        {"id": "terminal_smd", "type": "terminal", "name": "Terminal Sungai Kunjang", "x": 0, "w": 170},
        {"id": "kos_smd", "type": "kos", "name": "Kos Acil Ida", "x": 0, "w": 112, "owner": "Acil Ida"},
        {"id": "warung_smd", "type": "warung", "name": "Nasi Kuning Julak Amat", "x": 0, "w": 100,
         "owner": "Julak Amat", "pay": 1.1},
        {"id": "sawit", "type": "sawit", "name": "Kebun Sawit Mahakam", "x": 0, "w": 180},
        {"id": "karir_smd", "type": "karir", "name": "Pusat Karir Samarinda", "x": 0, "w": 150, "jobs": ["sawit_m"]},
        {"id": "kursus_smd", "type": "kursus", "name": "Kursus Komputer Mahakam", "x": 0, "w": 110,
         "cost": 30000, "gain": 1},
        {"id": "puskesmas_smd", "type": "klinik", "name": "Puskesmas Mahakam", "x": 0, "w": 120},
        {"id": "ojol_smd", "type": "ojol", "name": "Pangkalan Ojol", "x": 0, "w": 112, "owner": "Bang Jali", "pay": 1.0},
        {"id": "masjid_smd", "type": "masjid", "name": "Masjid Islamic Center", "x": 0, "w": 150},
        {"id": "warkop_smd", "type": "ronda", "name": "Warkop Pak Lansau", "x": 0, "w": 90, "owner": "Pak Lansau"},
        {"id": "mahakam", "type": "nelayan", "name": "Dermaga Sungai Mahakam", "x": 0, "w": 160},
    ],
}
CITY_ORDER += ["balikpapan", "samarinda"]

COMPANIES["tambang_op"] = {"id": "tambang_op", "city": "balikpapan", "name": "PT Borneo Bara Jaya",
                           "pos": "Operator Alat Berat", "skill": 5, "rep": 4, "need": 3, "tier": 3}
COMPANIES["kilang"] = {"id": "kilang", "city": "balikpapan", "name": "PT Kilang Minyak Nusantara",
                       "pos": "Teknisi Kilang", "skill": 7, "rep": 5, "need": 3, "tier": 4}
COMPANIES["sawit_m"] = {"id": "sawit_m", "city": "samarinda", "name": "PT Sawit Lestari Mahakam",
                        "pos": "Mandor Kebun", "skill": 3, "rep": 3, "need": 2, "tier": 2}
ENDINGS["tambang_op"] = ("{N} jadi operator ekskavator di Balikpapan. Kerjanya berdebu dan jauh dari rumah, "
                         "tapi gajinya cukup buat melunasi utang Bapak sedikit demi sedikit.")
ENDINGS["kilang"] = ("ENDING HEBAT! {N} diterima jadi teknisi kilang minyak di Balikpapan. Helm putih, sepatu baja, "
                     "dan slip gaji yang bikin Ibu menangis bahagia.")
ENDINGS["sawit_m"] = ("{N} jadi mandor kebun sawit di Samarinda. Tiap pagi memimpin pemanen, tiap malam "
                      "menelepon Ibu dari teras mess.")

FERRY[frozenset(("desa", "balikpapan"))] = (230000, 6, "Kapal")
FERRY[frozenset(("surabaya", "balikpapan"))] = (190000, 5, "Kapal")
FERRY[frozenset(("jakarta", "balikpapan"))] = (250000, 6, "Kapal")
FERRY[frozenset(("nusa", "balikpapan"))] = (180000, 5, "Kapal")
ROUTES[frozenset(("balikpapan", "samarinda"))] = (3000, 2, "Bus")

LOOKS["Bang Udin"] = make_look(skin=(170, 118, 80), hair=(30, 26, 24), shirt=(60, 70, 90), pants=(50, 50, 60),
                               top="kaos", hat="topi", hatc=(200, 70, 50))
LOOKS["Mbak Dayang"] = make_look(skin=(214, 166, 120), hair=(30, 24, 24), shirt=(230, 120, 150), pants=(60, 50, 80),
                                 hat="hijab", hatc=(240, 200, 210), style="kuncir", top="kemeja", skirt=True)
LOOKS["Acil Imah"] = make_look(skin=(200, 150, 106), shirt=(200, 110, 60), pants=(90, 60, 50), hat="hijab",
                               hatc=(240, 200, 90), skirt=True)
LOOKS["Daeng Rudi"] = make_look(skin=(184, 130, 88), hair=(28, 24, 24), shirt=(70, 130, 110), pants=(60, 56, 50),
                                top="kemeja", mustache=True)
LOOKS["Mas Teguh"] = make_look(skin=(196, 146, 100), shirt=(40, 50, 80), pants=(30, 30, 40), hat="topi",
                               hatc=(30, 40, 70), top="seragam")
LOOKS["Mandor Herman"] = make_look(skin=(176, 124, 84), shirt=(240, 150, 40), pants=(50, 60, 90), hat="helm",
                                   hatc=(250, 220, 60), top="seragam", mustache=True)
LOOKS["Pak Lansau"] = make_look(skin=(180, 128, 86), hair=(50, 44, 40), shirt=(110, 140, 70), pants=(70, 60, 50),
                                hat="topi", hatc=(200, 180, 120))
LOOKS["Acil Ida"] = make_look(skin=(208, 158, 112), shirt=(150, 90, 160), pants=(70, 60, 80), hat="hijab",
                              hatc=(170, 120, 200), skirt=True)
LOOKS["Julak Amat"] = make_look(skin=(186, 134, 92), hair=(200, 200, 200), shirt=(240, 240, 230), pants=(70, 70, 70),
                                hat="peci", top="kemeja")
LOOKS["Dokter Rina"] = make_look(skin=(214, 164, 120), shirt=(250, 250, 250), pants=(80, 110, 150), hat="hijab",
                                 hatc=(120, 170, 200), skirt=True)

TIPS["Mas Teguh"] = [
    "Kilang butuh teknisi. Syaratnya Skill 7, Reputasi 5. Ambil kursus di BLK Migas.",
    "Kerja di tambang bayarannya paling gede, tapi capeknya juga paling gede. Isi energi dulu.",
    "Kalau badan drop, mampir Klinik Sehat Borneo. Jangan dipaksa, Mas.",
]
TIPS["Pak Lansau"] = [
    "Sungai Mahakam ini panjangnya ratusan kilo. Ikan patin di sini besar-besar.",
    "PT Sawit Lestari lagi cari mandor. Nggak perlu ijazah tinggi, yang penting rajin.",
    "Bus ke Balikpapan cuma empat puluh ribu dari Terminal Sungai Kunjang.",
]

# sahabat masa kecil di kampung (tokoh cewek: Wulan)
LOOKS["Bayu"] = make_look(skin=(184, 132, 90), hair=(30, 24, 22), shirt=(230, 90, 60), pants=(60, 70, 100),
                          style="jabrik", top="kaos")
LOOKS["Wulan"] = make_look(skin=(204, 152, 108), shirt=(240, 170, 60), pants=(80, 70, 110), hat="hijab",
                           hatc=(90, 150, 200), skirt=True)


# ------------------------------------------------------------------ gedung perusahaan (tempat kerja sungguhan)
KANTOR_STYLE = {"gudang": "gudang", "barista": "kafe", "ekspedisi": "gudang", "admin": "kantor", "bank": "bank",
                "hotel": "hotel", "galangan": "pabrik", "tambang_op": "kantor", "kilang": "pabrik", "sawit_m": "kantor"}
for _cid, _c in COMPANIES.items():
    _city = CITIES[_c["city"]]["buildings"]
    _bid = "kantor_" + _cid
    if not any(b["id"] == _bid for b in _city):
        _city.append({"id": _bid, "type": "kantor", "name": _c["name"], "x": 0, "w": 140, "company": _cid,
                      "style": KANTOR_STYLE.get(_cid, "kantor")})
# rumah sakit & puskesmas (periksa, istirahat, meredakan kelelahan)
for _city, _bid, _nm in (("jakarta", "rs_jkt", "RSUD Jakarta"), ("bandung", "rs_bdg", "Rumah Sakit Bandung"),
                         ("surabaya", "rs_sby", "RS Surabaya Sehat"), ("desa", "puskesmas_desa", "Puskesmas Rejoso")):
    _bs = CITIES[_city]["buildings"]
    if not any(b["id"] == _bid for b in _bs):
        _bs.append({"id": _bid, "type": "klinik", "name": _nm, "x": 0, "w": 130})
LOOKS.setdefault("Barista Senior", make_look(skin=(200, 150, 106), hair=(30, 24, 22), shirt=(60, 40, 30),
                                             pants=(40, 40, 44), apron=True, top="kaos"))

# calon pasangan tokoh cewek (acak)
LOOKS["Arya"] = make_look(skin=(196, 146, 100), hair=(26, 22, 22), shirt=(70, 110, 180), pants=(40, 44, 60),
                          style="rapi", top="kemeja", glasses=True)
LOOKS["Fajar"] = make_look(skin=(176, 124, 84), hair=(30, 24, 22), shirt=(220, 120, 60), pants=(60, 56, 50),
                           style="jabrik", top="kaos")
LOOKS["Rizky"] = make_look(skin=(214, 166, 120), hair=(50, 34, 26), shirt=(60, 150, 110), pants=(50, 50, 60),
                           top="jaket")

# Pos Ronda Rejoso: tempat Bapak nongkrong (rokok & judi online) setelah kamu merantau
if not any(b["id"] == "ronda_desa" for b in CITIES["desa"]["buildings"]):
    CITIES["desa"]["buildings"].append({"id": "ronda_desa", "type": "ronda", "name": "Pos Ronda Rejoso", "x": 0, "w": 56,
                                         "owner": "Bapak"})
LOOKS["Polisi"] = make_look(skin=(190, 140, 100), hair=(26, 22, 22), shirt=(150, 120, 80), pants=(60, 50, 40),
                            hat="topi", hatc=(60, 50, 40), top="seragam")


# tokoh tambahan untuk adegan ending
LOOKS.setdefault("Bima", make_look(skin=(218, 166, 120), hair=(30, 24, 22), shirt=(250, 196, 70), pants=(70, 110, 180),
                                   style="pendek", top="kaos"))
LOOKS.setdefault("Juragan Harto", make_look(skin=(190, 140, 100), hair=(220, 220, 220), shirt=(150, 96, 40),
                                            pants=(40, 36, 34), hat="peci", hatc=(30, 30, 34), mustache=True,
                                            top="batik"))
ANAK = {"Bima"}                     # digambar kecil di adegan
LOOKS.setdefault("Kang Asep", make_look(skin=(196, 146, 104), hair=(24, 20, 20), shirt=(34, 34, 40), pants=(34, 34, 40),
                                        hat="peci", hatc=(150, 40, 40), mustache=True, top="kemeja"))

LOOKS["Sekdes"] = make_look(skin=(196, 146, 104), hair=(30, 26, 24), shirt=(200, 190, 150), pants=(70, 60, 50),
                            top="kemeja", glasses=True)
LOOKS["Pak Harjo"] = make_look(skin=(176, 126, 86), hair=(40, 36, 34), shirt=(230, 200, 90), pants=(50, 45, 40),
                               top="batik", mustache=True, hat="peci")
LOOKS["Tim Sukses"] = make_look(skin=(170, 120, 84), hair=(24, 20, 20), shirt=(40, 40, 46), pants=(40, 40, 46),
                                top="jaket", glasses=True)
LOOKS["Kontraktor"] = make_look(skin=(184, 134, 94), hair=(30, 26, 24), shirt=(240, 200, 60), pants=(60, 60, 70),
                                top="kemeja", hat="topi", hatc=(240, 240, 240))
LOOKS["Penyidik"] = make_look(skin=(190, 140, 100), hair=(24, 22, 22), shirt=(36, 40, 60), pants=(36, 40, 60),
                              top="jaket")
LOOKS["Utusan Partai"] = make_look(skin=(198, 150, 108), hair=(40, 36, 30), shirt=(40, 60, 120), pants=(40, 40, 46),
                                   top="jaket")


# ------------------------------------------------------------------ Provinsi & pusat pemerintahan (jalur politik)
CITIES["tanjung"] = {
    "name": "Tanjung Rejo", "w": 1400, "theme": "bandung", "lodging": 40000,
    "buildings": [
        {"id": "balaikota", "type": "balai", "name": "Balai Kota Tanjung Rejo", "x": 0, "w": 160, "owner": "Sekda"},
        {"id": "kantor_gub", "type": "balai", "name": "Kantor Gubernur", "x": 0, "w": 170, "owner": "Sekda"},
        {"id": "warung_tjr", "type": "warung", "name": "Warung Ikan Bakar Bu Sari", "x": 0, "w": 100,
         "owner": "Bu Sari", "pay": 1.0},
        {"id": "kos_tjr", "type": "kos", "name": "Kos Pak Darmin", "x": 0, "w": 112, "owner": "Pak Darmin"},
        {"id": "masjid_tjr", "type": "masjid", "name": "Masjid Raya Tanjung", "x": 0, "w": 130},
        {"id": "pel_tjr", "type": "kapal", "name": "Pelabuhan Tanjung Rejo", "x": 0, "w": 160},
    ],
}
CITIES["makassar"] = {
    "name": "Makassar", "w": 1400, "theme": "surabaya", "lodging": 45000,
    "buildings": [
        {"id": "warung_mks", "type": "warung", "name": "Warung Coto Daeng Tata", "x": 0, "w": 100,
         "owner": "Daeng Tata", "pay": 1.1},
        {"id": "kos_mks", "type": "kos", "name": "Kos Daeng Baso", "x": 0, "w": 112, "owner": "Daeng Baso"},
        {"id": "masjid_mks", "type": "masjid", "name": "Masjid Raya Makassar", "x": 0, "w": 130},
        {"id": "ojol_mks", "type": "ojol", "name": "Pangkalan Ojol", "x": 0, "w": 112, "owner": "Bang Jali", "pay": 1.1},
        {"id": "soekarno", "type": "kapal", "name": "Pelabuhan Soekarno-Hatta", "x": 0, "w": 160},
    ],
}
CITIES["jakarta"]["buildings"].insert(-2, {"id": "istana", "type": "balai", "name": "Istana Negara", "x": 1990,
                                           "w": 120, "owner": "Paspampres"})
CITY_ORDER += ["tanjung", "makassar"]
for _a, _b, _c, _l in (("desa", "tanjung", 60000, 2), ("tanjung", "surabaya", 140000, 4),
                       ("tanjung", "jakarta", 180000, 4), ("tanjung", "nusa", 90000, 3),
                       ("makassar", "surabaya", 170000, 4), ("makassar", "balikpapan", 150000, 4),
                       ("makassar", "tanjung", 160000, 4), ("makassar", "nusa", 120000, 3),
                       ("makassar", "jakarta", 230000, 5), ("makassar", "desa", 200000, 5)):
    FERRY[frozenset((_a, _b))] = (_c, _l, "Kapal")

_TOKOH = {
    "Satpam": dict(skin=(184, 132, 90), hair=(24, 20, 20), shirt=(230, 230, 236), pants=(40, 40, 50), top="seragam",
                   hat="topi", hatc=(40, 40, 50)),
    "Sekda": dict(skin=(190, 138, 96), hair=(60, 56, 54), shirt=(220, 220, 200), pants=(40, 40, 50), top="seragam"),
    "Paspampres": dict(skin=(176, 124, 84), hair=(20, 18, 18), shirt=(40, 40, 46), pants=(30, 30, 36), top="jaket"),
    "Mensesneg": dict(skin=(196, 146, 100), hair=(200, 200, 200), shirt=(30, 34, 50), pants=(30, 30, 40), top="jaket"),
    "Menteri Keuangan": dict(skin=(212, 162, 118), hair=(30, 24, 22), shirt=(60, 60, 80), pants=(40, 40, 50),
                             top="kemeja", hat="hijab", hatc=(180, 60, 70)),
    "Menteri Pertanian": dict(skin=(184, 132, 90), hair=(40, 34, 30), shirt=(150, 110, 60), pants=(50, 50, 40),
                              top="batik"),
    "Panglima TNI": dict(skin=(170, 118, 80), hair=(20, 18, 18), shirt=(80, 100, 60), pants=(70, 86, 50),
                         top="seragam", hat="topi", hatc=(80, 100, 60)),
    "Pengusaha": dict(skin=(214, 168, 124), hair=(20, 18, 18), shirt=(250, 250, 250), pants=(30, 30, 40), top="kemeja"),
    "Konglomerat": dict(skin=(220, 176, 132), hair=(220, 220, 220), shirt=(120, 30, 40), pants=(30, 30, 36),
                        top="jaket"),
    "Pengusaha Tambang": dict(skin=(190, 136, 92), hair=(30, 26, 24), shirt=(200, 160, 60), pants=(40, 40, 46),
                              top="batik"),
    "Kepala Dinas": dict(skin=(196, 144, 100), hair=(50, 46, 44), shirt=(170, 150, 110), pants=(60, 50, 40),
                         top="seragam"),
    "KPK": dict(skin=(200, 150, 106), hair=(24, 20, 20), shirt=(250, 250, 250), pants=(30, 30, 36), top="jaket"),
    "Nelayan": dict(skin=(160, 108, 70), hair=(30, 26, 24), shirt=(70, 120, 160), pants=(60, 60, 60), top="kaos",
                    hat="topi", hatc=(200, 180, 120)),
    "Warga": dict(skin=(186, 134, 92), hair=(30, 26, 24), shirt=(120, 150, 90), pants=(60, 60, 70), top="kaos"),
    "Bu Sari": dict(skin=(200, 150, 106), shirt=(220, 120, 80), pants=(80, 60, 60), top="kaos", hat="hijab",
                    hatc=(120, 180, 160), skirt=True),
    "Pak Darmin": dict(skin=(180, 128, 86), hair=(180, 180, 180), shirt=(110, 120, 140), pants=(60, 56, 50),
                       top="kemeja"),
    "Daeng Tata": dict(skin=(186, 132, 90), hair=(30, 24, 24), shirt=(200, 70, 70), pants=(60, 50, 50), top="kaos"),
    "Daeng Baso": dict(skin=(178, 126, 84), hair=(40, 34, 30), shirt=(90, 110, 160), pants=(50, 50, 60),
                       top="kemeja"),
}
for _n, _kw in _TOKOH.items():
    LOOKS.setdefault(_n, make_look(**_kw))
