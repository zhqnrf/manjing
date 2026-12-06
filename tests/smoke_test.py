"""Tes otomatis: mainkan cerita dari awal sampai tamat tanpa layar + menu-menu lain."""
import os
import sys
import random
import tempfile

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
TMP = tempfile.mkdtemp(prefix="wni_test_")
os.environ["APPDATA"] = TMP
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "game"))
SHOTS = os.path.join(HERE, "shots")
os.makedirs(SHOTS, exist_ok=True)

import pygame
import main as gm
import engine
import scenes
import city
import fight
import data
import world
import story

random.seed(1)


class Held:
    keys = set()

    def __getitem__(self, k):
        return k in self.keys


held = Held()
engine.Input.update_held = lambda self: setattr(self, "held", held)
G = gm.Game()


def lewati_transisi():
    """Ending kini diawali layar transisi (TransisiEnding): tunggu sebentar lalu lanjut."""
    for i in range(120):
        if type(G.next_scene or G.scene).__name__ != "TransisiEnding":
            break
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)]
               if i > 55 and i % 4 == 0 else [])
    for _ in range(3):
        G.step([])
G.change(scenes.TitleScene(G))


def kd(k, u=""):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode=u, scancode=0)


def frames(n=1, press=None, hold=()):
    held.keys = set(hold)
    for i in range(n):
        G.step([kd(*k) if isinstance(k, tuple) else kd(k) for k in (press or [])] if i == 0 else [])


def tap(k, wait=3):
    frames(1, [k])
    frames(wait)


def shot(name):
    pygame.image.save(G.screen, os.path.join(SHOTS, name + ".png"))


def scene():
    return type(G.next_scene or G.scene).__name__


def settle():
    frames(12)


def keluar_diskotik():
    """Ajakan dugem Rani yang muncul acak lalu dituruti -> diskotik: pulang duluan, tutup layar hasil."""
    for _ in range(6):
        if scene() != "DiskotikScene":
            return
        sc = G.scene
        if not sc.selesai:
            tap(pygame.K_ESCAPE, 2)
            tap(pygame.K_ESCAPE, 45)
        tap(pygame.K_RETURN, 14)
        if scene() == "ResultScene":
            frames(35)
            tap(pygame.K_RETURN, 14)


def finish_talk():
    for _ in range(80):
        sc = G.scene
        if scene() == "DiskotikScene":
            keluar_diskotik()
        elif scene() == "IslandScene" and sc.talk:
            tap(pygame.K_RETURN, 1)
            tap(pygame.K_RETURN, 1)
        elif scene() == "DialogScene":
            tap(pygame.K_ESCAPE, 8)
        else:
            break
    settle()


def skip_sky():
    """Lewati pemandangan pergantian hari (senja -> pagi) setelah tidur."""
    for _ in range(4):
        if scene() != "SkyScene":
            return
        frames(20)
        tap(pygame.K_RETURN, 6)


def ride():
    """Lewati animasi perjalanan (kereta punya beberapa babak: peron, jalan, tiba)."""
    for _ in range(8):
        if scene() != "TransitScene":
            return
        frames(40)
        tap(pygame.K_RETURN, 6)


def confirm_result():
    keluar_diskotik()
    skip_sky()
    if scene() == "ResultScene":
        frames(35)
        tap(pygame.K_RETURN, 14)


def go_to(bid):
    """Pindah ke depan pintu tempat (teleport, seperti jalan kaki ke sana) lalu tekan E."""
    import island
    keluar_diskotik()
    assert scene() == "IslandScene", scene()
    isl = island.get_island()
    b = isl.building_by_id(bid)
    sc = G.scene
    sc.inside = None
    sc.entering = None
    if b["type"] in ("sawah", "taman", "pelabuhan", "gang", "kapal", "nelayan") or "door" not in b:
        sc.x, sc.y = b["x"] * 16 + b["w"] * 8, (b["y"] + b["h"]) * 16 + 4
    else:
        dx, dy = b["door"]
        sc.x, sc.y = dx * 16 + 8, (dy + 1) * 16 + 12
    frames(3)
    assert G.scene.near() is not None and G.scene.near()["id"] == bid, (bid, G.scene.near())
    tap(pygame.K_e, 6)
    for _ in range(60):                      # animasi masuk bangunan
        if not getattr(G.scene, "entering", None):
            break
        frames(1)


