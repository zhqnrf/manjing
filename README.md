# Manjing

Grafis pulau & orang: [Kenney](https://www.kenney.nl) (RPG Urban Pack, Roguelike RPG Pack, Roguelike Modern City), lisensi CC0.

Game pixel 2D tentang Raka, perantau yang cari kerja di kota, plus mode gelut 2 pemain.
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

## Gelut LAN (2 PC)
1. Salin `Manjing.exe` yang **sama** ke kedua PC. Kedua PC harus di WiFi/jaringan yang sama.
2. PC pertama: menu **Gelut LAN (2 PC)** > **Jadi Host**. Layar menampilkan IP-nya.
3. PC kedua: **Gelut LAN (2 PC)** > **Gabung room teman**. Pilih room yang muncul, atau pilih **Ketik IP host manual**.
4. Pertama kali jadi host, Windows bisa minta izin firewall: centang **Private networks**, lalu **Allow access**.

Kontrol di LAN (kedua PC sama): A/D atau Panah gerak, W/Atas lompat, S/Bawah tangkis, F/J pukul, G/K tendang, H/L jurus.
Port yang dipakai: TCP 50506 (main) dan UDP 50505 (cari room). Kalau room tidak muncul otomatis, ketik IP masih bisa.
Jaringan WiFi publik/kantor kadang memblokir koneksi antar-perangkat; pakai hotspot HP kalau begitu.

## Ubah & build ulang
Kode ada di folder `game/` (Python + pygame-ce, semua gambar & suara dibuat dari kode, tanpa file aset).

```powershell
# jalankan langsung dari kode
.\.venv\Scripts\python.exe game\main.py

# tes otomatis (main semua mode tanpa layar, screenshot ke tests\shots)
.\.venv\Scripts\python.exe tests\smoke_test.py
.\.venv\Scripts\python.exe tests\lan_test.py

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
| `game/fight.py` | Mode gelut & AI CPU |
| `game/net.py` | Koneksi jaringan (TCP + cari room UDP) |
| `game/lan.py` | Menu LAN, pilih jagoan & gelut lewat jaringan |
| `game/updater.py` | Cek & pasang update dari GitHub Releases |
| `game/world.py` | Kota, bangunan, lowongan, rute |
| `game/story.py` | Misi, pesan HP, ending |
| `game/buildings.py` | Gambar gedung & latar kota |
| `game/travel.py` | Peta perjalanan Pulau Jawa |
