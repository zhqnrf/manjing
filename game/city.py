"""Kota: jalan-jalan, masuk tempat, ngobrol, misi, siklus hari."""
import random
import pygame

from engine import (pill, font, diff_of, W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE,
                    BLUE, CONFIRM, BACK, LEFT, RIGHT, UP, DOWN, text, wrap, panel, bar, rupiah,
                    save_game, SLOTS)
from scenes import Scene, Menu, ResultScene, EndingScene, TitleScene, DialogScene
import sprites as sp
import buildings as bl
import world
import story
import data

GROUND = bl.GROUND
WALK_Y = 149
FOOD = 15000


def door_x(b):
    return b["x"] + b["w"] // 2


def city_of(st):
    return world.CITIES.get(st.get("city"), world.CITIES["desa"])


def find_building(st, btype):
    for b in city_of(st)["buildings"]:
        if b["type"] == btype:
            return b
    return None


def stand_npc(st, b):
    import gender
    return gender.cast(_stand_npc(st, b))


def _stand_npc(st, b):
    """Tokoh yang berdiri di depan bangunan (nama, sisi x)."""
    t = b["type"]
    f = st["flags"]
    slot = st["slot"]
    if b.get("id") == "ronda_desa":
        if slot >= 2 and st.get("mq", 0) >= 3 and not f.get("bapak_berubah") and not f.get("bapak_pergi"):
            return "Bapak"
        return None
    if t in ("warung", "ronda") and slot < 3:
        return b.get("owner")
    if t == "ojol" and slot < 3:
        return "Bang Jali"
    if t == "rumah":
        if slot == 3:
            return None                                   # malam: semua di dalam rumah
        if st.get("job") and st.get("mq", 0) <= 13:
            return "Bapak"
        return "Dinda"                                    # siang: Ibu di pasar, Dinda menyapu halaman
    if t == "pasar" and slot < 3:
        return "Ibu"
    if t == "teman" and slot < 3:
        return "Bayu"
    if t == "bengkel" and slot < 3:
        return "Bang Udin"
    if t == "tambang" and slot < 3:
        return "Mandor Herman"
    if t == "sawit" and slot < 3:
        return "Pak Lansau"
    if t == "kedai" and slot < 3:
        return "Laras"
    if t == "taman" and st.get("mq", 0) == 10:
        return "Rani"
    if t == "balai" and slot < 3:
        return b.get("owner") or "Pak Kades"
    if t == "sawah" and slot < 3:
        return "Pak Darmo"
    if t == "taman" and (st.get("mq", 0) == 3 or (st.get("mq", 0) > 3 and slot < 3)):
        return "Dimas"
    if t == "mall" and slot < 3:
        return b.get("owner") or "Sari"
    if t == "kos" and b.get("owner") == "Paman Darto":
        return "Paman Darto"
    if t == "kos" and slot < 3:
        return b.get("owner")
    if t == "masjid" and st["city"] == "desa":
        return "Ustadz Hasan"
    if t == "gang" and slot == 3 and f.get("boss_day_" + b["boss"]) != st["day"]:
        return "@" + b["boss"]
    return None


CITY_TRACK = {"desa": "desa", "bandung": "kota", "jakarta": "kota", "surabaya": "kota",
              "nusa": "pulau", "balikpapan": "pulau", "samarinda": "pulau", "tanjung": "kota", "makassar": "pulau"}


BAU = 35            # di bawah ini badan dianggap bau (lalat, baju lusuh, ditolak HRD)