def pick(label_part):
    m = G.scene.menu
    assert m is not None, "menu tidak muncul"
    idx = next(i for i, o in enumerate(m.options) if label_part in o[0])
    m.i = idx
    tap(pygame.K_RETURN, 6)


def play_typing():
    """Ujian ngetik kursus: ketik huruf demi huruf sampai waktu habis."""
    for _ in range(6000):
        sc = G.scene
        if scene() != "TypingScene":
            return
        if sc.count <= 0 and sc.time > 0:
            ch = sc.word()[len(sc.typed)]
            G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, mod=0, unicode=ch, scancode=0)])
            frames(3)
        elif sc.time <= 0 and sc.over > 45:
            tap(pygame.K_RETURN, 8)
        else:
            frames(1)


def play_timing():
    for _ in range(6000):
        sc = G.scene
        if scene() != "TimingScene":
            return
        if sc.k >= sc.ROUNDS:
            frames(45)
            tap(pygame.K_RETURN, 10)
            continue
        if sc.count == 0 and abs(sc.pos - sc.zone) < sc.width / 3:
            frames(1, [pygame.K_SPACE])
        else:
            frames(1)


def play_warung():
    for i in range(6000):
        sc = G.scene
        if scene() != "WarungScene":
            return
        if sc.time <= 0:
            frames(45)
            tap(pygame.K_RETURN, 10)
            continue
        w = [c for c in sc.cust if c and c["arrived"]]
        if w and i % 20 == 0:
            c = min(w, key=lambda c: c["pat"])
            frames(1, [[pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4][c["want"]]])
        else:
            frames(1)


def play_ojol():
    for i in range(6000):
        sc = G.scene
        if scene() != "OjolScene":
            return
        if sc.time <= 0:
            frames(45)
            tap(pygame.K_RETURN, 10)
            continue
        if i % 9 == 0:
            score = {ln: sum(3 if o["k"] == "order" else -10 for o in sc.objs
                             if o["lane"] == ln and 40 < o["x"] < 160) for ln in range(3)}
            best = max(score, key=lambda l: (score[l], -abs(l - sc.lane)))
            if best != sc.lane:
                frames(1, [pygame.K_w if best < sc.lane else pygame.K_s])
                continue
        frames(1)


def play_fight(level_hint=""):
    for i in range(40000):
        sc = G.scene
        if scene() != "FightScene":
            return
        if sc.phase == "match":
            frames(1, [pygame.K_RETURN] if sc.pt > 62 else None)
            continue
        me, op = sc.f
        d = op.x - me.x
        hold, press = [], []
        if abs(d) > 40:
            hold.append(pygame.K_d if d > 0 else pygame.K_a)
        elif op.attacking() and random.random() < 0.5:
            hold.append(pygame.K_s)
        elif i % 7 == 0:
            press.append(random.choice([pygame.K_f, pygame.K_f, pygame.K_g, pygame.K_h]))
        frames(1, press, hold)


# ================================================================= profil baru
frames(20)
shot("01_title")
assert scene() == "TitleScene"
tap(pygame.K_RETURN, 12)                     # Main Cerita
assert scene() == "ProfileScene", scene()
shot("02_profiles")
tap(pygame.K_RETURN, 12)                     # profil 1 kosong
assert scene() == "GenderScene", scene()
shot("02b_gender")
tap(pygame.K_RETURN, 12)                     # cowok
assert scene() == "NameScene", scene()
for ch in "budi":
    frames(1, [(getattr(pygame, "K_" + ch), ch)])
frames(3)
shot("03_name")
tap(pygame.K_RETURN, 12)
assert scene() == "DialogScene"
frames(40)
shot("04_intro")
for _ in range(30):
    if scene() != "DialogScene":
        break
    tap(pygame.K_RETURN, 2)
    tap(pygame.K_RETURN, 2)
