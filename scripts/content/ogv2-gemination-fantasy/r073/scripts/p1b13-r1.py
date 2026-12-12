import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def draw_bottle_in_collar(img, cx):
    bl = PAL["blue"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    cd = PAL["cedar"]
    st = PAL["straw"]

    # Cork stopper (y=2..4)
    hline(img, cx - 1, cx + 1, 2, cd[0])
    put(img, cx - 2, 3, cd[0])
    put(img, cx - 1, 3, cd[6])
    put(img, cx, 3, cd[5])
    put(img, cx + 1, 3, cd[3])
    put(img, cx + 2, 3, cd[0])
    put(img, cx - 1, 4, cd[4])
    put(img, cx, 4, cd[3])
    put(img, cx + 1, 4, cd[2])

    # Bottle mouth / flared rim (3/4 ellipse, y=4..5)
    put(img, cx - 2, 4, bl[0])
    put(img, cx + 2, 4, bl[0])
    put(img, cx - 3, 5, bl[0])
    put(img, cx - 2, 5, gl[6])
    put(img, cx - 1, 5, bl[5])
    put(img, cx, 5, bl[4])
    put(img, cx + 1, 5, bl[3])
    put(img, cx + 2, 5, bl[2])
    put(img, cx + 3, 5, bl[0])

    # Narrow bottle neck (y=6..7)
    put(img, cx - 2, 6, bl[0])
    put(img, cx - 1, 6, bl[4])
    put(img, cx, 6, bl[3])
    put(img, cx + 1, 6, bl[1])
    put(img, cx + 2, 6, bl[0])

    put(img, cx - 3, 7, bl[0])
    put(img, cx - 2, 7, bl[4])
    put(img, cx - 1, 7, bl[3])
    put(img, cx, 7, bl[2])
    put(img, cx + 1, 7, bl[2])
    put(img, cx + 2, 7, bl[1])
    put(img, cx + 3, 7, bl[0])

    # Round blue glass globe (y=8..17)
    for y in range(8, 18):
        half_w = 4 if y == 8 else 5
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if dx == -half_w or dx == half_w:
                put(img, x, y, bl[0])
                continue
            if y == 8 and (dx == -3 or dx == 3):
                put(img, x, y, bl[4] if dx < 0 else bl[1])
                continue

            dist = math.hypot(dx + 1.8, (y - 10.2) * 1.05)
            if dist < 1.25:
                col = cw[5]
            elif dist < 2.05:
                col = gl[6]
            elif dist < 3.1:
                col = bl[5]
            elif dist < 4.5:
                col = bl[4]
            elif dist < 5.9:
                col = bl[3]
            elif dist < 7.1:
                col = bl[2]
            else:
                col = bl[1]

            # Hollow translucent blue glass internal bounce reflection
            if dx in (2, 3) and y in (13, 14, 15):
                col = gl[4] if (dx == 2 and y in (14, 15)) else gl[3]
            elif dx == 1 and y == 15:
                col = gl[3]

            put(img, x, y, col)

    # Braided straw collar hugging the round belly in 3/4 view (y=15..22)
    collar_top = {-5: 15, -4: 16, -3: 16, -2: 17, -1: 17, 0: 17, 1: 17, 2: 17, 3: 16, 4: 16, 5: 15}
    collar_bot = {-5: 20, -4: 21, -3: 22, -2: 22, -1: 22, 0: 22, 1: 22, 2: 22, 3: 22, 4: 21, 5: 20}

    for dx in range(-5, 6):
        x = cx + dx
        yt = collar_top[dx]
        yb = collar_bot[dx]
        for y in range(yt, yb + 1):
            if dx in (-5, 5) or y == yb:
                col = st[0]
            elif y == yt:
                if dx <= -2:
                    col = st[5]
                elif dx <= 1:
                    col = st[4]
                else:
                    col = st[2]
            else:
                weave = (dx + y) % 2
                band = (y == yt + 2)
                if dx <= -2:
                    col = st[3] if band else (st[5] if weave == 0 else st[4])
                elif dx <= 1:
                    col = st[2] if band else (st[4] if weave == 0 else st[3])
                else:
                    col = st[1] if band else (st[2] if weave == 0 else st[1])
            put(img, x, y, col)


def build_glass_bottle_skid():
    # 48x32: Three round blue glass bottles shoulder to shoulder in straw collars
    # on a low timber sled whose upturned runners project past the front (left).
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    asp = PAL["asphalt"]
    stl = PAL["steel"]

    # Soft opaque ground contact shadow
    hline(img, 8, 45, 30, asp[1])
    hline(img, 10, 43, 30, asp[0])
    put(img, 46, 30, asp[1])
    put(img, 6, 29, asp[1])
    put(img, 7, 29, asp[0])

    # Far timber runner (back edge + upturned horn projecting past x=9 out to x=3)
    hline(img, 9, 45, 15, wd[0])
    hline(img, 9, 44, 16, wd[5])
    put(img, 45, 16, wd[0])
    hline(img, 9, 44, 17, wd[3])
    put(img, 45, 17, wd[0])

    far_horn = {
        3: [11, 13],
        4: [10, 14],
        5: [10, 15],
        6: [11, 16],
        7: [13, 17],
        8: [14, 18],
        9: [15, 18],
    }
    for x, (yt, yb) in far_horn.items():
        if x == 3:
            vline(img, x, yt, yb, wd[0])
            continue
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                col = wd[0]
            elif y == yt + 1:
                col = wd[6] if x <= 6 else wd[5]
            elif y == yt + 2:
                col = wd[5] if x <= 6 else wd[4]
            else:
                col = wd[2]
            put(img, x, y, col)

    # Front nose cross-tie beam joining the two runners at x=8..9
    vline(img, 7, 17, 23, wd[0])
    put(img, 8, 17, wd[0])
    put(img, 8, 18, wd[5])
    put(img, 8, 19, wd[5])
    put(img, 8, 20, wd[4])
    put(img, 8, 21, wd[4])
    put(img, 8, 22, wd[3])
    put(img, 8, 23, wd[1])

    # Low timber sled deck top plane (y=17..23) + front plank apron (y=24)
    plank_seams = {13, 18, 23, 28, 33, 38, 42}
    for x in range(9, 46):
        if x == 45:
            vline(img, x, 17, 24, wd[0])
            continue
        put(img, x, 17, wd[1])
        is_seam = x in plank_seams
        for y in range(18, 24):
            if is_seam:
                col = wd[1]
            else:
                if y >= 22:
                    col = wd[5] if x < 39 else wd[4]
                elif y >= 20:
                    col = wd[4] if x < 41 else wd[3]
                else:
                    col = wd[3]
                if (x * 3 + y) % 11 == 0 and y >= 19:
                    col = wd[5]
            put(img, x, y, col)
        # Deck front plank end-grain thickness at y=24
        if is_seam:
            put(img, x, 24, wd[1])
        elif (x - 1) in plank_seams or x == 9:
            put(img, x, 24, wd[5])
        else:
            put(img, x, 24, wd[3] if x < 38 else wd[2])

    # Ambient shadow on deck immediately beneath the 3 straw collars
    for cx in (16, 27, 38):
        hline(img, cx - 5, cx + 5, 22, wd[1])
        hline(img, cx - 4, cx + 4, 23, wd[2])

    # Three round blue glass bottles shoulder to shoulder (cx = 16, 27, 38)
    for cx in (16, 27, 38):
        draw_bottle_in_collar(img, cx)

    # Foreground timber runner + upturned front horn projecting out to x=2
    for x in range(10, 46):
        if x == 45:
            vline(img, x, 25, 29, wd[0])
            continue
        put(img, x, 25, wd[5] if x < 39 else wd[4])
        put(img, x, 26, wd[4] if x < 36 else wd[3])
        put(img, x, 27, wd[3] if x < 31 else wd[2])
        put(img, x, 28, wd[2] if x < 26 else wd[1])
        put(img, x, 29, wd[0])
        if x in (14, 25, 36):
            put(img, x, 26, wd[5])
            put(img, x + 1, 26, wd[5])

    # Iron bolt heads fastening runner to cross-bearers
    for bx in (16, 27, 38):
        put(img, bx, 26, stl[4])
        put(img, bx, 27, stl[1])

    near_horn = {
        2: [17, 20],
        3: [16, 22],
        4: [17, 24],
        5: [19, 26],
        6: [21, 27],
        7: [22, 28],
        8: [23, 29],
        9: [24, 29],
    }
    for x, (yt, yb) in near_horn.items():
        if x == 2:
            vline(img, x, yt, yb, wd[0])
            continue
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                col = wd[0] if not (x == 9 and y == yt) else wd[1]
            elif y == yt + 1:
                col = wd[6] if x <= 6 else wd[5]
            elif y == yt + 2:
                col = wd[5] if x <= 6 else wd[4]
            elif y == yb - 1:
                col = wd[1] if x <= 8 else wd[2]
            else:
                col = wd[3] if y <= yt + 3 else wd[2]
            put(img, x, y, col)

    return img


def build_cork_slab_stool():
    # 32x32: A thick honey-colored cork seat spans two short blue trestles,
    # with three uneven bark layers exposed along its deep front edge.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asp = PAL["asphalt"]
    bl = PAL["blue"]
    fw = PAL["floorwood"]
    orng = PAL["orange"]
    yl = PAL["yellow"]

    # Soft opaque ground contact shadows under both short trestles
    hline(img, 8, 12, 26, asp[1])
    hline(img, 8, 11, 27, asp[0])
    hline(img, 3, 9, 28, asp[1])
    hline(img, 4, 8, 28, asp[0])
    hline(img, 4, 8, 29, asp[1])
    hline(img, 5, 7, 29, asp[0])

    hline(img, 19, 23, 26, asp[1])
    hline(img, 20, 23, 27, asp[0])
    hline(img, 22, 28, 28, asp[1])
    hline(img, 23, 27, 28, asp[0])
    hline(img, 23, 27, 29, asp[1])
    hline(img, 24, 26, 29, asp[0])

    # Left short blue trestle (3D rear leg + cross-stretcher + splayed front leg)
    for y in range(20, 27):
        rx = 8 if y <= 22 else 9
        put(img, rx, y, bl[0])
        put(img, rx + 1, y, bl[0] if y == 26 else bl[2])
        put(img, rx + 2, y, bl[0] if y == 26 else bl[1])
        put(img, rx + 3, y, bl[0])

    hline(img, 7, 9, 23, bl[0])
    hline(img, 6, 9, 24, bl[4])
    hline(img, 6, 9, 25, bl[2])
    hline(img, 7, 9, 26, bl[0])

    for y in range(20, 29):
        fx = 5 if y <= 25 else 4
        put(img, fx, y, bl[0])
        if y == 28:
            put(img, fx + 1, y, bl[0])
            put(img, fx + 2, y, bl[0])
        else:
            put(img, fx + 1, y, bl[4])
            put(img, fx + 2, y, bl[3])
        put(img, fx + 3, y, bl[0])
    put(img, 6, 24, bl[5])

    # Right short blue trestle (3D rear leg + cross-stretcher + splayed front leg)
    for y in range(20, 27):
        rx = 20 if y <= 22 else 19
        put(img, rx, y, bl[0])
        put(img, rx + 1, y, bl[0] if y == 26 else bl[2])
        put(img, rx + 2, y, bl[0] if y == 26 else bl[1])
        put(img, rx + 3, y, bl[0])

    hline(img, 22, 24, 23, bl[0])
    hline(img, 22, 25, 24, bl[3])
    hline(img, 22, 25, 25, bl[1])
    hline(img, 22, 24, 26, bl[0])

    for y in range(20, 29):
        fx = 23 if y <= 25 else 24
        put(img, fx, y, bl[0])
        if y == 28:
            put(img, fx + 1, y, bl[0])
            put(img, fx + 2, y, bl[0])
        else:
            put(img, fx + 1, y, bl[3])
            put(img, fx + 2, y, bl[2])
        put(img, fx + 3, y, bl[0])
    put(img, 24, 24, bl[4])

    # Thick honey-colored cork seat top plane (x=2..29, y=3..10)
    for x in range(4, 28):
        top_y = 4 if x in (19, 20) else 3
        put(img, x, top_y, fw[0])
        if top_y == 3:
            put(img, x, 4, orng[5] if x < 18 else orng[4])
    put(img, 3, 4, fw[0])
    put(img, 28, 4, fw[0])

    for y in range(5, 11):
        put(img, 2, y, fw[0])
        put(img, 29, y, fw[0])
        for x in range(3, 29):
            s = x + y
            if s < 17:
                col = yl[4] if (x + y) % 5 == 0 else orng[4]
            elif s < 26:
                col = fw[5] if (x * 2 + y) % 3 != 0 else yl[3]
            else:
                col = fw[4]
            put(img, x, y, col)

    # Characteristic cork pores / lenticels across top plane
    pores = [
        (6, 5), (7, 5), (12, 6), (16, 5), (22, 6), (23, 6),
        (5, 8), (10, 8), (11, 8), (15, 7), (19, 9), (20, 9),
        (25, 8), (8, 9), (14, 9), (26, 9),
    ]
    for px, py in pores:
        put(img, px, py, fw[3] if px < 18 else fw[2])
        if px + 1 < 28 and (px + py) % 2 == 0:
            put(img, px, py - 1, orng[5] if px < 18 else fw[5])

    # Deep front edge with THREE uneven bark layers exposed (y=10..21)
    # Arrays indexed across x = 3..28 (26 columns)
    bevel_y = [10, 10, 10, 10, 10, 10, 11, 11, 10, 10, 10, 10, 10, 10, 10, 11, 10, 10, 10, 11, 10, 10, 10, 10, 10, 10]
    seam1_y = [13, 13, 14, 14, 14, 13, 14, 14, 13, 13, 14, 14, 14, 13, 13, 14, 14, 13, 13, 14, 14, 14, 13, 13, 14, 14]
    seam2_y = [16, 17, 17, 18, 17, 16, 17, 17, 16, 17, 17, 18, 17, 16, 16, 17, 17, 16, 17, 18, 17, 17, 16, 17, 17, 17]
    bot_y   = [20, 20, 20, 21, 21, 20, 20, 20, 20, 20, 21, 21, 20, 20, 20, 20, 21, 20, 20, 21, 21, 20, 20, 20, 20, 20]

    vline(img, 2, 10, 19, fw[0])
    vline(img, 29, 10, 19, fw[0])

    for i, x in enumerate(range(3, 29)):
        by = bevel_y[i]
        s1 = seam1_y[i]
        s2 = seam2_y[i]
        bt = bot_y[i]

        # Front bevel catchlight between top plane and bark edge
        if by == 11:
            put(img, x, 10, fw[5] if x < 20 else fw[4])
        put(img, x, by, orng[5] if x < 14 else (orng[4] if x < 23 else fw[5]))

        # Bark Layer 1: bright golden-honey inner cork layer
        for y in range(by + 1, s1):
            if x < 13:
                col = orng[4] if (x + y) % 4 != 0 else yl[3]
            elif x < 22:
                col = fw[5] if (x + y) % 3 != 0 else fw[4]
            else:
                col = fw[4]
            if x in (8, 17, 24) and y == s1 - 1:
                col = fw[3]
            put(img, x, y, col)

        # Uneven Seam 1
        put(img, x, s1, fw[2] if x < 7 else fw[1])

        # Bark Layer 2: mid-amber rugged cork-bark layer
        for y in range(s1 + 1, s2):
            if x in (6, 13, 19, 25):
                col = fw[2] if x < 15 else fw[1]
            elif x < 12:
                col = orng[3] if y == s1 + 1 else fw[4]
            elif x < 21:
                col = fw[4] if y == s1 + 1 else fw[3]
            else:
                col = fw[3] if y == s1 + 1 else fw[2]
            put(img, x, y, col)

        # Uneven Seam 2
        put(img, x, s2, fw[1] if x < 18 else fw[0])

        # Bark Layer 3: craggy deep-honey outer virgin bark layer
        for y in range(s2 + 1, bt):
            if x in (5, 10, 16, 22, 27):
                col = fw[1] if x < 20 else fw[0]
            elif x < 12:
                col = fw[3] if y == s2 + 1 else fw[2]
            elif x < 21:
                col = fw[2]
            else:
                col = fw[2] if y == s2 + 1 else fw[1]
            put(img, x, y, col)

        # Slab bottom outline
        put(img, x, bt, fw[0])

        # 1px cast shadow from cork slab overhang onto blue trestles directly below
        for ty in (bt + 1, bt + 2):
            px_col = img.getpixel((x, ty))
            if px_col[3] == 255 and px_col != bl[0]:
                put(img, x, ty, bl[1] if ty == bt + 1 else bl[2])

    return img


def build_stranded_bathyscope():
    # 48x32: A shallow blue wooden sled rests on the sand with a single broad
    # glass viewing pane set into its belly and a raised handgrip across its blunt nose.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    st = PAL["straw"]
    cr = PAL["cream"]
    so = PAL["soil"]
    stn = PAL["stone"]
    bl = PAL["blue"]
    gl = PAL["glass"]
    tl = PAL["teal"]
    stl = PAL["steel"]
    wd = PAL["wood"]
    cd = PAL["cedar"]

    # 1. Sculpted harbor sand bed cradling the stranded sled (x=2..46, y=16..30)
    for x in range(2, 47):
        if x < 5:
            yt = 22 + (5 - x) // 2
            yb = 26 + (x - 2)
        elif x < 39:
            yt = 21
            wave = int(round(math.sin(x * 0.32) * 0.8))
            yb = 29 + (1 if 13 <= x <= 35 and wave >= 0 else 0)
        else:
            # Pushed-up sand berm around the blunt right nose
            yt = 16 + max(0, (x - 42))
            yb = 29 - max(0, (x - 41))

        if yt >= yb:
            continue

        for y in range(yt, yb + 1):
            if x == 2 or x == 46 or y == yt or y == yb:
                col = st[0]
            elif y == yb - 1 and x > 14:
                col = st[2] if x < 36 else st[1]
            else:
                ripple = ((x + y * 2) % 7 == 0)
                if x >= 40 and y <= yt + 3:
                    col = cr[5] if y <= yt + 2 else st[5]
                elif y <= yt + 2 and x < 18:
                    col = cr[5] if ripple else st[5]
                elif y <= 26 and x < 34:
                    col = cr[4] if ripple else st[4]
                else:
                    col = st[3] if x < 38 else st[2]
            put(img, x, y, col)

    # Soft ground edge shadow & pebbles on the sand bed
    hline(img, 14, 36, 30, so[0])
    for px, py, pc in [(7, 27, st[2]), (16, 28, stn[3]), (29, 28, st[2]), (43, 24, st[2]), (44, 20, cr[4])]:
        put(img, px, py, pc)

    # Contact shadow on the sand directly beneath the blue sled hull & blunt nose
    for x in range(5, 44):
        hull_bot = 25 if x <= 36 else max(21, 25 - (x - 36))
        put(img, x, hull_bot + 1, st[0])
        if x >= 10:
            put(img, x, hull_bot + 2, st[1] if x < 40 else st[0])
    put(img, 44, 19, st[1])
    put(img, 44, 20, st[0])

    # 2. Shallow blue wooden sled hull & gunwales (x=4..43, y=6..25)
    for x in range(4, 44):
        if x <= 37:
            yt = 6 if x >= 6 else 7
            y_rim = 20
            yb = 25 if x >= 6 else 24
        elif x <= 39:
            yt = 6
            y_rim = 19
            yb = 24
        elif x <= 41:
            yt = 6 if x == 40 else 7
            y_rim = 19 if x == 40 else 18
            yb = 23 if x == 40 else 22
        else:
            # Wide blunt bow edge (x=42..43)
            yt = 7 if x == 42 else 8
            y_rim = 18
            yb = 21 if x == 42 else 20

        for y in range(yt, yb + 1):
            if x == 4 or x == 43 or y == yt or y == yb:
                put(img, x, y, bl[0])
                continue

            if y <= y_rim:
                # Top deck plane (stern deck, side gunwales, and blunt nose deck)
                if x == 5 and y < y_rim:
                    col = bl[5]
                elif y == yt + 1 and x < 34:
                    col = bl[5] if x < 24 else bl[4]
                elif x >= 34:
                    if y in (11, 15):
                        col = bl[2]
                    elif x >= 41:
                        col = bl[3] if y < 14 else bl[2]
                    else:
                        col = bl[4] if (x + y) < 51 else bl[3]
                else:
                    col = bl[5] if (x < 9 and y == 13) is False and (x < 7 and y < 15) else bl[4]
                    if x < 9 and y == 13:
                        col = bl[2]
                put(img, x, y, col)
            else:
                # Front (South) face of the shallow wooden sled & upturned runner
                dy = y - y_rim
                height_front = yb - y_rim
                if dy == 1:
                    col = bl[3] if x < 32 else bl[2]
                elif dy == 2 and height_front >= 4:
                    col = bl[1]  # Horizontal hull plank seam
                elif y == yb - 1:
                    col = bl[1]  # Bottom wooden runner shoe
                else:
                    col = bl[2]
                put(img, x, y, col)

    # Hull plank rivets along front side
    for rx in (8, 16, 24, 32):
        put(img, rx, 21, bl[4])
        put(img, rx, 23, bl[3])

    # Recessed shallow interior belly (x=9..33, y=8..18)
    hline(img, 9, 33, 8, bl[1])
    for x in range(9, 34):
        put(img, x, 9, bl[2] if x < 16 else bl[3])
    vline(img, 9, 8, 18, bl[1])
    vline(img, 33, 9, 18, bl[3])
    hline(img, 9, 33, 19, bl[5])

    # 3. Single broad glass viewing pane set into the belly (x=10..32, y=10..18)
    # Recessed steel bezel frame
    hline(img, 10, 32, 10, stl[1])
    vline(img, 10, 10, 18, stl[1])
    hline(img, 11, 32, 18, stl[4])
    vline(img, 32, 11, 18, stl[4])
    for bx, by in [(10, 10), (21, 10), (32, 10), (10, 18), (21, 18), (32, 18)]:
        put(img, bx, by, stl[5])

    # Broad marine glass pane (21x7 px: x=11..31, y=11..17)
    for y in range(11, 18):
        for x in range(11, 32):
            if y == 11 or x == 11:
                col = gl[0] if (x == 11 and y == 11) or x < 18 else gl[1]
            else:
                v = (x - 11) + (y - 11) * 2
                if v < 10:
                    col = gl[2]
                elif v < 21:
                    col = gl[3]
                elif v < 28:
                    col = tl[2]
                else:
                    col = gl[4]

                # Crisp diagonal flat-glass specular reflection streaks
                diag = x - y
                if diag in (5, 6):
                    col = gl[6] if diag == 5 else gl[5]
                elif diag == 4 or diag == 9:
                    col = gl[5]
                elif diag == -2 and y >= 15:
                    col = gl[4]
            put(img, x, y, col)

    # 4. Raised handgrip across its blunt nose (stanchions + elevated crossbar + cast shadow)
    # Cast shadow on the blue nose deck under/beside the raised handle
    for y in range(7, 19):
        put(img, 39, y, bl[1])
        if 8 <= y <= 17:
            put(img, 40, y, bl[2])
    put(img, 39, 7, bl[0])
    put(img, 39, 18, bl[0])

    # Far & near steel stanchion bases bolted to the blunt nose rails
    fill_rect(img, 36, 6, 38, 7, stl[0])
    put(img, 37, 6, stl[4])
    put(img, 37, 7, stl[3])

    fill_rect(img, 36, 17, 38, 20, stl[0])
    put(img, 37, 17, stl[4])
    put(img, 37, 18, stl[5])
    put(img, 37, 19, stl[3])

    # Raised wooden crossbar grip spanning across the blunt nose (y=3..16, elevated 3px)
    vline(img, 35, 4, 15, wd[0])
    vline(img, 38, 4, 15, wd[0])
    hline(img, 36, 37, 3, wd[0])
    hline(img, 36, 37, 16, wd[0])
    for y in range(4, 16):
        put(img, 36, y, cd[6] if y < 11 else cd[5])
        put(img, 37, y, cd[4] if y < 11 else cd[3])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-glass-bottle-skid", (48, 32), build_glass_bottle_skid()),
        ("fa-harbor-cork-slab-stool", (32, 32), build_cork_slab_stool()),
        ("fa-harbor-stranded-bathyscope", (48, 32), build_stranded_bathyscope()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()