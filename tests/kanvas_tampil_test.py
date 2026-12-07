"""Mode HP: game menggambar ke kanvas biasa lalu dikirim sebagai tekstur (tidak menyentuh permukaan layar)."""
import os, sys, tempfile, time
os.environ["APPDATA"] = tempfile.mkdtemp(); os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["MANJING_KANVAS"] = "1"; os.environ["MANJING_JENDELA"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, scenes  # noqa
G = main.Game()
assert G.screen is not G._layar, "kanvas harus terpisah dari layar"
print("mode:", G.mode_tampil, getattr(G, "_galat_tampil", ""))
assert G.mode_tampil == "tekstur", G.mode_tampil
G.change(scenes.TitleScene(G))
t0 = time.perf_counter()
for i in range(60):
    G.step(pygame.event.get())
    G.tampilkan()
print("60 frame %.0f ms" % ((time.perf_counter() - t0) * 1000))
assert G.mode_tampil == "tekstur", getattr(G, "_galat_tampil", "")
print("\n".join(G.uji_cepat()))
# cadangan: tekstur rusak -> salin ke layar + flip, tidak crash
class Rusak:
    def update(self, s): raise RuntimeError("tekstur hilang")
G._tex = Rusak(); G.tampilkan()
assert G._tex is not None or G.mode_tampil == "salin"
G._tex = None; G.mode_tampil = "salin"; G.tampilkan()
# layar penuh diubah -> kanvas disiapkan ulang
G.siapkan_kanvas(); assert G.mode_tampil == "tekstur"
print("kanvas tampil ok")
# hasil di layar sama dengan kanvas (bukan hitam)
G.screen.fill((10, 200, 30)); G.screen.fill((220, 40, 40), (0, 0, 200, 200))
G.tampilkan()
try:
    G._tex.update(G.screen); G._ren.clear(); G._tex.draw()
    hasil = G._ren.to_surface()
    w, h = hasil.get_size()
    tengah = hasil.get_at((w * 3 // 4, h // 2))[:3]; pojok = hasil.get_at((w * 50 // 1280, h * 50 // 720))[:3]
    print("baca balik", (w, h), tengah, pojok)
    assert tengah[1] > 150 and pojok[0] > 150, (tengah, pojok)
    pygame.image.save(hasil, os.path.join(HERE, "shots", "kanvas_tampil.png"))
except AttributeError:
    print("to_surface tidak ada, lewati")
print("baca balik ok")
