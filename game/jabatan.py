"""Jenjang karier di kantor: Staf -> Staf Senior -> Supervisor -> Manajer -> General Manager -> Direktur.
Naik jabatan butuh hari kerja, reputasi, dan kinerja yang bagus hari itu. Setelah jadi Direktur gaji tetap naik
berkala (+5% tiap 10 hari kerja, tanpa batas). Tugas harian berbeda tiap jabatan:
  Staf/Senior     : minigame pekerjaan asli (kopi, sortir, ketik, dst).
  Supervisor      : AwasiTimScene - bantu anak buah yang bermasalah sebelum terlambat.
  Manajer/GM/Dir. : RapatScene - putuskan memo/rapat (3 pilihan), makin tinggi makin berat keputusannya.
  GM              : selang-seling rapat & awasi divisi."""
import random

import pygame

from engine import SW, SH, S, WHITE, YELLOW, GREEN, RED, CREAM, CONFIRM, text, panel, wrap, rupiah
from scenes import Scene

# (nama, hari kerja minimal, reputasi minimal, pengali gaji)
JENJANG = [
    ("Staf", 0, 0, 1.0),
    ("Staf Senior", 12, 0, 1.3),
    ("Supervisor", 25, 8, 1.7),
    ("Manajer", 40, 12, 2.3),
    ("General Manager", 60, 16, 3.1),
    ("Direktur", 85, 20, 4.2),
]
DIREKTUR = len(JENJANG) - 1
BERKALA_HARI = 10            # setelah Direktur: tiap 10 hari kerja gaji +5%
BERKALA = 0.05
KINERJA_NAIK = 0.5           # kinerja hari itu minimal 50% untuk dipromosikan


def level(st):
    f = st["flags"]
    return f.get("jabatan", 1 if f.get("naik_jabatan") else 0)


