"""Baju pemain: beli di toko baju mal (Mal Plaza Jakarta & Mal Balikpapan), ganti di toko / rumah / kos.
Yang dipakai tampil di dunia, adegan cerita, dan potret dialog. Simpanan: st["baju"] = {"punya": [id...],
"pakai": {"atas": id, "bawah": id, "aks": id|None}}. Gender menentukan pilihan (rok/hijab untuk cewek)."""
from engine import rupiah

# id, slot, nama, harga, perubahan look, gender ("l"/"p"/None = semua), syarat jabatan minimal
KATALOG = [
    ("kemeja_ibu", "atas", "Kemeja putih jahitan Ibu", 0, {"top": "kemeja", "shirt": (236, 236, 232)}, None, 0),
    ("kaos_merah", "atas", "Kaos oblong merah", 60000, {"top": "kaos", "shirt": (205, 62, 62)}, None, 0),
    ("kaos_hitam", "atas", "Kaos hitam polos", 75000, {"top": "kaos", "shirt": (44, 44, 50)}, None, 0),
    ("kaos_garis", "atas", "Kaos belang garis-garis", 90000, {"top": "belang", "shirt": (62, 130, 205)}, None, 0),
    ("kemeja_biru", "atas", "Kemeja kantor biru muda", 150000, {"top": "kemeja", "shirt": (150, 190, 236)}, None, 0),
    ("kemeja_pink", "atas", "Kemeja pink pastel", 160000, {"top": "kemeja", "shirt": (236, 170, 190)}, None, 0),
    ("batik", "atas", "Batik parang cokelat", 250000, {"top": "batik", "shirt": (150, 96, 50)}, None, 0),
    ("batik_biru", "atas", "Batik mega mendung biru", 280000, {"top": "batik", "shirt": (60, 90, 160)}, None, 0),
    ("jaket_jeans", "atas", "Jaket jeans", 300000, {"top": "jaket", "shirt": (80, 110, 160)}, None, 0),
    ("jaket_hijau", "atas", "Jaket bomber hijau army", 350000, {"top": "jaket", "shirt": (90, 110, 70)}, None, 0),
    ("jaket_kulit", "atas", "Jaket kulit hitam", 600000, {"top": "jaket", "shirt": (36, 32, 32)}, None, 0),
    ("jas", "atas", "Setelan jas eksekutif", 1500000, {"top": "jaket", "shirt": (30, 40, 70), "pants": (30, 40, 70)},
     None, 3),
    ("celana_ibu", "bawah", "Celana bahan lama", 0, {}, None, 0),
    ("jeans", "bawah", "Celana jeans", 120000, {"pants": (60, 90, 140), "skirt": False}, None, 0),
    ("chino", "bawah", "Celana chino krem", 140000, {"pants": (190, 170, 130), "skirt": False}, None, 0),
    ("kain_hitam", "bawah", "Celana kain hitam", 100000, {"pants": (34, 34, 38), "skirt": False}, None, 0),
    ("rok_batik", "bawah", "Rok batik", 130000, {"pants": (130, 80, 50), "skirt": True}, "p", 0),
    ("rok_hitam", "bawah", "Rok panjang hitam", 120000, {"pants": (34, 34, 40), "skirt": True}, "p", 0),
    ("kacamata", "aks", "Kacamata hitam", 80000, {"glasses": True}, None, 0),
    ("topi", "aks", "Topi baseball", 50000, {"hat": "topi", "hatc": (200, 60, 60)}, None, 0),
    ("peci", "aks", "Peci hitam", 40000, {"hat": "peci", "hatc": (30, 30, 36)}, "l", 0),
    ("hijab", "aks", "Hijab pashmina", 90000, {"hat": "hijab", "hatc": (120, 150, 200)}, "p", 0),
    ("hijab_krem", "aks", "Hijab segi empat krem", 70000, {"hat": "hijab", "hatc": (214, 196, 150)}, "p", 0),
]
BY_ID = {k[0]: k for k in KATALOG}
SLOT_NAMA = {"atas": "Baju", "bawah": "Bawahan", "aks": "Aksesori"}
TOKO = {"mal": "Toko Baju Mal Plaza Jakarta", "mal_bpp": "Butik Borneo, Mal Balikpapan"}


def data(st):
    d = st.setdefault("baju", {})
    d.setdefault("punya", ["kemeja_ibu", "celana_ibu"])
    d.setdefault("pakai", {"atas": "kemeja_ibu", "bawah": "celana_ibu", "aks": None})
    return d


def cocok(st, item):
    g = item[5]
    return g is None or g == st.get("gender", "l")


