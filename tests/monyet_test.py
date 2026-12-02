"""Uji monyet: main dari awal dengan tombol acak ribuan frame. Tidak boleh crash, macet, atau keadaan tidak sah."""
import os, sys, tempfile, random, traceback
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import pygame, main, engine, scenes, world, island  # noqa

HELD = set()


class Held:
    def __getitem__(self, k):
        return k in HELD


engine.Input.update_held = lambda self: setattr(self, "held", Held())
G = main.Game()
K = pygame
MOVE = [K.K_w, K.K_a, K.K_s, K.K_d, K.K_UP, K.K_DOWN, K.K_LEFT, K.K_RIGHT]
TAPS = ([K.K_RETURN] * 8 + [K.K_e] * 6 + [K.K_ESCAPE, K.K_SPACE, K.K_h, K.K_TAB, K.K_p, K.K_v, K.K_q, K.K_f, K.K_j,
         K.K_1, K.K_2, K.K_3, K.K_4, K.K_5, K.K_BACKSPACE, K.K_m] + MOVE)
SEEDS = int(os.environ.get("MONYET_SEEDS", "10"))
FRAMES = int(os.environ.get("MONYET_FRAMES", "5000"))
problems = []


def check(st, sc, seed, fr):
    bad = []
    if not isinstance(st.get("money"), int) or st["money"] < 0:
        bad.append(f"uang tidak sah {st.get('money')!r}")
    if not 0 <= st.get("energy", 0) <= 100:
        bad.append(f"energi {st.get('energy')}")
    if st.get("job") is not None and st["job"] not in world.COMPANIES:
        bad.append(f"pekerjaan tidak dikenal {st['job']!r}")
    if st.get("kendaraan") not in (None, "motor", "mobil"):
        bad.append(f"kendaraan {st.get('kendaraan')!r}")
    if st.get("naik") and not st.get("kendaraan"):
        bad.append("naik kendaraan padahal tidak punya")
    if not 0 <= st["flags"].get("lelah", 0) <= 10:
        bad.append(f"kelelahan {st['flags'].get('lelah')}")
    if not 0 <= st.get("bersih", 100) <= 100:
        bad.append(f"kebersihan {st.get('bersih')}")
    if st.get("skill", 0) < 0 or st.get("rep", 0) < 0:
        bad.append(f"skill/rep negatif {st.get('skill')}/{st.get('rep')}")
    if st.get("slot") not in (0, 1, 2, 3):
        bad.append(f"slot {st.get('slot')}")
    if st.get("city") not in world.CITIES:
        bad.append(f"kota {st.get('city')}")
    if not 0 <= st.get("mq", 0) <= 14:
        bad.append(f"mq {st.get('mq')}")
    if st.get("debt", 0) < 0:
        bad.append(f"utang {st.get('debt')}")
    if hasattr(sc, "isl") and getattr(sc, "_ready", False):
        tx, ty = int(sc.x // island.T), int(sc.y // island.T)
        if sc.isl.block[ty][tx] and not getattr(sc, "inside", None) and not getattr(sc, "entering", None):
            bad.append(f"tersangkut di tile terhalang ({tx},{ty})")
    for b in bad:
        problems.append(f"seed {seed} frame {fr} [{type(sc).__name__}]: {b}")
    return bool(bad)


for seed in range(SEEDS):
    rng = random.Random(seed)
    G.settings["text_speed"] = 2
    scenes.start_new(G, 1 + seed % 3, f"Uji{seed}", rng.choice(["l", "p"]))
    st = G.state
    # sebagian seed langsung ke Bab 2 supaya bagian akhir ikut teruji
    mode = seed % 4
    if mode in (1, 3):
        mq = 9 if mode == 1 else rng.choice([10, 11, 12, 13, 14])
        st.update(mq=mq, city=rng.choice(["bandung", "jakarta", "surabaya", "desa", "balikpapan"]),
                  job=rng.choice(list(world.COMPANIES) + [None]), kendaraan=rng.choice([None, "motor", "mobil"]),
                  money=rng.choice([0, 500000, 5000000, 40000000]), debt=rng.choice([0, 2500000]), day=12 + mq,
                  b2=11, cv=True, skill=6, rep=8, pos=None)
        st["flags"].update(bab2=True, merantau=True, pamitan=True, copet=True, laras_met=mq >= 12,
                           rani_putus=mq >= 11, married=mq == 14 and rng.random() < 0.5,
                           lelah=rng.choice([0, 3, 6, 8]))
        saga_rel = __import__("saga").rel(st)
        saga_rel["laras"] = rng.choice([20, 90, 100])
        from city import CityScene
        G.change(CityScene(G))
    elif mode == 2:                                   # dari menu judul: pengaturan, bantuan, galeri, profil
        G.change(scenes.TitleScene(G))
    same, last_sig = 0, None
    try:
        for fr in range(FRAMES):
            if fr % 25 == 0:
                HELD.clear()
                if rng.random() < 0.7:
                    HELD.add(rng.choice(MOVE))
                    if rng.random() < 0.3:
                        HELD.add(rng.choice(MOVE))
                    if rng.random() < 0.3:
                        HELD.add(K.K_LSHIFT)
            ev = []
            if rng.random() < 0.18:
                k = rng.choice(TAPS)
                ev.append(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0))
            G.step(ev)
            sc = G.scene
            st = G.state or st
            if G.state and check(G.state, sc, seed, fr):
                break
            # macet: layar yang sama tanpa perubahan apa pun terlalu lama
            sig = (type(sc).__name__, getattr(sc, "k", None), bool(getattr(sc, "menu", None)),
                   str(getattr(sc, "talk", None) and sc.talk.get("i")), G.state and G.state.get("day"),
                   G.state and G.state.get("slot"), G.state and round(G.state.get("money", 0)))
            if sig == last_sig and type(sc).__name__ not in ("IslandScene", "TravelScene", "FightScene", "CharSelectScene",
                                                             "SettingsScene", "HelpScene", "GalleryScene"):
                same += 1
                if same > 2500:
                    problems.append(f"seed {seed} frame {fr}: macet di {type(sc).__name__}")
                    break
            else:
                same = 0
            last_sig = sig
            if type(sc).__name__ in ("EndingScene",) and fr % 200 == 199:
                break
    except Exception:
        problems.append(f"seed {seed} frame {fr} [{type(G.scene).__name__}]: CRASH\n{traceback.format_exc()[-1500:]}")
    # simpan lalu muat ulang: data tidak boleh rusak / hilang
    if G.state and G.state.get("profile"):
        import json
        try:
            json.dumps(G.state)
            engine.save_game(G.state)
            back = engine.load_game(G.state["profile"])
            for key in ("day", "money", "mq", "city", "job", "debt", "kendaraan", "slot"):
                if back.get(key) != G.state.get(key):
                    problems.append(f"seed {seed}: simpan-muat mengubah {key}: {G.state.get(key)!r} -> {back.get(key)!r}")
        except Exception:
            problems.append(f"seed {seed}: simpan-muat gagal\n{traceback.format_exc()[-800:]}")
    print(f"seed {seed}: {fr + 1} frame, akhir di {type(G.scene).__name__}, hari {st.get('day')}, mq {st.get('mq')}")

for p in problems[:15]:
    print("BUG:", p)
assert not problems, f"{len(problems)} masalah"
print("monyet ok")
