"""Mode Gelut LAN: 2 PC di jaringan yang sama.

Host menjalankan pertandingan sepenuhnya. Teman (client) hanya mengirim tombol
dan menggambar keadaan yang dikirim host, jadi kedua layar selalu sama.
"""
import random
import socket
import pygame

from engine import (W, H, S, SW, SH, WHITE, BLACK, YELLOW, GREY, CREAM, RED, GREEN, ORANGE, BLUE,
                    CONFIRM, BACK, UP, DOWN, text, panel)
from scenes import Scene, Menu, ResultScene, TitleScene
from fight import (CharSelectScene, FightScene, ARENAS, EMPTY, P1_SOLO, read_controls, arena_gang)
import net
import data

HELD = ("left", "right", "down")
PRESS = ("up", "punch", "kick", "special")


# ---------------------------------------------------------------- utilitas
def end_net(g, say_bye=True):
    c = getattr(g, "net", None)
    if c is not None:
        if say_bye and not c.closed:
            c.send({"t": "bye"})
            c.flush()
        c.close()
    g.net = None
    g.net_role = None


def lost(g, why):
    end_net(g, say_bye=False)
    g.change(ResultScene(g, "KONEKSI TERPUTUS", [why],
                         lambda: g.change(TitleScene(g)), good=False))


def pack_input(ctl):
    return {"t": "in", "h": [int(ctl[k]) for k in HELD], "p": [int(ctl[k]) for k in PRESS]}


def dim_bg(low, t):
    arena_gang(low, t)
    d = pygame.Surface((W, H), pygame.SRCALPHA)
    d.fill((0, 0, 20, 160))
    low.blit(d, (0, 0))


def host_name():
    try:
        return socket.gethostname()[:20] or "Room"
    except OSError:
        return "Room"


# ---------------------------------------------------------------- menu LAN
class LanMenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.make()

    def make(self):
        info = ["Kedua PC harus terhubung ke WiFi / jaringan yang sama.",
                "Satu PC jadi Host, PC lainnya Gabung. Kontrol: A/D/W/S atau Panah, F/J pukul, "
                "G/K tendang, H/L jurus."]
        self.menu = Menu("GELUT LAN (2 PC)", [("Jadi Host (buat room)", "host"),
                                              ("Gabung room teman", "join"),
                                              ("Kembali", "back")], self.pick,
                         lambda: self.pick("back"), info, width=900)

    def pick(self, v):
        g = self.game
        if v == "host":
            g.change(HostScene(g))
        elif v == "join":
            g.change(JoinScene(g))
        else:
            g.change(TitleScene(g))

    def update(self):
        super().update()
        m = self.menu
        m.update(self.inp, self.sfx)
        if m.done and self.menu is m:
            self.make()

    def draw(self, low):
        dim_bg(low, self.t)

    def draw_ui(self, scr):
        self.menu.draw(scr)


