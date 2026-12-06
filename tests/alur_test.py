"""Alur misi Bab 2 sampai tamat tidak boleh macet, plus uji acak kejadian harian (tidak boleh crash/macet)."""
import os, sys, tempfile, random, traceback
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, story, world  # noqa
G = main.Game()


def lewati_transisi():
    """Ending kini diawali layar transisi (TransisiEnding): tunggu sebentar lalu lanjut."""
    for i in range(120):
        if type(G.next_scene or G.scene).__name__ != "TransisiEnding":
            break
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)]
               if i > 55 and i % 4 == 0 else [])
    for _ in range(3):
        G.step([])
kd = lambda k: [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)]


def tap(k, n=4):
    G.step(kd(k))
    for _ in range(n):
        G.step([])


def scene():
    return type(G.next_scene or G.scene).__name__


def finish():
    for _ in range(12):
        sc = G.scene
        if getattr(sc, "talk", None):
            sc.talk["i"] = len(sc.talk["lines"]) - 1
            sc.talk["chars"] = 999
            tap(pygame.K_RETURN, 3)
        else:
            break


def pick(i):
    assert G.scene.menu, "menu tidak muncul"
    G.scene.menu.i = i
    tap(pygame.K_RETURN, 4)
    finish()


def fresh(**kw):
    G.state = engine.new_state("Yudi", 1, 1)
    G.state.update(city="bandung", slot=1, job="barista", debt=0, money=500000, day=20, b2=10)
    G.state.update(kw)
    saga.rel(G.state)
    G.change(city.CityScene(G))
    for _ in range(20):
        G.step([])
    G.scene.talk = None
    G.scene.menu = None


def new_day():
    st = G.state
    st["day"] += 1
    st["slot"] = 0
    saga.new_day(st)
    for _ in range(6):
        ev = st.get("events") or []
        if not ev:
            break
        saga.run_event(G.scene, ev.pop(0))
        finish()
        if G.scene.menu:
            pick(0)
        if scene() == "DiskotikScene":           # ajakan dugem acak dituruti: langsung pulang
            d = G.next_scene or G.scene
            d.done({"tagihan": d.tagihan, "pas": 0, "salah": 0, "pulang_awal": True, "jam": "22.30", "habis": False})
            for _ in range(40):
                if scene() != "ResultScene":
                    break
                tap(pygame.K_RETURN, 3)
            G.change(city.CityScene(G))
            for _ in range(10):
                G.step([])
            G.scene.talk = None


# ---------------------------------------------------------------- 1. Rani: jujur -> besok putus
fresh(mq=10)
G.state["flags"]["rani_deadline"] = G.state["day"] + 3
saga.at_taman_rani(G.scene); finish()
pick(1)                                                          # jujur
st = G.state
assert "Tunggu" in saga.objective(st), saga.objective(st)
assert saga.target(st) is None or saga.target(st)[1] != "alun", saga.target(st)
new_day()
assert st["mq"] == 11 and st["flags"].get("rani_putus"), ("Rani tidak memutuskan", st["mq"])
print("1 rani jujur -> putus besok: ok")

# ---------------------------------------------------------------- 2. sudah kenal Laras sebelum putus
fresh(mq=11)
G.state["flags"].update(laras_met=True, rani_putus=True)
saga.at_kedai(G.scene, {}); finish()
assert G.state["mq"] == 12, G.state["mq"]
print("2 kenal Laras duluan -> misi lanjut: ok")

# ---------------------------------------------------------------- 3. hati Laras penuh -> lamar -> rumah -> tamat
saga.rel(G.state)["laras"] = 95
saga.at_kedai(G.scene, {}); pick(0)                              # ngobrol (+8)
assert G.state["mq"] == 13, G.state["mq"]
G.state["money"] = saga.NIKAH + 10
saga.at_kedai(G.scene, {}); pick(0)                              # lamar
for _ in range(80):
    G.step([])
k = 0
while scene() == "DialogScene" and k < 60:
    G.scene.chars = 999
    tap(pygame.K_RETURN, 2); k += 1
assert G.state["mq"] == 14 and G.state["flags"].get("married"), G.state["mq"]
G.change(city.CityScene(G))
for _ in range(10):
    G.step([])