def terapkan(st):
    """Pasang baju yang dipakai ke data.PLAYER_LOOK (dasar dari gender) dan potret pemain."""
    if not st:
        return
    import data as dt
    import gender
    from sprites import make_look
    d = data(st)
    look = make_look(**(gender.LOOK_P if st.get("gender") == "p" else gender.LOOK_L))
    for slot in ("atas", "bawah", "aks"):
        it = BY_ID.get(d["pakai"].get(slot) or "")
        if it and cocok(st, it):
            look.update(it[4])
    dt.PLAYER_LOOK.clear()
    dt.PLAYER_LOOK.update(look)
    _potret(st, look)


def _potret(st, look):
    import portrait
    import gender
    dasar = dict(gender.PORTRAIT_P if st.get("gender") == "p" else portrait.SPECS["Raka"])
    top = look.get("top", "kaos")
    dasar.update(cloth=tuple(look["shirt"]), top={"belang": "kaos"}.get(top, top), glasses=bool(look.get("glasses")))
    if look.get("hat") in ("hijab", "peci"):
        dasar.update(hat=look["hat"], hatc=tuple(look.get("hatc", (40, 40, 40))))
    else:
        dasar.pop("hat", None)
    kunci = "Pemain#" + str(sorted((k, str(v)) for k, v in dasar.items()))
    portrait.SPECS[kunci] = dasar
    portrait.PLAYER_KEY = kunci


def look_coba(st, iid=None):
    """Tampilan pemain kalau memakai iid (baju lain yang sedang dipakai tetap). iid None = yang dipakai sekarang."""
    import gender
    from sprites import make_look
    d = data(st)
    pakai_ = dict(d["pakai"])
    it = BY_ID.get(iid or "")
    if it:
        if it[1] == "aks" and pakai_.get("aks") == iid:
            pakai_["aks"] = None
        else:
            pakai_[it[1]] = iid
    look = make_look(**(gender.LOOK_P if st.get("gender") == "p" else gender.LOOK_L))
    for slot in ("atas", "bawah", "aks"):
        x = BY_ID.get(pakai_.get(slot) or "")
        if x and cocok(st, x):
            look.update(x[4])
    return look


ARAH = ["bawah", "kanan", "atas", "kiri"]
PANEL_W = 300


