"""Alur cerita, misi, pesan HP, dan ending."""
import random

from engine import rupiah
import world

LAST_DAY = 21
ONGKOS = 200000                     # tiket kapal pertama (150.000) + bekal makan (50.000)


def kalah_waktu(st):
    """Batas 21 hari mencari kerja tetap hanya berlaku di Bab 1 (sebelum pernah diterima kerja)."""
    return st["day"] > LAST_DAY and not st.get("job") and not st["flags"].get("bab2")


def N(st, s):
    import gender
    return gender.tx(s.replace("{N}", st.get("name") or "Yudi"))


def lines(st, raw):
    import portrait
    out = []
    for who, msg in raw:
        w = N(st, who)
        out.append((w, portrait.tagged(w, N(st, msg))))
    return out


# ------------------------------------------------------------------ pembuka
INTRO = [
    ("desa", "", "Desa Rejoso, sebuah desa di pulau kecil di seberang Pulau Jawa. Musim panen tahun ini gagal total."),
    ("rumah", "Ibu", "{N}... panen gagal, Bapakmu begitu. Adikmu juga butuh biaya sekolah.", [("diam", "Ibu")]),
    ("rumah", "{N}", "{N} mau merantau, Bu. Cari kerja di Jawa. {N} kan sudah lulus SMK."),
    ("rumah", "Ibu", "[sedih]Ini tabungan Ibu, cuma lima puluh ribu. Kalau susah di sana, cari pamanmu, Darto, di Surabaya."),
    ("rumah", "{N}", "(Tiket kapal ke Jawa seratus lima puluh ribu. Belum bekal makan di jalan. Aku harus kerja dulu di sini.)"),
    ("rumah", "Ibu", "Sebelum berangkat, minta surat pengantar dulu ke Pak Kades di Balai Desa, ya."),
    ("desa", "", "TUJUAN: dapat kerja tetap sebelum hari ke-21."),
    ("desa", "", "Tekan TAB untuk membuka Buku Catatan: misi, pesan HP, dan peta. "
                 "Ikuti tulisan 'Tujuan' di atas layar kalau bingung."),
]

# langkah misi utama (indeks = st["mq"])
MAIN = [
    ("Surat Pengantar", "Minta surat pengantar ke Pak Kades di Balai Desa."),
    ("Ongkos Merantau", "Kumpulkan Rp 200.000: tiket kapal + bekal. Panen, bantu warung, bantu Ibu di pasar."),
    ("Berangkat!", "Naik kapal ke Pulau Jawa dari Pelabuhan Rejoso."),
    ("Teman Lama", "Temui Dimas, teman SMK-mu, di Alun-Alun Bandung."),
    ("Uang Pertama", "Kerja di Warung atau Pangkalan Ojol di kota."),
    ("Modal Melamar", "Cetak CV dan ikut kursus (Skill minimal 1)."),
    ("Lamaran Pertama", "Coba melamar kerja di Pusat Karir mana saja (buka Pagi & Siang)."),
    ("Job Fair Jakarta", "Datang ke Job Fair di Mal Plaza Jakarta, hari ke-10 s/d 12, Pagi/Siang."),
    ("Kerja Tetap", "Lamar posisi yang syaratnya sudah kamu penuhi. Semakin tinggi, semakin bagus endingnya!"),
]


def main_quest(st):
    return MAIN[min(st.get("mq", 0), len(MAIN) - 1)]


def advance(st, step):
    """Naikkan misi utama ke langkah step (kalau belum)."""
    if st.get("mq", 0) < step:
        st["mq"] = step
        return True
    return False