G.scene.talk = None
G.state["money"] = saga.RUMAH + 10
saga.at_kavling(G.scene, {}); pick(0)
G.scene.talk = None
G.state["flags"]["rumah_tahap"] = 5                  # Bab 6: rumah jadi -> syukuran
saga.at_kavling(G.scene, {})
th = G.scene.talk["then"]; G.scene.talk = None; th(); pick(0)
if G.scene.talk:                                     # ending rumah bercabang: Laras bertanya, pilih cabang
    th = G.scene.talk["then"]; G.scene.talk = None; th()
if G.scene.menu and "MAU JADI APA" in G.scene.menu.title:
    pick(0)
for _ in range(40):
    G.step([])
lewati_transisi()
assert scene() in ("DialogScene", "EndingScene"), scene()
print("3 lamar -> bangun rumah -> ending: ok")

# ---------------------------------------------------------------- 4. tunda lamaran -> rumah Ibu -> berbakti
fresh(mq=13, money=saga.NIKAH + 10)
G.state["flags"]["laras_met"] = True
saga.at_kedai(G.scene, {}); pick(1)                              # tunda
assert G.state["mq"] == 14 and G.state["flags"].get("rumah_ibu")
print("4 tunda -> misi rumah Ibu: ok")

# ---------------------------------------------------------------- 5. tiap misi punya tujuan yang jelas
for mq in range(0, 15):
    s = engine.new_state("Yudi", 1, 1)
    s.update(mq=mq, city="bandung", job="barista" if mq >= 9 else None, debt=1000000 if mq == 9 else 0)
    saga.rel(s)
    o = story.objective(s)
    assert isinstance(o, str) and o and "Hidup terus berjalan" not in o, (mq, o)
print("5 tujuan tiap misi terisi: ok")

# ---------------------------------------------------------------- 6. uji acak: 40 permainan x 20 hari
errors = []
for seed in range(40):
    random.seed(seed)
    try:
        fresh(mq=random.choice([9, 9, 10, 11, 12, 13, 14]), debt=random.choice([0, 300000, 2000000]),
              money=random.choice([0, 200000, 3000000, 40000000]), gender=random.choice(["l", "p"]))
        for d in range(20):
            st = G.state
            st["day"] += 1
            st["slot"] = 0
            saga.new_day(st)
            for _ in range(6):
                ev = st.get("events") or []
                if not ev:
                    break
                name = ev.pop(0)
                if name.startswith("end_"):
                    continue
                saga.run_event(G.scene, name)
                finish()
                if G.scene.menu:
                    pick(random.randrange(len(G.scene.menu.options)))
                if scene() not in ("IslandScene", "CityScene", "StreetScene"):
                    G.change(city.CityScene(G))
                    for _ in range(5):
                        G.step([])
                    G.scene.talk = None
                    G.scene.menu = None
            assert isinstance(saga.objective(st), str)
            saga.target(st)
            if random.random() < 0.3:
                saga.pay_debt(G.scene, min(st["money"], st.get("debt", 0)))
                finish()
    except Exception:
        errors.append((seed, traceback.format_exc()))
for seed, tb in errors[:3]:
    print("SEED", seed, tb)
assert not errors, f"{len(errors)} permainan acak gagal"
print("6 uji acak 40 permainan: ok")

# ---------------------------------------------------------------- 7. obrolan Ibu sesuai keadaan (utang lunas, putus)
import ibu


def ngobrol_ibu(n=30, **kw):
    s = engine.new_state("Yudi", 1, 1)
    s.update(job="barista", mq=11, debt=0)
    s["flags"].update(bab2=True, rani_putus=True)
    s.update(kw)
    teks = []
    for d in range(n):
        s["day"] = 20 + d
        teks += [m for _, m in ibu.talk(s)]
    return " ".join(teks)


lunas = ngobrol_ibu()
assert "bukan utangmu" not in lunas and "nyicil" not in lunas, "Ibu masih bahas utang padahal lunas"
assert "Pacarmu gimana" not in lunas, "Ibu tanya pacar padahal sudah putus"
assert "lunas" in lunas
masih = ngobrol_ibu(mq=9, debt=2000000, n=12)
masih_flags = "bukan utangmu" in masih
assert masih_flags, "topik utang hilang padahal masih berutang"
print("7 obrolan Ibu sesuai keadaan utang & pacar: ok")
print("alur ok")
