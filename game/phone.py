"""HP sungguhan: layar beranda dengan aplikasi (Chat, Telepon, Dompet, Misi, Peta, Galeri, Musik, Setelan).

Dibuka dengan H di dunia terbuka sejak awal permainan. Phone(scene) adalah lapisan di atas dunia:
update(inp, sfx) -> True kalau HP ditutup; draw(scr)."""
import random

import pygame

from engine import SW, SH, WHITE, GREY, CREAM, YELLOW, GREEN, RED, wrap, rupiah, font
from engine import text as _text


def text(s, msg, x, y, size, col, align="left", shadow=None):
    """Teks di layar HP: tulisan gelap di latar terang tanpa bayangan (supaya tajam)."""
    if shadow is None:
        shadow = sum(col[:3]) > 640
    return _text(s, msg, x, y, size, col, align, shadow=shadow)

PW, PH = 400, 690
X0, Y0 = (SW - PW) // 2, (SH - PH) // 2
SX, SY, SWD, SHT = X0 + 14, Y0 + 14, PW - 28, PH - 28        # layar
OUT = (12, 12, 18)

APPS = [  # id, label, warna, glyph
    ("chat", "Chat", (40, 190, 100), "chat"), ("telp", "Telepon", (60, 140, 240), "telp"),
    ("dompet", "Dompet", (250, 150, 40), "dompet"), ("misi", "Misi", (150, 100, 230), "misi"),
    ("peta", "Peta", (230, 70, 80), "peta"), ("galeri", "Galeri", (240, 110, 170), "galeri"),
    ("musik", "Musik", (30, 30, 40), "musik"), ("setelan", "Setelan", (120, 130, 150), "setelan"),
    ("hub", "Hubungan", (236, 76, 120), "hati"),
]
from sentuh import AKTIF as _SENTUH
if _SENTUH:
    APPS += [("jurnal", "Jurnal", (70, 150, 110), "jurnal"), ("kendaraan", "Kendaraan", (60, 70, 96), "motor")]
CLOCK = {0: "07:15", 1: "12:30", 2: "16:45", 3: "21:10"}
WALL = {0: ((120, 190, 250), (250, 220, 170)), 1: ((70, 150, 240), (170, 220, 250)),
        2: ((120, 70, 150), (250, 150, 90)), 3: ((14, 18, 50), (60, 50, 110))}

# ------------------------------------------------------------------ obrolan per kontak
CHAT = {
    "Ibu": [("Bu, aku sudah makan kok.", ["Alhamdulillah. Jangan telat makan ya, Nak. Lambungmu itu lemah.",
                                         "Makan apa? Jangan mi instan terus. Ibu tahu kamu.",
                                         "Syukurlah. Ibu tadi masak lodeh, keingat kamu."]),
            ("Kangen masakan Ibu.", ["Nanti kalau pulang Ibu masakin sambal teri yang banyak.",
                                     "Ibu juga kangen. Rumah sepi nggak ada yang rebutan tempe.",
                                     "Sabar ya, Nak. Doa Ibu nggak pernah putus."]),
            ("Doain aku ya, Bu.", ["Tiap habis salat Ibu sebut namamu, Nak. Tiap kali.",
                                   "Ibu doakan dimudahkan. Yang penting jujur, ya.",
                                   "Pasti, Nak. Kamu anak baik. Allah tahu itu."])],
    "Dinda": [("Gimana sekolahmu, Din?", ["Dapat 95 di ulangan IPA, Kak! Hehe.",
                                          "Capek, Kak. Tapi Dinda semangat kok!",
                                          "Bu guru nanya Kakak kerja di mana. Dinda bilang di kota besar!"]),
              ("Jagain Ibu, ya.", ["Siap, Kak! Dinda bantuin Ibu jualan tiap pulang sekolah.",
                                   "Ibu sering lihatin foto Kakak, terus senyum sendiri.",
                                   "Iya Kak. Kakak juga jaga diri ya."]),
              ("Mau oleh-oleh apa?", ["Gantungan kunci Monas! Eh, apa aja deh, Kak.",
                                      "Buku gambar sama pensil warna yang 24 warna, Kak!",
                                      "Kakak pulang aja udah jadi oleh-oleh. Eaaa."])],
    "Bayu": [("Bay, lagi apa?", ["Benerin perahu Pak Darmo. Mesinnya ngambek lagi.",
                                 "Nganter Mamak ke puskesmas. Gula darahnya turun, alhamdulillah.",
                                 "Mancing. Dapat wader tiga. Kamu nggak dapat apa-apa. Hahaha."]),
             ("Kangen kampung.", ["Pulang lah sesekali. Kursi di warung Mbok Darmi masih kosong satu.",
                                  "Sini aku kirimin suara jangkrik. Krik krik.",
                                  "Kampung juga kangen kamu, bro."]),
             ("Bakso nanti ya.", ["INGAT. Mangkok gede. Dua porsi.", "Aku tagih sampai akhirat.",
                                  "Tambah es teh. Jangan pelit."])],
    "Dimas": [("Mas, ada info kerja?", ["Cek Pusat Karir pagi-pagi, sebelum ramai. HRD suka yang datang awal.",
                                        "Bawa CV yang rapi. Fotokopi Berkah bisa bikinin.",
                                        "Kursus dulu biar skill naik. Banyak lowongan minta skill 3 ke atas."]),
              ("Makasih bantuannya, Mas.", ["Santai, bro. Dulu aku juga dibantu orang.",
                                            "Nanti kalau sukses, bantu anak kampung lain ya.",
                                            "Traktir kopi aja kapan-kapan."])],
}
STORY_CHAT = {"Ibu": "Cerita dong, Bu...", "Bayu": "Bay, cerita dong."}
GENERIC = [("Halo, apa kabar?", ["Baik! Kamu gimana di sana?", "Alhamdulillah sehat. Tumben chat, hehe.",
                                 "Baik-baik. Lagi santai nih."]),
           ("Lagi sibuk?", ["Lumayan, tapi buat kamu selalu ada waktu.", "Barusan selesai kerja. Kenapa?",
                            "Nggak kok. Ada apa?"]),
           ("Makasih ya.", ["Sama-sama!", "Santai aja.", "Iya, semangat terus ya!"])]
RANI_LINES = ["Aku lihat cincin di mal, 8 juta. Kode keras, ya.",
              "Kamu tuh baik. Tapi baik aja nggak cukup buat nikah, Sayang.",
              "Aku juga capek, tahu. Tiap hari Mama bandingin aku sama sepupuku yang udah nikah."]

