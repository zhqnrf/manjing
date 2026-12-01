"""Lagu berganti mengikuti adegan; semua lagu & suara tombol bisa dimuat."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
os.environ.setdefault("SDL_AUDIODRIVER", "disk"); os.environ["SDL_DISKAUDIOFILE"] = os.path.join(tempfile.mkdtemp(), "a.raw")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, scenes, minigames, fight, data
G = main.Game()
sf = G.sfx
print("audio ok:", sf.ok)
assert sf.ok
for n in ("judul", "desa", "kota", "pulau", "gelut", "kerja", "drama"):
    assert sf._track(n) is not None, n
for n in ("move", "select", "back", "toggle", "start", "page"):
    assert n in sf.snd, n
sf.start_music()
def go(scene, want):
    G.change(scene)
    for _ in range(5): G.step([])
    print(type(scene).__name__, "->", sf.want, sf.cur)
    assert sf.want == want and sf.cur == want, (sf.want, sf.cur)
go(scenes.TitleScene(G), "judul")
G.state = engine.new_state("Budi", 1, 1); G.state.update(city="desa", slot=1, mq=2)
go(city.CityScene(G), "desa")
G.state.update(city="jakarta", pos=None); go(city.CityScene(G), "kota")
G.state.update(city="balikpapan", pos=None); go(city.CityScene(G), "pulau")
go(minigames.TimingScene(G, "X", "x", "sawah", 100, lambda r: None), "kerja")
go(scenes.DialogScene(G, [("rumah", "Bapak", "Diam!")], lambda: None), "drama")
G.sfx.toggle_music(); assert sf.cur is None
G.sfx.toggle_music(); assert sf.cur == "drama"
print("musik ok")
# efek pindah lagu & spanduk
for n in ("desa", "kota", "pulau", "gelut", "kerja", "drama", "judul"):
    assert "st_" + n in sf.snd, n
G.state.update(city="jakarta", pos=None); go(city.CityScene(G), "kota")
assert sf.banner and sf.banner[0] == "Lampu Kota", sf.banner
for _ in range(10): G.step([])
import pygame as pg
pg.image.save(G.screen, os.path.join(HERE, "shots", "musik_spanduk.png"))
# lagu tetap dari pengaturan
G.settings["lagu"] = "gelut"; G.apply_settings()
for _ in range(3): G.step([])
assert sf.cur == "gelut", sf.cur
G.change(scenes.SettingsScene(G))
for _ in range(5): G.step([])
pg.image.save(G.screen, os.path.join(HERE, "shots", "musik_pengaturan.png"))
G.settings["lagu"] = "auto"; G.apply_settings()
for _ in range(3): G.step([])
assert sf.cur == "judul", sf.cur
print("stinger & pilih lagu ok")
# spanduk tidak muncul saat musik pertama kali mulai
import engine as E
s2 = E.Sfx(); s2.set_volumes(6, 8); s2.start_music()
assert not getattr(s2, "banner", None), s2.banner
print("tanpa spanduk di awal ok")
