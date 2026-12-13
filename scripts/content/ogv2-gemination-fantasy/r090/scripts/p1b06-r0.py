import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE.items()}
VALID_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def mask_rect(x1, y1, x2, y2):
    return {
        (x, y)
        for y in range(max(0, y1), min(32, y2 + 1))
        for x in range(max(0, x1), min(32, x2 + 1))
    }


def mask_ellipse(cx, cy, rx, ry, angle_deg=0.0):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = set()
    for y in range(32):
        for x in range(32):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def mask_poly(points):
    tmp = Image.new("L", (32, 32), 0)
    d = ImageDraw.Draw(tmp)
    d.polygon(points, fill=255, outline=255)
    return {(x, y) for y in range(32) for x in range(32) if tmp.getpixel((x, y)) > 0}


def is_border4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


class PixelCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, col)


def draw_basalt_boar_statue():
    cv = PixelCanvas(32, 32)
    pav = C["pavement"]
    stn = C["stone"]
    kur = C["kuro"]
    ink = C["ink"]
    mos = C["moss"]

    # Soft grounded contact shadow
    cv.hline(3, 28, 30, pav[0])
    cv.hline(6, 25, 30, ink[0])
    cv.px(2, 29, pav[0])
    cv.px(29, 29, pav[0])

    # Rectangular plinth in 3/4 view (top plane y=19..24, front carved face y=25..29)
    plinth_top = set()
    for y, (xl, xr) in [
        (19, (4, 27)),
        (20, (3, 28)),
        (21, (3, 28)),
        (22, (2, 29)),
        (23, (2, 29)),
        (24, (2, 29)),
    ]:
        for x in range(xl, xr + 1):
            plinth_top.add((x, y))

    plinth_front = mask_rect(2, 25, 29, 28) | mask_rect(3, 29, 28, 29)
    plinth_all = plinth_top | plinth_front

    for x, y in plinth_all:
        if is_border4(plinth_all, x, y):
            cv.px(x, y, pav[0])
        elif y <= 24:
            if y == 20 and x <= 19:
                cv.px(x, y, pav[5])
            elif y == 24:
                cv.px(x, y, pav[6] if x <= 21 else pav[4])
            else:
                cv.px(x, y, pav[5] if x <= 14 else (pav[4] if x <= 23 else pav[3]))
        elif y == 25:
            cv.px(x, y, pav[2] if x <= 22 else pav[1])
        else:
            cv.px(x, y, pav[3] if x <= 20 else pav[2])

    # Ambient cast shadow on plinth top under boar and stone disk
    for y in range(21, 24):
        for x in range(5, 27):
            if (x, y) in plinth_top and not is_border4(plinth_all, x, y):
                if y == 23 and x <= 18:
                    cv.px(x, y, pav[4])
                else:
                    cv.px(x, y, pav[2] if (x < 8 or x > 17) else pav[1])

    # Carved front plinth panels, block joints, and tiny moss accents
    cv.hline(5, 13, 26, pav[1])
    cv.vline(5, 26, 27, pav[1])
    cv.hline(6, 13, 27, pav[4])
    cv.hline(5, 13, 28, pav[2])

    cv.vline(14, 24, 28, pav[4])
    cv.vline(15, 25, 28, pav[3])
    cv.vline(16, 24, 28, pav[1])

    cv.hline(18, 26, 26, pav[1])
    cv.vline(18, 26, 27, pav[1])
    cv.hline(19, 25, 27, pav[3])
    cv.hline(18, 26, 28, pav[1])

    cv.px(16, 28, mos[2])
    cv.px(17, 28, mos[3])
    cv.px(4, 28, mos[1])

    # Upright stone disk carved onto right side of plinth (x=19..28, y=4..22)
    disk_back = mask_ellipse(24.0, 13.0, 3.8, 8.8)
    disk_front = mask_ellipse(22.0, 13.3, 3.6, 8.5)
    disk_base = mask_rect(20, 20, 27, 22)
    disk_all = {p for p in (disk_back | disk_front | disk_base) if p[1] <= 22}

    for x, y in disk_all:
        if is_border4(disk_all, x, y):
            if y == 22 and 21 <= x <= 26:
                cv.px(x, y, stn[1])
            else:
                cv.px(x, y, stn[0])
        elif (x, y) not in disk_front:
            # Thick 3/4 rim of the upright stone disk
            if y <= 8:
                cv.px(x, y, stn[6] if x <= 24 else stn[5])
            elif y <= 14:
                cv.px(x, y, stn[4] if y <= 11 else stn[3])
            else:
                cv.px(x, y, stn[2] if y <= 18 else stn[1])
        else:
            # Circular 3/4 front face of the stone disk
            if is_border4(disk_front, x, y) and x >= 23:
                cv.px(x, y, stn[2] if y >= 11 else stn[5])
            else:
                s = x + y
                base = stn[5] if s < 32 else (stn[4] if s < 37 else stn[3])
                dist = math.sqrt(((x - 22.0) / 2.0) ** 2 + ((y - 13.3) / 4.8) ** 2)
                if 0.72 <= dist <= 1.08:
                    base = stn[2] if (x + y < 35) else stn[5]
                cv.px(x, y, base)

    # Central carved boss & plinth merge collar on upright disk
    cv.px(22, 12, stn[6])
    cv.px(22, 13, stn[5])
    cv.px(22, 14, stn[2])
    cv.hline(20, 25, 21, stn[3])
    cv.px(26, 21, stn[2])
    cv.hline(20, 26, 22, stn[1])
    cv.px(19, 22, stn[0])
    cv.px(27, 22, stn[0])

    # Far legs of squat basalt boar (drawn behind main body)
    far_hind = mask_poly([(7, 16), (10, 16), (9, 21), (7, 21)])
    far_fore = mask_poly([(15, 16), (18, 16), (18, 21), (16, 21)])
    for leg in (far_hind, far_fore):
        for x, y in leg:
            cv.px(x, y, kur[0] if is_border4(leg, x, y) else kur[1])

    # Squat basalt boar bracing flat snout against upright stone disk at x=20
    boar_rump = mask_ellipse(7.5, 13.5, 3.6, 4.1)
    boar_torso = mask_ellipse(11.6, 13.0, 4.8, 4.9)
    boar_hump = mask_ellipse(12.4, 11.2, 4.1, 3.9)
    boar_head = mask_poly([(13, 9), (17, 10), (20, 13), (20, 17), (17, 18), (13, 16)])
    near_hind = mask_poly([(5, 15), (8, 16), (7, 22), (4, 22), (4, 19)])
    near_fore = mask_poly([(12, 15), (16, 15), (16, 22), (13, 22)])
    bristles = {(7, 8), (9, 7), (10, 7), (11, 6), (12, 7), (13, 6), (14, 7), (15, 8)}
    ear_tail = {(13, 8), (14, 8), (14, 9), (15, 9), (3, 12), (3, 13), (4, 12)}

    boar_main = (
        boar_rump | boar_torso | boar_hump | boar_head | near_hind | near_fore | bristles | ear_tail
    )

    for x, y in boar_main:
        if is_border4(boar_main, x, y):
            cv.px(x, y, kur[0])
        else:
            # 3/4 top-down basalt planes: broad lit top back/skull above chiseled flanks
            if y <= 9:
                cv.px(x, y, kur[5] if x <= 14 else kur[4])
            elif y <= 12:
                cv.px(x, y, kur[5] if (x <= 12 or (x >= 15 and y <= 11)) else kur[4])
            elif y <= 14:
                cv.px(x, y, kur[4] if x <= 9 else kur[3])
            elif y <= 16:
                cv.px(x, y, kur[3] if x <= 7 else kur[2])
            else:
                cv.px(x, y, kur[2] if y <= 19 else kur[1])

    # Chiseled basalt highlights, dorsal bristles, bracing snout crease, eye, and tusk
    for bx, by in [(9, 8), (11, 7), (13, 7), (10, 9), (11, 9), (12, 9), (6, 10), (7, 10)]:
        cv.px(bx, by, kur[6])
    cv.px(3, 12, kur[0])
    cv.px(4, 12, kur[4])

    # Swept ear and fierce brow/eye
    cv.px(14, 8, kur[6])
    cv.px(13, 9, kur[5])
    cv.px(14, 9, kur[1])
    cv.px(16, 11, kur[6])
    cv.px(17, 12, kur[5])
    cv.px(16, 12, kur[5])
    cv.px(16, 13, kur[0])
    cv.px(17, 13, kur[1])

    # Snout pressed forcefully flush against the stone disk
    cv.vline(20, 13, 17, kur[0])
    cv.vline(21, 13, 17, stn[1])
    cv.px(19, 13, kur[5])
    cv.px(19, 14, kur[4])
    cv.px(19, 15, kur[1])
    cv.px(19, 16, kur[3])
    cv.px(18, 13, kur[5])

    # Upward-curving carved tusk beside disk
    cv.px(17, 17, kur[5])
    cv.px(17, 16, kur[6])
    cv.px(18, 16, kur[7])
    cv.px(18, 15, kur[7])

    # Braced leg musculature & carved plinth-integrated hooves
    cv.px(8, 15, kur[1])
    cv.px(8, 16, kur[1])
    cv.px(7, 17, kur[1])
    cv.px(6, 16, kur[4])
    cv.vline(5, 18, 21, kur[3])
    cv.vline(6, 18, 21, kur[2])
    cv.hline(4, 7, 22, kur[0])
    cv.px(5, 21, kur[4])

    cv.vline(12, 15, 17, kur[1])
    cv.vline(14, 15, 20, kur[4])
    cv.vline(15, 16, 21, kur[3])
    cv.vline(13, 18, 21, kur[2])
    cv.hline(13, 16, 22, kur[0])
    cv.px(14, 21, kur[4])

    return cv.img