# ------------------------------------------------------------------ topik tambahan (bergiliran tiap hari)
CHAT["Ibu"] += [
    ("Ibu lagi apa?", ["Lagi metik cabai di belakang rumah. Pedes-pedes, kayak omongan tetangga, hehe.",
                       "Baru pulang dari pasar. Sayur laku semua, alhamdulillah.",
                       "Lagi nyetrika seragam Dinda. Kerahnya udah tipis, Nak.",
                       "Nonton sinetron. Ibu nggak ngerti ceritanya, tapi pemerannya ganteng.",
                       "Lagi nunggu azan magrib sambil ngupas bawang."]),
    ("Ibu sehat?", ["Sehat, Nak. Cuma lutut kadang ngilu kalau hujan.",
                    "Alhamdulillah. Tensi Ibu kemarin normal, kata bidan.",
                    "Sehat. Kamu yang jaga kesehatan, jangan begadang.",
                    "Badan Ibu sehat. Hati Ibu yang kangen.",
                    "Sehat. Tadi pagi Ibu senam bareng ibu-ibu PKK, lho!"]),
    ("Aku capek, Bu.", ["Istirahat dulu, Nak. Capek itu tanda kamu sudah berusaha.",
                        "Tidur yang cukup. Besok pasti ada jalan.",
                        "Ibu juga dulu capek. Tapi lihat, kamu tumbuh jadi orang hebat.",
                        "Wudu, salat, terus tidur. Insyaallah ringan.",
                        "Kalau capek pulang aja sebentar. Ibu masakin yang hangat-hangat."]),
    ("Bapak gimana, Bu?", ["Masih begitu-begitu, Nak. Doakan saja.",
                           "Bapakmu tadi nanya kabarmu. Gengsi aja nggak mau chat sendiri.",
                           "Bapakmu benerin genteng bocor. Tumben rajin.",
                           "Sudahlah, jangan dipikir. Fokus sama kerjaanmu.",
                           "Bapak lagi di pos ronda. Semoga cuma ngopi, ya."]),
    ("Hari ini aku dapat uang.", ["Alhamdulillah! Sisihkan sedikit buat tabungan, ya.",
                                  "Jangan lupa sedekah, Nak. Rezeki itu titipan.",
                                  "Ibu bangga. Tapi jangan lupa makan yang bener.",
                                  "Disimpan baik-baik. Hidup di kota mahal.",
                                  "Wah, rezeki anak soleh. Ibu ikut senang."]),
    ("Resep sambal teri dong, Bu.", ["Teri digoreng garing dulu. Cabai, bawang, tomat diulek kasar. Jangan dihaluskan banget.",
                                     "Kuncinya terasi bakar sama gula merah sedikit. Rahasia Ibu, jangan bilang-bilang.",
                                     "Masak pakai cinta. Kalau kamu yang masak, pakai sabar.",
                                     "Ibu kirim aja deh lewat paket. Masakanmu pasti gosong."]),
]
CHAT["Dinda"] += [
    ("Din, lagi apa?", ["Ngerjain PR matematika. Logaritma itu siapa sih yang nemuin?!",
                        "Bantu Ibu bungkusin cabai. Tangan Dinda panas, Kak!",
                        "Latihan pidato buat lomba. Kakak doain Dinda menang ya!",
                        "Rebahan. Eh, maksudnya belajar sambil rebahan.",
                        "Nonton video masak. Dinda mau jadi chef, apa guru ya?"]),
    ("Udah makan, Din?", ["Udah, Kak! Ibu masak sayur asem.", "Belum, nunggu Ibu pulang dari pasar.",
                          "Udah dong. Tempe tiga potong. Rekor!", "Udah, tapi masih lapar. Masa pertumbuhan, Kak."]),
    ("Cita-citamu apa, Din?", ["Guru! Biar bisa ngajarin anak-anak kampung kayak Kakak dulu ngajarin Dinda.",
                               "Dokter. Biar Ibu nggak usah antre lama di puskesmas.",
                               "Pokoknya yang bisa bikin Ibu bangga. Kayak Kakak.",
                               "Pengen kuliah di kota kayak Kakak merantau. Tapi jangan bilang Ibu dulu, ya."]),
    ("Ada yang nakal di sekolah?", ["Ada, Kak. Tapi Dinda cuekin. Kata Kakak, nggak usah dibalas.",
                                    "Nggak ada. Dinda kan ketua kelas sekarang, hehe.",
                                    "Ada yang ngejek sandal Dinda. Biarin, yang penting nilai Dinda bagus.",
                                    "Kalau ada, Dinda laporin ke Kakak. Kakak kan jago gelut sekarang."]),
    ("Kakak bangga sama kamu.", ["Ih Kakak, Dinda jadi malu. Tapi makasih ya. Dinda juga bangga sama Kakak!",
                                 "Dinda simpen chat ini. Buat dibaca kalau lagi sedih.",
                                 "Hehe. Dinda janji nggak bikin Kakak kecewa.",
                                 "Kakak juga keren! Nanti Dinda ceritain ke temen-temen."]),
    ("Ibu lagi apa, Din?", ["Ibu tidur, Kak. Capek abis jualan dari subuh.",
                            "Lagi ngobrol sama Bu RT di teras. Ngomongin harga cabai naik.",
                            "Ibu lagi lihatin foto Kakak, terus pura-pura ngucek mata.",
                            "Masak buat besok. Katanya mau bikin kue buat arisan."]),
]
CHAT["Bayu"] += [
    ("Kampung rame nggak?", ["Rame! Ada dangdutan di balai desa. Pak Kades nyanyi, suaranya fals.",
                             "Sepi. Anak muda pada merantau kayak kamu.",
                             "Lagi musim layangan. Langit penuh warna, keren banget.",
                             "Ada kambing Pak Darmo lepas, sekampung ngejar. Kocak."]),
    ("Gimana kerjaanmu, Bay?", ["Lumayan, bro. Nelayan itu capek tapi tenang.",
                                "Bantu Pak Darmo di sawah. Panen kali ini bagus.",
                                "Lagi belajar bengkel. Tanganku hitam semua, tapi seru.",
                                "Masih nyari, bro. Kalau di kota ada info, kabarin ya."]),
    ("Inget waktu kita kecil?", ["Inget lah! Kamu nyemplung ke kali gara-gara rebutan layangan.",
                                 "Yang kita dikejar angsa Mbok Darmi? Sampai sekarang aku trauma.",
                                 "Nyolong mangga Pak Haji terus ketahuan. Dihukum nyapu masjid seminggu.",
                                 "Main bola pakai sandal jepit sebagai gawang. Masa paling bahagia."]),
    ("Udah punya pacar, Bay?", ["Belum. Cewek kampung pada nunggu cowok kota. Kayak kamu, hahaha.",
                                "Ada yang aku taksir. Anaknya Bu Lurah. Doain ya, bro.",
                                "Pacarku perahu. Setia, nggak minta skincare.",
                                "Jangan tanya itu. Sakit, bro."]),
    ("Doain aku sukses, Bay.", ["Pasti, bro. Kamu harapan kampung ini.",
                                "Sukses itu pasti. Tinggal sabar sama jangan sombong.",
                                "Doain. Tapi ingat bakso, ya. Itu syarat.",
                                "Kamu udah sukses di mataku, bro. Berani merantau aja udah hebat."]),
]
CHAT["Dimas"] += [
    ("Mas, tips hemat di kota?", ["Masak sendiri. Beli rice cooker kecil, nasi sekali masak buat dua hari.",
                                  "Tidur di masjid kalau terpaksa, tapi jaga sopan. Mandinya juga bisa di sana.",
                                  "Jangan sering jajan kopi kekinian. Mahalnya kayak cicilan motor.",
                                  "Jalan kaki atau naik kereta. Ojek online boros kalau tiap hari."]),
    ("Mas, gelut itu perlu nggak?", ["Perlu buat jaga diri, bro. Tapi jangan cari ribut.",
                                     "Latihan sama aku di Alun-Alun. Tangkis dulu, baru balas.",
                                     "Preman Gang Senggol itu cuma berani malam. Hindari kalau bisa.",
                                     "Reputasi naik kalau menang. Tapi badan juga yang remuk, hehe."]),
    ("Mas, kerja enak di mana?", ["Bank gajinya mantap, tapi syaratnya tinggi.",
                                  "Barista enak, bisa belajar ngobrol sama orang.",
                                  "Gudang capek tapi syaratnya ringan. Cocok buat awal.",
                                  "Kalimantan gajinya gede, bro. Tambang sama sawit. Tapi jauh dari keluarga."]),
    ("Mas, beli motor worth it?", ["Worth it, bro. Hemat waktu, narik ojol juga lebih untung.",
                                   "Kalau tabungan cukup, ambil. Tapi jangan nyicil di pinjol!",
                                   "Motor bekas Bang Jali bagus-bagus, aku jamin.",
                                   "Mobil keren, tapi bensinnya bikin nangis."]),
    ("Mas, kangen kampung nggak?", ["Kangen, bro. Tiap Lebaran aku yang paling semangat mudik.",
                                    "Kangen sambal Ibuku. Di kota nggak ada yang nyamain.",
                                    "Kangen. Tapi aku janji pulang bawa sukses, bukan bawa utang.",
                                    "Kadang. Terus aku telepon Ibu, abis itu semangat lagi."]),
]
GENERIC += [
    ("Lagi di mana?", ["Di rumah aja. Kamu?", "Lagi di jalan, nanti aku kabarin.", "Di warung, ngopi bentar."]),
    ("Udah makan?", ["Udah dong. Kamu jangan lupa makan.", "Belum nih, bentar lagi.", "Lagi makan, hehe."]),
    ("Semangat ya!", ["Kamu juga semangat!", "Makasih, butuh banget kalimat itu hari ini.", "Siap! Semangat bareng!"]),
]
RANI_LINES += ["Temenku dilamar pakai mobil hias. Kamu kapan, Sayang?",
               "Aku pengen liburan ke Bali. Kamu yang bayarin, ya?",
               "Mama nanya lagi soal mahar. Aku bingung jawabnya.",
               "Kamu kok jarang telepon? Sibuk banget sama keluargamu, ya.",
               "Aku sayang kamu. Tapi aku juga butuh kepastian.",
               "Story-ku sepi. Temen-temen pada posting sama pacarnya. Kita kapan?"]
