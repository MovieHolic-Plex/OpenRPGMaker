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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}
TRANSPARENT = (0, 0, 0, 0)


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def pget(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return TRANSPARENT


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_coin(img, x, y, shadow=True):
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    ink = PAL["ink"]
    if shadow:
        pset(img, x + 1, y + 2, ink[0])
        pset(img, x + 2, y + 2, ink[0])
    # 3x2 3/4 top-down silver coin
    pset(img, x, y, wh[6])
    pset(img, x + 1, y, cw[4])
    pset(img, x + 2, y, st[4])
    pset(img, x, y + 1, st[2])
    pset(img, x + 1, y + 1, st[1])
    pset(img, x + 2, y + 1, st[0])


def make_plundered_silver():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    red = PAL["red"]
    maple = PAL["maple"]
    yel = PAL["yellow"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]

    # 1. Contact shadow under cloth and outer coins
    hline(img, 4, 27, 14, ink[0])
    hline(img, 7, 24, 15, ink[0])
    hline(img, 26, 29, 13, ink[0])
    pset(img, 2, 13, ink[0])
    pset(img, 3, 13, ink[0])

    # 2. Folded scarlet cloth (3/4 top plane y=6..12, layered front folds y=12..14)
    cloth_rows = {
        6: (6, 24),
        7: (5, 25),
        8: (4, 26),
        9: (3, 27),
        10: (3, 28),
        11: (2, 28),
        12: (2, 28),
        13: (3, 27),
    }
    for y, (x0, x1) in cloth_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 6:
                col = maple[0]
            else:
                # Base top-left to bottom-right cloth shading + diagonal drape folds
                fold_wave = (x + y * 2) % 7
                if x < 11:
                    col = red[4] if fold_wave in (0, 1) else red[3]
                elif x < 20:
                    col = red[3] if fold_wave in (0, 1, 2) else red[2]
                else:
                    col = red[2] if fold_wave in (0, 1) else red[1]
            pset(img, x, y, col)

    # Highlighted top-left cloth crease & front folded ridge (y=12)
    hline(img, 7, 14, 6, maple[1])
    pset(img, 4, 9, red[4])
    pset(img, 5, 10, red[4])
    pset(img, 3, 11, red[5])
    pset(img, 4, 11, red[4])
    for x in range(3, 28):
        if x in (3, 4, 5, 9, 10, 11, 12, 18, 19):
            pset(img, x, 12, red[4] if x < 14 else red[3])
        elif x < 21:
            pset(img, x, 12, red[3])
        else:
            pset(img, x, 12, red[2])
    pset(img, 2, 12, maple[0])
    pset(img, 28, 12, maple[0])

    # Lower folded cloth layer & wavy front hem (y=13..14)
    for x in range(4, 27):
        if x in (8, 9, 10, 11, 12, 18, 19, 20, 21):
            # Protruding lower scarlet ruffle fold
            pset(img, x, 13, red[3] if x < 14 else red[2])
            pset(img, x, 14, maple[0])
        else:
            # Recessed crease between upper & lower cloth folds
            pset(img, x, 13, red[0] if x < 18 else maple[0])
            pset(img, x, 14, ink[0])

    # Gold embroidered corner tassels on the scarlet cloth
    pset(img, 3, 12, yel[4])
    pset(img, 3, 13, yel[2])
    pset(img, 27, 12, yel[3])
    pset(img, 27, 13, yel[1])

    # Cast shadows on cloth under platters and goblets
    draw.rectangle([5, 9, 26, 11], fill=red[1])
    hline(img, 6, 25, 11, red[0])
    hline(img, 14, 25, 10, red[0])

    # 3. Tipped upright scalloped silver tray (leaning at back-center x=12..21, y=1..9)
    cx, cy = 16.6, 5.1
    cos_a = math.cos(math.radians(-28))
    sin_a = math.sin(math.radians(-28))
    rx, ry = 4.3, 3.3

    # Back/bottom 1px rim thickness of tilted tray
    for y in range(1, 11):
        for x in range(12, 23):
            dx = (x - 0.8) - cx
            dy = (y - 0.8) - cy
            u = (dx * cos_a + dy * sin_a) / rx
            v = (-dx * sin_a + dy * cos_a) / ry
            theta = math.atan2(v, u)
            scallop = 1.0 + 0.08 * math.cos(6.0 * theta)
            d = math.hypot(u, v) / scallop
            if d <= 1.03:
                pset(img, x, y, st[0] if (x + y > 23) else st[1])

    # Front scalloped face of tilted silver tray
    for y in range(1, 10):
        for x in range(12, 22):
            dx = x - cx
            dy = y - cy
            u = (dx * cos_a + dy * sin_a) / rx
            v = (-dx * sin_a + dy * cos_a) / ry
            theta = math.atan2(v, u)
            scallop = 1.0 + 0.09 * math.cos(6.0 * theta)
            d = math.hypot(u, v) / scallop
            if d <= 1.02:
                if d > 0.72:
                    # Scalloped bright outer rim
                    if u + v < 0.25:
                        crest = math.cos(6.0 * theta) > 0.0
                        col = wh[6] if crest else cw[4]
                    elif u + v < 0.75:
                        col = cw[3]
                    else:
                        col = st[4]
                else:
                    # Concave shiny inner dish with diagonal specular band
                    band = u * 0.7 + v * 0.9
                    if -0.22 <= band <= 0.14:
                        col = wh[6] if band < -0.04 else cw[4]
                    elif band < -0.22:
                        col = st[3] if band < -0.45 else cw[2]
                    else:
                        col = st[4] if band < 0.42 else st[2]
                pset(img, x, y, col)

    # Crisp dark/mid outer edge pixels on top-left so scallops stay sharp without black boxing
    pset(img, 16, 1, st[2])
    pset(img, 18, 1, st[2])
    pset(img, 13, 4, st[2])
    pset(img, 21, 4, st[0])
    pset(img, 21, 5, st[0])
    pset(img, 20, 7, st[0])

    # 4. Stack of two horizontal nested oval silver platters (x=4..15, y=5..12)
    # Bottom platter (Platter 1: x=4..15, y=8..12)
    hline(img, 6, 13, 12, st[0])
    pset(img, 5, 11, st[0])
    pset(img, 6, 11, cw[3])
    pset(img, 7, 11, cw[4])
    pset(img, 8, 11, st[5])
    pset(img, 9, 11, st[4])
    pset(img, 10, 11, st[4])
    pset(img, 11, 11, st[3])
    pset(img, 12, 11, st[2])
    pset(img, 13, 11, st[1])
    pset(img, 14, 11, st[0])

    pset(img, 4, 10, st[1])
    pset(img, 5, 10, wh[6])
    pset(img, 6, 10, wh[6])
    pset(img, 7, 10, cw[5])
    pset(img, 8, 10, cw[4])
    pset(img, 9, 10, cw[3])
    pset(img, 10, 10, st[5])
    pset(img, 11, 10, st[4])
    pset(img, 12, 10, st[3])
    pset(img, 13, 10, st[4])
    pset(img, 14, 10, st[2])
    pset(img, 15, 10, st[0])

    pset(img, 4, 9, st[2])
    pset(img, 5, 9, cw[4])
    pset(img, 14, 9, st[3])
    pset(img, 15, 9, st[0])

    # Separating shadow under top nested platter
    hline(img, 6, 8, 9, st[1])
    hline(img, 9, 13, 9, st[0])

    # Top nested platter (Platter 2: x=5..14, y=5..8)
    # Back rim (y=5)
    pset(img, 7, 5, st[2])
    pset(img, 8, 5, cw[4])
    pset(img, 9, 5, wh[6])
    pset(img, 10, 5, cw[5])
    pset(img, 11, 5, cw[3])
    pset(img, 12, 5, st[2])

    # Upper inner well + left/right rims (y=6)
    pset(img, 5, 6, st[2])
    pset(img, 6, 6, wh[6])
    pset(img, 7, 6, st[3])
    pset(img, 8, 6, st[2])
    pset(img, 9, 6, cw[3])
    pset(img, 10, 6, wh[6])
    pset(img, 11, 6, st[3])
    pset(img, 12, 6, st[2])
    pset(img, 13, 6, cw[3])
    pset(img, 14, 6, st[0])

    # Lower inner well + left/right rims (y=7)
    pset(img, 5, 7, st[1])
    pset(img, 6, 7, cw[5])
    pset(img, 7, 7, st[3])
    pset(img, 8, 7, wh[6])
    pset(img, 9, 7, cw[4])
    pset(img, 10, 7, st[4])
    pset(img, 11, 7, st[3])
    pset(img, 12, 7, st[2])
    pset(img, 13, 7, st[4])
    pset(img, 14, 7, st[0])

    # Bright front rim of top platter (y=8)
    pset(img, 5, 8, st[0])
    pset(img, 6, 8, cw[4])
    pset(img, 7, 8, wh[6])
    pset(img, 8, 8, wh[6])
    pset(img, 9, 8, cw[5])
    pset(img, 10, 8, cw[3])
    pset(img, 11, 8, st[5])
    pset(img, 12, 8, st[3])
    pset(img, 13, 8, st[1])
    pset(img, 14, 8, st[0])

    # 5. Small tipped silver goblet resting on cloth in front (x=16..21, y=9..12)
    # Foot & stem on left (x=16..18), flared cup mouth facing right (x=19..21)
    pset(img, 16, 9, st[3])
    pset(img, 16, 10, wh[6])
    pset(img, 16, 11, st[2])
    pset(img, 16, 12, st[0])
    pset(img, 17, 10, cw[3])
    pset(img, 17, 11, st[0])
    pset(img, 18, 10, wh[6])
    pset(img, 18, 11, st[1])

    pset(img, 19, 9, cw[4])
    pset(img, 20, 9, wh[6])
    pset(img, 21, 9, st[3])
    pset(img, 19, 10, wh[6])
    pset(img, 20, 10, cw[3])
    pset(img, 21, 10, st[1])  # dark hollow cup interior
    pset(img, 19, 11, st[4])
    pset(img, 20, 11, st[3])
    pset(img, 21, 11, st[2])
    hline(img, 19, 21, 12, st[0])

    # 6. Upright shiny silver goblet on right (x=22..26, y=2..10)
    # Elliptical rim & dark interior (y=2..4)
    pset(img, 23, 2, cw[3])
    pset(img, 24, 2, cw[4])
    pset(img, 25, 2, st[4])

    pset(img, 22, 3, st[2])
    pset(img, 23, 3, st[2])
    pset(img, 24, 3, st[1])
    pset(img, 25, 3, st[2])
    pset(img, 26, 3, st[0])

    pset(img, 22, 4, st[1])
    pset(img, 23, 4, wh[6])
    pset(img, 24, 4, cw[5])
    pset(img, 25, 4, cw[3])
    pset(img, 26, 4, st[0])

    # Rounded chalice bowl (y=5..7)
    pset(img, 22, 5, st[1])
    pset(img, 23, 5, wh[6])
    pset(img, 24, 5, cw[3])
    pset(img, 25, 5, st[3])
    pset(img, 26, 5, st[0])

    pset(img, 22, 6, st[1])
    pset(img, 23, 6, cw[5])
    pset(img, 24, 6, st[5])
    pset(img, 25, 6, st[2])
    pset(img, 26, 6, st[0])

    pset(img, 23, 7, st[2])
    pset(img, 24, 7, cw[4])
    pset(img, 25, 7, st[0])

    # Knopped stem (y=8)
    pset(img, 23, 8, st[1])
    pset(img, 24, 8, wh[6])
    pset(img, 25, 8, st[0])

    # 3/4 oval foot (y=9..10)
    pset(img, 22, 9, st[1])
    pset(img, 23, 9, wh[6])
    pset(img, 24, 9, cw[3])
    pset(img, 25, 9, st[3])
    pset(img, 26, 9, st[0])
    pset(img, 22, 10, st[0])
    pset(img, 23, 10, st[2])
    pset(img, 24, 10, st[1])
    pset(img, 25, 10, st[0])

    # 7. Scattered gleaming silver coins
    draw_coin(img, 1, 11, shadow=False)
    draw_coin(img, 5, 13, shadow=True)
    draw_coin(img, 14, 13, shadow=True)
    draw_coin(img, 24, 11, shadow=False)
    draw_coin(img, 28, 10, shadow=True)
    draw_coin(img, 27, 12, shadow=True)

    return img


def point_in_triangle(px, py, ax, ay, bx, by, cx, cy):
    d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
    d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
    d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y)


