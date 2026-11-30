"""Simulasi: pemain 'rata-rata' (bot sederhana) lawan CPU tiap level."""
import os, sys, random, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, fight, data

class Held:
    keys = set()
    def __getitem__(self, k): return k in self.keys
held = Held()
engine.Input.update_held = lambda self: setattr(self, "held", held)
G = main.Game()
def kd(k): return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)

def match(level, seed):
    random.seed(seed)
    res = []
    G.change(fight.FightScene(G, data.fighter("raka"), data.fighter("codet"), cpu=True,
                              on_end=res.append, level=level))
    G.step([])
    for i in range(40000):
        sc = G.scene
        if sc.phase == "match":
            return sc.match_winner
        me, op = sc.f
        press, hold = [], set()
        d = op.x - me.x
        if abs(d) > 36:
            hold.add(pygame.K_d if d > 0 else pygame.K_a)
        elif op.attacking() and random.random() < 0.35:
            hold.add(pygame.K_s)
        elif i % 9 == 0 and random.random() < 0.7:
            press.append(random.choice([pygame.K_f, pygame.K_f, pygame.K_g, pygame.K_h]))
        held.keys = hold
        G.step([kd(k) for k in press])
    return None

for lv in (1, 2, 3):
    wins = sum(1 for s in range(12) if match(lv, s) == 0)
    print(f"level {lv}: pemain menang {wins}/12")
