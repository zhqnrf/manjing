"""Checkpoint otomatis: dibuat tiap hari & tiap misi berganti (6 terakhir), keadaan tamat tidak ikut disimpan;
setelah ending, C mengembalikan profil ke titik sebelum ending; menu profil bisa memilih checkpoint."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, saga, city  # noqa
G = main.Game()


def tekan(k=pygame.K_RETURN):
    G.step([pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)])


# 1 pembuatan checkpoint
st = engine.new_state("Raka", 1, 1)
st.update(day=3, mq=2)
engine.save_game(st)
engine.save_game(st)
assert len(engine.baca_checkpoint(1)) == 1
st["day"] = 4
engine.save_game(st)
st["mq"] = 3
engine.save_game(st)
assert [(c["day"], c["mq"]) for c in engine.baca_checkpoint(1)] == [(3, 2), (4, 2), (4, 3)]
for d in range(5, 15):
    st["day"] = d
    engine.save_game(st)
assert len(engine.baca_checkpoint(1)) == engine.CP_MAX
print("1 checkpoint per hari & per misi, maksimal", engine.CP_MAX, ": ok")

# 2 ending sungguhan -> C di layar ending = ulang dari checkpoint terakhir
st.update(day=69, mq=14, city="desa", money=9000000, job="bank", debt=0)
st["flags"].update(bab2=True, married=True, copet=True, merantau=True)
engine.save_game(st)
G.state = engine.load_game(1)
sc = city.CityScene(G)
saga.ending(sc, "rumah")
for f in range(5000):
    nm = type(G.next_scene or G.scene).__name__
    if nm == "EndingScene":
        for _ in range(80):                   # tunggu layar ending siap (jangan tekan Enter)
            G.step([])
        break
    if hasattr(G.scene, "chars"):
        G.scene.chars = 999
    tekan() if f % 5 == 0 else G.step([])
assert type(G.scene).__name__ == "EndingScene", type(G.scene).__name__
assert engine.load_game(1).get("done"), "ending tidak tersimpan sebagai tamat"
assert engine.baca_checkpoint(1)[-1]["day"] == 69 and not engine.baca_checkpoint(1)[-1]["state"].get("done")
tekan(pygame.K_c)
for _ in range(5):
    G.step([])
pulih = engine.load_game(1)
assert not pulih.get("done") and pulih["day"] == 69 and pulih["mq"] == 14, (pulih.get("done"), pulih["day"])
assert G.state is not None and not G.state.get("done")
assert "rumah" in G.settings.get("endings", []), "ending hilang dari galeri"
print("2 setelah ending, C kembali ke hari 69 sebelum ending (galeri tetap): ok")

# 3 menu profil: lanjut dari checkpoint
G.change(scenes.ProfileScene(G))
for _ in range(30):
    G.step([])
G.scene.pick(1)
ids = [o[1] for o in G.scene.menu.options]
assert "checkpoint" in ids, ids
G.scene.menu.on_pick("checkpoint")
assert G.scene.menu.title == "PILIH CHECKPOINT" and len(G.scene.menu.options) == engine.CP_MAX + 1
tertua = engine.baca_checkpoint(1)[0]["day"]
G.scene.menu.on_pick(0)                       # checkpoint tertua
for _ in range(5):
    G.step([])
assert engine.load_game(1)["day"] == tertua and len(engine.baca_checkpoint(1)) == engine.CP_MAX
print("3 menu profil: pilih checkpoint lama & lanjut main: ok")

# 4 hapus profil ikut hapus checkpoint
engine.delete_save(1)
assert engine.baca_checkpoint(1) == []
print("4 hapus profil = checkpoint ikut terhapus: ok")
print("checkpoint ok")
