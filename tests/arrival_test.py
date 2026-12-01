"""Kedatangan pertama di Jawa: Pak Sarip hanya kalau naik kapal; teks sesuai kendaraan; tersimpan langsung."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, travel
G = main.Game()
for a, b, veh in (("surabaya", "bandung", "Kereta"), ("desa", "surabaya", "Kapal")):
    G.state = engine.new_state("Yudi", 1, 1); G.state.update(city=a, slot=0, mq=2, money=300000)
    G.state["flags"].update(merantau=True, pamitan=True)
    tr = travel.TransitScene(G, a, b, 2, veh)
    G.change(tr); G.step([])
    tr.arrive()
    for _ in range(3): G.step([])
    G.scene.on_done()                       # tutup layar 'TIBA DI ...'
    for _ in range(3): G.step([])
    tk = G.scene.talk
    txt = " | ".join(m for _, m in tk["lines"])
    has_sarip = any(w == "Pak Sarip" for w, _ in tk["lines"])
    print(veh, "->", G.state["city"], "Sarip:", has_sarip, "|", txt[:120])
    assert has_sarip == (veh == "Kapal")
    assert ("Turun dari kereta" in txt) == (veh == "Kereta")
print("kedatangan ok")
