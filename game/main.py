"""Manjing - titik masuk game."""
import os
import sys
import time

# supaya modul lain ketemu baik saat dijalankan biasa maupun dari .exe
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame

from engine import W, H, SW, SH, FPS, TITLE, Input, Sfx, new_state, load_settings, save_settings

# Semua modul game dimuat SEKARANG, bukan nanti saat dibutuhkan. Versi .exe membaca kode dari file .exe-nya
# sendiri; kalau file itu diganti (update/salin ulang) saat game masih jalan, impor yang tertunda akan gagal
# ("Error -3 while decompressing data"). Dengan dimuat di awal, game yang sedang jalan tidak terpengaruh.
GAME_MODULES = ("aktivitas", "buildings", "city", "data", "fight", "fx", "gamemap", "gender", "hadiah", "hdpeople",
                "hdscene", "hdsprite", "hdworld", "ibu", "interior", "intro", "island", "kenney", "kisah", "lan",
                "minigames", "net", "panggung", "phone", "hud", "menu_warung", "minigames2", "minigames3", "minigames4", "akhir", "latar", "lalin", "portrait", "saga", "scenes", "senja", "sprites", "story", "teman",
                "toon", "travel", "updater", "world", "sentuh", "sinkron", "ayam", "cachegambar", "dakon", "diskotik", "warung_makan", "bangun_rumah", "rumah_tangga", "sampingan", "ending_panjang", "misi_kota", "modif", "rumah_rani", "rumah_ibu", "jabatan", "baju", "kades", "politik")
STD_MODULES = ("json", "random", "math", "re", "array", "wave", "socket", "tempfile", "threading", "subprocess",
               "urllib.request", "urllib.parse", "ctypes", "struct", "select", "ssl", "http.client", "email.message", "hashlib", "zlib")


def preload():
    import importlib
    for m in STD_MODULES + GAME_MODULES:
        try:
            importlib.import_module(m)
        except Exception:
            pass


preload()