def side_quests(st):
    f = st["flags"]
    out = []
    if not f.get("paman"):
        out.append(("Paman di Surabaya", "Kunjungi Paman Darto di Surabaya (Rumah Paman Darto).", False))
    else:
        out.append(("Paman di Surabaya", "Sudah bertemu Paman Darto. Menginap di sana gratis!", True))
    if f.get("ibu_minta"):
        out.append(("Kiriman untuk Adik", "Kirim Rp 100.000 ke Ibu (Kantor Pos Jakarta, Fotokopi Berkah, "
                    "atau pulang ke rumah).", bool(f.get("kirim"))))
    if st.get("mq", 0) >= 3:
        n = sum(1 for b in world.BOSSES if f.get("beat_" + b))
        out.append(("Jagoan Rantau", f"Kalahkan 3 preman: Kang Ujang (Bandung), Bang Codet (Jakarta), "
                    f"Cak Bogel (Surabaya). {n}/3", n >= 3))
    if f.get("siti_n"):
        n = min(3, f.get("siti_n", 0))
        out.append(("Rekomendasi Bu Siti", f"Bantu Warung Bu Siti 3 kali. {n}/3", n >= 3))
    if f.get("sari_ask"):
        out.append(("Dompet Sari", "Rebut dompet Sari dari Bang Codet di Gang Senen (malam hari).",
                    bool(f.get("sari_done"))))
    if st["city"] == "desa" or f.get("sambal_bisa"):
        out.append(("Resep Ibu", "Masak sambal teri bareng Ibu di rumah (sore/malam).", bool(f.get("sambal_bisa"))))
    if f.get("ronda_met"):
        n = min(5, f.get("maling_n", 0))
        out.append(("Penjaga Kampung", f"Tangkap 5 maling jemuran saat ronda malam di Pos Ronda Bandung. {n}/5",
                    n >= 5))
    if f.get("bayu_met"):
        n = min(3, f.get("mancing_n", 0))
        out.append(("Teman Mancing", f"Mancing bareng Bayu 3 kali. {n}/3", n >= 3))
    import kisah
    out += kisah.side_quests(st)
    return out


# ------------------------------------------------------------------ objektif
def objective(st):
    if st.get("mq", 0) >= 9:
        import saga
        return saga.objective(st)
    f = st["flags"]
    city = st["city"]
    mq = st.get("mq", 0)
    if st["slot"] >= 3 and mq >= 3:
        return "Sudah malam. Tidur di kos/masjid, atau hadapi preman di gang."
    if mq == 0:
        return "Ke Balai Desa, minta surat pengantar ke Pak Kades."
    if mq == 1:
        return (f"Kumpulkan ongkos merantau Rp 200.000 (tiket kapal + bekal). Uangmu {rupiah(st['money'])}. "
                "Kerja di sawah, warung, atau bantu Ibu.")
    if mq == 2:
        if city == "desa" and not st["flags"].get("merantau") and st["money"] < ONGKOS:
            return (f"Uangmu tinggal {rupiah(st['money'])}, kurang {rupiah(ONGKOS - st['money'])} untuk tiket kapal "
                    "+ bekal. Kumpulkan lagi di sawah, warung, atau bantu Ibu.")
        return "Uang cukup! Naik kapal ke Pulau Jawa di Pelabuhan Rejoso."
    if mq == 3:
        return "Temui Dimas di Alun-Alun Bandung." if city == "bandung" else "Pergi ke Bandung, temui Dimas."
    if mq == 4:
        return "Cari uang: kerja di Warung atau Pangkalan Ojol."
    if mq == 5:
        need = []
        if not st["cv"]:
            need.append("cetak CV")
        if st["skill"] < 1:
            need.append("ikut kursus")
        return "Ke Fotokopi/Kursus: " + " & ".join(need) + "."
    if mq == 6:
        return "Coba melamar di Pusat Karir (Pagi/Siang)."
    if mq == 7 and st["day"] <= 12:
        if st["day"] < 10:
            return f"Job Fair Jakarta hari 10-12. Sambil menunggu, naikkan Skill & Reputasi."
        return "Job Fair sedang berlangsung di Mal Plaza Jakarta! (Pagi/Siang)"
    ok = eligible(st)
    if ok:
        c = max(ok, key=lambda c: c["tier"])
        here = c["city"] == city
        return f"Lamar jadi {c['pos']} di Pusat Karir {world.CITIES[c['city']]['name']}" + \
            ("!" if here else " (perlu ke sana).")
    best = None
    for c in sorted(world.COMPANIES.values(), key=lambda c: (c["skill"], c["rep"])):
        if st["skill"] < c["skill"] or st["rep"] < c["rep"]:
            best = c
            break
    if best:
        need = []
        if st["skill"] < best["skill"]:
            need.append(f"Skill {best['skill']} (kursus)")
        if st["rep"] < best["rep"]:
            need.append(f"Reputasi {best['rep']} (kerja bagus/gelut)")
        return f"Buat {best['pos']}: butuh " + " & ".join(need) + "."
    return "Lamar pekerjaan terbaik yang kamu bisa!"


