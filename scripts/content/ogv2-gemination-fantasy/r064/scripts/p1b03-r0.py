import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def pset(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            pset(img, x, y, col)


def draw_line(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pset(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_oval_flatbread(img, cx, cy, rx, ry, seed_offset):
    w_out = PAL["cedar"][0]
    cr = PAL["cream"]
    cd = PAL["cedar"]
    yw = PAL["yellow"]

    # 2px thick 3/4 rim shifted up-left to show loaf thickness
    rim_pts = set()
    face_pts = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 3), int(cx + rx + 3)):
            df = ((x - cx) / rx) ** 2 + ((y - cy - (x - cx) * 0.12) / ry) ** 2
            dr = (((x + 1.6) - cx) / rx) ** 2 + (((y + 0.6) - cy - ((x + 1.6) - cx) * 0.12) / ry) ** 2
            if df <= 1.0:
                face_pts.add((x, y))
            elif dr <= 1.0:
                rim_pts.add((x, y))

    all_pts = face_pts | rim_pts
    for (x, y) in all_pts:
        is_edge = any((x + dx, y + dy) not in all_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            pset(img, x, y, w_out)
        elif (x, y) in rim_pts:
            if y < cy - 2:
                pset(img, x, y, cr[6])
            elif y < cy + 3:
                pset(img, x, y, cr[5])
            else:
                pset(img, x, y, yw[4])
        else:
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            light = -nx * 0.55 - ny * 0.65
            dist = math.sqrt(nx * nx + ny * ny)
            if dist > 0.76:
                # Puffed outer flatbread crust ring
                col = cr[5] if light > 0.1 else (cr[4] if light > -0.25 else cr[2])
            else:
                if light > 0.35:
                    col = cr[5]
                elif light > -0.05:
                    col = cr[4]
                elif light > -0.4:
                    col = cr[3]
                else:
                    col = cr[2]
            pset(img, x, y, col)

    # Baked blister spots & dimples on the broad oval face
    blisters = [
        (-1, -4, cd[3], cr[6]),
        (1, -2, cd[2], cr[5]),
        (-2, 0, cd[3], cr[5]),
        (1, 2, cd[2], cr[4]),
        (-1, 4, cd[3], cr[4]),
        (2, -1, cd[4], None),
        (0, 1, cr[2], None),
    ]
    for idx, (bx, by, dark_c, hi_c) in enumerate(blisters):
        px = int(cx + bx + ((idx + seed_offset) % 2 - 0.5) * 0.5)
        py = int(cy + by)
        if (px, py) in face_pts and any((px + dx, py + dy) not in all_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))) is False:
            pset(img, px, py, dark_c)
            if hi_c is not None and (px - 1, py - 1) in face_pts:
                if pget(img, px - 1, py - 1) != w_out:
                    pset(img, px - 1, py - 1, hi_c)


