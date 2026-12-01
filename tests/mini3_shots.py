"""Minigame cerita: mancing, masak sambal, ujian ngetik, ronda malam - bisa dimainkan sampai selesai."""
import os, sys, tempfile, random
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, minigames3 as m3, world
G = main.Game()
out = os.path.join(HERE, "shots")
G.state = engine.new_state("Yudi", 1, 1)
kd = lambda k, u="": [pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode=u, scancode=0)]
held = set()
class Hd:
    def __getitem__(self, k): return k in held
G.input.update_held = lambda: setattr(G.input, "held", Hd())
def run(sc, policy, shot_at, name, limit=60 * 120):
    res = {}
    sc.done = lambda r: res.update(r)
    G.change(sc)
    n = 0
    while not res and n < limit:
        held.clear()
        ev = policy(sc, n) or []
        G.step(ev); n += 1
        if n == shot_at:
            pygame.image.save(G.screen, os.path.join(out, name + ".png"))
    return res
# mancing
def fish(sc, n):
    if sc.n >= sc.CASTS:
        return kd(pygame.K_RETURN) if sc.over > 45 and n % 5 == 0 else None
    if sc.state == "bite":
        return kd(pygame.K_SPACE)
    if sc.state == "reel" and sc.tension < 0.55:
        held.add(pygame.K_SPACE)
r = run(m3.FishingScene(G, None, 1.0, "MANCING BARENG BAYU", buddy=world.LOOKS["Bayu"]), fish, 700, "mancing")
print("mancing:", r); assert r and r["perfect"] >= 3
# sambal
def sambal(sc, n):
    if sc.phase == "pick" and n % 6 == 0:
        k = sc.orders[sc.round][len(sc.got)]
        return kd((pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)[k])
    if sc.phase == "ulek" and n % 4 == 0:
        return kd(pygame.K_LEFT if (n // 4) % 2 else pygame.K_RIGHT)
    if sc.phase == "end" and sc.over > 45:
        return kd(pygame.K_RETURN)
r = run(m3.SambalScene(G, None), sambal, 520, "sambal")
print("sambal:", r); assert r and r["score"] >= 80
# ngetik
def ketik(sc, n):
    if sc.time > 0 and sc.count <= 0 and n % 5 == 0:
        w = sc.word(); ch = w[len(sc.typed)]
        return kd(pygame.K_a, ch)
    if sc.time <= 0 and sc.over > 45:
        return kd(pygame.K_RETURN)
r = run(m3.TypingScene(G, None, "Excel Dasar"), ketik, 600, "ngetik")
print("ngetik:", r); assert r and r["words"] >= 10
# ronda
def ronda(sc, n):
    if sc.time <= 0:
        return kd(pygame.K_RETURN) if sc.over > 45 else None
    th = [t for t in sc.things if t[2] == "maling"]
    if th:
        t = th[0]
        if sc.lx < t[0] - 2: held.add(pygame.K_RIGHT)
        if sc.lx > t[0] + 2: held.add(pygame.K_LEFT)
        if sc.ly < t[1] - 14: held.add(pygame.K_DOWN)
        if sc.ly > t[1] - 10: held.add(pygame.K_UP)
        import math
        if math.hypot(t[0] - sc.lx, t[1] - 12 - sc.ly) < 12:
            return kd(pygame.K_SPACE)
r = run(m3.RondaScene(G, None), ronda, 900, "ronda")
print("ronda:", r); assert r and r["perfect"] >= 3
print("mini3 ok")
