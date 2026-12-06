"""Modif kendaraan pribadi di Bengkel Bang Jali (Pangkalan Ojol) + kendaraan untuk keluarga.
- Cat ulang (8 warna), velg racing emas, stiker list, knalpot racing (lebih cepat, tapi tetangga terganggu).
- Kirim kendaraan pulang ke Desa Rejoso naik kapal barang: di desa tidak lagi naik ontel, tapi kendaraanmu sendiri.
- Di Pasar Desa: bonceng/ajak Ibu keliling desa (sekali sehari), atau hadiahkan kendaraan untuk Ibu.
Tampilan dibaca hdworld.ride_img lewat gaya(st)."""
from engine import rupiah, save_game

WARNA = {"merah": (206, 64, 64), "biru": (60, 110, 200), "hitam": (52, 52, 58), "putih": (236, 236, 236),
         "kuning": (240, 196, 60), "hijau": (60, 160, 90), "pink": (236, 120, 170), "ungu": (130, 80, 180)}
DEFAULT = {"motor": "biru", "mobil": "merah"}
# (nama, harga motor, harga mobil)
AKSESORI = {"velg": ("Velg racing emas", 300000, 1200000),
            "stiker": ("Stiker list sport", 50000, 150000),
            "knalpot": ("Knalpot racing (lebih cepat, berisik)", 250000, 800000)}
CAT = {"motor": 150000, "mobil": 600000}
KIRIM = {"motor": 200000, "mobil": 500000}
NAMA = {"motor": "motor", "mobil": "mobil"}


def data(st):
    return st.setdefault("modif", {})


def gaya(st):
    """(warna RGB, velg, stiker) kendaraan pemain; None kalau belum dimodif sama sekali."""
    kd = st.get("kendaraan")
    m = st.get("modif") or {}
    if not kd or not m:
        return None
    return (WARNA[m.get("warna", DEFAULT.get(kd, "biru"))], bool(m.get("velg")), bool(m.get("stiker")))


def bonus_cepat(st):
    return 0.4 if (st.get("modif") or {}).get("knalpot") else 0.0


def boleh_di_desa(st):
    """Kendaraan sendiri sudah dikirim pulang -> di desa dipakai (bukan sepeda ontel)."""
    return bool(st.get("kendaraan") and (st.get("modif") or {}).get("di_desa"))


def bengkel(scene):
    from scenes import Menu
    st = scene.st
    kd = st.get("kendaraan")
    if not kd:
        scene.toast("Belum punya kendaraan. Beli dulu di dealer Bang Jali.")
        return
    m = data(st)
    i = 0 if kd == "motor" else 1
    opts = [(f"Cat ulang ({rupiah(CAT[kd])}) - sekarang: {m.get('warna', DEFAULT[kd])}", "cat", st["money"] >= CAT[kd])]
    for key, (nm, hm, hb) in AKSESORI.items():
        h = (hm, hb)[i]
        if m.get(key):
            opts.append((f"Copot {nm.split(' (')[0].lower()}", "copot_" + key))
        else:
            opts.append((f"Pasang {nm} ({rupiah(h)})", "pasang_" + key, st["money"] >= h))
    if not m.get("di_desa"):
        opts.append((f"Kirim {NAMA[kd]} pulang ke Desa Rejoso (kapal barang {rupiah(KIRIM[kd])})", "kirim",
                     st["money"] >= KIRIM[kd]))
    opts.append(("Batal", "no"))

    def pick(v):
        if v == "cat":
            pilih_warna(scene)
        elif v.startswith("pasang_"):
            key = v[7:]
            nm, hm, hb = AKSESORI[key]
            st["money"] -= (hm, hb)[i]
            m[key] = True
            scene.sfx.play("coin")
            lines = [("Bang Jali", f"[ketawa]{nm.split(' (')[0]} terpasang! Makin ganteng tunggangannya."),
                     ("", "Tekan V untuk naik dan lihat hasilnya.")]
            if key == "knalpot":
                st["rep"] -= 1
                lines.insert(1, ("Bang Jali", "Tapi jangan digeber di gang, ya. Tetangga bisa ngamuk. (Reputasi -1)"))
            save_game(st)
            scene.say(lines)
        elif v.startswith("copot_"):
            m[v[6:]] = False
            save_game(st)
            scene.toast("Aksesori dicopot. Kembali standar.")
        elif v == "kirim":
            st["money"] -= KIRIM[kd]
            m["di_desa"] = True
            save_game(st)
            scene.say([("Bang Jali", f"Beres. {NAMA[kd].capitalize()}mu ikut kapal barang. Di Rejoso nanti bisa kamu pakai keliling."),
                       ("{N}", "[senyum](Ibu pasti kaget lihat aku pulang bawa kendaraan sendiri.)"),
                       ("", "Di Desa Rejoso kamu sekarang naik kendaraanmu sendiri (tombol V). Di Pasar Desa bisa ajak Ibu jalan-jalan.")])
    scene.menu = Menu("BENGKEL MODIF BANG JALI", opts, pick, lambda: None,
                      [f"Uangmu {rupiah(st['money'])}. Modif ikut terlihat saat kamu naik kendaraan.",
                       "Knalpot racing bikin lebih cepat, tapi tidak disukai warga."], width=1000)


