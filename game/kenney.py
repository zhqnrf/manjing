"""Pemuat tile Kenney (CC0, www.kenney.nl). Semua tile 16x16 dengan jarak 1px."""
import os
import sys
import pygame

T = 16


def asset_dir():
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return os.path.join(base, "assets", "kenney")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "kenney")


_sheets = {}
_tiles = {}

SHEETS = {
    "urban": ("rpg-urban-pack/Tilemap/tilemap.png", 27),
    "rpg": ("roguelike-rpg-pack/Spritesheet/roguelikeSheet_transparent.png", 57),
    "city": ("roguelike-modern-city/Tilemap/tilemap.png", 37),
}


def sheet(name):
    s = _sheets.get(name)
    if s is None:
        path = os.path.join(asset_dir(), SHEETS[name][0])
        s = pygame.image.load(path)
        try:
            s = s.convert_alpha()
        except pygame.error:
            pass
        _sheets[name] = s
    return s


def tile(name, idx):
    key = (name, idx)
    t = _tiles.get(key)
    if t is None:
        cols = SHEETS[name][1]
        c, r = idx % cols, idx // cols
        t = sheet(name).subsurface((c * (T + 1), r * (T + 1), T, T)).copy()
        _tiles[key] = t
    return t


def U(idx):
    return tile("urban", idx)


def R(idx):
    return tile("rpg", idx)


# --- orang (RPG Urban Pack): 6 tokoh x 3 baris (diam, langkah 1, langkah 2) x 4 arah
CHAR_COL = 23
DIRS = {"kiri": 0, "bawah": 1, "atas": 2, "kanan": 3}


def person(kind, direction, frame):
    """kind 0..5, direction kiri/bawah/atas/kanan, frame 0 diam / 1,2 jalan."""
    row = (kind % 6) * 3 + (frame % 3)
    return U(row * 27 + CHAR_COL + DIRS[direction])
