"""Mode gelut: 2 pemain satu keyboard, atau lawan CPU."""
import random
import pygame

from engine import (W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, BLUE,
                    CONFIRM, BACK, text, panel, bar)
from scenes import Scene, Menu, TitleScene, bg_sky, skyline
import sprites as sp
import data

FLOOR = 162
GRAV = 0.28
JUMP_V = -5.2
FSC = 2           # skala sprite petarung
ROUND_TIME = 60 * 60

MOVES = {
    "punch":   {"start": 4, "active": 4, "rec": 9,  "stun": 16, "kb": 2.4, "box": (8, -50, 22, 12)},
    "kick":    {"start": 8, "active": 5, "rec": 15, "stun": 18, "kb": 3.6, "box": (6, -36, 24, 16)},
    "special": {"start": 6, "active": 14, "rec": 18, "stun": 28, "kb": 5.5, "box": (6, -62, 28, 36)},
}

P1_KEYS = {"left": (pygame.K_a,), "right": (pygame.K_d,), "up": (pygame.K_w,), "down": (pygame.K_s,),
           "punch": (pygame.K_f,), "kick": (pygame.K_g,), "special": (pygame.K_h,)}
P2_KEYS = {"left": (pygame.K_LEFT,), "right": (pygame.K_RIGHT,), "up": (pygame.K_UP,),
           "down": (pygame.K_DOWN,), "punch": (pygame.K_COMMA, pygame.K_KP1),
           "kick": (pygame.K_PERIOD, pygame.K_KP2), "special": (pygame.K_SLASH, pygame.K_KP3)}
# lawan CPU: pemain 1 juga boleh pakai panah + J/K/L
P1_SOLO = {"left": (pygame.K_a, pygame.K_LEFT), "right": (pygame.K_d, pygame.K_RIGHT),
           "up": (pygame.K_w, pygame.K_UP), "down": (pygame.K_s, pygame.K_DOWN),
           "punch": (pygame.K_f, pygame.K_j), "kick": (pygame.K_g, pygame.K_k),
           "special": (pygame.K_h, pygame.K_l)}

_big = {}


def big_person(lk, pose, frame, facing):
    key = (sp.look_key(lk), pose, frame, facing)
    img = _big.get(key)
    if img is None:
        base = sp.person(lk, pose, frame, facing)
        img = pygame.transform.scale(base, (base.get_width() * FSC, base.get_height() * FSC))
        _big[key] = img
    return img


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def read_controls(inp, keys):
    return {"left": inp.h(keys["left"]), "right": inp.h(keys["right"]), "down": inp.h(keys["down"]),
            "up": inp.p(keys["up"]), "punch": inp.p(keys["punch"]), "kick": inp.p(keys["kick"]),
            "special": inp.p(keys["special"])}


EMPTY = {"left": False, "right": False, "down": False, "up": False, "punch": False, "kick": False,
         "special": False}