def make_flatbread_paddle_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    yw = PAL["yellow"]
    og = PAL["orange"]
    cr = PAL["cream"]
    st = PAL["straw"]
    sl = PAL["soil"]
    er = PAL["earth"]

    # 1. Soft stepped ground contact shadows & sand patches under wheel and resting handles
    # Under wheel & low barrow frame
    hline(img, 4, 14, 29, sl[1])
    hline(img, 3, 15, 28, sl[1])
    hline(img, 5, 13, 28, sl[0])
    hline(img, 5, 12, 29, sl[0])
    hline(img, 14, 36, 27, sl[1])
    hline(img, 16, 35, 26, sl[0])

    # Sand patch under the front ochre wheel
    hline(img, 3, 6, 28, er[1])
    hline(img, 11, 15, 28, cr[2])
    pset(img, 4, 27, cr[3])
    pset(img, 13, 27, cr[3])
    pset(img, 14, 27, st[2])

    # Sand mounds on the right where both handles rest in sand
    # Back handle sand berm (y=19..24, x=37..45)
    for y, (x1, x2) in {
        19: (39, 43),
        20: (38, 45),
        21: (37, 45),
        22: (36, 46),
        23: (36, 46),
    }.items():
        for x in range(x1, x2 + 1):
            if y == 19 or x == x1:
                col = cr[4]
            elif y == 20:
                col = cr[5] if x < 42 else cr[3]
            elif y == 21:
                col = cr[3] if x < 42 else st[2]
            else:
                col = er[1] if x > 41 else cr[2]
            pset(img, x, y, col)
    hline(img, 38, 44, 18, cr[2])

    # Front handle sand berm (y=24..30, x=35..46)
    for y, (x1, x2) in {
        24: (37, 45),
        25: (36, 46),
        26: (35, 46),
        27: (35, 46),
        28: (35, 46),
        29: (36, 45),
        30: (38, 43),
    }.items():
        for x in range(x1, x2 + 1):
            if y in (29, 30) or x == x2:
                col = sl[1] if y == 30 else er[0]
            elif y == 28:
                col = er[1] if x > 40 else er[2]
            elif y in (24, 25) and x < 42:
                col = cr[5] if y == 25 else cr[4]
            elif y == 26 and x < 43:
                col = cr[4] if x < 40 else cr[3]
            else:
                col = cr[2] if x < 41 else st[2]
            pset(img, x, y, col)

    # 2. Ochre wheel beneath the nose (center ~(8.5, 23.5), x=4..13, y=18..28)
    for y in range(18, 29):
        for x in range(4, 14):
            dx_f = (x - 9.0) / 4.4
            dy_f = (y - 23.5) / 5.0
            df = dx_f * dx_f + dy_f * dy_f
            dx_b = (x - 7.7) / 4.4
            db = dx_b * dx_b + dy_f * dy_f
            if df <= 1.0 or db <= 1.0:
                # Check outline
                is_out = True
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx_f = (x + ox - 9.0) / 4.4
                    ny_f = (y + oy - 23.5) / 5.0
                    nx_b = (x + ox - 7.7) / 4.4
                    if (nx_f * nx_f + ny_f * ny_f <= 1.0) or (nx_b * nx_b + ny_f * ny_f <= 1.0):
                        continue
                    is_out = False
                    break
                if not is_out:
                    pset(img, x, y, yw[0])
                elif df > 1.0:
                    # 3/4 tyre side thickness on left
                    pset(img, x, y, yw[4] if y < 23 else yw[2])
                else:
                    # Wheel front face
                    r = math.sqrt(df)
                    if r > 0.58:
                        # Ochre wooden rim
                        if x <= 8 and y <= 23:
                            pset(img, x, y, yw[4])
                        elif y <= 24:
                            pset(img, x, y, yw[3])
                        else:
                            pset(img, x, y, og[2])
                    elif r < 0.28:
                        # Hub
                        pset(img, x, y, wd[4] if y <= 23 else wd[1])
                    else:
                        # Spokes and dark cutouts
                        if abs(x - 9) <= 0 or abs(y - 23) <= 0:
                            pset(img, x, y, yw[2])
                        else:
                            pset(img, x, y, wd[0])
    pset(img, 8, 23, wd[5])
    pset(img, 9, 24, wd[1])

    # 3. Back nose beam, back rail, and back handle sloping down into sand
    # Back nose beam (x=3..11, y=13..18)
    for x in range(3, 12):
        y_top = 13 + (11 - x) // 2
        pset(img, x, y_top, wd[0])
        pset(img, x, y_top + 1, wd[4])
        pset(img, x, y_top + 2, wd[2])
    # Back rail of low datewood barrow (x=11..35, y=12..14)
    hline(img, 11, 35, 12, wd[0])
    hline(img, 11, 35, 13, wd[5])
    hline(img, 11, 35, 14, wd[3])

    # Back handle sloping into upper sand mound (x=35..43, y=13..21)
    for dx in range(0, 9):
        hx = 35 + dx
        hy = 13 + (dx * 7) // 8
        pset(img, hx, hy, wd[0])
        pset(img, hx, hy + 1, wd[5] if dx < 6 else wd[4])
        pset(img, hx, hy + 2, wd[2] if dx < 7 else sl[0])
    # Sand pushed slightly over buried handle tip
    pset(img, 43, 20, cr[5])
    pset(img, 44, 21, cr[4])
    pset(img, 42, 22, sl[0])

    # 4. Barrow interior 3/4 top bed plane (visible around breads and at nose)
    for y in range(15, 20):
        x_left = 4 + max(0, 18 - y) * 2
        for x in range(x_left, 36):
            if (y % 2) == 0:
                pset(img, x, y, wd[3] if x < 28 else wd[4])
            else:
                pset(img, x, y, wd[2] if x < 28 else wd[3])
    # Slatted bed dividers
    for sx in (14, 20, 26, 31):
        vline(img, sx, 15, 19, wd[1])

    # Nose tip cap & top plane (x=2..11, y=16..20)
    fill_rect(img, 2, 17, 4, 19, wd[0])
    pset(img, 3, 18, wd[5])
    hline(img, 4, 10, 18, wd[5])
    hline(img, 4, 10, 19, wd[3])

    # 5. Three broad oval flatbreads standing on edge in the barrow (back/left to front/right)
    bread_specs = [
        (14.5, 10.8, 4.6, 7.6, 1),
        (20.5, 10.2, 4.7, 8.0, 2),
        (26.8, 10.8, 4.8, 7.7, 3),
    ]
    for idx, (bcx, bcy, brx, bry, seed_off) in enumerate(bread_specs):
        # Subtle separation shadow on previous bread before overlapping
        if idx > 0:
            for sy in range(4, 19):
                sx = int(bcx - brx - 1.5)
                if pget(img, sx, sy)[3] == 255 and pget(img, sx, sy) != cd[0]:
                    pset(img, sx, sy, cr[1])
        draw_oval_flatbread(img, bcx, bcy, brx, bry, seed_off)

    # Dark interior contact shadow where breads sit inside the bed
    hline(img, 10, 31, 18, wd[1])
    hline(img, 11, 31, 19, wd[0])

    # 6. Cedar baker's flatbread paddle resting on the right end of the barrow
    # Rounded square/oval peel blade (x=29..36, y=13..19) + handle (x=36..43, y=15..16)
    for y in range(13, 20):
        x1 = 30 if y in (13, 19) else 29
        x2 = 35 if y in (13, 19) else 36
        for x in range(x1, x2 + 1):
            if y in (13, 19) or x == x1 or x == x2:
                pset(img, x, y, cd[0])
            elif y == 14 or x == x1 + 1:
                pset(img, x, y, cd[6] if y <= 16 else cd[5])
            else:
                pset(img, x, y, cd[4] if x < 34 else cd[3])
    # Paddle handle projecting right above barrow handles
    hline(img, 36, 43, 14, cd[0])
    hline(img, 36, 43, 15, cd[5])
    hline(img, 36, 43, 16, cd[2])
    hline(img, 36, 42, 17, cd[0])
    pset(img, 43, 15, cd[6])
    pset(img, 44, 15, cd[0])
    pset(img, 44, 16, cd[0])

    # 7. Barrow front rail, front apron face, axle fork under nose, and front resting handle
    # Front nose beam (x=3..11, y=19..21) + diagonal axle strut down to wheel hub (8, 23)
    hline(img, 3, 11, 19, wd[5])
    hline(img, 3, 11, 20, wd[3])
    hline(img, 4, 11, 21, wd[0])
    # Axle fork beneath nose
    draw_line(img, 6, 21, 8, 23, wd[0])
    draw_line(img, 7, 21, 9, 23, wd[4])
    draw_line(img, 10, 21, 9, 24, wd[2])
    draw_line(img, 11, 21, 10, 24, wd[0])

    # Front rail top lip (y=19..20) & front sideboard face (x=11..35, y=21..25)
    hline(img, 11, 35, 19, wd[0])
    hline(img, 11, 35, 20, wd[6])
    for x in range(11, 36):
        pset(img, x, 21, wd[4] if x < 28 else wd[3])
        pset(img, x, 22, wd[3] if x < 28 else wd[2])
        pset(img, x, 23, wd[1])  # horizontal plank seam
        pset(img, x, 24, wd[3] if x < 25 else wd[2])
        pset(img, x, 25, wd[0])
    vline(img, 11, 20, 25, wd[0])
    vline(img, 35, 20, 25, wd[0])

    # Vertical posts & wooden pegs on front face
    for px in (12, 23, 34):
        vline(img, px, 21, 24, wd[2] if px == 34 else wd[4])
        pset(img, px, 21, wd[5])
        pset(img, px, 24, wd[1])

    # Short front skid foot under rear of tray (x=31..34, y=25..26)
    fill_rect(img, 31, 25, 34, 26, wd[0])
    hline(img, 32, 33, 25, wd[2])

    # Front handle sloping down from (35, 20..22) into lower-right sand mound (43, 26..28)
    for dx in range(0, 9):
        hx = 35 + dx
        hy = 20 + (dx * 6) // 8
        pset(img, hx, hy, wd[0])
        pset(img, hx, hy + 1, wd[6] if dx < 4 else wd[5])
        pset(img, hx, hy + 2, wd[3] if dx < 6 else wd[2])
        pset(img, hx, hy + 3, wd[0] if dx < 7 else sl[0])

    # Sand crest lapping around buried front handle tip
    pset(img, 43, 26, cr[5])
    pset(img, 44, 27, cr[5])
    pset(img, 44, 28, cr[4])
    pset(img, 42, 28, cr[4])
    pset(img, 41, 28, sl[0])

    return img