settle()
assert scene() == "IslandScene", scene()
st = G.state
assert st["name"] == "Budi" and st["profile"] == 1
assert os.path.exists(engine.slot_path(1))
shot("05_desa")
print("profil & intro ok")

# ================================================================= jalan kaki di pulau
sc = G.scene
x0, y0 = sc.x, sc.y
frames(40, hold=[pygame.K_d])
assert sc.x > x0, "harus bisa jalan ke kanan"
frames(40, hold=[pygame.K_s])
frames(40, hold=[pygame.K_w, pygame.K_a])
print("jalan 8 arah ok", round(sc.x), round(sc.y))
# belum boleh keluar desa sebelum misi
sc.x, sc.y = 53 * 16 + 8, sc.isl.hubs["desa"][2] * 16 + 8
frames(60, hold=[pygame.K_d, pygame.K_LSHIFT])
assert G.state["city"] == "desa", "belum boleh keluar desa"
print("batas desa ok")

# ================================================================= desa
tap(pygame.K_TAB, 5)
shot("06_journal")
tap(pygame.K_RIGHT, 3)
tap(pygame.K_RIGHT, 3)
shot("06b_journal_status")
tap(pygame.K_TAB, 5)
go_to("balai")
shot("07_talk_kades")
finish_talk()
assert st["mq"] == 1, st["mq"]
go_to("sawah")
finish_talk()
assert scene() == "TimingScene", scene()
frames(200)
shot("08_sawah")
play_timing()
confirm_result()
assert st["mq"] == 1, st["mq"]
go_to("terminal_desa")
finish_talk()
assert scene() == "IslandScene", scene()
st["money"] = max(st["money"], 210000)
G.scene.check_quests()
frames(5)
assert st["mq"] == 2, st["mq"]
print("desa ok, uang", st["money"])
go_to("rumah")
pick("Ngobrol")
finish_talk()
go_to("masjid")
pick("Istirahat")
frames(3)
go_to("terminal_desa")
finish_talk()
assert st["flags"].get("pamitan")
settle()
assert scene() == "TravelScene", scene()
shot("09_peta")
assert "bandung" not in G.scene.dests, G.scene.dests
G.scene.i = G.scene.dests.index("surabaya")
m0 = st["money"]
tap(pygame.K_RETURN, 10)
assert scene() == "TransitScene", scene()
assert m0 - st["money"] == 150000 + 50000, m0 - st["money"]
frames(60)
settle()
shot("10_transit")
tap(pygame.K_RETURN, 10)
confirm_result()
assert st["city"] == "surabaya", st["city"]
finish_talk()
assert scene() == "FightScene", scene()
frames(150)
shot("11_fight_copet")
play_fight()
confirm_result()
assert st["mq"] == 3
print("tiba di Jawa (Surabaya) naik kapal, copet ok")

# ================================================================= bandung
go_to("alun")
finish_talk()
assert st["mq"] in (4, 5), st["mq"]
st.update(slot=0, energy=100)
go_to("warung_bdg")
assert G.scene.menu and [o[1] for o in G.scene.menu.options][:3] == ["makan", "ngobrol", "kerja"], G.scene.menu
G.scene.menu.i = 2                                 # menu warung: Jaga warung (kerja)
tap(pygame.K_RETURN, 4)
finish_talk()
assert scene() == "WarungScene", scene()
frames(500)
shot("12_warung")
play_warung()
confirm_result()
settle()
assert st["mq"] == 5, st["mq"]
go_to("kursus_bdg")
pick("Cetak CV")
go_to("kursus_bdg")
pick("Ikut kursus")
play_typing()
confirm_result()
assert st["mq"] == 6, st["mq"]
go_to("ojol_bdg")
pick("Narik ojol")
finish_talk()
play_ojol()
confirm_result()
st["slot"] = 0
st["energy"] = 100
sk0 = st["skill"]
st["skill"] = 0                              # pasti ditolak (uji alur penolakan)
go_to("karir_bdg")
shot("13_karir")
pick("Staf Gudang")
confirm_result()
assert st["mq"] == 7, st["mq"]
st["skill"] = sk0
st["slot"] = 3
go_to("gang_bdg")
shot("14_gang")
pick("Lawan")
play_fight()
confirm_result()
print("gelut Kang Ujang selesai, beat =", st["flags"].get("beat_ujang"))
go_to("kos_bdg")
finish_talk()                                # perkenalan Bu Ratna
go_to("kos_bdg")
day0 = st["day"]
pick("Tidur")
assert scene() == "SkyScene", scene()
skip_sky()
assert scene() == "ResultScene"
shot("15_pagi")
confirm_result()
assert st["day"] == day0 + 1, (st["day"], day0)
print("bandung ok, hari", st["day"], "uang", st["money"])

