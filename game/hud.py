"""HUD dunia terbuka: deretan 'chip' membulat berikon (hari, waktu, uang, energi, skill, reputasi, kota),
strip Tujuan, chip status kerja, dan chip utang."""
import math

import pygame

from engine import SW, SH, WHITE, YELLOW, GREEN, ORANGE, RED, CREAM, SLOTS, text, font, rupiah

BG = (14, 16, 30, 215)
OUT = (8, 8, 14)


def chip(scr, x, y, w, h, border, fill=BG):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, (0, 0, 0, 70), (0, 3, w, h - 2), border_radius=h // 2)
    pygame.draw.rect(s, fill, (0, 0, w, h - 3), border_radius=h // 2)
    pygame.draw.rect(s, (*border, 200), (0, 0, w, h - 3), 2, border_radius=h // 2)
    pygame.draw.line(s, (255, 255, 255, 30), (h // 2, 4), (w - h // 2, 4), 2)
    scr.blit(s, (x, y))


# ------------------------------------------------------------------ ikon kecil (pusat cx, cy, jari-jari ~11)
def ic_calendar(s, cx, cy, col):
    pygame.draw.rect(s, WHITE, (cx - 11, cy - 9, 22, 20), border_radius=4)
    pygame.draw.rect(s, col, (cx - 11, cy - 9, 22, 7), border_top_left_radius=4, border_top_right_radius=4)
    for k in (-5, 5):
        pygame.draw.line(s, OUT, (cx + k, cy - 12), (cx + k, cy - 7), 3)
    for i in range(3):
        for j in range(2):
            pygame.draw.rect(s, (120, 120, 140), (cx - 7 + i * 5, cy + j * 5, 3, 3))


def ic_time(s, cx, cy, slot, t):
    if slot == 3:
        pygame.draw.circle(s, (250, 240, 200), (cx, cy), 10)
        pygame.draw.circle(s, (24, 26, 46), (cx + 5, cy - 4), 9)
        return
    col = {0: (255, 200, 80), 1: (255, 230, 90), 2: (255, 140, 60)}[slot]
    for k in range(8):
        a = k * math.pi / 4 + t / 60
        pygame.draw.line(s, col, (cx + math.cos(a) * 9, cy + math.sin(a) * 9),
                         (cx + math.cos(a) * 13, cy + math.sin(a) * 13), 2)
    pygame.draw.circle(s, col, (cx, cy), 7)
    if slot == 2:                                      # senja: separuh di bawah cakrawala
        pygame.draw.rect(s, (14, 16, 30), (cx - 14, cy + 3, 28, 12))
        pygame.draw.line(s, (255, 170, 90), (cx - 13, cy + 3), (cx + 13, cy + 3), 2)


def ic_coin(s, cx, cy):
    pygame.draw.circle(s, (170, 120, 30), (cx, cy + 1), 11)
    pygame.draw.circle(s, (250, 200, 60), (cx, cy), 10)
    pygame.draw.circle(s, (255, 230, 120), (cx, cy), 7, 2)
    t = font(16).render("Rp", True, (150, 100, 20))
    s.blit(t, t.get_rect(center=(cx, cy + 1)))


def ic_bolt(s, cx, cy, col):
    pygame.draw.polygon(s, col, [(cx + 3, cy - 12), (cx - 7, cy + 2), (cx, cy + 2), (cx - 3, cy + 12),
                                 (cx + 8, cy - 3), (cx + 1, cy - 3)])


def ic_star(s, cx, cy, col):
    pts = []
    for k in range(10):
        r = 11 if k % 2 == 0 else 5
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    pygame.draw.polygon(s, col, pts)


def ic_heart(s, cx, cy, col):
    pygame.draw.circle(s, col, (cx - 5, cy - 3), 6)
    pygame.draw.circle(s, col, (cx + 5, cy - 3), 6)
    pygame.draw.polygon(s, col, [(cx - 11, cy - 1), (cx + 11, cy - 1), (cx, cy + 11)])


def ic_pin(s, cx, cy, col):
    pygame.draw.circle(s, col, (cx, cy - 3), 8)
    pygame.draw.polygon(s, col, [(cx - 7, cy + 1), (cx + 7, cy + 1), (cx, cy + 12)])
    pygame.draw.circle(s, WHITE, (cx, cy - 3), 3)


def ic_flag(s, cx, cy, col):
    pygame.draw.line(s, WHITE, (cx - 7, cy - 11), (cx - 7, cy + 12), 3)
    pygame.draw.polygon(s, col, [(cx - 6, cy - 11), (cx + 10, cy - 6), (cx - 6, cy)])


def ic_warn(s, cx, cy):
    pygame.draw.polygon(s, (250, 90, 80), [(cx, cy - 11), (cx + 12, cy + 10), (cx - 12, cy + 10)])
    pygame.draw.line(s, WHITE, (cx, cy - 4), (cx, cy + 3), 3)
    pygame.draw.circle(s, WHITE, (cx, cy + 7), 2)


def ic_bag(s, cx, cy, col):
    pygame.draw.rect(s, col, (cx - 11, cy - 5, 22, 16), border_radius=3)
    pygame.draw.rect(s, col, (cx - 5, cy - 10, 10, 7), 2, border_radius=2)
    pygame.draw.line(s, (14, 16, 30), (cx - 11, cy + 1), (cx + 11, cy + 1), 2)


def fit(msg, size, maxw):
    f = font(size)
    if f.size(msg)[0] <= maxw:
        return msg
    while msg and f.size(msg + "...")[0] > maxw:
        msg = msg[:-1]
    return msg.rstrip() + "..."


# ------------------------------------------------------------------ HUD
def draw(scr, scene):
    st = scene.st
    t = scene.t
    y, h = 12, 46
    x = 14
    gap = 10

    import akhir
    slot = st["slot"]
    e = st["energy"]
    ecol = GREEN if e > 40 else (ORANGE if e > 20 else RED)
    hp = akhir.sehat(st)
    hcol = (90, 210, 120) if hp >= 70 else ((250, 170, 70) if hp >= 40 else (240, 80, 80))
    day_sub = None if (st.get("job") or st["flags"].get("bab2")) else f"/{_last_day()}"
    lab_day = f"Hari {st['day']}"
    money = rupiah(st["money"])
    city = scene.city["name"]

    # ukuran bertahap: (huruf label, huruf angka bar, panjang bar, jarak). Dipilih yang pertama muat satu baris.
    def lebar(fs, fb, bl, gp):
        ws = [font(fs).size(lab_day)[0] + 62 + (font(20).size(day_sub)[0] + 4 if day_sub else 0),
              font(fs).size(SLOTS[slot])[0] + 62,
              font(fs).size(money)[0] + 62,
              46 + bl + 8 + font(fb).size(str(e))[0] + 14,
              42 + bl + 8 + font(fb).size(f"{hp}%")[0] + 14,
              font(fs).size(str(st["skill"]))[0] + 62,
              font(fs).size(str(st["rep"]))[0] + 62]
        return ws, sum(ws) + gp * (len(ws) - 1), font(fs).size(city)[0] + 62
    pilihan = ((28, 24, 104, 10), (28, 24, 80, 8), (26, 22, 64, 8), (24, 22, 50, 6), (22, 20, 40, 5))
    for fs, fb, bl, gap in pilihan:
        ws, total, cw = lebar(fs, fb, bl, gap)
        if 14 + total + gap + cw <= SW - 14:
            kota_turun = False
            break
    else:
        kota_turun = True                               # tetap tidak muat: chip kota turun ke baris kedua
        for fs, fb, bl, gap in pilihan:
            ws, total, cw = lebar(fs, fb, bl, gap)
            if 14 + total <= SW - 14:
                break
    ty = y + (h - 3 - font(fs).get_height()) // 2 + 1
    tyb = y + (h - 3 - font(fb).get_height()) // 2 + 1

    def item(w, border, draw_icon, label, col, sub=None):
        nonlocal x
        chip(scr, x, y, w, h, border)
        draw_icon(x + 26, y + 21)
        text(scr, label, x + 46, ty, fs, col)
        if sub:
            lw = font(fs).size(label)[0]
            text(scr, sub, x + 50 + lw, ty + 5, 20, (170, 170, 190), shadow=False)
        x += w + gap

    item(ws[0], (255, 206, 90), lambda cx, cy: ic_calendar(scr, cx, cy, (230, 80, 80)), lab_day, YELLOW, day_sub)
    item(ws[1], (255, 170, 80) if slot < 3 else (130, 140, 240),
         lambda cx, cy: ic_time(scr, cx, cy, slot, t), SLOTS[slot], ORANGE if slot < 3 else (160, 170, 255))
    item(ws[2], (90, 210, 120), lambda cx, cy: ic_coin(scr, cx, cy), money, GREEN)
    # energi: ikon + bar
    w = ws[3]
    chip(scr, x, y, w, h, ecol)
    ic_bolt(scr, x + 24, y + 21, ecol)
    pygame.draw.rect(scr, (40, 42, 60), (x + 44, y + 14, bl, 16), border_radius=8)
    pygame.draw.rect(scr, ecol, (x + 44, y + 14, max(8, int(bl * e / 100)), 16), border_radius=8)
    pygame.draw.line(scr, (255, 255, 255), (x + 50, y + 17), (x + 40 + max(8, int(bl * e / 100)) - 4, y + 17), 1)
    text(scr, str(e), x + 46 + bl + 8, tyb, fb, WHITE)
    x += w + gap
    # kesehatan: ikon palang merah + bar (kebalikan kelelahan)
    w = ws[4]
    chip(scr, x, y, w, h, hcol)
    pygame.draw.rect(scr, (240, 70, 70), (x + 20, y + 13, 8, 18), border_radius=2)
    pygame.draw.rect(scr, (240, 70, 70), (x + 15, y + 18, 18, 8), border_radius=2)
    pygame.draw.rect(scr, (40, 42, 60), (x + 42, y + 14, bl, 16), border_radius=8)
    if hp > 0:
        pygame.draw.rect(scr, hcol, (x + 42, y + 14, max(8, int(bl * hp / 100)), 16), border_radius=8)
    text(scr, f"{hp}%", x + 42 + bl + 8, tyb, fb, WHITE)
    x += w + gap
    item(ws[5], (130, 180, 255), lambda cx, cy: ic_star(scr, cx, cy, (130, 180, 255)), f"{st['skill']}",
         (190, 215, 255), None)
    item(ws[6], (250, 130, 190), lambda cx, cy: ic_heart(scr, cx, cy, (250, 120, 170)), f"{st['rep']}",
         (255, 190, 220), None)
    # kota di kanan (turun ke baris kedua kalau baris pertama penuh)
    cxr = SW - 14 - cw
    cy0 = y + h + 8 if kota_turun else y
    chip(scr, cxr, cy0, cw, h, (255, 206, 90))
    ic_pin(scr, cxr + 26, cy0 + 21, (240, 80, 90))
    text(scr, city, cxr + 46, cy0 + (ty - y), fs, YELLOW)
    # utang pinjol (merah) di bawah kota
    yy = y + h + 8
    ykanan = yy + (h + 8 if kota_turun else 0)
    kanan = [(y, cxr)] if not kota_turun else [(y + h + 8, cxr)]      # (y baris, tepi kiri) chip kanan

    def batas(ry, rh):
        """Tepi kanan aman untuk chip kiri di baris ry..ry+rh (tidak menabrak chip kanan)."""
        lim = SW - 14
        for ky, kx in kanan:
            if ky < ry + rh and ry < ky + 46:
                lim = min(lim, kx - 12)
        return lim
    debt = st.get("debt", 0)
    if debt > 0:
        lab = f"Utang {rupiah(debt)}"
        dw = font(24).size(lab)[0] + 58
        chip(scr, SW - 14 - dw, ykanan, dw, 38, (250, 90, 80), fill=(50, 14, 20, 220))
        ic_warn(scr, SW - 14 - dw + 24, ykanan + 17)
        text(scr, lab, SW - 14 - dw + 44, ykanan + 7, 24, (255, 150, 140))
        kanan.append((ykanan, SW - 14 - dw))
        right_limit = SW - 14 - dw - 12
    else:
        right_limit = SW - 14
    if kota_turun:
        right_limit = min(right_limit, cxr - 12)
    # pengingat mandi
    if st.get("bersih", 100) < 35:
        lab = "Badan bau! Waktunya mandi"
        lw = font(22).size(lab)[0] + 58
        rx = SW - 14 - lw
        ry = ykanan + (46 if st.get("debt", 0) > 0 else 0) + (46 if st["flags"].get("lelah", 0) >= 4 else 0)
        chip(scr, rx, ry, lw, 36, (120, 200, 255))
        cxm, cym = rx + 24, ry + 16
        pygame.draw.circle(scr, (120, 200, 255), (cxm, cym + 3), 7)
        pygame.draw.polygon(scr, (120, 200, 255), [(cxm - 6, cym + 1), (cxm + 6, cym + 1), (cxm, cym - 10)])
        text(scr, lab, rx + 44, ry + 7, 22, (170, 220, 255))
        kanan.append((ry, rx))
    # tanda kelelahan
    lel = st["flags"].get("lelah", 0)
    if lel >= 4:
        lab = "Sakit parah! Segera berobat ke klinik" if lel >= 7 else "Kurang sehat, waktunya berobat"
        lw = font(22).size(lab)[0] + 58
        rx = SW - 14 - lw
        ry = ykanan + (46 if debt > 0 else 0)
        col = (250, 90, 80) if lel >= 7 else (250, 170, 70)
        pulse = 1 if (t // 20) % 2 and lel >= 7 else 0
        chip(scr, rx, ry, lw, 36, col, fill=(50, 14, 20, 230) if pulse else BG)
        ic_warn(scr, rx + 24, ry + 16)
        text(scr, lab, rx + 44, ry + 7, 22, col)
        kanan.append((ry, rx))
    # tujuan
    if scene.settings.get("hints", True):
        import story
        goal = fit(story.objective(st), 24, batas(yy, 38) - 14 - 60)
        gw = font(24).size(goal)[0] + 60
        chip(scr, 14, yy, gw, 38, (255, 206, 90))
        ic_flag(scr, 14 + 24, yy + 17, (255, 206, 90))
        text(scr, goal, 14 + 44, yy + 7, 24, YELLOW)
        yy += 46
    # status kerja
    job = st.get("job")
    if job and not st["flags"].get("resign"):
        import world
        c = world.COMPANIES[job]
        worked = st["flags"].get("work_day") == st["day"]
        if worked:
            status, col = "Sudah masuk kerja hari ini", (120, 220, 140)
        elif slot < 2:
            status, col = f"Masuk kerja sekarang di {c['name']}", (255, 200, 80)
        else:
            status, col = "Kantor tutup, besok pagi masuk", (190, 190, 215)
        pay = st.get("salary_day")
        lab = f"{c['pos']}, {c['name']}  |  {status}" + (f"  |  Gajian hari ke-{pay}" if pay else "")
        lab = fit(lab, 22, batas(yy, 36) - 14 - 58)
        jw = font(22).size(lab)[0] + 58
        chip(scr, 14, yy, jw, 36, col)
        ic_bag(scr, 14 + 24, yy + 16, col)
        text(scr, lab, 14 + 44, yy + 7, 22, col)


PHONE_BTN = pygame.Rect(18, SH - 108, 76, 92)


def draw_phone_button(scr, scene):
    """Ikon HP di pojok kiri bawah: klik atau tekan H. Badge merah = pesan belum dibaca."""
    from sentuh import AKTIF
    if AKTIF:                     # versi HP: pakai tombol HP sentuh di kanan atas (lencana pesan ikut di sana)
        return
    import phone
    st = scene.st
    t = scene.t
    n = phone.unread(st)
    r = PHONE_BTN
    bob = int(abs(math.sin(t / 10)) * 4) if n else 0
    hover = r.collidepoint(pygame.mouse.get_pos()) if pygame.mouse.get_focused() else False
    chip(scr, r.x, r.y - bob, r.w, r.h, (255, 206, 90) if hover else (150, 160, 200))
    # badan HP mini
    px, py = r.x + 22, r.y + 12 - bob
    pygame.draw.rect(scr, OUT, (px - 2, py - 2, 36, 58), border_radius=9)
    pygame.draw.rect(scr, (60, 62, 76), (px, py, 32, 54), border_radius=8)
    for yy in range(46):
        k = yy / 45
        pygame.draw.line(scr, (int(90 + 140 * k), int(170 + 40 * k), int(250 - 60 * k)), (px + 3, py + 4 + yy),
                         (px + 28, py + 4 + yy))
    pygame.draw.rect(scr, (60, 62, 76), (px, py, 32, 54), 3, border_radius=8)
    pygame.draw.circle(scr, OUT, (px + 16, py + 6), 2)
    for i in range(2):
        for j in range(2):
            pygame.draw.rect(scr, (255, 255, 255), (px + 7 + i * 10, py + 18 + j * 12, 7, 7), border_radius=2)
    # tuts H
    pygame.draw.rect(scr, OUT, (r.right - 30, r.bottom - 30 - bob, 24, 22), border_radius=6)
    pygame.draw.rect(scr, (236, 236, 244), (r.right - 30, r.bottom - 32 - bob, 24, 22), border_radius=6)
    text(scr, "H", r.right - 18, r.bottom - 32 - bob, 20, (40, 40, 50), "center", shadow=False)
    if n:
        pygame.draw.circle(scr, OUT, (r.right - 6, r.y + 6 - bob), 13)
        pygame.draw.circle(scr, (240, 60, 60), (r.right - 6, r.y + 6 - bob), 11)
        text(scr, str(min(9, n)), r.right - 6, r.y - 4 - bob, 20, WHITE, "center", shadow=False)


def _last_day():
    import story
    return story.LAST_DAY
