"""Panggung adegan: latar dalam rumah + tokoh yang bergerak & beraksi sesuai dialog.

Baris dialog boleh punya elemen ke-4: daftar aksi, misal
    ("rumah", "Bapak", "...", [("gebrak", "Bapak")])
Aksi: masuk, pergi, gebrak, tendang, tunjuk, mondar, nangis, pungut, peluk:<target>,
      dekati:<target>, gemetar, banting (pintu), diam (berhenti nangis/gemetar).
Kalau tidak ada daftar aksi, kata kunci di teks dipakai (menggebrak, menendang, ...)."""
import math
import random

import pygame

from engine import W, H, S
import sprites as sp

FLOOR = 150            # kaki tokoh (koordinat layar rendah, sebelum digeser -30)
DOOR_X = 286
TABLE_X = 150
BUCKET_X0 = 236

KEYWORDS = [("menggebrak", "gebrak"), ("gebrak", "gebrak"), ("menendang", "tendang"), ("membanting pintu", "pergi"),
            ("pergi lagi", "pergi"), ("menangis", "nangis"), ("terisak", "nangis"), ("memunguti", "pungut"),
            ("memeluk", "peluk"), ("menunjuk", "tunjuk"), ("gemetar", "gemetar")]


def _screen(x, y):
    return int(x * S), int((y - 30) * S)


class Actor:
    def __init__(self, name, look, x, vis=True):
        self.name = name
        self.look = look
        self.x = float(x)
        self.tx = float(x)
        self.vis = vis
        self.facing = 1
        self.pose = None
        self.ptime = 0
        self.tear = False
        self.shake = 0
        self.after = None          # aksi setelah sampai tujuan
        self.pace = 0
        self.crouch = False
        self.hop = 0
        self.mood = "marah" if name == "Bapak" else "sedih"     # adegan rumah: tegang & sedih

    def walking(self):
        return abs(self.tx - self.x) > 1.0


