"""Sahabat masa kecil di Desa Rejoso: Bayu (untuk tokoh cewek otomatis jadi Wulan lewat gender.tx/cast).

Obrolan berurutan per tahap cerita (di desa, saat pulang dari rantau, setelah dapat kerja),
mancing bareng di kali, patungan ongkos merantau, dan ikut mengantar di dermaga."""
import random

NAMA = "Bayu"

DESA = [
    [("Bayu", "[ketawa]Woi, {N}! Akhirnya keluar rumah juga. Kirain kamu dipingit Ibumu."),
     ("{N}", "[sedih]Hehe. Lagi pusing, Bay. Mau merantau, tapi ongkosnya belum cukup."),
     ("Bayu", "[kaget]Merantau? Serius? Ke Jawa?"),
     ("{N}", "Serius. Utang Bapak makin banyak. Kalau aku di sini terus, nggak akan selesai."),
     ("Bayu", "[senyum]...Ya sudah. Kalau butuh apa-apa, rumahku cuma di sebelah balai. Kayak biasa.")],
    [("Bayu", "Masih ingat nggak, waktu kita kelas empat nyolong mangga Pak Kades?"),
     ("{N}", "Yang kamu jatuh dari pohon terus pura-pura pingsan biar nggak dimarahi?"),
     ("Bayu", "HAHAHA! Pak Kades sampai panik manggil mantri. Habis itu kita dihukum nyapu masjid seminggu."),
     ("{N}", "Ustadz Hasan sampai hafal muka kita."),
     ("Bayu", "Enak ya, dulu. Masalah paling besar cuma PR matematika.")],
    [("Bayu", "[sedih]Aku sebenarnya juga pengin merantau, tahu."),
     ("{N}", "Terus kenapa nggak ikut?"),
     ("Bayu", "[sedih]Mamakku sakit gula. Kakinya sudah susah jalan. Bapakku sudah nggak ada. Siapa yang jaga?"),
     ("Bayu", "Jadi aku di sini aja. Benerin perahu orang, jualan bensin eceran. Cukuplah buat makan."),
     ("{N}", "[sedih]Bay..."),
     ("Bayu", "[ketawa]Nggak usah sedih gitu mukanya! Makanya kamu yang berhasil. Biar ada yang bisa kuceritain ke anak cucu.")],
    [("Bayu", "[senyum][item:uang]Nih. (menyodorkan lipatan uang lecek) Tiga puluh ribu."),
     ("{N}", "[kaget]Apaan ini? Nggak, Bay. Itu buat obat Mamakmu."),
     ("Bayu", "Obat Mamak sudah kubeli kemarin. Ini sisa jualan bensin. Anggap patungan tiket."),
     ("Bayu", "Nanti kalau kamu sudah sukses, gantinya traktir aku bakso di kota. Yang mangkoknya gede."),
     ("{N}", "[sedih](Tenggorokanmu tercekat.) ...Janji. Bakso paling gede se-Jawa."),
     ("", "Kamu menerima Rp 30.000 dari Bayu.")],
]
RANTAU = [
    [("Bayu", "[ketawa]LHO! {N}! Pulang juga kamu! Sini, sini, cerita! Kota kayak apa?"),
     ("{N}", "Ramai, Bay. Macet. Panas. Copet di mana-mana. Tapi... seru juga."),
     ("Bayu", "[senyum]Kamu kelihatan beda. Lebih... apa ya. Kayak orang kota. Sepatumu bersih."),
     ("{N}", "Sepatunya doang, Bay. Isinya masih anak Rejoso.")],
    [("Bayu", "Kemarin Ibumu nangis di warung Mbok Darmi. Katanya kangen kamu."),
     ("Bayu", "Tenang, aku sering mampir bantu angkat dagangan sayurnya. Dinda juga kuajari naik motor."),
     ("{N}", "Makasih, Bay. Serius. Aku nggak tahu harus bilang apa."),
     ("Bayu", "[senyum]Ya nggak usah bilang apa-apa. Saudara kan begitu.")],
    [("Bayu", "[senyum]Eh, Mamakku sudah bisa jalan pakai tongkat sekarang. Rutin cek di puskesmas."),
     ("{N}", "Alhamdulillah, Bay!"),
     ("Bayu", "[senyum]Aku juga lagi nabung buat buka bengkel perahu kecil. Kalau sudah jadi, kamu orang pertama yang kukabari.")],
]
KERJA = [
    [("Bayu", "Kerja tetap?! Di kantor?! Pakai seragam?!"),
     ("{N}", "Iya, Bay. Akhirnya."),
     ("Bayu", "[ketawa](memelukmu sampai sesak) AKU BILANG JUGA APA! Anak Rejoso bisa!"),
     ("Bayu", "[ketawa]Ingat utangmu: bakso. Mangkok gede. Dua porsi."),
     ("{N}", "Tiga porsi. Plus es teh.")],
    [("Bayu", "[ketawa]Bengkel perahuku jadi, {N}. Kecil, cuma kandang di pinggir kali. Tapi punyaku sendiri."),
     ("Bayu", "Papan namanya kutulis: 'Bengkel Bayu, Cabang Rejoso'. Biar kayak ada cabang lain."),
     ("{N}", "Nanti cabang keduanya di kota. Aku yang cari tempatnya."),
     ("Bayu", "[ketawa]Nah, gitu dong. Kita sukses bareng.")],
]


