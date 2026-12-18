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


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_accordion_camp_mattress():
    """32x16: A russet felt mattress lies half unfolded, with three thick zigzag
    folds at one end and a broad flat sleeping surface at the other."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    aka = PAL["aka"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadow underneath folds and flat section
    hline(img, 2, 29, 14, ink[0])
    put(img, 1, 14, pav[0])
    put(img, 30, 13, pav[0])
    put(img, 29, 14, pav[0])

    # Left outer outline of Fold 1 (x = 1)
    vline(img, 1, 5, 13, aka[0])

    # Three thick zigzag accordion folds across x = 2..13
    # Peaks at x = 3, 7, 11; valleys at x = 5, 9, 13; lit slopes at x = 2, 6, 10; shaded slopes at x = 4, 8, 12
    fold_cols = [
        # (x, yb_out, yf_top, top_col, crest_col, edge1, edge2, cavity_type)
        (2, 3, 9, aka[5], aka[6], aka[4], aka[3], "left_toe"),
        (3, 1, 7, aka[5], aka[6], aka[4], aka[3], "peak"),
        (4, 2, 8, aka[3], aka[4], aka[3], aka[2], "slope"),
        (5, 4, 10, aka[2], aka[4], aka[3], aka[2], "trough"),
        (6, 2, 8, aka[5], aka[6], aka[4], aka[3], "slope"),
        (7, 1, 7, aka[5], aka[6], aka[4], aka[3], "peak"),
        (8, 2, 8, aka[3], aka[4], aka[3], aka[2], "slope"),
        (9, 4, 10, aka[2], aka[4], aka[3], aka[2], "trough"),
        (10, 2, 8, aka[5], aka[6], aka[4], aka[3], "slope"),
        (11, 1, 7, aka[5], aka[6], aka[4], aka[3], "peak"),
        (12, 2, 8, aka[3], aka[4], aka[3], aka[2], "slope"),
        (13, 4, 10, aka[2], aka[4], aka[3], aka[2], "trough"),
    ]

    for x, yb, yf, top_c, crest_c, e1, e2, ctype in fold_cols:
        # Back outline
        put(img, x, yb, aka[0])
        # Receding 3/4 top surface of each accordion ridge/valley
        for y in range(yb + 1, yf):
            c = top_c
            if ctype == "peak" and y in (yb + 1, yb + 2):
                c = aka[6]
            elif ctype == "trough" and y == yb + 1:
                c = aka[1]
            elif ctype == "slope" and top_c == aka[5] and (x + y) % 3 == 0:
                c = aka[4]
            put(img, x, y, c)

        # Front zigzag thickness of the thick russet felt (3 px thick ribbon + outline)
        put(img, x, yf, crest_c)
        put(img, x, yf + 1, e1)
        put(img, x, yf + 2, e2)
        put(img, x, yf + 3, aka[0])

        # Deep recessed underside cavities under lifted zigzag arches
        if ctype == "peak":
            put(img, x, 11, aka[1])
            put(img, x, 12, aka[1])
            put(img, x, 13, aka[0])
        elif ctype == "slope":
            put(img, x, 12, aka[1])
            put(img, x, 13, aka[0])
        elif ctype == "left_toe":
            put(img, x, 13, aka[0])

    # Broad flat sleeping surface on the right: x = 14..29, right rounded end at x = 30
    for x in range(14, 30):
        # Back outline (slightly rounded corner at x = 29)
        if x < 29:
            put(img, x, 4, aka[0])
        else:
            put(img, x, 5, aka[0])

        # Top sleeping plane (y = 5..9)
        for y in range(5, 10):
            if x == 29 and y == 5:
                continue
            # Top-left warm felt lighting with subtle fold panel seams at x = 19, 24
            if x == 14:
                c = aka[3]  # soft cast shadow next to Fold 3
            elif x in (19, 24):
                c = aka[3] if y > 5 else aka[4]  # unfolded panel score line
            elif y == 5 and x < 27:
                c = aka[5]  # back-top rim light
            elif x < 21 and y < 8:
                c = aka[5] if (x * 3 + y) % 7 == 0 else aka[4]
            elif x > 26 and y > 7:
                c = aka[3]
            else:
                c = aka[4]
            put(img, x, y, c)

        # Subtle wool felt tufted dimples on the flat panels
        for tx in (16, 21, 26):
            if x == tx:
                put(img, x, 7, aka[3])
            elif x == tx + 1:
                put(img, x, 7, aka[5])

        # Front top bevel highlight (y = 10)
        if x in (19, 24):
            put(img, x, 10, aka[4])
        elif x == 29:
            put(img, x, 10, aka[4])
        else:
            put(img, x, 10, aka[5])

        # Front vertical thickness of flat felt slab (y = 11..12) and bottom outline (y = 13)
        if x in (19, 24):
            put(img, x, 11, aka[2])
            put(img, x, 12, aka[1])
        else:
            put(img, x, 11, aka[3] if x < 26 else aka[2])
            put(img, x, 12, aka[2] if x < 27 else aka[1])
        put(img, x, 13, aka[0])

    # Right outer end outline (x = 30)
    vline(img, 30, 6, 12, aka[0])

    return img


def draw_cradle_water_cask():
    """48x32: A pale horizontal water cask rests between two curved wooden runners,
    with a blue bung on top and a thick pouring lip in the near round end."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    hline(img, 6, 12, 29, ink[0])
    hline(img, 5, 12, 30, ink[0])
    put(img, 5, 30, pav[0])

    hline(img, 35, 41, 29, ink[0])
    hline(img, 35, 42, 30, ink[0])
    put(img, 42, 30, pav[0])

    hline(img, 13, 34, 29, ink[0])
    hline(img, 14, 33, 30, ink[0])
    put(img, 13, 30, pav[0])
    put(img, 34, 30, pav[0])

    # 2. Low recessed wooden cradle cross-bar connecting the two runners beneath the cask
    hline(img, 10, 37, 26, wood[0])
    for x in range(10, 38):
        c27 = wood[3] if x < 16 else (wood[2] if x < 32 else wood[1])
        c28 = wood[2] if x < 16 else wood[1]
        put(img, x, 27, c27)
        put(img, x, 28, c28)
    hline(img, 10, 37, 29, wood[0])

    # 3. Back upturned curved scroll tails & rear cradle arms of left and right runners
    def draw_runner_back(is_right):
        def mx(x):
            return 47 - x if is_right else x

        top_hi = wood[4] if is_right else wood[6]
        top_mid = wood[3] if is_right else wood[5]
        side_mid = wood[2] if is_right else wood[4]
        side_dk = wood[1] if is_right else wood[3]

        # Upturned back scroll tip (y = 7..11)
        for x in range(6, 9):
            put(img, mx(x), 7, wood[0])
        put(img, mx(5), 8, wood[0])
        put(img, mx(6), 8, top_hi)
        put(img, mx(7), 8, top_mid)
        put(img, mx(8), 8, side_mid)
        put(img, mx(9), 8, wood[0])

        put(img, mx(5), 9, wood[0])
        put(img, mx(6), 9, top_mid)
        put(img, mx(7), 9, side_mid)
        put(img, mx(8), 9, side_dk)
        put(img, mx(9), 9, wood[0])

        put(img, mx(5), 10, wood[0])
        put(img, mx(6), 10, side_mid)
        put(img, mx(7), 10, side_dk)
        put(img, mx(8), 10, wood[2])
        put(img, mx(9), 10, wood[0])

        # Sweeping downward into rear cradle bolster arm (y = 11..15)
        for y in range(11, 16):
            put(img, mx(5), y, wood[0])
            put(img, mx(6), y, top_mid if y < 14 else side_mid)
            put(img, mx(7), y, side_mid)
            put(img, mx(8), y, side_dk)
            put(img, mx(9), y, wood[2] if y > 11 else wood[0])
            put(img, mx(10), y, wood[2] if y > 12 else wood[0])
            put(img, mx(11), y, wood[0])

    draw_runner_back(False)
    draw_runner_back(True)

    # 4. Pale horizontal water cask: curved cylindrical top plane & bulging flanks (y = 2..20)
    top_spans = {
        2: (18, 29),
        3: (15, 32),
        4: (13, 34),
        5: (12, 35),
        6: (11, 36),
        7: (11, 36),
        8: (11, 36),
        9: (11, 36),
        10: (11, 36),
        11: (11, 36),
        12: (11, 36),
        13: (11, 36),
        14: (11, 36),
        15: (11, 36),
        16: (11, 36),
        17: (11, 36),
        18: (12, 35),
    }

    for y, (xl, xr) in top_spans.items():
        half_w = max(1.0, (xr - xl) / 2.0)
        cx = (xl + xr) / 2.0
        for x in range(xl, xr + 1):
            is_border = (
                y == 2
                or x == xl
                or x == xr
                or (y - 1 in top_spans and (x < top_spans[y - 1][0] or x > top_spans[y - 1][1]))
            )
            if is_border:
                put(img, x, y, cream[0])
                continue

            nx = (x - cx) / half_w  # -1.0 left .. +1.0 right
            if nx < -0.55:
                s = 4
            elif nx < -0.10:
                s = 6 if y <= 9 else 5
            elif nx < 0.25:
                s = 5
            elif nx < 0.58:
                s = 4
            elif nx < 0.82:
                s = 3
            else:
                s = 2

            # Subtle lengthwise stave seams converging gently toward back arch
            for st in (-0.62, -0.22, 0.22, 0.62):
                stave_x = round(cx + st * half_w)
                if x == stave_x and abs(nx) < 0.88:
                    s = max(2, s - 1)
            put(img, x, y, cream[s])

    # Two curved steel barrel hoops arching over the horizontal cylindrical top
    for y_crown in (3.6, 8.2):
        for x in range(12, 36):
            nx = (x - 23.5) / 12.0
            yh = int(round(y_crown + 4.8 * (nx * nx)))
            for dy in (0, 1):
                yy = yh + dy
                if yy in top_spans and top_spans[yy][0] < x < top_spans[yy][1]:
                    if dy == 0:
                        if nx < -0.5:
                            sc = steel[4]
                        elif nx < 0.05:
                            sc = steel[6] if abs(nx + 0.22) < 0.14 else steel[5]
                        elif nx < 0.5:
                            sc = steel[4]
                        else:
                            sc = steel[2]
                    else:
                        if nx < -0.1:
                            sc = steel[3]
                        elif nx < 0.45:
                            sc = steel[2]
                        else:
                            sc = steel[1]
                    put(img, x, yy, sc)
            # Dark hoop edge outline on outer flank
            if x in (12, 35) and yh in top_spans:
                put(img, x, yh, steel[0])

    # 5. Front & middle parts of the two curved wooden runners flanking the cask
    def draw_runner_front(is_right):
        def mx(x):
            return 47 - x if is_right else x

        top_hi = wood[5] if is_right else wood[6]
        top_mid = wood[4] if is_right else wood[5]
        side_mid = wood[3] if is_right else wood[4]
        side_dk = wood[2] if is_right else wood[3]
        deep_dk = wood[1] if is_right else wood[2]

        # Middle rocker belly & front cradle cheek-post clasping the cask flank (y = 15..28)
        for y in range(15, 29):
            if y <= 25:
                # Cradle cheek post hugging cask at x = 8..11
                put(img, mx(8), y, side_mid)
                put(img, mx(9), y, side_dk)
                put(img, mx(10), y, deep_dk)
                put(img, mx(11), y, wood[0])
            if 15 <= y <= 23:
                put(img, mx(5), y, wood[0])
                put(img, mx(6), y, top_mid)
                put(img, mx(7), y, side_mid)

        # Grounded rocker curve sweeping forward & UP into upturned front sleigh/rocker prow (x = 2..10, y = 18..28)
        # y = 28: grounded bottom outline
        for x in range(6, 11):
            put(img, mx(x), 28, wood[0])
        # y = 27
        put(img, mx(5), 27, wood[0])
        for x in range(6, 10):
            put(img, mx(x), 27, deep_dk)
        put(img, mx(10), 27, wood[1] if is_right else wood[2])
        # y = 26
        put(img, mx(4), 26, wood[0])
        put(img, mx(5), 26, side_dk)
        put(img, mx(6), 26, side_mid)
        put(img, mx(7), 26, top_mid)
        put(img, mx(8), 26, side_dk)
        put(img, mx(9), 26, deep_dk)
        put(img, mx(10), 26, wood[0])
        # y = 25
        put(img, mx(3), 25, wood[0])
        put(img, mx(4), 25, side_dk)
        put(img, mx(5), 25, side_mid)
        put(img, mx(6), 25, top_mid)
        put(img, mx(7), 25, top_mid)
        put(img, mx(8), 25, side_dk)
        # y = 24
        put(img, mx(3), 24, wood[0])
        put(img, mx(4), 24, side_mid)
        put(img, mx(5), 24, top_mid)
        put(img, mx(6), 24, top_hi)
        put(img, mx(7), 24, side_mid)
        # y = 23: upturned horn separates cleanly from rear cradle post at x = 7
        put(img, mx(2), 23, wood[0])
        put(img, mx(3), 23, side_mid)
        put(img, mx(4), 23, top_mid)
        put(img, mx(5), 23, top_hi)
        put(img, mx(6), 23, side_mid)
        put(img, mx(7), 23, wood[0])
        # y = 22
        put(img, mx(2), 22, wood[0])
        put(img, mx(3), 22, side_mid)
        put(img, mx(4), 22, top_hi)
        put(img, mx(5), 22, top_mid)
        put(img, mx(6), 22, side_dk)
        put(img, mx(7), 22, wood[0])
        # y = 21
        put(img, mx(2), 21, wood[0])
        put(img, mx(3), 21, top_mid)
        put(img, mx(4), 21, top_hi)
        put(img, mx(5), 21, side_mid)
        put(img, mx(6), 21, wood[0])
        # y = 20
        put(img, mx(2), 20, wood[0])
        put(img, mx(3), 20, top_hi)
        put(img, mx(4), 20, top_hi)
        put(img, mx(5), 20, side_mid)
        put(img, mx(6), 20, wood[0])
        # y = 19
        put(img, mx(3), 19, wood[0])
        put(img, mx(4), 19, top_hi)
        put(img, mx(5), 19, top_mid)
        put(img, mx(6), 19, wood[0])
        # y = 18: upturned horn crown outline
        for x in range(3, 6):
            put(img, mx(x), 18, wood[0])

    draw_runner_front(False)
    draw_runner_front(True)

    # 6. Blue bung on top of the pale water cask (x = 21..26, y = 4..8)
    # Dark bung-hole seat ring
    hline(img, 21, 26, 8, blue[0])
    put(img, 20, 7, cream[1])
    put(img, 27, 7, cream[1])
    # Cylindrical blue plug protruding from top
    hline(img, 22, 25, 4, blue[0])
    put(img, 21, 5, blue[0])
    put(img, 22, 5, blue[5])
    put(img, 23, 5, blue[5])
    put(img, 24, 5, blue[4])
    put(img, 25, 5, blue[4])
    put(img, 26, 5, blue[0])

    for y in (6, 7):
        put(img, 21, y, blue[0])
        put(img, 22, y, blue[4])
        put(img, 23, y, blue[3])
        put(img, 24, y, blue[3])
        put(img, 25, y, blue[2])
        put(img, 26, y, blue[0])

    # 7. Near round end of the pale water cask (ellipse centered at cx = 23.5, cy = 19.0)
    cx_h, cy_h = 23.5, 19.0
    rx_out, ry_out = 11.7, 9.2
    rx_rim, ry_rim = 9.4, 7.1
    rx_in, ry_in = 8.4, 6.2

    def in_head(px, py, rx, ry):
        return ((px - cx_h) / rx) ** 2 + ((py - cy_h) / ry) ** 2 <= 1.0

    for y in range(9, 29):
        for x in range(11, 37):
            if not in_head(x, y, rx_out, ry_out):
                continue
            # Watertight 4-connected outline around the circular chime
            is_out = not (
                in_head(x - 1, y, rx_out, ry_out)
                and in_head(x + 1, y, rx_out, ry_out)
                and in_head(x, y - 1, rx_out, ry_out)
                and in_head(x, y + 1, rx_out, ry_out)
            )
            if is_out:
                put(img, x, y, cream[0])
                continue

            dx = (x - cx_h) / rx_out
            dy = (y - cy_h) / ry_out
            light = -(dx * 0.65 + dy * 0.65)

            if not in_head(x, y, rx_rim, ry_rim):
                # Raised thick wooden chime rim around the near round end
                if light > 0.35:
                    c = cream[6]
                elif light > 0.0:
                    c = cream[5]
                elif light > -0.35:
                    c = cream[4]
                else:
                    c = cream[2]
                put(img, x, y, c)
            elif not in_head(x, y, rx_in, ry_in):
                # Inset bevel ring (top-left cast shadow, bottom-right catch-light)
                if light > 0.15:
                    c = cream[1]
                elif light > -0.2:
                    c = cream[2]
                else:
                    c = cream[5]
                put(img, x, y, c)
            else:
                # Recessed flat vertical head planks
                if light > 0.25:
                    s = 4
                elif light > -0.25:
                    s = 3
                else:
                    s = 2
                if x in (18, 23, 29):
                    s = max(1, s - 1)
                elif x in (19, 24, 30) and s < 5:
                    s = s + 1
                put(img, x, y, cream[s])

    # 8. Thick pouring lip jutting forward in the near round end (x = 19..28, y = 17..26)
    # Upper mouth outline
    hline(img, 21, 26, 17, cream[0])
    # Wet dark water aperture visible from 3/4 top-down
    put(img, 20, 18, cream[0])
    hline(img, 21, 26, 18, blue[0])
    hline(img, 22, 24, 18, glass[1])
    put(img, 27, 18, cream[0])

    # Thick side lip walls & water gleam inside open spout trough
    put(img, 19, 19, cream[0])
    put(img, 20, 19, cream[6])
    put(img, 21, 19, blue[0])
    put(img, 22, 19, glass[4])
    put(img, 23, 19, glass[2])
    put(img, 24, 19, glass[2])
    put(img, 25, 19, blue[0])
    put(img, 26, 19, blue[0])
    put(img, 27, 19, cream[4])
    put(img, 28, 19, cream[0])

    put(img, 19, 20, cream[0])
    put(img, 20, 20, cream[6])
    put(img, 21, 20, cream[5])
    put(img, 22, 20, glass[1])
    put(img, 23, 20, glass[5])  # crisp water glint inside spout
    put(img, 24, 20, glass[2])
    put(img, 25, 20, glass[1])
    put(img, 26, 20, cream[4])
    put(img, 27, 20, cream[3])
    put(img, 28, 20, cream[0])

    # Thick U-shaped top lip rim curving forward (y = 21)
    put(img, 19, 21, cream[0])
    put(img, 20, 21, cream[5])
    put(img, 21, 21, cream[6])
    put(img, 22, 21, cream[6])
    put(img, 23, 21, cream[5])  # central pouring groove dip
    put(img, 24, 21, cream[5])
    put(img, 25, 21, cream[6])
    put(img, 26, 21, cream[4])
    put(img, 27, 21, cream[2])
    put(img, 28, 21, cream[0])

    # Chunky 3px rounded front bolster of the thick pouring lip (y = 22..24)
    put(img, 19, 22, cream[0])
    put(img, 20, 22, cream[4])
    put(img, 21, 22, cream[5])
    put(img, 22, 22, cream[5])
    put(img, 23, 22, cream[4])
    put(img, 24, 22, cream[4])
    put(img, 25, 22, cream[4])
    put(img, 26, 22, cream[3])
    put(img, 27, 22, cream[2])
    put(img, 28, 22, cream[0])

    put(img, 19, 23, cream[0])
    put(img, 20, 23, cream[3])
    put(img, 21, 23, cream[4])
    put(img, 22, 23, cream[4])
    put(img, 23, 23, cream[3])
    put(img, 24, 23, cream[3])
    put(img, 25, 23, cream[3])
    put(img, 26, 23, cream[2])
    put(img, 27, 23, cream[1])
    put(img, 28, 23, cream[0])

    put(img, 20, 24, cream[0])
    put(img, 21, 24, cream[2])
    put(img, 22, 24, cream[2])
    put(img, 23, 24, cream[2])
    put(img, 24, 24, cream[1])
    put(img, 25, 24, cream[1])
    put(img, 26, 24, cream[1])
    put(img, 27, 24, cream[0])

    # Bottom outline of pouring lip & cast shadow onto lower cask head
    hline(img, 21, 26, 25, cream[0])
    hline(img, 22, 27, 26, cream[1])

    return img


