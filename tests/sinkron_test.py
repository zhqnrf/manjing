"""Sinkron simpanan HP <-> PC: logika rencana (simpanan terbaru menang) dan uji sungguhan dua proses
(tuan rumah & tamu, folder simpanan terpisah) yang tersambung lewat jaringan lokal 127.0.0.1."""
import json, os, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(HERE, "..", "game"))


def tulis(dirname, n, day, saved_at, name="Yudi", **extra):
    d = os.path.join(dirname, "SimulatorWNI")
    os.makedirs(d, exist_ok=True)
    st = {"name": name, "day": day, "mq": 9, "saved_at": saved_at, "profile": n, "flags": {}}
    st.update(extra)
    with open(os.path.join(d, f"profil{n}.json"), "w", encoding="utf-8") as f:
        json.dump(st, f)


def baca(dirname, n):
    p = os.path.join(dirname, "SimulatorWNI", f"profil{n}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def peran(role, folder):
    """Dijalankan di proses anak: main sebagai tuan rumah / tamu sampai sinkron selesai."""
    os.environ["APPDATA"] = folder
    import pygame, main, sinkron
    G = main.Game()
    G.settings["endings"] = ["rumah"] if role == "host" else ["juragan", "rumah"]
    sc = sinkron.SyncScene(G)
    G.change(sc)
    for _ in range(40):                      # tunggu efek fade selesai (tombol diabaikan selama fade)
        G.step([])
    if role == "host":
        sc.i = 0
        G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
    else:
        sc.peran = "tamu"
        time.sleep(1.0)
        sc.mulai_sambung("127.0.0.1")
    t0 = time.time()
    ditekan = False
    while time.time() - t0 < 40 and sc.mode not in ("beres", "gagal"):
        ev = []
        if role == "host" and sc.mode == "rencana" and not ditekan:
            ditekan = True
            ev = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)]
        G.step(ev)
        time.sleep(0.005)
    print("MODE", sc.mode, "|", sc.pesan, "|", "; ".join(sc.hasil))
    print("ENDING", json.dumps(G.settings.get("endings")))
    sys.exit(0 if sc.mode == "beres" else 1)


if len(sys.argv) > 2:
    peran(sys.argv[1], sys.argv[2])

# ------------------------------------------------------------------ 1 logika rencana
A, B = tempfile.mkdtemp(), tempfile.mkdtemp()
tulis(A, 1, 5, 100.0)                    # PC: profil 1 lama
tulis(A, 2, 9, 300.0, name="Sari")       # PC: profil 2 hanya ada di PC
tulis(B, 1, 12, 200.0)                   # HP: profil 1 lebih baru
tulis(B, 3, 2, 50.0, name="Budi")        # HP: profil 3 hanya ada di HP
os.environ["APPDATA"] = A
import sinkron
man_a = sinkron.manifest({"endings": []})
os.environ["APPDATA"] = B
man_b = sinkron.manifest({"endings": []})
plan = {r["n"]: r["dari"] for r in sinkron.rencana(man_a, man_b)}
assert plan == {1: "tamu", 2: "host", 3: "tamu"}, plan
print("1 rencana: simpanan terbaru menang, slot kosong diisi: ok")

# ------------------------------------------------------------------ 2 dua proses sungguhan
env = dict(os.environ)
py = sys.executable
host = subprocess.Popen([py, __file__, "host", A], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        stdin=subprocess.DEVNULL, text=True)
time.sleep(2.5)
tamu = subprocess.Popen([py, __file__, "tamu", B], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        stdin=subprocess.DEVNULL, text=True)
out_t = tamu.communicate(timeout=90)[0]
out_h = host.communicate(timeout=90)[0]
pilih = lambda out: "\n".join(l for l in out.splitlines() if l.startswith(("MODE", "ENDING", "Traceback", "  File")))
print("tuan rumah:", pilih(out_h))
print("tamu      :", pilih(out_t))
assert host.returncode == 0 and tamu.returncode == 0, (out_h[-800:], out_t[-800:])
for d, nama in ((A, "PC"), (B, "HP")):
    p1, p2, p3 = baca(d, 1), baca(d, 2), baca(d, 3)
    assert p1 and p1["day"] == 12, (nama, p1)
    assert p2 and p2["name"] == "Sari" and p2["profile"] == 2, (nama, p2)
    assert p3 and p3["name"] == "Budi", (nama, p3)
assert os.path.exists(os.path.join(A, "SimulatorWNI", "profil1.json.bak")), "cadangan profil lama PC tidak dibuat"
assert baca(A, 1)["day"] == 12 and json.load(open(os.path.join(A, "SimulatorWNI", "profil1.json.bak")))["day"] == 5
assert '"juragan"' in out_h, "galeri ending tidak digabung di tuan rumah"
print("2 dua perangkat: profil 1/2/3 sama di keduanya, cadangan dibuat, galeri ending digabung: ok")
# ------------------------------------------------------------------ 3 simpan ke file -> muat di perangkat lain
C, D, F = tempfile.mkdtemp(), tempfile.mkdtemp(), tempfile.mkdtemp()
tulis(C, 1, 30, 900.0)                   # HP: profil 1 hari 30 (terbaru)
tulis(C, 2, 4, 100.0, name="Sari")      # HP: profil 2 lama
tulis(D, 2, 15, 500.0, name="Sari")     # PC: profil 2 lebih baru dari file
sinkron.folder_ekspor = lambda: [F]
sinkron.folder_impor = lambda: [F]
os.environ["APPDATA"] = C
paths = sinkron.ekspor({"endings": ["utuh"]})
assert paths and os.path.basename(paths[0]).startswith("Manjing-simpanan-"), paths
os.environ["APPDATA"] = D
files = sinkron.cari_file()
assert len(files) == 1, files
data = files[0][1]
plan = {r["n"]: r["dari"] for r in sinkron.rencana(sinkron.manifest_file(data), sinkron.manifest({"endings": []}))}
assert plan == {1: "host", 2: "tamu"}, plan        # profil 1 dimuat, profil 2 punya PC lebih baru
import pygame, main
G = main.Game()
sc = sinkron.SyncScene(G)
G.change(sc)
for _ in range(40):
    G.step([])
sc.files = files
sc.mode = "pilih_file"
sc.i = 0
G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
assert sc.mode == "rencana_file", sc.mode
G.step([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
assert sc.mode == "beres", (sc.mode, sc.pesan)
assert baca(D, 1)["day"] == 30 and baca(D, 2)["day"] == 15, (baca(D, 1), baca(D, 2))
assert "utuh" in G.settings["endings"]
print("3 ekspor ke file -> impor: profil terbaru dimuat, yang lebih baru tidak ditimpa, ending digabung: ok")
print("sinkron ok")