def talk(st):
    """Obrolan berikutnya dengan Bayu sesuai tahap cerita (+10 energi, sekali sehari)."""
    f = st["flags"]
    mq = st.get("mq", 0)
    if st.get("job"):
        pool, key = KERJA, "bayu_k"
    elif f.get("merantau") or mq >= 3:
        pool, key = RANTAU, "bayu_r"
    else:
        pool, key = DESA, "bayu_d"
    n = f.get(key, 0)
    if n < len(pool):
        f[key] = n + 1
        lines = list(pool[n])
        if key == "bayu_d" and n == len(DESA) - 1 and not f.get("bayu_uang"):
            f["bayu_uang"] = True
            st["money"] += 30000
    else:
        lines = [random.choice([
            ("Bayu", "Jangan lupa makan, {N}. Kurus-kurus nanti dikira nggak dikasih makan sama kota."),
            ("Bayu", "[senyum]Mancing yuk, kalau sempat. Ikan wader di kali lagi banyak."),
            ("Bayu", "[senyum]Kalau kangen kampung, telepon aku. Biar kuputerin suara jangkrik."),
            ("Bayu", "[ketawa]Pak Kades nanyain kamu terus. Katanya mau dijadiin contoh di pidato tujuh belasan."),
        ])]
    day = str(st["day"])
    if f.get("bayu_talk_day") != day:
        f["bayu_talk_day"] = day
        st["energy"] = min(100, st["energy"] + 10)
        lines.append(("", "Ketawa bareng sahabat lama. Energi +10."))
    f["bayu_met"] = True
    import phone
    phone.bump(st, "bayu", 5, "ngobrol")
    return lines


