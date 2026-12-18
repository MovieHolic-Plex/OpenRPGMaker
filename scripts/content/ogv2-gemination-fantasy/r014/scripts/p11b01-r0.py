import math
import os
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
VALID_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def pset(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            pset(img, x, y, col)


def draw_giant_pulley_block():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadows under wooden block and ground rope coil
    fill_rect(img, 3, 28, 20, 29, ink[0])
    fill_rect(img, 5, 30, 18, 30, ink[0])
    fill_rect(img, 5, 28, 18, 29, darkwood[0])
    for y in range(23, 31):
        for x in range(14, 31):
            r_sh = math.hypot((x - 23.0) / 7.7, (y - 26.8) / 3.5)
            if r_sh <= 1.0:
                pset(img, x, y, ink[0])

    # 2. Upright rectangular 3/4 wooden pulley shell (x=2..21, y=7..28)
    # Outer wood[0] contour
    fill_rect(img, 4, 7, 19, 7, wood[0])
    pset(img, 3, 8, wood[0])
    pset(img, 20, 8, wood[0])
    fill_rect(img, 2, 9, 2, 27, wood[0])
    fill_rect(img, 21, 9, 21, 26, wood[0])
    pset(img, 20, 27, wood[0])
    fill_rect(img, 3, 28, 19, 28, wood[0])

    # Top plane (y=8..10, ~25% of shell height, lit from top-left)
    for x in range(4, 20):
        c = wood[6] if x <= 9 else (wood[5] if x <= 15 else wood[4])
        pset(img, x, 8, c)
    for x in range(3, 20):
        c = wood[6] if x <= 6 else (wood[5] if x <= 15 else wood[4])
        if x in (7, 8, 16, 17):
            c = wood[4]
        pset(img, x, 9, c)
    for x in range(3, 20):
        c = wood[5] if x <= 14 else wood[4]
        if x in (5, 6, 13, 14):
            c = wood[4]
        pset(img, x, 10, c)

    # Top-front horizontal ridge highlight (y=11)
    for x in range(3, 20):
        c = wood[6] if x <= 13 else (wood[5] if x <= 17 else wood[4])
        pset(img, x, 11, c)

    # Right 3/4 depth side face (x=20, y=9..26)
    for y in range(9, 27):
        c = wood[2] if y <= 17 else wood[1]
        if y in (12, 16, 21):
            c = wood[1] if y <= 17 else wood[0]
        pset(img, 20, y, c)
    # Side axle bolt end-cap aligned with wheel center y=19
    pset(img, 20, 18, steel[4])
    pset(img, 20, 19, steel[2])

    # Front wooden frame (left cheek x=3..5, right cheek x=17..19, top header y=12, bottom sill y=26..27)
    for y in range(12, 28):
        # Left oak cheek
        pset(img, 3, y, wood[4] if y in (16, 22, 26) else wood[5])
        pset(img, 4, y, wood[3] if y in (15, 19, 24) else wood[4])
        pset(img, 5, y, wood[2] if 13 <= y <= 25 else wood[3])
        # Right oak cheek
        pset(img, 17, y, wood[4] if 13 <= y <= 21 else wood[3])
        pset(img, 18, y, wood[2] if y in (14, 19, 24) else wood[3])
        pset(img, 19, y, wood[2] if y <= 20 else wood[1])

    # Top front header (y=12) and bottom spacer sill (y=26..27)
    for x in range(6, 17):
        pset(img, x, 12, wood[4] if x <= 11 else wood[3])
        pset(img, x, 26, wood[5] if x <= 10 else wood[4])
        pset(img, x, 27, wood[3] if x <= 11 else wood[2])

    # Four iron corner rivets on oak frame
    pset(img, 4, 13, steel[5])
    pset(img, 18, 13, steel[4])
    pset(img, 4, 26, steel[4])
    pset(img, 18, 22, steel[3])

    # 3. Iron mounting clevis strap & swivel hook on top (y=0..12)
    # Mounting strap on top plane & front header
    fill_rect(img, 9, 7, 13, 9, steel[0])
    pset(img, 10, 8, steel[5])
    pset(img, 11, 8, steel[5])
    pset(img, 12, 8, steel[3])
    pset(img, 10, 9, steel[4])
    pset(img, 11, 9, steel[3])
    pset(img, 12, 9, steel[2])
    for y in range(10, 12):
        pset(img, 10, y, steel[4])
        pset(img, 11, y, steel[3])
        pset(img, 12, y, steel[1])
    pset(img, 11, 11, steel[6])
    fill_rect(img, 10, 12, 12, 12, steel[0])

    # Forged iron hook with clear open throat (y=0..6)
    hook_pixels = {
        # y=0 top outline
        (10, 0): steel[0], (11, 0): steel[0], (12, 0): steel[0], (13, 0): steel[0], (14, 0): steel[0],
        # y=1 top arch
        (9, 1): steel[0], (10, 1): steel[6], (11, 1): steel[6], (12, 1): steel[5],
        (13, 1): steel[4], (14, 1): steel[3], (15, 1): steel[0],
        # y=2 upper bend
        (8, 2): steel[0], (9, 2): steel[5], (10, 2): steel[3], (11, 2): steel[0], (12, 2): steel[0],
        (13, 2): steel[5], (14, 2): steel[4], (15, 2): steel[2], (16, 2): steel[0],
        # y=3 open throat (x=11,12 left transparent) + left hook tip
        (8, 3): steel[0], (9, 3): steel[5], (10, 3): steel[0],
        (13, 3): steel[0], (14, 3): steel[5], (15, 3): steel[3], (16, 3): steel[0],
        # y=4 tip lower outline + right hook spine
        (8, 4): steel[0], (9, 4): steel[0],
        (13, 4): steel[0], (14, 4): steel[4], (15, 4): steel[2], (16, 4): steel[0],
        # y=5 lower sweep into shank
        (11, 5): steel[0], (12, 5): steel[4], (13, 5): steel[3], (14, 5): steel[2], (15, 5): steel[0],
        # y=6 swivel collar
        (10, 6): steel[0], (11, 6): steel[5], (12, 6): steel[3], (13, 6): steel[0],
    }
    for (hx, hy), hc in hook_pixels.items():
        pset(img, hx, hy, hc)

    # 4. Deep recessed central slot (x=6..16, y=13..25)
    fill_rect(img, 6, 13, 16, 25, darkwood[0])
    fill_rect(img, 16, 14, 16, 24, darkwood[1])

    # 5. Clear round brass sheave wheel (9x9 circle centered at (11, 19))
    cx, cy = 11, 19
    for y in range(15, 24):
        for x in range(7, 16):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 <= 20:
                if abs(dx) <= 1 and abs(dy) <= 1:
                    # Central 3x3 steel axle hub
                    if dx == -1 and dy == -1:
                        c = steel[5]
                    elif dx + dy < 0:
                        c = steel[4]
                    elif dx == 0 and dy == 0:
                        c = steel[3]
                    elif dx == 1 and dy == 1:
                        c = steel[0]
                    else:
                        c = steel[1]
                elif d2 >= 12:
                    # Outer circular brass flange rim
                    lit = dx + dy
                    if lit <= -3:
                        c = yellow[5]
                    elif lit <= 0:
                        c = yellow[4]
                    elif lit <= 2:
                        c = yellow[3]
                    else:
                        c = yellow[2]
                else:
                    # Concave inner brass dish
                    lit = dx + dy
                    if lit < 0:
                        c = yellow[1]
                    elif lit == 0:
                        c = yellow[2]
                    else:
                        c = yellow[3]
                pset(img, x, y, c)

    # 6. Hemp rope wrapping over the wheel and running down to the ground coil
    # Upper rope arch hugging the top perimeter of the 9x9 wheel (20 < d2 <= 37)
    for y in range(13, 17):
        for x in range(6, 17):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if 20 < d2 <= 37:
                if (x + y) % 3 == 0:
                    c = straw[3]
                elif dx <= 1:
                    c = straw[5] if y <= 14 else straw[4]
                else:
                    c = straw[4]
                pset(img, x, y, c)

    # Left vertical rope strand inside groove & bottom stopper knot
    for y in range(17, 22):
        pset(img, 6, y, straw[3] if y % 2 == 0 else straw[4])
    for y in range(22, 28):
        pset(img, 6, y, straw[4] if y % 2 == 1 else straw[3])
        pset(img, 7, y, straw[2] if y % 2 == 1 else straw[1])
    # Neat stopper knot at bottom-left exit (x=5..8, y=27..29)
    knot_pixels = {
        (5, 27): straw[0], (5, 28): straw[0], (6, 29): straw[0], (7, 29): straw[0], (8, 28): straw[0],
        (6, 27): straw[4], (7, 27): straw[3], (6, 28): straw[5], (7, 28): straw[2],
    }
    for (kx, ky), kc in knot_pixels.items():
        pset(img, kx, ky, kc)

    # Right vertical rope strand running off the wheel down to the ground
    for y in range(17, 22):
        pset(img, 16, y, straw[4] if y % 2 == 0 else straw[3])
    for y in range(22, 26):
        pset(img, 15, y, straw[5] if y % 2 == 0 else straw[4])
        pset(img, 16, y, straw[3] if y % 2 == 0 else straw[2])

    # Coiled rope pile on the ground (x=15..30, y=22..29)
    coil_cx, coil_cy = 22.5, 25.4
    rx, ry = 7.3, 3.2
    # Lower 3/4 rim thickness of the coil
    for y in range(23, 30):
        for x in range(15, 31):
            r_low = math.hypot((x - coil_cx) / rx, (y - (coil_cy + 0.9)) / ry)
            if r_low <= 1.04:
                pset(img, x, y, straw[0] if r_low > 0.86 else straw[1])

    # Upper concentric twisted rope rings
    for y in range(22, 30):
        for x in range(15, 31):
            r = math.hypot((x - coil_cx) / rx, (y - coil_cy) / ry)
            if r <= 1.04:
                lit_side = (x - coil_cx) + 1.6 * (y - coil_cy) < 1.4
                if r > 0.90:
                    c = straw[0]
                elif r > 0.63:
                    tw = (x - y) % 3 == 0
                    if lit_side:
                        c = straw[3] if tw else (straw[5] if y <= 24 else straw[4])
                    else:
                        c = straw[1] if tw else straw[2]
                elif r > 0.52:
                    c = straw[1] if lit_side else straw[0]
                elif r > 0.24:
                    tw = (x + y) % 3 == 0
                    if lit_side:
                        c = straw[3] if tw else (straw[5] if y <= 24 else straw[4])
                    else:
                        c = straw[1] if tw else straw[2]
                else:
                    c = straw[0]
                pset(img, x, y, c)

    # Tucked rope end in coil center
    pset(img, 22, 25, straw[4])
    pset(img, 23, 25, straw[2])

    # Seamless feed from right pulley strand (x=15..16) into left tangent of ground coil
    pset(img, 14, 25, straw[0])
    pset(img, 14, 26, straw[0])
    pset(img, 15, 24, straw[5])
    pset(img, 16, 24, straw[3])
    pset(img, 15, 25, straw[4])
    pset(img, 16, 25, straw[3])
    pset(img, 15, 26, straw[4])
    pset(img, 16, 26, straw[4])
    pset(img, 17, 27, straw[3])

    return img


def rasterize_polygon(w, h, pts):
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon(pts, fill=255, outline=255)
    s = set()
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x, y)) > 0:
                s.add((x, y))
    return s


