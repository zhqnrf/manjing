"""Layar hasil berlatar tempat, pelayaran kapal, pos ronda siang, ruang kursus, pasien terbaring."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, interior, travel  # noqa
G = main.Game()
out = os.path.join(HERE, "shots")
nop = lambda: None


def shot(scene, n=60):
    G.change(scene)
    for _ in range(n):
        G.step([])
    return G.screen.copy()


imgs = []
G.state = engine.new_state("Yudi", 1, 1); G.state.update(city="bandung", slot=0, day=3)
imgs.append(shot(scenes.ResultScene(G, "HARI KE-3", ["Bayar penginapan Rp 28.000.", "Makan malam nasi telur Rp 15.000.",
                                                     "Pesan HP dari Ibu: \"Nak, sudah makan?\"", "Sisa waktu: 18 hari."], nop, True, place="kos")))
G.state.update(slot=1)
imgs.append(shot(scenes.ResultScene(G, "PULANG KERJA", ["Gaji hari ini Rp 120.000.", "Atasan memujimu di rapat. Reputasi +1"], nop, True, place="kantor")))
G.state.update(city="desa", slot=2)
imgs.append(shot(scenes.ResultScene(G, "KALAH...", ["Preman ngambil Rp 20.000 dari dompetmu.", "Badan pegal semua. Energi -20."], nop, False)))
imgs.append(shot(travel.TransitScene(G, "desa", "surabaya", 4, "Kapal"), 120))
G.state.update(city="desa", slot=1)


class Fake:
    pass


sc = Fake(); sc.st = G.state
for typ in ("ronda", "kursus"):
    s = pygame.Surface((1280, 720))
    interior.draw(s, sc, {"type": typ, "name": typ.upper(), "b": {"name": typ.upper()}}, 100, 255)
    imgs.append(s)
sheet = pygame.Surface((1280, 1080))
for i, im in enumerate(imgs):
    sheet.blit(pygame.transform.smoothscale(im, (640, 360)), ((i % 2) * 640, (i // 2) * 360))
pygame.image.save(sheet, os.path.join(out, "hasil_sheet.png"))
G.state = engine.new_state("Yudi", 1, 1)
rs = shot(scenes.DialogScene(G, [("rs", "Ibu", "[nangis]Nak... Ibu di sini.")], nop), 50)
pygame.image.save(rs, os.path.join(out, "rs_terbaring.png"))
print("layar hasil ok")