RANI_LINES_COWO = ["Motornya Dimas udah pakai knalpot racing. Punyaku kapan, Sayang?",
                   "Beliin rokok dong, sebungkus aja. Nanti aku ganti.",
                   "Aku mau ganti velg. Kamu kan gajinya lumayan.",
                   "Malam ini nongkrong sama anak-anak motor. Transferin bensin, ya.",
                   "Kamu kok jarang telepon? Sibuk banget sama keluargamu, ya.",
                   "Aku sayang kamu. Tapi temen-temenku bilang kamu pelit."]
LARAS_RANDOM = ["Hari ini kedai ramai! Ada pesanan 50 kotak buat arisan.",
                "Aku baca pesanmu sambil senyum-senyum sendiri, lho.",
                "Nggak apa-apa nggak punya banyak uang. Yang penting jujur dan mau berjuang.",
                "Aku coba resep bolu pandan baru. Kamu harus jadi pencicip pertama!",
                "Tadi ada anak kecil beli kue pakai uang receh. Aku kasih bonus satu.",
                "Jangan lupa makan siang. Kerja boleh capek, tapi jangan sakit.",
                "Hujan di sini. Enaknya ngeteh sambil denger kamu cerita.",
                "Ibuku nanya, 'Yang sering ke kedai itu siapa?' Aku jawab apa, ya? Hehe.",
                "Aku bangga sama kamu. Nggak semua orang kuat nanggung kayak kamu.",
                "Kedai tutup lebih awal. Mau jalan sore?"]
DAILY_TOPICS = 4                     # banyak topik yang tampil per hari (bergiliran)


# topik yang hanya masuk akal saat merantau (jauh dari rumah)
RANTAU_ONLY = {"Kangen masakan Ibu.", "Mau oleh-oleh apa?", "Jagain Ibu, ya.", "Ibu lagi apa, Din?", "Ibu lagi apa?",
               "Kangen kampung.", "Kampung rame nggak?", "Mas, kangen kampung nggak?"}
BAPAK_PERGI = ["Bapakmu masih di rumah Pakde, Nak. Ibu belum mau jemput. Biar dia mikir dulu.",
               "Kata Pakde, Bapakmu sekarang ikut kerja bangunan. Semoga beneran.",
               "Ibu nggak tahu, Nak. Sudah lama Bapak nggak pulang."]
BAPAK_BERUBAH = ["Bapakmu sekarang rajin, Nak. Subuh sudah berangkat kerja bangunan sama Pakde.",
                 "Tadi Bapak bawain Ibu martabak. Pakai uang gajinya sendiri, katanya. Ibu sampai nangis.",
                 "Bapak sudah nggak pegang HP judi itu lagi. Alhamdulillah, Nak."]


AJAK_DUGEM = "Dugem yuk malam ini? Aku traktir."
AJAK_BALAS = ["Seriusss?! AYOK! Jemput aku jam 10 ya, Sayang! Aku dandan dulu!",
              "Ih tumben! Mau mau mau! Neon 99 ya, temen-temenku juga ke sana!"]
AJAK_BALAS_COWO = ["Seriusss?! Gas! Jemput aku jam 10 ya, Yang! Aku ganti baju dulu!",
                   "Wih tumben! Gas lah! Neon 99 ya, anak-anak tongkrongan juga ke sana!"]


def bapak_reply(st):
    f = st["flags"]
    if f.get("bapak_berubah"):
        return random.choice(BAPAK_BERUBAH)
    if f.get("bapak_pergi"):
        return random.choice(BAPAK_PERGI)
    return None


def topics(who, day, pool, st=None):
    """Pilih beberapa topik per hari secara bergiliran supaya obrolan tidak monoton."""
    if st is not None and st.get("city") == "desa":
        pool = [t for t in pool if t[0] not in RANTAU_ONLY] or pool
    if len(pool) <= DAILY_TOPICS:
        return [a for a, _ in pool]
    rng = random.Random(f"{who}-{day}")
    return [a for a, _ in rng.sample(pool, DAILY_TOPICS)]


BASE_REL = {"ibu": 70, "dinda": 65, "bayu": 55, "dimas": 35}


def bump(st, key, n, why="umum"):
    """Naikkan keakraban (sekali per hari per alasan)."""
    import saga
    f = st["flags"]
    tag = f"akrab_{key}_{why}_{st['day']}"
    if f.get(tag):
        return
    f[tag] = True
    r_ = saga.rel(st)
    r_[key] = min(100, r_.get(key, BASE_REL.get(key, 40)) + n)


def contacts(st):
    f = st["flags"]
    mq = st.get("mq", 0)
    out = ["Ibu", "Dinda"]
    if f.get("bayu_met"):
        out.append("Bayu")
    if mq >= 3:
        out.append("Dimas")
    if mq in (9, 10) or any(m[1] == "Rani" for m in st.get("phone", [])):
        out.append("Rani")
    if mq >= 12:
        out.append("Laras")
    for m in st.get("phone", []):                     # pengirim pesan lain
        if m[1] not in out:
            out.append(m[1])
    return out


def thread(st, who):
    """Pesan masuk (st['phone']) + obrolan dua arah (st['chat']) untuk satu kontak, urut waktu."""
    items = [(m[0], i * 2, False, m[2]) for i, m in enumerate(st.get("phone", [])) if m[1] == who]
    for j, (day, mine, txt) in enumerate(st.get("chat", {}).get(who, [])):
        items.append((day, 10000 + j, mine, txt))
    items.sort(key=lambda it: (it[0], it[1]))
    return [(mine, txt, day) for day, _, mine, txt in items]


def unread(st):
    return max(0, len(st.get("phone", [])) - st.get("phone_seen", 0))


# ------------------------------------------------------------------ ikon aplikasi
def glyph(s, kind, r):
    c = (255, 255, 255)
    cx, cy = r.center
    if kind == "jurnal":                                   # buku catatan
        pygame.draw.rect(s, c, (cx - 16, cy - 20, 32, 40), border_radius=4)
        pygame.draw.rect(s, (70, 150, 110), (cx - 16, cy - 20, 6, 40))
        for k in range(3):
            pygame.draw.line(s, (70, 150, 110), (cx - 4, cy - 10 + k * 9), (cx + 10, cy - 10 + k * 9), 3)
        return
    if kind == "motor":                                    # motor
        pygame.draw.circle(s, c, (cx - 14, cy + 10), 9, 4)
        pygame.draw.circle(s, c, (cx + 14, cy + 10), 9, 4)
        pygame.draw.polygon(s, c, [(cx - 12, cy + 4), (cx - 2, cy - 8), (cx + 12, cy - 8), (cx + 16, cy + 6), (cx, cy + 6)])
        pygame.draw.line(s, c, (cx + 8, cy - 8), (cx + 4, cy - 18), 4)
        return
    if kind == "chat":
        pygame.draw.ellipse(s, c, (cx - 18, cy - 14, 36, 26))
        pygame.draw.polygon(s, c, [(cx - 10, cy + 8), (cx - 16, cy + 18), (cx - 2, cy + 10)])
    elif kind == "telp":
        pygame.draw.arc(s, c, (cx - 16, cy - 18, 32, 36), 2.2, 4.9, 8)
        pygame.draw.circle(s, c, (cx - 6, cy - 15), 6)
        pygame.draw.circle(s, c, (cx + 3, cy + 15), 6)
    elif kind == "dompet":
        pygame.draw.rect(s, c, (cx - 18, cy - 12, 36, 26), border_radius=6)
        pygame.draw.rect(s, (250, 150, 40), (cx + 4, cy - 4, 14, 10), border_radius=4)
        pygame.draw.circle(s, c, (cx + 10, cy + 1), 2)
    elif kind == "misi":
        pygame.draw.rect(s, c, (cx - 15, cy - 18, 30, 36), border_radius=5)
        for k in range(3):
            pygame.draw.line(s, (150, 100, 230), (cx - 8, cy - 8 + k * 9), (cx + 9, cy - 8 + k * 9), 3)
    elif kind == "peta":
        pygame.draw.circle(s, c, (cx, cy - 6), 12)
        pygame.draw.polygon(s, c, [(cx - 11, cy - 1), (cx + 11, cy - 1), (cx, cy + 18)])
        pygame.draw.circle(s, (230, 70, 80), (cx, cy - 6), 5)
    elif kind == "galeri":
        pygame.draw.rect(s, c, (cx - 18, cy - 14, 36, 28), border_radius=5)
        pygame.draw.polygon(s, (240, 110, 170), [(cx - 14, cy + 10), (cx - 3, cy - 4), (cx + 5, cy + 6),
                                                 (cx + 9, cy + 1), (cx + 15, cy + 10)])
        pygame.draw.circle(s, (250, 210, 90), (cx + 8, cy - 6), 4)
    elif kind == "musik":
        pygame.draw.ellipse(s, (255, 90, 120), (cx - 14, cy + 4, 12, 10))
        pygame.draw.ellipse(s, (90, 200, 255), (cx + 4, cy + 1, 12, 10))
        pygame.draw.line(s, c, (cx - 3, cy + 9), (cx - 3, cy - 14), 3)
        pygame.draw.line(s, c, (cx + 15, cy + 6), (cx + 15, cy - 17), 3)
        pygame.draw.line(s, c, (cx - 3, cy - 14), (cx + 15, cy - 17), 5)
    elif kind == "hati":
        pygame.draw.circle(s, c, (cx - 8, cy - 4), 10)
        pygame.draw.circle(s, c, (cx + 8, cy - 4), 10)
        pygame.draw.polygon(s, c, [(cx - 17, cy), (cx + 17, cy), (cx, cy + 18)])
    elif kind == "setelan":
        pygame.draw.circle(s, c, (cx, cy), 15)
        for k in range(8):
            import math
            a = k * math.pi / 4
            pygame.draw.circle(s, c, (int(cx + math.cos(a) * 16), int(cy + math.sin(a) * 16)), 5)
        pygame.draw.circle(s, (120, 130, 150), (cx, cy), 7)