def at_teman(scene, b):
    from scenes import Menu
    from engine import rupiah
    st = scene.st
    f = st["flags"]
    if st["slot"] >= 3:
        scene.say([("", "Rumah Bayu sudah gelap. Dari dalam terdengar dengkuran keras."),
                   ("{N}", "(Masih sama kayak dulu. Besok saja ke sini.)")])
        return
    import gender
    if gender.is_p(st):                       # tokoh cewek: main dakon bareng Wulan di teras, bukan mancing
        main = ("Main dakon bareng Bayu di teras (-10 energi)", "dakon", st["energy"] >= 10 and st["slot"] < 3)
    else:
        main = ("Mancing bareng di kali (-15 energi)", "mancing", st["energy"] >= 15 and st["slot"] < 3)
    opts = [("Ngobrol dengan Bayu", "talk"), main]
    opts.append(("Batal", "no"))
    info = ["Sahabatmu sejak kecil. Tinggal dengan Mamaknya yang sakit."]

    def pick(v):
        if v == "talk":
            scene.say(talk(st))
        elif v == "dakon":
            g = scene.game

            def mulai_dakon():
                import gender
                import world
                from dakon import DakonScene
                g.change(DakonScene(g, dakon_done(scene), gender.cast("Bayu"),
                                    world.LOOKS.get(gender.cast("Bayu")), "MAIN DAKON BARENG " + gender.cast("Bayu").upper()))
            if not f.get("bayu_dakon"):
                f["bayu_dakon"] = True
                scene.say([("Bayu", "[ketawa]Dakon? Ayo! Papannya masih ada, warisan Mbah. Bijinya kecik sawo."),
                           ("Bayu", "Yang kalah nyapu teras, ya. Dulu kamu sering kalah, lho!")], mulai_dakon)
            else:
                mulai_dakon()
        elif v == "mancing":
            from minigames import TimingScene
            g = scene.game

            def start():
                import gender
                import world
                from minigames3 import FishingScene
                g.change(FishingScene(g, mancing_done(scene), 0.6 * scene.pay(), "MANCING BARENG BAYU",
                                      buddy=world.LOOKS.get(gender.cast("Bayu"))))
            if not f.get("bayu_mancing"):
                f["bayu_mancing"] = True
                scene.say([("Bayu", "[ketawa]Ayo! Tempat biasa, di bawah jembatan bambu. Yang dapat paling sedikit bayar es."),
                           ("Bayu", "Ikannya dijual ke Mbok Darmi. Lumayan buat tambahan.")], start)
            else:
                start()
    scene.menu = Menu(b["name"].upper(), opts, pick, lambda: None, info)


def dakon_done(scene):
    def done(r):
        st = scene.st
        st["energy"] = max(0, st["energy"] - 10)
        scene.next_slot()
        a, b = r["skor"]
        if r["menang"]:
            hasil = "Kamu menang! Bayu manyun, lalu ngambil sapu buat nyapu teras."
        elif r.get("seri"):
            hasil = "Seri! Kalian nyapu teras berdua sambil ketawa."
        else:
            hasil = "Bayu menang! Kamu nyapu teras, Bayu ngeledek dari kursi."
        st["flags"]["dakon_n"] = st["flags"].get("dakon_n", 0) + 1
        import phone
        phone.bump(st, "bayu", 8, "dakon")
        scene.result("DAKON SELESAI", [f"Lumbungmu {a} biji, lumbung Bayu {b} biji.", hasil,
                                        "Hati senang, rasanya seperti kecil lagi."])
    return done


def mancing_done(scene):
    def done(r):
        from engine import rupiah
        st = scene.st
        st["money"] += r["money"]
        st["energy"] = max(0, st["energy"] - 15)
        scene.next_slot()
        fish = r.get("fish", [])
        bayu = random.randint(1, 4)
        lines = [f"Ikan dapat: {len(fish)} ekor" + (f" ({', '.join(fish)})" if fish else "") + ".",
                 f"Dijual ke Mbok Darmi: {rupiah(r['money'])}."]
        if len(fish) > bayu:
            lines.append(f"Bayu cuma dapat {bayu}. Dia yang bayar es teh!")
        elif len(fish) < bayu:
            lines.append(f"Bayu dapat {bayu}. Es teh traktiranmu, hehe.")
        else:
            lines.append("Seri! Es tehnya patungan.")
        st["flags"]["mancing_n"] = st["flags"].get("mancing_n", 0) + 1
        import phone
        phone.bump(st, "bayu", 8, "mancing")
        scene.result("MANCING SELESAI", lines)
    return done


def pamitan_lines(st):
    """Bayu ikut mengantar di dermaga kalau sudah ketemu."""
    if not st["flags"].get("bayu_met"):
        return []
    return [("Bayu", "[kaget]WOI, TUNGGU! (berlari terengah-engah) Hampir telat aku, nungguin Mamak minum obat."),
            ("Bayu", "[senyum][item:kaos]Nih, kaos tim bola kita waktu SD. Masih muat nggak, ya? Bawa aja. Biar ingat kampung."),
            ("{N}", "[sedih]Bay... jagain Ibu sama Dinda, ya."),
            ("Bayu", "[ketawa]Tanpa disuruh. Sudah, sana. Jangan nangis, malu sama kapal.")]