class Game:
    def __init__(self):
        if sys.platform == "win32":      # taskbar pakai ikon Manjing, bukan ikon Python
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("zhqnrf.manjing")
            except Exception:
                pass
        pygame.init()
        pygame.display.set_caption(TITLE)
        try:
            base = getattr(sys, "_MEIPASS", None) or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
            pygame.display.set_icon(pygame.image.load(os.path.join(base, "assets", "icon.png")))
        except (pygame.error, FileNotFoundError):
            pass
        from engine import ANDROID
        penuh = ANDROID and not os.environ.get("MANJING_JENDELA")       # uji versi HP di PC: tetap berjendela
        self.screen = pygame.display.set_mode((SW, SH), pygame.SCALED | (pygame.FULLSCREEN if penuh else 0))
        self.is_full = penuh
        self.siapkan_kanvas()
        self.low = pygame.Surface((W, H))
        self.clock = pygame.time.Clock()
        self.input = Input()
        self.sfx = Sfx()
        self.state = new_state()
        self.running = True
        self.scene = None
        self.next_scene = None
        self.fade = 0
        self.fade_surf = pygame.Surface((SW, SH))
        self.fade_surf.fill((0, 0, 0))
        self.frames = 0
        self.net = None
        self.net_role = None
        self.settings = load_settings()
        self.apply_settings()

    def apply_settings(self):
        s = self.settings
        self.sfx.set_volumes(s.get("music", 6), s.get("sfx", 8))
        if self.sfx.ok:
            self.sfx.set_fixed(s.get("lagu", "auto"))
        want = bool(s.get("fullscreen"))
        if want == self.is_full or os.environ.get("SDL_VIDEODRIVER") == "dummy" or os.environ.get("MANJING_JENDELA"):
            return
        flags = pygame.SCALED | (pygame.FULLSCREEN if want else 0)
        try:
            self.screen = pygame.display.set_mode((SW, SH), flags)
            self.is_full = want
            self.siapkan_kanvas()
        except pygame.error:
            try:
                pygame.display.toggle_fullscreen()
                self.is_full = want
            except pygame.error:
                pass

    def siapkan_kanvas(self):
        """HP: permukaan layar asli sangat lambat dibaca (blit transparan ke layar ~270 ms, flip ~300 ms, padahal
        ke permukaan biasa cepat). Game menggambar ke kanvas di memori biasa (self.screen), lalu kanvas dikirim
        ke GPU sebagai tekstur tanpa menyentuh permukaan layar. Gagal apa pun -> salin ke layar + flip biasa."""
        from engine import ANDROID
        self._layar = pygame.display.get_surface()
        self._ren = self._tex = None
        self.mode_tampil = "layar"
        if not (ANDROID or os.environ.get("MANJING_KANVAS")) or self._layar is None:
            return
        try:
            self.screen = pygame.Surface((SW, SH)).convert(self._layar)
        except pygame.error:
            self.screen = pygame.Surface((SW, SH))
        self.mode_tampil = "salin"
        if os.environ.get("SDL_VIDEODRIVER") == "dummy" and not os.environ.get("MANJING_KANVAS"):
            return
        try:
            from pygame._sdl2 import video
            win = video.Window.from_display_module()
            self._ren = video.Renderer.from_window(win)
            self._tex = video.Texture(self._ren, (SW, SH), streaming=True)
            self.mode_tampil = "tekstur"
        except Exception as e:
            self._ren = self._tex = None
            self._galat_tampil = repr(e)[:120]

    def tampilkan(self):
        """Kirim frame ke layar (pengganti pygame.display.flip)."""
        if self._tex is not None:
            try:
                self._tex.update(self.screen)
                self._ren.clear()
                self._tex.draw()
                self._ren.present()
                return
            except Exception as e:
                self._galat_tampil = repr(e)[:120]
                try:
                    self._tex = None
                    from pygame._sdl2 import video
                    self._tex = video.Texture(self._ren, (SW, SH), streaming=True)
                    self._tex.update(self.screen)
                    self._ren.clear()
                    self._tex.draw()
                    self._ren.present()
                    return
                except Exception:
                    self._tex = None
                    self.mode_tampil = "salin"
        if self.screen is not self._layar and self._layar is not None:
            self._layar.blit(self.screen, (0, 0))
        pygame.display.flip()

    def change(self, scene):
        self.next_scene = scene

    def step(self, events, gambar=True):
        """Satu langkah game: input + logika, lalu menggambar (gambar=False: logika saja, untuk frame skip HP)."""
        import gender
        gender.apply(self.state)
        if self.next_scene is not None:
            self.scene = self.next_scene
            self.next_scene = None
            import fx
            fx.clear()
            import hadiah
            hadiah.clear()
            self.fade = 255
        try:
            tr = self.scene.track() if self.scene is not None else None
        except Exception:
            tr = None
        if tr:
            self.sfx.set_track(tr)
        self.input.begin()
        for e in events:
            if e.type == pygame.QUIT:
                self.running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_F11 or (e.key == pygame.K_RETURN and e.mod & pygame.KMOD_ALT):
                    self.settings["fullscreen"] = not self.settings.get("fullscreen")
                    self.apply_settings()
                    save_settings(self.settings)
                    continue
                if e.key == pygame.K_m and not getattr(self.scene, "text_input", False):
                    self.sfx.toggle_music()
                    continue
            self.input.event(e)
        self.input.update_held()
        if self.fade > 120:
            self.input.pressed.clear()
        self.scene.update()
        import fx
        fx.update()
        import hadiah
        hadiah.update()
        if not gambar:
            self.fade = max(0, self.fade - 20)
            self.frames += 1
            return
        pc = time.perf_counter
        tt = [pc()]
        import sprites
        import engine as _eng
        _eng.TEKS_FRAME.clear()
        sprites.begin_frame(self.low)
        self.scene.draw(self.low)
        tt.append(pc())
        ox, oy = getattr(self.scene, "shake_off", (0, 0))
        if self.settings.get("shake", True):
            fx_ox, fx_oy = fx.shake_offset()
            ox, oy = ox + fx_ox, oy + fx_oy
        if ox or oy:
            self.screen.fill((0, 0, 0))
            self.screen.blit(pygame.transform.scale(self.low, (SW, SH)), (ox, oy))
        else:
            pygame.transform.scale(self.low, (SW, SH), self.screen)
        tt.append(pc())
        sprites.flush(self.screen, SW // W, ox, oy)
        tt.append(pc())
        self.scene.draw_ui(self.screen)
        tt.append(pc())
        fx.draw(self.screen)
        import hadiah
        hadiah.draw(self.screen)
        from sentuh import SENTUH
        if SENTUH is not None:
            SENTUH.draw(self.screen)
        tt.append(pc())
        bag = self.__dict__.setdefault("_bag", [0.0] * 5)
        for i in range(5):
            bag[i] += tt[i + 1] - tt[i]
        from engine import draw_now_playing, ANDROID
        sc = self.scene
        if getattr(sc, "phone", None) is None and getattr(sc, "journal", None) is None \
                and getattr(sc, "bigmap", None) is None and not ANDROID \
                and type(sc).__name__ != "DialogScene":         # di HP & adegan cerita label lagu tidak tampil
            draw_now_playing(self.screen, self.sfx)
        if self.fade > 0:
            self.fade_surf.set_alpha(self.fade)
            self.screen.blit(self.fade_surf, (0, 0))
            self.fade = max(0, self.fade - 20)
        if not self.input.focused:                 # jendela tidak fokus: keyboard tidak sampai ke game
            from engine import text, YELLOW
            band = pygame.Surface((SW, 70), pygame.SRCALPHA)
            band.fill((0, 0, 0, 190))
            self.screen.blit(band, (0, SH // 2 - 35))
            text(self.screen, "Klik jendela game untuk melanjutkan (keyboard belum aktif)", SW // 2, SH // 2 - 18, 32,
                 YELLOW, "center")
        self.frames += 1

    def layar_kinerja(self, dt):
        """Angka kecepatan kecil di pojok kiri atas (Pengaturan > Tampilkan kecepatan), diperbarui tiap detik.
        Bisa difoto layar untuk dikirim saat game terasa lambat."""
        if not self.settings.get("fps"):
            return
        k = getattr(self, "_kin", None)
        now = time.perf_counter()
        if k is None:
            k = self._kin = {"mulai": now, "n": 0, "ms": 0.0, "maks": 0.0, "flip": 0.0, "surf": None,
                             "rata": 0.0}
        k["n"] += 1
        k["ms"] += dt * 1000
        k["maks"] = max(k["maks"], dt * 1000)
        k["flip"] += getattr(self, "_flip_ms", 0)
        if now - k["mulai"] >= 1 or k["surf"] is None:
            n = max(1, k["n"])
            import updater
            s = "v%s | %d fps | gambar %.0f ms (maks %.0f) | flip %.0f ms | %s" % (
                updater.APP_VERSION, round(n / max(0.001, now - k["mulai"])), k["ms"] / n, k["maks"], k["flip"] / n,
                type(self.scene).__name__.replace("Scene", ""))
            bag = self.__dict__.get("_bag") or [0.0] * 5
            s2 = "dunia %.0f | skala %.0f | tokoh %.0f | ui %.0f | tombol %.0f ms" % tuple(b * 1000 / n for b in bag)
            self._bag = [0.0] * 5
            baris = [s, s2] + list(getattr(self, "_profil_teks", []))
            from engine import font
            fn = font(24)
            txs = [fn.render(b, True, (255, 255, 255) if i < 2 else (255, 220, 120)) for i, b in enumerate(baris)]
            lh = txs[0].get_height()
            surf = pygame.Surface((max(x.get_width() for x in txs) + 12, lh * len(txs) + 6))   # opak: murah digambar
            surf.fill((0, 0, 0))
            for i, x in enumerate(txs):
                surf.blit(x, (6, 3 + i * lh))
            k.update(mulai=now, n=0, ms=0.0, maks=0.0, flip=0.0, surf=surf, rata=k["ms"] / n)
        self.screen.blit(k["surf"], (4, 4))

    def aman(self, fungsi, *arg):
        """Alat diagnosa tidak boleh menutup game: kalau error, matikan alat itu, tampilkan & catat errornya."""
        try:
            fungsi(*arg)
        except Exception as e:
            import traceback
            pr = getattr(self, "_profil", None)
            if pr is not None:
                try:
                    pr[0].disable()
                except Exception:
                    pass
                self._profil = None
            self.__dict__.setdefault("_profil_selesai", set()).add(type(self.scene).__name__)
            tb = traceback.format_exc()
            baris = [b.strip() for b in tb.strip().splitlines()[-4:]]
            self._profil_teks = ["pengukur error (game tetap jalan):"] + [b[:110] for b in baris]
            if getattr(self, "_kin", None):
                self._kin["surf"] = None
            f_log = os.environ.get("MANJING_LOG")
            sudah = self.__dict__.setdefault("_err_tercatat", set())
            if f_log and fungsi.__name__ not in sudah:
                sudah.add(fungsi.__name__)
                try:
                    with open(f_log, "a") as fh:
                        fh.write("ERROR PENGUKUR %s: %r\n%s\n" % (fungsi.__name__, e, tb))
                except OSError:
                    pass
            if fungsi.__name__ == "layar_kinerja":
                try:
                    from engine import font
                    for i, b in enumerate(self._profil_teks):
                        self.screen.blit(font(24).render(b, True, (255, 220, 120), (0, 0, 0)), (4, 4 + i * 20))
                except Exception:
                    pass

    def uji_cepat(self):
        """Uji kecepatan mini perangkat (pembanding PC dalam kurung) + format piksel layar & permukaan."""
        pc = time.perf_counter
        out = []
        try:
            t0 = pc()
            x = 0
            for i in range(200000):
                x += i * i % 7
            t_py = (pc() - t0) * 1000
            a = pygame.Surface((64, 64), pygame.SRCALPHA)
            a.fill((200, 100, 50, 128))
            t0 = pc()
            for i in range(300):
                self.screen.blit(a, (i % 600, i % 300))
            t_ba = (pc() - t0) * 1000
            b = a.convert_alpha()
            t0 = pc()
            for i in range(300):
                self.screen.blit(b, (i % 600, i % 300))
            t_bc = (pc() - t0) * 1000
            o = pygame.Surface((64, 64))
            t0 = pc()
            for i in range(300):
                self.screen.blit(o, (i % 600, i % 300))
            t_bo = (pc() - t0) * 1000
            t0 = pc()
            for i in range(5):
                pygame.transform.scale(self.low, (SW, SH), self.screen)
            t_sc = (pc() - t0) * 1000 / 5
            t_ly = -1
            ly = getattr(self, "_layar", None)
            if ly is not None and ly is not self.screen:
                t0 = pc()
                for i in range(300):
                    ly.blit(a, (i % 600, i % 300))
                t_ly = (pc() - t0) * 1000
            out.append("uji: python %.0f (PC 10) | blit alfa %.1f (PC 0.6) | alfa-konv %.1f | opak %.1f | skala %.1f (PC 0.3) | alfa ke layar asli %.1f ms"
                       % (t_py, t_ba, t_bc, t_bo, t_sc, t_ly))
            out.append("tampil: %s %s" % (getattr(self, "mode_tampil", "?"), getattr(self, "_galat_tampil", "")))
            out += self.uji_varian()
            f = lambda s: "%d/%s" % (s.get_bitsize(), ",".join("%x" % m for m in s.get_masks()))
            out.append("format: layar %s | low %s | alfa %s | konv %s | driver %s" % (
                f(self.screen), f(self.low), f(a), f(b), pygame.display.get_driver()))
        except Exception as e:
            out.append("uji gagal: %r" % (e,))
        return out

    def uji_varian(self):
        """Bandingkan cara menggambar (ms untuk 300 blit 64x64, kecuali disebut lain) + pustaka SDL yang dimuat."""
        pc = time.perf_counter
        hasil = []

        def ukur(nama, fn, n=300):
            try:
                t0 = pc()
                for i in range(n):
                    fn(i)
                hasil.append("%s %.1f" % (nama, (pc() - t0) * 1000))
            except Exception as e:
                hasil.append("%s gagal(%s)" % (nama, type(e).__name__))

        a = pygame.Surface((64, 64), pygame.SRCALPHA); a.fill((200, 100, 50, 128))
        a16 = pygame.Surface((16, 16), pygame.SRCALPHA); a16.fill((200, 100, 50, 128))
        a256 = pygame.Surface((256, 256), pygame.SRCALPHA); a256.fill((200, 100, 50, 128))
        biasa = pygame.Surface((640, 360))
        dalfa = pygame.Surface((640, 360), pygame.SRCALPHA)
        ck = pygame.Surface((64, 64)); ck.fill((200, 100, 50)); ck.set_colorkey((0, 0, 0))
        sa = pygame.Surface((64, 64)); sa.fill((200, 100, 50)); sa.set_alpha(128)
        ukur("ke-baru", lambda i: biasa.blit(a, (i % 500, i % 300)))
        ukur("16px", lambda i: biasa.blit(a16, (i % 500, i % 300)))
        ukur("256px/19", lambda i: biasa.blit(a256, (i % 300, i % 100)), 19)
        ukur("premul", lambda i: biasa.blit(a, (i % 500, i % 300), special_flags=pygame.BLEND_PREMULTIPLIED))
        ukur("ke-alfa", lambda i: dalfa.blit(a, (i % 500, i % 300)))
        ukur("colorkey", lambda i: biasa.blit(ck, (i % 500, i % 300)))
        ukur("alfa-permukaan", lambda i: biasa.blit(sa, (i % 500, i % 300)))
        ukur("tambah", lambda i: biasa.blit(a, (i % 500, i % 300), special_flags=pygame.BLEND_RGB_ADD))
        baris = ["varian (ms/300): " + " | ".join(hasil[:4]), "   " + " | ".join(hasil[4:])]
        try:
            lib = "?"
            with open("/proc/self/maps") as fh:
                for ln in fh:
                    if "libSDL2.so" in ln:
                        lib = ln.split()[-1]
                        break
            uk = os.path.getsize(lib) if os.path.exists(lib) else -1
            import platform
            baris.append("SDL %s | pygame %s | lib %s %d byte | %s %d-bit" % (
                ".".join(map(str, pygame.get_sdl_version())), pygame.version.ver, os.path.basename(lib), uk,
                platform.machine(), 64 if sys.maxsize > 2 ** 32 else 32))
        except Exception as e:
            baris.append("lib SDL: %r" % (e,))
        return baris

    def profil_otomatis(self, mulai):
        """Frame lambat (rata-rata > 60 ms): ukur 40 frame dengan cProfile sekali per layar, lalu tampilkan
        6 fungsi terberat di bawah angka FPS (untuk difoto) dan tulis ke log."""
        if not self.settings.get("fps"):
            return
        nama = type(self.scene).__name__
        pr = getattr(self, "_profil", None)
        if mulai:
            k = getattr(self, "_kin", None)
            sudah = self.__dict__.setdefault("_profil_selesai", set())
            if pr is None and k and k["rata"] > 60 and nama not in sudah:
                import cProfile
                self._profil = pr = [cProfile.Profile(), 0, nama]
                sudah.add(nama)
                self._profil_teks = ["mengukur " + nama + " ..."]
            if pr is not None:
                pr[0].enable()
            return
        if pr is None:
            return
        pr[0].disable()
        pr[1] += 1
        if pr[1] < 40:
            return
        self._profil = None
        import pstats
        st = pstats.Stats(pr[0])
        def nama_fn(fil, ln, fn):
            if fil == "~":
                return fn.replace("<method '", "").replace("<built-in method ", "").split("'")[0].rstrip(">")
            return "%s:%d %s" % (os.path.basename(fil), ln, fn)
        item = list(st.stats.items())
        teks = ["terberat di %s (ms per frame, 40 frame):" % pr[2]]
        for (fil, ln, fn), (cc, nc, tot, cum, _) in sorted(item, key=lambda kv: -kv[1][2])[:5]:
            teks.append("%6.1f  %s  x%d" % (tot * 1000 / 40, nama_fn(fil, ln, fn), nc // 40))
        teks.append("total per fungsi game:")
        game = [kv for kv in item if kv[0][0] != "~" and os.path.basename(kv[0][0]) != "main.py"]
        for (fil, ln, fn), (cc, nc, tot, cum, _) in sorted(game, key=lambda kv: -kv[1][3])[:6]:
            teks.append("%6.1f  %s  x%d" % (cum * 1000 / 40, nama_fn(fil, ln, fn), nc // 40))
        teks += self.uji_cepat()
        self._profil_teks = teks
        f_log = os.environ.get("MANJING_LOG")
        if f_log:
            try:
                with open(f_log, "a") as fh:
                    fh.write("PROFIL " + "\n  ".join(teks) + "\n")
            except OSError:
                pass

    def run(self):
        from intro import SplashScene
        self.change(SplashScene(self))
        self.sfx.start_music()
        from sentuh import SENTUH
        from engine import ANDROID
        # HP: logika tetap 60x/detik (kecepatan game sama), layar digambar 30x/detik -> beban gambar separuh
        lewati = ANDROID or bool(os.environ.get("MANJING_HEMAT"))
        # pengukur kinerja (HP): tiap 5 detik catat FPS & waktu per bagian ke log diagnosa (folder Download)
        f_log = os.environ.get("MANJING_LOG")
        ukur = {"n": 0, "g": 0, "logika": 0.0, "gambar": 0.0, "flip": 0.0, "mulai": time.perf_counter()}
        while self.running:
            ev = pygame.event.get()
            if SENTUH is not None:
                ev = SENTUH.proses(ev, self.next_scene or self.scene)
            gambar = not lewati or self.frames % 2 == 1 or self.next_scene is not None
            if gambar:
                self.aman(self.profil_otomatis, True)
            t0 = time.perf_counter()
            self.step(ev, gambar)
            t1 = time.perf_counter()
            if gambar:
                self.aman(self.profil_otomatis, False)
                self.aman(self.layar_kinerja, t1 - t0)
                self.tampilkan()
            t2 = time.perf_counter()
            self._flip_ms = (t2 - t1) * 1000 if gambar else getattr(self, "_flip_ms", 0)
            if f_log:
                ukur["n"] += 1
                if gambar:
                    ukur["g"] += 1
                    ukur["gambar"] += t1 - t0
                    ukur["flip"] += t2 - t1
                else:
                    ukur["logika"] += t1 - t0
                lama = t2 - ukur["mulai"]
                if lama >= 5:
                    n, g = ukur["n"], max(1, ukur["g"])
                    try:
                        with open(f_log, "a") as fh:
                            fh.write("%s KINERJA %s: %.0f fps logika, %.0f fps layar | logika %.1f ms | "
                                     "logika+gambar %.1f ms | flip %.1f ms\n" % (
                                         time.strftime("%H:%M:%S"), type(self.scene).__name__, n / lama, g / lama,
                                         ukur["logika"] / max(1, n - ukur["g"]) * 1000,
                                         ukur["gambar"] / g * 1000, ukur["flip"] / g * 1000))
                    except OSError:
                        f_log = None
                    ukur.update(n=0, g=0, logika=0.0, gambar=0.0, flip=0.0, mulai=t2)
            self.clock.tick(FPS)
        if self.net is not None:
            try:
                self.net.send({"t": "bye"})
                self.net.flush()
                self.net.close()
            except Exception:
                pass
        pygame.quit()


def main():
    Game().run()


if __name__ == "__main__":
    main()
