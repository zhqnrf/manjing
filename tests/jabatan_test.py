"""Jenjang jabatan sampai Direktur + gaji berkala tanpa batas; tugas harian beda tiap jabatan
(Staf: minigame asli, Supervisor: awasi tim, Manajer/GM/Direktur: rapat, GM selang-seling awasi divisi)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, saga, jabatan, world  # noqa
G = main.Game()
SHOTS = os.path.join(HERE, "shots")


def ev(*keys):
    return [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0) for k in keys]


st = engine.new_state("Yudi", 1, 1)
st.update(city="bandung", mq=12, day=30, slot=0, money=100000, job="gudang", debt=0, energy=100, rep=5, work_total=0)
st["flags"].update(bab2=True, rani_putus=True)
G.state = st
G.change(city.CityScene(G))
for _ in range(20):
    G.step([])
sc = G.scene
g0 = saga.GAJI[world.COMPANIES["gudang"]["tier"]]

# 1 simpanan lama: naik_jabatan = Staf Senior
st["flags"]["naik_jabatan"] = True
assert jabatan.level(st) == 1 and saga.base_salary(st) == int(g0 * 1.3)
st["flags"].pop("naik_jabatan")
assert jabatan.level(st) == 0 and saga.base_salary(st) == g0

# 2 naik bertahap: hari kerja + reputasi + kinerja
gaji = [saga.base_salary(st)]
for lv, (nm, hari, rep, k) in enumerate(jabatan.JENJANG[1:], 1):
    st["work_total"] = hari - 1
    st["rep"] = rep
    assert not jabatan.cek_naik(st, 1.0) or jabatan.level(st) == lv - 1        # belum cukup hari
    assert jabatan.level(st) == lv - 1
    st["work_total"] = hari
    if lv >= 2:
        st["rep"] = rep - 1
        jabatan.cek_naik(st, 1.0)
        assert jabatan.level(st) == lv - 1, "reputasi kurang"
        st["rep"] = rep
        out = jabatan.cek_naik(st, 0.3)
        assert jabatan.level(st) == lv - 1 and out, "kinerja kurang"
    out = jabatan.cek_naik(st, 0.9)
    assert jabatan.level(st) == lv and any("JABATAN" in o or "DIREKTUR" in o for o in out), (lv, out)
    gaji.append(saga.base_salary(st))
    print(f"  naik ke {jabatan.nama(st, 'Staf Gudang')}: gaji {engine.rupiah(gaji[-1])}/minggu")
assert gaji == sorted(gaji) and len(set(gaji)) == len(gaji)
assert jabatan.level(st) == jabatan.DIREKTUR and jabatan.nama(st) == "Direktur"

# 3 setelah Direktur gaji terus naik (berkala, tanpa batas)
g_dir = saga.base_salary(st)
prev = g_dir
for n in range(1, 8):
    st["work_total"] += jabatan.BERKALA_HARI
    out = jabatan.cek_naik(st, 0.9)
    assert any("BERKALA" in o for o in out), out
    assert saga.base_salary(st) > prev
    prev = saga.base_salary(st)
assert jabatan.berkala(st) == 7
print(f"  Direktur + 7 kali berkala: {engine.rupiah(prev)}/minggu")

# 4 tugas beda tiap jabatan
for lv, harap in ((0, None), (1, None), (2, "AwasiTimScene"), (3, "RapatScene"), (5, "RapatScene")):
    st["flags"]["jabatan"] = lv
    js = jabatan.buat_scene(G, st, lambda r: None)
    assert (type(js).__name__ if js else None) == harap, (lv, js)
st["flags"]["jabatan"] = 4
jenis = {jabatan.tugas(4, d) for d in (10, 11)}
assert jenis == {"rapat", "awasi_divisi"}, jenis
st["flags"]["jabatan"] = 0
assert type(saga.job_scene(sc, "gudang", lambda r: None)).__name__ == "SortirScene"

# 5 main AwasiTim sampai selesai lewat kantor -> work_done
hasil = {}
st["flags"]["jabatan"] = 2
st["work_total"] = 30
st["rep"] = 10
a = jabatan.AwasiTimScene(G, lambda r: hasil.update(r))
G.change(a)
for i in range(a.TIME + 400):
    keys = []
    if i % 20 == 0:
        for j, m in enumerate(a.meja):
            if m:
                keys = ev(pygame.K_1 + j)
                break
    G.step(keys)
    if i == 600:
        G.draw() if hasattr(G, "draw") else None
        pygame.image.save(G.screen, os.path.join(SHOTS, "jabatan_awasi.png"))
    if a.time <= 0 and a.over > 41:
        G.step(ev(pygame.K_RETURN))
        if hasil:
            break
assert hasil and hasil["frac"] > 0.7, hasil
print(f"  awasi tim: {hasil['perfect']} beres, kinerja {int(hasil['frac'] * 100)}%")

# 6 rapat: pilih jawaban terbaik semua -> nilai 100%
for lv in (3, 4, 5):
    hasil = {}
    r = jabatan.RapatScene(G, lambda x: hasil.update(x), lv)
    G.change(r)
    for _ in range(140):
        G.step([])
    for i in range(6000):
        keys = []
        if not r.jawab and not r.selesai and r.count <= 0 and i % 5 == 0:
            ops = r.soal[r.k][1]
            best = max(range(3), key=lambda k: ops[k][1])
            keys = ev(pygame.K_1 + best)
        if r.selesai and r.over > 41:
            keys = ev(pygame.K_RETURN)
        G.step(keys)
        if lv == 5 and r.k == 1 and r.jawab and r.jawab[1] == 100:
            G.draw() if hasattr(G, "draw") else None
            pygame.image.save(G.screen, os.path.join(SHOTS, "jabatan_rapat.png"))
        if hasil:
            break
    assert hasil and hasil["frac"] == 1.0, (lv, hasil)
    for sit, ops in jabatan.RAPAT[lv]:
        assert len(ops) == 3 and max(o[1] for o in ops) == 2, sit
print("  rapat manajer/GM/direksi: ok")

# 7 kantor: info jabatan & work_done menaikkan jabatan
st["flags"]["jabatan"] = 2
st["work_total"] = 39
st["rep"] = 12
st["slot"] = 0
st["flags"].pop("work_day", None)
G.change(sc)
for _ in range(20):
    G.step([])
sc.talk = None; sc.menu = None
saga.at_kantor(sc, {})
assert "awasi tim" in sc.menu.options[0][0], sc.menu.options[0]
assert any("Supervisor" in i for i in sc.menu.info) and any("Manajer" in i for i in sc.menu.info), sc.menu.info
sc.menu = None
uang = st["money"]
saga.work_done(sc, {"perfect": 10, "good": 0, "miss": 0, "frac": 0.9, "money": 0})
assert jabatan.level(st) == 3 and st["money"] > uang
# pindah perusahaan: mulai dari Staf lagi
jabatan.reset(st)
assert jabatan.level(st) == 0
print("jabatan ok")