class Fighter:
    def __init__(self, fdef, x, facing):
        self.d = fdef
        self.look = fdef["look"]
        self.max_hp = fdef["hp"]
        self.speed = fdef["speed"]
        self.wins = 0
        self.meter = 0
        self.reset(x, facing)

    def reset(self, x, facing):
        self.hp = self.max_hp
        self.x = float(x)
        self.y = float(FLOOR)
        self.vx = 0.0
        self.vy = 0.0
        self.facing = facing
        self.state = "idle"
        self.timer = 0
        self.hit_done = False
        self.anim = 0
        self.buf = None
        self.buf_t = 0
        self.flash = 0
        self.landed = False
        self.combo = 0

    def feed(self, ctl):
        """Simpan tombol serang yang ditekan (juga saat hitstop) supaya tidak hilang."""
        for k in ("punch", "kick", "special"):
            if ctl[k]:
                self.buf = k
                self.buf_t = 10

    # --- data gerakan
    def mv(self):
        m = dict(MOVES[self.state])
        q = self.d.get("quick", 0)
        if self.state != "special":
            m["start"] = max(2, m["start"] - (q + 1) // 2)
            m["rec"] = max(4, m["rec"] - q)
        return m

    def damage(self):
        if self.state == "punch":
            return self.d["punch"]
        if self.state == "kick":
            return self.d["kick"]
        return 18

    @property
    def grounded(self):
        return self.y >= FLOOR and self.vy >= 0

    def attacking(self):
        return self.state in MOVES

    def active(self):
        if self.state not in MOVES:
            return False
        m = self.mv()
        return m["start"] <= self.timer < m["start"] + m["active"]

    def hitbox(self):
        bx, by, bw, bh = self.mv()["box"]
        if self.facing > 0:
            return (self.x + bx, self.y + by, bw, bh)
        return (self.x - bx - bw, self.y + by, bw, bh)

    def hurtbox(self):
        if self.state == "block":
            return (self.x - 10, self.y - 78, 20, 78)
        return (self.x - 11, self.y - 80, 22, 80)

    def begin(self, move, sfx):
        self.state = move
        self.timer = 0
        self.hit_done = False
        self.landed = False
        if self.grounded and move != "special":
            self.vx = 0
        sfx.play("special" if move == "special" else "whoosh")

    # --- update
    def update(self, ctl, opp, sfx):
        self.anim += 1
        if self.flash:
            self.flash -= 1
        self.feed(ctl)
        if self.buf_t > 0:
            self.buf_t -= 1
        else:
            self.buf = None

        # fisika
        if not self.grounded or self.vy < 0:
            self.vy += GRAV
        self.y += self.vy
        if self.y >= FLOOR:
            self.y = FLOOR
            self.vy = 0
            if self.state == "jump":
                self.state = "idle"
        self.x += self.vx

        st = self.state
        if st == "ko":
            if self.grounded:
                self.vx *= 0.85
            return
        if st in ("hurt", "blockstun"):
            self.timer -= 1
            self.vx *= 0.85
            if self.timer <= 0:
                self.state = "idle" if self.grounded else "jump"
            return
        if st in MOVES:
            self.timer += 1
            m = self.mv()
            # combo: kalau serangan kena, boleh langsung disambung serangan berikutnya
            if (self.landed and st != "special" and self.buf and self.combo < 3
                    and self.timer >= m["start"] + m["active"]):
                nxt = self.buf
                self.buf = None
                if nxt != "special":
                    self.begin(nxt, sfx)
                    return
                if self.meter >= 100:
                    self.meter = 0
                    self.begin("special", sfx)
                    return
            if st == "special":
                if self.timer < m["start"] + m["active"]:
                    self.vx = 3.4 * self.facing
                else:
                    self.vx *= 0.8
            elif self.grounded:
                self.vx *= 0.6
            if self.timer >= m["start"] + m["active"] + m["rec"]:
                self.state = "idle" if self.grounded else "jump"
            return

        # bebas bergerak
        if opp.state != "ko" and self.grounded:
            self.facing = 1 if opp.x > self.x else -1
        if self.buf == "special" and self.meter >= 100:
            self.meter = 0
            self.buf = None
            self.begin("special", sfx)
            return
        if self.buf in ("punch", "kick"):
            mv = self.buf
            self.buf = None
            self.begin(mv, sfx)
            return
        if not self.grounded:
            self.state = "jump"
            return
        if ctl["down"]:
            self.state = "block"
            self.vx = 0
            return
        if ctl["up"]:
            d = (1 if ctl["right"] else 0) - (1 if ctl["left"] else 0)
            self.vy = JUMP_V
            self.vx = d * self.speed * 1.1
            self.state = "jump"
            sfx.play("jump")
            return
        d = (1 if ctl["right"] else 0) - (1 if ctl["left"] else 0)
        back = d != 0 and d != self.facing
        self.vx = d * self.speed * (0.8 if back else 1.0)
        self.state = "walk" if d else "idle"

    # --- gambar
    def pose(self):
        st = self.state
        if st in ("punch", "special", "kick"):
            m = self.mv()
            if self.timer >= m["start"] - 1 and self.timer < m["start"] + m["active"] + 4:
                return st, 0
            return "idle", 0
        if st == "walk":
            return "walk", (self.anim // 6) % 4
        if st == "jump":
            return "jump", 0
        if st in ("block", "blockstun"):
            return "block", 0
        if st == "hurt":
            return "hurt", 0
        if st == "ko":
            return "ko", 0
        return "idle", (self.anim // 24) % 2

    def draw(self, low):
        pose, fr = self.pose()
        sp.shadow(low, self.x, FLOOR + 1, 26)
        sp.draw_big(low, self.look, self.x, self.y, pose, fr, self.facing, scale=3,
                    flash=bool(self.flash and (self.flash // 2) % 2))


# ================================================================== AI CPU
class Brain:
    def __init__(self, level):
        self.level = max(1, min(3, level))
        self.cool = 30
        self.block_t = 0
        self.move = 0
        self.move_t = 0

    def think(self, me, opp):
        c = dict(EMPTY)
        lv = self.level - 1
        dist = opp.x - me.x
        ad = abs(dist)
        toward = "right" if dist > 0 else "left"
        away = "left" if dist > 0 else "right"
        if opp.state == "ko":
            return c
        if self.block_t > 0:
            self.block_t -= 1
            c["down"] = True
            return c
        if (opp.attacking() and opp.timer <= 3 and ad < 50 and me.grounded
                and random.random() < [0.15, 0.2, 0.32][lv]):
            self.block_t = random.randint(14, 24)
            c["down"] = True
            return c
        if self.move_t > 0:
            self.move_t -= 1
            if self.move:
                c[toward if self.move > 0 else away] = True
        if self.cool > 0:
            self.cool -= 1
            return c
        react = [38, 34, 26][lv]
        if me.meter >= 100 and ad < 60 and random.random() < 0.6:
            c["special"] = True
            self.cool = react + 20
        elif ad < 36:
            r = random.random()
            if r < [0.4, 0.45, 0.55][lv]:
                c["punch" if random.random() < 0.6 else "kick"] = True
                self.cool = react + random.randint(0, 14)
            elif r < 0.85:
                self.move, self.move_t = -1, random.randint(10, 22)
                self.cool = 8
            else:
                self.block_t = random.randint(10, 20)
        elif ad < 46 and random.random() < 0.3:
            c["kick"] = True
            self.cool = react + 6
        else:
            self.move, self.move_t = 1, random.randint(8, 20)
            if random.random() < 0.04:
                c["up"] = True
            self.cool = random.randint(2, 8)
        return c


# ================================================================== arena
def arena_gang(low, t):
    bg_sky(low, (15, 15, 40), (55, 40, 80))
    for i in range(25):
        low.set_at(((i * 61) % W, (i * 17) % 50), (220, 220, 255))
    pygame.draw.rect(low, (90, 75, 75), (0, 40, 70, 125))
    pygame.draw.rect(low, (80, 70, 80), (250, 30, 70, 135))
    pygame.draw.rect(low, (60, 55, 60), (70, 70, 180, 95))
    for k in range(4):
        pygame.draw.rect(low, (255, 220, 120), (12 + (k % 2) * 30, 60 + (k // 2) * 40, 14, 12))
        pygame.draw.rect(low, (255, 220, 120), (264 + (k % 2) * 28, 50 + (k // 2) * 40, 12, 12))
    pygame.draw.line(low, (40, 40, 40), (70, 75), (250, 82))
    for k, c in enumerate([(220, 70, 70), (70, 140, 220), (240, 220, 90), (100, 200, 120)]):
        x = 100 + k * 34
        pygame.draw.rect(low, c, (x, 77 + k, 12, 14))
    pygame.draw.rect(low, (50, 50, 55), (158, 95, 3, 70))
    pygame.draw.circle(low, (255, 240, 170), (159, 95), 3)
    pygame.draw.rect(low, (70, 65, 65), (0, FLOOR, W, H - FLOOR))
    pygame.draw.rect(low, (95, 90, 85), (0, FLOOR, W, 2))


def arena_pasar(low, t):
    bg_sky(low, (120, 190, 250), (230, 240, 255))
    skyline(low, 0, (140, 160, 190), 13, 120, 30, 70)
    for k in range(5):
        x = k * 68 - 10
        c = [(220, 60, 60), (60, 140, 220), (240, 180, 60), (90, 180, 100), (180, 90, 180)][k]
        for j in range(0, 60, 10):
            pygame.draw.rect(low, c if (j // 10) % 2 == 0 else (240, 240, 240), (x + j, 90, 10, 8))
        pygame.draw.rect(low, (130, 90, 60), (x + 4, 98, 52, 30))
        for j in range(4):
            pygame.draw.circle(low, [(250, 120, 60), (250, 220, 80), (120, 200, 90)][j % 3],
                               (x + 12 + j * 12, 104), 4)
    pygame.draw.rect(low, (170, 160, 140), (0, 128, W, FLOOR - 128))
    pygame.draw.rect(low, (120, 110, 100), (0, FLOOR, W, H - FLOOR))


def arena_terminal(low, t):
    bg_sky(low, (250, 160, 100), (255, 220, 160))
    skyline(low, 0, (180, 110, 100), 6, 130, 30, 80)
    pygame.draw.rect(low, (90, 130, 160), (0, 70, W, 60))
    pygame.draw.rect(low, (60, 90, 120), (0, 64, W, 8))
    for k in range(6):
        pygame.draw.rect(low, (200, 220, 230), (14 + k * 52, 82, 36, 26))
    pygame.draw.rect(low, (230, 120, 40), (30 - (t // 2) % 400, 108, 120, 30))
    pygame.draw.rect(low, (120, 120, 125), (0, 138, W, FLOOR - 138))
    pygame.draw.rect(low, (80, 80, 85), (0, FLOOR, W, H - FLOOR))


ARENAS = {"gang": ("Gang Senggol", arena_gang), "pasar": ("Pasar Kaget", arena_pasar),
          "terminal": ("Terminal Kota", arena_terminal)}


# ================================================================ pilih karakter
class CharSelectScene(Scene):
    def track(self):
        return "gelut"

    def __init__(self, game, picks=(0, 1)):
        super().__init__(game)
        self.sel = list(picks)
        self.ready = [False, False]

    def update(self):
        super().update()
        inp = self.inp
        if inp.p(BACK):
            self.game.change(TitleScene(self.game))
            return
        n = len(data.FIGHTERS)
        for i, (l, r, ok, cancel) in enumerate([
                ((pygame.K_a,), (pygame.K_d,), (pygame.K_f, pygame.K_e, pygame.K_SPACE), (pygame.K_g,)),
                ((pygame.K_LEFT,), (pygame.K_RIGHT,), (pygame.K_COMMA, pygame.K_RETURN, pygame.K_KP_ENTER),
                 (pygame.K_PERIOD,))]):
            if not self.ready[i]:
                if inp.p(l):
                    self.sel[i] = (self.sel[i] - 1) % n
                    self.sfx.play("move")
                if inp.p(r):
                    self.sel[i] = (self.sel[i] + 1) % n
                    self.sfx.play("move")
                if inp.p(ok):
                    self.ready[i] = True
                    self.sfx.play("select")
            elif inp.p(cancel):
                self.ready[i] = False
                self.sfx.play("back")
        if all(self.ready):
            g = self.game
            f1 = data.FIGHTERS[self.sel[0]]
            f2 = data.FIGHTERS[self.sel[1]]
            sel = tuple(self.sel)
            g.change(FightScene(g, f1, f2, cpu=False, arena=random.choice(list(ARENAS)), picks=sel))

    def draw(self, low):
        arena_gang(low, self.t)
        dark = pygame.Surface((W, H), pygame.SRCALPHA)
        dark.fill((0, 0, 20, 140))
        low.blit(dark, (0, 0))
        n = len(data.FIGHTERS)
        for k, f in enumerate(data.FIGHTERS):
            x = 160 - (n * 16) // 2 + k * 16 + 8
            pygame.draw.rect(low, (40, 40, 60), (x - 7, 4, 14, 20))
            if k == self.sel[0]:
                pygame.draw.rect(low, (90, 150, 255), (x - 7, 4, 14, 20), 1)
            if k == self.sel[1]:
                pygame.draw.rect(low, (235, 75, 75), (x - 8, 3, 16, 22), 1)

    def draw_ui(self, scr):
        text(scr, "PILIH JAGOAN", SW // 2, 112, 50, YELLOW, "center")
        import portrait
        n = len(data.FIGHTERS)
        for k, f in enumerate(data.FIGHTERS):
            x = (160 - (n * 16) // 2 + k * 16 + 8) * S
            import toon
            if toon.available():
                face = toon.get(f["look"], "idle", 0, 1, 0.9)
                scr.set_clip(pygame.Rect(x - 28, 16, 56, 80))
                scr.blit(face, (x - face.get_width() // 2, 14))
                scr.set_clip(None)
            else:
                face = portrait.get(portrait.FIGHTER_NAMES.get(f["id"], f["name"]), "normal", 0.62)
                scr.blit(face, (x - 26, 18), (2, 4, 52, 74))
            if k == self.sel[0]:
                pygame.draw.rect(scr, (90, 150, 255), (x - 28, 16, 56, 80), 4)
            if k == self.sel[1]:
                pygame.draw.rect(scr, (235, 75, 75), (x - 32, 12, 64, 88), 4)
        for i in range(2):
            f = data.FIGHTERS[self.sel[i]]
            pn = portrait.FIGHTER_NAMES.get(f["id"], f["name"])
            sc = 2.3
            bw = int(portrait.PW * sc) + 12
            bx = (80 * S if i == 0 else 240 * S) - bw // 2
            mood = "ketawa" if self.ready[i] else ("senyum" if (self.t // 90) % 2 else "normal")
            bgc = ((60, 90, 200), (120, 160, 240)) if i == 0 else ((200, 60, 70), (240, 130, 130))
            import toon
            if toon.available():
                toon.draw_box(scr, bx, 400, f["look"], mood, bw, 250, flip=(i == 1), bg=bgc, full=True)
            else:
                portrait.draw_box(scr, bx, 400, pn, mood, scale=sc, flip=(i == 1), bg=bgc)
        for i in range(2):
            f = data.FIGHTERS[self.sel[i]]
            x = 80 * S if i == 0 else 240 * S
            col = BLUE if i == 0 else RED
            if self.ready[i]:
                text(scr, "SIAP!", x, 338, 56, GREEN, "center")
            text(scr, f"P{i + 1}", x, 400, 36, col, "center")
            text(scr, f["name"], x, 438, 44, WHITE, "center")
            text(scr, f["title"], x, 490, 28, CREAM, "center")
        for i in range(2):
            f = data.FIGHTERS[self.sel[i]]
            cx = 80 * S if i == 0 else 240 * S
            y = 522
            for label, val in (("Darah", f["hp"] / 120), ("Kecepatan", f["speed"] / 1.6),
                               ("Tenaga", f["kick"] / 12)):
                text(scr, label, cx - 170, y, 26, WHITE)
                bar(scr, cx - 30, y + 2, 200, 18, val, BLUE if i == 0 else RED)
                y += 34
        # ringkas: deskripsi di bawah
        d1 = data.FIGHTERS[self.sel[0]]["desc"]
        d2 = data.FIGHTERS[self.sel[1]]["desc"]
        text(scr, d1, 80 * S, 636, 28, CREAM, "center")
        text(scr, d2, 240 * S, 636, 28, CREAM, "center")
        text(scr, "P1: A/D pilih, F oke, G batal", 80 * S, 690, 22, GREY, "center")
        text(scr, "P2: Panah pilih, Koma/Enter oke, Titik batal", 240 * S, 690, 22, GREY, "center")
        text(scr, "Esc: kembali", SW // 2, 690, 22, GREY, "center")


# ==================================================================== GELUT
class FightScene(Scene):
    def track(self):
        return "gelut"

    def __init__(self, game, f1def, f2def, cpu=False, on_end=None, level=2, arena="gang",
                 picks=(0, 1)):
        super().__init__(game)
        self.defs = (f1def, f2def)
        self.cpu = cpu
        self.on_end = on_end
        self.picks = picks
        self.arena = arena if arena in ARENAS else "gang"
        self.f = [Fighter(f1def, 100, 1), Fighter(f2def, 220, -1)]
        self.brain = Brain(level) if cpu else None
        self.round = 1
        self.phase = "intro"
        self.pt = 0
        self.time = ROUND_TIME
        self.hitstop = 0
        self.shake = 0
        self.sparks = []
        self.round_winner = None
        self.menu = None
        self.match_winner = None
        self.combo_show = None
        self.shake_off = (0, 0)

    def start_round(self):
        for i, fx in enumerate(self.f):
            fx.reset(100 if i == 0 else 220, 1 if i == 0 else -1)
        self.time = ROUND_TIME
        self.phase = "intro"
        self.pt = 0
        self.round_winner = None
        self.sparks = []

    def controls(self):
        if self.phase != "fight":
            return dict(EMPTY), dict(EMPTY)
        c1 = read_controls(self.inp, P1_SOLO if self.cpu else P1_KEYS)
        if self.cpu:
            c2 = self.brain.think(self.f[1], self.f[0])
        else:
            c2 = read_controls(self.inp, P2_KEYS)
        return c1, c2

    def update(self):
        super().update()
        for s in self.sparks:
            s[0] += s[2]
            s[1] += s[3]
            s[3] += 0.15
            s[4] -= 1
        self.sparks = [s for s in self.sparks if s[4] > 0]
        if self.shake:
            self.shake -= 1

        if self.menu:
            m = self.menu
            m.update(self.inp, self.sfx)
            if m.done and self.menu is m:
                self.menu = None
            return
        if self.phase == "match":
            self.pt += 1
            if self.pt > 60:
                self.match_menu()
            return
        if self.inp.p(BACK) and self.phase in ("fight", "intro"):
            self.pause_menu()
            return

        self.pt += 1
        if self.phase == "intro" and self.pt >= 110:
            self.phase = "fight"
            self.pt = 0
        if self.combo_show:
            self.combo_show[2] -= 1
            if self.combo_show[2] <= 0:
                self.combo_show = None
        if self.hitstop > 0:
            self.hitstop -= 1
            if self.phase == "fight":
                self.feed_during_hitstop()
            return

        c1, c2 = self.controls()
        a, b = self.f
        a.update(c1, b, self.sfx)
        b.update(c2, a, self.sfx)
        self.separate()
        if self.phase == "fight":
            self.resolve(a, b)
            self.resolve(b, a)
            self.time -= 1
            if a.state == "ko" or b.state == "ko" or self.time <= 0:
                self.end_round()
        elif self.phase == "roundend" and self.pt >= 160:
            if max(a.wins, b.wins) >= 2 or self.round >= 5:
                self.phase = "match"
                self.pt = 0
                if a.wins != b.wins:
                    self.match_winner = 0 if a.wins > b.wins else 1
                else:
                    self.match_winner = 0 if a.hp >= b.hp else 1
                if self.cpu and self.match_winner == 0:
                    self.sfx.play("win")
                elif not self.cpu:
                    self.sfx.play("win")
            else:
                self.round += 1
                self.start_round()

    def feed_during_hitstop(self):
        self.f[0].feed(read_controls(self.inp, P1_SOLO if self.cpu else P1_KEYS))
        if not self.cpu:
            self.f[1].feed(read_controls(self.inp, P2_KEYS))

    def separate(self):
        a, b = self.f
        for fx in self.f:
            fx.x = max(14, min(W - 14, fx.x))
        if a.state == "ko" or b.state == "ko":
            return
        if abs(a.y - b.y) > 40:
            return
        dx = b.x - a.x
        if abs(dx) < 24:
            push = (24 - abs(dx)) / 2
            sgn = 1 if dx > 0 else (-1 if dx < 0 else a.facing * -1)
            a.x -= push * sgn
            b.x += push * sgn
            for fx in self.f:
                fx.x = max(14, min(W - 14, fx.x))

    def resolve(self, att, dfn):
        if not att.active() or att.hit_done or dfn.state == "ko":
            return
        if not overlap(att.hitbox(), dfn.hurtbox()):
            return
        att.hit_done = True
        m = att.mv()
        dmg = att.damage()
        chained = dfn.state == "hurt"
        hx = (att.hitbox()[0] + att.hitbox()[2] / 2)
        hy = att.hitbox()[1] + att.hitbox()[3] / 2
        blocking = dfn.state in ("block", "blockstun") and dfn.facing == -att.facing
        if blocking:
            dmg = max(1, round(dmg * (0.35 if att.state == "special" else 0.15)))
            dfn.hp -= dmg
            dfn.state = "blockstun"
            dfn.timer = 10
            dfn.vx = att.facing * m["kb"] * 0.6
            att.meter = min(100, att.meter + 4)
            dfn.meter = min(100, dfn.meter + 6)
            self.sfx.play("block")
            self.spark(hx, hy, (200, 220, 255), 5)
            import fx
            fx.boom(hx * S, hy * S - 30, "TANGKIS!", 0.6, (170, 210, 255))
            self.hitstop = 3
        else:
            att.combo = att.combo + 1 if chained else 1
            att.landed = True
            dmg = max(1, round(dmg * max(0.5, 1 - 0.12 * (att.combo - 1))))
            if att.combo >= 2:
                self.combo_show = [self.f.index(att), att.combo, 70]
            dfn.hp -= dmg
            dfn.state = "hurt"
            finisher = att.combo >= 3
            dfn.timer = 10 if att.combo >= 4 else m["stun"]
            dfn.vx = att.facing * m["kb"] * (2.2 if finisher else 1.0)
            # lawan mentok tembok: penyerang yang terdorong mundur (anti kunci di pojok)
            if dfn.x <= 22 or dfn.x >= W - 22:
                att.vx = -att.facing * m["kb"] * 1.2
            dfn.flash = 8
            if not dfn.grounded:
                dfn.vy = -2.0
            att.meter = min(100, att.meter + 12)
            dfn.meter = min(100, dfn.meter + 8)
            self.sfx.play("kick" if att.state != "punch" else "punch")
            self.spark(hx, hy, (255, 230, 120), 9 if att.state == "special" else 6)
            import fx
            if att.state == "special":
                fx.explode(hx * S, hy * S, 0.55)
            else:
                fx.boom(hx * S, hy * S - 30, "tendang" if att.state == "kick" else "pukul",
                        1.0 if not finisher else 1.3)
            self.hitstop = 7 if att.state == "special" else 4
            self.shake = 8 if att.state == "special" else 5
        if dfn.hp <= 0:
            dfn.hp = 0
            dfn.state = "ko"
            dfn.vy = -3.2
            dfn.vx = att.facing * 2.6
            self.hitstop = 14
            import fx
            fx.boom(dfn.x * S, (dfn.y - 30) * S, "ko", 1.5)
            fx.dust(dfn.x * S, dfn.y * S, 16)
            fx.shake(16)

    def spark(self, x, y, c, n):
        for _ in range(n):
            self.sparks.append([x, y, random.uniform(-2, 2), random.uniform(-2.5, 0.5),
                                random.randint(10, 20), c])

    def end_round(self):
        a, b = self.f
        if a.state == "ko" and b.state != "ko":
            w = 1
        elif b.state == "ko" and a.state != "ko":
            w = 0
        elif a.hp != b.hp:
            w = 0 if a.hp > b.hp else 1
        else:
            w = None
        if w is not None:
            self.f[w].wins += 1
        self.round_winner = w
        self.phase = "roundend"
        self.pt = 0
        self.sfx.play("ko")

    def pause_menu(self):
        def pick(v):
            if v == "quit":
                self.leave(1 if self.cpu else None)
        self.menu = Menu("JEDA", [("Lanjut gelut", "back"),
                                  ("Menyerah" if self.cpu else "Keluar ke menu", "quit")],
                         pick, lambda: None)

    def leave(self, winner):
        if self.cpu and self.on_end:
            self.on_end(winner if winner is not None else 1)
        else:
            self.game.change(TitleScene(self.game))

    def match_menu(self):
        if self.cpu:
            if self.inp.p(CONFIRM):
                self.on_end(self.match_winner)
            return
        if self.menu is None:
            g = self.game

            def pick(v):
                if v == "again":
                    g.change(FightScene(g, self.defs[0], self.defs[1], arena=random.choice(list(ARENAS)),
                                        picks=self.picks))
                elif v == "select":
                    g.change(CharSelectScene(g, self.picks))
                else:
                    g.change(TitleScene(g))
            self.menu = Menu(f"P{self.match_winner + 1} MENANG!",
                             [("Tanding ulang", "again"), ("Ganti jagoan", "select"),
                              ("Menu utama", "menu")], pick)

    def draw(self, low):
        ARENAS[self.arena][1](low, self.t)
        order = sorted(self.f, key=lambda fx: fx.state == "ko", reverse=True)
        for fx in order:
            fx.draw(low)
        for x, y, vx, vy, life, c in self.sparks:
            low.fill(c, (int(x), int(y), 3, 3))
        if self.shake:
            on = getattr(self.game, "settings", {}).get("shake", True)
            self.shake_off = (random.randint(-2, 2) * S, random.randint(-2, 2) * S) if on else (0, 0)
        else:
            self.shake_off = (0, 0)

    def draw_ui(self, scr):
        a, b = self.f
        for i, fx in enumerate(self.f):
            w = 500
            x = 40 if i == 0 else SW - 40 - w
            bar(scr, x, 30, w, 34, fx.hp / fx.max_hp,
                GREEN if fx.hp / fx.max_hp > 0.5 else (ORANGE if fx.hp / fx.max_hp > 0.25 else RED))
            name = fx.d["name"] + (" (CPU)" if self.cpu and i == 1 else "")
            text(scr, name, x if i == 0 else x + w, 72, 32, WHITE, "left" if i == 0 else "right")
            for k in range(2):
                cx = (x + 10 + k * 26) if i == 0 else (x + w - 20 - k * 26)
                pygame.draw.circle(scr, YELLOW if fx.wins > k else (60, 60, 60), (cx, 112), 9)
                pygame.draw.circle(scr, BLACK, (cx, 112), 9, 2)
            import portrait
            pn = portrait.FIGHTER_NAMES.get(fx.d["id"], fx.d["name"])
            if self.phase in ("roundend", "match"):
                won = (self.round_winner == i) if self.phase == "roundend" else (self.match_winner == i)
                ex = "ketawa" if won else "sedih"
            elif fx.state in ("hurt", "blockstun"):
                ex = "kaget"
            elif fx.state == "ko":
                ex = "sedih"
            elif fx.attacking():
                ex = "marah"
            else:
                ex = "normal"
            import toon
            bw = 100
            bgc = ((60, 90, 200), (120, 160, 240)) if i == 0 else ((200, 60, 70), (240, 130, 130))
            if toon.available():
                toon.draw_box(scr, 40 if i == 0 else SW - 40 - bw, 236, fx.look, ex, bw, 100, flip=(i == 1), bg=bgc)
            else:
                portrait.draw_box(scr, 40 if i == 0 else SW - 40 - bw, 236, pn, ex, scale=0.9, flip=(i == 1),
                                  bg=bgc)
            mx = 40 if i == 0 else SW - 40 - 300
            bar(scr, mx, SH - 50, 300, 20, fx.meter / 100,
                YELLOW if fx.meter >= 100 and (self.t // 8) % 2 else ORANGE)
            label = "JURUS KEPEPET SIAP!" if fx.meter >= 100 else "Semangat"
            text(scr, label, mx if i == 0 else mx + 300, SH - 80, 24,
                 YELLOW if fx.meter >= 100 else CREAM, "left" if i == 0 else "right")
        text(scr, str(max(0, self.time // 60)), SW // 2, 26, 64, YELLOW, "center")
        if self.combo_show:
            who, n, tm = self.combo_show
            x = 60 if who == 0 else SW - 60
            text(scr, f"{n} HIT COMBO!", x, 150, 48, ORANGE, "left" if who == 0 else "right")
        text(scr, ARENAS[self.arena][0], SW // 2, 86, 24, CREAM, "center")

        if self.phase == "intro":
            if self.pt < 70:
                text(scr, f"RONDE {self.round}", SW // 2, SH // 2 - 90, 96, WHITE, "center")
            else:
                text(scr, "GELUT!", SW // 2, SH // 2 - 90, 120, RED, "center")
            if self.round == 1:
                if self.cpu:
                    hint = "A/D gerak  W lompat  S tangkis  F pukul  G tendang  H jurus"
                else:
                    hint = "P1: A/D W S + F G H     P2: Panah + , . /"
                text(scr, hint, SW // 2, SH // 2 + 40, 30, CREAM, "center")
        elif self.phase == "roundend":
            ko = any(fx.state == "ko" for fx in self.f)
            text(scr, "K.O.!" if ko else "WAKTU HABIS!", SW // 2, SH // 2 - 110, 110, RED, "center")
            if self.round_winner is None:
                msg = "SERI!"
            else:
                msg = f"{self.f[self.round_winner].d['name']} menang ronde ini"
            text(scr, msg, SW // 2, SH // 2 + 18, 40, WHITE, "center")
        elif self.phase == "match":
            w = self.f[self.match_winner]
            if self.cpu:
                head = "KAMU MENANG!" if self.match_winner == 0 else "KAMU KALAH..."
                text(scr, head, SW // 2, SH // 2 - 120, 100, YELLOW if self.match_winner == 0 else RED,
                     "center")
                if self.pt > 60:
                    text(scr, "Enter: lanjut", SW // 2, SH // 2 + 20, 34, CREAM, "center")
            elif self.pt <= 60:
                text(scr, f"{w.d['name']} JUARA!", SW // 2, SH // 2 - 120, 90, YELLOW, "center")
        if self.menu:
            self.menu.draw(scr)