def req(st, c):
    """Syarat lowongan setelah bonus (rekomendasi, job fair)."""
    f = st["flags"]
    sk, rp = c["skill"], c["rep"]
    if f.get("jobfair") and c["city"] == "jakarta":
        sk -= 1
        rp -= 1
    if f.get("siti_letter") and c["city"] == "bandung":
        rp -= 1
    return max(0, sk), max(0, rp)


def eligible(st):
    out = []
    for c in world.COMPANIES.values():
        sk, rp = req(st, c)
        if st["skill"] >= sk and st["rep"] >= rp and st["flags"].get("lamar_" + c["id"]) != st["day"]:
            out.append(c)
    return out


# ------------------------------------------------------------------ hari baru
PHONE = {
    3: ("Ibu", "Nak, sudah makan? Jangan lupa sholat. Ibu doakan dari rumah."),
    6: ("Ibu", "[senyum]Nak, adikmu butuh Rp 100.000 buat bayar buku. Kalau ada rezeki, kirim ya. "
               "(Misi baru: Kiriman untuk Adik)"),
    8: ("Dimas", "Bro! Jangan lupa Job Fair di Mal Plaza Jakarta hari 10-12. Syarat lowongan Jakarta "
                 "jadi lebih ringan kalau datang!"),
    13: ("Ibu", "Alhamdulillah, sawah Pak Darmo panen bagus. Ibu dapat bagian buat dijual. Semangat, Nak!"),
    17: ("Pak Kades", "{N}, gimana kabarmu di rantau? Warga desa nunggu kabar baik."),
    19: ("Ibu", "Dua hari lagi, Nak. Apa pun hasilnya, Ibu bangga sama kamu."),
}

MORNING = [
    ("Hujan deras semalam, tidur nggak nyenyak. Energi -15.", {"energy": -15}),
    ("Nemu uang di saku celana lama. Uang +Rp 10.000.", {"money": 10000}),
    ("HP jatuh, layarnya retak. Servis Rp 15.000.", {"money": -15000}),
    ("Nonton video tutorial Excel sampai subuh. Skill +1, Energi -10.", {"skill": 1, "energy": -10}),
    ("Pagi yang biasa saja. Tukang bubur lewat sambil memukul mangkok.", {}),
]
MORNING_CARI = [                         # belum punya kerja tetap
    ("Pagi yang cerah. Semangat cari kerja!", {}),
    ("Info lowongan dari grup WA alumni. Reputasi +1.", {"rep": 1}),
]
MORNING_KERJA = [                        # sudah kerja tetap
    ("Pagi yang cerah. Semangat kerja hari ini!", {}),
    ("Rekan kerja kirim meme lucu di grup kantor. Energi +5.", {"energy": 5}),
    ("Atasan kirim pesan: 'Kerja bagus minggu ini.' Reputasi +1.", {"rep": 1}),
]
MORNING_RANTAU = [                       # tinggal di kota
    ("Tetangga kamar ngajak ngopi pagi. Energi +10.", {"energy": 10}),
    ("Suara klakson dan azan subuh bersahutan. Kota sudah bangun duluan.", {}),
]
MORNING_DESA = [                         # di Desa Rejoso
    ("Ibu bikinin teh hangat sebelum berangkat ke pasar. Energi +10.", {"energy": 10}),
    ("Ayam jago tetangga berkokok tepat di jendela. Bangun lebih pagi.", {}),
]


def morning_pool(st):
    pool = list(MORNING)
    if st.get("job"):
        pool += MORNING_KERJA
    else:
        pool += MORNING_CARI
    pool += MORNING_DESA if st.get("city") == "desa" else MORNING_RANTAU
    return pool


def phone_ok(st, day):
    """Pesan HP terjadwal hanya kalau masih masuk akal dengan keadaan cerita."""
    mq = st.get("mq", 0)
    rantau = st.get("city") != "desa" or mq >= 3
    if day == 3:
        return rantau
    if day == 8:
        return 3 <= mq <= 7
    if day == 17:
        return rantau and not st.get("job")
    if day == 19:
        return not st.get("job") and not st["flags"].get("bab2")
    return True