def make_deck_quilt():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)

    ink = PAL["ink"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    straw = PAL["straw"]
    cha = PAL["cha"]
    aka = PAL["aka"]
    brick = PAL["brick"]

    def x_bounds(y):
        t = max(0.0, min(1.0, (y - 2.0) / 23.0))
        xl = int(round(4.0 - 2.0 * t))
        xr = int(round(43.0 + 2.0 * t))
        return xl, xr

    # 1. Base patchwork interior (4 cols x 3 rows of foreshortened square sail canvas patches)
    row_ranges = [(4, 9), (11, 16), (18, 23)]
    h_seams = {10, 17}

    for y in range(4, 24):
        xl_out, xr_out = x_bounds(y)
        xl = xl_out + 3
        xr = xr_out - 3
        w = xr - xl
        v1 = xl + int(round(w * 0.25))
        v2 = xl + int(round(w * 0.50))
        v3 = xl + int(round(w * 0.75))
        v_seams = {v1, v2, v3}

        if y in h_seams:
            for x in range(xl, xr + 1):
                pset(img, x, y, cha[1] if x not in v_seams else cha[0])
            continue

        # Determine row index and local y inside patch
        r_idx = 0
        py_local = 0
        py_h = 6
        for idx, (ry0, ry1) in enumerate(row_ranges):
            if ry0 <= y <= ry1:
                r_idx = idx
                py_local = y - ry0
                py_h = ry1 - ry0 + 1
                break

        col_spans = [
            (0, xl, v1 - 1),
            (1, v1 + 1, v2 - 1),
            (2, v2 + 1, v3 - 1),
            (3, v3 + 1, xr),
        ]

        for vx in v_seams:
            pset(img, vx, y, cha[1])

        for c_idx, cx0, cx1 in col_spans:
            pw = max(1, cx1 - cx0 + 1)
            is_cream = ((r_idx + c_idx) % 2 == 0)
            # Subtle patch-to-patch sailcloth weathering variation
            alt_tone = ((r_idx * 3 + c_idx) % 3 == 1)

            for x in range(cx0, cx1 + 1):
                px_local = x - cx0
                top_edge = (py_local == 0)
                bot_edge = (py_local == py_h - 1)
                left_edge = (px_local == 0)
                right_edge = (px_local == pw - 1)

                # Global top-left lighting bias
                global_dark = 1 if (x + y > 44) else 0
                weave = ((x * 3 + y * 5) % 7 == 0)
                weave_hi = ((x * 5 + y * 3) % 11 == 0)

                if is_cream:
                    ramp = kinari if alt_tone else cream
                    max_i = len(ramp) - 1
                    base_i = max_i - 2 - global_dark
                    if (top_edge or left_edge) and not (bot_edge or right_edge):
                        idx_c = min(max_i, base_i + 1 + (1 if (top_edge and left_edge) else 0))
                    elif bot_edge or right_edge:
                        idx_c = max(1, base_i - 1)
                    else:
                        idx_c = base_i - (1 if weave else 0) + (1 if weave_hi else 0)
                    pset(img, x, y, ramp[max(1, min(max_i, idx_c))])
                else:
                    ramp = brick if alt_tone else aka
                    max_i = len(ramp) - 1
                    base_i = 4 - global_dark
                    if (top_edge or left_edge) and not (bot_edge or right_edge):
                        idx_c = min(max_i - 1, base_i + 1 + (1 if (top_edge and left_edge) else 0))
                    elif bot_edge or right_edge:
                        idx_c = max(1, base_i - 1)
                    else:
                        idx_c = base_i - (1 if weave else 0) + (1 if weave_hi else 0)
                    pset(img, x, y, ramp[max(1, min(max_i - 1, idx_c))])

    # 2. Rope/twine cross-stitches along interior patchwork seams
    for y_seam in (10, 17):
        xl_out, xr_out = x_bounds(y_seam)
        xl, xr = xl_out + 3, xr_out - 3
        w = xr - xl
        v_list = [
            xl + int(round(w * 0.25)),
            xl + int(round(w * 0.50)),
            xl + int(round(w * 0.75)),
        ]
        for x in range(xl + 2, xr - 1, 3):
            if all(abs(x - vx) > 1 for vx in v_list):
                st_col = straw[5] if (x + y_seam < 40) else straw[4]
                pset(img, x, y_seam, st_col)
                pset(img, x, y_seam - 1, straw[3])
        # Corner X-tack stitches at seam intersections
        for vx in v_list:
            pset(img, vx, y_seam, straw[5])
            pset(img, vx - 1, y_seam - 1, straw[4])
            pset(img, vx + 1, y_seam + 1, straw[3])

    for y in range(5, 23, 3):
        if y in (9, 10, 11, 16, 17, 18):
            continue
        xl_out, xr_out = x_bounds(y)
        xl, xr = xl_out + 3, xr_out - 3
        w = xr - xl
        for frac in (0.25, 0.50, 0.75):
            vx = xl + int(round(w * frac))
            pset(img, vx, y, straw[5] if (vx + y < 42) else straw[4])
            pset(img, vx - 1, y, straw[3])

    # 3. Dark tarred-canvas binding & twisted hemp rope-stitched outer edges
    # Top binding (y=2..3) + whip-stitches at y=4
    xl2, xr2 = x_bounds(2)
    xl3, xr3 = x_bounds(3)
    hline(img, xl2, xr2, 2, cha[0])
    for x in range(xl3 + 1, xr3):
        phase = x % 3
        if phase == 0:
            pset(img, x, 3, straw[5])
            pset(img, x, 2, straw[1])
        elif phase == 1:
            pset(img, x, 3, straw[4])
            pset(img, x, 4, straw[3])  # rope whip-stitch onto canvas
        else:
            pset(img, x, 3, cha[1])

    # Left and right bindings (y=3..24)
    for y in range(3, 25):
        xl_out, xr_out = x_bounds(y)
        phase = y % 3
        # Left binding (lit from top-left)
        pset(img, xl_out, y, cha[0] if phase == 2 else straw[1])
        if phase == 0:
            pset(img, xl_out + 1, y, straw[5])
            pset(img, xl_out + 2, y, cha[2])
        elif phase == 1:
            pset(img, xl_out + 1, y, straw[4])
            pset(img, xl_out + 2, y, straw[4])  # whip-stitch inward
        else:
            pset(img, xl_out + 1, y, cha[1])
            pset(img, xl_out + 2, y, cha[2])

        # Right binding (shaded right side)
        pset(img, xr_out, y, cha[0])
        if phase == 0:
            pset(img, xr_out - 1, y, straw[3])
            pset(img, xr_out - 2, y, cha[1])
        elif phase == 1:
            pset(img, xr_out - 1, y, straw[2])
            pset(img, xr_out - 2, y, straw[3])  # whip-stitch inward
        else:
            pset(img, xr_out - 1, y, cha[1])
            pset(img, xr_out - 2, y, cha[1])

    # Front 3/4 face: dark binding + spiraled rope edge + padded quilt depth (y=24..28)
    xl_f, xr_f = x_bounds(25)
    for x in range(xl_f, xr_f + 1):
        if x == xl_f or x == xr_f:
            for yy in range(24, 29):
                pset(img, x, yy, cha[0])
            continue
        p_top = x % 3
        p_bot = (x - 1) % 3
        # y=24: inner front seam + vertical whip-stitches
        if p_top == 1 and (xl_f + 2 < x < xr_f - 2):
            pset(img, x, 24, straw[4])
            pset(img, x, 23, straw[3])
        else:
            pset(img, x, 24, cha[2] if x < 24 else cha[1])

        # y=25: upper lit rope twist ridge
        if p_top == 0:
            pset(img, x, 25, straw[5] if x < 28 else straw[4])
        elif p_top == 1:
            pset(img, x, 25, straw[4] if x < 28 else straw[3])
        else:
            pset(img, x, 25, cha[2])

        # y=26: lower spiral rope twist on front face
        if p_bot == 0:
            pset(img, x, 26, straw[3])
        elif p_bot == 1:
            pset(img, x, 26, straw[2])
        else:
            pset(img, x, 26, cha[1])

        # y=27: thick lower quilted binding front face
        pset(img, x, 27, cha[2] if (x < 20 and x % 4 != 0) else cha[1])
        # y=28: dark bottom outline of binding
        pset(img, x, 28, cha[0])

    # Contact shadow under front face and right edge
    hline(img, xl_f + 2, 31, 29, ink[0])
    for y in range(5, 15):
        _, xr_out = x_bounds(y)
        pset(img, xr_out + 1, y, ink[0])

    # 4. Folded-over bottom-right corner along clean diagonal x + y = 59
    # Cut out lifted corner (x + y > 59 becomes transparent, except 1px contact shadow)
    for y in range(0, 32):
        for x in range(0, 48):
            if x + y > 59:
                pset(img, x, y, TRANSPARENT)

    # Contact shadow on deck directly under the lifted diagonal fold (x + y == 60)
    for y in range(15, 30):
        x = 60 - y
        if 31 <= x <= 45:
            pset(img, x, y, ink[0])

    # Flap triangle vertices: A=(31, 28), B=(45, 14), C_tip=(30, 15)
    ax, ay = 31, 28
    bx, by = 45, 14
    tx, ty = 30, 15

    # Cast shadow from folded flap onto adjacent quilt patches (2px band left & above flap)
    for y in range(12, 28):
        for x in range(27, 45):
            if x + y <= 59 and not point_in_triangle(x, y, ax, ay, bx, by, tx, ty):
                d_left = dist_to_segment(x, y, tx, ty, ax, ay)
                d_top = dist_to_segment(x, y, tx, ty, bx, by)
                if min(d_left, d_top) <= 1.8:
                    cur = pget(img, x, y)
                    if cur[3] == 255:
                        # Darken using matching dark ramp shades
                        if cur in cream or cur in kinari or cur in straw:
                            pset(img, x, y, cream[1] if min(d_left, d_top) > 1.0 else cream[0])
                        elif cur in aka or cur in brick:
                            pset(img, x, y, aka[1] if min(d_left, d_top) > 1.0 else aka[0])
                        else:
                            pset(img, x, y, cha[0])

    # Render the folded triangular flap (pale weathered sailcloth underside + rope-stitched binding)
    for y in range(13, 29):
        for x in range(29, 46):
            if x + y > 59:
                continue
            if point_in_triangle(x, y, ax, ay, bx, by, tx, ty):
                d_left = dist_to_segment(x, y, tx, ty, ax, ay)
                d_top = dist_to_segment(x, y, tx, ty, bx, by)
                d_edge = min(d_left, d_top)
                s = x + y  # 59 is outer fold line, 58 is lower roll, 57 is bright fold crest

                if d_edge <= 0.85:
                    # Outer dark outline of flipped binding
                    pset(img, x, y, cha[0])
                elif d_edge <= 2.1:
                    # Flipped binding with twisted hemp rope stitches
                    twist = (x + y * 2) % 3
                    if twist == 0:
                        pset(img, x, y, straw[5] if d_top < d_left else straw[4])
                    elif twist == 1:
                        pset(img, x, y, straw[3])
                    else:
                        pset(img, x, y, cha[2] if d_top < d_left else cha[1])
                else:
                    # Underside sailcloth backing + 3D rolled diagonal fold crease
                    if s == 59:
                        pset(img, x, y, cream[0])
                    elif s == 58:
                        pset(img, x, y, cream[2])
                    elif s == 57:
                        pset(img, x, y, cream[6])
                    else:
                        # Interior underside canvas with subtle weave & faint stitched seam
                        if (x - y) == 15:
                            pset(img, x, y, cream[2])
                        elif (x - y) == 16 and (x + y) % 3 == 0:
                            pset(img, x, y, straw[5])
                        elif (x * 3 + y * 2) % 6 == 0:
                            pset(img, x, y, cream[3])
                        elif x + y < 52:
                            pset(img, x, y, cream[5])
                        else:
                            pset(img, x, y, cream[4])

    # Reinforce crisp binding ends along the fold corners A=(31,28), B=(45,14), tip=(30,15)
    pset(img, 30, 15, cha[0])
    pset(img, 31, 15, straw[5])
    pset(img, 31, 16, straw[4])
    pset(img, 31, 28, cha[0])
    pset(img, 32, 27, cha[1])
    pset(img, 45, 14, cha[0])
    pset(img, 44, 15, cha[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-plundered-silver", (32, 16), make_plundered_silver()),
        ("fa-pirate-deck-quilt", (48, 32), make_deck_quilt()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()