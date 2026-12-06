"""Tokoh cewek: setelah gender.tx tidak boleh tersisa nama/panggilan pasangan versi cowok
(Rani/Ran -> Reza/Za, Laras -> Bagas, Bayu/Bay -> Wulan/Lan) di teks mana pun di game."""
import ast, os, re, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.join(HERE, "..", "game"); sys.path.insert(0, GAME)
os.environ["SDL_VIDEODRIVER"] = "dummy"
import gender
gender.apply({"gender": "p"})
SISA = re.compile(r"\b(Rani|Ran|RANI|Laras|LARAS|Bayu|Bay|BAYU)\b")
LEWATI = ("gender.py",)
temu = []
for f in sorted(glob.glob(os.path.join(GAME, "*.py"))):
    if os.path.basename(f) in LEWATI:
        continue
    pohon = ast.parse(open(f, encoding="utf-8").read())
    for n in ast.walk(pohon):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and SISA.search(n.value):
            s = n.value
            if s in gender.CAST_P or s.isidentifier() or s.lower() == s:          # kunci data / id, bukan teks
                continue
            hasil = gender.tx(s)
            m = SISA.search(hasil)
            if m:
                temu.append(f"{os.path.basename(f)}:{n.lineno}: {m.group(0)!r} di {hasil[:90]!r}")
print("\n".join(temu[:40]))
assert not temu, f"{len(temu)} teks masih memakai nama/panggilan versi cowok"
print("gender sisa ok")
assert gender.tx("Ran, cukup. Laras nggak salah apa-apa.") == "Za, cukup. Bagas nggak salah apa-apa."
assert gender.tx("[kaget]Mbak, saya cuma melayani pembeli...").startswith("[kaget]Mas Reza,")
print("panggilan Za & Mas Reza: ok")
# tokoh cewek diajak kencan (Bagas traktir, kamu patungan) & dilamar, bukan melamar
import tempfile
os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
import pygame, main, engine, city, saga, world  # noqa
assert gender.tx("LAMAR LARAS (Rp 15.000.000)").startswith("TERIMA LAMARAN BAGAS")
assert gender.tx("Lamar Laras di kedai!") == "Temui Bagas di kedai: dia mau melamarmu!"
G = main.Game()
for gd, label, biaya in (("p", "Bagas ngajak kencan", 35000), ("l", "Ajak kencan", 75000)):
    st = engine.new_state("Cika" if gd == "p" else "Yudi", 1, 1)
    st.update(gender=gd, city="bandung", slot=1, mq=12, money=500000, energy=100)
    gender.apply(st)
    saga.rel(st)["laras"] = 30; st["flags"]["laras_met"] = True
    G.state = st; G.change(city.CityScene(G))
    for _ in range(10):
        G.step([])
    sc = G.scene; sc.talk = None
    kedai = next(b for b in world.CITIES["bandung"]["buildings"] if b["type"] == "kedai")
    getattr(sc, "at_kedai")(kedai)
    o = next(o for o in sc.menu.options if o[1] == "kencan")
    assert label in o[0], o
    sc.menu.on_pick("kencan")
    assert st["money"] == 500000 - biaya, st["money"]
    if gd == "p":
        teks = " ".join(str(x) for x in sc.talk["lines"])
        assert "traktir" in teks and "Patungan" in teks, teks[:300]
print("kencan: tokoh cewek diajak & patungan, tokoh cowok mengajak: ok")