def new_day(st):
    """Dipanggil saat hari berganti. Mengembalikan daftar kalimat untuk ditampilkan."""
    out = []
    import world
    kd = world.KENDARAAN.get(st.get("kendaraan") or "")
    if kd and st["flags"].pop("naik_hari", False):                 # bensin hari kemarin
        bayar = min(st["money"], kd["bensin"])
        st["money"] -= bayar
        out.append(f"Isi bensin {kd['name'].lower()}: {rupiah(bayar)}.")
    st["day"] += 1
    st["slot"] = 0
    msg, eff = random.choice(morning_pool(st))
    st["money"] = max(0, st["money"] + eff.get("money", 0))
    st["energy"] = max(0, min(100, st["energy"] + eff.get("energy", 0)))
    st["skill"] = min(10, st["skill"] + eff.get("skill", 0))
    st["rep"] += eff.get("rep", 0)
    out.append(msg)
    ph = PHONE.get(st["day"])
    if ph and phone_ok(st, st["day"]):
        who, text = ph
        if st["day"] == 6:
            st["flags"]["ibu_minta"] = True
        text = N(st, text)
        out.append(f"Pesan HP dari {who}: \"{text}\"")
        st.setdefault("phone", []).append([st["day"], who, text])
    if st.get("mq") == 7 and st["day"] > 12:
        st["mq"] = 8
        out.append("Job Fair sudah lewat. Tidak apa-apa, lowongan biasa masih buka!")
    if st.get("job") or st["flags"].get("bab2"):
        import saga
        out += saga.new_day(st)
    else:
        out.append(f"Sisa waktu: {max(0, LAST_DAY - st['day'])} hari.")
    return out


# ------------------------------------------------------------------ ending
def ending_text(st, cid):
    c = world.COMPANIES[cid]
    f = st["flags"]
    body = N(st, world.ENDINGS[cid])
    extra = []
    if f.get("kirim"):
        extra.append("Kiriman uangmu bikin adik tetap bisa sekolah.")
    if all(f.get("beat_" + b) for b in world.BOSSES):
        extra.append("Julukan 'Jagoan Rantau' melekat padamu di tiga kota.")
    if f.get("paman"):
        extra.append("Paman Darto ikut syukuran di kampung.")
    if f.get("sari_done"):
        extra.append("Sari mengirim ucapan selamat: 'Makasih ya, dompetku selamat!'")
    stars = c["tier"] + len(extra)
    return c, body + (" " + " ".join(extra) if extra else ""), min(8, stars)


def tip(owner):
    return random.choice(world.TIPS.get(owner, ["Semangat, Nak!"]))


# ------------------------------------------------------------------ penanda tujuan (untuk peta/GPS)
def _first(city, types):
    for t in types:
        for b in world.CITIES[city]["buildings"]:
            if b["type"] == t:
                return b["id"]
    return None


# kota yang bersebelahan di satu pulau (cukup jalan kaki lewat jalan raya). Kota di Jawa wajib kereta.
NEAR = {frozenset(("balikpapan", "samarinda"))}


def far_station(here, there):
    """Id stasiun/terminal di kota ini kalau tujuan JAUH (perlu kereta/bus); None kalau cukup jalan kaki
    atau beda pulau (urusan kapal ditangani peta)."""
    if here == there or frozenset((here, there)) in NEAR:
        return None
    import island
    if island.ISLAND_OF.get(here) != island.ISLAND_OF.get(there):
        return None
    if not world.route(here, there):
        return None
    return _first(here, ("stasiun", "terminal"))