class StreetScene(Scene):
    def track(self):
        return CITY_TRACK.get(self.st.get("city"), "kota")

    def __init__(self, game, intro=False, arrived=False):
        super().__init__(game)
        st = self.st
        self.city = city_of(st)
        self.px = float(max(10, min(self.city["w"] - 10, st.get("x", 150))))
        self.face = 1
        self.walking = False
        self.menu = None
        self.talk = None
        self.journal = None
        self.bigmap = None
        self.toasts = []
        rng = random.Random()
        n = 6 if st["city"] == "desa" else 11
        self.npcs = [{"x": rng.uniform(0, self.city["w"]), "d": rng.choice([-1, 1]),
                      "v": rng.uniform(0.25, 0.55), "lk": sp.random_look(rng), "pause": 0}
                     for _ in range(n)]
        self.cars = []
        self.car_t = 60
        if intro:
            self.toast("A/D atau Panah: jalan.  E: masuk / ngobrol.  TAB: Buku Catatan.  P: Peta.")
            self.toast("Ikuti bintang kuning di radar & panah di layar untuk menuju tujuan misi.")
        if arrived:
            self.arrival()
        self.check_quests()

    # ------------------------------------------------------------ utilitas
    @property
    def settings(self):
        return getattr(self.game, "settings", {})

    def toast(self, msg):
        self.toasts.append([msg, 260])

    def near(self):
        for b in self.city["buildings"]:
            if abs(self.px - door_x(b)) < max(18, b["w"] // 4):
                return b
        return None

    def back_to_city(self):
        self.game.change(CityScene(self.game))

    def result(self, title, lines, good=True):
        self.check_quests(silent=True)
        save_game(self.st)
        self.game.change(ResultScene(self.game, title, lines, self.back_to_city, good, place=self.place_type()))

    def place_type(self):
        """Jenis bangunan yang sedang dimasuki (untuk latar layar hasil), atau None di luar."""
        b = getattr(self, "inside", None)
        return b.get("type") if isinstance(b, dict) else None

    def say(self, raw, then=None):
        """raw: list (pembicara, teks). Tampil di atas kota."""
        self.talk = {"lines": story.lines(self.st, raw), "i": 0, "chars": 0, "then": then}
        self.on_talk_line()

    def on_talk_line(self):
        """Baris dialog baru tampil: munculkan kartu barang kalau ada yang diberikan."""
        import hadiah
        import portrait
        tk = self.talk
        if tk and tk["i"] < len(tk["lines"]):
            msg = tk["lines"][tk["i"]][1]
            if msg in portrait.ITEM_OF:
                hadiah.show(portrait.ITEM_OF[msg])
                gal = self.st.setdefault("galeri", [])
                if portrait.ITEM_OF[msg] not in gal:
                    gal.append(portrait.ITEM_OF[msg])
            else:
                hadiah.fade()

    def next_slot(self, n=1):
        self.st["slot"] = min(3, self.st["slot"] + n)
        self.st["bersih"] = max(0, self.st.get("bersih", 100) - 12 * n)      # makin bau setelah beraktivitas

    def mandi(self, where="kos"):
        """Mandi: badan bersih lagi + sedikit segar."""
        st = self.st
        from minigames4 import MandiScene
        g = self.game

        def done():
            st["bersih"] = 100
            st["energy"] = min(100, st["energy"] + 5)
            g.change(CityScene(g))
            g.next_scene.toast("Segar! Badan bersih lagi. Energi +5")
        g.change(MandiScene(g, done))

    def can_work(self, energy):
        st = self.st
        if st["slot"] >= 3:
            self.toast("Sudah malam, tempat ini tutup. Tidur dulu, besok lanjut.")
            self.sfx.play("bad")
            return False
        if st["energy"] < energy:
            self.toast(f"Energi kurang (butuh {energy}). Istirahat di masjid atau tidur.")
            self.sfx.play("bad")
            return False
        return True

    def pay(self, b=None):
        return (b.get("pay", 1.0) if b else 1.0) * diff_of(self.st)["pay"]

    def check_quests(self, silent=False):
        st = self.st
        f = st["flags"]
        msgs = []
        if st.get("mq") == 1 and st["money"] >= 200000:
            story.advance(st, 2)
            msgs.append("Ongkos cukup! Pamit ke Ibu, lalu naik kapal di Pelabuhan Rejoso.")
        if st.get("mq") == 4 and st["stats"].get("kerja", 0) >= 1 and st["city"] != "desa":
            story.advance(st, 5)
            msgs.append("Misi selesai: Uang Pertama!")
        if st.get("mq") == 5 and st["cv"] and st["skill"] >= 1:
            story.advance(st, 6)
            msgs.append("Misi selesai: Modal Melamar!")
        if f.get("siti_n", 0) >= 3 and not f.get("siti_letter"):
            f["siti_letter"] = True
            st["rep"] += 2
            msgs.append("Bu Siti kasih surat rekomendasi! Reputasi +2, syarat lowongan Bandung lebih ringan.")
        if all(f.get("beat_" + b) for b in world.BOSSES) and not f.get("jagoan"):
            f["jagoan"] = True
            st["rep"] += 3
            msgs.append("Misi selesai: Jagoan Rantau! Reputasi +3.")
        if st.get("mq", 0) >= 9:                   # utang bisa lunas lewat cincin Ibu / penagih, bukan cuma HP
            import saga
            msgs += saga.progress(st)
        if not silent:
            for m in msgs:
                self.toast(m)
                self.sfx.play("win")
        else:
            for m in msgs:
                st.setdefault("pending", []).append(m)
        for m in st.pop("pending", []) if not silent else []:
            self.toast(m)

    def lose_day_check(self):
        st = self.st
        if story.kalah_waktu(st):
            import saga
            saga.ending(self, "pulang")
            return True
        return False

    # ------------------------------------------------------------ update
    def update(self):
        super().update()
        st = self.st
        for tm in self.toasts:
            tm[1] -= 1
        self.toasts = [t for t in self.toasts if t[1] > 0][-3:]

        if self.talk:
            self.update_talk()
            return
        if self.journal is not None:
            self.update_journal()
            return
        if self.bigmap is not None:
            if self.bigmap.update(self.inp, self.sfx):
                self.bigmap = None
            return
        if self.menu:
            m = self.menu
            m.update(self.inp, self.sfx)
            if m.done and self.menu is m:
                self.menu = None
            return
        if self.inp.p(BACK):
            self.pause_menu()
            return
        if self.inp.p(pygame.K_TAB, pygame.K_q):
            self.journal = 0
            self.sfx.play("select")
            return
        if self.inp.p(pygame.K_p):
            import gamemap
            self.bigmap = gamemap.BigMap(self)
            self.sfx.play("select")
            return

        dx = (1 if self.inp.h(RIGHT) else 0) - (1 if self.inp.h(LEFT) else 0)
        run = self.inp.h(pygame.K_LSHIFT, pygame.K_RSHIFT)
        self.walking = dx != 0
        if dx:
            self.face = dx
            self.px = max(10, min(self.city["w"] - 10, self.px + dx * (2.2 if run else 1.4)))
        st["x"] = int(self.px)

        if self.inp.p(CONFIRM):
            b = self.near()
            if b:
                self.sfx.play("select")
                getattr(self, "at_" + b["type"])(b)

        for n in self.npcs:
            if n["pause"] > 0:
                n["pause"] -= 1
                continue
            n["x"] += n["d"] * n["v"]
            if n["x"] < -10 or n["x"] > self.city["w"] + 10 or random.random() < 0.002:
                n["d"] *= -1
            if random.random() < 0.003:
                n["pause"] = random.randint(40, 120)

        self.car_t -= 1
        if self.car_t <= 0:
            self.car_t = random.randint(70, 180) if st["city"] != "desa" else random.randint(200, 400)
            d = random.choice([-1, 1])
            kinds = ["car", "car", "motor", "motor"]
            if st["city"] == "bandung":
                kinds.append("angkot")
            if st["city"] == "desa":
                kinds = ["motor", "motor", "car"]
            kind = random.choice(kinds)
            col = random.choice([(200, 60, 60), (60, 120, 200), (230, 230, 230), (40, 40, 40), (240, 200, 60)])
            if kind == "angkot":
                col = (40, 160, 200)
            x = -50 if d > 0 else self.city["w"] + 10
            self.cars.append({"x": x, "d": d, "v": random.uniform(1.2, 2.4), "k": kind, "c": col})
        for c in self.cars:
            c["x"] += c["d"] * c["v"]
        self.cars = [c for c in self.cars if -80 < c["x"] < self.city["w"] + 80]

    def update_talk(self):
        tk = self.talk
        who, msg = tk["lines"][tk["i"]]
        speed = [1, 2, 4][self.settings.get("text_speed", 1)]
        if tk["chars"] < len(msg):
            tk["chars"] += speed
            if self.t % 4 == 0:
                self.sfx.play("blip")
        if self.inp.p(CONFIRM) or self.inp.p(BACK):
            if tk["chars"] < len(msg) and not self.inp.p(BACK):
                tk["chars"] = len(msg)
            else:
                tk["i"] += 1
                tk["chars"] = 0
                if tk["i"] >= len(tk["lines"]) or self.inp.p(BACK):
                    import hadiah
                    hadiah.fade()
                    then = tk["then"]
                    self.talk = None
                    if then:
                        then()
                else:
                    import fx
                    fx.on_line(tk["lines"][tk["i"]][1])
                    self.on_talk_line()

    def update_journal(self):
        if self.inp.p(LEFT):
            self.journal = (self.journal - 1) % 3
            self.sfx.play("page")
        elif self.inp.p(RIGHT):
            self.journal = (self.journal + 1) % 3
            self.sfx.play("page")
        elif self.inp.p(pygame.K_TAB, pygame.K_q, pygame.K_ESCAPE, pygame.K_RETURN):
            self.journal = None

    # ------------------------------------------------------------ cerita
    def arrival(self):
        st = self.st
        f = st["flags"]
        c = st["city"]
        st["stats"]["jalan"] = st["stats"].get("jalan", 0) + 1
        if c in ("bandung", "jakarta", "surabaya") and st.get("mq", 0) <= 2:
            story.advance(st, 3)
        if c in ("bandung", "jakarta", "surabaya") and not f.get("copet"):
            f["copet"] = True
            import kisah
            veh = st.get("last_veh", "Kapal")
            by_ship = veh == "Kapal"
            # Pak Sarip hanya di dek kapal; kalau tiba naik kereta/bus, ceritanya menyesuaikan
            first = kisah.sarip_lines(st) if by_ship else []
            place = {"Kapal": "Pelabuhan", "Kereta": "Stasiun", "Bus": "Terminal"}.get(veh, "Terminal")
            alight = {"Kapal": "kapal", "Kereta": "kereta", "Bus": "bus"}.get(veh, "kendaraan")
            story.advance(st, 3)
            save_game(st)                  # adegan ini tidak terulang kalau game ditutup di tengah jalan
            self.say(first + [("", f"{world.CITIES[c]['name']}, Pulau Jawa. Kota rantau pertamamu. {place} sesak dan bising."),
                      ("", f"Turun dari {alight}... tiba-tiba seseorang menyenggol {{N}} dengan keras."),
                      ("{N}", "[kaget]Hei! Dompetku! COPEEET!"),
                      ("Copet Terminal", "[ketawa]Hehehe, anak kampung. Mau ngejar? Sini kalau berani!")],
                     self.fight_copet)
            return
        if c == "nusa" and not f.get("visit_nusa"):
            f["visit_nusa"] = True
            self.say([("", "Nusa Indah. Pasir putih, air sebening kaca, dan perahu nelayan berderet di dermaga."),
                      ("{N}", "(Indah sekali. Suatu hari aku mau ajak Ibu ke sini.)")])
        elif c == "jakarta" and not f.get("visit_jkt"):
            f["visit_jkt"] = True
            self.say([("", "Jakarta. Gedung-gedung tinggi, klakson di mana-mana, dan udara yang... hangat."),
                      ("{N}", "Wah, kota ini besar sekali. Harus hemat, kosnya pasti mahal.")])
        elif c == "balikpapan" and not f.get("visit_bpp"):
            f["visit_bpp"] = True
            self.say([("", "Balikpapan, Pulau Kalimantan. Cerobong kilang minyak berasap di kejauhan, truk tambang lalu-lalang."),
                      ("{N}", "(Pulau ini besar sekali. Katanya gaji di sini tinggi... tapi kerjanya juga keras.)"),
                      ("", "Tempat baru: Tambang Batu Bara, Bengkel, Klinik, dan bus ke Samarinda di Terminal Batu Ampar.")])
        elif c == "samarinda" and not f.get("visit_smd"):
            f["visit_smd"] = True
            self.say([("", "Samarinda. Sungai Mahakam yang lebar membelah kota, kapal tongkang batu bara lewat pelan-pelan."),
                      ("{N}", "(Di seberang sana kebun sawit sejauh mata memandang.)")])
        elif c == "surabaya" and not f.get("visit_sby"):
            f["visit_sby"] = True
            self.say([("", "Surabaya, Kota Pahlawan. Angin laut dari Tanjung Perak terasa panas."),
                      ("{N}", "Rumah Paman Darto katanya dekat stasiun. Coba cari, ah.")])

    def fight_copet(self):
        from fight import FightScene
        st = self.st
        lv = max(1, 1 + diff_of(st)["cpu"])
        self.game.change(FightScene(self.game, data.player_fighter(st), data.fighter("copet"), cpu=True,
                                    on_end=self.copet_done, level=lv, arena="terminal"))

    def copet_done(self, winner):
        st = self.st
        if winner == 0:
            st["rep"] += 1
            st["stats"]["menang"] += 1
            self.result("COPET KABUR!", ["Dompetmu berhasil direbut lagi. Warga terminal tepuk tangan.",
                                         "Reputasi +1. Sekarang cari Dimas di Alun-Alun Bandung."])
        else:
            lost = min(st["money"], 30000)
            st["money"] -= lost
            st["stats"]["kalah"] += 1
            self.result("DOMPET MELAYANG...", [f"Copet kabur membawa {rupiah(lost)}.",
                                               "Untung masih ada sisa. Cari Dimas di Alun-Alun Bandung."],
                        good=False)

    # ------------------------------------------------------------ menu jeda
    def pause_menu(self):
        def pick(v):
            if v == "save":
                self.toast("Game tersimpan." if save_game(self.st) else "Gagal menyimpan.")
            elif v == "settings":
                from scenes import SettingsScene
                save_game(self.st)
                self.game.change(SettingsScene(self.game, back=lambda: self.game.change(CityScene(self.game))))
            elif v == "help":
                from scenes import HelpScene
                save_game(self.st)
                self.game.change(HelpScene(self.game, back=lambda: self.game.change(CityScene(self.game))))
            elif v == "menu":
                save_game(self.st)
                self.game.change(TitleScene(self.game))
        hp = ("Buka HP (H)", "hp")
        base_opts = [("Lanjut main", "back"), ("Buku Catatan (TAB)", "journal")] + ([hp] if hp else [])
        self.menu = Menu("JEDA", base_opts + [
                                  ("Simpan game", "save"), ("Tata cara main", "help"),
                                  ("Pengaturan", "settings"), ("Simpan & ke menu utama", "menu")],
                         lambda v: (setattr(self, "journal", 0) if v == "journal" else
                                    (setattr(self, "phone", __import__("phone").Phone(self)) if v == "hp" else pick(v))),
                         lambda: None, [f"Profil: {self.st.get('name')}   Hari {self.st['day']}/{story.LAST_DAY}"])

    # ------------------------------------------------------------ tidur
    def sleep(self, cost, energy=100, where="kos"):
        st = self.st
        lines = []
        e0 = st["energy"]
        hungry = False
        if cost:
            st["money"] -= cost
            lines.append(f"Bayar penginapan {rupiah(cost)}.")
        food = 0 if where in ("rumah",) else FOOD
        if food and where == "kos" and st["flags"].get("sambal_bisa"):
            food = max(0, food - 5000)
            lines.append("Kamu masak nasi + sambal teri resep Ibu. Hemat!")
        if food and st["money"] >= food:
            st["money"] -= food
            lines.append(f"Makan malam nasi telur {rupiah(food)}.")
        elif food:
            energy = min(energy, 55)
            hungry = True
            lines.append("Nggak ada uang buat makan. Tidur sambil menahan lapar...")
        elif where == "rumah":
            lines.append("Ibu masak sayur lodeh kesukaanmu. Gratis!")
        st["energy"] = energy
        st["bersih"] = max(0, st.get("bersih", 100) - 25)
        if st["bersih"] < 35:
            lines.append("Badanmu lengket dan bau. Waktunya mandi!")
        lines += story.new_day(st)
        import akhir
        lines += akhir.lelah(st, e0, hungry, where)
        if where == "rumah":
            import rumah_ibu
            lines += rumah_ibu.tidur(st)
        if akhir.habis(st):
            akhir.tragic(self)
            return
        if self.lose_day_check():
            return
        import senja
        senja.after_sleep(self, f"HARI KE-{st['day']}", lines)

    # ------------------------------------------------------------ tempat-tempat
    def at_rumah(self, b):
        st = self.st
        f = st["flags"]
        opts = [("Tidur (gratis, energi penuh)", "sleep"), ("Ngobrol dengan Ibu", "talk"),
                ("Mandi" + (" (badan bau!)" if st.get("bersih", 100) < 35 else ""), "mandi")]
        if st["slot"] >= 2 and f.get("masak_day") != st["day"]:
            opts.insert(1, ("Masak sambal teri bareng Ibu", "masak"))
        if f.get("ibu_minta") and not f.get("kirim"):
            opts.append(("Kasih Ibu Rp 100.000 untuk adik", "give", st["money"] >= 100000))
        import ayam
        import rumah_ibu
        opts += rumah_ibu.opsi_rumah(st)
        opts += ayam.opsi_rumah(st)
        opts.append(("Ganti baju (lemari)", "lemari"))
        opts += [("Simpan game", "save"), ("Batal", "no")]

        def pick(v):
            if rumah_ibu.pilih(self, v):
                return
            if v == "lemari":
                import baju
                baju.menu_lemari(self)
                return
            if v == "kandang":
                ayam.menu_kandang(self)
            elif v == "sleep":
                self.sleep(0, 100, "rumah")
            elif v == "talk":
                if st.get("mq", 0) == 0:
                    self.say([("Ibu", "Jangan lupa minta surat ke Pak Kades di Balai Desa, Nak.")])
                else:
                    import ibu
                    extra = []
                    if st.get("mq", 0) <= 2:
                        extra = [("Ibu", "Ingat, tiket kapal Rp 150.000 plus bekal. Kumpulkan Rp 200.000 dulu, ya.")]
                    self.say(ibu.talk(st) + extra + rumah_ibu.ngobrol(st))
            elif v == "give":
                self.give_mom()
            elif v == "masak":
                self.masak_ibu()
            elif v == "mandi":
                self.mandi("rumah")
            elif v == "save":
                self.toast("Game tersimpan." if save_game(st) else "Gagal menyimpan.")
        self.menu = Menu("RUMAH", opts, pick, lambda: None)

    def give_mom(self):
        st = self.st
        st["money"] -= 100000
        st["flags"]["kirim"] = True
        st["rep"] += 1
        self.sfx.play("coin")
        self.say([("Ibu", "Alhamdulillah... Terima kasih, Nak. Adikmu pasti senang. (Reputasi +1)")])

    def at_balai(self, b):
        st = self.st
        if b.get("id") != "balai":                    # Balai Kota / Kantor Gubernur / Istana
            import politik
            if politik.at_kantor(self, b):
                return
        if st.get("mq", 0) == 0:
            story.advance(st, 1)
            self.say([("Pak Kades", "Oh, {N}! Mau merantau? Bagus, anak muda harus berani."),
                      ("Pak Kades", "Ini surat pengantar dari desa. Jangan sampai hilang, ya."),
                      ("Pak Kades", "Pulau Jawa itu di seberang laut. Tiket kapal Rp 150.000 plus bekal, kumpulkan Rp 200.000. Pak Darmo lagi butuh orang buat panen."),
                      ("", "Kamu dapat SURAT PENGANTAR. Misi baru: Ongkos Merantau.")])
        else:
            import kades
            if kades.at_balai(self):                  # Pilkades, kantor kades, Pilwalkot
                return
            import rumah_ibu
            if rumah_ibu.at_balai(self):              # rumah Ibu lengkap: tawaran pulang membangun desa
                return
            self.say([("Pak Kades", random.choice([
                "Warga desa mendoakanmu, {N}. Pulang bawa kabar baik, ya!",
                "Di kota itu banyak godaan. Pegang teguh kejujuran.",
                "Kalau lamaran ditolak, jangan patah semangat. Bapak dulu ditolak 7 kali!"]))])

    def at_sawah(self, b):
        st = self.st
        if not self.can_work(20):
            return
        from minigames import TimingScene
        g = self.game

        def start():
            g.change(TimingScene(g, "PANEN PADI", "Tekan SPASI saat penanda di zona hijau untuk memotong padi!",
                                 "sawah", int(3000 * self.pay()), self.timing_done("sawah")))
        if not st["flags"].get("darmo"):
            st["flags"]["darmo"] = True
            self.say([("Pak Darmo", "[senyum]{N}! Mau bantu panen? Bapak bayar per ikat padi yang rapi."),
                      ("Pak Darmo", "Tekan SPASI pas penandanya di hijau. Kuning juga boleh, tapi kurang rapi.")],
                     start)
        else:
            start()

    def ronda(self):
        st = self.st
        f = st["flags"]
        f["ronda_day"] = st["day"]
        g = self.game
        from minigames3 import RondaScene

        def done(r):
            st["money"] += r["money"]
            st["energy"] = max(0, st["energy"] - 15)
            n = r["perfect"]
            f["maling_n"] = f.get("maling_n", 0) + n
            lines = [f"Maling tertangkap: {n}. Uang rokok dari Pak RT: {rupiah(r['money'])}."]
            if n >= 3:
                st["rep"] += 1
                lines.append("Warga lega, jemuran aman. Reputasi +1")
            if f["maling_n"] >= 5 and not f.get("ronda_jagoan"):
                f["ronda_jagoan"] = True
                st["rep"] += 1
                lines.append("Misi selesai: Penjaga Kampung! Pak RT bangga. Reputasi +1")
            self.result("RONDA SELESAI", lines)

        def start():
            g.change(RondaScene(g, done))
        if not f.get("ronda_met"):
            f["ronda_met"] = True
            self.say([("Pak RT", "Pas sekali kamu lewat. Seminggu ini jemuran warga hilang terus."),
                      ("Pak RT", "Malingnya suka sembunyi di semak. Bawa senter ini, kita sergap!"),
                      ("{N}", "[senyum]Siap, Pak! Saya bantu.")], start)
        else:
            start()

    def masak_ibu(self):
        st = self.st
        f = st["flags"]
        f["masak_day"] = st["day"]
        g = self.game
        from minigames3 import SambalScene

        def done(r):
            sc = r["score"]
            st["energy"] = min(100, st["energy"] + 25)
            first = not f.get("sambal_bisa")
            f["sambal_bisa"] = True
            lines = [f"Nilai sambal: {sc}/100.", "Makan malam bareng Ibu & Dinda. Energi +25."]
            if sc >= 80:
                st["rep"] += 1
                lines.append("Ibu: \"Ini baru sambal! Persis buatan Ibu.\" Reputasi +1")
            elif sc < 50:
                lines.append("Dinda: \"Kak, ini pedesnya kebangetan!\" Semua ketawa.")
            if first:
                lines.append("Resep baru: Sambal Teri Ibu. Di kos, masak sendiri hemat Rp 5.000 tiap malam.")
            self.result("MASAK BARENG IBU", lines)

        def start():
            g.change(SambalScene(g, done))
        if not f.get("sambal_bisa"):
            self.say([("Ibu", "[senyum]Sini, Nak. Mumpung masih di rumah, Ibu ajari bikin sambal teri."),
                      ("Ibu", "[senyum]Nanti di rantau nggak ada yang masakin. Minimal bisa bikin sambal."),
                      ("{N}", "[senyum]Siap, Bu! Aku perhatikan.")], start)
        else:
            start()

    def start_mini(self, kind, b):
        """Minigame tambahan (minigames2): sortir paket / tukang parkir."""
        import minigames2 as m2
        g = self.game
        energy = {"sortir": 20, "parkir": 15}[kind]
        if not self.can_work(energy):
            return
        title = {"sortir": "SORTIR PAKET SELESAI", "parkir": "SHIFT PARKIR SELESAI"}[kind]

        def done(r):
            st = self.st
            st["money"] += r["money"]
            st["energy"] = max(0, st["energy"] - energy)
            st["stats"]["kerja"] = st["stats"].get("kerja", 0) + 1
            self.next_slot()
            lines = [f"Upah: {rupiah(r['money'])}"]
            if r["perfect"] >= (14 if kind == "sortir" else 4):
                st["rep"] += 1
                lines.append("Kerjamu rapi sekali! Reputasi +1")
            self.result(title, lines)
        cls = m2.SortirScene if kind == "sortir" else m2.ParkirScene
        g.change(cls(g, done, self.pay(b)))

    def timing_done(self, kind):
        def done(r):
            st = self.st
            st["money"] += r["money"]
            st["energy"] = max(0, st["energy"] - 20)
            st["stats"]["kerja"] = st["stats"].get("kerja", 0) + 1
            self.next_slot()
            lines = [f"Sempurna {r['perfect']}, bagus {r['good']}, meleset {r['miss']}.",
                     f"Upah: {rupiah(r['money'])}"]
            if r["perfect"] >= 8:
                st["rep"] += 1
                lines.append("Kerjamu rapi sekali! Reputasi +1")
            self.result({"sawah": "PANEN SELESAI", "nelayan": "MELAUT SELESAI", "tambang": "SHIFT TAMBANG SELESAI",
                         "sawit": "PANEN SAWIT SELESAI", "bengkel": "SERVIS SELESAI"}.get(kind, "KERJA DI PELABUHAN SELESAI"),
                        lines)
        return done

    def at_pelabuhan(self, b):
        if not self.can_work(25):
            return
        from minigames import TimingScene
        st = self.st
        g = self.game

        def start():
            g.change(TimingScene(g, "KULI ANGKUT", "Angkat karung ke kapal! SPASI pas di zona hijau.",
                                 "pelabuhan", int(5500 * self.pay()), self.timing_done("pelabuhan")))
        if not st["flags"].get("mandor"):
            st["flags"]["mandor"] = True
            self.say([("Petugas", "Cari kerja, Mas? Angkut karung ke kapal, dibayar per karung."),
                      ("Petugas", "Berat, Rek. Tapi bayarannya lebih gede dari warung.")], start)
        else:
            start()

    def at_warung(self, b):
        st = self.st
        if not b.get("_ayam_lewat"):                   # warung kota: makan/ngopi, ngobrol, kerja (+ ayam)
            import warung_makan
            warung_makan.menu_warung(self, b, lambda: self.at_warung(dict(b, _ayam_lewat=True)))
            return
        if not self.can_work(20):
            return
        from minigames import WarungScene
        g = self.game
        owner = b.get("owner", "Pemilik")

        def start():
            g.change(WarungScene(g, lambda r: self.warung_done(r, b), self.pay(b), menu=b["id"]))
        key = "met_" + b["id"]
        if owner == "Mbak Ayu" and st["flags"].get(key):
            import kisah
            kisah.at_ayu(self, b, start)
            return
        if not st["flags"].get(key):
            st["flags"][key] = True
            self.say([(owner, "Lagi cari kerja? Bantuin jaga warung, ya!"),
                      (owner, "Tekan 1 sampai 4 sesuai pesanan: 1 Kopi, 2 Es Teh, 3 Mie Rebus, 4 Gorengan."),
                      (owner, "Pembeli yang bar sabarnya merah, layani duluan!")], start)
        else:
            start()

    def warung_done(self, r, b):
        st = self.st
        st["money"] += r["money"]
        st["energy"] = max(0, st["energy"] - 20)
        st["stats"]["warung"] += 1
        st["stats"]["kerja"] = st["stats"].get("kerja", 0) + 1
        self.next_slot()
        lines = [f"Melayani {r['served']} pembeli, {r['angry']} pergi kesal, {r['wrong']} salah pesanan.",
                 f"Upah + tip: {rupiah(r['money'])}"]
        if r["served"] >= 14 and r["angry"] <= 2:
            st["rep"] += 1
            lines.append(f"{b.get('owner', 'Pemilik')} puas banget! Reputasi +1")
        if b["id"] == "warung_bdg":
            st["flags"]["siti_n"] = st["flags"].get("siti_n", 0) + 1
        self.result("JAGA WARUNG SELESAI", lines)

    def at_ojol(self, b):
        st = self.st
        own = world.KENDARAAN.get(st.get("kendaraan") or "")

        def pick(v):
            if v == "narik":
                self.narik_ojol(b)
            elif v == "dealer":
                self.dealer()
            elif v == "modif":
                import modif
                modif.bengkel(self)
        info = ["Bang Jali juga jual-beli motor & mobil bekas."]
        if own:
            info.append(f"Kendaraanmu: {own['name']}. Narik pakai motor sendiri: tanpa setoran, bayaran +25%.")
        opsi = [("Narik ojol (-25 energi)", "narik"), ("Dealer motor & mobil", "dealer")]
        if own:
            opsi.append(("Bengkel modif: cat, velg, knalpot, kirim pulang", "modif"))
        self.menu = Menu(b["name"].upper(), opsi + [("Batal", "no")], pick, lambda: None, info)

    def dealer(self):
        """Beli/jual kendaraan pribadi (Bang Jali)."""
        st = self.st
        cur = st.get("kendaraan")
        opts = []
        for kid, k in world.KENDARAAN.items():
            if kid == cur:
                continue
            tukar = world.KENDARAAN[cur]["price"] // 2 if cur else 0
            harga = k["price"] - tukar
            label = f"Beli {k['name']} ({rupiah(k['price'])}" + (f", tukar tambah {rupiah(harga)})" if tukar else ")")
            opts.append((label, "beli_" + kid, st["money"] >= harga))
        if cur:
            opts.append((f"Jual {world.KENDARAAN[cur]['name']} ({rupiah(world.KENDARAAN[cur]['price'] // 2)})", "jual"))
        opts.append(("Batal", "no"))

        def pick(v):
            if v.startswith("beli_"):
                kid = v[5:]
                k = world.KENDARAAN[kid]
                tukar = world.KENDARAAN[cur]["price"] // 2 if cur else 0
                st["money"] -= k["price"] - tukar
                st["kendaraan"] = kid
                st["modif"] = {}
                st["naik"] = True
                self.sfx.play("coin")
                save_game(st)
                self.say([("Bang Jali", f"[ketawa]Mantap! {k['name']} jadi milikmu. Surat-suratnya lengkap, Bang Jali jamin."),
                          ("Bang Jali", "Tekan V buat naik atau turun. Bensin sehari sekitar " + rupiah(k["bensin"]) + " kalau dipakai."),
                          ("{N}", "[senyum](Kendaraan sendiri. Ibu pasti nggak percaya.)")])
            elif v == "jual":
                k = world.KENDARAAN[cur]
                st["money"] += k["price"] // 2
                st["kendaraan"] = None
                st["modif"] = {}
                st["naik"] = False
                self.sfx.play("coin")
                save_game(st)
                self.say([("Bang Jali", f"Oke, {k['name'].lower()} Bang Jali beli {rupiah(k['price'] // 2)}. Semoga rezekimu lancar.")])
        self.menu = Menu("DEALER BANG JALI", opts, pick, lambda: None,
                         [f"Uangmu {rupiah(st['money'])}. Motor: cepat & irit. Mobil: paling cepat, bensin lebih mahal.",
                          "Kendaraan ikut dikirim lewat kereta barang kalau kamu pindah kota."], width=1000)

    def narik_ojol(self, b):
        st = self.st
        if not self.can_work(25):
            return
        from minigames import OjolScene
        g = self.game
        bonus = 1.25 if st.get("kendaraan") == "motor" else 1.0

        def start():
            g.change(OjolScene(g, self.ojol_done, self.pay(b) * bonus))
        if not st["flags"].get("jali"):
            st["flags"]["jali"] = True
            self.say([("Bang Jali", "Mau narik? Pakai motor pangkalan aja dulu."),
                      ("Bang Jali", "W/S atau Atas/Bawah buat pindah jalur. Ambil paket, hindari lubang & mobil!"),
                      ("Bang Jali", "[senyum]Bang Jali juga mangkal di Jakarta & Surabaya. Bayaran Jakarta paling gede!")], start)
        else:
            start()

    def ojol_done(self, r):
        st = self.st
        st["money"] += r["money"]
        st["energy"] = max(0, st["energy"] - 25)
        st["stats"]["ojol"] += 1
        st["stats"]["kerja"] = st["stats"].get("kerja", 0) + 1
        self.next_slot()
        lines = [f"Orderan selesai: {r['orders']}   Tabrakan: {r['hits']}",
                 f"Pendapatan bersih: {rupiah(r['money'])}"]
        if r["orders"] >= 15 and r["hits"] <= 2:
            st["rep"] += 1
            lines.append("Rating bintang 5! Reputasi +1")
        self.result("NARIK OJOL SELESAI", lines)

    def at_kursus(self, b):
        st = self.st
        f = st["flags"]
        night = st["slot"] >= 3
        cost = b.get("cost", 25000)
        gain = b.get("gain", 1)
        ok = not night and st["energy"] >= 15 and st["money"] >= cost and st["skill"] < 10
        info = [f"Skill sekarang: {st['skill']}/10. CV: {'sudah' if st['cv'] else 'BELUM'} dicetak."]
        if night:
            info.append("Kelas kursus tutup malam hari.")
        opts = [("Cetak CV - Rp 10.000", "cv", not st["cv"] and st["money"] >= 10000),
                (f"Ikut kursus - {rupiah(cost)} (+{gain} Skill)", "kursus", ok)]
        if b["id"] == "kursus_bdg" and f.get("ibu_minta") and not f.get("kirim"):
            opts.append(("Transfer Rp 100.000 ke Ibu (+Rp 5.000 biaya)", "send", st["money"] >= 105000))
        opts.append(("Batal", "no"))
        names = ["Excel Dasar", "Komunikasi Kerja", "Bahasa Inggris Kerja", "Administrasi Perkantoran",
                 "Desain Grafis", "Akuntansi Dasar", "Jaringan Komputer", "Pelayanan Pelanggan",
                 "Manajemen Waktu", "Literasi Keuangan"]

        def pick(v):
            if v == "cv":
                st["money"] -= 10000
                st["cv"] = True
                self.sfx.play("coin")
                self.toast("CV dicetak 5 lembar + map cokelat. Siap melamar!")
                self.check_quests()
            elif v == "kursus":
                nm = names[min(st["skill"], 9)]
                st["money"] -= cost
                st["energy"] = max(0, st["energy"] - 15)
                from minigames3 import TypingScene

                def done(r):
                    st["skill"] = min(10, st["skill"] + gain)
                    self.next_slot()
                    acc = int(r["acc"] * 100)
                    lines = [f"Kelas \"{nm}\" di {b['name']}.", f"Ujian ngetik: {r['words']} kata, akurasi {acc}%.",
                             f"Skill +{gain} (sekarang {st['skill']}). Energi -15."]
                    if r["words"] >= 12 and acc >= 90:
                        st["rep"] += 1
                        lines.append("Instruktur: \"Cepat dan teliti! Nanti saya rekomendasikan.\" Reputasi +1")
                    elif acc < 60:
                        lines.append("Instruktur: \"Pelan-pelan saja, yang penting teliti.\"")
                    self.result("KURSUS SELESAI", lines)
                self.game.change(TypingScene(self.game, done, nm))
            elif v == "send":
                st["money"] -= 105000
                f["kirim"] = True
                st["rep"] += 1
                self.sfx.play("coin")
                self.say([("", "Uang terkirim. Beberapa menit kemudian HP bergetar..."),
                          ("Ibu", "Sudah masuk, Nak. Terima kasih. Adikmu titip salam! (Reputasi +1)")])
        self.menu = Menu(b["name"].upper(), opts, pick, lambda: None, info)

    def at_kantorpos(self, b):
        st = self.st
        f = st["flags"]
        import kisah
        if kisah.at_kantorpos(self, b):
            return
        if True:
            def pick(v):
                if v == "sortir":
                    self.start_mini("sortir", b)
                elif v == "send":
                    st["money"] -= 100000
                    f["kirim"] = True
                    st["rep"] += 1
                    self.sfx.play("coin")
                    self.say([("Petugas", "Wesel ke Desa Rejoso sudah dikirim. Sampai besok pagi."),
                              ("Ibu", "(Pesan HP) Uangnya sudah sampai, Nak. Terima kasih! (Reputasi +1)")])
            opts = [("Kerja sortir paket (-20 energi)", "sortir", st["slot"] < 3 and st["energy"] >= 20)]
            if f.get("ibu_minta") and not f.get("kirim"):
                opts.append(("Kirim Rp 100.000 ke Ibu", "send", st["money"] >= 100000))
            opts.append(("Batal", "no"))
            self.menu = Menu("KANTOR POS", opts, pick, lambda: None,
                             ["Gudang paket lagi kebanjiran kiriman. Dibayar per paket yang benar.",
                              "Kirim uang ke kampung lewat wesel pos."])

    def order_coffee(self, b):
        """Beli kopi di Kopi Senja Selamanya: energi naik, ada kartu zoom minumannya."""
        st = self.st
        f = st["flags"]
        staff = st.get("job") == "barista"
        menu = [("Kopi Susu Gula Aren", 15000, 15), ("Es Kopi Susu", 12000, 12), ("Caffe Latte", 18000, 15),
                ("Americano", 10000, 10)]
        day_key = "kopi_" + str(st["day"]) + "_" + str(st["slot"])
        opts = []
        for nm, price, en in menu:
            p = 0 if staff else price
            opts.append((f"{nm} - {'gratis (karyawan)' if staff else rupiah(price)}  (+{en} energi)", nm,
                         st["money"] >= p and not f.get(day_key)))
        opts.append(("Ngobrol dengan barista", "talk"))
        opts.append(("Batal", "no"))

        def pick(v):
            if v == "talk":
                self.say([("Barista Senior", random.choice([
                    "Rahasia kopi enak? Takaran pas, dan jangan buru-buru.",
                    "Kami lagi cari barista. Lamar lewat Pusat Karir Bandung, ya!",
                    "Gula aren dari Jawa Barat, kopinya dari petani Garut. Lokal semua!"]))])
                return
            for nm, price, en in menu:
                if v == nm:
                    p = 0 if staff else price
                    st["money"] -= p
                    st["energy"] = min(100, st["energy"] + en)
                    f[day_key] = True
                    import hadiah
                    hadiah.show("kopi", nm)
                    self.sfx.play("coin")
                    self.say([("Barista Senior", f"Silakan, {nm}-nya. Selamat menikmati!"),
                              ("", f"Srrrp... hangat dan manis. Energi +{en}.")])
        self.menu = Menu("KOPI SENJA SELAMANYA", opts, pick, lambda: None,
                         ["Kopi bikin segar lagi (sekali per waktu)."])

    def at_kantor(self, b):
        """Gedung perusahaan: tempat masuk kerja kalau ini kantormu."""
        st = self.st
        cid = b.get("company")
        c = world.COMPANIES.get(cid, {})
        if st.get("job") == cid:
            import saga
            saga.at_kantor(self, b)
            return
        style = b.get("style")
        who = "Barista Senior" if style == "kafe" else "HRD"
        if style == "kafe" and st["slot"] < 3:
            self.order_coffee(b)
        else:
            self.say([(who, f"Ini kantor {c.get('name', b['name'])}. Kami membuka lowongan {c.get('pos', '')}."),
                      (who, f"Lamarannya lewat Pusat Karir {world.CITIES[c.get('city', st['city'])]['name']}, ya.")])

    def at_karir(self, b):
        st = self.st
        if st.get("job"):
            import saga
            city, bid = saga.job_building(st)
            if b["id"] == bid:
                saga.at_kantor(self, b)
            else:
                c = world.COMPANIES[st["job"]]
                self.toast(f"Kamu sudah kerja sebagai {c['pos']}. Kantormu: {c['name']} ({world.CITIES[c['city']]['name']}).")
            return
        if st["slot"] >= 2:
            self.toast("Pusat Karir cuma buka Pagi dan Siang. Datang lagi besok.")
            self.sfx.play("bad")
            return
        self.show_jobs([world.COMPANIES[j] for j in b["jobs"]], b["name"].upper())

    def show_jobs(self, comps, title, fair=False):
        st = self.st
        opts = []
        info = []
        for c in comps:
            sk, rp = story.req(st, c)
            tried = st["flags"].get("lamar_" + c["id"]) == st["day"]
            label = f"{c['pos']} - {c['name']}  (Skill {sk}, Rep {rp})"
            if tried:
                label += " - besok lagi"
            opts.append((label, c["id"], not tried))
        opts.append(("Batal", None))
        info.append(f"Kamu: Skill {st['skill']}, Reputasi {st['rep']}, CV {'ada' if st['cv'] else 'BELUM ADA'}. "
                    "Wawancara butuh 10 energi.")
        if st.get("bersih", 100) < BAU:
            info.append("Badanmu bau! HRD pasti menolak. Mandi dulu di kos, rumah, atau masjid.")
        if st["flags"].get("jobfair") and comps and comps[0]["city"] == "jakarta":
            info.append("Bonus Job Fair: syarat lowongan Jakarta -1.")
        if st["flags"].get("siti_letter") and comps and comps[0]["city"] == "bandung":
            info.append("Surat rekomendasi Bu Siti: syarat Reputasi lowongan Bandung -1.")

        def pick(v):
            if v is None:
                return
            c = world.COMPANIES[v]
            if not st["cv"]:
                self.toast("\"CV-nya mana, Mas?\" Cetak dulu di tempat fotokopi/kursus.")
                self.sfx.play("bad")
                return
            if st["energy"] < 10:
                self.toast("Kamu terlalu capek buat wawancara. Istirahat dulu.")
                self.sfx.play("bad")
                return
            st["flags"]["lamar_" + c["id"]] = st["day"]
            st["stats"]["lamar"] += 1
            if st.get("bersih", 100) < BAU:                  # bau badan: HRD menolak sebelum wawancara
                self.result("LAMARAN DITOLAK", [
                    f"HRD {c['name']} menutup hidung: \"Maaf, Mas/Mbak, mohon rapikan diri dulu, ya.\"",
                    "Badanmu bau dan bajumu lusuh. Kesan pertama itu penting!",
                    "Mandi dulu di kos, rumah, atau masjid, lalu lamar lagi besok."], good=False)
                return
            if story.advance(st, 7) and st.get("mq") == 7 and st["day"] > 12:
                st["mq"] = 8
            sk, rp = story.req(st, c)
            if st["skill"] < sk or st["rep"] < rp:
                self.result("LAMARAN DITOLAK", [
                    f"{c['name']}: \"Mohon maaf, kualifikasi Anda belum sesuai.\"",
                    f"Butuh Skill {sk} & Reputasi {rp}. Kamu: Skill {st['skill']}, Reputasi {st['rep']}.",
                    "Tips: kursus untuk Skill, kerja bagus & menang gelut untuk Reputasi."], good=False)
                return
            from minigames import InterviewScene
            st["energy"] = max(0, st["energy"] - 10)
            self.next_slot()
            self.game.change(InterviewScene(self.game, c, self.interview_done))
        self.menu = Menu(title, opts, pick, lambda: None, info, width=1100)

    def interview_done(self, c, passed, score):
        st = self.st
        g = self.game
        bonus = 1 if (st["flags"].get("sari_done") and c["city"] == "jakarta") else 0
        if not passed and score + bonus >= c["need"]:
            passed = True
        if passed and st["flags"].get("bab2"):
            import saga
            old = st.get("job")
            st["job"] = c["id"]
            st["work_days"] = 0
            st["salary_day"] = st["day"] + 7
            st["zero_weeks"] = 0
            st["flags"].pop("kantor_1", None)
            import jabatan
            jabatan.reset(st)
            st["flags"].pop("nganggur", None)
            self.result("DITERIMA KERJA LAGI!", [f"Kamu diterima jadi {c['pos']} di {c['name']}.",
                                                 f"Gaji {rupiah(saga.GAJI[c['tier']])} per minggu, mulai dihitung dari besok.",
                                                 "Pekerjaan lama ditinggalkan baik-baik." if old else
                                                 "Akhirnya kerja lagi. Kamu menelepon Ibu, suaranya lega."])
            return
        if passed:
            import saga
            st["job"] = c["id"]
            lines = [("kantor" if i < 3 else "kos", who, msg) for i, (who, msg) in enumerate(saga.start(st, c))]
            save_game(st)
            g.change(DialogScene(g, lines, lambda: g.change(CityScene(g))))
        else:
            self.result("BELUM BERHASIL", [f"HRD {c['name']}: \"Terima kasih, nanti kami kabari ya.\"",
                                           f"Jawaban bagus: {score} (butuh {c['need']}).",
                                           "Coba lagi besok. Jawab dengan jujur dan profesional!"], good=False)

    def at_gang(self, b):
        st = self.st
        boss = world.BOSSES[b["boss"]]
        if st["slot"] < 3:
            self.toast(f"Gang sepi. Kata orang, {boss['name']} nongkrong di sini kalau malam.")
            return
        key = "boss_day_" + b["boss"]
        if st["flags"].get(key) == st["day"]:
            self.toast(f"{boss['name']} sudah pergi. Gang sepi.")
            return
        g = self.game
        toll = boss["toll"]

        def pick(v):
            st["flags"][key] = st["day"]
            if v == "pay":
                st["money"] -= toll
                self.toast(f"Kamu kasih {rupiah(toll)}. {boss['name']} ketawa puas.")
                self.sfx.play("bad")
            elif v == "run":
                st["energy"] = max(0, st["energy"] - 10)
                self.px = max(10, self.px - 120)
                st["x"] = int(self.px)
                self.toast("Kamu lari sekencang-kencangnya! Energi -10.")
            elif v == "fight":
                from fight import FightScene
                lv = max(1, min(3, boss["lvl"] + diff_of(st)["cpu"]))
                g.change(FightScene(g, data.player_fighter(st), data.fighter(b["boss"]), cpu=True,
                                    on_end=lambda w: self.boss_done(w, b["boss"]), level=lv, arena="gang"))
        line = {"ujang": "Euy, budak anyar! Lewat dieu kudu mayar. ",
                "codet": "Woi, anak baru! Lewat sini bayar uang keamanan. ",
                "bogel": "Rek! Mlaku nang kene kudu bayar. "}[b["boss"]]
        info = [f"{boss['name']}: \"{line}{rupiah(toll)}!\""]
        if b["boss"] == "codet" and st["flags"].get("sari_ask") and not st["flags"].get("sari_done"):
            info.append("(Dompet Sari kelihatan nyelip di saku Bang Codet!)")
        self.menu = Menu(b["name"].upper(), [(f"Kasih aja ({rupiah(toll)})", "pay", st["money"] >= toll),
                                             ("Lawan! (gelut)", "fight"), ("Kabur", "run")], pick, None, info)

    def boss_done(self, winner, bid):
        st = self.st
        boss = world.BOSSES[bid]
        if winner == 0:
            first = not st["flags"].get("beat_" + bid)
            st["flags"]["beat_" + bid] = True
            st["rep"] += 2
            st["money"] += boss["prize"]
            st["stats"]["menang"] += 1
            lines = [f"{boss['name']}: \"Ampun, ampun! Nih, uang damai {rupiah(boss['prize'])}.\"",
                     "Warga tepuk tangan. Reputasi +2."]
            if bid == "codet" and st["flags"].get("sari_ask") and not st["flags"].get("sari_done"):
                st["flags"]["sari_done"] = True
                st["rep"] += 1
                lines.append("Kamu juga merebut dompet Sari! Kembalikan ke dia di Mal Plaza. Reputasi +1.")
            if first:
                lines.append(f"Preman dikalahkan: {sum(1 for x in world.BOSSES if st['flags'].get('beat_' + x))}/3")
            self.result("MENANG!", lines)
        else:
            lost = min(st["money"], boss["prize"])
            st["money"] -= lost
            st["energy"] = max(0, st["energy"] - 20)
            st["stats"]["kalah"] += 1
            import akhir
            akhir.cedera(st)
            self.result("KALAH...", [f"{boss['name']} ngambil {rupiah(lost)} dari dompetmu.",
                                     "Badan pegal semua. Energi -20. Latihan gelut dulu sama Dimas di Alun-Alun Bandung!"], good=False)

    def at_ronda(self, b):
        owner = b.get("owner", "Pak RT")
        st = self.st
        f = st["flags"]
        if b.get("id") == "ronda_desa":
            import akhir
            akhir.pos_ronda(self, b)
            return
        if st["slot"] >= 3 and owner == "Pak RT":
            def pick(v):
                if v == "ronda":
                    self.ronda()
                elif v == "talk":
                    self.say([("Pak RT", "Malam-malam begini Bapak jaga ronda. Hati-hati di Gang Senggol, ya.")])
            opts = [("Ikut ronda malam (-15 energi)", "ronda", st["energy"] >= 15 and f.get("ronda_day") != st["day"]),
                    ("Ngobrol dengan Pak RT", "talk"), ("Batal", "no")]
            self.menu = Menu("POS RONDA", opts, pick, lambda: None,
                             ["Maling jemuran berkeliaran. Pak RT kasih uang rokok Rp 5.000 per maling."])
            return
        self.say([(owner, story.tip(owner))])

    def at_masjid(self, b):
        st = self.st
        key = "rest_" + str(st["day"])
        opts = []
        if st["slot"] < 3:
            opts.append(("Istirahat & sholat (+25 energi, 1x sehari)", "rest", not st["flags"].get(key)))
        if st["slot"] >= 2:                       # sejak sore boleh langsung tidur sampai besok
            opts.append(("Tidur di serambi sampai besok (gratis, energi 60)", "sleep"))
        if st["city"] == "desa":
            opts.append(("Ngobrol dengan Ustadz Hasan", "talk"))
        opts.append(("Mandi & wudhu di kamar mandi masjid", "mandi"))
        opts.append(("Batal", "no"))

        def pick(v):
            if v == "rest":
                st["flags"][key] = True
                st["energy"] = min(100, st["energy"] + 25)
                self.toast("Hati tenang, badan segar. Energi +25.")
            elif v == "sleep":
                self.sleep(0, 60, "masjid")
            elif v == "mandi":
                self.mandi("masjid")
            elif v == "talk":
                self.say([("Ustadz Hasan", random.choice([
                    "Rezeki sudah ada yang atur, {N}. Tugas kita ikhtiar dan jujur.",
                    "Kalau capek, mampir ke masjid. Di kota mana pun pintunya terbuka.",
                    "Jangan lupa kabari ibumu. Doa ibu itu kunci."]))])
        self.menu = Menu(b["name"].upper(), opts, pick, lambda: None)

    def at_kos(self, b):
        st = self.st
        f = st["flags"]
        owner = b.get("owner", "Pemilik")
        free = b.get("free") and f.get("paman")
        if owner == "Paman Darto" and not f.get("paman"):
            f["paman"] = True
            st["skill"] = min(10, st["skill"] + 1)
            self.say([("Paman Darto", "[ketawa]Lho, {N}?! Anaknya Mbakyu! Sudah besar kamu, Le!"),
                      ("Paman Darto", "Nginep sini saja, gratis. Rumah Paman rumahmu juga."),
                      ("Paman Darto", "Paman kerja di galangan kapal. Sini Paman ajari ngelas dasar sebentar."),
                      ("", "Kamu belajar mengelas dari Paman. Skill +1! Menginap di rumah Paman sekarang gratis."),
                      ("Paman Darto", "Galangan Kapal Samudra lagi butuh teknisi. Rajin kursus, nanti Paman bantu doa.")])
            return
        cost = 0 if free else int(city_of(st)["lodging"] * diff_of(st)["lodge"]) // 1000 * 1000
        key = "met_" + b["id"]
        if owner == "Bu Ratna" and not f.get(key):
            f[key] = True
            self.say([("Bu Ratna", "[senyum]Kamu temannya Dimas? Kamar kosong ada. Bayar per malam, "
                                   f"{rupiah(cost)}, termasuk air & listrik."),
                      ("Bu Ratna", "Jangan pulang lewat jam 11 malam. Pagar Ibu kunci!")])
            return
        info = [f"Menginap: {'GRATIS' if not cost else rupiah(cost)} per malam + makan {rupiah(FOOD)}."]
        opts = [("Tidur sampai besok", "sleep", st["money"] >= cost),
                ("Mandi" + (" (badan bau!)" if st.get("bersih", 100) < 35 else ""), "mandi"),
                ("Ganti baju (lemari)", "lemari"),
                ("Simpan game", "save"), ("Batal", "no")]
        if st["money"] < cost:
            info.append("Uangmu kurang. Tidur di serambi masjid gratis (malam hari).")

        def pick(v):
            if v == "lemari":
                import baju
                baju.menu_lemari(self)
            elif v == "mandi":
                self.mandi("kos")
            elif v == "sleep":
                self.sleep(cost, 100, "kos")
            elif v == "save":
                self.toast("Game tersimpan." if save_game(st) else "Gagal menyimpan.")
        self.menu = Menu(b["name"].upper(), opts, pick, lambda: None, info)

    def at_pasar(self, b):
        import saga
        saga.at_pasar(self, b)

    def at_kedai(self, b):
        import saga
        saga.at_kedai(self, b)

    def at_kavling(self, b):
        import saga
        saga.at_kavling(self, b)

    def at_taman(self, b):
        st = self.st
        f = st["flags"]
        if st.get("mq") == 10 and not f.get("rani_met_10"):
            import saga
            saga.at_taman_rani(self)
            return
        if st.get("mq", 0) == 3:
            story.advance(st, 4)
            self.say([("Dimas", "{N}!! Akhirnya sampai juga! Gimana perjalanannya?"),
                      ("{N}", "Kena copet di terminal, Dim... Kota ini keras."),
                      ("Dimas", "Hahaha, selamat datang di Bandung! Tenang, aku bantu."),
                      ("Dimas", "Kos Bu Ratna dekat terminal, murah. Kerja sambilan bisa di Warung Bu Siti atau ojol."),
                      ("Dimas", "Terus cetak CV di Fotokopi Berkah. Lowongan ada di Pusat Karir, buka pagi-siang."),
                      ("Dimas", "Oh iya, tanggal 10 nanti ada Job Fair gede di Jakarta. Wajib datang!"),
                      ("", "Misi baru: Uang Pertama. Buka Buku Catatan (TAB) untuk lihat semua misi.")])
            return
        opts = [("Duduk santai (+15 energi, 1x sehari)", "rest", not f.get("park_" + str(st["day"]))
                 and st["slot"] < 3)]
        if st.get("mq", 0) >= 4 and st["slot"] < 3:
            opts.append(("Ngobrol dengan Dimas", "talk"))
            opts.append(("Latihan gelut sama Dimas", "spar"))
        opts.append(("Batal", "no"))

        def pick(v):
            if v == "rest":
                f["park_" + str(st["day"])] = True
                st["energy"] = min(100, st["energy"] + 15)
                self.toast("Angin Bandung sejuk. Energi +15.")
            elif v == "talk":
                self.say([("Dimas", story.N(st, random.choice([
                    "Aku dulu ditolak 5 kali sebelum keterima di pabrik. Santai aja, {N}.",
                    "Preman di gang itu sering kalah sama yang rajin nangkis. Tahan S dulu, baru balas!",
                    "Kalau mau ke Surabaya, naik kereta dari Stasiun Bandung. Mahal sih, tapi cepat.",
                    "BLK Jakarta mahal, tapi sekali kursus Skill naik 2. Worth it!"])))])
            elif v == "spar":
                from fight import FightScene
                self.game.change(FightScene(self.game, data.player_fighter(st), data.fighter("dimas"),
                                            cpu=True, on_end=self.spar_done, level=1, arena="pasar"))
        self.menu = Menu(b["name"].upper(), opts, pick, lambda: None)

    def spar_done(self, winner):
        st = self.st
        f = st["flags"]
        if winner == 0 and not f.get("spar_win"):
            f["spar_win"] = True
            st["rep"] += 1
            self.result("LATIHAN SELESAI", ["Dimas: \"Wih, jago juga kamu!\"", "Reputasi +1 (sekali saja)."])
        else:
            self.result("LATIHAN SELESAI", ["Dimas: \"Lumayan! Latihan terus, ya.\""])

    def at_mall(self, b):
        st = self.st
        f = st["flags"]
        if 10 <= st["day"] <= 12 and st["slot"] < 2:
            if not f.get("jobfair"):
                f["jobfair"] = True
                st["rep"] += 2
                if st.get("mq") == 7:
                    story.advance(st, 8)
                self.say([("", "JOB FAIR JAKARTA! Ratusan pencari kerja antre dengan map cokelat."),
                          ("HRD", "Terima kasih sudah datang. Kami catat nama Anda, ya."),
                          ("", "Kamu kenalan dengan banyak HRD. Reputasi +2, syarat lowongan Jakarta -1!")],
                         lambda: self.show_jobs([world.COMPANIES[j] for j in ("ekspedisi", "admin", "bank")],
                                                "JOB FAIR JAKARTA", True))
            else:
                self.show_jobs([world.COMPANIES[j] for j in ("ekspedisi", "admin", "bank")], "JOB FAIR JAKARTA", True)
            return
        if st["slot"] >= 3:
            self.toast("Mal sudah tutup.")
            return
        import baju
        if (b.get("id") or b.get("b", {}).get("id")) == "mal_bpp":      # Mal Balikpapan: butik
            baju.menu_toko(self, b)
            return
        if f.get("sari_ask") and not (f.get("sari_done") and not f.get("sari_thanks")):
            def pick(v):
                if v == "baju":
                    baju.menu_toko(self, b)
                elif v == "parkir":
                    self.start_mini("parkir", b)
                elif v == "sari":
                    self.say([("Sari", random.choice(["Job Fair di sini tiap hari ke-10 sampai 12, Mas.",
                                                      "Mau sekalian pulsanya? Eh, kebiasaan kasir, hehe.",
                                                      "Hati-hati di Gang Senen kalau malam."]))])
            self.menu = Menu(b["name"].upper(), [("Belanja & ganti baju", "baju"),
                                                 ("Jadi tukang parkir (-15 energi)", "parkir", st["energy"] >= 15),
                                                 ("Ngobrol dengan Sari", "sari"), ("Batal", "no")], pick,
                             lambda: None, ["Parkiran mal lagi ramai. Tukang parkirnya cuti, dibayar per mobil."])
            return
        if not f.get("sari_ask"):
            f["sari_ask"] = True
            self.say([("Sari", "Mas... maaf, boleh minta tolong? Dompetku dicopet tadi malam."),
                      ("Sari", "Katanya dibawa Bang Codet, preman Gang Senen. Isinya gaji sebulan..."),
                      ("{N}", "Aku coba bantu, Mbak. Malam nanti aku ke sana."),
                      ("", "Misi baru: Dompet Sari.")])
        elif f.get("sari_done") and not f.get("sari_thanks"):
            f["sari_thanks"] = True
            self.say([("Sari", "[ketawa]Dompetku! Ya ampun, makasih banyak, Mas!"),
                      ("Sari", "Kakakku HRD di Jakarta. Nanti aku titip namamu, ya. (Wawancara Jakarta lebih mudah!)")])
        else:
            baju.menu_toko(self, b)

    def at_terminal(self, b):
        st = self.st
        self.check_quests()          # uang bisa bertambah tanpa ganti layar (hadiah, jualan, dll.)
        if st["city"] == "desa" and st.get("mq", 0) < 1:
            self.say([("Petugas", "Mau merantau, Mas? Warga sini minta surat pengantar dulu ke Pak Kades.")])
            return
        if st["city"] == "desa" and st.get("mq", 0) < 2:
            self.say([("Petugas", "Tiket kapal ke Jawa Rp 150.000. Bekal makan di kapal juga perlu, Mas."),
                      ("{N}", f"(Uangku baru {rupiah(st['money'])}. Harus kerja dulu sampai Rp 200.000.)")])
            return
        from travel import TravelScene
        save_game(st)
        go = lambda: self.game.change(TravelScene(self.game, b["type"]))
        if st["city"] == "desa" and b["type"] == "kapal" and not st["flags"].get("merantau"):
            import kisah
            kisah.pamitan(self, go)
        else:
            go()

    at_stasiun = at_terminal
    at_kapal = at_terminal

    def at_teman(self, b):
        if (b.get("id") or b.get("b", {}).get("id")) == "rumah_rani":
            import rumah_rani
            rumah_rani.at_rumah(self, b)
            return
        import teman
        teman.at_teman(self, b)

    def at_tambang(self, b):
        if not self.can_work(30):
            return
        from minigames import TimingScene
        st = self.st
        g = self.game

        def start():
            g.change(TimingScene(g, "GALI BATU BARA", "Ayunkan belincong & isi truk! SPASI pas di zona hijau.",
                                 "tambang", int(7500 * self.pay()), self.timing_done("tambang")))
        if not st["flags"].get("herman"):
            st["flags"]["herman"] = True
            self.say([("Mandor Herman", "[normal]Anak baru? Pakai helm, jangan jalan di belakang ekskavator!"),
                      ("Mandor Herman", "Dibayar per bak truk. Paling capek se-pulau, tapi paling gede juga."),
                      ("{N}", "(Tujuh ribu lima ratus per bak... lumayan buat cicil utang Bapak.)")], start)
        else:
            start()

    def at_sawit(self, b):
        if not self.can_work(25):
            return
        from minigames import TimingScene
        st = self.st
        g = self.game

        def start():
            g.change(TimingScene(g, "PANEN SAWIT", "Dodos tandan buah pas di zona hijau!",
                                 "sawit", int(4200 * self.pay()), self.timing_done("sawit")))
        if not st["flags"].get("lansau"):
            st["flags"]["lansau"] = True
            self.say([("Pak Lansau", "Mau ikut panen? Pakai egrek ini, tarik tandannya yang sudah oranye."),
                      ("Pak Lansau", "[normal]Hati-hati, durinya tajam. Dibayar per tandan.")], start)
        else:
            start()

    def at_bengkel(self, b):
        if not self.can_work(20):
            return
        from minigames import TimingScene
        st = self.st
        g = self.game

        def start():
            g.change(TimingScene(g, "SERVIS MOTOR", "Kencangkan baut pas di zona hijau!",
                                 "bengkel", int(4500 * self.pay()), self.timing_done("bengkel")))
        if not st["flags"].get("udin"):
            st["flags"]["udin"] = True
            st["skill"] = min(10, st["skill"] + 1)
            self.say([("Bang Udin", "Oi, bisa pegang kunci pas? Bengkel lagi rame, bantu Abang servis motor."),
                      ("Bang Udin", "Abang ajari dulu: ganti oli, setel rantai, cek busi. Gampang."),
                      ("", "Kamu belajar dasar mesin dari Bang Udin. Skill +1!")], start)
        else:
            start()

    def at_klinik(self, b):
        st = self.st
        cost = 15000
        key = "klinik_" + str(st["day"])
        import akhir
        hp = akhir.sehat(st)
        inap = 60000
        info = [f"Kesehatanmu {hp}%. Berobat: periksa dokter, obat & vitamin.",
                f"Berobat {rupiah(cost)}: kesehatan +30%, energi +60 (1x sehari).  Rawat inap {rupiah(inap)}: "
                "kesehatan +60%, energi penuh, habis 2 waktu."]
        opts = [("Berobat (periksa & obat)", "cek", st["money"] >= cost and not st["flags"].get(key))]
        if hp < 70:
            opts.append(("Rawat inap semalam", "inap", st["money"] >= inap and not st["flags"].get(key)))
        if hp < 100:                              # selalu ada jalan untuk yang tidak punya uang
            opts.append(("Berobat pakai BPJS (gratis, antre lama)", "bpjs",
                         not st["flags"].get(key) and st["slot"] < 3))
        info.append("BPJS: gratis, kesehatan +20%, energi +30, tapi antre menghabiskan 1 waktu.")
        opts += [("Ngobrol dengan dokter", "talk"), ("Batal", "no")]

        def pick(v):
            if v == "bpjs":
                st["flags"][key] = True
                st["energy"] = min(100, st["energy"] + 30)
                akhir.rest(st, 2)
                self.next_slot()
                self.say([("", "Kamu mengambil nomor antrean BPJS. Antreannya panjang, kamu menunggu berjam-jam."),
                          ("Dokter Rina", "Ini obatnya, ditebus gratis di apotek depan. Jangan lupa istirahat, ya."),
                          ("", f"Kesehatan sekarang {akhir.sehat(st)}%. Energi +30.")])
                return
            if v == "inap":
                st["money"] -= inap
                st["flags"][key] = True
                st["energy"] = 100
                akhir.rest(st, 6)
                self.next_slot()
                self.next_slot()
                self.say([("Dokter Rina", "Kamu kami rawat dulu, ya. Infus vitamin, tidur yang cukup."),
                          ("", "Kamu tidur nyenyak di ranjang klinik untuk pertama kalinya setelah lama."),
                          ("", f"Kesehatan sekarang {akhir.sehat(st)}%. Energi penuh.")])
                return
            if v == "cek":
                st["money"] -= cost
                st["flags"][key] = True
                st["energy"] = min(100, st["energy"] + 60)
                parah = st["flags"].get("lelah", 0) >= akhir.WARN1
                akhir.rest(st, 3)
                if parah:
                    self.say([("Dokter Rina", "[kaget]Ya Allah, kamu ini kelelahan berat. Jantungmu berdebar nggak teratur."),
                              ("Dokter Rina", "Uang bisa dicari lagi, badan nggak bisa diganti. Istirahat beberapa hari, ya."),
                              ("", f"Kesehatan naik jadi {akhir.sehat(st)}%. Energi +60.")])
                    return
                self.say([("Dokter Rina", "Tensinya agak rendah. Kurang tidur, ya? Ini vitamin, istirahat dulu."),
                          ("", f"Badanmu terasa jauh lebih segar. Kesehatan {akhir.sehat(st)}%, energi +60.")])
            elif v == "talk":
                self.say([("Dokter Rina", random.choice([
                    "Banyak perantau ke sini karena kelelahan. Kerja boleh keras, tapi tidur jangan dikorbankan.",
                    "Pekerja tambang wajib pakai masker. Debu batu bara itu bahaya buat paru-paru.",
                    "Saya juga perantau, dari Makassar. Sudah sepuluh tahun di Kalimantan. Betah, kok."]))])
        self.menu = Menu(b["name"].upper(), opts, pick, lambda: None, info)

    def at_nelayan(self, b):
        if not self.can_work(25):
            return
        if b["id"] == "mahakam":
            from minigames3 import FishingScene
            g = self.game

            def done(r):
                st = self.st
                st["money"] += r["money"]
                st["energy"] = max(0, st["energy"] - 25)
                self.next_slot()
                fish = r.get("fish", [])
                self.result("MANCING DI MAHAKAM", [f"Dapat {len(fish)} ekor" + (f": {', '.join(fish)}" if fish else "."),
                                                   f"Dijual ke pengepul: {rupiah(r['money'])}."])
            g.change(FishingScene(g, done, 1.3 * self.pay(b), "MANCING DI SUNGAI MAHAKAM"))
            return
        from minigames import TimingScene
        st = self.st
        g = self.game

        def start():
            g.change(TimingScene(g, "TANGKAP IKAN", "Tarik jaring pas di zona hijau!", "pelabuhan",
                                 int(4500 * self.pay()), self.timing_done("nelayan")))
        if not st["flags"].get("nelayan_met"):
            st["flags"]["nelayan_met"] = True
            self.say([("Petugas", "Ikut melaut? Bagi hasil, separuh tangkapan buat kamu."),
                      ("Petugas", "Ombak lagi tenang. Tarik jaringnya pas, jangan sampai ikannya lepas!")], start)
        else:
            start()

    # ------------------------------------------------------------ gambar
    def cam(self):
        return int(max(0, min(self.city["w"] - W, self.px - W / 2)))

    def draw(self, low):
        st = self.st
        slot = st["slot"]
        cam = self.cam()
        theme = self.city["theme"]
        bl.draw_background(low, theme, slot, cam, self.t)
        night = slot == 3
        for b in self.city["buildings"]:
            x = b["x"] - cam - bl.PAD
            if x > W or x + b["w"] + bl.PAD * 2 + 40 < 0:
                continue
            low.blit(bl.building_surface(b, night), (x, 0))
        bl.draw_ground(low, theme, cam, slot)
        # tiang lampu
        if theme != "desa":
            for lx in range(90, self.city["w"], 170):
                x = lx - cam
                if -10 < x < W + 10:
                    bl.R(low, (60, 60, 70), x, GROUND - 46, 2, 48)
                    bl.R(low, (60, 60, 70), x, GROUND - 46, 9, 2)
                    bl.R(low, (255, 240, 170) if night else (210, 210, 210), x + 7, GROUND - 44, 3, 2)
        # tokoh berdiri (malam: digelapkan)
        sp.TINT = (150, 150, 196) if night else None
        for b in self.city["buildings"]:
            who = stand_npc(st, b)
            if not who:
                continue
            x = door_x(b) - cam + (14 if b["type"] not in ("gang",) else 0)
            if not (-30 < x < W + 30):
                continue
            if who.startswith("@"):
                lk = data.fighter(who[1:])["look"]
            else:
                lk = world.LOOKS.get(who)
            if lk:
                sp.shadow(low, x, WALK_Y - 1)
                sp.draw_person(low, lk, x, WALK_Y - 2, "idle", (self.t // 30) % 2, -1)
        for n in self.npcs:
            x = n["x"] - cam
            if -20 < x < W + 20:
                sp.shadow(low, x, WALK_Y)
                sp.draw_person(low, n["lk"], x, WALK_Y - 1, "idle" if n["pause"] else "walk",
                               (self.t // 8) % 4 if not n["pause"] else (self.t // 30) % 2, n["d"])
        px = self.px - cam
        sp.shadow(low, px, WALK_Y + 1)
        sp.draw_person(low, data.PLAYER_LOOK, px, WALK_Y, "walk" if self.walking else "idle",
                       (self.t // 7) % 4 if self.walking else (self.t // 30) % 2, self.face)
        sp.TINT = None
        for c in self.cars:
            x = int(c["x"] - cam)
            if -60 < x < W + 60:
                if c["k"] == "motor":
                    sp.motor(low, x, 174, c["c"], c["d"])
                else:
                    sp.car(low, x, 178, c["c"], 48 if c["k"] == "angkot" else 40)
        if night:
            dark = pygame.Surface((W, H), pygame.SRCALPHA)
            dark.fill((10, 10, 40, 70))
            low.blit(dark, (0, 0))
            if theme != "desa":
                for lx in range(90, self.city["w"], 170):
                    x = lx - cam
                    if -30 < x < W + 30:
                        glow = pygame.Surface((34, 50), pygame.SRCALPHA)
                        pygame.draw.polygon(glow, (255, 220, 140, 22), [(14, 0), (20, 0), (34, 50), (0, 50)])
                        low.blit(glow, (x - 8, GROUND - 44))

    def draw_ui(self, scr):
        st = self.st
        cam = self.cam()
        for b in self.city["buildings"]:
            x = (door_x(b) - cam) * S
            if -300 < x < SW + 300:
                yy = self.sign_y(b)
                if yy is not None:
                    text(scr, b["name"], x, yy * S + 6, 22, YELLOW, "center")
        # HUD
        panel(scr, (12, 12, SW - 24, 64), alpha=210)
        text(scr, f"Hari {st['day']}/{story.LAST_DAY}", 28, 30, 34, YELLOW)
        text(scr, SLOTS[st["slot"]], 200, 30, 34,
             ORANGE if st["slot"] < 3 else BLUE)
        text(scr, rupiah(st["money"]), 320, 30, 34, GREEN)
        text(scr, "Energi", 540, 32, 28, WHITE)
        bar(scr, 625, 32, 140, 22, st["energy"] / 100,
            GREEN if st["energy"] > 40 else (ORANGE if st["energy"] > 20 else RED))
        text(scr, f"Skill {st['skill']}", 790, 30, 32, CREAM)
        text(scr, f"Rep {st['rep']}", 905, 30, 32, CREAM)
        text(scr, self.city["name"], SW - 30, 30, 32, YELLOW, "right")
        if self.settings.get("hints", True):
            goal = "Tujuan: " + story.objective(st)
            gw = text(scr, goal, 30, 88, 28, YELLOW, shadow=False).w
            strip = pygame.Surface((gw + 28, 36), pygame.SRCALPHA)
            pygame.draw.rect(strip, (10, 10, 30, 200), (0, 0, gw + 28, 36), border_radius=18)
            pygame.draw.rect(strip, (255, 206, 90, 150), (0, 0, gw + 28, 36), 2, border_radius=18)
            scr.blit(strip, (16, 81))
            text(scr, goal, 30, 88, 28, YELLOW)
        # peta ala GTA: radar + panah GPS
        import gamemap
        quiet = self.talk or self.menu or self.journal is not None or self.bigmap is not None
        if not quiet:
            gamemap.draw_gps(scr, self)
            gamemap.draw_radar(scr, self)

        b = self.near()
        if b and not self.menu and not self.talk and self.journal is None:
            px = (self.px - cam) * S
            text(scr, f"[E] {b['name']}", px, (WALK_Y - 58) * S, 30, WHITE, "center")
        y = SH - 70
        for msg, tm in reversed(self.toasts):
            rr = text(scr, msg, SW // 2, y, 28, WHITE, "center", shadow=False)
            bg = pygame.Surface((rr.w + 24, rr.h + 10), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 180))
            scr.blit(bg, (rr.x - 12, rr.y - 5))
            text(scr, msg, SW // 2, y, 28, WHITE, "center", shadow=False)
            y -= 40
        if self.talk:
            self.draw_talk(scr)
        if self.journal is not None:
            self.draw_journal(scr)
        if self.menu:
            self.menu.draw(scr)
        if self.bigmap is not None:
            self.bigmap.draw(scr)

    def sign_y(self, b):
        t = b["type"]
        h = {"rumah": 98, "sawah": 66, "warung": 52 - 14, "balai": 56 - 6, "masjid": 112,
             "terminal": 46 + 9, "stasiun": 70 - 2, "kos": 84 - 2, "ronda": 40 + 12, "ojol": 44 + 12,
             "kursus": 62 - 4, "taman": 64, "karir": 120 - 8, "gang": 92 - 6, "kantorpos": 60 + 12,
             "mall": 104 - 84, "pelabuhan": 96}.get(t)
        if h is None:
            return None
        return GROUND - h

    def draw_talk(self, scr):
        tk = self.talk
        who, msg = tk["lines"][tk["i"]]
        r = (40, SH - 236, SW - 80, 200)
        panel(scr, r)
        tx = r[0] + 30
        if who:
            import portrait
            expr = tk.setdefault("expr", {}).get(tk["i"])
            if expr is None:
                expr = tk["expr"][tk["i"]] = portrait.auto_expr(who, msg)
            w = portrait.draw_box(scr, r[0] + 18, r[1] + r[3] - 12, who, expr, self.st.get("name"))
            tx = r[0] + 18 + w + 24
        y = r[1] + 22
        if who:
            text(scr, who, tx, y, 36, YELLOW)
            y += 42
        for line in wrap(msg[: tk["chars"]], 32, r[0] + r[2] - tx - 30):
            text(scr, line, tx, y, 32, WHITE)
            y += 33
        if tk["chars"] >= len(msg) and (self.t // 20) % 2:
            text(scr, "Enter >", r[0] + r[2] - 30, r[1] + r[3] - 38, 26, CREAM, "right")

    def draw_journal(self, scr):
        """Buku Catatan: Misi, Pesan, Status. Gaya kartu-kartu membulat."""
        st = self.st
        page = self.journal
        r = pygame.Rect(70, 46, SW - 140, SH - 92)
        panel(scr, r, color=(34, 30, 44), border=(236, 214, 160), alpha=248)
        text(scr, "BUKU CATATAN", r.x + 28, r.y + 18, 34, YELLOW)
        tabs = [("MISI", (150, 100, 230)), ("PESAN", (40, 170, 100)), ("STATUS", (60, 140, 230))]
        tx = r.x + 300
        for i, (tname, col) in enumerate(tabs):
            w_ = 170
            rr = pygame.Rect(tx + i * (w_ + 12), r.y + 16, w_, 40)
            if i == page:
                pill(scr, rr, col, glow=False)
                text(scr, tname, rr.centerx, rr.y + 7, 28, WHITE, "center", shadow=False)
            else:
                pygame.draw.rect(scr, (56, 52, 70), rr, border_radius=20)
                text(scr, tname, rr.centerx, rr.y + 7, 28, (170, 166, 190), "center", shadow=False)
        text(scr, "Kiri/Kanan: halaman   TAB/Esc: tutup", r.right - 26, r.bottom - 30, 20, (160, 156, 180), "right")
        pygame.draw.line(scr, (80, 74, 100), (r.x + 24, r.y + 70), (r.right - 24, r.y + 70), 2)
        body = pygame.Rect(r.x + 24, r.y + 84, r.w - 48, r.h - 118)

        def card(rect, col=(48, 44, 62), border=None):
            pygame.draw.rect(scr, col, rect, border_radius=16)
            if border:
                pygame.draw.rect(scr, border, rect, 2, border_radius=16)

        if page == 0:
            import saga
            mq = st.get("mq", 0)
            left = pygame.Rect(body.x, body.y, body.w * 55 // 100, body.h)
            right = pygame.Rect(left.right + 18, body.y, body.right - left.right - 18, body.h)
            # kartu tujuan sekarang
            cur = pygame.Rect(left.x, left.y, left.w, 120)
            card(cur, (70, 58, 34), (255, 206, 90))
            text(scr, "SEKARANG", cur.x + 18, cur.y + 12, 22, (255, 206, 90), shadow=False)
            for k, line in enumerate(wrap(story.objective(st), 26, cur.w - 36)[:3]):
                text(scr, line, cur.x + 18, cur.y + 40 + k * 26, 26, WHITE)
            # garis waktu cerita utama
            y = cur.bottom + 20
            text(scr, "CERITA UTAMA", left.x, y, 24, (190, 160, 250))
            y += 34
            steps = saga.all_main(st)
            first = max(0, mq - 6)
            shown = [(i, s) for i, s in enumerate(steps) if first <= i <= mq]
            for n, (i, (title, desc)) in enumerate(shown):
                done = i < mq
                cx, cy = left.x + 16, y + 12
                if n < len(shown) - 1:
                    pygame.draw.line(scr, (90, 84, 110), (cx, cy + 12), (cx, cy + 34), 3)
                if done:
                    pygame.draw.circle(scr, (70, 190, 110), (cx, cy), 11)
                    pygame.draw.lines(scr, WHITE, False, [(cx - 5, cy), (cx - 1, cy + 4), (cx + 6, cy - 4)], 3)
                    text(scr, title, cx + 22, y, 24, (160, 156, 176))
                else:
                    pulse = 2 + (self.t // 8) % 3
                    pygame.draw.circle(scr, (255, 206, 90), (cx, cy), 11 + pulse, 2)
                    pygame.draw.circle(scr, (255, 206, 90), (cx, cy), 7)
                    text(scr, title, cx + 22, y, 26, WHITE)
                y += 36
            # misi sampingan
            text(scr, "MISI SAMPINGAN", right.x, right.y, 24, (190, 160, 250))
            y = right.y + 34
            for title, desc, done in story.side_quests(st):
                lines = wrap(desc, 20, right.w - 40)[:3]
                h_ = 40 + len(lines) * 22
                if y + h_ > right.bottom:
                    break
                rc = pygame.Rect(right.x, y, right.w, h_)
                card(rc, (42, 52, 46) if done else (48, 44, 62))
                chip = "SELESAI" if done else "BERJALAN"
                ccol = (70, 190, 110) if done else (240, 160, 60)
                cw = font(18).size(chip)[0] + 18
                pygame.draw.rect(scr, ccol, (rc.right - cw - 12, rc.y + 10, cw, 24), border_radius=12)
                text(scr, chip, rc.right - cw // 2 - 12, rc.y + 12, 18, WHITE, "center", shadow=False)
                text(scr, title, rc.x + 14, rc.y + 10, 24, (170, 170, 180) if done else WHITE)
                for k, line in enumerate(lines):
                    text(scr, line, rc.x + 14, rc.y + 38 + k * 22, 20, (150, 150, 160) if done else CREAM)
                y += h_ + 10
        elif page == 1:
            msgs = st.get("phone", [])
            text(scr, "Pesan masuk terbaru. Buka HP (tombol H) untuk membalas lewat aplikasi Chat.",
                 body.x, body.y, 22, (170, 166, 190))
            y = body.y + 36
            if not msgs:
                text(scr, "Belum ada pesan.", body.centerx, y + 60, 28, GREY, "center")
            import phone as ph
            col_w = (body.w - 20) // 2
            n = 0
            for day, who, msg in reversed(msgs[-8:]):
                cx = body.x + (n % 2) * (col_w + 20)
                cy = y + (n // 2) * 118
                if cy + 108 > body.bottom:
                    break
                rc = pygame.Rect(cx, cy, col_w, 108)
                card(rc)
                try:
                    scr.blit(ph.avatar(who, 44), (rc.x + 14, rc.y + 12))
                except Exception:
                    pass
                text(scr, who, rc.x + 70, rc.y + 12, 24, YELLOW)
                chip = f"Hari {day}"
                cw = font(18).size(chip)[0] + 18
                pygame.draw.rect(scr, (70, 66, 90), (rc.right - cw - 12, rc.y + 12, cw, 24), border_radius=12)
                text(scr, chip, rc.right - cw // 2 - 12, rc.y + 14, 18, WHITE, "center", shadow=False)
                for k, line in enumerate(wrap(msg, 20, col_w - 90)[:2]):
                    text(scr, line, rc.x + 70, rc.y + 44 + k * 24, 20, WHITE)
                n += 1
        else:
            stt = st["stats"]
            # kartu angka
            stats = [("UANG", rupiah(st["money"]), GREEN, None), ("ENERGI", f"{st['energy']}", ORANGE, st["energy"] / 100),
                     ("SKILL", f"{st['skill']}/10", (120, 180, 250), st["skill"] / 10),
                     ("REPUTASI", f"{st['rep']}", (240, 140, 200), min(1.0, st["rep"] / 10))]
            cw_ = (body.w - 3 * 16) // 4
            for i, (lab, val, col, frac) in enumerate(stats):
                rc = pygame.Rect(body.x + i * (cw_ + 16), body.y, cw_, 96)
                card(rc)
                text(scr, lab, rc.x + 16, rc.y + 10, 20, (170, 166, 190), shadow=False)
                text(scr, val, rc.x + 16, rc.y + 34, 34, col)
                if frac is not None:
                    pygame.draw.rect(scr, (30, 28, 40), (rc.x + 16, rc.y + 76, rc.w - 32, 8), border_radius=4)
                    pygame.draw.rect(scr, col, (rc.x + 16, rc.y + 76, int((rc.w - 32) * frac), 8), border_radius=4)
            y = body.y + 112
            job = st.get("job")
            info = pygame.Rect(body.x, y, body.w, 70)
            card(info)
            if job:
                c = world.COMPANIES[job]
                text(scr, f"PEKERJAAN: {c['pos']} di {c['name']} ({world.CITIES[c['city']]['name']})",
                     info.x + 16, info.y + 10, 24, YELLOW)
            elif st["flags"].get("bab2"):
                text(scr, "Sedang menganggur. Lamar kerja baru di Pusat Karir (Pagi/Siang).", info.x + 16,
                     info.y + 10, 24, YELLOW)
            else:
                text(scr, f"Belum kerja tetap. Sisa waktu {max(0, story.LAST_DAY - st['day'])} hari.", info.x + 16,
                     info.y + 10, 24, YELLOW)
            text(scr, f"CV: {'ada' if st['cv'] else 'belum'}   |   Kerja {stt.get('kerja', 0)}x   Ojol {stt.get('ojol', 0)}x   "
                      f"Warung {stt.get('warung', 0)}x   Gelut menang {stt.get('menang', 0)}x   Melamar {stt.get('lamar', 0)}x",
                 info.x + 16, info.y + 40, 20, CREAM)
            y = info.bottom + 16
            text(scr, "LOWONGAN", body.x, y, 24, (120, 180, 250))
            y += 32
            col_w = (body.w - 20) // 2
            for n, c in enumerate(world.COMPANIES.values()):
                sk, rp = story.req(st, c)
                ok = st["skill"] >= sk and st["rep"] >= rp
                cx = body.x + (n % 2) * (col_w + 20)
                cy = y + (n // 2) * 50
                if cy + 44 > body.bottom:
                    break
                rc = pygame.Rect(cx, cy, col_w, 44)
                card(rc, (40, 56, 46) if ok else (48, 44, 62))
                text(scr, f"{c['pos']}", rc.x + 14, rc.y + 4, 22, WHITE if ok else (180, 176, 196))
                text(scr, f"{c['name']}, {world.CITIES[c['city']]['name']}", rc.x + 14, rc.y + 24, 16, (160, 156, 176))
                chip = f"Skill {sk}  Rep {rp}"
                cw = font(18).size(chip)[0] + 18
                pygame.draw.rect(scr, (70, 190, 110) if ok else (90, 84, 110), (rc.right - cw - 10, rc.y + 10, cw, 24),
                                 border_radius=12)
                text(scr, chip, rc.right - cw // 2 - 10, rc.y + 12, 18, WHITE, "center", shadow=False)

# Dunia terbuka (Pulau Manjing) menggantikan kota samping. Semua pemanggil CityScene memakai pulau.
def CityScene(*args, **kwargs):
    from island import IslandScene
    return IslandScene(*args, **kwargs)
