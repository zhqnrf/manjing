"""Tokoh kartun Kenney "Toon Characters" (CC0) untuk gelut, minigame, dan adegan.

Gambar pose 96x128, kaki di dasar gambar, menghadap kanan.
"""
import os
import pygame

import kenney

CHARS = {"pa": "Male adventurer", "pp": "Male person", "wa": "Female adventurer", "wp": "Female person",
         "robot": "Robot", "zombie": "Zombie"}
PREFIX = {"pa": "maleAdventurer", "pp": "malePerson", "wa": "femaleAdventurer", "wp": "femalePerson",
          "robot": "robot", "zombie": "zombie"}

# pose game -> nama berkas
POSE = {"idle": "idle", "punch": "attack1", "special": "attack2", "kick": "kick", "block": "duck",
        "hurt": "hit", "jump": "jump", "ride": "idle", "ko": "fallDown", "cheer": "cheer0", "talk": "talk"}

_img = {}
_out = {}


ENABLED = False      # tokoh kartun Kenney dimatikan; pakai tokoh buatan sendiri (hdpeople)


def available():
    return ENABLED and os.path.isdir(os.path.join(kenney.asset_dir(), "toon-characters"))


def _load(ch, name):
    key = (ch, name)
    s = _img.get(key)
    if s is None:
        path = os.path.join(kenney.asset_dir(), "toon-characters", CHARS[ch], "PNG", "Poses",
                            f"character_{PREFIX[ch]}_{name}.png")
        try:
            s = pygame.image.load(path)
            try:
                s = s.convert_alpha()
            except pygame.error:
                pass
        except (pygame.error, FileNotFoundError):
            s = pygame.Surface((96, 128), pygame.SRCALPHA)
        _img[key] = s
    return s


def pose_name(pose, frame):
    if pose == "walk":
        return f"walk{(frame % 4) * 2}"
    return POSE.get(pose, "idle")


def cast(lk):
    """Pilih tokoh kartun + rona warna untuk sebuah 'look'."""
    import data
    for f in data.FIGHTERS:
        if f["look"] is lk:
            return FIGHTER_CAST.get(f["id"], ("pp", None))
    if lk is data.PLAYER_LOOK:
        return ("pa", None)
    female = lk.get("hat") == "hijab" or lk.get("skirt") or lk.get("style") == "kuncir"
    seed = sum(int(v) for v in lk.get("shirt", (0, 0, 0)))
    if female:
        return ("wp" if seed % 2 else "wa", None)
    return ("pp" if seed % 2 else "pa", None)


FIGHTER_CAST = {
    "raka": ("pa", None), "dimas": ("pa", (215, 235, 255)), "jali": ("pp", (230, 250, 230)),
    "bowo": ("pp", (215, 222, 255)), "sari": ("wp", None), "ujang": ("pp", (255, 220, 212)),
    "codet": ("pp", (190, 182, 190)), "bogel": ("pp", (245, 225, 190)), "copet": ("pp", (210, 210, 218)),
}


def get(lk, pose, frame, facing, scale, tint=None, flash=False):
    ch, ctint = cast(lk)
    key = (ch, ctint, pose_name(pose, frame), facing, scale, tint, flash)
    s = _out.get(key)
    if s is None:
        base = _load(ch, key[2])
        w, h = base.get_size()
        s = pygame.transform.smoothscale(base, (int(w * scale), int(h * scale)))
        if facing < 0:
            s = pygame.transform.flip(s, True, False)
        for t in (ctint, tint):
            if t:
                s = s.copy()
                s.fill((*t, 255), special_flags=pygame.BLEND_RGBA_MULT)
        if flash:
            s = s.copy()
            s.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
        if len(_out) > 2000:
            _out.clear()
        _out[key] = s
    return s


MOOD_POSE = {"ketawa": "cheer", "senyum": "talk", "normal": "idle", "marah": "punch", "kaget": "hurt",
             "sedih": "hurt"}


def draw_box(scr, x, bottom, lk, mood, w, h, flip=False, bg=((110, 200, 240), (190, 236, 250)), full=False):
    """Kotak bergambar tokoh kartun (kepala saja, atau seluruh badan kalau full=True)."""
    import portrait
    y = bottom - h
    pygame.draw.rect(scr, (0, 0, 0), (x - 3, y - 3, w + 6, h + 6), border_radius=10)
    scr.blit(portrait.frame_bg(w, h, *bg), (x, y))
    pose = MOOD_POSE.get(mood, "idle")
    if full:
        sc = (h - 10) / 128
        img = get(lk, pose, 0, -1 if flip else 1, sc)
        scr.blit(img, (x + (w - img.get_width()) // 2, bottom - img.get_height() - 4))
    else:
        sc = h / 128 * 1.75
        img = get(lk, pose, 0, -1 if flip else 1, sc)
        top = img.get_bounding_rect().top
        scr.set_clip(pygame.Rect(x, y, w, h))
        scr.blit(img, (x + (w - img.get_width()) // 2, y + 6 - top))
        scr.set_clip(None)
    pygame.draw.rect(scr, (250, 240, 215), (x - 1, y - 1, w + 2, h + 2), 4, border_radius=8)
