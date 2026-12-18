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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {rgba[:3] for ramp in RAMPS.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_upright_green_bottle(img, x0, top_y, bottom_y, right_shaded=False):
    g = RAMPS["green"]
    s = RAMPS["straw"]

    # Cork stopper (2px interior + 1px straw[0] outline)
    put_px(img, x0 + 2, top_y, s[0])
    put_px(img, x0 + 3, top_y, s[0])
    put_px(img, x0 + 1, top_y + 1, s[0])
    put_px(img, x0 + 2, top_y + 1, s[3] if right_shaded else s[4])
    put_px(img, x0 + 3, top_y + 1, s[1] if right_shaded else s[2])
    put_px(img, x0 + 4, top_y + 1, s[0])

    # Bottle collar lip
    lip_y = top_y + 2
    put_px(img, x0 + 1, lip_y, g[0])
    put_px(img, x0 + 2, lip_y, g[5])
    put_px(img, x0 + 3, lip_y, g[3])
    put_px(img, x0 + 4, lip_y, g[0])

    # Narrow upright neck (3 rows)
    for ny in range(top_y + 3, top_y + 6):
        put_px(img, x0 + 1, ny, g[0])
        put_px(img, x0 + 2, ny, g[3] if right_shaded else g[4])
        put_px(img, x0 + 3, ny, g[1] if right_shaded else g[2])
        put_px(img, x0 + 4, ny, g[0])

    # Rounded bottle shoulder widening from 4px to 6px
    sh_y = top_y + 6
    put_px(img, x0, sh_y, g[0])
    put_px(img, x0 + 1, sh_y, g[5])
    put_px(img, x0 + 2, sh_y, g[3])
    put_px(img, x0 + 3, sh_y, g[2])
    put_px(img, x0 + 4, sh_y, g[1])
    put_px(img, x0 + 5, sh_y, g[0])

    # Cylindrical dark green body
    for by in range(top_y + 7, bottom_y + 1):
        put_px(img, x0, by, g[0])
        glint = g[5] if by <= top_y + 10 and not right_shaded else g[4]
        put_px(img, x0 + 1, by, glint)
        put_px(img, x0 + 2, by, g[3])
        put_px(img, x0 + 3, by, g[2])
        put_px(img, x0 + 4, by, g[1])
        put_px(img, x0 + 5, by, g[0])


def draw_ice_cube(img, x, y, w, h, bright=True):
    gl = RAMPS["glass"]
    cw = RAMPS["coolwhite"]
    for dy in range(h):
        for dx in range(w):
            px, py = x + dx, y + dy
            if dx == 0 and dy == 0:
                col = cw[5] if bright else gl[6]
            elif dy == 0:
                col = gl[6] if bright else gl[5]
            elif dx == 0:
                col = gl[5]
            elif dx == w - 1 or dy == h - 1:
                col = gl[3] if bright else gl[2]
            else:
                col = gl[4]
            put_px(img, px, py, col)


def draw_pirate_bottle_ice_tub():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = RAMPS["wood"]
    st = RAMPS["steel"]
    gl = RAMPS["glass"]
    cw = RAMPS["coolwhite"]
    sr = RAMPS["straw"]
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]

    # Symmetrical half-profiles for x = 4..27 (idx = 0 at center 15/16, 11 at outer 4/27)
    rim_top = [11, 11, 11, 11, 12, 12, 12, 13, 13, 14, 14, 15]
    rim_bot = [19, 19, 19, 19, 18, 18, 18, 17, 17, 16, 16, 16]
    tub_bot = [29, 29, 29, 29, 28, 28, 28, 27, 26, 25, 22, 18]

    # 1. Soft opaque contact shadow under round wooden tub
    for x in range(10, 22):
        put_px(img, x, 30, ink[0] if 12 <= x <= 19 else pav[0])
    for x in [8, 9, 10, 11, 20, 21, 22, 23]:
        put_px(img, x, 29, ink[0] if 9 <= x <= 22 else pav[0])
    put_px(img, 7, 28, pav[0])
    put_px(img, 24, 28, pav[0])

    # 2. Drooping rope side handles on iron brackets (low on sides, never horn-like)
    # Left handle (lit)
    left_rope = [
        (3, 17, sr[0]),
        (2, 18, sr[0]), (3, 18, sr[4]),
        (1, 19, sr[0]), (2, 19, sr[4]), (3, 19, sr[1]),
        (1, 20, sr[0]), (2, 20, sr[3]), (3, 20, sr[0]),
        (1, 21, sr[0]), (2, 21, sr[2]), (3, 21, sr[3]), (4, 21, sr[2]),
        (2, 22, sr[0]), (3, 22, sr[0]), (4, 22, sr[0]),
    ]
    for rx, ry, rc in left_rope:
        put_px(img, rx, ry, rc)

    # Right handle (shadowed)
    right_rope = [
        (28, 17, sr[0]),
        (29, 18, sr[0]), (28, 18, sr[2]),
        (30, 19, sr[0]), (29, 19, sr[2]), (28, 19, sr[0]),
        (30, 20, sr[0]), (29, 20, sr[1]), (28, 20, sr[0]),
        (30, 21, sr[0]), (29, 21, sr[1]), (28, 21, sr[2]), (27, 21, sr[1]),
        (29, 22, sr[0]), (28, 22, sr[0]), (27, 22, sr[0]),
    ]
    for rx, ry, rc in right_rope:
        put_px(img, rx, ry, rc)

    # 3. Tub back rim, dark interior cavity, and front wooden stave body
    stave_seams = {8, 12, 16, 20, 23}
    for x in range(4, 28):
        idx = (15 - x) if x <= 15 else (x - 16)
        rt = rim_top[idx]
        rb = rim_bot[idx]
        tb = tub_bot[idx]

        # Base cylindrical wood tone from top-left light
        if x <= 6:
            w_col = w[3]
            w_seam = w[1]
        elif x <= 12:
            w_col = w[5]
            w_seam = w[3]
        elif x <= 16:
            w_col = w[4]
            w_seam = w[2]
        elif x <= 20:
            w_col = w[3]
            w_seam = w[1]
        elif x <= 24:
            w_col = w[2]
            w_seam = w[1]
        else:
            w_col = w[1]
            w_seam = w[0]

        # Back rim & inner tub cavity
        put_px(img, x, rt, w[0])
        if rt + 1 <= rb:
            rim_shade = w[6] if 7 <= x <= 13 else (w[5] if x <= 18 else w[3])
            put_px(img, x, rt + 1, rim_shade)
        for y in range(rt + 2, rb):
            put_px(img, x, y, gl[1])

        # Front wooden wall below rim_bot
        for y in range(rb + 1, tb):
            col = w_seam if x in stave_seams else w_col
            if (x - 1) in stave_seams and x <= 17:
                col = w[6] if x <= 13 else w[5]
            put_px(img, x, y, col)

        # Tapered outer side outlines and bottom outline
        if idx == 11:
            for y in range(rt, tb + 1):
                put_px(img, x, y, w[0])
        elif idx == 10:
            for y in range(19, tb + 1):
                put_px(img, x, y, w[0])
        elif idx == 9:
            for y in range(23, tb + 1):
                put_px(img, x, y, w[0])
        else:
            put_px(img, x, tb, w[0])

    # 4. Two riveted iron hoops wrapping around the round wooden tub
    for x in range(5, 27):
        idx = (15 - x) if x <= 15 else (x - 16)
        rb = rim_bot[idx]
        tb = tub_bot[idx]

        if x <= 7:
            s_hi, s_lo = st[3], st[1]
        elif x <= 13:
            s_hi, s_lo = st[5], st[2]
        elif x <= 18:
            s_hi, s_lo = st[4], st[1]
        elif x <= 22:
            s_hi, s_lo = st[3], st[1]
        else:
            s_hi, s_lo = st[2], st[0]

        # Upper iron hoop
        h1 = rb + 2
        if h1 + 1 < tb:
            if x in (5, 26):
                put_px(img, x, h1, st[0])
                put_px(img, x, h1 + 1, st[0])
            else:
                put_px(img, x, h1, st[6] if x in (10, 19) else s_hi)
                put_px(img, x, h1 + 1, s_lo)

        # Lower iron hoop
        if 6 <= x <= 25:
            h2 = tb - 3
            if h2 > h1 + 2:
                if x in (6, 25):
                    put_px(img, x, h2, st[0])
                    put_px(img, x, h2 + 1, st[0])
                else:
                    put_px(img, x, h2, st[6] if x in (10, 19) else s_hi)
                    put_px(img, x, h2 + 1, s_lo)

    # 5. Back layer of chunky ice cubes inside the tub
    back_cubes = [
        (11, 12, 3, 3, True),
        (18, 12, 3, 3, True),
        (8, 13, 3, 3, False),
        (14, 13, 4, 3, False),
        (21, 13, 3, 3, False),
    ]
    for cx, cy, cw_i, ch_i, br in back_cubes:
        draw_ice_cube(img, cx, cy, cw_i, ch_i, br)

    # 6. Three upright dark green rum bottles standing in the ice
    # Center-back upright bottle (tallest on screen)
    draw_upright_green_bottle(img, x0=13, top_y=1, bottom_y=15, right_shaded=False)
    # Left upright bottle
    draw_upright_green_bottle(img, x0=6, top_y=3, bottom_y=16, right_shaded=False)
    # Right upright bottle
    draw_upright_green_bottle(img, x0=20, top_y=4, bottom_y=16, right_shaded=True)

    # 7. Foreground chunky ice cubes packed over and between the bottle bases
    front_cubes = [
        (6, 14, 3, 3, True),
        (11, 13, 3, 3, True),
        (9, 15, 3, 3, True),
        (13, 14, 3, 4, True),
        (16, 15, 3, 3, True),
        (18, 13, 3, 3, False),
        (19, 15, 3, 3, True),
        (22, 14, 3, 3, False),
    ]
    for cx, cy, cw_i, ch_i, br in front_cubes:
        draw_ice_cube(img, cx, cy, cw_i, ch_i, br)

    # Crisp dark blue ice facet crevices between cubes so individual cubes pop at 1x
    crevices = [
        (9, 14, gl[1]), (12, 16, gl[2]), (16, 14, gl[1]),
        (18, 16, gl[2]), (21, 15, gl[1]), (10, 17, gl[2]),
        (15, 17, gl[2]), (20, 17, gl[1]),
    ]
    for px, py, pc in crevices:
        put_px(img, px, py, pc)
    # Extra icy white glints on cube corners
    for gx, gy in [(7, 14), (11, 13), (14, 14), (17, 15), (20, 15), (22, 14)]:
        put_px(img, gx, gy, cw[5])

    # 8. Redraw crisp front wooden rim lip in front of the ice bed
    for x in range(5, 27):
        idx = (15 - x) if x <= 15 else (x - 16)
        rb = rim_bot[idx]
        if 6 <= x <= 25:
            put_px(img, x, rb - 1, w[0])
        if x in (4, 27):
            put_px(img, x, rb, w[0])
        elif 5 <= x <= 26:
            front_lip = w[6] if 8 <= x <= 13 else (w[5] if x <= 18 else (w[4] if x <= 22 else w[3]))
            put_px(img, x, rb, front_lip)

    return img


