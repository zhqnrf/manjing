"""Data karakter gelut dan soal wawancara."""
from sprites import make_look
from world import LOOKS

PLAYER_LOOK = make_look(skin=(214, 160, 112), hair=(28, 22, 22), shirt=(236, 236, 232),
                        pants=(42, 52, 84), style="rapi", top="kemeja")

LOOK_RATNA = LOOKS["Bu Ratna"]
LOOK_SITI = LOOKS["Bu Siti"]
LOOK_RT = LOOKS["Pak RT"]
LOOK_HRD = LOOKS["HRD"]
LOOK_IBU = LOOKS["Ibu"]

# --- karakter gelut -----------------------------------------------------
FIGHTERS = [
    {"id": "raka", "name": "Raka", "title": "Si Fresh Graduate", "look": PLAYER_LOOK,
     "hp": 100, "speed": 1.25, "punch": 6, "kick": 10, "quick": 0,
     "desc": "Seimbang. Modal ijazah dan tekad."},
    {"id": "jali", "name": "Bang Jali", "title": "Driver Ojol", "look": LOOKS["Bang Jali"],
     "hp": 92, "speed": 1.55, "punch": 5, "kick": 9, "quick": 1,
     "desc": "Paling gesit. Biasa nyalip di macet."},
    {"id": "bowo", "name": "Mas Bowo", "title": "Satpam Komplek", "look": LOOKS["Mas Bowo"],
     "hp": 118, "speed": 1.0, "punch": 8, "kick": 12, "quick": -1,
     "desc": "Lambat tapi keras. Darah tinggi."},
    {"id": "sari", "name": "Mbak Sari", "title": "Kasir Mal", "look": LOOKS["Sari"],
     "hp": 95, "speed": 1.35, "punch": 6, "kick": 10, "quick": 2,
     "desc": "Serangan cepat. \"Mau sekalian pulsanya?\""},
    {"id": "dimas", "name": "Dimas", "title": "Teman SMK", "look": LOOKS["Dimas"],
     "hp": 100, "speed": 1.3, "punch": 6, "kick": 10, "quick": 1,
     "desc": "Lincah. Jago futsal, jago nendang."},
    {"id": "ujang", "name": "Kang Ujang", "title": "Preman Bandung",
     "look": make_look(skin=(196, 140, 96), hair=(30, 24, 22), shirt=(120, 40, 40), pants=(40, 40, 50),
                       style="gondrong", top="jaket", mustache=True),
     "hp": 100, "speed": 1.2, "punch": 6, "kick": 10, "quick": 0,
     "desc": "Penguasa Gang Senggol. Gertakannya doang yang gede."},
    {"id": "codet", "name": "Bang Codet", "title": "Preman Jakarta",
     "look": make_look(skin=(165, 110, 70), hair=(20, 20, 20), shirt=(28, 28, 30), pants=(60, 40, 30),
                       hat="botak", scar=True, top="kaos"),
     "hp": 112, "speed": 1.15, "punch": 7, "kick": 11, "quick": 0,
     "desc": "Penguasa Gang Senen. Codetnya dari tawuran 1998."},
    {"id": "bogel", "name": "Cak Bogel", "title": "Preman Surabaya",
     "look": make_look(skin=(150, 100, 64), hair=(26, 22, 20), shirt=(60, 90, 60), pants=(40, 40, 40),
                       style="jabrik", top="belang", mustache=True),
     "hp": 125, "speed": 1.1, "punch": 8, "kick": 12, "quick": 0,
     "desc": "Paling kuat se-Jawa Timur. Rek, ati-ati!"},
    {"id": "dc", "name": "Debt Collector", "title": "Penagih Pinjol", "look": LOOKS["Debt Collector"],
     "hp": 115, "speed": 1.15, "punch": 7, "kick": 11, "quick": 0,
     "desc": "Jaket kulit, suara keras, tidak kenal ampun."},
    {"id": "copet", "name": "Copet Terminal", "title": "Tukang Copet",
     "look": make_look(skin=(186, 130, 90), hair=(40, 30, 26), shirt=(90, 90, 90), pants=(50, 50, 60),
                       hat="topi", hatc=(60, 60, 60), top="jaket"),
     "hp": 70, "speed": 1.4, "punch": 4, "kick": 7, "quick": 1,
     "desc": "Cepat kabur, lemah kalau dihadapi."},
]


def fighter(fid):
    for f in FIGHTERS:
        if f["id"] == fid:
            return f
    return FIGHTERS[0]


def player_fighter(st):
    f = dict(FIGHTERS[0])
    f["name"] = (st or {}).get("name") or "Yudi"
    return f


# pertanyaan wawancara: (soal, [pilihan], index_benar)
QUESTIONS = [
    ("Apa kelebihan kamu?",
     ["Saya cepat belajar dan bisa kerja sama tim.", "Saya bisa tidur 14 jam nonstop.",
      "Kelebihan berat badan, Pak."], 0),
    ("Kenapa kamu melamar di sini?",
     ["Disuruh ibu, Pak.", "Saya tertarik dengan bidang ini dan ingin berkembang di sini.",
      "Dekat sama warung bakso langganan."], 1),
    ("Di mana kamu melihat dirimu 5 tahun lagi?",
     ["Duduk di kursi Bapak.", "Masih di sini, lebih ahli dan lebih bertanggung jawab.",
      "Di Bali, healing."], 1),
    ("Kalau ada konflik dengan rekan kerja, kamu ngapain?",
     ["Ajak ngobrol baik-baik dan cari solusi bareng.", "Tantang gelut di parkiran.",
      "Bikin status galau di medsos."], 0),
    ("Berapa gaji yang kamu harapkan?",
     ["Sesuai standar dan kemampuan saya, bisa didiskusikan.", "Pokoknya 50 juta.",
      "Seikhlasnya Bapak, plus nasi bungkus."], 0),
    ("Apa kelemahan kamu?",
     ["Terlalu ganteng, Pak.", "Kadang terlalu detail, tapi saya sedang belajar atur waktu.",
      "Saya nggak punya kelemahan. Sempurna."], 1),
    ("Kamu datang telat 30 menit. Alasannya?",
     ["Maaf, saya salah perhitungan. Lain kali berangkat lebih awal.",
      "Salahin macetnya, Pak.", "Jam Bapak aja yang kecepetan."], 0),
    ("Bisa kerja di bawah tekanan?",
     ["Bisa, saya terbiasa bikin prioritas dan tetap tenang.", "Tekanan darah saya rendah, Pak.",
      "Tergantung mood."], 0),
    ("Pengalaman kerja kamu apa?",
     ["Saya pernah kerja di warung dan jadi driver ojol, belajar melayani orang.",
      "Admin grup WA keluarga.", "Main game 10 tahun."], 0),
    ("Ada yang mau kamu tanyakan ke kami?",
     ["Kapan bisa mulai cuti?", "Boleh tahu seperti apa keseharian tim di sini?",
      "Wi-Fi di sini kenceng nggak?"], 1),
    ("Kenapa kami harus menerima kamu?",
     ["Karena saya mau belajar, jujur, dan siap kerja keras.", "Karena saya sudah bayar ojol ke sini.",
      "Karena saya sudah beli baju baru."], 0),
    ("Apa yang kamu tahu tentang perusahaan kami?",
     ["Nggak tahu, Pak, makanya nanya.", "Saya sudah baca profil dan produk perusahaan ini.",
      "Logonya bagus."], 1),
]