_icons = {}


def icon(kind, col):
    key = (kind, col)
    if key not in _icons:
        s = pygame.Surface((64, 64), pygame.SRCALPHA)
        top = tuple(min(255, v + 40) for v in col)
        for y in range(64):
            k = y / 63
            pygame.draw.line(s, tuple(int(top[i] + (col[i] - top[i]) * k) for i in range(3)), (0, y), (63, y))
        m = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), (0, 0, 64, 64), border_radius=16)
        s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        glyph(s, kind, pygame.Rect(0, 0, 64, 64))
        _icons[key] = s
    return _icons[key]


_av = {}


def avatar(name, size=44):
    key = (name, size)
    if key not in _av:
        import portrait
        img = portrait.get(name, "senyum")
        img = pygame.transform.smoothscale(img, (size, size))
        m = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(m, (255, 255, 255, 255), (size // 2, size // 2), size // 2)
        out = img.convert_alpha() if pygame.display.get_surface() else img
        out = out.copy()
        out.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        _av[key] = out
    return _av[key]


# ------------------------------------------------------------------ HP
class Phone:
    def __init__(self, scene):
        self.scene = scene
        self.st = scene.st
        self.app = None           # None = beranda
        self.i = 0                # pilihan di beranda / daftar
        self.t = 0
        self.open_t = 0
        self.closing = 0
        self.who = None           # kontak chat yang dibuka
        self.compose = None       # indeks pilihan balasan (None = tidak sedang menulis)
        self.typing = 0           # hitung mundur "sedang mengetik..."
        self.pending = None       # (kontak, balasan)
        self.after = None         # aksi setelah HP ditutup
        self.queue = []           # gelembung cerita yang menunggu dikirim: (kontak, mine, teks)
        self.toast = None
        scene.sfx.play("page")

    # ------------------------------------------------------------ aksi
    def close(self, after=None):
        if not self.closing:
            self.closing = 1
            self.after = after
            self.scene.sfx.play("back")

    def items(self):
        """Isi daftar aplikasi yang sedang dibuka: list (label, nilai, aktif)."""
        st = self.st
        if self.app == "chat" and self.who is None:
            return [(c, c, True) for c in contacts(st)]
        if self.app == "telp":
            out = [("Ibu", "Ibu", True), ("Dinda", "Dinda", True)]
            if st["flags"].get("bayu_met"):
                out.append(("Bayu", "Bayu", True))
            return out
        if self.app == "dompet":
            import saga
            m = saga.hp_menu(self.scene)
            self._dompet_menu = m
            return [(lab, v, en) for lab, v, en in m.options if v not in ("telepon", "rani", "laras", "no")]
        if self.app == "musik":
            from engine import TRACKS
            return [("Otomatis (ikut tempat)", "auto", True)] + [(t, k, True) for k, t in TRACKS]
        return []

    def update(self, inp, sfx):
        self.t += 1
        self.open_t = min(14, self.open_t + 1)
        if self.toast:
            self.toast[1] -= 1
            if self.toast[1] <= 0:
                self.toast = None
        if self.closing:
            self.closing += 1
            if self.closing > 10:
                if self.after:
                    self.after()
                return True
            return False
        if self.typing:
            self.typing -= 1
            if self.typing == 0 and self.pending:
                who, rep = self.pending
                self.pending = None
                self.st.setdefault("chat", {}).setdefault(who, []).append([self.st["day"], False, rep])
                sfx.play("blip")
                if getattr(self, "lanjut", None):          # balasan ajakan dugem: HP ditutup, langsung berangkat
                    self.close(after=self.lanjut)
                    self.lanjut = None
        elif self.queue:
            who, mine, txt = self.queue.pop(0)
            if mine is False:
                self.pending = (who, txt)
                self.typing = max(30, min(80, len(txt)))
            else:
                self.st.setdefault("chat", {}).setdefault(who, []).append([self.st["day"], mine, txt])
                self.typing = 26 if mine else 14
                sfx.play("select" if mine else "page")
        up = inp.p(pygame.K_UP, pygame.K_w)
        down = inp.p(pygame.K_DOWN, pygame.K_s)
        left = inp.p(pygame.K_LEFT, pygame.K_a)
        right = inp.p(pygame.K_RIGHT, pygame.K_d)
        ok = inp.p(pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_KP_ENTER)
        back = inp.p(pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_q)
        clicks = getattr(inp, "clicks", [])
        if inp.p(pygame.K_h) or any(not pygame.Rect(X0, Y0, PW, PH).collidepoint(c) for c in clicks):
            self.close()
            return False
        # ---- beranda
        if self.app is None:
            n = len(APPS)
            if left or right or up or down:
                self.i = (self.i + (1 if right else -1 if left else 4 if down else -4)) % n
                sfx.play("move")
            elif ok:
                self.open_app(APPS[self.i][0])
            elif back:
                self.close()
            return False
        # ---- obrolan terbuka
        if self.app == "chat" and self.who is not None:
            opts = self.reply_opts()
            if self.compose is not None:
                if up or down:
                    self.compose = (self.compose + (1 if down else -1)) % len(opts)
                    sfx.play("move")
                elif ok and opts:
                    self.send(opts[self.compose])
                    self.compose = None
                elif back:
                    self.compose = None
                    sfx.play("back")
                return False
            if ok and not self.typing and not self.queue:
                if opts:
                    self.compose = 0
                    sfx.play("select")
                else:
                    sfx.play("bad")
                    self.toast = ["Belum ada yang bisa dibalas.", 90]
            elif back:
                self.who = None
                sfx.play("back")
            return False
        # ---- aplikasi berupa daftar
        rows = self.items()
        if rows:
            if up or down:
                self.i = (self.i + (1 if down else -1)) % len(rows)
                sfx.play("move")
            elif ok:
                lab, v, en = rows[self.i]
                if not en:
                    sfx.play("bad")
                else:
                    self.pick(v)
                    return False
        if back:
            self.app = None
            self.i = [a[0] for a in APPS].index(self._last_app) if getattr(self, "_last_app", None) else 0
            sfx.play("back")
        return False

    def open_app(self, app):
        sc = self.scene
        sfx = sc.sfx
        sfx.play("select")
        self._last_app = app
        if app == "peta":
            import island
            self.close(lambda: setattr(sc, "bigmap", island.BigIslandMap(sc)))
            return
        if app == "jurnal":
            self.close(lambda: setattr(sc, "journal", 0))
            return
        if app == "kendaraan":
            if hasattr(sc, "toggle_ride"):
                self.close(sc.toggle_ride)
            else:
                self.close()
            return
        if app == "setelan":
            from scenes import SettingsScene
            from city import CityScene
            from engine import save_game
            save_game(self.st)
            g = sc.game
            self.close(lambda: g.change(SettingsScene(g, back=lambda: g.change(CityScene(g)))))
            return
        self.app = app
        self.i = 0
        self.who = None
        if app == "chat":
            self.st["phone_seen"] = len(self.st.get("phone", []))

    def pick(self, v):
        sc = self.scene
        st = self.st
        if self.app == "chat":
            self.who = v
            self.compose = None
            sc.sfx.play("select")
        elif self.app == "telp":
            self.close(lambda: self.call(v))
        elif self.app == "dompet":
            m = self._dompet_menu
            self.close(lambda: m.on_pick(v))
        elif self.app == "musik":
            sc.game.settings["lagu"] = v
            sc.game.apply_settings()
            from engine import save_settings
            save_settings(sc.game.settings)
            sc.sfx.play("toggle")

    def story_chat(self, who):
        """Obrolan cerita (yang biasanya tatap muka) dikirim sebagai deretan gelembung chat."""
        st = self.st
        import story
        import gender
        if who == "Ibu":
            import ibu
            raw = ibu.talk(st)
        else:
            import teman
            raw = teman.talk(st)
        me = st.get("name")
        them = gender.tx(who)
        for w_, m in story.lines(st, raw):
            if not m:
                continue
            if w_ == me:
                self.queue.append((who, True, m))
            elif w_ == "":
                self.queue.append((who, None, m))
            elif w_ == them:
                self.queue.append((who, False, m))
            else:
                self.queue.append((who, False, f"{w_}: {m}"))

    def call(self, who):
        sc = self.scene
        st = self.st
        ring = [("", "Tuut... tuut...")]
        if who == "Ibu":
            import ibu
            sc.say(ring + [("Ibu", "Halo? Assalamualaikum, Nak?")] + ibu.talk(st))
        elif who == "Bayu":
            import teman
            sc.say(ring + [("Bayu", "[ketawa]Halo! Tumben nelpon. Kangen ya?")] + teman.talk(st))
        else:
            sc.say(ring + [("Dinda", "[ketawa]Kakaaak! Dinda lagi belajar nih. Kakak kapan pulang?"),
                           ("{N}", "[senyum]Secepatnya, Din. Rajin belajar, ya."),
                           ("Dinda", "[senyum]Siap! Dinda sayang Kakak!")])

    def reply_opts(self):
        st = self.st
        f = st["flags"]
        who = self.who
        day = str(st["day"])
        if who in STORY_CHAT:
            return [STORY_CHAT[who]] + topics(who, day, CHAT.get(who, GENERIC), st)
        if who in CHAT:
            return topics(who, day, CHAT[who], st)
        import saga
        ajak = [AJAK_DUGEM] if who == "Rani" and saga.bisa_ajak_dugem(st) else []
        if who == "Rani" and st.get("mq", 0) in (9, 10) and not f.get("chat_rani_" + day):
            return ajak + ["Lagi apa, Sayang?", "Aku kangen kamu."] + topics(who, day, GENERIC)[:2]
        if ajak:
            return ajak + topics(who, day, GENERIC)
        if who == "Laras" and st.get("mq", 0) >= 12 and not f.get("chat_laras_" + day):
            return ["Kedai ramai hari ini?", "Semangat ya, Laras."] + topics(who, day, GENERIC)[:2]
        return topics(who, day, GENERIC)          # siapa pun bisa diajak ngobrol duluan

    def send(self, msg):
        st = self.st
        f = st["flags"]
        who = self.who
        day = str(st["day"])
        st.setdefault("chat", {}).setdefault(who, []).append([st["day"], True, msg])
        self.scene.sfx.play("select")
        if STORY_CHAT.get(who) == msg:
            self.story_chat(who)
            return
        if msg == AJAK_DUGEM and who == "Rani":
            import saga
            import gender
            st["flags"]["dugem_ajak_day"] = st["day"]
            self.pending = (who, random.choice(AJAK_BALAS_COWO if gender.is_p(st) else AJAK_BALAS))
            self.typing = 60
            sc = self.scene
            self.lanjut = lambda: saga.ajak_dugem(sc)
            return
        reply = None
        generic = dict(GENERIC)
        if who not in CHAT and msg in generic:
            reply = random.choice(generic[msg])
        elif who in CHAT:
            pool = dict(CHAT[who])[msg]
            reply = random.choice(pool)
            if msg == "Bapak gimana, Bu?":
                reply = bapak_reply(st) or reply
            bump(st, who.lower(), 3, "chat")
            if who in ("Ibu", "Dinda") and f.get("chat_energi") != day:
                f["chat_energi"] = day
                st["energy"] = min(100, st["energy"] + 5)
                self.toast = ["Hati hangat. Energi +5", 120]
        elif who == "Rani":
            import saga
            f["chat_rani_" + day] = True
            r_ = saga.rel(st)
            r_["rani"] = r_.get("rani", 45) + 2
            import gender
            reply = random.choice(RANI_LINES_COWO if gender.is_p(st) else RANI_LINES)
        elif who == "Laras":
            import saga
            f["chat_laras_" + day] = True
            k = f.get("laras_chat_n", 0)
            f["laras_chat_n"] = k + 1
            r_ = saga.rel(st)
            r_["laras"] = min(100, r_.get("laras", 0) + 6)
            reply = saga.LARAS_CHAT[k] if k < len(saga.LARAS_CHAT) else random.choice(LARAS_RANDOM)
            self.toast = ["Hati Laras +6", 120]
            sc = self.scene
            self.after = lambda: saga.check_progress(sc)
        if reply:
            self.pending = (who, reply)
            self.typing = 70

    # ------------------------------------------------------------ gambar
    def draw(self, scr):
        k = self.open_t / 14
        if self.closing:
            k = max(0.0, 1 - self.closing / 10)
        ease = 1 - (1 - k) ** 3
        dy = int((1 - ease) * (PH + 40))
        dim = pygame.Surface((SW, SH), pygame.SRCALPHA)
        dim.fill((0, 0, 0, int(70 * ease)))
        scr.blit(dim, (0, 0))
        surf = pygame.Surface((PW, PH), pygame.SRCALPHA)
        self.draw_body(surf)
        scr.blit(surf, (X0, Y0 + dy))
        self.keychain(scr, X0 + PW - 14, Y0 + dy + 96)

    def keychain(self, scr, ax, ay):
        """Gantungan manik-manik (buatan Dinda) yang berayun di sisi HP."""
        import math
        swing = math.sin(self.t / 18) * 0.22 + math.exp(-self.open_t / 6) * 0.5
        ang = 0.12 + swing
        pygame.draw.circle(scr, (40, 40, 48), (ax, ay), 6, 3)                        # lubang tali
        pts = [(ax, ay)]
        cols = [(230, 70, 70), (250, 170, 50), (250, 230, 80), (90, 190, 100), (70, 150, 230), (160, 100, 210)]
        x, y = ax, ay
        for k in range(8):
            x += math.sin(ang) * 11
            y += math.cos(ang) * 11
            pts.append((x, y))
        pygame.draw.lines(scr, (60, 46, 40), False, pts, 2)
        for k, (bx, by) in enumerate(pts[2:8]):
            c = cols[k % len(cols)]
            pygame.draw.circle(scr, (30, 22, 28), (int(bx), int(by)), 7)
            pygame.draw.circle(scr, c, (int(bx), int(by)), 6)
            pygame.draw.circle(scr, tuple(min(255, v + 80) for v in c), (int(bx) - 2, int(by) - 2), 2)
        tx, ty = pts[-1]
        tx += math.sin(ang) * 14
        ty += math.cos(ang) * 14
        pygame.draw.line(scr, (60, 46, 40), pts[-1], (tx, ty), 2)
        pygame.draw.circle(scr, (30, 22, 28), (int(tx), int(ty) + 12), 16)          # liontin huruf D
        pygame.draw.circle(scr, (250, 246, 230), (int(tx), int(ty) + 12), 14)
        pygame.draw.circle(scr, (240, 110, 150), (int(tx), int(ty) + 12), 14, 3)
        text(scr, "D", int(tx), int(ty) + 1, 24, (200, 60, 90), "center", shadow=False)

    def draw_body(self, s):
        # bodi & bingkai
        pygame.draw.rect(s, (0, 0, 0, 90), (8, 12, PW - 8, PH - 8), border_radius=52)
        pygame.draw.rect(s, (40, 42, 52), (0, 0, PW - 6, PH - 6), border_radius=52)
        pygame.draw.rect(s, (90, 94, 110), (0, 0, PW - 6, PH - 6), 3, border_radius=52)
        pygame.draw.rect(s, (40, 42, 52), (PW - 8, 140, 6, 70), border_radius=3)        # tombol samping
        pygame.draw.rect(s, (40, 42, 52), (PW - 8, 230, 6, 40), border_radius=3)
        scr = pygame.Surface((SWD - 6, SHT - 6), pygame.SRCALPHA)
        self.draw_screen(scr)
        m = pygame.Surface(scr.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), (0, 0, *scr.get_size()), border_radius=40)
        scr.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        s.blit(scr, (14, 14))
        # kamera berlubang
        pygame.draw.circle(s, (8, 8, 12), ((PW - 6) // 2, 34), 8)
        pygame.draw.circle(s, (40, 50, 80), ((PW - 6) // 2 - 2, 32), 3)

    def draw_screen(self, s):
        st = self.st
        w, h = s.get_size()
        slot = st.get("slot", 0)
        top, bot = WALL.get(slot, WALL[0])
        if self.app is None:
            for y in range(h):
                kk = y / h
                pygame.draw.line(s, tuple(int(top[i] + (bot[i] - top[i]) * kk) for i in range(3)), (0, y), (w, y))
            # bukit kecil di wallpaper
            pygame.draw.ellipse(s, tuple(max(0, v - 60) for v in bot), (-80, h - 260, 300, 200))
            pygame.draw.ellipse(s, tuple(max(0, v - 90) for v in bot), (120, h - 240, 340, 220))
        else:
            s.fill((244, 245, 250))
        self.status_bar(s, light=self.app is None or slot == 3)
        if self.app is None:
            self.home(s)
        elif self.app == "chat":
            self.chat(s)
        else:
            self.list_app(s)
        # garis beranda
        pygame.draw.rect(s, (255, 255, 255) if self.app is None else (60, 60, 70), (w // 2 - 60, h - 14, 120, 5),
                         border_radius=3)
        if self.toast:
            tw = font(22).size(self.toast[0])[0] + 30
            pygame.draw.rect(s, (30, 30, 40), (w // 2 - tw // 2, h - 80, tw, 36), border_radius=18)
            text(s, self.toast[0], w // 2, h - 74, 22, WHITE, "center")

    def status_bar(self, s, light=True):
        st = self.st
        col = (255, 255, 255) if light else (30, 30, 40)
        w = s.get_width()
        text(s, CLOCK.get(st.get("slot", 0), "07:15"), 26, 14, 22, col)
        for k in range(4):                         # sinyal
            hgt = 4 + k * 3
            pygame.draw.rect(s, col, (w - 104 + k * 6, 30 - hgt, 4, hgt))
        e = st.get("energy", 100)
        pygame.draw.rect(s, col, (w - 70, 18, 32, 14), 2, border_radius=4)
        pygame.draw.rect(s, col, (w - 37, 22, 3, 6))
        fill = (90, 220, 110) if e > 30 else (240, 80, 70)
        pygame.draw.rect(s, fill, (w - 67, 21, int(26 * e / 100), 8), border_radius=2)

    def home(self, s):
        st = self.st
        w, h = s.get_size()
        import world
        text(s, CLOCK.get(st.get("slot", 0), "07:15"), w // 2, 70, 80, WHITE, "center")
        city = world.CITIES.get(st.get("city"), {}).get("name", "")
        # tanggal di pil gelap supaya terbaca di wallpaper terang
        lab = f"Hari ke-{st.get('day', 1)}  •  {city}"
        lw = font(22).size(lab)[0] + 28
        pill = pygame.Surface((lw, 32), pygame.SRCALPHA)
        pygame.draw.rect(pill, (10, 14, 30, 130), (0, 0, lw, 32), border_radius=16)
        s.blit(pill, (w // 2 - lw // 2, 152))
        text(s, lab, w // 2, 157, 22, WHITE, "center", shadow=False)
        # kartu ringkas: saldo & tujuan (kaca gelap, teks besar & kontras)
        import story
        try:
            goal = story.objective(st)
        except Exception:
            goal = ""
        goal = goal if isinstance(goal, str) else (goal[2] if goal and len(goal) > 2 else "")
        glines = wrap(goal or "-", 19, w - 84)[:3]
        ch = 70 + len(glines) * 22
        card = pygame.Surface((w - 36, ch), pygame.SRCALPHA)
        pygame.draw.rect(card, (12, 16, 34, 175), (0, 0, w - 36, ch), border_radius=18)
        pygame.draw.rect(card, (255, 255, 255, 60), (0, 0, w - 36, ch), 2, border_radius=18)
        s.blit(card, (18, 198))
        text(s, "SALDO", 36, 210, 15, (170, 180, 210), shadow=False)
        text(s, rupiah(st["money"]), 36, 226, 28, (120, 230, 150), shadow=False)
        pygame.draw.line(s, (255, 255, 255, 40), (36, 262), (w - 36, 262))
        for k, line in enumerate(glines):
            text(s, line, 36, 268 + k * 22, 19, (255, 236, 170), shadow=False)
        # ikon aplikasi
        gx, gy = 22, h - 326
        cell = (w - 44) // 4
        badge = unread(st)
        for idx, (aid, label, col, gl) in enumerate(APPS):
            cx = gx + (idx % 4) * cell + cell // 2
            cy = gy + (idx // 4) * 92
            sel = idx == self.i
            ic = icon(gl, col)
            if sel:
                bob = int(abs(((self.t // 2) % 12) - 6) / 2)
                pygame.draw.rect(s, (255, 255, 255), (cx - 38, cy - 6 - bob, 76, 76), 3, border_radius=20)
                s.blit(ic, (cx - 32, cy - bob))
            else:
                s.blit(ic, (cx - 32, cy))
            text(s, label, cx, cy + 70, 20, WHITE, "center")
            if aid == "chat" and badge:
                pygame.draw.circle(s, (240, 60, 60), (cx + 28, cy + 4), 12)
                text(s, str(min(9, badge)), cx + 28, cy - 5, 20, WHITE, "center")
        self.hint(s, "Panah: pilih   Enter: buka   Esc/H: tutup")

    def back_button(self, s, cx, cy):
        """Tombol kembali bulat: lingkaran transparan + chevron tebal."""
        b = pygame.Surface((44, 44), pygame.SRCALPHA)
        pygame.draw.circle(b, (255, 255, 255, 46), (22, 22), 21)
        pygame.draw.circle(b, (255, 255, 255, 90), (22, 22), 21, 2)
        s.blit(b, (cx - 22, cy - 22))
        pygame.draw.lines(s, WHITE, False, [(cx + 4, cy - 9), (cx - 5, cy), (cx + 4, cy + 9)], 4)
        pygame.draw.circle(s, WHITE, (cx + 4, cy - 9), 2)
        pygame.draw.circle(s, WHITE, (cx + 4, cy + 9), 2)
        pygame.draw.circle(s, WHITE, (cx - 5, cy), 2)

    def header(self, s, title, col, sub=None):
        w = s.get_width()
        top = tuple(min(255, v + 26) for v in col)
        for y in range(112):
            k = y / 111
            pygame.draw.line(s, tuple(int(top[i] + (col[i] - top[i]) * k) for i in range(3)), (0, y), (w, y))
        sh = pygame.Surface((w, 8), pygame.SRCALPHA)
        for k in range(8):
            pygame.draw.line(sh, (0, 0, 0, 40 - k * 5), (0, k), (w, k))
        s.blit(sh, (0, 112))
        self.status_bar(s, light=True)
        self.back_button(s, 38, 76)
        text(s, title, 72, 58 if sub else 62, 30, WHITE)
        if sub:
            text(s, sub, 72, 88, 18, tuple(int(v * 0.25 + 255 * 0.75) for v in col), shadow=False)

    def hint(self, s, msg):
        """Petunjuk tombol di bawah layar aplikasi (pil abu-abu)."""
        w, h = s.get_size()
        tw = font(16).size(msg)[0] + 28
        pygame.draw.rect(s, (226, 228, 236), (w // 2 - tw // 2, h - 46, tw, 26), border_radius=13)
        text(s, msg, w // 2, h - 42, 16, (110, 112, 124), "center")

    def list_app(self, s):
        st = self.st
        w, h = s.get_size()
        meta = {a[0]: a for a in APPS}[self.app]
        subs = {"hub": "Hati & keakraban", "dompet": "Saldo & tagihan", "misi": "Tujuan hidup di rantau", "galeri": "Kenang-kenangan",
                "telp": "Panggilan suara", "musik": "Lagu latar game"}
        self.header(s, meta[1], meta[2], subs.get(self.app))
        self.hint(s, "Esc: kembali" if self.app in ("misi", "galeri", "hub") else
                  ("Panah: pilih   Enter: putar   Esc: kembali" if self.app == "musik" else
                   ("Panah: pilih   Enter: telepon   Esc: kembali" if self.app == "telp" else
                    "Panah: pilih   Enter: bayar   Esc: kembali")))
        y = 132
        if self.app == "dompet":
            debt = st.get("debt", 0)
            pygame.draw.rect(s, (255, 255, 255), (16, y, w - 32, 96), border_radius=16)
            text(s, "Saldo", 32, y + 10, 22, (120, 120, 130))
            text(s, rupiah(st["money"]), 32, y + 34, 40, (30, 30, 40))
            text(s, f"Utang pinjol {rupiah(debt)}" if debt else "Tidak ada utang pinjol", 32, y + 70, 20,
                 (220, 70, 60) if debt else (60, 160, 90))
            y += 112
        if self.app == "misi":
            import saga
            import story
            mq = st.get("mq", 0)
            steps = saga.all_main(st)
            text(s, "CERITA UTAMA", 22, y, 16, (150, 100, 230))
            y += 26
            shown = [(i, t_) for i, t_ in enumerate(steps) if mq - 2 <= i <= mq]
            for n, (i, (title, desc)) in enumerate(shown):
                done = i < mq
                cx, cy = 34, y + 11
                if n < len(shown) - 1:
                    pygame.draw.line(s, (214, 206, 236), (cx, cy + 12), (cx, cy + 30), 3)
                if done:
                    pygame.draw.circle(s, (70, 190, 110), (cx, cy), 11)
                    pygame.draw.lines(s, WHITE, False, [(cx - 5, cy), (cx - 1, cy + 4), (cx + 6, cy - 4)], 3)
                    text(s, title, 56, y + 1, 19, (150, 150, 162))
                    y += 32
                else:
                    pygame.draw.circle(s, (150, 100, 230), (cx, cy), 11 + (self.t // 10) % 3, 2)
                    pygame.draw.circle(s, (150, 100, 230), (cx, cy), 6)
                    text(s, title, 56, y, 20, (30, 30, 40))
                    lines = wrap(desc, 16, w - 80)[:3]
                    card_h = len(lines) * 19 + 14
                    pygame.draw.rect(s, (240, 234, 252), (52, y + 26, w - 70, card_h), border_radius=10)
                    for k, line in enumerate(lines):
                        text(s, line, 62, y + 33 + k * 19, 16, (80, 70, 110))
                    y += 34 + card_h
            y += 8
            text(s, "MISI SAMPINGAN", 22, y, 16, (150, 100, 230))
            y += 26
            for title, desc, done in story.side_quests(st):
                if y > h - 100:
                    break
                r = pygame.Rect(14, y, w - 28, 46)
                pygame.draw.rect(s, (255, 255, 255), r, border_radius=12)
                pygame.draw.rect(s, (226, 228, 236), r, 1, border_radius=12)
                text(s, title, r.x + 14, r.y + 13, 18, (150, 150, 162) if done else (30, 30, 40))
                chip = "SELESAI" if done else "BERJALAN"
                ccol = (70, 190, 110) if done else (240, 160, 60)
                cw = font(14).size(chip)[0] + 16
                pygame.draw.rect(s, ccol, (r.right - cw - 10, r.y + 12, cw, 22), border_radius=11)
                text(s, chip, r.right - cw // 2 - 10, r.y + 15, 14, WHITE, "center", shadow=False)
                y += 54
            return
        if self.app == "hub":
            self.relations(s, y)
            return
        if self.app == "galeri":
            import hadiah
            got = st.get("galeri", [])
            if not got:
                text(s, "Belum ada foto.", w // 2, 200, 24, (120, 120, 130), "center")
                text(s, "Barang pemberian orang-orang", w // 2, 232, 20, (150, 150, 160), "center")
                text(s, "tersayang akan tersimpan di sini.", w // 2, 254, 20, (150, 150, 160), "center")
                return
            for n, kind in enumerate(got):
                cx = 20 + (n % 2) * ((w - 40) // 2)
                cy = y + (n // 2) * 170
                pygame.draw.rect(s, (255, 255, 255), (cx, cy, (w - 40) // 2 - 10, 160), border_radius=14)
                if kind in hadiah.ART:
                    if kind not in hadiah._cache:
                        hadiah._cache[kind] = hadiah.ART[kind]()
                    img = pygame.transform.smoothscale(hadiah._cache[kind], (150, 110))
                    s.blit(img, (cx + 8, cy + 6))
                for k, line in enumerate(wrap(hadiah.NAMES.get(kind, kind), 16, (w - 40) // 2 - 20)[:2]):
                    text(s, line, cx + ((w - 40) // 2 - 10) // 2, cy + 116 + k * 18, 16, (40, 40, 50), "center")
            return
        rows = self.items()
        if self.app == "musik":
            cur = st and self.scene.game.settings.get("lagu", "auto")
        if self.app == "dompet":
            self.wallet_rows(s, rows, y)
            return
        for n, (lab, v, en) in enumerate(rows):
            sel = n == self.i
            if sel:
                pygame.draw.rect(s, (255, 236, 180), (10, y - 4, w - 20, 52), border_radius=14)
            if self.app == "telp":
                s.blit(avatar(v), (22, y))
                text(s, lab, 80, y + 10, 24, (30, 30, 40))
                pygame.draw.circle(s, (60, 190, 100), (w - 44, y + 22), 16)
                glyph(s, "telp", pygame.Rect(w - 64, y + 2, 40, 40))
            elif self.app == "musik":
                playing = (v == cur)
                text(s, ("> " if playing else "") + lab, 26, y + 12, 22, (230, 60, 110) if playing else (30, 30, 40))
            else:
                lines = wrap(lab, 18, w - 52)[:2]
                for k, line in enumerate(lines):
                    text(s, line, 26, y + (12 if len(lines) == 1 else 4) + k * 21, 18,
                         (30, 30, 40) if en else (170, 170, 180))
            y += 58
        if self.app == "dompet" and not rows:
            text(s, "Belum ada tagihan.", w // 2, y + 20, 22, (120, 120, 130), "center")

    def relations(self, s, y):
        """Meter hati & keakraban dengan orang-orang terdekat."""
        import saga
        import gender
        st = self.st
        f = st["flags"]
        mq = st.get("mq", 0)
        r_ = saga.rel(st)
        w = s.get_width()
        partner = gender.cast("Laras")
        rows = []
        if mq >= 11 or r_.get("laras", 0) > 0:
            v = r_.get("laras", 0)
            if f.get("married"):
                lab, note = ("Suami" if st.get("gender") == "p" else "Istri"), "Sudah menikah. Keluarga kecilmu."
            elif v >= 100:
                lab, note = "Calon pasangan", "Hati penuh! Siap dilamar (Bab 4)."
            else:
                lab, note = "Calon pasangan", "Ngobrol, kencan, chat & bantu kedai."
            rows.append((partner, lab, v, (240, 90, 140), note))
        else:
            rows.append(("???", "Jodoh", 0, (200, 200, 210), "Belum bertemu. Nanti di Bandung..."))
        if mq >= 9:
            v = r_.get("rani", 45)
            rows.append((gender.cast("Rani"), "Mantan" if (f.get("rani_putus") or mq >= 11) else "Pacar", v,
                         (250, 140, 90), "Hubungan rumit." if mq < 11 else "Sudah berakhir."))
        for key, nm, lab, col in (("ibu", "Ibu", "Keluarga", (90, 170, 250)), ("dinda", "Dinda", "Keluarga", (90, 170, 250)),
                                  ("bayu", "Bayu", "Sahabat", (90, 200, 150)), ("dimas", "Dimas", "Teman", (150, 130, 230))):
            if key == "bayu" and not f.get("bayu_met"):
                continue
            if key == "dimas" and mq < 3:
                continue
            rows.append((gender.cast(nm), lab, r_.get(key, BASE_REL[key]), col, None))
        for nm, lab, v, col, note in rows:
            h_ = 74 if note else 58
            if y + h_ > s.get_height() - 60:
                break
            r = pygame.Rect(14, y, w - 28, h_)
            pygame.draw.rect(s, (255, 255, 255), r, border_radius=14)
            pygame.draw.rect(s, (230, 232, 240), r, 1, border_radius=14)
            if nm != "???":
                pygame.draw.circle(s, (240, 240, 244), (r.x + 30, r.y + 28), 22)
                s.blit(avatar(nm, 40), (r.x + 10, r.y + 8))
            else:
                pygame.draw.circle(s, (220, 222, 230), (r.x + 30, r.y + 28), 20)
                text(s, "?", r.x + 30, r.y + 14, 28, (150, 150, 160), "center")
            text(s, nm, r.x + 62, r.y + 8, 20, (30, 30, 40))
            text(s, lab, r.x + 62 + font(20).size(nm)[0] + 10, r.y + 11, 15, col)
            bx, bw = r.x + 62, r.w - 120
            pygame.draw.rect(s, (236, 236, 242), (bx, r.y + 36, bw, 10), border_radius=5)
            pygame.draw.rect(s, col, (bx, r.y + 36, int(bw * v / 100), 10), border_radius=5)
            text(s, f"{v}", r.right - 40, r.y + 30, 18, (90, 90, 100))
            if lab in ("Calon pasangan", "Pacar", "Suami", "Istri", "Mantan") and nm != "???":
                hx, hy = r.right - 22, r.y + 16
                pygame.draw.circle(s, col, (hx - 4, hy - 2), 5)
                pygame.draw.circle(s, col, (hx + 4, hy - 2), 5)
                pygame.draw.polygon(s, col, [(hx - 9, hy), (hx + 9, hy), (hx, hy + 9)])
            if note:
                text(s, note, bx, r.y + 52, 15, (120, 120, 132))
            y += h_ + 8

    WALLET = {"debt200": ((230, 80, 70), "Rp", "Bayar"), "debtall": ((60, 170, 100), "ok", "Lunasi"),
              "spp": ((70, 130, 230), "buku", "Bayar"), "ibu": ((240, 110, 160), "hati", "Kirim")}

    def wallet_rows(self, s, rows, y):
        w = s.get_width()
        text(s, "TRANSAKSI", 22, y, 18, (130, 130, 145))
        y += 26
        for n, (lab, v, en) in enumerate(rows):
            col, gl, verb = self.WALLET.get(v, ((150, 150, 160), "Rp", "Pilih"))
            title, sub_ = (lab.split(" (", 1) + [""])[:2]
            sub_ = sub_.rstrip(")")
            r = pygame.Rect(14, y, w - 28, 72)
            sel = n == self.i
            pygame.draw.rect(s, (255, 255, 255), r, border_radius=16)
            pygame.draw.rect(s, (255, 196, 80) if sel else (226, 228, 236), r, 3 if sel else 1, border_radius=16)
            cx, cy = r.x + 34, r.centery
            pygame.draw.circle(s, col if en else (200, 200, 208), (cx, cy), 20)
            if gl == "Rp":
                text(s, "Rp", cx, cy - 10, 18, WHITE, "center", shadow=False)
            elif gl == "ok":
                pygame.draw.lines(s, WHITE, False, [(cx - 8, cy), (cx - 2, cy + 6), (cx + 9, cy - 6)], 4)
            elif gl == "buku":
                pygame.draw.rect(s, WHITE, (cx - 10, cy - 8, 9, 16), border_radius=2)
                pygame.draw.rect(s, WHITE, (cx + 1, cy - 8, 9, 16), border_radius=2)
            else:
                pygame.draw.circle(s, WHITE, (cx - 4, cy - 2), 5)
                pygame.draw.circle(s, WHITE, (cx + 4, cy - 2), 5)
                pygame.draw.polygon(s, WHITE, [(cx - 9, cy), (cx + 9, cy), (cx, cy + 9)])
            tl = wrap(title, 18, r.w - 170)[:2]
            for k, line in enumerate(tl):
                text(s, line, r.x + 64, r.y + (14 if sub_ else 22) + k * 20 - (8 if len(tl) > 1 else 0), 18,
                     (30, 30, 40) if en else (150, 150, 160))
            if sub_:
                text(s, sub_, r.x + 64, r.y + 44, 15, (130, 130, 145))
            chip = verb if en else "Saldo kurang"
            cw = font(16).size(chip)[0] + 20
            pygame.draw.rect(s, col if en else (236, 236, 242), (r.right - cw - 12, r.centery - 13, cw, 26),
                             border_radius=13)
            text(s, chip, r.right - cw // 2 - 12, r.centery - 10, 16, WHITE if en else (150, 150, 160), "center",
                 shadow=False)
            y += 82
        if not rows:
            text(s, "Belum ada tagihan.", w // 2, y + 20, 22, (120, 120, 130), "center")

    def chat(self, s):
        st = self.st
        w, h = s.get_size()
        if self.who is None:
            self.header(s, "Chat", (36, 170, 96), "Pesan & obrolan")
            self.hint(s, "Panah: pilih   Enter: buka   Esc: kembali")
            y = 128
            rows = contacts(st)
            for n, who in enumerate(rows):
                if y > h - 120:
                    break
                sel = n == self.i
                if sel:
                    pygame.draw.rect(s, (220, 245, 228), (10, y - 2, w - 20, 66), border_radius=16)
                pygame.draw.circle(s, (255, 255, 255), (44, y + 30), 25)
                s.blit(avatar(who, 46), (21, y + 7))
                text(s, who, 82, y + 8, 24, (30, 30, 40))
                th = thread(st, who)
                last = th[-1][1] if th else "Mulai obrolan..."
                if th and th[-1][0] is True:
                    last = "Kamu: " + last
                last = last if len(last) < 27 else last[:25] + "..."
                text(s, last, 82, y + 36, 17, (120, 120, 130))
                pygame.draw.lines(s, (180, 182, 192), False, [(w - 34, y + 22), (w - 26, y + 30), (w - 34, y + 38)], 3)
                if n < len(rows) - 1:
                    pygame.draw.line(s, (232, 234, 240), (82, y + 64), (w - 18, y + 64))
                y += 68
            return
        # obrolan
        pygame.draw.rect(s, (236, 229, 221), (0, 0, w, h))
        for yy in range(100, h, 26):                                   # motif latar halus
            for xx in range((yy // 26) % 2 * 20, w, 40):
                pygame.draw.circle(s, (226, 218, 208), (xx, yy), 2)
        pygame.draw.rect(s, (32, 150, 84), (0, 0, w, 114))
        pygame.draw.rect(s, (24, 128, 70), (0, 112, w, 3))
        self.status_bar(s, light=True)
        self.back_button(s, 30, 76)
        pygame.draw.circle(s, (255, 255, 255), (80, 76), 25)
        s.blit(avatar(self.who, 46), (57, 53))
        text(s, self.who, 114, 56, 28, WHITE)
        if self.typing:
            dots = "." * (1 + (self.t // 12) % 3)
            text(s, "sedang mengetik" + dots, 114, 86, 18, (200, 250, 214))
        else:
            pygame.draw.circle(s, (120, 240, 140), (120, 96), 5)
            text(s, "online", 130, 86, 18, (200, 250, 214))
        # gelembung dari bawah ke atas
        bottom = h - 86
        bubbles = []
        for mine, txt, day in thread(st, self.who)[-12:]:
            lines = wrap(txt, 20, w - 140)
            bubbles.append((mine, lines))
        if self.typing:
            bubbles.append((False, ["..."]))
        y = bottom
        for mine, lines in reversed(bubbles):
            if mine is None:
                lines = wrap(" ".join(lines), 16, w - 80)
                bh = len(lines) * 20 + 12
                bw = max(font(16).size(l)[0] for l in lines) + 24
                y -= bh + 10
                if y < 124:
                    break
                pygame.draw.rect(s, (214, 222, 232), (w // 2 - bw // 2, y, bw, bh), border_radius=10)
                for k, l in enumerate(lines):
                    text(s, l, w // 2, y + 6 + k * 20, 16, (90, 96, 110), "center")
                continue
            bh = len(lines) * 24 + 16
            bw = max(font(20).size(l)[0] for l in lines) + 28
            y -= bh + 10
            if y < 124:
                break
            bx = w - bw - 14 if mine else 14
            pygame.draw.rect(s, (215, 250, 200) if mine else (255, 255, 255), (bx, y, bw, bh), border_radius=14)
            for k, l in enumerate(lines):
                text(s, l, bx + 14, y + 8 + k * 24, 20, (30, 30, 40))
        # kotak tulis
        pygame.draw.rect(s, (255, 255, 255), (12, h - 70, w - 24, 46), border_radius=23)
        opts = self.reply_opts()
        hint = "Enter: tulis pesan" if opts else "Tidak bisa membalas sekarang"
        text(s, hint, 30, h - 58, 20, (140, 140, 150))
        pygame.draw.circle(s, (40, 160, 90), (w - 38, h - 47), 18)
        pygame.draw.polygon(s, WHITE, [(w - 46, h - 56), (w - 28, h - 47), (w - 46, h - 38)])
        if self.compose is not None and opts:
            ph = len(opts) * 48 + 20
            pygame.draw.rect(s, (255, 255, 255), (12, h - 80 - ph, w - 24, ph), border_radius=16)
            pygame.draw.rect(s, (200, 200, 210), (12, h - 80 - ph, w - 24, ph), 2, border_radius=16)
            for n, o in enumerate(opts):
                yy = h - 70 - ph + n * 48
                if n == self.compose:
                    pygame.draw.rect(s, (220, 245, 228), (20, yy, w - 40, 42), border_radius=12)
                text(s, o, 34, yy + 10, 20, (30, 30, 40))