def pilih_warna(scene):
    from scenes import Menu
    st = scene.st
    kd = st["kendaraan"]
    m = data(st)
    skrg = m.get("warna", DEFAULT[kd])
    opts = [(w.capitalize() + ("  (sekarang)" if w == skrg else ""), w, w != skrg) for w in WARNA] + [("Batal", "no")]

    def pick(v):
        if v in WARNA:
            st["money"] -= CAT[kd]
            m["warna"] = v
            scene.sfx.play("coin")
            save_game(st)
            scene.say([("Bang Jali", f"[ketawa]Cat {v} sudah kering! Mengkilap kayak baru keluar dealer."),
                       ("", "Tekan V untuk naik dan lihat warnanya.")])
    scene.menu = Menu("PILIH WARNA CAT", opts, pick, lambda: None, [f"Biaya cat {rupiah(CAT[kd])}."])


# ------------------------------------------------------------------ kendaraan & Ibu (Pasar Desa)
def opsi_pasar(st):
    kd = st.get("kendaraan")
    f = st["flags"]
    if not kd or not boleh_di_desa(st):
        return []
    out = [(("Bonceng Ibu keliling desa" if kd == "motor" else "Ajak Ibu jalan-jalan naik mobil"), "ibu_jalan",
            f.get("ibu_jalan_day") != st["day"])]
    out.append((f"Hadiahkan {NAMA[kd]}mu untuk Ibu", "ibu_hadiah"))
    return out


def pilih_pasar(scene, v):
    from saga import _menu
    st = scene.st
    f = st["flags"]
    kd = st.get("kendaraan")
    if v == "ibu_jalan":
        f["ibu_jalan_day"] = st["day"]
        f["ibu_jalan_n"] = f.get("ibu_jalan_n", 0) + 1
        st["energy"] = min(100, st["energy"] + 8)
        st["rep"] += 1
        if kd == "motor":
            lines = [("", "Ibu naik ke jok belakang pelan-pelan, memegang pinggangmu erat-erat."),
                     ("Ibu", "[ketawa]Pelan-pelan, Nak! Ibu belum pernah dibonceng anak sendiri!"),
                     ("", "Kalian melewati sawah, balai desa, dan masjid. Ibu melambai ke setiap tetangga yang lewat."),
                     ("Ibu", "[senyum]Itu Mbok Darmi! Mbok, ini anakku! Motornya punya sendiri, lho!")]
        else:
            lines = [("", "Ibu duduk di kursi depan, merapikan kerudungnya berkali-kali sambil melihat spion."),
                     ("Ibu", "[ketawa]Ya Allah, dingin. Ini AC, ya? Ibu kayak bu lurah!"),
                     ("", "Kalian menyusuri jalan pantai sampai kota kecamatan, beli es dawet, lalu pulang lewat sawah."),
                     ("Ibu", "[senyum]Dulu Ibu ke kota kecamatan jalan kaki bawa bakul. Sekarang naik mobil anak sendiri.")]
        lines.append(("{N}", "[senyum](Kalau tahu sesederhana ini bikin Ibu bahagia, harusnya dari dulu.)"))
        lines.append(("", "Energi +8, Reputasi +1."))
        scene.say(lines)
    elif v == "ibu_hadiah":
        def pick(x):
            if x != "ya":
                return
            st["kendaraan"] = None
            st["naik"] = False
            f["ibu_kendaraan"] = kd
            f["ibu_kendaraan_warna"] = data(st).get("warna", DEFAULT[kd])
            st["modif"] = {}
            st["rep"] += 3
            save_game(st)
            if kd == "motor":
                lines = [("", "Kamu menyerahkan kunci motor ke tangan Ibu, lengkap dengan STNK atas nama Ibu."),
                         ("Ibu", "[kaget]Lho... buat Ibu? Ibu kan nggak bisa naik motor, Nak!"),
                         ("{N}", "[senyum]Nanti aku ajari. Biar Ibu nggak jalan kaki lagi ke pasar subuh-subuh."),
                         ("Ibu", "[nangis]Kamu ini... (Ibu memeluk motor itu seperti memeluk anak kecil)"),
                         ("", "Seminggu kemudian, Dinda mengirim video: Ibu belajar naik motor di lapangan, ditonton separuh kampung.")]
            else:
                lines = [("", "Kamu menyerahkan kunci mobil ke Ibu. Dinda sudah bisa menyetir, jadi dia yang jadi sopirnya."),
                         ("Ibu", "[kaget]Mobil? Buat Ibu? Ya Allah, Nak... Ibu mau ke mana pakai mobil?"),
                         ("Dinda", "[ketawa]Ke pasar, Bu! Bawa sayur dua kali lipat! Dinda yang nyetir!"),
                         ("Ibu", "[nangis]Bapakmu dulu janji beli perahu baru buat Ibu. Nggak pernah jadi. Kamu malah kasih mobil...")]
            lines.append(("", f"{NAMA[kd].capitalize()}mu sekarang milik Ibu. Reputasi +3."))
            scene.say(lines)
        _menu(scene, "HADIAH UNTUK IBU", [(f"Ya, berikan {NAMA[kd]}ku untuk Ibu", "ya"), ("Nanti dulu", "no")], pick,
              [f"{NAMA[kd].capitalize()} beserta modifnya berpindah ke Ibu. Kamu bisa beli lagi di dealer."])


def epilog(st):
    f = st["flags"]
    kd = f.get("ibu_kendaraan")
    if not kd:
        return []
    w = f.get("ibu_kendaraan_warna", DEFAULT[kd])
    if kd == "motor":
        return [("pasar", "", f"Sampai sekarang Ibu ke pasar naik motor {w} pemberianmu. Pelan, tapi tidak pernah telat.")]
    return [("pasar", "", f"Mobil {w} pemberianmu kini jadi mobil sayur Ibu. Dinda yang menyetir, Ibu yang menawar.")]