def draw_single_tricorne(img, poly_pts, corners, crown_center, is_top_hat=False):
    w, h = img.size
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    upper = rasterize_polygon(w, h, poly_pts)
    for cx_pt, cy_pt in corners:
        if 0 <= cx_pt < w and 0 <= cy_pt < h:
            upper.add((cx_pt, cy_pt))

    cx = sum(p[0] for p in corners) / 3.0
    cy = sum(p[1] for p in corners) / 3.0
    wall_h = 2

    wall = set()
    for x, y in upper:
        for dy in range(1, wall_h + 1):
            if 0 <= y + dy < h and (x, y + dy) not in upper:
                wall.add((x, y + dy))

    hat_all = upper | wall

    # 1. Floor contact shadow (lower hats) or inter-hat cast shadow (top hat)
    for x, y in upper:
        sy = y + wall_h + 1
        if 0 <= sy < h and (x, sy) not in hat_all:
            cur_a = img.getpixel((x, sy))[3]
            if not is_top_hat and cur_a == 0:
                pset(img, x, sy, ink[0])
            elif is_top_hat and cur_a == 255:
                pset(img, x, sy, kuro[0])

    # 2. Dark material outline around exposed upper gold-trimmed brim against transparent background
    for x, y in upper:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in hat_all:
                if img.getpixel((nx, ny))[3] == 0:
                    pset(img, nx, ny, yellow[0])

    # 3. 3/4 vertical black felt upturned front brim wall
    for x, y in wall:
        is_bottom_or_side = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) not in hat_all:
                is_bottom_or_side = True
                break
        if is_bottom_or_side:
            pset(img, x, y, kuro[0])
        else:
            if abs(x - cx) <= 0.6:
                c = kuro[3]
            elif x < cx:
                c = kuro[3] if (x, y - 1) in upper else kuro[2]
            else:
                c = kuro[1]
            pset(img, x, y, c)

    # Vertical pinch crease highlight directly under visible upturned corners
    for pcx, pcy in corners:
        if (pcx, pcy + 1) in wall:
            pset(img, pcx, pcy + 1, kuro[3] if pcx <= cx + 1 else kuro[2])
        if (pcx, pcy + 2) in wall:
            pset(img, pcx, pcy + 2, kuro[0])

    # 4. Dark pinched inner brim cavity on upper plane
    for x, y in upper:
        c = kuro[1] if (x > cx + 1 and y < cy) else kuro[0]
        pset(img, x, y, c)

    # 5. Continuous 1px gold trim tracing the 3-cornered upper brim perimeter
    border = set()
    for x, y in upper:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in upper:
                border.add((x, y))
                break

    for x, y in border:
        min_corner_dist = min(abs(x - px) + abs(y - py) for px, py in corners)
        if min_corner_dist == 0:
            c = yellow[5] if x <= cx + 3 else yellow[4]
        elif min_corner_dist == 1:
            c = yellow[4] if x <= cx + 3 else yellow[3]
        else:
            lit = (x - cx) + 1.2 * (y - cy)
            if lit < -1.0:
                c = yellow[3] if (x + y) % 3 == 0 else yellow[4]
            elif lit <= 3.0:
                c = yellow[4] if (x + y) % 4 == 0 else yellow[3]
            else:
                c = yellow[2] if (x + y) % 2 == 0 else yellow[3]
        pset(img, x, y, c)

    # 6. Rounded 3D black wool crown dome surrounded by inner dark moat
    kx, ky = crown_center
    crown_offsets = [
        (-1, -1, kuro[4]), (0, -1, kuro[3]), (1, -1, kuro[2]),
        (-2, 0, kuro[3]), (-1, 0, kuro[4]), (0, 0, kuro[3]), (1, 0, kuro[2]), (2, 0, kuro[1]),
        (-1, 1, kuro[2]), (0, 1, kuro[2]), (1, 1, kuro[1]),
    ]
    for dx, dy, col in crown_offsets:
        px, py = kx + dx, ky + dy
        if (px, py) in upper and (px, py) not in border:
            pset(img, px, py, col)