def draw_pirate_surfboard_table():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w = RAMPS["wood"]
    cd = RAMPS["cedar"]
    rd = RAMPS["red"]
    mp = RAMPS["maple"]
    cr = RAMPS["cream"]
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]

    # 1. Grounded contact shadows under each of the four short legs
    for x in range(6, 11):
        put_px(img, x, 26, ink[0] if 7 <= x <= 9 else pav[0])
    for x in range(11, 17):
        put_px(img, x, 29, ink[0] if 12 <= x <= 15 else pav[0])
    for x in range(27, 33):
        put_px(img, x, 29, ink[0] if 28 <= x <= 31 else pav[0])
    for x in range(34, 39):
        put_px(img, x, 26, ink[0] if 35 <= x <= 37 else pav[0])

    # 2. Four short wooden legs arranged as two squat trestles
    # Leg 1: Back-left leg (x=6..9, y=17..25)
    for y in range(17, 25):
        put_px(img, 6, y, w[0])
        put_px(img, 7, y, w[1] if y <= 19 else w[3])
        put_px(img, 8, y, w[1] if y <= 19 else w[2])
        put_px(img, 9, y, w[0])
    fill_rect(img, 6, 25, 9, 25, w[0])

    # Leg 2: Front-left leg (x=12..15, y=18..28)
    for y in range(18, 28):
        put_px(img, 12, y, w[0])
        put_px(img, 13, y, w[2] if y <= 20 else w[5])
        put_px(img, 14, y, w[1] if y <= 20 else (w[4] if y <= 24 else w[3]))
        put_px(img, 15, y, w[0])
    fill_rect(img, 12, 28, 15, 28, w[0])

    # Left squat trestle crossbar uniting Leg 1 and Leg 2 (leaving gap below y=23)
    fill_rect(img, 10, 21, 11, 21, w[0])
    fill_rect(img, 9, 22, 12, 22, w[3])
    put_px(img, 12, 22, w[4])
    fill_rect(img, 10, 23, 11, 23, w[0])

    # Leg 3: Front-right leg (x=28..31, y=16..28)
    for y in range(16, 28):
        put_px(img, 28, y, w[0])
        put_px(img, 29, y, w[2] if y <= 19 else (w[5] if y <= 24 else w[4]))
        put_px(img, 30, y, w[1] if y <= 19 else w[3])
        put_px(img, 31, y, w[0])
    fill_rect(img, 28, 28, 31, 28, w[0])

    # Leg 4: Back-right leg (x=34..37, y=15..25)
    for y in range(15, 25):
        put_px(img, 34, y, w[0])
        put_px(img, 35, y, w[1] if y <= 17 else w[3])
        put_px(img, 36, y, w[1] if y <= 17 else w[2])
        put_px(img, 37, y, w[0])
    fill_rect(img, 34, 25, 37, 25, w[0])

    # Right squat trestle crossbar uniting Leg 3 and Leg 4 (leaving gap below y=22)
    fill_rect(img, 32, 20, 33, 20, w[0])
    put_px(img, 31, 21, w[3])
    put_px(img, 32, 21, w[3])
    put_px(img, 33, 21, w[2])
    put_px(img, 34, 21, w[2])
    fill_rect(img, 32, 22, 33, 22, w[0])

    # Tucked under-table wooden support apron connecting the two trestles
    for x in range(16, 28):
        put_px(img, x, 18, w[1])
        put_px(img, x, 19, w[0])

    # 3. Flat painted wooden surfboard tabletop (squared tail at x=3, pointed nose at x=44)
    def half_h(x):
        if x in (4, 5):
            return 3
        if 6 <= x <= 21:
            return 4
        if 22 <= x <= 28:
            return 3
        if 29 <= x <= 34:
            return 2
        if 35 <= x <= 39:
            return 1
        return 0  # x in 40..43

    # Squared tail left edge outline (x=3)
    for y in range(8, 17):
        put_px(img, 3, y, cr[0] if 10 <= y <= 12 else rd[0])

    # Main surfboard top plane + 2px vertical front thickness + bottom outline
    for x in range(4, 44):
        h = half_h(x)
        y_top = 11 - h
        y_bot = 11 + h

        # Back outline
        put_px(img, x, y_top - 1, rd[0])

        # Determine cream stripe span at column x
        if x <= 33:
            s0, s1 = 10, 12
        else:
            s0, s1 = 11, 11

        # Flat painted top surface
        for y in range(y_top, y_bot + 1):
            if s0 <= y <= s1:
                if y == 10 and 6 <= x <= 22:
                    col = cr[6]
                elif (x + y) % 9 == 0:
                    col = cr[4]
                else:
                    col = cr[5]
                if x >= 41:
                    col = cr[4] if x < 43 else cr[3]
            else:
                # Flat planar red lacquer over wood planks (top-left bevel + subtle straight plank grain)
                if y == y_top and x <= 34:
                    col = rd[5] if 7 <= x <= 19 else rd[4]
                elif x == 4 and y < 11:
                    col = rd[4]
                elif y in (8, 14) and (x % 7 in (1, 2, 3)):
                    col = mp[3]
                elif y == 13 and (x % 8 in (4, 5)):
                    col = rd[4]
                elif x >= 33 and y > 11:
                    col = mp[3]
                else:
                    col = rd[3]
            put_px(img, x, y, col)

        # Thick 2px vertical front plank face + bottom dark outline
        e1 = y_bot + 1
        e2 = y_bot + 2
        eb = y_bot + 3
        if x >= 40:
            # Cream stripe wraps onto the sharp pointed surfboard nose tip
            put_px(img, x, e1, cr[3] if x <= 41 else cr[2])
            put_px(img, x, e2, rd[1] if x == 43 else cr[1])
            put_px(img, x, eb, rd[0])
        elif x <= 24:
            put_px(img, x, e1, rd[2])
            put_px(img, x, e2, rd[1])
            put_px(img, x, eb, rd[0])
        else:
            put_px(img, x, e1, rd[1])
            put_px(img, x, e2, mp[1])
            put_px(img, x, eb, rd[0])

    # Sharp pointed tip cap at x=44
    put_px(img, 44, 11, cr[0])
    put_px(img, 44, 12, rd[1])
    put_px(img, 44, 13, rd[0])

    # Subtle wood tail-block seam & lengthwise plank joint ticks on flat tabletop
    for y in [8, 9, 13, 14]:
        put_px(img, 5, y, mp[2])

    # 4. Chipped front edge exposing raw cedar/wood under the red paint
    # Chip 1 around x=10..12 (front lip y=15, vertical face y=16..17, outline y=18)
    put_px(img, 11, 15, cd[5])
    put_px(img, 10, 16, cd[4])
    put_px(img, 11, 16, cd[5])
    put_px(img, 12, 16, cd[3])
    put_px(img, 10, 17, cd[2])
    put_px(img, 11, 17, w[0])
    put_px(img, 12, 17, cd[2])
    put_px(img, 10, 18, w[0])
    put_px(img, 11, 18, (0, 0, 0, 0))  # 1px physical chip notch in edge
    put_px(img, 12, 18, w[0])

    # Chip 2 around x=20..22 (front lip y=15, vertical face y=16..17)
    put_px(img, 20, 15, cd[4])
    put_px(img, 21, 15, cd[5])
    put_px(img, 20, 16, cd[4])
    put_px(img, 21, 16, cd[3])
    put_px(img, 22, 16, cd[2])
    put_px(img, 20, 17, cd[2])
    put_px(img, 21, 17, w[0])
    put_px(img, 20, 18, w[0])
    put_px(img, 21, 18, w[1])  # exposes dark under-table apron behind notch

    # Chip 3 on tapered nose rail around x=30..31 (front lip y=13, vertical face y=14..15)
    put_px(img, 30, 13, cd[4])
    put_px(img, 30, 14, cd[3])
    put_px(img, 31, 14, cd[2])
    put_px(img, 30, 15, w[2])
    put_px(img, 30, 16, w[0])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-bottle-ice-tub", (32, 32), draw_pirate_bottle_ice_tub()),
        ("fa-pirate-surfboard-table", (48, 32), draw_pirate_surfboard_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()