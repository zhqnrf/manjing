"""Menu dagangan tiap warung (beda per kota) + ikon piksel 14x14 untuk tiap barang."""
import pygame

# id bangunan -> (judul papan, warna tenda, [(nama, jenis gambar, warna...), x4])
MENUS = {
    "warung_desa": ("Warung Mbok Darmi", (214, 52, 60), [
        ("Kopi Tubruk", "cangkir", (60, 36, 24)), ("Teh Manis", "cangkir", (190, 110, 40)),
        ("Gorengan", "gorengan", (220, 160, 70)), ("Nasi Pecel", "piring", (90, 150, 60), (150, 90, 50))]),
    "warung_jkt": ("Warteg Mas Joko", (40, 120, 200), [
        ("Nasi Orek", "piring", (130, 80, 40), (230, 200, 80)), ("Telur Balado", "piring", (220, 60, 40), (250, 240, 220)),
        ("Sayur Asem", "mangkok", (200, 170, 70), (90, 160, 60)), ("Es Teh", "gelas", (200, 120, 40))]),
    "warung_bdg": ("Warung Bu Siti", (240, 140, 40), [
        ("Batagor", "piring", (210, 160, 90), (150, 90, 40)), ("Cireng", "gorengan", (240, 230, 210)),
        ("Seblak", "mangkok", (230, 70, 40), (250, 220, 170)), ("Bandrek", "cangkir", (150, 70, 40))]),
    "warung_sby": ("Depot Rawon Cak Mat", (40, 40, 50), [
        ("Rawon", "mangkok", (40, 30, 26), (230, 200, 90)), ("Lontong Balap", "piring", (240, 230, 190), (200, 150, 60)),
        ("Tahu Tek", "gorengan", (240, 200, 110)), ("Es Degan", "kelapa", (90, 170, 70))]),
    "kafe_pantai": ("Kafe Pantai Senja", (40, 170, 190), [
        ("Es Kelapa", "kelapa", (90, 170, 70)), ("Ikan Bakar", "ikan", (150, 80, 40)),
        ("Jus Mangga", "gelas", (250, 170, 40)), ("Pisang Goreng", "gorengan", (220, 150, 50))]),
    "warung_bpp": ("Warung Banjar Acil Imah", (120, 70, 160), [
        ("Soto Banjar", "mangkok", (230, 190, 80), (250, 240, 220)), ("Ketupat Kandangan", "ketupat", (110, 170, 70)),
        ("Kue Bingka", "kue", (240, 170, 60)), ("Teh Manis", "cangkir", (190, 110, 40))]),
    "warung_smd": ("Nasi Kuning Julak Amat", (250, 190, 40), [
        ("Nasi Kuning", "piring", (250, 210, 60), (200, 60, 40)), ("Ikan Haruan", "ikan", (110, 90, 60)),
        ("Amplang", "gorengan", (240, 220, 170)), ("Es Teh", "gelas", (200, 120, 40))]),
    "kedai": ("Kedai Kue Laras", (236, 120, 160), [
        ("Kue Lumpur", "kue", (230, 190, 90)), ("Bolu Pandan", "kue", (120, 190, 90)),
        ("Klepon", "klepon", (70, 160, 70)), ("Kopi Susu", "cangkir", (170, 120, 80))]),
}


def menu_for(key):
    return MENUS.get(key)


def draw_item(surf, spec, cx, cy):
    """Gambar barang 14x14 berpusat (cx, cy). spec = (nama, jenis, warna1[, warna2])."""
    kind = spec[1]
    c1 = spec[2]
    c2 = spec[3] if len(spec) > 3 else (250, 250, 240)
    x, y = int(cx) - 7, int(cy) - 7
    R = lambda c, a, b, w, h: pygame.draw.rect(surf, c, (x + a, y + b, w, h))
    if kind == "cangkir":
        R((240, 240, 236), 2, 5, 8, 7)
        R((200, 200, 196), 2, 11, 8, 1)
        R(c1, 3, 5, 6, 2)
        R((240, 240, 236), 10, 6, 2, 4)
        R((230, 230, 226), 1, 12, 11, 1)
        R((200, 200, 210), 4, 1, 1, 3)
        R((200, 200, 210), 7, 0, 1, 3)
    elif kind == "gelas":
        R((220, 235, 245), 3, 1, 8, 12)
        R(c1, 4, 4, 6, 8)
        R((250, 250, 255), 5, 5, 2, 2)
        R((250, 250, 255), 7, 8, 2, 2)
        R((240, 80, 80), 8, 0, 1, 5)
    elif kind == "mangkok":
        R((240, 240, 236), 1, 6, 12, 5)
        R((200, 200, 196), 3, 11, 8, 2)
        R(c1, 2, 5, 10, 3)
        R(c2, 4, 5, 2, 1)
        R(c2, 8, 6, 2, 1)
        R((200, 200, 210), 5, 1, 1, 3)
        R((200, 200, 210), 8, 2, 1, 3)
    elif kind == "piring":
        R((240, 240, 236), 0, 8, 14, 3)
        R((200, 200, 196), 2, 11, 10, 1)
        R((250, 250, 245), 2, 5, 6, 4)          # nasi
        R(c1, 7, 5, 5, 4)
        R(c2, 3, 4, 3, 2)
    elif kind == "gorengan":
        for a, b in ((1, 6), (6, 5), (4, 9), (9, 8)):
            R(tuple(max(0, v - 40) for v in c1), a, b + 1, 5, 4)
            R(c1, a, b, 5, 3)
    elif kind == "kelapa":
        R(c1, 2, 3, 10, 10)
        R(tuple(max(0, v - 40) for v in c1), 2, 10, 10, 3)
        R((250, 250, 240), 4, 3, 6, 2)
        R((240, 80, 80), 9, 0, 1, 5)
    elif kind == "ikan":
        R((240, 240, 236), 0, 9, 14, 3)
        R(c1, 2, 5, 9, 4)
        pygame.draw.polygon(surf, c1, [(x + 11, y + 7), (x + 14, y + 4), (x + 14, y + 10)])
        R((250, 250, 250), 3, 6, 1, 1)
        R((60, 40, 20), 5, 5, 1, 4)
        R((60, 40, 20), 8, 5, 1, 4)
    elif kind == "ketupat":
        pygame.draw.polygon(surf, c1, [(x + 7, y + 1), (x + 13, y + 7), (x + 7, y + 13), (x + 1, y + 7)])
        pygame.draw.line(surf, (70, 120, 40), (x + 4, y + 4), (x + 10, y + 10))
        pygame.draw.line(surf, (70, 120, 40), (x + 10, y + 4), (x + 4, y + 10))
        R((90, 140, 50), 7, 0, 1, 2)
    elif kind == "kue":
        R((240, 240, 236), 0, 10, 14, 2)
        R(c1, 2, 5, 10, 5)
        R(tuple(min(255, v + 40) for v in c1), 2, 5, 10, 1)
        R((120, 70, 40), 6, 3, 2, 2)
    elif kind == "klepon":
        R((240, 240, 236), 0, 10, 14, 2)
        for a, b in ((2, 6), (6, 5), (9, 7)):
            R(c1, a, b, 4, 4)
            R((250, 250, 250), a, b, 4, 1)
    else:
        R(c1, 3, 3, 8, 8)
