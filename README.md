# Manjing

Grafis pulau & orang: [Kenney](https://www.kenney.nl) (RPG Urban Pack, Roguelike RPG Pack, Roguelike Modern City), lisensi CC0.

Game cerita 2D (1 pemain) tentang perantau dari Desa Rejoso, pulau kecil di seberang Jawa.
Pilih tokoh cowok atau cewek; ceritanya berbeda.
Kumpulkan ongkos kapal + bekal dulu, menyeberang ke Pulau Jawa, cari kerja, lalu tanggung keluarga.
Tiga pulau utama: Rejoso, Jawa (Jakarta, Bandung, Surabaya) dan Nusa Indah, plus pulau-pulau kecil.
Cerita, tokoh, dan kontrol lengkap ada di [KONSEP.md](KONSEP.md).

## Download & main
Unduh `Manjing.exe` dari halaman [Releases](https://github.com/zhqnrf/manjing/releases/latest),
lalu klik dua kali. Tidak perlu install apa-apa (Windows 64-bit).

Kalau Windows menampilkan "Windows protected your PC", klik **More info** lalu **Run anyway**
(muncul karena .exe-nya belum ditandatangani sertifikat berbayar).

Save game & pengaturan tersimpan di `%APPDATA%\SimulatorWNI\`.

## Update
Di menu utama pilih **Cek Update**. Kalau ada versi baru, game mengunduhnya, menutup diri,
mengganti file .exe, lalu terbuka lagi. Save tetap aman.

Untuk merilis versi baru (developer):
1. Naikkan `APP_VERSION` di `game/updater.py` (misal `2.2.0`).
2. Build ulang .exe (perintah di bawah).
3. `gh release create v2.2.0 dist\Manjing.exe --title "v2.2.0" --notes "isi perubahan"`

## Ubah & build ulang
Kode ada di folder `game/` (Python + pygame-ce, semua gambar & suara dibuat dari kode, tanpa file aset).

```powershell
# jalankan langsung dari kode
.\.venv\Scripts\python.exe game\main.py

# tes otomatis (main seluruh cerita tanpa layar, screenshot ke tests\shots)
.\.venv\Scripts\python.exe tests\smoke_test.py

# build ulang .exe
.\.venv\Scripts\pyinstaller.exe --noconfirm --clean --onefile --windowed --name "Manjing" --paths game --add-data "assets/kenney;assets/kenney" game\main.py
```

| File | Isi |
|---|---|
| `game/main.py` | Loop utama game |
| `game/engine.py` | Layar, input, teks, suara, simpan |
| `game/sprites.py` | Gambar pixel orang, motor, mobil, ikon |
| `game/data.py` | Cerita, tokoh, lowongan, soal wawancara |
| `game/scenes.py` | Menu judul, dialog, ending |
| `game/city.py` | Kota & siklus hari |
| `game/minigames.py` | Warung, ojol, wawancara |
| `game/fight.py` | Gelut dalam cerita (copet, preman, debt collector) |
| `game/updater.py` | Cek & pasang update dari GitHub Releases |
| `game/world.py` | Kota, bangunan, lowongan, rute |
| `game/story.py` | Misi, pesan HP, ending |
| `game/buildings.py` | Gambar gedung & latar kota |
| `game/travel.py` | Terminal, stasiun & kapal antar pulau |
| `game/island.py` | Peta kepulauan open world |
| `game/saga.py` | Cerita Bab 2-5 & ending |
| `game/kisah.py` | Kisah tambahan (Pak Sarip, Dimas, Dinda, Mbak Ayu) |
| `game/ibu.py` | Obrolan berseri dengan Ibu |
| `game/gender.py` | Tokoh cowok/cewek & cerita khususnya |
| `game/fx.py` | Efek: tulisan komik, ledakan, kabut, awan |

## Baru di v3.6.0
- **Pulau Kalimantan**: pulau terbesar di peta, dengan kota **Balikpapan** dan **Samarinda** (dihubungkan jalan & bus, sungai Mahakam membelah pulau). Naik kapal dari pelabuhan mana pun.
- **Bangunan baru**: Tambang Batu Bara (kerja paling berat & paling mahal), Kebun Sawit, Bengkel Bang Udin, Klinik/Puskesmas (energi +60), BLK Migas, dll. Lowongan baru: Operator Alat Berat, Teknisi Kilang, Mandor Kebun.
- **Sahabat di kampung**: Bayu (tokoh cewek: Wulan) di Rumah Bayu, Desa Rejoso. Obrolan bersambung, mancing bareng, patungan ongkos, dan ikut mengantar di dermaga.
- **Layar penuh** jadi bawaan (F11 / Alt+Enter untuk ganti).

## Versi 3D (three.js)
Folder `web3d/` berisi versi 3D: satu berkas `dist/Manjing3D.html` yang bisa dibuka tanpa internet.

- PC: klik dua kali `Main Manjing 3D.bat` (atau buka `web3d/dist/Manjing3D.html` di browser).
- Tablet/HP Android: pasang `web3d/dist/Manjing3D.apk`. Aplikasinya terpisah dari versi 2D.
- Simpanan 3D terpisah dari simpanan 2D.

```powershell
cd web3d
npm install
node build.mjs      # hasil: dist/Manjing3D.html
node serve.mjs      # main dari perangkat lain di Wi-Fi yang sama
wsl -d Ubuntu -- bash apk/build.sh   # hasil: dist/Manjing3D.apk
```

Data dunia (peta, misi, dialog) diekspor dari versi 2D dengan `tools/ekspor_3d.py`.
