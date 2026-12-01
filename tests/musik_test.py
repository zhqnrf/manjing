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