def draw_twin_hamper_seat():
    """48x32: A red wool seat spans two squat wicker hampers, leaving a deep gap
    between their rounded bodies beneath the front edge."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    red = PAL["red"]
    straw = PAL["straw"]
    dwood = PAL["darkwood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Separate ground contact shadows under each squat hamper, keeping the central gap open
    for dx in (0, 24):
        hline(img, 8 + dx, 15 + dx, 29, ink[0])
        put(img, 6 + dx, 29, pav[0])
        put(img, 7 + dx, 29, pav[0])
        put(img, 16 + dx, 29, pav[0])
        put(img, 17 + dx, 29, pav[0])
        put(img, 5 + dx, 28, pav[0])
        put(img, 6 + dx, 28, ink[0])
        put(img, 17 + dx, 28, ink[0])
        put(img, 18 + dx, 28, pav[0])

    # 2. Deeply shadowed recessed under-seat rail at the very top of the central gap (y = 16..17)
    hline(img, 18, 29, 16, dwood[0])
    put(img, 19, 17, dwood[0])
    put(img, 20, 17, dwood[0])
    put(img, 27, 17, dwood[0])
    put(img, 28, 17, dwood[0])
    # Below y = 17 (y = 18..31, x = 21..26 widening to x = 19..28), pixels remain transparent,
    # creating a crisp, unmistakable deep open gap between the two rounded wicker bodies!

    # 3. Two squat, pot-bellied rounded wicker hampers (left at x = 3..20, right at x = 27..44)
    hamper_rows = {
        16: (5, 18),
        17: (4, 19),
        18: (4, 19),
        19: (3, 20),
        20: (3, 20),
        21: (3, 20),
        22: (3, 20),
        23: (3, 20),
        24: (3, 20),
        25: (4, 19),
        26: (4, 19),
        27: (5, 18),
        28: (7, 16),
    }

    for hamper_idx, x_shift in enumerate((0, 24)):
        cx = 11.5 + x_shift
        for y, (b_xl, b_xr) in hamper_rows.items():
            xl = b_xl + x_shift
            xr = b_xr + x_shift
            next_span = hamper_rows.get(y + 1)
            for x in range(xl, xr + 1):
                # Watertight rounded basket outline in straw[0]
                is_outline = (
                    y == 28
                    or x == xl
                    or x == xr
                    or (
                        next_span is not None
                        and (x < next_span[0] + x_shift or x > next_span[1] + x_shift)
                    )
                )
                if is_outline:
                    put(img, x, y, straw[0])
                    continue

                nx = (x - cx) / 8.5  # -1.0 .. +1.0
                ny = (y - 21.5) / 6.0

                # Overhang shadow directly beneath the red wool seat
                if y == 16:
                    c = straw[2] if -0.55 < nx < -0.05 and hamper_idx == 0 else straw[1]
                    put(img, x, y, c)
                    continue

                # Braided upper collar band (y = 17)
                if y == 17:
                    twist = (x + y) % 2
                    if nx < -0.15:
                        s = 4 - twist
                    elif nx < 0.35:
                        s = 3 - twist
                    else:
                        s = 2 - twist
                    if hamper_idx == 1 and nx < -0.45:
                        s = max(1, s - 1)  # gap occlusion
                    put(img, x, y, straw[max(1, min(5, s))])
                    continue

                # Braided lower foot ring (y = 26..27)
                if y >= 26:
                    twist = (x + y) % 2
                    if y == 26:
                        s = 3 - twist if nx < 0.0 else 2 - twist
                    else:
                        s = 2 if (nx < -0.1 and twist == 0) else 1
                    put(img, x, y, straw[max(1, s)])
                    continue

                # Rounded spherical/barrel lighting + over-under woven rattan wicker texture (y = 18..25)
                dist2 = ((nx + 0.35) ** 2) * 0.95 + ((ny + 0.15) ** 2) * 0.55
                if dist2 < 0.16:
                    base = 4
                elif dist2 < 0.52:
                    base = 3
                elif dist2 < 1.05:
                    base = 2
                else:
                    base = 1

                # Ambient occlusion on inner curved walls facing into the deep gap
                if hamper_idx == 0 and nx > 0.45:
                    base = max(1, base - 1)
                elif hamper_idx == 1 and nx < -0.45 and y <= 21:
                    base = max(1, base - 1)

                # Brick-offset 2px horizontal reed weave
                wx = x + (y % 2) * 2
                reed_over = (wx // 2) % 2 == 0
                reed_left = (wx % 2) == 0

                if reed_over:
                    s = min(5, base + 1) if reed_left else base
                else:
                    s = max(1, base - 1) if base < 4 or not reed_left else 3

                put(img, x, y, straw[s])

    # 4. Plump red wool seat spanning across both wicker hampers (x = 2..45, y = 2..15)
    # Back outline (y = 2)
    hline(img, 5, 42, 2, red[0])

    # Upper corner rounding & top-back highlight (y = 3)
    put(img, 3, 3, red[0])
    put(img, 4, 3, red[0])
    for x in range(5, 43):
        if x < 24:
            c = red[5]
        elif x < 37:
            c = red[4]
        else:
            c = red[3]
        put(img, x, 3, c)
    put(img, 43, 3, red[0])
    put(img, 44, 3, red[0])

    # Broad 3/4 top plane of the red wool seat (y = 4..10)
    for y in range(4, 11):
        put(img, 2, y, red[0])
        put(img, 3, y, red[5] if y < 10 else red[4])
        for x in range(4, 44):
            # Smooth top-left wool gradient + subtle felt weave flecks
            if x < 18 and y < 9:
                s = 4
                if (x * 5 + y * 3) % 11 == 0 and x < 14:
                    s = 5
            elif x < 34:
                s = 3
                if x < 23 and y < 7 and (x + y) % 5 == 0:
                    s = 4
            else:
                s = 2
                if x < 39 and y < 7 and (x + y) % 4 == 0:
                    s = 3
            put(img, x, y, red[s])
        put(img, 44, y, red[2])
        put(img, 45, y, red[0])

    # Four upholstered wool button-tuft dimples across the top cushion
    for tx in (10, 19, 28, 37):
        put(img, tx, 6, red[1] if tx > 24 else red[2])
        put(img, tx + 1, 6, red[2])
        put(img, tx, 7, red[3])
        put(img, tx + 1, 7, red[5] if tx < 25 else red[4])
        put(img, tx - 1, 6, red[2] if tx > 24 else red[3])

    # Corded wool piping ridge separating top surface from front cushion edge (y = 11)
    put(img, 2, 11, red[0])
    for x in range(3, 45):
        if x in (10, 19, 28, 37):
            c = red[4] if x < 25 else red[3]
        elif x < 23:
            c = red[5]
        elif x < 38:
            c = red[4]
        else:
            c = red[3]
        put(img, x, 11, c)
    put(img, 45, 11, red[0])

    # Thick front face of the red wool seat (y = 12..14) and crisp bottom outline (y = 15)
    for y in (12, 13):
        put(img, 2, y, red[0])
        for x in range(3, 45):
            if x < 17:
                s = 3
            elif x < 38:
                s = 2
            else:
                s = 1
            # Subtle vertical upholstery pleat gathers aligned with tufts
            if y == 12 and x in (10, 19, 28, 37):
                s = max(1, s - 1)
            elif y == 12 and x in (11, 20, 29, 38) and s < 4:
                s = s + 1
            put(img, x, y, red[s])
        put(img, 45, y, red[0])

    # Rounded underside tuck of wool cushion (y = 14)
    put(img, 2, 14, red[0])
    put(img, 3, 14, red[0])
    for x in range(4, 44):
        put(img, x, 14, red[2] if x < 16 else red[1])
    put(img, 44, 14, red[0])
    put(img, 45, 14, red[0])

    # Crisp bottom outline of the red wool seat front edge spanning across the gap (y = 15)
    hline(img, 3, 44, 15, red[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-accordion-camp-mattress", (32, 16), draw_accordion_camp_mattress()),
        ("fa-cradle-water-cask", (48, 32), draw_cradle_water_cask()),
        ("fa-twin-hamper-seat", (48, 32), draw_twin_hamper_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()