# ================================================================= surabaya
st["money"] += 300000
go_to("stasiun_bdg")
settle()
G.scene.i = G.scene.dests.index("surabaya")
tap(pygame.K_RETURN, 10)
ride()
confirm_result()
finish_talk()
assert st["city"] == "surabaya", st["city"]
shot("16_surabaya")
go_to("paman")
finish_talk()
assert st["flags"].get("paman")
st["slot"] = 0
st["energy"] = 100
go_to("pelabuhan")
finish_talk()
play_timing()
confirm_result()
print("surabaya ok, skill", st["skill"])

# ================================================================= jakarta + job fair -> tamat
go_to("stasiun_sby")
settle()
G.scene.i = G.scene.dests.index("jakarta")
tap(pygame.K_RETURN, 10)
ride()
confirm_result()
finish_talk()
assert st["city"] == "jakarta"
st.update(day=10, slot=0, energy=100, skill=6, rep=6, bersih=100)   # sudah mandi (bau = ditolak HRD)
go_to("mal")
finish_talk()
assert st["flags"].get("jobfair") and st["mq"] == 8, (st["flags"].get("jobfair"), st["mq"])
shot("17_jobfair")
pick("Teller")
assert scene() == "InterviewScene", scene()
settle()
tap(pygame.K_RETURN, 5)
for q in range(3):
    sc = G.scene
    for _ in range(sc.qs[sc.k][2]):
        tap(pygame.K_DOWN, 2)
    tap(pygame.K_RETURN, 100)
tap(pygame.K_RETURN, 20)
# ---------------- Bab 2: beban di pundak
assert scene() == "DialogScene", scene()
frames(40)
shot("18_bab2")
for _ in range(40):
    if scene() != "DialogScene":
        break
    tap(pygame.K_RETURN, 2)
    tap(pygame.K_RETURN, 2)
settle()
st = G.state
assert st["job"] == "bank" and st["mq"] == 9 and st["debt"] > 0, (st["job"], st["mq"], st.get("debt"))
print("Bab 2 mulai, utang", st["debt"])
# masuk kerja di kantor
st.update(slot=0, energy=100, city="jakarta")
go_to("kantor_bank")
pick("Masuk kerja")
finish_talk()
assert scene() == "TimingScene", scene()
frames(100)
shot("18b_kantor")
play_timing()
confirm_result()
assert st["work_days"] == 1, st["work_days"]
print("masuk kerja ok")
# tidur beberapa hari: gaji, bunga, kejadian Bapak/penagih
st["money"] += 500000
for _ in range(8):
    st["slot"] = 3
    st["city"] = "jakarta"
    go_to("kos_jkt")
    if G.scene.talk:
        finish_talk()
        go_to("kos_jkt")
    pick("Tidur")
    confirm_result()
    for _ in range(6):
        sc = G.scene
        if scene() == "IslandScene" and sc.talk:
            finish_talk()
        if scene() == "IslandScene" and sc.menu:
            m = sc.menu
            # pilih opsi pertama yang bisa
            m.i = next(i for i, o in enumerate(m.options) if o[2])
            tap(pygame.K_RETURN, 8)
            if scene() == "FightScene":
                frames(150)
                play_fight()
                confirm_result()
        else:
            break