def gambar_pratinjau(st, scr, iid, kotak):
    """Panel di kanan menu: tokoh pemain memakai baju yang disorot, berputar pelan & melangkah."""
    import pygame
    import hdpeople
    from engine import panel, text, YELLOW, CREAM, GREEN
    it = BY_ID.get(iid if isinstance(iid, str) else "")
    look = look_coba(st, it[0] if it else None)
    t = pygame.time.get_ticks()
    arah = ARAH[(t // 1400) % 4]
    fr = (t // 160) % 4
    img = hdpeople.person_view(look, arah, fr, True)
    k = 3
    img = pygame.transform.scale(img, (img.get_width() * k, img.get_height() * k))
    px = kotak.right + 16
    ph = max(430, kotak.h)
    py = kotak.y + (kotak.h - ph) // 2
    panel(scr, (px, py, PANEL_W, ph))
    text(scr, "PRATINJAU", px + PANEL_W // 2, py + 14, 28, YELLOW, "center")
    lantai = py + ph - 120
    pygame.draw.ellipse(scr, (40, 36, 60), (px + 70, lantai - 14, PANEL_W - 140, 28))
    scr.blit(img, (px + PANEL_W // 2 - img.get_width() // 2, lantai - img.get_height() + 6))
    if it:
        punya = it[0] in data(st)["punya"]
        dipakai = data(st)["pakai"].get(it[1]) == it[0]
        for j, ln in enumerate(__import__("engine").wrap(it[2], 24, PANEL_W - 30)[:2]):
            text(scr, ln, px + PANEL_W // 2, lantai + 22 + j * 26, 24, CREAM, "center")
        ket = "Sedang dipakai" if dipakai else ("Sudah punya" if punya else rupiah(it[3]))
        text(scr, ket, px + PANEL_W // 2, lantai + 22 + 54, 24, GREEN if (punya or dipakai) else YELLOW, "center")
    else:
        text(scr, "Baju yang dipakai sekarang", px + PANEL_W // 2, lantai + 26, 22, CREAM, "center")


def _pasang_pratinjau(scene, menu):
    st = scene.st
    menu.geser = -(PANEL_W + 16) // 2
    menu.pratinjau = lambda scr, v, kotak: gambar_pratinjau(st, scr, v, kotak)
    return menu


def ringkas(st):
    d = data(st)
    out = []
    for slot in ("atas", "bawah", "aks"):
        it = BY_ID.get(d["pakai"].get(slot) or "")
        out.append(f"{SLOT_NAMA[slot]}: {it[2] if it else '-'}")
    return "   ".join(out)


def pakai(st, iid):
    d = data(st)
    it = BY_ID[iid]
    slot = it[1]
    if slot == "aks" and d["pakai"].get("aks") == iid:
        d["pakai"]["aks"] = None                     # pilih aksesori yang sama = lepas
    else:
        d["pakai"][slot] = iid
    terapkan(st)


def menu_toko(scene, b=None, slot=None):
    """Toko baju: pilih kategori (Baju / Bawahan / Aksesori), beli (langsung dipakai), atau ganti baju."""
    from scenes import Menu
    import jabatan
    st = scene.st
    d = data(st)
    lv = jabatan.level(st) if st.get("job") else 0
    nama_toko = TOKO.get((b or {}).get("id") or (b or {}).get("b", {}).get("id"), "Toko Baju")
    info = ["Dipakai: " + ringkas(st)]
    if slot is None:                                       # halaman depan toko: kategori
        def jual(sl):
            return [k for k in KATALOG if k[1] == sl and k[3] and cocok(st, k) and k[0] not in d["punya"]]
        opts = [(f"{SLOT_NAMA[sl]} ({len(jual(sl))} pilihan)", sl, bool(jual(sl))) for sl in ("atas", "bawah", "aks")]
        opts += [("Ganti baju (lemari)", "lemari"), ("Selesai", "no")]

        def pick0(v):
            if v == "lemari":
                menu_lemari(scene, lambda: menu_toko(scene, b))
            elif v in SLOT_NAMA:
                menu_toko(scene, b, v)
        scene.menu = _pasang_pratinjau(scene, Menu(nama_toko.upper(), opts, pick0, lambda: None,
                          info + ["Baju yang dibeli bisa diganti lagi di toko, rumah, atau kos."], width=860))
        return
    opts = []
    for iid, sl, nama, harga, ubah, g, syarat in KATALOG:
        if sl != slot or harga == 0 or not cocok(st, BY_ID[iid]) or iid in d["punya"]:
            continue
        if syarat and lv < syarat:
            opts.append((f"{nama} ({rupiah(harga)}) - khusus Manajer ke atas", iid, False))
            continue
        opts.append((f"{nama} ({rupiah(harga)})", iid, st["money"] >= harga))
    opts.append(("Kembali", "kembali"))

    def pick(v):
        if v == "kembali":
            menu_toko(scene, b)
            return
        it = BY_ID.get(v)
        if not it:
            return
        st["money"] -= it[3]
        d["punya"].append(v)
        pakai(st, v)
        scene.sfx.play("coin")
        siapa = "Mbak Dayang" if "Balikpapan" in nama_toko else "Sari"
        scene.say([(siapa, "[senyum]Wah, cocok banget! Langsung dipakai ya, Kak?"),
                   ("", f"Kamu membeli {it[2]} ({rupiah(it[3])}) dan langsung memakainya.")],
                  lambda: menu_toko(scene, b, slot))
    scene.menu = _pasang_pratinjau(scene, Menu(f"{SLOT_NAMA[slot].upper()} - {nama_toko.upper()}", opts, pick,
                                               lambda: menu_toko(scene, b), info + [f"Uang: {rupiah(st['money'])}"],
                                               width=860))


def menu_lemari(scene, lalu=None):
    """Ganti baju dari yang sudah dimiliki."""
    from scenes import Menu
    st = scene.st
    d = data(st)
    opts = []
    for slot in ("atas", "bawah", "aks"):
        for iid in d["punya"]:
            it = BY_ID.get(iid)
            if not it or it[1] != slot or not cocok(st, it):
                continue
            dipakai = d["pakai"].get(slot) == iid
            tanda = " (dipakai" + (", pilih untuk lepas)" if slot == "aks" else ")") if dipakai else ""
            opts.append((f"[{SLOT_NAMA[slot]}] {it[2]}{tanda}", iid, slot == "aks" or not dipakai))
    opts.append(("Selesai", "no"))

    def pick(v):
        if v in BY_ID:
            pakai(st, v)
            scene.sfx.play("select")
            menu_lemari(scene, lalu)
        elif lalu:
            lalu()
    scene.menu = _pasang_pratinjau(scene, Menu("LEMARI BAJU", opts, pick, lambda: lalu() if lalu else None,
                                               ["Dipakai: " + ringkas(st)], width=860))
