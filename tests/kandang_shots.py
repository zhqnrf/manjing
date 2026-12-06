"""Gambar kandang ayam di samping Rumah Keluarga Rejoso & ayam khas kota (Bandung)."""
import os, sys, tempfile
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, island, ayam, hdworld as hw  # noqa
G = main.Game()
for kota, bid in (("desa", "rumah"), ("bandung", None)):
    st = engine.new_state("Yudi", 1, 1)
    st.update(city=kota, slot=0, day=9, money=5000000, energy=100)
    st["flags"].update(copet=True, merantau=True)
    if kota == "desa":
        for jid in ("bangkok", "bali", "nunukan"):
            ayam.beli(st, jid, jid.title()); st["kandang"] = st.get("kandang", []) + [st.pop("ayam")]; st["ayam"] = None
    G.state = st
    G.change(island.IslandScene(G))
    for _ in range(30):
        G.step([])
    sc = G.scene
    sc.talk = None
    b = next(b for b in sc.isl.buildings if b["city"] == kota and (b["b"]["id"] == bid if bid else b["type"] == "warung"))
    dx, dy = b["door"]
    sc.x, sc.y = (dx + (4 if bid else -1)) * hw.I.T if hasattr(hw, "I") else dx, (dy + (6 if bid else 2)) * hw.I.T
    for i in range(160):
        G.step([])
        if i in (80, 159):
            G.draw() if hasattr(G, "draw") else None
            pygame.image.save(G.screen, os.path.join(HERE, "shots", f"kandang_{kota}_{i}.png"))
print("kandang shots ok")