def first_hop(here, there):
    """Langkah pertama rute terpendek antar kota: ('jalan'|'kereta'|'kapal', kota_berikutnya) atau None."""
    if here == there:
        return None
    from collections import deque
    edges = {c: [] for c in world.CITIES}
    for pair in NEAR:
        a, b = tuple(pair)
        edges[a].append(("jalan", b))
        edges[b].append(("jalan", a))
    for table, mode in ((world.ROUTES, "kereta"), (world.FERRY, "kapal")):
        for pair in table:
            a, b = tuple(pair)
            edges[a].append((mode, b))
            edges[b].append((mode, a))
    first = {here: None}
    q = deque([here])
    while q:
        c = q.popleft()
        for mode, n in sorted(edges.get(c, []), key=lambda e: e[0] != "jalan"):
            if n in first:
                continue
            first[n] = first[c] or (mode, n)
            if n == there:
                return first[n]
            q.append(n)
    return None


def ongkos(here, there):
    """Perkiraan total tiket dari kota ini ke kota tujuan lewat rute terpendek (0 kalau cukup jalan kaki)."""
    total, c = 0, here
    for _ in range(12):
        hop = first_hop(c, there)
        if hop is None:
            break
        mode, nxt = hop
        if mode != "jalan":
            r = world.route(c, nxt, mode == "kapal")
            total += r[0] if r else 0
        c = nxt
    return total


def target(st, open_world=False):
    """(kota, id_bangunan, label) tujuan misi saat ini, atau None."""
    city = st["city"]
    mq = st.get("mq", 0)
    if mq >= 9:
        import saga
        return saga.target(st)

    def go(c, bid, label):
        if c == city or open_world or not far_station(city, c):
            return (city, bid, label)
        stn = far_station(city, c)
        return (city, stn, f"Naik bus/kereta ke {world.CITIES[c]['name']}")
    if st["slot"] >= 3:                     # malam: semua tempat tutup, pulang tidur
        bid = _first(city, ("rumah", "kos", "masjid"))
        return (city, bid, "Tempat tidur") if bid else None
    if mq == 0:
        return go("desa", "balai", "Pak Kades")
    if mq == 1:
        return go("desa", "sawah", "Bantu panen")
    if mq == 2:
        if city == "desa" and not st["flags"].get("merantau") and st["money"] < ONGKOS:
            return go("desa", "sawah", "Uang kurang: bantu panen dulu")
        if city == "desa":
            return ("desa", "terminal_desa", "Naik kapal ke Pulau Jawa")
        return ("bandung", "alun", "Temui Dimas di Bandung")
    if mq == 3:
        return go("bandung", "alun", "Temui Dimas")
    if mq == 4:
        bid = _first(city, ("warung", "ojol"))
        return (city, bid, "Cari uang") if bid and city != "desa" else go("bandung", "warung_bdg", "Cari uang")
    if mq == 5:
        bid = _first(city, ("kursus",))
        return (city, bid, "CV & kursus") if bid else go("bandung", "kursus_bdg", "CV & kursus")
    if mq == 6:
        bid = _first(city, ("karir",))
        return (city, bid, "Melamar kerja") if bid else go("bandung", "karir_bdg", "Melamar kerja")
    if mq == 7 and st["day"] <= 12:
        if st["day"] >= 10:
            return go("jakarta", "mal", "Job Fair")
        bid = _first(city, ("kursus",)) if st.get("skill", 0) < 10 else None
        if bid:
            return (city, bid, "Naikkan Skill")
        kerja = _first(city, ("warung", "ojol", "pelabuhan", "sawah"))
        return (city, kerja, "Sambil menunggu Job Fair (hari 10): cari uang") if kerja else None
    ok = eligible(st)
    if ok:
        import island
        here = island.ISLAND_OF.get(city)

        def reachable(c):                     # sepulau, atau tiket kapalnya terjangkau
            if island.ISLAND_OF.get(c["city"]) == here:
                return True
            hop = first_hop(city, c["city"])
            r = world.route(city, hop[1], hop[0] == "kapal") if hop else None
            return bool(r) and st["money"] >= r[0] + 100000
        near = [c for c in ok if reachable(c)] or ok
        c = max(near, key=lambda c: c["tier"])
        return go(c["city"], _first(c["city"], ("karir",)), f"Lamar {c['pos']}")
    bid = _first(city, ("kursus",)) if st.get("skill", 0) < 10 else None
    if bid:
        return (city, bid, "Naikkan Skill")
    kerja = _first(city, ("warung", "ojol", "pelabuhan", "sawah"))
    return (city, kerja, "Naikkan Reputasi: kerja yang rajin") if kerja else None