def berkala(st):
    """Jumlah kenaikan gaji berkala setelah jadi Direktur."""
    if level(st) < DIREKTUR:
        return 0
    return max(0, (st.get("work_total", 0) - st["flags"].get("direktur_hari", JENJANG[DIREKTUR][1])) // BERKALA_HARI)


def kali(st):
    return JENJANG[level(st)][3] * (1 + BERKALA * berkala(st))


def nama(st, pos=None):
    """Nama jabatan untuk ditampilkan. Level 0/1 memakai nama posisi asli perusahaan."""
    lv = level(st)
    if lv == 0:
        return pos or "Staf"
    if lv == 1:
        return (pos + " Senior") if pos else "Staf Senior"
    return JENJANG[lv][0]


def syarat_berikut(st):
    """Teks syarat naik ke jabatan berikutnya (atau info gaji berkala untuk Direktur)."""
    lv = level(st)
    if lv >= DIREKTUR:
        sisa = BERKALA_HARI - (st.get("work_total", 0) - st["flags"].get("direktur_hari", JENJANG[DIREKTUR][1])) % BERKALA_HARI
        return f"Direktur. Gaji naik 5% tiap {BERKALA_HARI} hari kerja (berikutnya {sisa} hari lagi)."
    nm, hari, rep, _ = JENJANG[lv + 1]
    return (f"Naik ke {nm}: {hari} hari kerja ({st.get('work_total', 0)}/{hari})"
            + (f", reputasi {rep} ({st.get('rep', 0)}/{rep})" if rep else "") + ", kinerja hari itu minimal 50%.")


def reset(st):
    """Pindah perusahaan: mulai lagi dari Staf."""
    for k in ("naik_jabatan", "jabatan", "direktur_hari", "berkala_n"):
        st["flags"].pop(k, None)


PESAN = {
    1: "NAIK JABATAN jadi Staf Senior! Gaji pokok naik 30%. Kamu menelepon Ibu, dan Ibu menangis bangga.",
    2: "NAIK JABATAN jadi SUPERVISOR! Sekarang kamu memimpin satu tim. Tugasmu: jaga anak buah tetap jalan.",
    3: "NAIK JABATAN jadi MANAJER! Ruangan sendiri, kartu nama baru. Tugasmu: memutuskan di rapat.",
    4: "NAIK JABATAN jadi GENERAL MANAGER! Semua divisi melapor padamu. Ibu memamerkan kartu namamu ke tetangga.",
    5: "DIANGKAT JADI DIREKTUR! Dulu kamu datang dengan sandal jepit dan surat pengantar desa. Sekarang namamu di pintu.",
}


def cek_naik(st, frac):
    """Dipanggil sesudah kerja. Naik paling banyak satu jenjang per hari. Kembalikan baris hasil."""
    f = st["flags"]
    lv = level(st)
    out = []
    if lv < DIREKTUR:
        nm, hari, rep, k = JENJANG[lv + 1]
        if st.get("work_total", 0) >= hari and st.get("rep", 0) >= rep and (lv == 0 or frac >= KINERJA_NAIK):
            f["jabatan"] = lv + 1
            f["naik_jabatan"] = True
            if lv + 1 == DIREKTUR:
                f["direktur_hari"] = st.get("work_total", 0)
                f["berkala_n"] = 0
            out.append(PESAN[lv + 1])
            out.append(f"Pengali gaji sekarang x{k:.1f} dari gaji awal.")
        elif st.get("work_total", 0) >= hari and lv > 0 and st.get("rep", 0) >= rep:
            out.append(f"Atasan menunggu kinerja yang lebih baik sebelum mengangkatmu jadi {nm}.")
    else:
        n = berkala(st)
        if n > f.get("berkala_n", 0):
            f["berkala_n"] = n
            out.append(f"KENAIKAN GAJI BERKALA! Gaji Direktur naik 5% lagi (total +{n * 5}%).")
    return out


def tugas(lv, hari):
    """Jenis tugas harian untuk jabatan ini: None = minigame pekerjaan asli."""
    if lv <= 1:
        return None
    if lv == 2:
        return "awasi"
    if lv == 4 and hari % 2 == 0:
        return "awasi_divisi"
    return "rapat"


def buat_scene(game, st, done):
    """Scene tugas jabatan, atau None kalau masih Staf/Senior."""
    lv = level(st)
    jenis = tugas(lv, st.get("day", 0))
    if jenis is None:
        return None
    if jenis == "awasi":
        return AwasiTimScene(game, done)
    if jenis == "awasi_divisi":
        return AwasiTimScene(game, done, divisi=True)
    return RapatScene(game, done, lv)


# ================================================================== Supervisor: awasi tim
MASALAH = [("Ngantuk", "Bangunkan & kasih kopi", (120, 150, 230)),
           ("Bingung", "Jelaskan tugasnya", (240, 200, 70)),
           ("Alat macet", "Panggil teknisi", (230, 120, 60)),
           ("Ribut", "Lerai & tengahi", (230, 80, 80)),
           ("Main HP", "Tegur baik-baik", (160, 110, 220)),
           ("Sakit", "Suruh istirahat", (90, 190, 120))]
MASALAH_DIVISI = [("Target meleset", "Atur ulang target", (230, 120, 60)),
                  ("Klien marah", "Telepon klien", (230, 80, 80)),
                  ("Anggaran bocor", "Audit pengeluaran", (240, 200, 70)),
                  ("Karyawan resign", "Wawancara pengganti", (120, 150, 230)),
                  ("Server mati", "Kerahkan tim IT", (160, 110, 220)),
                  ("Stok habis", "Pesan ke pemasok", (90, 190, 120))]
TIM = ["Ujang", "Siti", "Budi", "Rina"]
DIVISI = ["Produksi", "Pemasaran", "Keuangan", "SDM"]


class AwasiTimScene(Scene):
    TIME = 60 * 40
    BATAS = 60 * 5            # waktu sebelum masalah jadi kacau

    def track(self):
        return "kerja"

    def __init__(self, game, done, divisi=False):
        super().__init__(game)
        self.done = done
        self.divisi = divisi
        self.nama = DIVISI if divisi else TIM
        self.daftar = MASALAH_DIVISI if divisi else MASALAH
        self.time = self.TIME
        self.count = 150
        self.over = 0
        self.meja = [None] * 4           # [masalah, sisa waktu] atau None
        self.beres = [0] * 4             # animasi senang setelah dibantu
        self.spawn = 40
        self.ok = self.miss = self.salah = 0
        self.pops = []

    def update(self):
        super().update()
        for p in self.pops:
            p[2] -= 1
            p[1] -= 0.6
        self.pops = [p for p in self.pops if p[2] > 0]
        self.beres = [max(0, b - 1) for b in self.beres]
        if self.count > 0:
            self.count -= 1
            return
        if self.time <= 0:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                tot = self.ok + self.miss + self.salah
                self.done({"perfect": self.ok, "good": 0, "miss": self.miss + self.salah,
                           "frac": self.ok / max(6, tot), "money": 0})
            return
        self.time -= 1
        cepat = 1 + (1 - self.time / self.TIME) * (1.2 if self.divisi else 0.9)
        self.spawn -= 1
        kosong = [i for i, m in enumerate(self.meja) if m is None]
        if self.spawn <= 0 and kosong:
            i = random.choice(kosong)
            self.meja[i] = [random.choice(self.daftar), int(self.BATAS / (1.15 if self.divisi else 1.0))]
            self.spawn = int(random.uniform(50, 95) / cepat)
        for i, m in enumerate(self.meja):
            if m:
                m[1] -= 1
                if m[1] <= 0:
                    self.meja[i] = None
                    self.miss += 1
                    self.pops.append([self.x_meja(i), 300, 50, "Terlambat!", RED])
                    self.sfx.play("bad")
        keys = [(pygame.K_1, pygame.K_KP1), (pygame.K_2, pygame.K_KP2), (pygame.K_3, pygame.K_KP3), (pygame.K_4, pygame.K_KP4)]
        for i, ks in enumerate(keys):
            if self.inp.p(*ks):
                if self.meja[i]:
                    self.meja[i] = None
                    self.ok += 1
                    self.beres[i] = 50
                    self.pops.append([self.x_meja(i), 300, 50, "Beres!", GREEN])
                    self.sfx.play("coin")
                else:
                    self.salah += 1
                    self.pops.append([self.x_meja(i), 300, 40, "Nggak ada masalah", CREAM])
                    self.sfx.play("bad")

    @staticmethod
    def x_meja(i):
        return int(SW / 4 * (i + 0.5))

    def draw(self, low):
        import latar
        latar.kantor(low, self.t)
        for i in range(4):
            cx = int(320 / 4 * (i + 0.5))
            m = self.meja[i]
            # orang di meja (pixel art sederhana)
            goyang = 1 if (m and (self.t // 6) % 2) else 0
            kulit = (214, 170, 130) if i % 2 else (190, 140, 100)
            baju = [(70, 110, 180), (200, 90, 110), (80, 150, 100), (210, 160, 60)][i]
            hy = 96 + (2 if (m and m[0][0] in ("Ngantuk", "Sakit")) else 0)
            pygame.draw.rect(low, baju, (cx - 8 + goyang, hy + 10, 16, 18), border_radius=4)
            pygame.draw.circle(low, kulit, (cx + goyang, hy + 4), 7)
            pygame.draw.rect(low, (40, 30, 26), (cx - 7 + goyang, hy - 4, 14, 5), border_radius=3)
            if self.beres[i]:
                pygame.draw.arc(low, (60, 30, 20), (cx - 3, hy + 3, 6, 5), 3.4, 6.0, 1)
            # meja
            pygame.draw.rect(low, (60, 40, 28), (cx - 22, 120, 44, 4))
            pygame.draw.rect(low, (130, 92, 60), (cx - 22, 116, 44, 5))
            pygame.draw.rect(low, (40, 40, 48), (cx - 9, 102, 18, 13))
            pygame.draw.rect(low, (120, 190, 230) if not m else m[0][2], (cx - 8, 103, 16, 10))
            pygame.draw.rect(low, (90, 64, 42), (cx - 20, 124, 4, 20))
            pygame.draw.rect(low, (90, 64, 42), (cx + 16, 124, 4, 20))

    def draw_ui(self, scr):
        panel(scr, (12, 12, SW - 24, 64), alpha=210)
        text(scr, "AWASI DIVISI" if self.divisi else "AWASI TIM", 30, 28, 36, YELLOW)
        text(scr, f"Beres {self.ok}   Terlambat {self.miss}   Salah tegur {self.salah}", 380, 32, 28, CREAM)
        secs = max(0, self.time // 60)
        text(scr, f"{secs} dtk", SW - 40, 28, 36, RED if secs < 10 else WHITE, "right")
        for i in range(4):
            x = self.x_meja(i)
            m = self.meja[i]
            if m:
                (judul, aksi, col), sisa = m
                w = 270
                panel(scr, (x - w // 2, 110, w, 120), color=(30, 26, 44), border=col, alpha=235)
                text(scr, "! " + judul, x, 124, 30, col, "center")
                text(scr, aksi, x, 162, 24, WHITE, "center")
                pygame.draw.rect(scr, (60, 60, 70), (x - 110, 200, 220, 12), border_radius=6)
                pygame.draw.rect(scr, col if sisa > self.BATAS * 0.35 else RED,
                                 (x - 110, 200, int(220 * sisa / self.BATAS), 12), border_radius=6)
            # kartu tombol bawah (bisa disentuh)
            pygame.draw.rect(scr, (24, 24, 40), (x - 140, 580, 280, 120), border_radius=16)
            pygame.draw.rect(scr, (240, 200, 90) if m else (90, 90, 110), (x - 140, 580, 280, 120), 3, border_radius=16)
            text(scr, str(i + 1), x - 104, 604, 44, YELLOW if m else CREAM, "center")
            text(scr, self.nama[i], x + 20, 600, 30, WHITE, "center")
            text(scr, "Bantu" if m else "Aman", x + 20, 644, 26, GREEN if not m else YELLOW, "center")
        for x, y, tm, s_, c in self.pops:
            text(scr, s_, x, int(y), 30, c, "center")
        if self.count > 0:
            panel(scr, (SW // 2 - 400, 250, 800, 190))
            ttl = "Pantau 4 divisi perusahaan." if self.divisi else "Kamu supervisor sekarang. Pantau 4 anak buahmu."
            text(scr, ttl, SW // 2, 272, 30, WHITE, "center")
            text(scr, "Kalau ada masalah (!), tekan nomornya (1-4) sebelum terlambat!", SW // 2, 316, 28, YELLOW, "center")
            text(scr, "Jangan menegur yang sedang baik-baik saja.", SW // 2, 360, 26, CREAM, "center")
        if self.time <= 0:
            panel(scr, (SW // 2 - 330, SH // 2 - 100, 660, 220))
            text(scr, "JAM KERJA SELESAI!", SW // 2, SH // 2 - 80, 50, YELLOW, "center")
            text(scr, f"{self.ok} masalah beres, {self.miss} terlambat", SW // 2, SH // 2 - 10, 34, GREEN, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 55, 30, CREAM, "center")


# ================================================================== Manajer / GM / Direktur: rapat
# (situasi, [(pilihan, skor 0-2, tanggapan), x3])
RAPAT = {
    3: [
        ("Dua anak buahmu bertengkar soal pembagian lembur. Suasana tim jadi tegang.",
         [("Panggil berdua, bagi lembur bergiliran yang adil", 2, "Keduanya salaman. Tim kembali akur."),
          ("Biarkan saja, nanti juga reda sendiri", 0, "Besoknya satu orang izin sakit. Tim makin renggang."),
          ("Ambil semua lembur sendiri", 1, "Masalah selesai, tapi kamu pulang jam 11 malam.")]),
        ("Target bulan ini kurang 15%. Atasan minta penjelasan besok pagi.",
         [("Bawa data jujur + rencana perbaikan", 2, "Atasan mengangguk. 'Begini yang saya mau.'"),
          ("Salahkan tim di depan atasan", 0, "Atasan diam. Timmu mendengar dari orang lain."),
          ("Minta target diturunkan", 1, "Disetujui separuh. Kamu harus buktikan bulan depan.")]),
        ("Karyawan baru sering telat. Ternyata dia merawat ibunya yang sakit.",
         [("Beri jadwal shift siang sementara", 2, "Dia tidak pernah telat lagi, dan kerja paling rajin."),
          ("Beri surat peringatan sesuai aturan", 0, "Sesuai aturan. Tapi seminggu kemudian dia mengundurkan diri."),
          ("Pura-pura tidak tahu", 1, "Aman sementara, tapi yang lain mulai protes.")]),
        ("Vendor menawarkan 'uang terima kasih' kalau kontraknya diperpanjang.",
         [("Tolak, nilai vendor apa adanya", 2, "Kamu pilih vendor yang lebih murah 10%. Perusahaan berhemat."),
          ("Terima, toh semua orang begitu", 0, "Seminggu kemudian audit internal datang. Untung belum ketahuan... kali ini."),
          ("Laporkan ke atasan", 2, "Atasan berterima kasih. Vendor itu dicoret dari daftar.")]),
        ("Mesin/alat utama rusak di jam sibuk. Pelanggan menumpuk.",
         [("Bagi tim: sebagian layani manual, sebagian perbaiki", 2, "Antrean tetap jalan. Pelanggan memaklumi."),
          ("Tutup sementara sampai beres", 1, "Aman, tapi pendapatan hari ini hilang separuh."),
          ("Paksa tim kerja dua kali lebih cepat", 0, "Satu orang terkilir. Pekerjaan malah lebih lambat.")]),
        ("Ada ide efisiensi dari staf paling junior di rapat.",
         [("Dengarkan & uji coba seminggu", 2, "Idenya berhasil. Kamu sebut namanya di laporan."),
          ("Abaikan, dia masih baru", 0, "Ide yang sama dipakai kompetitor sebulan kemudian."),
          ("Ambil idenya, laporkan atas namamu", 0, "Dia tahu. Sejak itu dia tidak pernah bicara di rapat lagi.")]),
        ("Anggaran pelatihan tim dipotong separuh.",
         [("Prioritaskan pelatihan yang paling dibutuhkan", 2, "Anggaran kecil, hasil maksimal."),
          ("Batalkan semua pelatihan", 0, "Hemat, tapi kesalahan kerja naik bulan berikutnya."),
          ("Ajari timmu sendiri tiap Jumat sore", 1, "Tim terbantu. Kamu kelelahan, tapi senang.")]),
    ],
    4: [
        ("Dua divisi berebut anggaran yang sama untuk tahun depan.",
         [("Minta keduanya presentasi hasil, putuskan pakai data", 2, "Keputusanmu diterima kedua pihak."),
          ("Bagi rata saja", 1, "Tidak ada yang puas, tapi juga tidak ada yang marah."),
          ("Kasih ke divisi yang paling dekat denganmu", 0, "Gosip pilih kasih menyebar ke seluruh kantor.")]),
        ("Pelanggan besar mengancam pindah kalau harga tidak turun 20%.",
         [("Tawarkan paket layanan tambahan, harga turun 5%", 2, "Pelanggan bertahan dan malah tanda tangan kontrak 2 tahun."),
          ("Turuti, turunkan 20%", 0, "Pelanggan bertahan, tapi untung dari mereka habis."),
          ("Biarkan pindah", 1, "Mereka pergi. Tiga bulan kemudian mereka kembali karena layanan pesaing buruk.")]),
        ("Laporan keuangan cabang tidak cocok dengan stok gudang.",
         [("Audit diam-diam, cari sumbernya dulu", 2, "Ketemu: salah input sistem, bukan pencurian. Beres tanpa fitnah."),
          ("Pecat kepala cabang", 0, "Ternyata dia tidak bersalah. Dia menuntut perusahaan."),
          ("Tutup mata, angkanya kecil", 0, "Bulan berikutnya selisihnya tiga kali lipat.")]),
        ("Tim pemasaran usul iklan besar-besaran menjelang Lebaran.",
         [("Setujui separuh, ukur hasil tiap minggu", 2, "Penjualan naik 30%. Iklan yang tidak jalan langsung distop."),
          ("Setujui semua", 1, "Penjualan naik, tapi biaya iklannya juga besar."),
          ("Tolak, buang-buang uang", 0, "Pesaing yang beriklan merebut pelangganmu.")]),
        ("Banyak karyawan lembur terus, angka sakit naik.",
         [("Tambah 3 orang & batasi lembur", 2, "Biaya naik sedikit, tapi produktivitas malah naik."),
          ("Kasih bonus lembur lebih besar", 1, "Semangat naik sebentar, sakitnya tetap."),
          ("Itu risiko kerja", 0, "Dua orang terbaikmu pindah ke pesaing.")]),
        ("Ada tawaran membuka cabang baru di Samarinda.",
         [("Riset pasar dulu 3 bulan", 2, "Riset menunjukkan peluang bagus. Cabang dibuka dengan rencana matang."),
          ("Langsung buka, mumpung ramai", 1, "Cabang jalan, tapi tahun pertama rugi."),
          ("Tolak, terlalu jauh", 0, "Pesaing yang masuk duluan. Peluang hilang.")]),
    ],
    5: [
        ("Rapat direksi: perusahaan rugi. Ada usul PHK 200 karyawan.",
         [("Potong gaji direksi dulu, PHK jadi pilihan terakhir", 2, "Karyawan tahu. Mereka bekerja mati-matian. Tahun depan untung lagi."),
          ("Setujui PHK", 0, "Rugi tertutup. Tapi di antara 200 orang itu ada anak muda dari desa sepertimu dulu."),
          ("Pinjam uang bank untuk bertahan", 1, "Selamat setahun. Utangnya jadi beban tahun depan.")]),
        ("Investor asing ingin membeli 51% saham perusahaan.",
         [("Tawarkan 30% saja, kendali tetap di dalam", 2, "Investor setuju. Modal masuk, arah perusahaan tetap di tanganmu."),
          ("Jual 51%, harganya bagus", 1, "Kaya mendadak, tapi keputusan penting kini diambil dari luar negeri."),
          ("Tolak mentah-mentah", 0, "Investor pindah ke pesaing. Pesaing tumbuh dua kali lipat.")]),
        ("Ada usul program CSR. Pilihannya beasiswa, pasar murah, atau baliho besar.",
         [("Beasiswa untuk anak desa", 2, "Seratus anak dapat beasiswa. Salah satunya dari Rejoso."),
          ("Pasar murah sekali setahun", 1, "Ramai dan bagus di foto, tapi cepat dilupakan."),
          ("Baliho besar bergambar direksi", 0, "Warganet menertawakan balihonya.")]),
        ("Kepala divisi kepercayaanmu ketahuan memalsukan laporan.",
         [("Proses sesuai aturan, terbuka", 2, "Berat. Tapi seluruh kantor tahu: di sini aturan berlaku untuk semua."),
          ("Diam-diam suruh dia resign", 1, "Masalah hilang, tapi kabar burung tetap beredar."),
          ("Lindungi dia, dia sudah berjasa", 0, "Setahun kemudian kasusnya meledak di berita, dan namamu ikut terseret.")]),
        ("Ada pinjaman bunga ringan untuk ekspansi besar-besaran.",
         [("Ambil secukupnya, sesuai rencana bisnis", 2, "Ekspansi terukur. Cicilan lancar."),
          ("Ambil semaksimal mungkin", 0, "Kamu teringat Bapak dan pinjol. Utangnya mencekik saat pasar lesu."),
          ("Tolak semua pinjaman", 1, "Aman, tapi pertumbuhan lambat.")]),
        ("Serikat pekerja meminta kenaikan UMR 10%.",
         [("Duduk bersama, sepakati 7% plus tunjangan makan", 2, "Kesepakatan ditandatangani sambil makan nasi kotak bersama."),
          ("Tolak, perusahaan sedang hemat", 0, "Mogok kerja tiga hari. Kerugiannya lebih besar dari 10%."),
          ("Setujui 10% tanpa negosiasi", 1, "Karyawan senang, tapi keuangan perusahaan kaget.")]),
        ("Ada pesan dari HRD: anak muda dari desa terpencil melamar, nilainya pas-pasan, tapi gigih.",
         [("Panggil wawancara langsung olehmu", 2, "Matanya mengingatkanmu pada dirimu sendiri. Dia diterima, dan kelak jadi salah satu yang terbaik."),
          ("Ikuti saja sistem seleksi", 1, "Dia gugur di tahap dua. Kamu tidak pernah tahu kelanjutannya."),
          ("Abaikan, bukan urusan direktur", 0, "Kamu lupa, dulu kamu juga hampir tidak diberi kesempatan.")]),
    ],
}
JUDUL_RAPAT = {3: "RAPAT MANAJER", 4: "RAPAT GENERAL MANAGER", 5: "RAPAT DIREKSI"}


class RapatScene(Scene):
    KARTU = 5
    WAKTU = 60 * 15

    def track(self):
        return "kerja"

    def __init__(self, game, done, lv):
        super().__init__(game)
        self.done = done
        self.lv = min(max(lv, 3), 5)
        self.soal = random.sample(RAPAT[self.lv], min(self.KARTU, len(RAPAT[self.lv])))
        self.k = 0
        self.skor = 0
        self.sisa = self.WAKTU
        self.jawab = None             # (indeks pilihan, jeda tampil tanggapan)
        self.count = 120
        self.selesai = False
        self.over = 0
        for s in self.soal:            # acak urutan pilihan supaya jawaban terbaik tidak selalu di nomor 1
            random.shuffle(s[1])

    def pilih(self, i):
        sit, ops = self.soal[self.k]
        self.jawab = [i, 140]
        self.skor += ops[i][1]
        self.sfx.play("coin" if ops[i][1] == 2 else ("select" if ops[i][1] == 1 else "bad"))

    def update(self):
        super().update()
        if self.count > 0:
            self.count -= 1
            if self.inp.p(CONFIRM):
                self.count = 0
            return
        if self.selesai:
            self.over += 1
            if self.over > 40 and self.inp.p(CONFIRM):
                self.sfx.play("select")
                self.done({"perfect": self.skor, "good": 0, "miss": self.KARTU * 2 - self.skor,
                           "frac": self.skor / (2 * len(self.soal)), "money": 0})
            return
        if self.jawab:
            self.jawab[1] -= 1
            if self.jawab[1] <= 0 or (self.jawab[1] < 100 and self.inp.p(CONFIRM)):
                self.jawab = None
                self.k += 1
                self.sisa = self.WAKTU
                if self.k >= len(self.soal):
                    self.selesai = True
            return
        self.sisa -= 1
        if self.sisa <= 0:                       # kehabisan waktu: rapat memutuskan tanpamu
            self.jawab = [-1, 120]
            self.sfx.play("bad")
            return
        for i, ks in enumerate(((pygame.K_1, pygame.K_KP1), (pygame.K_2, pygame.K_KP2), (pygame.K_3, pygame.K_KP3))):
            if self.inp.p(*ks):
                self.pilih(i)
                break

    def draw(self, low):
        import latar
        latar.kantor(low, self.t)
        # meja rapat panjang & kursi
        pygame.draw.rect(low, (60, 40, 28), (40, 122, 240, 6))
        pygame.draw.rect(low, (120, 84, 54), (40, 116, 240, 8))
        for x in range(56, 280, 34):
            pygame.draw.rect(low, (40, 40, 52), (x, 104, 12, 14), border_radius=2)

    def draw_ui(self, scr):
        panel(scr, (12, 12, SW - 24, 64), alpha=210)
        text(scr, JUDUL_RAPAT[self.lv], 30, 28, 36, YELLOW)
        text(scr, f"Keputusan {min(self.k + 1, len(self.soal))}/{len(self.soal)}   Nilai {self.skor}/{2 * len(self.soal)}",
             560, 32, 28, CREAM)
        if not self.selesai and not self.jawab and self.count <= 0:
            secs = max(0, self.sisa // 60)
            text(scr, f"{secs} dtk", SW - 40, 28, 36, RED if secs < 5 else WHITE, "right")
        if self.count > 0:
            panel(scr, (SW // 2 - 420, 230, 840, 200))
            text(scr, {3: "Kamu manajer sekarang. Kerjamu: memutuskan.",
                       4: "Sebagai GM, keputusanmu menentukan semua divisi.",
                       5: "Rapat direksi. Ribuan karyawan menunggu keputusanmu."}[self.lv], SW // 2, 256, 30, WHITE, "center")
            text(scr, "Baca memo, pilih 1-3 sebelum waktu habis.", SW // 2, 304, 28, YELLOW, "center")
            text(scr, "Keputusan yang jujur & adil biasanya yang terbaik.", SW // 2, 348, 26, CREAM, "center")
            return
        if self.selesai:
            panel(scr, (SW // 2 - 360, SH // 2 - 110, 720, 230))
            text(scr, "RAPAT SELESAI", SW // 2, SH // 2 - 90, 50, YELLOW, "center")
            nilai = self.skor / (2 * len(self.soal))
            komentar = ("Keputusanmu dipuji semua orang." if nilai >= 0.8 else
                        "Lumayan, tapi masih ada yang perlu diperbaiki." if nilai >= 0.5 else
                        "Beberapa keputusanmu disesali tim.")
            text(scr, f"Nilai {int(nilai * 100)}%. {komentar}", SW // 2, SH // 2 - 20, 30, GREEN if nilai >= 0.5 else RED, "center")
            if self.over > 40:
                text(scr, "Enter: lanjut", SW // 2, SH // 2 + 55, 30, CREAM, "center")
            return
        sit, ops = self.soal[self.k]
        panel(scr, (80, 100, SW - 160, 190), color=(250, 246, 232), border=(120, 100, 70), alpha=245)
        text(scr, "MEMO", 110, 112, 26, (150, 60, 40), shadow=False)
        for j, ln in enumerate(wrap(sit, 32, SW - 240)[:4]):
            text(scr, ln, 110, 150 + j * 40, 32, (40, 30, 30), shadow=False)
        if self.jawab:
            i = self.jawab[0]
            if i < 0:
                tg, sk = "Waktu habis. Rapat memutuskan tanpamu, dan hasilnya tidak bagus.", 0
            else:
                _, sk, tg = ops[i]
            col = GREEN if sk == 2 else (YELLOW if sk == 1 else RED)
            panel(scr, (120, 320, SW - 240, 170), color=(26, 26, 44), border=col)
            text(scr, {2: "KEPUTUSAN TEPAT", 1: "LUMAYAN", 0: "KURANG TEPAT"}[sk], SW // 2, 336, 34, col, "center")
            for j, ln in enumerate(wrap(tg, 28, SW - 300)[:3]):
                text(scr, ln, SW // 2, 384 + j * 34, 28, WHITE, "center")
        for i, (op, sk, tg) in enumerate(ops):          # kartu pilihan di bawah (bisa disentuh)
            x0 = int(SW / 3 * i) + 10
            w = int(SW / 3) - 20
            dipilih = self.jawab and self.jawab[0] == i
            pygame.draw.rect(scr, (40, 34, 60) if not dipilih else (70, 60, 30), (x0, 560, w, 150), border_radius=16)
            pygame.draw.rect(scr, YELLOW if dipilih else (150, 140, 180), (x0, 560, w, 150), 3, border_radius=16)
            text(scr, str(i + 1), x0 + 30, 574, 40, YELLOW, "center")
            for j, ln in enumerate(wrap(op, 24, w - 70)[:4]):
                text(scr, ln, x0 + 56, 574 + j * 30, 24, WHITE)