def draw_tricorn_hat_pile():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Hat 1: Bottom-left black tricorne hat (3 clear corners: (5,4), (2,10), (12,13))
    poly1 = [(5, 4), (9, 5), (13, 7), (15, 10), (12, 13), (7, 12), (2, 10), (3, 7)]
    corners1 = [(5, 4), (2, 10), (12, 13)]
    draw_single_tricorne(img, poly1, corners1, crown_center=(7, 8), is_top_hat=False)

    # Hat 2: Bottom-right black tricorne hat loosely overlapping Hat 1 (3 clear corners: (26,3), (29,10), (19,13))
    poly2 = [(26, 3), (28, 6), (29, 10), (24, 12), (19, 13), (15, 10), (16, 7), (21, 4)]
    corners2 = [(26, 3), (29, 10), (19, 13)]
    draw_single_tricorne(img, poly2, corners2, crown_center=(24, 8), is_top_hat=False)

    # Hat 3: Top black tricorne hat perched loosely atop Hats 1 & 2 (3 clear corners: (9,1), (21,1), (15,9))
    poly3 = [(9, 1), (13, 2), (17, 2), (21, 1), (19, 5), (15, 9), (11, 5)]
    corners3 = [(9, 1), (21, 1), (15, 9)]
    draw_single_tricorne(img, poly3, corners3, crown_center=(15, 5), is_top_hat=True)

    return img


def validate_and_save(img, out_path, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            raise ValueError(f"RGB {(r, g, b)} not in locked palette at pixel index {idx}")

    img.save(out_path, "PNG")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giant-pulley-block", (32, 32), draw_giant_pulley_block()),
        ("fa-tricorn-hat-pile", (32, 16), draw_tricorn_hat_pile()),
    ]
    for sprite_id, size, image in sprites:
        validate_and_save(image, os.path.join(out_dir, f"{sprite_id}.png"), size)


if __name__ == "__main__":
    main()