def render_palmette_leaf(img, rows, glass_rows, cx_ref, cy_ref, right_shaded=False):
    yw = PAL["yellow"]
    og = PAL["orange"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]

    leaf_pts = set()
    for y, (x1, x2) in rows.items():
        for x in range(x1, x2 + 1):
            leaf_pts.add((x, y))

    glass_pts = set()
    for y, (x1, x2) in glass_rows.items():
        for x in range(x1, x2 + 1):
            if (x, y) in leaf_pts:
                glass_pts.add((x, y))

    for (x, y) in leaf_pts:
        is_outer = any((x + dx, y + dy) not in leaf_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            pset(img, x, y, yw[0])
            continue

        if (x, y) in glass_pts:
            # Recessed inner mirror bezel & diagonal reflective sheen
            top_in = (x, y - 1) not in glass_pts
            left_in = (x - 1, y) not in glass_pts
            bot_in = (x, y + 1) not in glass_pts
            right_in = (x + 1, y) not in glass_pts
            if top_in or left_in:
                pset(img, x, y, gl[1])
            elif bot_in or right_in:
                pset(img, x, y, gl[4] if not right_shaded else gl[3])
            else:
                diag = (x + y) % 7
                if diag == 0:
                    col = cw[5]
                elif diag == 1:
                    col = gl[6]
                elif diag == 2:
                    col = gl[5]
                elif y < cy_ref:
                    col = gl[4]
                else:
                    col = gl[3] if not right_shaded else gl[2]
                pset(img, x, y, col)
        else:
            # Sculpted brass palmette frame
            dx = x - cx_ref
            dy = y - cy_ref
            # Top-left light vector
            lval = -dx * 0.14 - dy * 0.12 - (0.22 if right_shaded else 0.0)
            if y >= 17:
                # Calyx & stand base on vanity
                if y == 17:
                    col = yw[4] if dx < 0 else yw[2]
                elif y == 18:
                    col = yw[5] if dx < -1 else (yw[3] if dx <= 1 else yw[1])
                else:
                    col = yw[2] if dx < 0 else yw[1]
            else:
                if lval > 0.65:
                    col = yw[5]
                elif lval > 0.15:
                    col = yw[4]
                elif lval > -0.35:
                    col = yw[3]
                elif lval > -0.8:
                    col = yw[2]
                else:
                    col = og[2] if (x + y) % 2 == 0 else yw[1]
            pset(img, x, y, col)


def make_palmette_mirror_screen():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    tl = PAL["teal"]
    yw = PAL["yellow"]
    ik = PAL["ink"]

    # 1. Soft stepped ground contact shadow beneath low vanity
    hline(img, 6, 41, 30, ik[1])
    hline(img, 4, 43, 29, ik[1])
    hline(img, 8, 39, 29, wd[0])
    hline(img, 10, 37, 28, wd[0])

    # 2. Low datewood vanity in strict 3/4 top-down view (x=4..43, y=17..29)
    # 3/4 Top surface plane (y=17..21)
    hline(img, 6, 41, 17, wd[0])
    hline(img, 5, 42, 18, wd[4])
    hline(img, 5, 42, 19, wd[5])
    hline(img, 4, 43, 20, wd[5])
    hline(img, 4, 43, 21, wd[6])
    # Top side outlines & right-side top shading
    pset(img, 5, 18, wd[0])
    pset(img, 42, 18, wd[0])
    pset(img, 5, 19, wd[0])
    pset(img, 42, 19, wd[0])
    pset(img, 4, 20, wd[0])
    pset(img, 43, 20, wd[0])
    pset(img, 4, 21, wd[0])
    pset(img, 43, 21, wd[0])
    hline(img, 34, 42, 21, wd[5])
    hline(img, 36, 41, 19, wd[4])
    # Wood grain highlights & cast shadow under mirrors on vanity top
    hline(img, 7, 13, 20, wd[6])
    hline(img, 11, 37, 19, wd[2])
    hline(img, 12, 38, 20, wd[3])

    # Front face of vanity cabinet (x=4..43, y=22..27)
    fill_rect(img, 4, 22, 43, 27, wd[3])
    vline(img, 4, 22, 27, wd[0])
    vline(img, 43, 22, 27, wd[0])
    hline(img, 5, 42, 22, wd[2])
    hline(img, 5, 42, 27, wd[0])

    # Left recessed datewood side panel (x=6..14, y=23..26)
    fill_rect(img, 6, 23, 14, 26, wd[2])
    fill_rect(img, 7, 23, 13, 25, wd[4])
    hline(img, 7, 12, 23, wd[5])
    vline(img, 15, 22, 26, wd[4])

    # Right recessed datewood side panel (shaded darker, x=33..41, y=23..26)
    vline(img, 32, 22, 26, wd[2])
    fill_rect(img, 33, 23, 41, 26, wd[1])
    fill_rect(img, 34, 23, 40, 25, wd[3])
    hline(img, 34, 39, 25, wd[2])

    # Single centered turquoise drawer (x=16..31, y=22..26)
    fill_rect(img, 16, 22, 31, 26, tl[0])
    hline(img, 17, 30, 23, tl[4])
    hline(img, 17, 24, 23, tl[5])
    fill_rect(img, 17, 24, 30, 25, tl[3])
    vline(img, 17, 24, 25, tl[4])
    vline(img, 29, 24, 25, tl[2])
    vline(img, 30, 23, 25, tl[1])
    hline(img, 18, 30, 25, tl[2])
    # Brass drawer pull knob in center of turquoise drawer
    pset(img, 23, 24, yw[5])
    pset(img, 24, 24, yw[3])
    pset(img, 24, 25, tl[0])
    pset(img, 23, 25, tl[1])

    # Short carved datewood legs (left x=5..9, right x=38..42, y=28..29)
    fill_rect(img, 5, 28, 9, 29, wd[0])
    hline(img, 6, 8, 28, wd[4])
    pset(img, 10, 28, wd[1])

    fill_rect(img, 38, 28, 42, 29, wd[0])
    hline(img, 39, 41, 28, wd[2])
    pset(img, 37, 28, wd[1])

    # 3. Three palm-leaf-shaped (palmette) brass mirrors fanning outward on the vanity
    # Left fanning palmette (angled top-left, x=2..18, y=4..19)
    left_rows = {
        4: (6, 8),
        5: (3, 11),
        6: (2, 10),
        7: (3, 13),
        8: (5, 14),
        9: (4, 13),
        10: (4, 15),
        11: (7, 16),
        12: (6, 15),
        13: (6, 16),
        14: (8, 16),
        15: (9, 17),
        16: (11, 17),
        17: (10, 18),
        18: (11, 18),
        19: (12, 18),
    }
    left_glass = {
        7: (6, 9),
        8: (7, 11),
        9: (7, 11),
        10: (7, 12),
        11: (9, 13),
        12: (9, 13),
        13: (9, 13),
        14: (10, 14),
        15: (12, 14),
    }

    # Right fanning palmette (mirrored across x=47, fanning top-right, x=29..45, y=4..19)
    right_rows = {y: (47 - x2, 47 - x1) for y, (x1, x2) in left_rows.items()}
    right_glass = {y: (47 - x2, 47 - x1) for y, (x1, x2) in left_glass.items()}

    # Tall center palmette upright above the turquoise drawer (x=17..30, y=1..19)
    center_rows = {
        1: (23, 24),
        2: (22, 25),
        3: (20, 27),
        4: (19, 28),
        5: (20, 27),
        6: (18, 29),
        7: (17, 30),
        8: (18, 29),
        9: (17, 30),
        10: (17, 30),
        11: (19, 28),
        12: (18, 29),
        13: (18, 29),
        14: (19, 28),
        15: (20, 27),
        16: (21, 26),
        17: (19, 28),
        18: (19, 28),
        19: (20, 27),
    }
    center_glass = {
        4: (22, 25),
        5: (22, 25),
        6: (21, 26),
        7: (20, 27),
        8: (20, 27),
        9: (20, 27),
        10: (20, 27),
        11: (21, 26),
        12: (20, 27),
        13: (21, 26),
        14: (21, 26),
        15: (22, 25),
    }

    render_palmette_leaf(img, left_rows, left_glass, 9.5, 11.5, right_shaded=False)
    render_palmette_leaf(img, right_rows, right_glass, 37.5, 11.5, right_shaded=True)
    render_palmette_leaf(img, center_rows, center_glass, 23.5, 9.5, right_shaded=False)

    # Brass frond rib highlights & triptych hinge pins connecting bases at y=17..19
    for px, py in ((18, 7), (18, 9), (22, 2), (4, 6), (5, 10), (35, 7), (33, 10)):
        pset(img, px, py, yw[5])
    vline(img, 18, 17, 19, yw[0])
    pset(img, 18, 18, yw[4])
    vline(img, 29, 17, 19, yw[0])
    pset(img, 29, 18, yw[3])

    return img


def make_cushion_tassel_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["straw"]
    cr = PAL["cream"]
    sl = PAL["soil"]
    nv = PAL["navy"]
    bl = PAL["blue"]
    yw = PAL["yellow"]
    og = PAL["orange"]

    # 1. Soft stepped ground contact shadow (opaque dark ramp shades)
    hline(img, 6, 25, 30, sl[1])
    hline(img, 4, 27, 29, sl[1])
    hline(img, 6, 25, 29, sl[0])
    hline(img, 4, 27, 28, sl[0])

    # 2. Square palm-fiber hamper back & side 3/4 top plane (x=3..28, y=9..15)
    # Back rim
    hline(img, 4, 27, 9, st[0])
    hline(img, 4, 27, 10, st[4])
    hline(img, 20, 27, 10, st[3])
    # Dark interior cavity of hamper before placing bolster
    fill_rect(img, 5, 11, 26, 16, sl[0])
    hline(img, 5, 26, 11, st[0])

    # Left braided side top rim (x=3..6, y=10..15)
    vline(img, 3, 10, 15, st[0])
    for y in range(10, 15):
        pset(img, 4, y, st[5] if y % 2 == 0 else st[4])
        pset(img, 5, y, st[4] if y % 2 == 0 else st[3])
        pset(img, 6, y, st[1])

    # Right braided side top rim (x=25..28, y=10..15)
    vline(img, 28, 10, 15, st[0])
    for y in range(10, 15):
        pset(img, 25, y, st[0])
        pset(img, 26, y, st[3] if y % 2 == 0 else st[2])
        pset(img, 27, y, st[2] if y % 2 == 0 else st[1])

    # 3. Folded indigo bolster upright inside the hamper (x=7..24, y=2..18)
    # Silhouette indents at y=7..8 to show the plump cushion doubled/folded over!
    bolster_rows = {
        2: (10, 21),
        3: (8, 23),
        4: (7, 24),
        5: (7, 24),
        6: (7, 24),
        7: (8, 23),   # Fold pinch indent
        8: (8, 23),   # Fold crease waist
        9: (7, 24),   # Front folded half puffs forward
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (8, 23),
        15: (9, 22),
        16: (10, 21),
        17: (11, 20),
        18: (12, 19),
    }
    b_pts = {(x, y) for y, (x1, x2) in bolster_rows.items() for x in range(x1, x2 + 1)}

    for (x, y) in b_pts:
        is_edge = any((x + dx, y + dy) not in b_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            pset(img, x, y, nv[0])
            continue

        if y <= 6:
            # Upper rounded 3/4 top fold of the bolster
            if y == 3 and x < 19:
                col = nv[5]
            elif y <= 4 and x < 20:
                col = nv[5] if x < 14 else nv[4]
            elif x < 11:
                col = nv[4]
            elif x > 20:
                col = nv[2]
            else:
                col = nv[3] if y == 6 else nv[4]
            pset(img, x, y, col)
        elif y in (7, 8):
            # Deep horizontal fold crease separating back half and front folded-over half
            if y == 7:
                col = nv[1] if (10 <= x <= 21) else nv[2]
            else:
                col = nv[0] if (11 <= x <= 20) else nv[1]
            pset(img, x, y, col)
        else:
            # Front folded bolster half puffing forward toward the notch & gathered end
            dx = x - 15.5
            dy = y - 13.5
            if y == 9 and 9 <= x <= 18:
                col = nv[5] if x <= 14 else nv[4]
            elif y == 10 and 8 <= x <= 16:
                col = bl[3] if x == 11 else nv[4]
            elif dx < -4:
                col = nv[3]
            elif dx > 4:
                col = nv[1]
            elif dx > 1.5 or y >= 16:
                col = nv[2]
            else:
                col = nv[3]
            pset(img, x, y, col)

    # Radial fabric gather pleats converging toward bolster end button (15..16, 13..14)
    for gx, gy, gc in (
        (12, 11, nv[4]), (13, 12, nv[2]), (14, 12, nv[4]),
        (18, 11, nv[1]), (17, 12, nv[1]),
        (12, 14, nv[2]), (13, 14, nv[1]),
        (18, 14, nv[1]), (14, 15, nv[1]), (17, 15, nv[1]),
        (11, 4, bl[4]), (12, 4, nv[5]),
    ):
        pset(img, gx, gy, gc)

    # 4. Hamper front face & front rim with deep central notch (x=3..28, y=14..28)
    def in_notch(x, y):
        if y == 14:
            return 11 <= x <= 20
        if y in (15, 16):
            return 11 <= x <= 20
        if y in (17, 18):
            return 12 <= x <= 19
        return False

    for y in range(14, 29):
        for x in range(3, 29):
            if in_notch(x, y):
                continue
            # Outer perimeter outline of hamper front
            if x in (3, 28) or y == 28:
                if (x in (3, 28)) and y == 28:
                    continue  # rounded/clean bottom corners
                pset(img, x, y, st[0])
                continue
            if y == 27 and x in (4, 27):
                pset(img, x, y, st[0])
                continue

            # Notch border rim & 3/4 bevel thickness
            if in_notch(x + 1, y) or in_notch(x - 1, y) or in_notch(x, y - 1):
                if in_notch(x + 1, y):
                    # Left notch wall (shaded inner edge)
                    pset(img, x, y, st[0])
                elif in_notch(x - 1, y):
                    # Right notch wall catches top-left light on its thickness bevel
                    pset(img, x, y, st[0])
                    if x + 1 < 28:
                        pass
                elif in_notch(x, y - 1):
                    # Bottom sill of deep notch (y=19)
                    pset(img, x, y, st[0])
                continue

            # Front top rim shoulders flanking the deep notch (y=14..15)
            if y == 14:
                pset(img, x, y, cr[5] if x < 11 else st[4])
                continue
            if y == 15:
                if x == 10 or x == 21:
                    pset(img, x, y, st[4])
                else:
                    pset(img, x, y, st[4] if x < 11 else st[3])
                continue

            # Braided notch trim just outside the 1px notch outline
            if y == 20 and 12 <= x <= 19:
                pset(img, x, y, st[4] if x < 16 else st[3])
                continue
            if x == 10 and 15 <= y <= 18:
                pset(img, x, y, st[4])
                continue
            if x == 21 and 15 <= y <= 18:
                pset(img, x, y, st[3])
                continue

            # Bottom braided base band (y=27)
            if y == 27:
                if x < 15:
                    col = st[4] if x % 2 == 0 else st[3]
                else:
                    col = st[2] if x % 2 == 0 else st[1]
                pset(img, x, y, col)
                continue

            # Woven palm-fiber twill / 2x2 basketweave texture on front face
            bx = (x // 2)
            by = (y - 16)
            cell = (bx + by) % 2
            seam = (x % 2 == 1) and (cell == 1)
            if x <= 6:
                col = st[5] if cell == 0 else (st[3] if not seam else st[2])
            elif x <= 14:
                col = st[4] if cell == 0 else (st[3] if not seam else st[1])
            elif x <= 21:
                col = st[3] if cell == 0 else (st[2] if not seam else st[1])
            else:
                col = st[2] if cell == 0 else (st[1] if not seam else st[0])
            pset(img, x, y, col)

    # Crisp inner rim edge along front shoulders
    hline(img, 5, 10, 13, st[0])
    hline(img, 21, 26, 13, st[0])

    # 5. Thick gold tassel emerging from bolster button & spilling over the deep front notch
    # Cast shadow of spilling tassel onto hamper weave (right/bottom offset)
    for sy in range(20, 27):
        pset(img, 20, sy, st[0])
    hline(img, 14, 19, 26, st[0])
    hline(img, 14, 18, 27, st[0])

    # Gathered bolster gold button & thick braided cord looping over the notch (y=13..17)
    fill_rect(img, 14, 13, 17, 14, yw[0])
    pset(img, 15, 13, yw[5])
    pset(img, 16, 13, yw[3])
    pset(img, 15, 14, yw[4])
    pset(img, 16, 14, yw[2])

    # Twisted cord passing down through the deep notch (y=15..17)
    for cy in range(15, 18):
        pset(img, 14, cy, yw[0])
        pset(img, 15, cy, yw[5] if cy % 2 == 1 else yw[4])
        pset(img, 16, cy, yw[3] if cy % 2 == 1 else yw[4])
        pset(img, 17, cy, yw[0])

    # Plump ornamental gold tassel bell cap resting over notch sill (x=13..18, y=17..19)
    hline(img, 14, 17, 17, yw[0])
    pset(img, 15, 17, yw[5])
    pset(img, 16, 17, yw[3])
    for cy in (18, 19):
        pset(img, 13, cy, yw[0])
        pset(img, 18, cy, yw[0])
    pset(img, 14, 18, yw[5])
    pset(img, 15, 18, yw[4])
    pset(img, 16, 18, yw[3])
    pset(img, 17, 18, yw[2])
    # Cinch collar band at y=19
    pset(img, 14, 19, yw[3])
    pset(img, 15, 19, og[3])
    pset(img, 16, 19, og[2])
    pset(img, 17, 19, yw[1])

    # Thick flared gold fringe skirt spilling across front face (x=12..19, y=20..26)
    for fy in range(20, 26):
        pset(img, 12, fy, yw[0])
        pset(img, 19, fy, yw[0])
        pset(img, 13, fy, yw[5] if fy < 23 else yw[4])
        pset(img, 14, fy, yw[4] if fy < 24 else yw[3])
        pset(img, 15, fy, yw[5] if fy == 20 else (yw[1] if fy >= 23 else yw[3]))
        pset(img, 16, fy, yw[3] if fy < 24 else og[3])
        pset(img, 17, fy, yw[2] if fy < 22 else yw[1])
        pset(img, 18, fy, og[2] if fy < 23 else yw[1])

    # Staggered bottom fringe tips & outline (y=25..26)
    pset(img, 13, 25, yw[3])
    pset(img, 13, 26, yw[0])
    pset(img, 14, 26, yw[0])
    pset(img, 15, 25, yw[0])
    pset(img, 16, 26, yw[0])
    pset(img, 17, 26, yw[0])
    pset(img, 18, 25, yw[0])

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-caravan-flatbread-paddle-cart", 48, 32, make_flatbread_paddle_cart),
        ("fa-palmette-mirror-screen", 48, 32, make_palmette_mirror_screen),
        ("fa-cushion-tassel-hamper", 32, 32, make_cushion_tassel_hamper),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()