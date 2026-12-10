import sys
import os
import math
import random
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}

def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)

def fill_ellipse(img, x0, y0, x1, y1, color):
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = max(0.5, (x1 - x0 + 1) / 2.0)
    ry = max(0.5, (y1 - y0 + 1) / 2.0)
    for y in range(max(0, int(y0)), min(img.height, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(img.width, int(x1) + 1)):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)

def draw_boulder_armchair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["ibushi"]      # 0..7 grey stone
    kr = PAL["kuro"]        # 0..7 darker stone / shadow
    rd = PAL["red"]         # 0..5 red cushion
    ms = PAL["moss"]        # small organic moss specks on rough boulder

    # 1. Ground contact shadow (opaque dark ramp shades)
    fill_ellipse(img, 2, 26, 30, 31, kr[0])
    fill_ellipse(img, 4, 27, 28, 30, kr[1])

    # 2. Irregular boulder silhouette mask (organic rocky shape, NOT a boxy safe!)
    # Rows y=2..29 with jagged, natural stone widths
    row_bounds = {
        2:  (10, 20),
        3:  (7,  23),
        4:  (6,  25),
        5:  (5,  26),
        6:  (4,  27),
        7:  (4,  28),
        8:  (3,  28),
        9:  (3,  29),
        10: (2,  29),
        11: (2,  29),
        12: (2,  30),
        13: (2,  30),
        14: (2,  30),
        15: (1,  30),
        16: (1,  30),
        17: (1,  30),
        18: (1,  30),
        19: (2,  30),
        20: (2,  30),
        21: (2,  29),
        22: (2,  29),
        23: (3,  29),
        24: (3,  28),
        25: (3,  28),
        26: (4,  28),
        27: (5,  27),
        28: (6,  26),
        29: (8,  23),
    }

    # Base fill of boulder
    for y, (xl, xr) in row_bounds.items():
        for x in range(xl, xr + 1):
            set_px(img, x, y, st[3])

    # 3. Faceted 3/4 top-down boulder shading (top-left light, right/bottom dark)
    for y, (xl, xr) in row_bounds.items():
        for x in range(xl, xr + 1):
            # Top dome of boulder (y <= 10): clearly visible top plane
            if y <= 6:
                if x < 16:
                    c = st[6] if (x + y) % 5 != 0 else st[5]
                elif x < 22:
                    c = st[5]
                else:
                    c = st[4]
            elif y <= 10:
                if x < 12:
                    c = st[5]
                elif x < 21:
                    c = st[4]
                else:
                    c = st[3]
            elif y <= 18:
                if x < 9:
                    c = st[5] if y < 15 else st[4]
                elif x < 22:
                    c = st[3]
                elif x < 27:
                    c = st[2]
                else:
                    c = st[1]
            else:
                if x < 8:
                    c = st[3] if y < 24 else st[2]
                elif x < 22:
                    c = st[2] if y < 26 else st[1]
                else:
                    c = st[1]
            set_px(img, x, y, c)

    # Extra bright top-left boulder facets
    fill_rect(img, 7, 3, 15, 5, st[6])
    set_px(img, 9, 3, st[7])
    set_px(img, 10, 3, st[7])
    set_px(img, 11, 4, st[7])
    set_px(img, 8, 4, st[7])
    set_px(img, 6, 5, st[6])

    # 4. Carve the armchair cavity into the front of the boulder:
    # Clear upright carved backrest (x=9..21, y=7..17)
    # Left uneven stone armrest (x=2..8, top plane y=12..17, front face y=18..27)
    # Right uneven stone armrest (x=22..29, top plane y=13..18, front face y=19..27)

    # Carved backrest vertical stone face (recessed inside boulder, shaded deeper)
    for y in range(7, 18):
        x_start = 10 if y == 7 else 9
        x_end = 20 if y == 7 else 21
        for x in range(x_start, x_end + 1):
            # Inner shadow from top rim and left arm
            if y == 7 or x == x_start:
                set_px(img, x, y, st[1])
            elif y == 8 or x == x_start + 1:
                set_px(img, x, y, st[2])
            elif x >= 18:
                set_px(img, x, y, st[3])
            else:
                set_px(img, x, y, st[2] if (x * 3 + y) % 7 == 0 else st[3])

    # Chisel marks & vertical stone facets on the backrest so it reads clearly as carved backrest
    for y in range(9, 16):
        set_px(img, 13, y, st[2])
        set_px(img, 14, y, st[4])
        set_px(img, 18, y, st[4] if y < 13 else st[3])
    # Top-back rim bevel above backrest (shows thickness of boulder behind backrest)
    for x in range(9, 22):
        set_px(img, x, 6, st[6] if x < 17 else st[5])
        set_px(img, x, 7, st[1])

    # 5. Distinct rough stone armrests (uneven left & right arms)
    # Left armrest (thick, slightly higher/wider, rough hewn top plane at y=11..17)
    for y in range(11, 18):
        xl = 3 if y < 14 else 2
        xr = 8
        for x in range(xl, xr + 1):
            if y == 11:
                set_px(img, x, y, st[1])  # crease where arm meets upper boulder
            elif y <= 15:
                set_px(img, x, y, st[6] if x <= 6 else st[5])
            else:
                set_px(img, x, y, st[5] if x <= 5 else st[4])
    # Highlight top-front knuckle of left stone armrest
    set_px(img, 4, 13, st[7])
    set_px(img, 5, 13, st[7])
    set_px(img, 4, 16, st[6])
    set_px(img, 5, 16, st[6])
    set_px(img, 6, 16, st[6])
    # Inner vertical wall of left armrest (x=8, y=12..21)
    for y in range(12, 22):
        set_px(img, 8, y, st[1])
    # Front rocky face of left armrest (x=2..8, y=18..27)
    for y in range(18, 28):
        for x in range(3, 9):
            if x == 8:
                set_px(img, x, y, st[0])
            elif y < 22:
                set_px(img, x, y, st[4] if x < 6 else st[3])
            elif y < 25:
                set_px(img, x, y, st[3] if x < 6 else st[2])
            else:
                set_px(img, x, y, st[1])

    # Right armrest (slightly lower/craggier for "two uneven stone arms", top plane y=12..18)
    for y in range(12, 19):
        xl = 22
        xr = 28 if y < 14 else 29
        for x in range(xl, xr + 1):
            if y == 12:
                set_px(img, x, y, st[1])
            elif y <= 16:
                set_px(img, x, y, st[5] if x <= 25 else st[4])
            else:
                set_px(img, x, y, st[4] if x <= 25 else st[3])
    # Inner vertical wall of right armrest (lit slightly by top-left light!)
    for y in range(13, 22):
        set_px(img, 22, y, st[4] if y < 18 else st[2])
        set_px(img, 23, y, st[5] if y < 17 else st[3])
    # Front rocky face of right armrest (x=22..29, y=19..27)
    for y in range(19, 28):
        for x in range(22, 29):
            if x == 22:
                set_px(img, x, y, st[0])
            elif y < 23:
                set_px(img, x, y, st[2] if x < 26 else st[1])
            else:
                set_px(img, x, y, st[1])

    # 6. Thick RED cushion nestled in the carved seat (x=9..21, y=16..23)
    # No yellow plate anywhere! Pure rich red cushion + carved stone base below it.
    # Cushion outline
    fill_rect(img, 9, 16, 21, 23, rd[0])
    # Cushion top surface (3/4 top plane: y=17..20)
    for y in range(17, 21):
        for x in range(10, 21):
            if y == 17:
                c = rd[2] if x < 14 else rd[3]
            elif x <= 15 and y <= 19:
                c = rd[4]
            elif x <= 18:
                c = rd[3]
            else:
                c = rd[2]
            set_px(img, x, y, c)
    # Plump highlights & central seat dimple/tuft on red cushion
    set_px(img, 11, 18, rd[5])
    set_px(img, 12, 18, rd[5])
    set_px(img, 11, 19, rd[5])
    set_px(img, 17, 18, rd[4])
    # Tuft buttons / crease so it looks soft and pillowy
    set_px(img, 13, 19, rd[1])
    set_px(img, 17, 19, rd[1])
    set_px(img, 14, 19, rd[2])
    set_px(img, 15, 19, rd[2])
    set_px(img, 16, 19, rd[2])

    # Cushion thick front roll / bolster (y=21..22)
    for x in range(10, 21):
        set_px(img, x, 20, rd[4] if x < 16 else rd[3])  # rounded front lip of cushion
        set_px(img, x, 21, rd[2] if x < 17 else rd[1])
        set_px(img, x, 22, rd[1])
    # Round off top corners of cushion slightly into stone cavity
    set_px(img, 9, 16, st[1])
    set_px(img, 21, 16, st[1])

    # 7. Carved stone seat front ledge below the red cushion (NO lock, NO plate, pure craggy rock)
    for y in range(24, 29):
        for x in range(9, 22):
            if y == 24:
                set_px(img, x, y, st[1])  # shadow directly under cushion overhang
            elif y == 25:
                set_px(img, x, y, st[3] if x < 15 else st[2])
            elif y <= 27:
                set_px(img, x, y, st[2] if x < 14 else st[1])
            else:
                set_px(img, x, y, st[0])

    # Diagonal natural rock cracks & crags across boulder exterior and base
    cracks = [
        (5, 8), (6, 9), (6, 10),
        (24, 7), (25, 8), (26, 9),
        (4, 21), (5, 22), (5, 23),
        (13, 26), (14, 27), (14, 28),
        (25, 22), (26, 23), (27, 23)
    ]
    for cx, cy in cracks:
        set_px(img, cx, cy, st[1])
    # Tiny moss accent on top-left rough stone shoulder (adds unmistakably organic boulder feel)
    set_px(img, 6, 7, ms[3])
    set_px(img, 7, 7, ms[4])
    set_px(img, 5, 8, ms[2])

    # 8. Material-specific outline (ibushi[0]) around boulder perimeter
    mask = [[img.getpixel((x, y))[3] > 0 and (y < 29 or (x >= 6 and x <= 26)) for x in range(32)] for y in range(32)]
    for y, (xl, xr) in row_bounds.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl or x == xr or
                y not in row_bounds or
                (y - 1) not in row_bounds or x < row_bounds[y - 1][0] or x > row_bounds[y - 1][1] or
                (y + 1) not in row_bounds or x < row_bounds[y + 1][0] or x > row_bounds[y + 1][1]
            )
            if is_edge:
                set_px(img, x, y, st[0])

    return img