def draw_shift_bell_backpack():
    cv = PixelCanvas(32, 32)
    wod = C["wood"]
    ced = C["cedar"]
    cha = C["cha"]
    brk = C["brick"]
    stw = C["straw"]
    yel = C["yellow"]
    stl = C["steel"]
    ink = C["ink"]
    kur = C["kuro"]

    # Grounded contact shadows under splayed feet and frame base
    cv.rect(2, 29, 8, 30, wod[0])
    cv.hline(3, 7, 30, ink[0])
    cv.rect(23, 29, 29, 30, wod[0])
    cv.hline(24, 28, 30, ink[0])
    cv.hline(9, 22, 29, ink[0])
    cv.hline(10, 21, 28, wod[0])

    # Rear support struts for splayed standing stability
    rear_l = mask_poly([(8, 22), (10, 22), (11, 27), (9, 27)])
    rear_r = mask_poly([(21, 22), (23, 22), (22, 27), (20, 27)])
    for strut in (rear_l, rear_r):
        for x, y in strut:
            cv.px(x, y, wod[0] if is_border4(strut, x, y) else wod[1])

    # Side backpack shoulder carry loops peeking out behind wooden rails
    loop_l = mask_poly([(5, 9), (3, 11), (3, 18), (5, 20), (6, 19), (4, 17), (4, 12), (6, 10)])
    loop_r = mask_poly([(26, 9), (28, 11), (28, 18), (26, 20), (25, 19), (27, 17), (27, 12), (25, 10)])
    for x, y in loop_l:
        if is_border4(loop_l, x, y):
            cv.px(x, y, cha[0])
        else:
            cv.px(x, y, cha[4] if y <= 13 else cha[3])
    for x, y in loop_r:
        if is_border4(loop_r, x, y):
            cv.px(x, y, cha[0])
        else:
            cv.px(x, y, cha[2] if y <= 14 else cha[1])

    # Wooden pack frame horizontal crossbars (3/4 top planes visible)
    # Top crossbar (y=3..7)
    cv.rect(7, 3, 24, 7, wod[0])
    cv.hline(8, 16, 4, ced[5])
    cv.hline(17, 23, 4, wod[6])
    cv.hline(8, 18, 5, wod[5])
    cv.hline(19, 23, 5, wod[4])
    cv.hline(8, 17, 6, wod[3])
    cv.hline(18, 23, 6, wod[2])
    cv.px(11, 6, wod[4])
    cv.px(15, 5, ced[5])

    # Middle backing slat (y=9..12)
    cv.rect(7, 9, 24, 12, wod[0])
    cv.hline(8, 23, 10, wod[4])
    cv.hline(8, 23, 11, wod[2])

    # Lower wooden cradle shelf (y=21..25)
    cv.rect(6, 21, 25, 25, wod[0])
    cv.hline(7, 24, 22, wod[5])
    cv.hline(10, 20, 22, wod[1])
    cv.hline(7, 18, 23, wod[4])
    cv.hline(19, 24, 23, wod[3])
    cv.hline(7, 24, 24, wod[2])

    # Left upright wooden post (x=5..8, y=2..23) + 3/4 square top end-cap
    cv.rect(5, 2, 8, 23, wod[0])
    cv.px(6, 3, ced[6])
    cv.px(7, 3, ced[5])
    cv.px(6, 4, wod[6])
    cv.px(7, 4, wod[5])
    cv.hline(6, 7, 5, wod[2])
    cv.vline(6, 6, 22, wod[5])
    cv.vline(7, 6, 22, wod[3])
    cv.px(6, 9, wod[6])
    cv.px(6, 10, wod[6])
    cv.px(7, 16, wod[2])
    cv.px(6, 5, ced[5])

    # Right upright wooden post (x=23..26, y=2..23) + 3/4 square top end-cap
    cv.rect(23, 2, 26, 23, wod[0])
    cv.px(24, 3, ced[5])
    cv.px(25, 3, wod[6])
    cv.px(24, 4, wod[5])
    cv.px(25, 4, wod[4])
    cv.hline(24, 25, 5, wod[2])
    cv.vline(24, 6, 22, wod[4])
    cv.vline(25, 6, 22, wod[2])
    cv.px(24, 11, wod[5])
    cv.px(25, 17, wod[1])

    # Splayed wooden feet at bottom left and bottom right (y=23..29)
    foot_l = mask_poly([(5, 23), (8, 23), (6, 29), (2, 29), (2, 27)])
    for x, y in foot_l:
        if is_border4(foot_l, x, y):
            cv.px(x, y, wod[0])
        else:
            cv.px(x, y, wod[6] if (x + y <= 31) else (wod[4] if x <= 5 else wod[3]))
    cv.px(3, 27, ced[5])
    cv.px(4, 25, wod[6])
    cv.px(6, 23, ced[5])

    foot_r = mask_poly([(23, 23), (26, 23), (29, 27), (29, 29), (25, 29)])
    for x, y in foot_r:
        if is_border4(foot_r, x, y):
            cv.px(x, y, wod[0])
        else:
            cv.px(x, y, wod[4] if x <= 26 else wod[2])
    cv.px(24, 23, ced[4])
    cv.px(25, 25, wod[5])

    # Squat bronze bell crown loop tucked toward upper-back-right (x=19..24, y=5..10)
    crown = mask_ellipse(21.4, 7.8, 2.5, 2.3)
    for x, y in crown:
        if is_border4(crown, x, y):
            cv.px(x, y, stw[0])
        else:
            cv.px(x, y, yel[4] if (x + y <= 28) else stw[3])
    cv.px(21, 8, wod[1])
    cv.px(22, 8, stw[0])

    # Squat sideways bronze bell barrel receding from front mouth (14.2, 17.2) to crown (19.0, 9.4)
    bell_body = set()
    steps = 20
    for i in range(steps + 1):
        t = i / steps
        cx = 19.0 * (1 - t) + 14.4 * t
        cy = 9.4 * (1 - t) + 16.8 * t
        profile = math.sin(t * math.pi * 0.72)
        rx = 3.6 + 1.9 * profile
        ry = 3.3 + 1.7 * profile
        bell_body |= mask_ellipse(cx, cy, rx, ry, angle_deg=-14.0)

    for x, y in bell_body:
        if is_border4(bell_body, x, y):
            cv.px(x, y, stw[0])
        else:
            # Cylindrical top-left lighting across the sideways bronze bell dome
            dx, dy = x - 16.6, y - 13.0
            lit = dx * 0.52 + dy * 0.85
            rib = abs((dx * 0.55 - dy * 0.83) - 1.7) < 0.55
            if lit < -2.6:
                cv.px(x, y, stw[5] if rib else yel[4])
            elif lit < -1.1:
                cv.px(x, y, yel[4] if rib else stw[4])
            elif lit < 0.4:
                cv.px(x, y, yel[3] if (x + y) % 2 == 0 else stw[3])
            elif lit < 2.0:
                cv.px(x, y, stw[2] if not rib else yel[2])
            else:
                cv.px(x, y, stw[1])

    # Heavy oxblood leather straps clamping the bell sideways across the wooden frame
    strap1 = mask_poly([(9, 6), (12, 6), (24, 14), (24, 17), (22, 17), (9, 8)])
    strap2 = mask_poly([(6, 12), (11, 11), (22, 10), (25, 11), (25, 13), (21, 12), (11, 13), (6, 14)])
    straps = (strap1 | strap2) & (bell_body | mask_rect(5, 5, 26, 18))
    for x, y in straps:
        if is_border4(straps, x, y):
            cv.px(x, y, brk[0])
        else:
            cv.px(x, y, brk[5] if (x + y < 25) else (brk[4] if x < 19 else brk[3]))

    # Forged iron cinch buckle on the bell's visible 3/4 top barrel
    cv.rect(16, 9, 19, 12, stl[1])
    cv.hline(16, 18, 9, stl[6])
    cv.vline(16, 9, 11, stl[5])
    cv.hline(17, 19, 12, stl[3])
    cv.vline(19, 10, 12, stl[4])
    cv.px(17, 10, brk[2])
    cv.px(18, 11, stl[6])

    # Wide flared bronze bell rim & dark flared mouth facing forward (x=7..21, y=12..24)
    bell_rim = mask_ellipse(14.1, 18.1, 6.4, 5.7, angle_deg=-12.0)
    bell_mouth = mask_ellipse(13.9, 18.5, 4.3, 3.9, angle_deg=-12.0)

    for x, y in bell_rim:
        if is_border4(bell_rim, x, y):
            cv.px(x, y, stw[0])
        elif (x, y) not in bell_mouth:
            dx, dy = x - 14.1, y - 18.1
            lit = dx * 0.6 + dy * 0.8
            if is_border4(bell_rim - bell_mouth, x, y) and lit < 0.5:
                cv.px(x, y, stw[5] if lit < -2.0 else yel[4])
            elif lit < -2.2:
                cv.px(x, y, yel[4])
            elif lit < 0.2:
                cv.px(x, y, yel[3] if (x + y) % 2 == 0 else stw[3])
            elif lit < 2.5:
                cv.px(x, y, stw[2])
            else:
                cv.px(x, y, stw[1])
        else:
            # Deep dark forward-facing hollow mouth
            if is_border4(bell_mouth, x, y):
                if x >= 15 and y >= 20:
                    cv.px(x, y, stw[1])
                else:
                    cv.px(x, y, stw[0])
            else:
                cv.px(x, y, kur[0] if (x + y <= 32) else ink[0])

    # Gleaming bronze clapper resting inside the dark flared mouth
    cv.px(15, 17, stw[1])
    cv.px(14, 18, yel[1])
    cv.px(13, 19, yel[4])
    cv.px(14, 19, stw[5])
    cv.px(15, 19, yel[2])
    cv.px(13, 20, yel[3])
    cv.px(14, 20, yel[2])
    cv.px(15, 20, stw[1])
    cv.px(14, 21, stw[0])

    return cv.img