print("hari", st["day"], "uang", st["money"], "utang", st["debt"])
# HP: lunasi utang
st["money"] += 6000000
settle()
keluar_diskotik()
settle()
tap(pygame.K_h, 20)                          # HP sungguhan: buka aplikasi Dompet
assert G.scene.phone is not None
tap(pygame.K_RIGHT, 2)
tap(pygame.K_RIGHT, 2)
tap(pygame.K_RETURN, 6)
assert G.scene.phone.app == "dompet", G.scene.phone.app
shot("19_hp")
rows = G.scene.phone.items()
G.scene.phone.i = next(i for i, r in enumerate(rows) if "Lunasi semua" in r[0])
tap(pygame.K_RETURN, 20)
assert G.scene.phone is None
finish_talk()
assert st["debt"] == 0 and st["mq"] == 10, (st["debt"], st["mq"])
print("utang lunas -> Bab 3")
# Rani di alun-alun
st.update(slot=0)
go_to("alun")
finish_talk()
shot("19b_rani")
pick("Jujur")
finish_talk()
assert st["flags"].get("rani_met_10")
st["events"] = ["rani_putus"]
G.change(city.CityScene(G))
settle()
finish_talk()
assert st["mq"] == 11
print("putus dengan Rani")
go_to("kedai")
finish_talk()
assert st["mq"] == 12 and st["flags"].get("laras_met")
st["rel"]["laras"] = 95
go_to("kedai")
pick("Ngobrol")
finish_talk()
assert st["mq"] == 13, st["mq"]
st["money"] = max(st["money"], 3500000)
st["debt"] = 0
go_to("kedai")
shot("20_kedai")
st["money"] = max(st["money"], 3500000)
st["debt"] = 0
pick("LAMAR")
assert scene() == "DialogScene", scene()
for _ in range(40):
    if scene() != "DialogScene":
        break
    tap(pygame.K_RETURN, 2)
    tap(pygame.K_RETURN, 2)
settle()
assert st["mq"] == 14 and st["flags"].get("married")
print("menikah dengan Laras")
st["money"] += 9000000
go_to("kavling")
pick("Bangun rumah")
finish_talk()
assert st["flags"].get("rumah_bangun") and scene() == "IslandScene", scene()
import bangun_rumah
for _ in range(12):                                  # Bab 6: rumah dibangun beberapa hari
    st["day"] += 1
    bangun_rumah.new_day(st, [], [])
assert bangun_rumah.siap(st)
go_to("kavling")
for _ in range(10):
    if G.scene.menu:
        break
    tap(pygame.K_RETURN, 2)
pick("syukuran")
for _ in range(20):                                  # Laras bertanya, lalu pilih cabang ending rumah
    if G.scene.menu and "MAU JADI APA" in G.scene.menu.title:
        break
    tap(pygame.K_RETURN, 2)
pick("Tinggal berdua")
lewati_transisi()
for _ in range(80):
    if scene() != "DialogScene":
        break
    tap(pygame.K_RETURN, 2)
    tap(pygame.K_RETURN, 2)
assert scene() == "EndingScene", scene()
frames(70)
shot("18_ending")
tap(pygame.K_RETURN, 20)
assert scene() == "TitleScene"
assert engine.load_game(1)["done"]
assert "rumah" in G.settings["endings"], G.settings["endings"]
# semua ending lain bisa tampil tanpa error
import saga
for eid, title, desc in saga.ENDINGS:
    if eid == "pulang":
        continue
    G.state = engine.new_state("Uji", 1, 3)
    G.state.update(job="bank", mq=14, city="bandung")
    G.change(city.CityScene(G))
    settle()
    saga.ending(G.scene, eid)
    frames(3)
    lewati_transisi()
    for _ in range(40):
        if scene() != "DialogScene":
            break
        tap(pygame.K_RETURN, 2)
        tap(pygame.K_RETURN, 2)
    assert scene() == "EndingScene", (eid, scene())
    frames(65)
    tap(pygame.K_RETURN, 12)