# ---------------------------------------------------------------- host
class HostScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.host = net.Host(host_name())
        self.ips = net.local_ips()
        self.msg = None

    def update(self):
        super().update()
        g = self.game
        if self.inp.p(BACK):
            self.host.close()
            g.change(LanMenuScene(g))
            return
        if self.host.error:
            return
        conn = self.host.poll()
        if not conn:
            return
        for m in conn.recv():
            if m.get("t") == "hello":
                if m.get("v") != net.VERSION:
                    conn.send({"t": "reject", "why": f"Versi game beda (host {net.VERSION}, "
                                                     f"teman {m.get('v')}). Pakai .exe yang sama."})
                    conn.flush()
                    conn.close()
                    self.msg = "Teman pakai versi game yang beda. Kirim .exe yang sama ke dia."
                    self.host = net.Host(host_name())
                    return
                conn.send({"t": "welcome", "n": self.host.name})
                conn.flush()
                g.net = conn
                g.net_role = "host"
                self.sfx.play("select")
                g.change(NetSelectScene(g, "host"))
                return
        if conn.closed:
            self.host = net.Host(host_name())

    def draw(self, low):
        dim_bg(low, self.t)

    def draw_ui(self, scr):
        panel(scr, (140, 110, SW - 280, 460))
        text(scr, "ROOM KAMU SUDAH DIBUKA", SW // 2, 140, 48, YELLOW, "center")
        if self.host.error:
            text(scr, self.host.error, SW // 2, 240, 32, RED, "center")
            text(scr, "Mungkin game lain sedang jadi host di PC ini.", SW // 2, 290, 30, WHITE, "center")
        else:
            dots = "." * (1 + (self.t // 20) % 3)
            text(scr, "Menunggu teman bergabung" + dots, SW // 2, 210, 36, WHITE, "center")
            text(scr, f"Nama room: {self.host.name}", SW // 2, 270, 32, CREAM, "center")
            text(scr, "Kalau room tidak muncul di PC teman, minta dia ketik IP ini:", SW // 2, 330,
                 28, WHITE, "center")
            y = 372
            for ip in self.ips[:3]:
                text(scr, ip, SW // 2, y, 44, GREEN, "center")
                y += 48
            text(scr, "Kalau Windows minta izin firewall, centang 'Private network' lalu Allow.",
                 SW // 2, 520, 24, GREY, "center")
        if self.msg:
            text(scr, self.msg, SW // 2, 600, 28, ORANGE, "center")
        text(scr, "Esc: batal", SW // 2, SH - 50, 28, CREAM, "center")


# ---------------------------------------------------------------- gabung
class JoinScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.finder = net.Finder()
        self.mode = "list"        # list | type | connect
        self.i = 0
        self.ip = ""
        self.conn_try = None
        self.err = None
        self.wait = 0
        self.items = []
        self.refresh()

    def refresh(self):
        rooms = self.finder.poll()
        self.items = [(f"{n}  ({ip})", ip) for ip, (n, age) in sorted(rooms.items())]
        self.items += [("Ketik IP host manual", "manual"), ("Kembali", "back")]
        self.i = min(self.i, len(self.items) - 1)

    def leave(self):
        self.finder.close()
        if self.conn_try:
            self.conn_try.close()

    def start_connect(self, ip):
        self.err = None
        self.conn_try = net.Connector(ip.strip())
        self.mode = "connect"
        self.wait = 0

    def update(self):
        super().update()
        g = self.game
        inp = self.inp
        if self.mode == "list":
            if self.t % 20 == 0:
                self.refresh()
            else:
                self.finder.poll()
            if inp.p(UP):
                self.i = (self.i - 1) % len(self.items)
                self.sfx.play("blip")
            elif inp.p(DOWN):
                self.i = (self.i + 1) % len(self.items)
                self.sfx.play("blip")
            elif inp.p(BACK):
                self.leave()
                g.change(LanMenuScene(g))
            elif inp.p(CONFIRM):
                v = self.items[self.i][1]
                self.sfx.play("select")
                if v == "back":
                    self.leave()
                    g.change(LanMenuScene(g))
                elif v == "manual":
                    self.mode = "type"
                    self.err = None
                else:
                    self.start_connect(v)
        elif self.mode == "type":
            for ch in inp.chars:
                if (ch.isdigit() or ch == ".") and len(self.ip) < 15:
                    self.ip += ch
            if inp.p(pygame.K_BACKSPACE):
                self.ip = self.ip[:-1]
            if inp.p(BACK):
                self.mode = "list"
            elif inp.p(pygame.K_RETURN, pygame.K_KP_ENTER) and self.ip.count(".") == 3:
                self.start_connect(self.ip)
        elif self.mode == "connect":
            if inp.p(BACK):
                self.conn_try.close()
                self.conn_try = None
                self.mode = "list"
                return
            ct = self.conn_try
            conn = ct.poll()
            if ct.error:
                self.err = ct.error
                self.conn_try = None
                self.mode = "list"
                return
            if conn:
                if self.wait == 0:
                    conn.send({"t": "hello", "v": net.VERSION})
                conn.flush()
                self.wait += 1
                for m in conn.recv():
                    if m.get("t") == "welcome":
                        self.finder.close()
                        g.net = conn
                        g.net_role = "client"
                        self.sfx.play("select")
                        g.change(NetSelectScene(g, "client"))
                        return
                    if m.get("t") == "reject":
                        self.err = m.get("why", "Ditolak host.")
                        conn.close()
                if conn.closed or self.wait > 60 * 5:
                    self.err = self.err or "Host tidak membalas."
                    conn.close()
                    self.conn_try = None
                    self.mode = "list"

    def draw(self, low):
        dim_bg(low, self.t)

    def draw_ui(self, scr):
        panel(scr, (140, 90, SW - 280, 520))
        text(scr, "GABUNG ROOM", SW // 2, 115, 48, YELLOW, "center")
        if self.mode == "list":
            found = len(self.items) - 2
            text(scr, f"Room ditemukan: {found}" if found else "Mencari room di jaringan...",
                 SW // 2, 175, 30, CREAM, "center")
            y = 230
            for k, (label, v) in enumerate(self.items):
                sel = k == self.i
                if sel:
                    pygame.draw.rect(scr, (60, 60, 100), (170, y - 4, SW - 340, 40))
                text(scr, ("> " if sel else "  ") + label, 190, y, 32, YELLOW if sel else WHITE)
                y += 46
        elif self.mode == "type":
            text(scr, "Ketik IP yang tampil di layar host, lalu Enter:", SW // 2, 220, 32, WHITE, "center")
            pygame.draw.rect(scr, (10, 10, 20), (SW // 2 - 220, 290, 440, 70))
            pygame.draw.rect(scr, CREAM, (SW // 2 - 220, 290, 440, 70), 3)
            cur = "_" if (self.t // 20) % 2 else " "
            text(scr, self.ip + cur, SW // 2, 305, 48, GREEN, "center")
            text(scr, "Contoh: 192.168.1.5     Backspace: hapus     Esc: kembali", SW // 2, 400,
                 26, GREY, "center")
        else:
            dots = "." * (1 + (self.t // 20) % 3)
            text(scr, "Menyambung ke host" + dots, SW // 2, 300, 40, WHITE, "center")
            text(scr, "Esc: batal", SW // 2, 380, 28, GREY, "center")
        if self.err:
            text(scr, self.err, SW // 2, 560, 28, RED, "center")


# ---------------------------------------------------------------- pilih jagoan
class NetSelectScene(CharSelectScene):
    def __init__(self, game, role, picks=(0, 1)):
        super().__init__(game, picks)
        self.role = role
        self.me = 0 if role == "host" else 1
        self.sent_start = False
        if role == "host":
            self.broadcast()

    def broadcast(self):
        self.game.net.send({"t": "sel_all", "s": self.sel, "r": self.ready})

    def update(self):
        Scene.update(self)
        g = self.game
        c = g.net
        if c is None or c.closed:
            lost(g, "Koneksi ke teman putus.")
            return
        for m in c.recv():
            t = m.get("t")
            if t == "bye":
                lost(g, "Teman keluar dari room.")
                return
            if self.role == "host" and t == "sel":
                self.sel[1] = int(m.get("i", 0)) % len(data.FIGHTERS)
                self.ready[1] = bool(m.get("r"))
                self.broadcast()
            elif self.role == "client" and t == "sel_all":
                self.sel[0] = int(m["s"][0]) % len(data.FIGHTERS)
                self.ready[0] = bool(m["r"][0])
            elif self.role == "client" and t == "start":
                f1 = data.fighter(m["f"][0])
                f2 = data.fighter(m["f"][1])
                g.change(NetClientFight(g, f1, f2, m.get("a", "gang"), tuple(self.sel)))
                return
        if c.closed:
            lost(g, "Koneksi ke teman putus.")
            return

        inp = self.inp
        if inp.p(BACK):
            end_net(g)
            g.change(TitleScene(g))
            return
        me = self.me
        n = len(data.FIGHTERS)
        changed = False
        if not self.ready[me]:
            if inp.p(pygame.K_a, pygame.K_LEFT):
                self.sel[me] = (self.sel[me] - 1) % n
                changed = True
                self.sfx.play("blip")
            if inp.p(pygame.K_d, pygame.K_RIGHT):
                self.sel[me] = (self.sel[me] + 1) % n
                changed = True
                self.sfx.play("blip")
            if inp.p(pygame.K_f, pygame.K_j, pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                self.ready[me] = True
                changed = True
                self.sfx.play("select")
        elif inp.p(pygame.K_g, pygame.K_k, pygame.K_BACKSPACE):
            self.ready[me] = False
            changed = True
            self.sfx.play("blip")
        if changed:
            if self.role == "host":
                self.broadcast()
            else:
                c.send({"t": "sel", "i": self.sel[me], "r": self.ready[me]})

        if self.role == "host" and all(self.ready) and not self.sent_start:
            self.sent_start = True
            arena = random.choice(list(ARENAS))
            f1 = data.FIGHTERS[self.sel[0]]
            f2 = data.FIGHTERS[self.sel[1]]
            c.send({"t": "start", "f": [f1["id"], f2["id"]], "a": arena})
            c.flush()
            g.change(NetHostFight(g, f1, f2, arena, tuple(self.sel)))
            return
        c.flush()

    def draw_ui(self, scr):
        super().draw_ui(scr)
        pygame.draw.rect(scr, (12, 12, 28), (0, 676, SW, 44))
        x = 80 * S if self.me == 0 else 240 * S
        text(scr, "KAMU", x, 380, 30, YELLOW, "center")
        text(scr, "A/D atau Panah: pilih    F/J/Enter: siap    G/K: batal    Esc: keluar LAN",
             SW // 2, 686, 26, GREY, "center")
        if self.ready[self.me] and not all(self.ready):
            text(scr, "Menunggu teman siap...", SW // 2, 590, 30, CREAM, "center")


# ---------------------------------------------------------------- gelut (host)
class RecSfx:
    def __init__(self, real):
        self.real = real
        self.ev = []

    def play(self, name):
        self.real.play(name)
        self.ev.append(name)


class NetHostFight(FightScene):
    def __init__(self, game, f1, f2, arena, picks):
        super().__init__(game, f1, f2, cpu=False, arena=arena, picks=picks)
        self.rec = RecSfx(game.sfx)
        self.sp_ev = []
        self.remote = dict(EMPTY)
        self.remote_p = set()

    @property
    def sfx(self):
        return self.rec

    def remote_ctl(self):
        c2 = dict(self.remote)
        for k in PRESS:
            c2[k] = k in self.remote_p
        self.remote_p.clear()
        return c2

    def controls(self):
        if self.phase != "fight":
            return dict(EMPTY), dict(EMPTY)
        return read_controls(self.inp, P1_SOLO), self.remote_ctl()

    def feed_during_hitstop(self):
        self.f[0].feed(read_controls(self.inp, P1_SOLO))
        self.f[1].feed(self.remote_ctl())

    def spark(self, x, y, c, n):
        super().spark(x, y, c, n)
        self.sp_ev.append([round(x, 1), round(y, 1), list(c), n])

    def update(self):
        g = self.game
        c = g.net
        if c is None or c.closed:
            lost(g, "Koneksi ke teman putus.")
            return
        for m in c.recv():
            t = m.get("t")
            if t == "in":
                h = m.get("h", [0, 0, 0])
                p = m.get("p", [0, 0, 0, 0])
                for k, v in zip(HELD, h):
                    self.remote[k] = bool(v)
                for k, v in zip(PRESS, p):
                    if v:
                        self.remote_p.add(k)
            elif t == "bye":
                lost(g, "Teman keluar dari pertandingan.")
                return
        if c.closed:
            lost(g, "Koneksi ke teman putus.")
            return
        super().update()
        if g.net is None:
            return
        f = [[round(x.x, 2), round(x.y, 2), x.facing, x.state, x.timer, x.hp, x.meter, x.wins,
              x.anim, x.flash] for x in self.f]
        c.send({"t": "s", "f": f, "ph": self.phase, "pt": self.pt, "tm": self.time, "rd": self.round,
                "rw": self.round_winner, "mw": self.match_winner, "cs": self.combo_show,
                "sk": self.shake, "ev": self.rec.ev, "sp": self.sp_ev})
        self.rec.ev = []
        self.sp_ev = []
        c.flush()

    def pause_menu(self):
        def pick(v):
            if v == "quit":
                end_net(self.game)
                self.game.change(TitleScene(self.game))
        self.menu = Menu("JEDA (game teman ikut berhenti)",
                         [("Lanjut gelut", "back"), ("Keluar dari LAN", "quit")], pick, lambda: None,
                         width=900)

    def match_menu(self):
        if self.menu is not None:
            return
        g = self.game

        def pick(v):
            c = g.net
            if c is None:
                return
            if v == "again":
                arena = random.choice(list(ARENAS))
                c.send({"t": "again", "a": arena})
                c.flush()
                g.change(NetHostFight(g, self.defs[0], self.defs[1], arena, self.picks))
            elif v == "select":
                c.send({"t": "select"})
                c.flush()
                g.change(NetSelectScene(g, "host", self.picks))
            else:
                end_net(g)
                g.change(TitleScene(g))
        self.menu = Menu(f"{self.f[self.match_winner].d['name']} MENANG!",
                         [("Tanding ulang", "again"), ("Ganti jagoan", "select"),
                          ("Keluar dari LAN", "menu")], pick)

    def draw_ui(self, scr):
        super().draw_ui(scr)
        text(scr, "(kamu)", 40, 130, 26, YELLOW)


# ---------------------------------------------------------------- gelut (client)
class NetClientFight(FightScene):
    def __init__(self, game, f1, f2, arena, picks):
        super().__init__(game, f1, f2, cpu=False, arena=arena, picks=picks)
        self.got = False

    def apply(self, m):
        for fx, v in zip(self.f, m["f"]):
            (fx.x, fx.y, fx.facing, fx.state, fx.timer, fx.hp, fx.meter, fx.wins,
             fx.anim, fx.flash) = v
        self.phase = m["ph"]
        self.pt = m["pt"]
        self.time = m["tm"]
        self.round = m["rd"]
        self.round_winner = m["rw"]
        self.match_winner = m["mw"]
        self.combo_show = m["cs"]
        self.shake = m["sk"]
        for name in m.get("ev", []):
            self.game.sfx.play(name)
        for x, y, c, n in m.get("sp", []):
            FightScene.spark(self, x, y, tuple(c), n)
        self.got = True

    def update(self):
        self.t += 1
        for s in self.sparks:
            s[0] += s[2]
            s[1] += s[3]
            s[3] += 0.15
            s[4] -= 1
        self.sparks = [s for s in self.sparks if s[4] > 0]
        g = self.game
        c = g.net
        if c is None or c.closed:
            lost(g, "Koneksi ke host putus.")
            return
        for m in c.recv():
            t = m.get("t")
            if t == "s":
                self.apply(m)
            elif t == "again":
                g.change(NetClientFight(g, self.defs[0], self.defs[1], m.get("a", "gang"), self.picks))
                return
            elif t == "select":
                g.change(NetSelectScene(g, "client", self.picks))
                return
            elif t == "bye":
                lost(g, "Host keluar dari pertandingan.")
                return
        if c.closed:
            lost(g, "Koneksi ke host putus.")
            return
        if self.menu:
            m = self.menu
            m.update(self.inp, self.sfx)
            if m.done and self.menu is m:
                self.menu = None
            ctl = dict(EMPTY)
        else:
            if self.inp.p(BACK):
                self.client_menu()
            ctl = read_controls(self.inp, P1_SOLO)
        if g.net is not None:
            c.send(pack_input(ctl))
            c.flush()

    def client_menu(self):
        def pick(v):
            if v == "quit":
                end_net(self.game)
                self.game.change(TitleScene(self.game))
        self.menu = Menu("MENU", [("Lanjut gelut", "back"), ("Keluar dari LAN", "quit")], pick,
                         lambda: None)

    def draw_ui(self, scr):
        super().draw_ui(scr)
        text(scr, "(kamu)", SW - 40, 130, 26, YELLOW, "right")
        if not self.got:
            text(scr, "Menunggu data dari host...", SW // 2, SH // 2, 36, WHITE, "center")
        if self.phase == "match" and self.pt > 60 and not self.menu:
            text(scr, "Menunggu host memilih: tanding ulang / ganti jagoan...", SW // 2, SH // 2 + 40,
                 32, CREAM, "center")