def make_helmet_dome_mask(cx, cy, r_width, h_top, ry_seat, angle_deg):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = set()
    for y in range(32):
        for x in range(32):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            ry = h_top if v <= 0 else ry_seat
            if (u / r_width) ** 2 + (v / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def draw_splayed_helmet_nest():
    cv = PixelCanvas(32, 32)
    stl = C["steel"]
    ibu = C["ibushi"]
    kur = C["kuro"]

    # Grounded contact shadow beneath the flat lowest brim
    shadow = {p for p in mask_ellipse(16.0, 26.3, 13.3, 4.1) if p[1] >= 28}
    for x, y in shadow:
        cv.px(x, y, kur[0] if (6 <= x <= 25 and y >= 29) else stl[0])

    # --- HELMET 1: Lowest broad-brimmed iron helmet, brim flat on the ground (0 deg) ---
    h1_brim = mask_ellipse(16.0, 25.2, 13.0, 4.0, angle_deg=0.0)
    h1_dome = make_helmet_dome_mask(16.0, 24.4, 7.0, 5.2, 2.2, angle_deg=0.0)
    h1_all = h1_brim | h1_dome

    for x, y in h1_brim:
        if is_border4(h1_brim, x, y):
            cv.px(x, y, stl[0])
        else:
            if y >= 27 and x <= 21:
                cv.px(x, y, stl[6] if x <= 12 else stl[5])
            elif x <= 11:
                cv.px(x, y, stl[5] if y <= 25 else stl[4])
            elif x <= 19:
                cv.px(x, y, stl[4] if y >= 26 else stl[3])
            else:
                cv.px(x, y, stl[2] if x <= 25 else stl[1])

    for x, y in h1_dome:
        if is_border4(h1_all, x, y):
            cv.px(x, y, stl[0])
        elif is_border4(h1_dome, x, y) and y >= 24:
            cv.px(x, y, stl[1] if x <= 15 else stl[0])
        else:
            cv.px(x, y, stl[5] if x <= 12 else (stl[4] if x <= 15 else (stl[3] if x <= 19 else stl[2])))

    # Rivets along the flat bottom brim
    for rx, ry, col in [
        (5, 25, stl[6]),
        (9, 27, stl[6]),
        (15, 28, stl[6]),
        (21, 27, stl[5]),
        (26, 25, stl[4]),
    ]:
        cv.px(rx, ry, col)

    # Deep cast shadow from Helmet 2 onto Helmet 1
    h2_cast = mask_ellipse(17.2, 21.8, 10.6, 3.2, angle_deg=9.0)
    for x, y in h2_cast & h1_all:
        if not is_border4(h1_all, x, y):
            cv.px(x, y, kur[1] if x >= 13 else stl[1])

    # --- HELMET 2: Middle broad-brimmed iron helmet, crookedly tilted right (+9 deg) ---
    h2_brim = mask_ellipse(17.3, 19.6, 12.0, 3.7, angle_deg=9.0)
    h2_dome = make_helmet_dome_mask(17.6, 18.8, 6.6, 5.5, 2.1, angle_deg=9.0)
    h2_all = h2_brim | h2_dome

    for x, y in h2_brim:
        if is_border4(h2_brim, x, y):
            cv.px(x, y, kur[0] if y >= 20 else ibu[0])
        else:
            if x <= 12:
                cv.px(x, y, ibu[6] if y <= 18 else ibu[5])
            elif x <= 20:
                cv.px(x, y, ibu[5] if y >= 21 else ibu[4])
            elif x <= 25:
                cv.px(x, y, ibu[3])
            else:
                cv.px(x, y, ibu[2])

    for x, y in h2_dome:
        if is_border4(h2_all, x, y):
            cv.px(x, y, ibu[0])
        elif is_border4(h2_dome, x, y) and y >= 18:
            cv.px(x, y, ibu[1] if x <= 17 else ibu[0])
        else:
            lit = (x - 17.6) * 0.75 + (y - 16.5) * 0.55
            if lit < -3.0:
                cv.px(x, y, ibu[6])
            elif lit < -0.5:
                cv.px(x, y, ibu[5])
            elif lit < 2.2:
                cv.px(x, y, ibu[4])
            else:
                cv.px(x, y, ibu[2])

    # Rivets along middle helmet brim
    for rx, ry, col in [
        (7, 18, ibu[7]),
        (12, 20, ibu[7]),
        (18, 22, ibu[6]),
        (23, 22, ibu[5]),
        (27, 21, ibu[4]),
    ]:
        cv.px(rx, ry, col)

    # Deep cast shadow from Helmet 3 onto Helmet 2's dome and left brim
    h3_cast = mask_ellipse(14.5, 13.0, 9.8, 3.6, angle_deg=-27.0)
    for x, y in h3_cast & h2_all:
        if not is_border4(h2_all, x, y):
            cv.px(x, y, kur[1] if y <= 16 else ibu[1])

    # --- HELMET 3: Top broad-brimmed iron helmet & crest tipped sharply left (-27 deg) ---
    h3_brim = mask_ellipse(13.8, 9.7, 11.5, 3.6, angle_deg=-27.0)
    h3_dome = make_helmet_dome_mask(13.5, 9.1, 6.3, 5.4, 2.0, angle_deg=-27.0)
    h3_crest = mask_poly(
        [(15, 4), (12, 2), (9, 1), (6, 3), (5, 6), (6, 9), (8, 10), (9, 7), (11, 5), (14, 5)]
    )
    h3_all = h3_brim | h3_dome | h3_crest

    a3 = math.radians(-27.0)
    ca3, sa3 = math.cos(a3), math.sin(a3)

    for x, y in h3_brim:
        if is_border4(h3_brim, x, y):
            cv.px(x, y, kur[0] if y >= 12 else stl[0])
        else:
            dx, dy = x - 13.8, y - 9.7
            u = dx * ca3 + dy * sa3
            v = -dx * sa3 + dy * ca3
            if u < -3.5:
                cv.px(x, y, stl[6] if v > 0.6 else stl[5])
            elif u < 3.5:
                cv.px(x, y, stl[5] if v > 1.0 else stl[4])
            elif u < 8.0:
                cv.px(x, y, stl[3] if v < 0 else stl[4])
            else:
                cv.px(x, y, stl[2])

    for x, y in h3_dome:
        if is_border4(h3_all, x, y):
            cv.px(x, y, stl[0])
        elif is_border4(h3_dome, x, y) and (x, y) in h3_brim:
            dx, dy = x - 13.5, y - 9.1
            v = -dx * sa3 + dy * ca3
            if v > 0.4:
                cv.px(x, y, stl[1] if x <= 14 else stl[0])
            else:
                cv.px(x, y, stl[4])
        else:
            lit = (x - 12.2) * 0.68 + (y - 6.8) * 0.73
            if lit < -2.4:
                cv.px(x, y, stl[6])
            elif lit < 0.0:
                cv.px(x, y, stl[5])
            elif lit < 2.4:
                cv.px(x, y, stl[4])
            elif lit < 4.4:
                cv.px(x, y, stl[3])
            else:
                cv.px(x, y, stl[2])

    # Raised forged-iron comb crest tipped sharply left
    for x, y in h3_crest:
        if is_border4(h3_all, x, y):
            cv.px(x, y, stl[0])
        elif is_border4(h3_crest, x, y) and (x, y) in h3_dome:
            cv.px(x, y, stl[1] if x >= 9 else stl[2])
        else:
            if (x - 1, y) not in h3_crest or (x, y - 1) not in h3_crest:
                cv.px(x, y, stl[6])
            else:
                cv.px(x, y, stl[5] if (x + y <= 14) else stl[4])

    # Crisp specular bevel & rivets on the sharply left-tipped crest and top brim
    for cx_p, cy_p in [(10, 2), (9, 2), (8, 3), (7, 4), (6, 6)]:
        cv.px(cx_p, cy_p, stl[6])
    cv.px(11, 3, stl[5])
    cv.px(8, 5, stl[3])
    cv.px(7, 7, stl[3])

    for rx, ry, col in [
        (5, 14, stl[6]),
        (9, 13, stl[6]),
        (15, 11, stl[5]),
        (20, 8, stl[5]),
        (23, 6, stl[4]),
    ]:
        cv.px(rx, ry, col)

    return cv.img


def validate_sprite(sprite_id, img):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: image size must be (32, 32), got {img.size}")

    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-basalt-boar-statue": draw_basalt_boar_statue(),
        "fa-shift-bell-backpack": draw_shift_bell_backpack(),
        "fa-splayed-helmet-nest": draw_splayed_helmet_nest(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()