assert len(G.settings["endings"]) >= 7, G.settings["endings"]
G.change(scenes.GalleryScene(G))
settle()
shot("26_galeri")
tap(pygame.K_ESCAPE, 12)                     # Enter di galeri = tonton ending; Esc = kembali
print("semua ending ok:", G.settings["endings"])
print("TAMAT: Rumah Impian")

# ================================================================= profil: reset & hapus
tap(pygame.K_RETURN, 12)
assert scene() == "ProfileScene"
labels = [o[0] for o in G.scene.menu.options]
assert "TAMAT" in G.scene.menu.badges.get(0, ("",))[0], (labels, G.scene.menu.badges)
tap(pygame.K_RETURN, 6)                      # profil 1 -> submenu
pick("Hapus")
pick("Ya")
assert engine.load_game(1) is None
print("hapus profil ok")
tap(pygame.K_ESCAPE, 12)

# ================================================================= ending buruk (hari 21)
G.state = engine.new_state("Tes", 1, 2)
G.state.update(day=21, city="bandung", mq=8, x=270)
G.change(city.CityScene(G))
settle()
go_to("kos_bdg")
finish_talk()
go_to("kos_bdg")
day0 = st["day"]
pick("Tidur")
lewati_transisi()
for _ in range(40):                          # cerita Pulang Kampung, lalu layar tamat
    if scene() != "DialogScene":
        break
    tap(pygame.K_RETURN, 2)
    tap(pygame.K_RETURN, 2)
assert scene() == "EndingScene", scene()
frames(70)
tap(pygame.K_RETURN, 12)

# ================================================================= pengaturan
G.change(scenes.SettingsScene(G))
settle()
tap(pygame.K_LEFT, 2)
assert G.settings["music"] == 5
for _ in range(4):
    tap(pygame.K_DOWN, 2)
tap(pygame.K_RETURN, 2)
assert G.settings["text_speed"] == 2
shot("19_settings")
tap(pygame.K_ESCAPE, 12)

# ================================================================= tata cara main
G.change(scenes.HelpScene(G))
settle()
for p in range(6):
    if p == 2:
        shot("20_help")
    tap(pygame.K_RIGHT, 3)
tap(pygame.K_ESCAPE, 12)
assert scene() == "TitleScene"

# ================================================================= adu jotos 2 pemain
G.change(fight.CharSelectScene(G))
settle()
shot("21_charselect")
tap(pygame.K_f)
tap(pygame.K_COMMA, 12)
assert scene() == "FightScene"
frames(200)
shot("22_fight_vs")
print("SEMUA TES LULUS. frames:", G.frames)

# ================================================================= peta ala GTA
G.state = engine.new_state("Peta", 1, 3)
G.state.update(city="jakarta", x=300, mq=6)
G.change(city.CityScene(G))
settle()
shot("23_radar")
tap(pygame.K_p, 4)
assert G.scene.bigmap is not None
tap(pygame.K_RIGHT, 2)
tap(pygame.K_RIGHT, 2)
tap(pygame.K_RETURN, 2)
assert G.state.get("waypoint"), "tanda GPS harus terpasang"
shot("24_peta_besar")
tap(pygame.K_p, 4)
assert G.scene.bigmap is None
frames(5)
shot("25_gps")
print("peta ok, waypoint", G.state["waypoint"])

# ================================================================= kisah tambahan
import kisah
for ev, choice in [("dimas_judi", "Tolak, tapi"), ("dimas_lanjut", None), ("dinda_lomba", "Pulang nonton"),
                   ("dinda_beasiswa", None), ("rumah_bocor", "Kirim"), ("ibu_telepon", None)]:
    G.state = engine.new_state("Uji", 1, 3)
    st = G.state
    st.update(job="bank", mq=12, city="bandung", money=2000000, b2=1, day=20)
    st["flags"].update(beat_dimas_judi=True, dimas_tegur=True, dinda_juara=True)
    st["events"] = [ev]
    G.change(city.CityScene(G))
    settle()
    for _ in range(60):
        sc = G.scene
        if scene() == "IslandScene" and sc.menu and choice:
            pick(choice)
            choice = None
        elif scene() == "IslandScene" and sc.talk:
            tap(pygame.K_RETURN, 1)
            tap(pygame.K_RETURN, 1)
        else:
            break
    assert scene() == "IslandScene" and not G.scene.talk and not G.scene.menu, (ev, scene())