class Stage:
    def __init__(self, player_name):
        import data
        import world
        self.player = player_name
        L = world.LOOKS
        self.actors = {
            "Ibu": Actor("Ibu", L["Ibu"], 72),
            player_name: Actor(player_name, data.PLAYER_LOOK, 108),
            "Bapak": Actor("Bapak", L["Bapak"], DOOR_X, vis=False),
            "Dinda": Actor("Dinda", L["Dinda"], 22, vis=False),
        }
        self.t = 0
        self.speaker = None
        self.door = 0.0            # 0 tertutup .. 1 terbuka
        self.door_hold = 0
        self.table_shake = 0
        self.lamp = 0.0
        self.glass = {"state": "ok", "x": 160.0, "y": 118.0, "vx": 0.0, "vy": 0.0}
        self.shards = []
        self.bucket = {"state": "ok", "x": float(BUCKET_X0), "y": 146.0, "vx": 0.0, "vy": 0.0, "rot": 0.0}
        self.puddle = 0

    # ------------------------------------------------------------ aksi
    def actor(self, name):
        if name in ("{N}", "", None):
            name = self.player
        return self.actors.get(name)

    def on_line(self, who, msg, acts):
        self.settle()
        self.speaker = who if who in self.actors else (self.player if who == self.player else None)
        sa = self.actor(who) if who else None
        if sa is not None:                        # wajah ikut isi kalimat
            import portrait
            e = portrait.auto_expr(sa.name, msg)
            sa.mood = {"marah": "marah", "sedih": "sedih", "kaget": "takut",
                       "senyum": None, "ketawa": None}.get(e, sa.mood)
        if acts is None:
            low = msg.lower()
            acts = []
            for kw, a in KEYWORDS:
                if kw in low and who:
                    acts.append((a, who))
                    break
        for item in acts:
            act, name = item[0], item[1] if len(item) > 1 else who
            target = None
            if ":" in act:
                act, target = act.split(":", 1)
            self.do(act, self.actor(name), target)

    def do(self, act, a, target=None):
        import fx
        if a is None and act not in ("banting",):
            return
        if act == "masuk":
            a.vis = True
            a.x = DOOR_X
            a.tx = 232 if a.name == "Bapak" else 160
            self.door, self.door_hold = 1.0, 30
            fx.boom(*_screen(DOOR_X, 80), "BRAK!", 1.0, (255, 120, 80))
            fx.shake(8)
        elif act == "pergi":
            a.tx = DOOR_X + 4
            a.after = "keluar"
        elif act == "banting":
            self.slam()
        elif act == "gebrak":
            a.mood = "marah"
            a.tx = TABLE_X + (24 if a.x >= TABLE_X else -24)
            a.after = "gebrak"
        elif act == "tendang":
            a.mood = "marah"
            b = self.bucket
            a.tx = b["x"] + 14          # selalu dari kanan, ember terpental ke dalam ruangan
            a.after = "tendang"
        elif act == "tunjuk":
            a.mood = "marah"
            a.pose, a.ptime = "punch", 26
            a.hop = 8
        elif act == "mondar":
            a.mood = "marah"
            a.pace = 150
        elif act == "nangis":
            a.vis = True
            a.tear = True
            a.mood = "sedih"
        elif act == "diam":
            a.tear = False
            a.shake = 0
            a.crouch = False
        elif act == "gemetar":
            a.shake = 120
            a.mood = "takut"
        elif act == "pungut":
            spot = self.shards[0][0] if self.shards else TABLE_X + 10
            a.tx = spot + 16
            a.after = "jongkok"
        elif act in ("peluk", "dekati"):
            other = self.actor(target or self.player)
            if other and other is not a:
                side = 1 if a.x > other.x else -1
                a.tx = other.x + side * (12 if act == "peluk" else 30)
                if act == "peluk":
                    a.after = "peluk"

    def do_after(self, a):
        act, a.after = a.after, None
        if act == "gebrak":
            a.pose, a.ptime = "punch", 22
            self.impact_table(a)
        elif act == "tendang":
            a.pose, a.ptime = "kick", 22
            self.kick_bucket(a)
        elif act == "keluar":
            a.vis = False
            self.slam()
        elif act == "jongkok":
            a.crouch = True
        elif act == "peluk":
            a.pose, a.ptime = "block", 90

    def settle(self):
        """Selesaikan aksi yang belum tuntas (pemain menekan Enter cepat)."""
        for a in self.actors.values():
            if a.after:
                a.x = a.tx
                self.do_after(a)
            a.pace = 0
        g = self.glass
        if g["state"] == "fly":
            g["y"] = 999
        if self.door_hold:
            self.door_hold = 1

    def slam(self):
        import fx
        self.door, self.door_hold = 1.0, 0
        self.lamp = max(self.lamp, 0.6)
        fx.boom(*_screen(DOOR_X, 78), "BLAM!", 1.2, (255, 110, 90))
        fx.shake(12)
        fx.dust(*_screen(DOOR_X, 118), 8)

    def impact_table(self, a):
        import fx
        self.table_shake = 18
        self.lamp = 1.0
        g = self.glass
        if g["state"] == "ok":
            g["state"] = "fly"
            g["vx"] = -1.6 if a.x > TABLE_X else 1.6
            g["vy"] = -3.2
        fx.boom(*_screen(TABLE_X, 100), "BRAK!", 1.3, (255, 200, 70))
        fx.shake(14)

    def kick_bucket(self, a):
        import fx
        b = self.bucket
        b["state"] = "fly"
        b["vx"] = -3.4
        b["vy"] = -3.0
        fx.boom(*_screen(b["x"], 120), "GEDUBRAK!", 1.2, (255, 150, 60))
        fx.splash(*_screen(b["x"], 140), 14)
        fx.shake(10)

    # ------------------------------------------------------------ jalan
    def update(self, typing):
        import fx
        self.t += 1
        if self.door_hold > 0:
            self.door_hold -= 1
            if self.door_hold == 0:
                self.slam()
        if self.door_hold == 0 and self.door > 0:
            self.door = max(0.0, self.door - 0.12)
        if self.table_shake:
            self.table_shake -= 1
        self.lamp *= 0.985
        g = self.glass
        if g["state"] == "fly":
            g["x"] += g["vx"]
            g["y"] += g["vy"]
            g["vy"] += 0.35
            if g["y"] >= FLOOR - 2:
                g["state"] = "pecah"
                for _ in range(7):
                    self.shards.append([g["x"] + random.uniform(-10, 10), FLOOR - random.uniform(0, 4),
                                        random.choice([(200, 230, 240), (150, 200, 220), (240, 250, 255)])])
                fx.boom(*_screen(g["x"], 128), "PRANG!", 0.9, (170, 220, 255))
                fx.splash(*_screen(g["x"], 146), 10)
        b = self.bucket
        if b["state"] == "fly":
            b["x"] += b["vx"]
            b["y"] += b["vy"]
            b["vy"] += 0.4
            b["rot"] += b["vx"] * 6
            if b["y"] >= 146:
                b["y"] = 146
                b["vy"] = -b["vy"] * 0.35
                b["vx"] *= 0.7
                self.puddle = max(self.puddle, 40)
                if abs(b["vx"]) < 0.3:
                    b["state"] = "guling"
        for a in self.actors.values():
            if not a.vis:
                continue
            if a.pace > 0:
                a.pace -= 1
                if not a.walking():
                    a.tx = 214 if a.x > 236 else 258
            spd = 2.6 if a.after else 1.6
            if a.walking():
                a.x += spd if a.tx > a.x else -spd
                a.facing = 1 if a.tx > a.x else -1
            else:
                a.x = a.tx
                if a.after:
                    self.do_after(a)
                self.face(a)
            if a.ptime > 0:
                a.ptime -= 1
                if a.ptime == 0:
                    a.pose = None
            if a.hop > 0:
                a.hop -= 1
            if a.shake > 0:
                a.shake -= 1

    def face(self, a):
        """Hadapkan tokoh ke lawan bicaranya."""
        if a.name == self.player:
            others = [o for o in self.actors.values() if o.vis and o is not a]
            sp_ = self.actors.get(self.speaker) if self.speaker and self.speaker != self.player else None
            ref = sp_ if (sp_ and sp_.vis) else (self.actors["Bapak"] if self.actors["Bapak"].vis else
                                                 (others[0] if others else None))
        else:
            ref = self.actors[self.player]
        if ref is not None and ref is not a:
            a.facing = 1 if ref.x > a.x else -1

    # ------------------------------------------------------------ gambar
    def draw(self, low, t):
        night = True
        # dinding gedek
        low.fill((186, 152, 108), (0, 0, W, 122))
        for x in range(0, W, 6):
            pygame.draw.line(low, (172, 138, 96), (x, 0), (x, 122))
        for y in range(4, 96, 8):
            pygame.draw.line(low, (198, 166, 120), (0, y), (W, y))
        pygame.draw.rect(low, (128, 90, 60), (0, 96, W, 26))
        pygame.draw.rect(low, (104, 72, 48), (0, 96, W, 3))
        # lantai papan
        pygame.draw.rect(low, (138, 96, 64), (0, 122, W, H - 122))
        for y in range(126, H, 9):
            pygame.draw.line(low, (118, 80, 52), (0, y), (W, y))
        for k, y in enumerate(range(122, H, 9)):
            for x in range((k * 23) % 60, W, 60):
                pygame.draw.line(low, (118, 80, 52), (x, y), (x, y + 9))
        # jendela malam
        pygame.draw.rect(low, (92, 62, 40), (48, 34, 46, 40), border_radius=3)
        pygame.draw.rect(low, (26, 34, 70) if night else (150, 200, 240), (52, 38, 38, 32))
        pygame.draw.circle(low, (240, 236, 200), (80, 47), 5)
        pygame.draw.circle(low, (26, 34, 70), (82, 45), 4)
        for sx, sy in ((58, 44), (66, 60), (74, 41), (86, 64)):
            low.set_at((sx, sy), (230, 230, 250))
        pygame.draw.line(low, (92, 62, 40), (71, 38), (71, 70), 2)
        pygame.draw.line(low, (92, 62, 40), (52, 54), (90, 54), 2)
        # foto keluarga & kalender
        pygame.draw.rect(low, (80, 54, 36), (120, 40, 24, 18))
        pygame.draw.rect(low, (220, 210, 186), (122, 42, 20, 14))
        for k, c in enumerate(((140, 90, 70), (90, 110, 160), (200, 150, 110), (120, 160, 110))):
            pygame.draw.circle(low, c, (125 + k * 5, 50), 2)
        pygame.draw.rect(low, (240, 236, 226), (206, 42, 18, 22))
        pygame.draw.rect(low, (200, 60, 60), (206, 42, 18, 5))
        # pintu kamar bertirai (kiri)
        pygame.draw.rect(low, (60, 40, 30), (6, 52, 30, 70))
        for k in range(5):
            x = 7 + k * 6
            wave = int(math.sin(t / 20 + k) * 1)
            pygame.draw.rect(low, (170, 60, 70) if k % 2 else (190, 80, 90), (x + wave, 52, 6, 66))
        # pintu depan (kanan)
        pygame.draw.rect(low, (70, 46, 30), (270, 50, 36, 72))
        if self.door > 0.05:
            pygame.draw.rect(low, (14, 18, 36), (272, 52, 32, 70))
            for sx, sy in ((280, 60), (296, 70), (288, 84)):
                low.set_at((sx, sy), (220, 220, 250))
            leaf = max(4, int(32 * (1 - self.door)))
            pygame.draw.rect(low, (132, 88, 52), (272, 52, leaf, 70))
        else:
            pygame.draw.rect(low, (132, 88, 52), (272, 52, 32, 70))
            pygame.draw.rect(low, (112, 74, 44), (276, 58, 24, 26), 1)
            pygame.draw.rect(low, (112, 74, 44), (276, 90, 24, 26), 1)
            pygame.draw.circle(low, (220, 190, 90), (299, 90), 2)
        # ember
        b = self.bucket
        if self.puddle:
            pygame.draw.ellipse(low, (110, 150, 190), (int(b["x"]) - 22, 144, 44, 8))
        bimg = pygame.Surface((14, 14), pygame.SRCALPHA)
        pygame.draw.polygon(bimg, (60, 120, 200), [(1, 2), (13, 2), (11, 13), (3, 13)])
        pygame.draw.line(bimg, (40, 90, 160), (1, 2), (13, 2), 2)
        pygame.draw.arc(bimg, (60, 60, 70), (2, -4, 10, 10), 0, math.pi, 1)
        if b["state"] != "ok":
            bimg = pygame.transform.rotate(bimg, b["rot"] if b["state"] == "fly" else 90)
        low.blit(bimg, bimg.get_rect(midbottom=(int(b["x"]), int(b["y"]) + 2)))
        # meja + gelas + teko
        dx = random.randint(-1, 1) if self.table_shake else 0
        dy = -1 if self.table_shake and self.table_shake % 4 < 2 else 0
        tx = TABLE_X + dx
        pygame.draw.ellipse(low, (90, 60, 40), (tx - 30, 142, 60, 8))
        pygame.draw.rect(low, (110, 70, 44), (tx - 26, 126 + dy, 4, 22))
        pygame.draw.rect(low, (110, 70, 44), (tx + 22, 126 + dy, 4, 22))
        pygame.draw.rect(low, (150, 100, 62), (tx - 30, 120 + dy, 60, 7), border_radius=2)
        pygame.draw.rect(low, (176, 122, 78), (tx - 30, 120 + dy, 60, 2))
        pygame.draw.ellipse(low, (200, 200, 196), (tx - 18, 110 + dy, 14, 11))
        pygame.draw.rect(low, (200, 200, 196), (tx - 20, 114 + dy, 3, 2))
        g = self.glass
        if g["state"] in ("ok", "fly"):
            gx, gy = (tx + 10, 118 + dy) if g["state"] == "ok" else (int(g["x"]), int(g["y"]))
            pygame.draw.rect(low, (200, 230, 245), (gx - 3, gy - 7, 6, 8))
            pygame.draw.rect(low, (150, 100, 60), (gx - 2, gy - 4, 4, 4))
        for sx, sy, c in self.shards:
            pygame.draw.polygon(low, c, [(sx, sy), (sx + 2, sy - 2), (sx + 3, sy + 1)])
        # lampu gantung berayun
        ang = math.sin(self.t / 9) * 0.5 * self.lamp + math.sin(t / 50) * 0.03
        lx, ly = 160 + int(math.sin(ang) * 30), 6 + int(math.cos(ang) * 30)
        pygame.draw.line(low, (40, 30, 24), (160, 0), (lx, ly), 1)
        pygame.draw.polygon(low, (70, 60, 50), [(lx - 6, ly + 4), (lx + 6, ly + 4), (lx + 3, ly), (lx - 3, ly)])
        pygame.draw.circle(low, (255, 236, 160), (lx, ly + 5), 3)
        glow = pygame.Surface((W, H))
        glow.fill((0, 0, 0))
        for k in range(10, 0, -1):
            v = (10 - k + 1)
            pygame.draw.circle(glow, (v * 5, v * 4, v * 2), (lx, ly + 40), k * 13)
        low.blit(glow, (0, 0), special_flags=pygame.BLEND_ADD)
        shade = pygame.Surface((W, H))
        shade.fill((200, 196, 230))
        low.blit(shade, (0, 0), special_flags=pygame.BLEND_MULT)
        # tokoh (diantre, digambar HD di atas)
        for a in sorted(self.actors.values(), key=lambda o: o.x):
            if not a.vis:
                continue
            x = a.x + (random.randint(-1, 1) if a.shake and self.t % 2 else 0)
            y = FLOOR + (3 if a.crouch else 0)
            if a.walking():
                pose, frame = "walk", (self.t // 7) % 4
            elif a.pose:
                pose, frame = a.pose, 0
                if a.hop:
                    x += a.facing * min(6, a.hop)
            elif a.crouch:
                pose, frame = "block", 0
            else:
                pose, frame = "idle", (self.t // 30) % 2
                if a.name == self.speaker and self.t % 16 < 8:
                    y -= 1
            look = a.look | {"mood": a.mood} if a.mood else a.look
            sp.draw_person(low, look, x, y, pose, frame, a.facing)

    def draw_over(self, scr):
        """Air mata & tanda bicara di atas tokoh HD (koordinat layar)."""
        for a in self.actors.values():
            if not a.vis:
                continue
            hx, hy = _screen(a.x, FLOOR - 40 + (3 if a.crouch else 0))
            if a.tear:
                for k in range(2):
                    ph = (self.t + k * 13) % 26
                    ex = hx + (6 if a.facing > 0 else -6) + k * 2 * a.facing
                    pygame.draw.circle(scr, (120, 190, 255), (ex, hy + ph), 4)
                    pygame.draw.circle(scr, (220, 240, 255), (ex - 1, hy + ph - 1), 1)
            if a.shake:
                for k in (-1, 1):
                    pygame.draw.line(scr, (255, 255, 255), (hx + k * 40, hy - 10), (hx + k * 50, hy - 18), 3)
            if a.name == "Bapak" and (a.pose in ("punch", "kick") or a.after):
                for k in range(3):
                    ax = hx - 16 + k * 16
                    pygame.draw.line(scr, (255, 70, 60), (ax, hy - 64), (ax + 6, hy - 52), 4)
