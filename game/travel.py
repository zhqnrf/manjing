"""Peta perjalanan antar kota (Pulau Jawa) dan animasi di jalan."""
import math
import pygame

from engine import (hilite, W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, BLUE,
                    CONFIRM, BACK, UP, DOWN, LEFT, RIGHT, text, panel, rupiah, save_game)
from scenes import Scene, ResultScene, EndingScene, bg_bus
import buildings as bl
import world
import story

JAVA = [(34, 76), (52, 70), (78, 66), (100, 72), (126, 80), (150, 84), (176, 88), (206, 88), (236, 86),
        (262, 88), (288, 92), (304, 100), (300, 110), (276, 114), (246, 116), (214, 118), (182, 120),
        (150, 116), (120, 112), (92, 108), (64, 102), (40, 94)]
MADURA = [(268, 84), (288, 82), (306, 85), (300, 90), (276, 90)]
VOLCANO = [(96, 86), (134, 92), (160, 96), (196, 100), (226, 102), (250, 104), (282, 106)]


class TravelScene(Scene):
    def track(self):
        return "pulau" if getattr(self, "ferry", False) else "kota"

    def __init__(self, game, kind="terminal"):
        super().__init__(game)
        st = self.st
        self.here = st["city"]
        self.ferry = kind == "kapal"
        self.dests = [c for c in world.CITY_ORDER if c != self.here and world.route(self.here, c, self.ferry)]
        self.i = 0
        self.msg = None if self.dests else "Tidak ada rute dari sini."

    def info(self, dest):
        return world.route(self.here, dest, self.ferry)

    def update(self):
        super().update()
        inp = self.inp
        g = self.game
        if inp.p(BACK):
            from city import CityScene
            g.change(CityScene(g))
            return
        if not self.dests:
            if inp.p(CONFIRM):
                from city import CityScene
                g.change(CityScene(g))
            return
        if inp.p(UP) or inp.p(LEFT):
            self.i = (self.i - 1) % len(self.dests)
            self.sfx.play("move")
            self.msg = None
        elif inp.p(DOWN) or inp.p(RIGHT):
            self.i = (self.i + 1) % len(self.dests)
            self.sfx.play("move")
            self.msg = None
        elif inp.p(CONFIRM) and self.dests:
            dest = self.dests[self.i]
            cost, dur, veh = self.info(dest)
            st = self.st
            bekal = world.BEKAL if (self.here == "desa" and not st["flags"].get("merantau")) else 0
            if st["money"] < cost + bekal:
                extra = f" (tiket + bekal makan {rupiah(bekal)})" if bekal else ""
                self.msg = f"Uang kurang {rupiah(cost + bekal - st['money'])}{extra}. Kerja dulu, ya."
                self.sfx.play("bad")
                return
            if bekal:
                st["flags"]["merantau"] = True
            st["money"] -= cost + bekal
            self.sfx.play("select")
            g.change(TransitScene(g, self.here, dest, dur, veh))

    def draw(self, low):
        low.fill((40, 100, 160))
        for i in range(70):
            x = (i * 53 + self.t // 3) % W
            y = (i * 37) % H
            low.fill((70, 130, 190), (x, y, 4, 1))
        import island
        isl = island.get_island()
        mx, my, mw, mh = self.map_rect()
        pygame.draw.rect(low, (20, 50, 90), (mx - 2, my - 2, mw + 4, mh + 4), border_radius=3)
        low.blit(pygame.transform.scale(isl.mini, (mw, mh)), (mx, my))
        pos = self.map_pos()
        here = pos[self.here]
        for cid, (x, y) in pos.items():
            col = (90, 200, 255) if cid == self.here else (240, 240, 240)
            pygame.draw.circle(low, (30, 30, 40), (x, y), 4)
            pygame.draw.circle(low, col, (x, y), 3)
        if not self.dests:
            return
        dest = self.dests[self.i]
        to = pos[dest]
        # garis rute (putus-putus bergerak)
        dist = math.dist(here, to)
        n = int(dist // 4)
        for k in range(n):
            if (k + self.t // 6) % 2 == 0:
                a = k / n
                x = here[0] + (to[0] - here[0]) * a
                y = here[1] + (to[1] - here[1]) * a - math.sin(a * math.pi) * 10
                low.fill((255, 230, 90), (int(x), int(y), 2, 2))
        pygame.draw.circle(low, (30, 30, 40), to, 5)
        pygame.draw.circle(low, (255, 220, 80), to, 4)
        bob = int(math.sin(self.t / 8) * 2)
        pygame.draw.polygon(low, (230, 60, 60), [(to[0], to[1] - 6 + bob), (to[0] - 4, to[1] - 13 + bob),
                                                 (to[0] + 4, to[1] - 13 + bob)])

    ROWS = 3                         # baris tujuan yang terlihat sekaligus (bisa digulir)

    def map_rect(self):
        """Peta pulau utuh di atas panel daftar (koordinat layar rendah)."""
        import island
        top, bottom = 22, (SH - 228) // S
        mh = bottom - top
        mw = int(mh * island.MW / island.MH)
        return (W - mw) // 2, top, mw, mh

    def map_pos(self):
        import island
        mx, my, mw, mh = self.map_rect()
        out = {}
        for cid, (x0, y0, w, h) in island.DISTRICTS.items():
            out[cid] = (int(mx + (x0 + w / 2) * mw / island.MW), int(my + (y0 + h / 2) * mh / island.MH))
        return out

    def draw_ui(self, scr):
        text(scr, "PELABUHAN - KAPAL ANTAR PULAU" if self.ferry else "TERMINAL BUS & STASIUN KERETA",
             SW // 2, 16, 44, YELLOW, "center")
        show = {self.here} | set(self.dests)
        for cid, (x, y) in self.map_pos().items():
            if cid in show:
                text(scr, world.CITIES[cid]["name"], x * S, y * S + 14, 24, WHITE, "center")
        panel(scr, (40, SH - 220, SW - 80, 200))
        text(scr, f"Kamu di: {world.CITIES[self.here]['name']}", 70, SH - 204, 30, BLUE)
        text(scr, f"Uang: {rupiah(self.st['money'])}", SW - 70, SH - 204, 30, GREEN, "right")
        y = SH - 164
        top = max(0, min(self.i - 1, len(self.dests) - self.ROWS))
        if top > 0:
            pygame.draw.polygon(scr, YELLOW, [(SW - 70, SH - 158), (SW - 80, SH - 146), (SW - 60, SH - 146)])
        if top + self.ROWS < len(self.dests):
            pygame.draw.polygon(scr, YELLOW, [(SW - 70, SH - 66), (SW - 80, SH - 78), (SW - 60, SH - 78)])
        for k, cid in enumerate(self.dests):
            if not top <= k < top + self.ROWS:
                continue
            cost, dur, veh = self.info(cid)
            sel = k == self.i
            if sel:
                hilite(scr, (60, y - 4, SW - 120, 36))
            ok = self.st["money"] >= cost
            label = (f"{'>' if sel else ' '} {world.CITIES[cid]['name']:14}  {veh:6}  {rupiah(cost):>11}   "
                     f"lama {dur} waktu")
            text(scr, label, 76, y, 30, (YELLOW if sel else WHITE) if ok else GREY)
            y += 38
        foot = self.msg or (f"Atas/Bawah pilih kota ({self.i + 1}/{len(self.dests)})   Enter berangkat   "
                            "Esc batal   (1 hari = 4 waktu)")
        text(scr, foot, SW // 2, SH - 44, 24, RED if self.msg else GREY, "center")


class TransitScene(Scene):
    def track(self):
        return "pulau" if getattr(self, "veh", "") == "Kapal" else "kota"

    BOARD, RIDE, LAND = 330, 210, 170      # lama tiap babak animasi kereta (frame)

    def __init__(self, game, a, b, dur, veh):
        super().__init__(game)
        self.a, self.b, self.dur, self.veh = a, b, dur, veh
        self.total = (self.BOARD + self.RIDE + self.LAND) if veh == "Kereta" else 170

    def update(self):
        super().update()
        if self.veh == "Kereta":
            if self.t in (60, self.BOARD + self.RIDE + 20):
                self.sfx.play("st_kota")                   # klakson kereta
            if self.inp.p(CONFIRM) and self.t > 30:
                # Enter: lompat ke babak berikutnya, lalu selesai
                if self.t < self.BOARD:
                    self.t = self.BOARD
                elif self.t < self.BOARD + self.RIDE:
                    self.t = self.BOARD + self.RIDE
                else:
                    self.arrive()
                    return
            if self.t > self.total:
                self.arrive()
            return
        if self.t > 170 or (self.t > 40 and self.inp.p(CONFIRM)):
            self.arrive()

    def arrive(self):
        g = self.game
        st = self.st
        lines = [f"Naik {self.veh.lower()} dari {world.CITIES[self.a]['name']} ke {world.CITIES[self.b]['name']}."]
        total = st["slot"] + self.dur
        if total > 3:
            nights = total // 4
            rest = total % 4
            for _ in range(nights):
                lines += story.new_day(st)
            st["slot"] = rest
            st["energy"] = max(st["energy"] - 10, 65)
            lines.insert(1, "Kamu tidur di perjalanan. Lumayan, energi tidak habis.")
        else:
            st["slot"] = total
            st["energy"] = max(0, st["energy"] - 8 * self.dur)
        st["city"] = self.b
        st["last_veh"] = self.veh          # cara tiba (adegan kedatangan menyesuaikan: kapal/kereta/bus)
        st["pos"] = None
        stn = None
        want = {"Kapal": "kapal", "Kereta": "stasiun", "Bus": "terminal"}.get(self.veh, "terminal")
        for bd in world.CITIES[self.b]["buildings"]:
            if bd["type"] == want:
                stn = bd
        if stn is None:
            for bd in world.CITIES[self.b]["buildings"]:
                if bd["type"] in ("terminal", "stasiun", "kapal"):
                    stn = bd
        st["x"] = stn["x"] + stn["w"] // 2 if stn else 100
        if story.kalah_waktu(st):
            g.change(EndingScene(g, False, "Pulang Kampung", story.N(
                st, "Dua puluh satu hari berlalu tanpa kerja tetap. {N} pulang ke Desa Rejoso. Coba lagi!"), "pulang"))
            return
        save_game(st)
        from city import CityScene
        g.change(ResultScene(g, f"TIBA DI {world.CITIES[self.b]['name'].upper()}", lines,
                             lambda: g.change(CityScene(g, arrived=True))))

    def draw(self, low):
        if self.veh == "Bus":
            bg_bus(low, self.t)
            return
        if self.veh == "Kapal":
            import latar
            latar.pelayaran(low, self.t)
            return
        # kereta: naik di peron -> perjalanan -> turun di stasiun tujuan
        if self.t < self.BOARD:
            self.draw_platform(low, self.a, self.t, boarding=True)
            return
        if self.t >= self.BOARD + self.RIDE:
            self.draw_platform(low, self.b, self.t - self.BOARD - self.RIDE, boarding=False)
            return
        bl.gradient(low, (40, 60, 120), (220, 150, 120), 0, H)
        for i in range(8):
            x = (i * 60 - self.t * 3) % (W + 60) - 30
            pygame.draw.rect(low, (40, 70, 50), (x, 100, 8, 30))
            pygame.draw.circle(low, (50, 90, 60), (x + 4, 96), 14)
        pygame.draw.rect(low, (90, 80, 70), (0, 140, W, 40))
        for x in range(-(self.t * 6 % 12), W, 12):
            pygame.draw.rect(low, (60, 50, 40), (x, 150, 4, 8))
        pygame.draw.rect(low, (150, 150, 150), (0, 148, W, 2))
        for k in range(3):
            cx = 30 + k * 96
            pygame.draw.rect(low, (230, 230, 235), (cx, 112, 90, 34))
            pygame.draw.rect(low, (220, 80, 50), (cx, 132, 90, 4))
            for j in range(5):
                pygame.draw.rect(low, (150, 200, 230), (cx + 6 + j * 17, 118, 12, 10))
            pygame.draw.rect(low, (30, 30, 34), (cx, 112, 90, 34), 1)

    def draw_platform(self, low, city, t, boarding):
        """Peron stasiun: kereta datang melambat, pintu terbuka, pemain naik/turun, kereta berangkat."""
        import sprites as sp
        import data
        bl.gradient(low, (150, 190, 230), (230, 236, 244), 0, 90)
        pygame.draw.rect(low, (120, 110, 104), (0, 26, W, 6))                         # atap peron
        for x in range(10, W, 60):
            pygame.draw.rect(low, (90, 84, 80), (x, 32, 4, 96))
        pygame.draw.polygon(low, (170, 60, 50), [(0, 18), (W, 18), (W, 28), (0, 28)])
        pygame.draw.rect(low, (30, 70, 140), (W // 2 - 60, 40, 120, 16), border_radius=3)   # papan nama stasiun
        pygame.draw.rect(low, (176, 172, 166), (0, 128, W, 14))                        # lantai peron
        pygame.draw.rect(low, (250, 210, 60), (0, 140, W, 2))                          # garis kuning
        pygame.draw.rect(low, (80, 72, 64), (0, 142, W, 38))
        for x in range(0, W, 10):
            pygame.draw.rect(low, (110, 90, 70), (x, 160, 6, 4))
        pygame.draw.rect(low, (170, 170, 176), (0, 158, W, 2))
        pygame.draw.rect(low, (170, 170, 176), (0, 168, W, 2))
        # posisi kereta: datang melambat (boarding) / sudah berhenti lalu pergi
        door_x = 150
        if boarding:
            if t < 110:
                k = 1 - t / 110
                tx = door_x + (k ** 2) * 420           # datang dari kanan, melambat
            elif t < 230:
                tx = door_x
            else:
                k = (t - 230) / 100
                tx = door_x - (k ** 2) * 520          # berangkat ke kiri, makin cepat
        else:
            if t < 90:
                k = 1 - t / 90
                tx = door_x + (k ** 2) * 420
            else:
                tx = door_x
        open_ = (110 < t < 210) if boarding else (t > 95)
        # gerbong-gerbong
        for car in range(-2, 3):
            cx = int(tx + car * 96 - 44)
            pygame.draw.rect(low, (30, 30, 34), (cx - 1, 93, 94, 50), border_radius=4)
            pygame.draw.rect(low, (236, 238, 242), (cx, 94, 92, 48), border_radius=4)
            pygame.draw.rect(low, (220, 60, 50), (cx, 126, 92, 5))
            pygame.draw.rect(low, (40, 90, 170), (cx, 131, 92, 3))
            for j in range(4):
                if j == 2:
                    continue
                pygame.draw.rect(low, (130, 180, 220), (cx + 6 + j * 22, 102, 16, 14), border_radius=2)
            dx_ = cx + 50
            gap = 7 if (open_ and car == 0) else 0
            pygame.draw.rect(low, (70, 76, 90) if gap else (200, 204, 212), (dx_ - gap, 100, 16 + gap * 2, 38))
            if gap:
                pygame.draw.rect(low, (236, 238, 242), (dx_ - gap - 2, 100, 3, 38))
                pygame.draw.rect(low, (236, 238, 242), (dx_ + 16 + gap - 1, 100, 3, 38))
        # pemain berjalan masuk / keluar pintu
        door = tx - 44 + 58
        if boarding:
            if t < 130:
                px, walk, show = 40, False, True
            elif t < 190:
                px, walk, show = 40 + (door - 40) * (t - 130) / 60, True, True
            else:
                px, walk, show = door, False, False
        else:
            if t < 110:
                px, walk, show = door, False, False
            else:
                px, walk, show = door - min(1.0, (t - 110) / 50) * 70, t < 160, True
        if show:
            sp.draw_person(low, data.PLAYER_LOOK, int(px), 140, "walk" if walk else "idle",
                           (t // 7) % 4 if walk else (t // 30) % 2, 1 if boarding else -1)
        self._city_sign = world.CITIES[city]["name"]

    def draw_ui(self, scr):
        if self.veh == "Kereta" and (self.t < self.BOARD or self.t >= self.BOARD + self.RIDE):
            board = self.t < self.BOARD
            name = getattr(self, "_city_sign", "")
            text(scr, f"STASIUN {name.upper()}", SW // 2, 40 * S + 6, 34, WHITE, "center")
            msg = f"Naik kereta ke {world.CITIES[self.b]['name']}..." if board else f"Tiba di {world.CITIES[self.b]['name']}!"
            text(scr, msg, SW // 2, 330, 40, YELLOW, "center")
            if self.t > 30:
                text(scr, "Enter: lewati", SW // 2, SH - 50, 26, CREAM, "center")
            return
        dots = "." * (1 + (self.t // 20) % 3)
        text(scr, f"Menuju {world.CITIES[self.b]['name']}{dots}", SW // 2, 60, 56, YELLOW, "center")
        text(scr, f"Naik {self.veh.lower()}, perjalanan {self.dur} waktu", SW // 2, 130, 32, WHITE, "center")
        if self.t > 40:
            text(scr, "Enter: lewati", SW // 2, SH - 50, 26, CREAM, "center")