f = G.state["flags"]
print("kisah events ok, sembuh", f.get("dimas_sembuh"))
# Pak Sarip -> Yusuf di Kantor Pos Jakarta
G.state = engine.new_state("Uji", 1, 3)
G.state.update(job="bank", mq=14, city="jakarta", money=2000000, b2=1, day=20)
G.state["flags"].update(sarip_titip=True, visit_jkt=True, copet=True, visit_nusa=True)
G.change(city.CityScene(G))
settle()
finish_talk()
m0 = G.state["money"]
go_to("pos_jkt")
finish_talk()
assert G.state["flags"].get("sarip_done") and G.state["money"] == m0 + 100000
# Mbak Ayu: 3 obrolan lalu liburan
G.state.update(city="nusa", slot=0, energy=100)
G.state["flags"].update(married=True, met_kafe_pantai=True)
G.change(city.CityScene(G))
settle()
finish_talk()
for k in range(3):
    G.state["day"] += 1
    go_to("kafe_pantai")
    pick("Mbak Ayu:")                             # menu warung -> menu Mbak Ayu
    pick("Ngobrol dengan Mbak Ayu")
    finish_talk()
assert G.state["flags"]["ayu_n"] == 3
go_to("kafe_pantai")
pick("Mbak Ayu:")
pick("liburan")
finish_talk()
assert G.state["flags"].get("liburan")
assert len(kisah.epilog(G.state, "rumah")) >= 2, kisah.epilog(G.state, "rumah")
print("kisah Sarip, Ayu, liburan ok")

# ================================================================= tokoh cewek
import gender, saga
G.change(scenes.ProfileScene(G))
settle()
G.scene.i = 2
tap(pygame.K_RETURN, 12)
if scene() != "GenderScene":
    tap(pygame.K_RETURN, 12)
assert scene() == "GenderScene", scene()
tap(pygame.K_RIGHT, 4)
shot("02c_gender_cewek")
tap(pygame.K_RETURN, 12)
assert scene() == "NameScene"
tap(pygame.K_RETURN, 12)                     # nama saran -> Cika
assert scene() == "DialogScene"
assert G.state["gender"] == "p" and G.state["name"] == "Cika", (G.state["gender"], G.state["name"])
assert any("Juragan Harto" in m for _, _, m in G.scene.lines)
frames(30)
shot("04b_bapak_marah_cewek")
assert gender.tx("Ketemu Laras dan Rani, Mas.") == f"Ketemu {G.state['jodoh']} dan Reza, Mbak.", gender.tx("Ketemu Laras dan Rani, Mas.")
assert gender.tx("Mas Joko") == "Mas Joko"
G.state.update(job="bank", mq=12, city="bandung", money=5000000, b2=1, day=20)
for ev, choice in [("jodoh_p", "Tolak"), ("hamil", None)]:
    G.state["events"] = [ev]
    G.change(city.CityScene(G))
    settle()
    for _ in range(60):
        sc = G.scene
        if scene() == "IslandScene" and sc.menu and choice:
            pick(choice)
            choice = None
        elif scene() == "IslandScene" and sc.talk:
            tap(pygame.K_RETURN, 1)
            tap(pygame.K_RETURN, 1)
        else:
            break
assert G.state["flags"].get("tolak_harto")
assert city.stand_npc(G.state, {"type": "kedai"}) in (G.state["jodoh"], None)
G.state.update(mq=13, debt=0)
saga.propose(G.scene)
frames(5)
assert scene() == "DialogScene" and any(G.state["jodoh"] in w for _, w, _ in G.scene.lines)
shot("27_nikah_cewek")
G.state = None
frames(3)
print("tokoh cewek ok")
