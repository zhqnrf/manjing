"""Huruf m bisa diketik di ujian ngetik & layar nama (tidak dibajak tombol musik)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, minigames3 as m3
G = main.Game()
G.state = engine.new_state("Yudi", 1, 1)
key = lambda ch: [pygame.event.Event(pygame.KEYDOWN, key=getattr(pygame, "K_" + ch), mod=0, unicode=ch, scancode=0)]
# ujian ngetik: paksa kata 'lembur'
sc = m3.TypingScene(G, lambda r: None, "Tes")
sc.words = ["lembur"] * 5
sc.count = 0
G.change(sc)
G.step([])
on = G.sfx.music_on
for ch in "lembur":
    G.step(key(ch)); G.step([])
print("kata selesai:", sc.done_words, "| musik tetap:", G.sfx.music_on == on)
assert sc.done_words == 1 and G.sfx.music_on == on
# layar nama
ns = scenes.NameScene(G, 1, gender="l")
G.change(ns)
G.step([])
for ch in "rahmat":
    G.step(key(ch)); G.step([])
print("nama:", ns.name)
assert ns.name.lower() == "rahmat"
# di luar layar ketik, M tetap mematikan musik
G.change(scenes.TitleScene(G)); G.step([])
before = G.sfx.music_on
G.step(key("m"))
assert G.sfx.music_on != before
print("ketik m ok")