def draw_copper_bread_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cp = PAL["orange"]      # 0..5 bright warm copper
    cp_dk = PAL["brick"]    # 0..6 deep oxidized copper / interior shadows
    wd = PAL["wood"]        # 0..6 dark timber stand
    cd = PAL["cedar"]       # 0..6 warm wood highlights & bread crumb
    br = PAL["cha"]         # 0..7 dark rye bread crust & crumb
    st = PAL["steel"]       # 0..6 iron crank shaft & collar

    # 1. Soft opaque ground contact shadow under the wooden cradle stand
    fill_ellipse(img, 2, 27, 29, 31, PAL["darkwood"][0])
    fill_ellipse(img, 4, 28, 27, 30, PAL["darkwood"][1])

    # 2. Wooden cradle stand underneath the horizontal drum (y=21..30)
    # Back rail / crossbeam visible under drum
    fill_rect(img, 6, 23, 24, 26, wd[1])
    fill_rect(img, 6, 24, 24, 25, wd[2])

    # Left wooden cradle leg (supports closed left end of drum, x=6..10, y=21..29)
    fill_rect(img, 6, 21, 10, 29, wd[0])
    fill_rect(img, 7, 22, 9, 28, wd[3])
    set_px(img, 7, 22, wd[5])
    set_px(img, 7, 23, wd[5])
    set_px(img, 7, 24, wd[4])
    set_px(img, 9, 26, wd[2])
    set_px(img, 9, 27, wd[1])
    set_px(img, 9, 28, wd[1])

    # Front stretcher bar connecting left and right wooden legs (x=9..21, y=25..27)
    fill_rect(img, 9, 25, 21, 27, wd[0])
    for x in range(10, 21):
        set_px(img, x, 25, wd[5] if x < 16 else wd[4])
        set_px(img, x, 26, wd[3] if x < 16 else wd[2])

    # Right wooden cradle leg (supports open right end of drum, x=19..23, y=21..29)
    fill_rect(img, 19, 21, 23, 29, wd[0])
    fill_rect(img, 20, 22, 22, 28, wd[3])
    set_px(img, 20, 22, wd[4])
    set_px(img, 20, 23, wd[4])
    set_px(img, 22, 25, wd[1])
    set_px(img, 22, 26, wd[1])
    set_px(img, 22, 27, wd[1])
    set_px(img, 22, 28, wd[1])

    # 3. Horizontal Copper Drum lying on its side (axis left-to-right, slight 3/4 angle):
    # Left end (x=5..9, y=8..22) is closed & slightly domed, with crank handle on left (x=1..5).
    # Cylinder body runs x=6..24, y=7..23 (NO side windows! Solid riveted copper cylinder so zero eye-like shapes!).
    # Right end (x=19..28, y=7..23) is the OPEN round end facing 3/4 front-right, showing bread loaves stacked inside!

    # Cylinder vertical profile per column (curved top & bottom of horizontal barrel)
    def cyl_y_bounds(x):
        # Slight perspective shift: left end centered at y=15.0, right end centered at y=15.5
        cy = 15.0 + (x - 6) * 0.04
        ry = 8.0
        top = int(round(cy - ry))
        bot = int(round(cy + ry))
        return top, bot

    # Draw left closed copper end-cap (curved dome x=4..7)
    for y in range(8, 23):
        dy = abs(y - 15.0)
        if dy <= 7.2:
            x_left = 4 if dy <= 4.0 else (5 if dy <= 6.2 else 6)
            for x in range(x_left, 8):
                if dy > 6.0 or x == x_left:
                    set_px(img, x, y, cp[0])
                elif y < 12:
                    set_px(img, x, y, cp[4])
                elif y < 16:
                    set_px(img, x, y, cp[3])
                elif y < 19:
                    set_px(img, x, y, cp[2])
                else:
                    set_px(img, x, y, cp[1])

    # Draw solid copper cylinder body (x=6..23) with clear 3/4 top plane & specular copper sheen
    for x in range(6, 24):
        yt, yb = cyl_y_bounds(x)
        for y in range(yt, yb + 1):
            rel = y - yt  # 0..16
            if rel == 0 or rel == (yb - yt):
                c = cp[0]  # copper dark outline
            elif rel == 1:
                c = cp[3]
            elif rel in (2, 3):
                c = cp[5] if x < 19 else cp[4]  # bright specular highlight along upper-left top plane
            elif rel in (4, 5, 6):
                c = cp[4]  # broad lit top plane of cylinder (25-40% height)
            elif rel in (7, 8, 9, 10):
                c = cp[3]  # warm mid copper front curve
            elif rel in (11, 12, 13):
                c = cp[2]  # lower curve shade
            else:
                c = cp[1]  # deep underside reflection/shadow
            set_px(img, x, y, c)

    # Decorative copper reinforcement bands & rivets wrapping around the drum (adds unmistakable dwarven craft)
    for bx in (8, 15):
        yt, yb = cyl_y_bounds(bx)
        for y in range(yt + 1, yb):
            rel = y - yt
            if rel in (2, 3):
                set_px(img, bx, y, cp[5])
                set_px(img, bx + 1, y, cp[4])
            elif rel < 8:
                set_px(img, bx, y, cp[4])
                set_px(img, bx + 1, y, cp[2])
            elif rel < 13:
                set_px(img, bx, y, cp[3])
                set_px(img, bx + 1, y, cp[1])
            else:
                set_px(img, bx, y, cp[1])
                set_px(img, bx + 1, y, cp[0])
        # Small rivets alongside band
        set_px(img, bx - 1, yt + 5, cp[5])
        set_px(img, bx - 1, yt + 10, cp[4])

    # Longitudinal copper seam along front-top of drum + rolled-back lid rim on top
    for x in range(9, 22):
        yt, _ = cyl_y_bounds(x)
        if x not in (8, 9, 15, 16):
            set_px(img, x, yt + 6, cp[2])
            set_px(img, x, yt + 7, cp[4])

    # 4. Crank handle on the left closed end (x=1..6, y=10..19)
    # Iron hub / bearing plate mounted on center of left copper cap (x=4..6, y=13..17)
    fill_rect(img, 4, 13, 6, 17, st[0])
    fill_rect(img, 5, 14, 6, 16, st[3])
    set_px(img, 5, 14, st[5])

    # Horizontal axle emerging left from hub (x=2..4, y=14..15)
    set_px(img, 3, 14, st[4])
    set_px(img, 4, 14, st[5])
    set_px(img, 3, 15, st[1])
    set_px(img, 4, 15, st[2])

    # Vertical crank arm going UP from axle (x=2..3, y=9..15)
    fill_rect(img, 2, 9, 3, 15, st[0])
    for y in range(10, 15):
        set_px(img, 2, y, st[4] if y < 13 else st[3])
        set_px(img, 3, y, st[2])
    set_px(img, 2, 9, st[5])

    # Wooden grip knob pointing left at top of crank arm (x=0..2, y=8..10)
    fill_rect(img, 0, 8, 2, 10, wd[0])
    set_px(img, 1, 8, cd[5])
    set_px(img, 1, 9, cd[3])
    set_px(img, 2, 9, cd[4])

    # 5. Open round right end of the copper drum (ellipse x=19..29, y=7..23)
    # Outer copper rim of the open circular end
    cx_end, cy_end = 24.0, 15.5
    rx_out, ry_out = 5.2, 8.2
    rx_in, ry_in = 3.8, 6.6

    for y in range(6, 25):
        for x in range(18, 30):
            dx = (x + 0.5 - cx_end) / rx_out
            dy = (y + 0.5 - cy_end) / ry_out
            d_out = dx * dx + dy * dy
            if d_out <= 1.0:
                dxi = (x + 0.5 - (cx_end + 0.2)) / rx_in
                dyi = (y + 0.5 - cy_end) / ry_in
                d_in = dxi * dxi + dyi * dyi
                if d_out >= 0.76:
                    # Outer edge outline of rim
                    if x >= 22 or y <= 8 or y >= 22:
                        set_px(img, x, y, cp[0])
                    else:
                        set_px(img, x, y, cp[2])
                elif d_in > 1.0:
                    # Thick copper rim bevel around the round opening
                    if y < 12 and x < 26:
                        set_px(img, x, y, cp[5])
                    elif y < 17:
                        set_px(img, x, y, cp[4] if x < 24 else cp[3])
                    else:
                        set_px(img, x, y, cp[2])
                else:
                    # Deep warm dark interior cavity inside open copper drum
                    if y < 11:
                        set_px(img, x, y, cp_dk[0])
                    elif y < 15:
                        set_px(img, x, y, cp_dk[1])
                    else:
                        set_px(img, x, y, cp_dk[2])

    # Inner shadow outline around mouth cavity
    for y in range(9, 23):
        for x in range(20, 29):
            dxi = (x + 0.5 - (cx_end + 0.2)) / rx_in
            dyi = (y + 0.5 - cy_end) / ry_in
            d_in = dxi * dxi + dyi * dyi
            if 0.80 <= d_in <= 1.04 and x <= 24:
                set_px(img, x, y, cp_dk[0])

    # 6. Bread loaves stacked inside & peeking slightly out of the open round end!
    # Three hearty rustic rye/crusty loaves stacked inside the circular opening (x=21..29, y=10..22)
    def draw_loaf(lx0, ly0, lx1, ly1):
        # Outline in cha[0]
        fill_rect(img, lx0, ly0, lx1, ly1, br[0])
        # Round corners slightly
        for y in range(ly0, ly1 + 1):
            for x in range(lx0, lx1 + 1):
                if (x == lx0 or x == lx1) and (y == ly0 or y == ly1):
                    continue
                if x == lx0 or x == lx1 or y == ly0 or y == ly1:
                    set_px(img, x, y, br[0])
                elif y == ly0 + 1:
                    # Golden-brown baked top crust
                    set_px(img, x, y, br[5] if x < lx1 - 1 else br[4])
                elif x >= lx1 - 2:
                    # Front-right loaf end / warm crumb face
                    set_px(img, x, y, br[6] if y == ly0 + 2 else br[5])
                else:
                    # Rich rye crust side
                    set_px(img, x, y, br[4] if y < (ly0 + ly1) // 2 + 1 else br[2])
        # Diagonal flour slash / score mark on top of loaf
        if lx1 - lx0 >= 4:
            set_px(img, lx0 + 2, ly0 + 1, br[7])
            set_px(img, lx0 + 4, ly0 + 1, br[6])

    # Bottom-left loaf inside drum mouth
    draw_loaf(21, 16, 26, 21)
    # Bottom-right loaf protruding slightly onto lower rim
    draw_loaf(24, 17, 29, 21)
    # Top stacked loaf resting cleanly on top of the lower two loaves!
    draw_loaf(22, 12, 28, 16)

    # Re-enforce left inner copper rim overlap so the loaves clearly sit INSIDE the round mouth
    for y in range(10, 22):
        for x in range(19, 22):
            dx = (x + 0.5 - cx_end) / rx_out
            dy = (y + 0.5 - cy_end) / ry_out
            d_out = dx * dx + dy * dy
            dxi = (x + 0.5 - (cx_end + 0.2)) / rx_in
            dyi = (y + 0.5 - cy_end) / ry_in
            d_in = dxi * dxi + dyi * dyi
            if d_out <= 0.85 and d_in >= 0.92:
                set_px(img, x, y, cp[4] if y < 15 else cp[3])
                set_px(img, x + 1, y, cp[0])

    # Crisp bottom-front lip of the open copper rim cradling the bottom loaves
    set_px(img, 22, 22, cp[3])
    set_px(img, 23, 22, cp[3])
    set_px(img, 24, 22, cp[2])
    set_px(img, 25, 22, cp[2])
    set_px(img, 22, 23, cp[0])
    set_px(img, 23, 23, cp[0])
    set_px(img, 24, 23, cp[0])
    set_px(img, 25, 23, cp[0])

    return img


def verify_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-boulder-armchair": draw_boulder_armchair(),
        "fa-dwarven-copper-bread-drum": draw_copper_bread_drum(),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()