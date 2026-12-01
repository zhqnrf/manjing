"""Pamit di dermaga: kartu zoom gelang & kaos, ekspresi sesuai kalimat, lambaian tangan."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, city, island, kisah, hadiah, portrait
G = main.Game()
isl = island.get_island()
out = os.path.join(HERE, "shots")
x, y = isl.spawn_for("desa", ("kapal",))
G.state = engine.new_state("Budi", 1, 1); G.state.update(city="desa", slot=0, mq=2, pos=[x, y], money=250000)
G.state["flags"]["bayu_met"] = True
G.change(city.CityScene(G))
for _ in range(20): G.step([])
G.scene.talk = None
kisah.pamitan(G.scene, lambda: None)
ev = lambda: [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r", scancode=0)]
seen = []
for k in range(30):
    for _ in range(50): G.step([])
    tk = getattr(G.scene, "talk", None)
    if not tk: break
    who, msg = tk["lines"][tk["i"]]
    tag = msg[:18].replace(" ", "_").replace(".", "").replace("!", "").replace(",", "")
    print(k, who, msg[:30], hadiah._cur and hadiah._cur[0])
    if hadiah.active() or "melambai" in msg or "WOI" in msg or "Bapak mana" in msg:
        pygame.image.save(G.screen, os.path.join(out, f"hadiah_{k:02d}.png"))
        seen.append((k, who, portrait.auto_expr(who, msg), hadiah._cur and hadiah._cur[0]))
    G.step(ev()); G.step(ev())
for s in seen: print(s)
assert any(s[3] == "gelang" for s in seen) and any(s[3] == "kaos" for s in seen)
print("hadiah ok")
