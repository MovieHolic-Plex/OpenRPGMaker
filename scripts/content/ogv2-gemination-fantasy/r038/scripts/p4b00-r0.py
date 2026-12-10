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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
            )


def draw_hex_bunk():
    """48x32: Horizontal hexagonal iron shell on two oak feet with near side
    cut away to expose a red mattress and a square bolster."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    wd = PAL["wood"]
    rd = PAL["red"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the oak feet and bunk belly
    hline(img, 10, 37, 28, pav[0])
    hline(img, 4, 43, 29, pav[0])
    hline(img, 5, 16, 29, ink[0])
    hline(img, 31, 42, 29, ink[0])
    hline(img, 5, 15, 30, pav[0])
    hline(img, 6, 14, 30, ink[0])
    hline(img, 32, 42, 30, pav[0])
    hline(img, 33, 41, 30, ink[0])

    # 2. Two sturdy oak saddle-feet cradling the lower hexagonal bevels
    # Left oak foot (x=5..15, y=21..29)
    for y in range(25, 30):
        x0 = 5 if y >= 27 else 6
        x1 = 15 if y >= 27 else 14
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or x == x1:
                px(img, x, y, wd[0])
            elif x <= 8:
                px(img, x, y, wd[5] if y == 25 else wd[4])
            elif x <= 11:
                px(img, x, y, wd[4] if y == 25 else wd[3])
            elif x <= 13:
                px(img, x, y, wd[2])
            else:
                px(img, x, y, wd[1])
    # Left outer oak cradle cheek hugging slanted hex side
    for y, (xa, xb) in [(21, (5, 6)), (22, (5, 6)), (23, (5, 7)), (24, (5, 8))]:
        for x in range(xa, xb + 1):
            if x == xa or y == 21:
                px(img, x, y, wd[0])
            else:
                px(img, x, y, wd[5] if x == xa + 1 else wd[4])
    # Oak wood grain accents on left foot
    px(img, 8, 27, wd[2])
    px(img, 9, 27, wd[2])
    px(img, 7, 26, wd[6])
    px(img, 11, 28, wd[2])

    # Right oak foot (x=32..42, y=21..29)
    for y in range(25, 30):
        x0 = 32 if y >= 27 else 33
        x1 = 42 if y >= 27 else 41
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or x == x1:
                px(img, x, y, wd[0])
            elif x <= 35:
                px(img, x, y, wd[4] if y == 25 else wd[3])
            elif x <= 38:
                px(img, x, y, wd[3] if y == 25 else wd[2])
            else:
                px(img, x, y, wd[1])
    # Right outer oak cradle cheek
    for y, (xa, xb) in [(21, (41, 42)), (22, (41, 42)), (23, (40, 42)), (24, (39, 42))]:
        for x in range(xa, xb + 1):
            if x == xb or y == 21:
                px(img, x, y, wd[0])
            else:
                px(img, x, y, wd[3] if x == xa else wd[1])
    px(img, 35, 27, wd[1])
    px(img, 36, 27, wd[1])
    px(img, 34, 26, wd[5])
    px(img, 39, 28, wd[0])

    # 3. Horizontal hexagonal iron shell (y=2..24)
    hex_bounds = {
        2: (7, 40),
        3: (6, 41),
        4: (6, 41),
        5: (5, 42),
        6: (5, 42),
        7: (4, 43),
        8: (4, 43),   # Top-front facet ridge
        9: (3, 44),
        10: (3, 44),
        11: (2, 45),
        12: (2, 45),
        13: (2, 45),  # Equatorial hex vertex ridge
        14: (2, 45),
        15: (3, 44),
        16: (3, 44),
        17: (4, 43),
        18: (4, 43),
        19: (5, 42),
        20: (5, 42),
        21: (6, 41),
        22: (6, 41),
        23: (7, 40),
        24: (8, 39),  # Bottom front hex edge
    }

    # Cutaway left/right bounds also follow hexagonal bend at y=13..14
    cut_bounds = {
        9: (10, 37),
        10: (10, 37),
        11: (9, 38),
        12: (9, 38),
        13: (8, 39),
        14: (8, 39),
        15: (9, 38),
        16: (9, 38),
        17: (10, 37),
        18: (10, 37),
        19: (11, 36),
        20: (11, 36),
    }

    for y in range(2, 25):
        xl, xr = hex_bounds[y]
        for x in range(xl, xr + 1):
            # Outer perimeter outline in steel[0]
            is_border = (y == 2 or y == 24 or x == xl or x == xr)
            if not is_border and y > 2:
                prev_l, prev_r = hex_bounds[y - 1]
                if x < prev_l or x > prev_r:
                    is_border = True
            if not is_border and y < 24:
                next_l, next_r = hex_bounds[y + 1]
                if x < next_l or x > next_r:
                    is_border = True

            if is_border:
                px(img, x, y, st[0])
                continue

            # Top flat hexagonal facet (y=3..8)
            if y < 8:
                if y == 3 and x <= 32:
                    px(img, x, y, st[5])
                elif x <= 14:
                    px(img, x, y, st[5] if y <= 5 else st[4])
                elif x <= 33:
                    px(img, x, y, st[4])
                else:
                    px(img, x, y, st[3])
            elif y == 8:
                # Crisp bright ridge separating top plane from upper-front plane
                if x <= 26:
                    px(img, x, y, st[6])
                elif x <= 38:
                    px(img, x, y, st[5])
                else:
                    px(img, x, y, st[4])
            elif 9 <= y <= 20:
                cl, cr_x = cut_bounds[y]
                if x < cl:
                    # Intact left hexagonal iron collar
                    if x == cl - 1:
                        px(img, x, y, st[0])
                    elif y < 13:
                        px(img, x, y, st[5] if x <= 5 else st[4])
                    elif y == 13:
                        px(img, x, y, st[6] if x <= 6 else st[5])
                    else:
                        px(img, x, y, st[2] if y <= 17 else st[1])
                elif x > cr_x:
                    # Intact right hexagonal iron collar
                    if x == cr_x + 1:
                        # Cut thickness faces top-left light
                        px(img, x, y, st[5] if y <= 14 else st[4])
                    elif y < 13:
                        px(img, x, y, st[3] if x < xr - 2 else st[2])
                    elif y == 13:
                        px(img, x, y, st[4])
                    else:
                        px(img, x, y, st[1])
                else:
                    # Recessed dark iron interior back wall
                    if y == 9:
                        px(img, x, y, st[0])
                    elif y == 10:
                        px(img, x, y, st[0] if x <= cl + 1 else st[1])
                    else:
                        px(img, x, y, st[1] if x < 34 else st[0])
            else:
                # Lower uncut front iron sill (y=21..23)
                if y == 21:
                    if 11 <= x <= 36:
                        px(img, x, y, st[5] if x <= 26 else st[4])
                    elif x < 11:
                        px(img, x, y, st[2])
                    else:
                        px(img, x, y, st[1])
                elif y == 22:
                    px(img, x, y, st[2] if x <= 27 else st[1])
                else:
                    px(img, x, y, st[1])

    # Dwarven structural ribs & rivets on top iron facet and lower sill
    for rx in (10, 24, 37):
        vline(img, rx, 3, 7, st[2])
        if rx < 37:
            vline(img, rx + 1, 3, 7, st[5])
    for rvx in (14, 19, 29, 34):
        px(img, rvx, 5, st[2])
        px(img, rvx - 1, 5, st[5])
    for rvx in (13, 19, 25, 31, 35):
        px(img, rvx, 22, st[3] if rvx < 30 else st[2])
        px(img, rvx + 1, 22, st[0])
    # Interior vertical iron wall ribs above mattress
    for irx in (20, 29):
        vline(img, irx, 10, 13, st[0])
        vline(img, irx + 1, 11, 13, st[2])

    # 4. Red mattress inside the cutaway opening (y=14..20)
    for y in range(14, 21):
        cl, cr_x = cut_bounds[y]
        mx0, mx1 = cl, cr_x
        for x in range(mx0, mx1 + 1):
            if y == 14:
                px(img, x, y, rd[0])
            elif 15 <= y <= 17:
                # Visible 3/4 top plane of red mattress
                if x == mx0 or x == mx1:
                    px(img, x, y, rd[0])
                elif x >= mx1 - 2:
                    px(img, x, y, rd[2])
                elif y == 15 and 18 <= x <= 31:
                    px(img, x, y, rd[4])
                else:
                    px(img, x, y, rd[3])
            elif y == 18:
                # Piped front top seam of mattress
                if x == mx0 or x == mx1:
                    px(img, x, y, rd[0])
                elif x <= 29:
                    px(img, x, y, rd[4])
                else:
                    px(img, x, y, rd[3])
            elif y == 19:
                # Front vertical face of mattress
                if x == mx0 or x == mx1:
                    px(img, x, y, rd[0])
                elif x <= 28:
                    px(img, x, y, rd[2])
                else:
                    px(img, x, y, rd[1])
            elif y == 20:
                px(img, x, y, rd[0] if (x == mx0 or x == mx1 or x > 31) else rd[1])

    # Tufted quilting details on top plane of red mattress
    for tx in (21, 27, 33):
        px(img, tx, 16, rd[1])
        px(img, tx - 1, 16, rd[4])
        px(img, tx, 17, rd[4] if tx < 33 else rd[3])
        px(img, tx + 1, 16, rd[2])

    # 5. Square bolster resting on the left side of the red mattress (x=10..17, y=11..19)
    bx0, bx1 = 10, 17
    for y in range(11, 20):
        for x in range(bx0, bx1 + 1):
            if y == 11 or y == 19 or x == bx0 or x == bx1:
                px(img, x, y, cr[0])
            elif 12 <= y <= 14:
                # Flat square top plane of bolster
                if y == 12 or x <= 14:
                    px(img, x, y, cr[5] if (x + y) % 5 != 0 else cr[6])
                else:
                    px(img, x, y, cr[4])
            elif y == 15:
                # Sharp 90-degree front ridge of square bolster
                px(img, x, y, cr[6] if x <= 14 else cr[5])
            else:
                # Square front face of bolster (y=16..18)
                if x <= 13 and y <= 17:
                    px(img, x, y, cr[3])
                elif x == 16 or y == 18:
                    px(img, x, y, cr[1])
                else:
                    px(img, x, y, cr[2])

    # Recessed dwarven button-tuft stitch in center of square bolster front face
    px(img, 13, 17, rd[2])
    px(img, 14, 17, rd[1])
    # Cast shadow of square bolster onto the red mattress to its right
    for sy in range(15, 20):
        px(img, 18, sy, rd[1] if sy < 19 else rd[0])
    px(img, 19, 16, rd[2])
    px(img, 19, 19, rd[1])

    return img


def draw_boulder_armchair():
    """32x32: Deep square seat cut into a charcoal boulder, leaving two uneven
    stone arms around a thick ochre cushion."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kr = PAL["kuro"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the boulder base
    hline(img, 3, 28, 29, pav[0])
    hline(img, 4, 27, 29, ink[0])
    hline(img, 5, 26, 30, pav[0])
    hline(img, 6, 25, 30, ink[0])

    # 2. Asymmetric craggy charcoal boulder outer silhouette (left side taller & broader,
    #    right side stepped down lower for the uneven stone arms)
    boulder_spans = {
        2: (8, 20),
        3: (6, 22),
        4: (4, 23),
        5: (3, 24),
        6: (3, 24),
        7: (2, 25),
        8: (2, 25),
        9: (2, 26),
        10: (2, 27),
        11: (2, 28),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 28),  # Craggy rock chip on right arm outer edge
        16: (2, 28),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 28),
        21: (2, 28),
        22: (3, 28),
        23: (3, 28),
        24: (3, 27),
        25: (3, 27),
        26: (4, 26),
        27: (5, 26),
        28: (6, 25),
    }

    for y, (xl, xr) in boulder_spans.items():
        for x in range(xl, xr + 1):
            is_border = (y == 2 or y == 28 or x == xl or x == xr)
            if not is_border and y > 2:
                pl, pr = boulder_spans[y - 1]
                if x < pl or x > pr:
                    is_border = True
            if not is_border and y < 28:
                nl, nr = boulder_spans[y + 1]
                if x < nl or x > nr:
                    is_border = True

            if is_border:
                px(img, x, y, kr[0])
                continue

            # Rough-hewn charcoal boulder shading (top-left light)
            if y <= 6:
                # Top crest of boulder behind backrest
                if x <= 13:
                    px(img, x, y, kr[5] if y <= 4 else kr[4])
                elif x <= 19:
                    px(img, x, y, kr[4] if y <= 4 else kr[3])
                else:
                    px(img, x, y, kr[3] if y <= 4 else kr[2])
            elif x <= 8:
                # Tall, broad LEFT stone arm (top shelf y=7..16, front cliff y=17..27)
                if y <= 15:
                    if x <= 6 and y <= 12:
                        px(img, x, y, kr[5])
                    elif x == 8:
                        # Sharp chiseled inner rim of left arm
                        px(img, x, y, kr[5])
                    else:
                        px(img, x, y, kr[4])
                elif y == 16:
                    # Front top ridge of tall left arm
                    px(img, x, y, kr[5] if x <= 6 else kr[4])
                elif y <= 21:
                    px(img, x, y, kr[3] if x <= 5 else kr[2])
                else:
                    px(img, x, y, kr[2] if x <= 4 and y <= 24 else kr[1])
            elif x >= 22:
                # Noticeably LOWER, stepped RIGHT stone arm (notch y=7..10, arm top y=11..18, front y=19..27)
                if y <= 9:
                    # Steep rock step dropping down from backrest crest
                    px(img, x, y, kr[2] if y <= 8 else kr[1])
                elif y == 10:
                    # Natural dark rock notch separating backrest from lower right arm
                    px(img, x, y, kr[1] if x < 25 else kr[2])
                elif y <= 18:
                    # Top plane of lower right stone arm
                    if x == 22:
                        px(img, x, y, kr[5] if y <= 15 else kr[4])
                    elif x <= 25 and y <= 16:
                        px(img, x, y, kr[4] if y <= 13 else kr[3])
                    else:
                        px(img, x, y, kr[3] if y <= 14 else kr[2])
                elif y == 19:
                    # Front ridge of lower right arm
                    px(img, x, y, kr[3] if x <= 25 else kr[2])
                else:
                    # Shaded front/right cliff of right arm
                    px(img, x, y, kr[1])
            else:
                # Central boulder column (seat cutout y=7..23, base skirt y=24..27)
                if y == 24:
                    px(img, x, y, kr[1] if x <= 12 else (kr[3] if x <= 18 else kr[2]))
                elif y <= 26:
                    px(img, x, y, kr[2] if x <= 15 else kr[1])
                else:
                    px(img, x, y, kr[1])

    # Boulder surface crags, facets, and natural fissures
    px(img, 5, 8, kr[6])
    px(img, 4, 9, kr[6])
    px(img, 9, 4, kr[5])
    px(img, 16, 4, kr[2])
    px(img, 17, 5, kr[2])
    # Crag crack on left arm front cliff
    px(img, 5, 19, kr[1])
    px(img, 6, 20, kr[0])
    px(img, 6, 21, kr[0])
    px(img, 7, 22, kr[1])
    # Crag crack on right arm & base plinth
    px(img, 25, 21, kr[0])
    px(img, 26, 22, kr[0])
    px(img, 14, 26, kr[0])
    px(img, 15, 27, kr[0])

    # 3. Deep square chiseled seat cutout (x=9..21, y=7..13 visible above cushion)
    # Sharp chiseled top backrest rim catching top-left light
    for x in range(9, 22):
        px(img, x, 7, kr[5] if x <= 17 else kr[4])
    # Vertical chiseled inner backrest wall (y=8..12)
    for y in range(8, 13):
        for x in range(9, 22):
            if x == 9:
                # Deep vertical corner crease behind tall left arm
                px(img, x, y, kr[0])
            elif x <= 12:
                # Cast shadow thrown by tall left boulder arm across backrest
                px(img, x, y, kr[1])
            elif x == 21:
                # Right inner chiseled cut wall facing top-left light
                px(img, x, y, kr[4] if y >= 10 else kr[3])
            else:
                px(img, x, y, kr[2])
    # Vertical dwarven mason chisel marks on inner stone backrest
    vline(img, 15, 9, 11, kr[3])
    vline(img, 14, 9, 11, kr[1])
    vline(img, 18, 9, 12, kr[1])
    vline(img, 19, 9, 11, kr[3])

    # 4. Thick square ochre cushion nestled inside the cut seat (x=9..21, y=13..23)
    for y in range(13, 24):
        for x in range(9, 22):
            if y == 13 or y == 23 or x == 9 or x == 21:
                px(img, x, y, yl[0])
            elif 14 <= y <= 18:
                # Visible 3/4 top plane of thick square cushion
                if x == 10:
                    # Slight shadow next to tall left boulder arm
                    px(img, x, y, yl[2])
                elif y <= 15 and 11 <= x <= 17:
                    px(img, x, y, yl[4])
                elif x >= 19 and y >= 17:
                    px(img, x, y, yl[2])
                else:
                    px(img, x, y, yl[3])
            elif y == 19:
                # Plump corded upper-front seam of thick cushion
                px(img, x, y, yl[4] if x <= 16 else yl[3])
            elif 20 <= y <= 21:
                # Thick vertical front face of ochre cushion
                if x in (12, 13) and y == 20:
                    px(img, x, y, yl[3])
                elif x <= 15:
                    px(img, x, y, yl[2])
                else:
                    px(img, x, y, yl[1])
            else:
                # Lower shaded roll of thick cushion (y=22)
                px(img, x, y, yl[1])

    # Deep central tuft button & creases on ochre cushion top plane
    px(img, 15, 16, yl[0])
    px(img, 14, 15, yl[2])
    px(img, 16, 15, yl[2])
    px(img, 14, 17, yl[2])
    px(img, 16, 17, yl[2])
    px(img, 15, 17, yl[4])

    return img


def draw_copper_bread_drum():
    """32x32: Horizontal copper drum on short feet with its curved cover rolled
    back to reveal two dark rye loaves above a thick front lip."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    br = PAL["brick"]
    og = PAL["orange"]
    sl = PAL["soil"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the short feet and drum belly
    hline(img, 8, 23, 28, pav[0])
    hline(img, 4, 27, 29, pav[0])
    hline(img, 5, 10, 29, ink[0])
    hline(img, 21, 26, 29, ink[0])
    hline(img, 5, 9, 30, ink[0])
    hline(img, 22, 26, 30, ink[0])

    # 2. Short copper feet (left x=5..9, right x=22..26, y=25..29)
    for fx0, fx1, is_left in [(5, 9, True), (22, 26, False)]:
        for y in range(25, 30):
            for x in range(fx0, fx1 + 1):
                if y == 29 or x == fx0 or x == fx1:
                    px(img, x, y, br[0])
                elif x == fx0 + 1:
                    px(img, x, y, og[3] if is_left else br[4])
                elif x == fx0 + 2:
                    px(img, x, y, br[4] if is_left else br[3])
                else:
                    px(img, x, y, br[2] if is_left else br[1])

    # 3. Horizontal copper drum cylinder silhouette (y=3..26)
    drum_spans = {
        3: (6, 25),
        4: (4, 27),
        5: (3, 28),
        6: (3, 28),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
        26: (6, 25),
    }

    for y, (xl, xr) in drum_spans.items():
        for x in range(xl, xr + 1):
            is_border = (y == 3 or y == 26 or x == xl or x == xr)
            if not is_border and y > 3:
                pl, pr = drum_spans[y - 1]
                if x < pl or x > pr:
                    is_border = True
            if not is_border and y < 26:
                nl, nr = drum_spans[y + 1]
                if x < nl or x > nr:
                    is_border = True

            if is_border:
                px(img, x, y, br[0])
                continue

            # Left & right curved copper end-collars (x <= 6 or x >= 25)
            if x <= 6:
                if x == 6 and 10 <= y <= 17:
                    # Inner slide-track groove for the curved cover
                    px(img, x, y, br[0])
                elif y <= 6:
                    px(img, x, y, og[5] if y >= 5 else og[4])
                elif y <= 10:
                    px(img, x, y, og[4] if x <= 4 else og[3])
                elif y <= 16:
                    px(img, x, y, og[3] if x <= 4 else br[5])
                elif y <= 21:
                    px(img, x, y, br[4] if y <= 19 else br[3])
                else:
                    px(img, x, y, br[2] if y <= 23 else br[1])
            elif x >= 25:
                if x == 25 and 10 <= y <= 17:
                    # Right inner slide-track edge catching top-left light
                    px(img, x, y, og[3] if y <= 14 else br[4])
                elif y <= 7:
                    px(img, x, y, og[4] if x <= 26 else og[3])
                elif y <= 12:
                    px(img, x, y, og[3] if x <= 26 else br[4])
                elif y <= 18:
                    px(img, x, y, br[4] if y <= 15 else br[3])
                elif y <= 22:
                    px(img, x, y, br[2])
                else:
                    px(img, x, y, br[1])
            else:
                # Center drum span (x=7..24)
                if y <= 10:
                    # Rolled-back curved copper cover resting along upper crest
                    if y == 4:
                        px(img, x, y, og[3] if x <= 19 else br[5])
                    elif y in (5, 6):
                        # Gleaming cylindrical specular band on curved cover
                        if x <= 16:
                            px(img, x, y, og[5])
                        elif x <= 21:
                            px(img, x, y, og[4])
                        else:
                            px(img, x, y, br[6])
                    elif y == 7:
                        # Horizontal tambour roll-slat seam
                        px(img, x, y, og[2] if x <= 18 else br[3])
                    elif y == 8:
                        px(img, x, y, og[4] if x <= 17 else og[3])
                    elif y == 9:
                        # Raised front rim of rolled-back cover
                        px(img, x, y, og[5] if x <= 17 else og[4])
                    elif y == 10:
                        # Dark underside lip of retracted cover
                        px(img, x, y, br[0])
                elif 11 <= y <= 17:
                    # Deep dark open interior cavity behind the loaves
                    px(img, x, y, dw[0] if y <= 12 else dw[1])
                elif 18 <= y <= 20:
                    # Thick protruding front copper lip (3px tall)
                    if y == 18:
                        if x <= 16:
                            px(img, x, y, og[5])
                        elif x <= 22:
                            px(img, x, y, og[4])
                        else:
                            px(img, x, y, og[3])
                    elif y == 19:
                        if x <= 14:
                            px(img, x, y, og[3])
                        elif x <= 20:
                            px(img, x, y, br[5])
                        else:
                            px(img, x, y, br[4])
                    else:
                        # Overhanging shadow under thick front lip (y=20)
                        px(img, x, y, br[1])
                else:
                    # Lower curved front copper drum belly (y=21..25)
                    if y == 21:
                        px(img, x, y, br[4] if x <= 16 else br[3])
                    elif y == 22:
                        px(img, x, y, br[3] if x <= 16 else br[2])
                    elif y == 23:
                        px(img, x, y, br[2] if x <= 15 else br[1])
                    else:
                        px(img, x, y, br[1])

    # Extend thick front lip 1px onto the end collars (x=5 and x=26) so it reads extra chunky
    px(img, 5, 18, og[4])
    px(img, 5, 19, og[3])
    px(img, 5, 20, br[1])
    px(img, 26, 18, og[3])
    px(img, 26, 19, br[3])
    px(img, 26, 20, br[0])

    # Small central copper pull-handle on the rolled-back cover rim (x=14..17, y=8..9)
    px(img, 13, 9, br[2])
    px(img, 14, 8, br[0])
    px(img, 15, 8, og[5])
    px(img, 16, 8, og[5])
    px(img, 17, 8, br[0])
    px(img, 18, 9, br[2])

    # Copper rivets along end-seams and thick front lip
    for ry in (7, 12, 17, 22):
        px(img, 4, ry, br[2])
        px(img, 27, ry, br[1])
    for rx in (9, 14, 18, 23):
        px(img, rx, 19, og[5] if rx <= 14 else br[6])
        px(img, rx + 1, 19, br[2])

    # 4. Two plump dark rye loaves inside the drum above the thick front lip
    def draw_rye_loaf(lx0):
        # Loaf spans lx0..lx0+8 (9px wide), y=11..17 (7px tall above y=18 front lip)
        loaf_rows = {
            11: (lx0 + 2, lx0 + 6),
            12: (lx0 + 1, lx0 + 7),
            13: (lx0, lx0 + 8),
            14: (lx0, lx0 + 8),
            15: (lx0, lx0 + 8),
            16: (lx0, lx0 + 8),
            17: (lx0, lx0 + 8),
        }
        for y, (xa, xb) in loaf_rows.items():
            for x in range(xa, xb + 1):
                is_edge = (y == 11 or x == xa or x == xb)
                if not is_edge and y == 12 and (x == xa or x == xb):
                    is_edge = True
                if not is_edge and y == 13 and (x == xa or x == xb):
                    is_edge = True
                if is_edge:
                    px(img, x, y, dw[0])
                    continue

                rel_x = x - lx0
                # Rich dark roasted rye crust shading
                if y <= 14 and rel_x <= 4:
                    px(img, x, y, sl[3])
                elif y <= 15 and rel_x <= 5:
                    px(img, x, y, sl[2])
                elif rel_x <= 3 and y == 16:
                    px(img, x, y, sl[2])
                elif y == 17:
                    px(img, x, y, dw[2] if rel_x >= 5 else sl[1])
                else:
                    px(img, x, y, sl[1])

        # Two flour-dusted diagonal baker's score slashes on top of each dark rye loaf
        px(img, lx0 + 2, 14, sl[5])
        px(img, lx0 + 3, 13, sl[5])
        px(img, lx0 + 3, 14, sl[4])

        px(img, lx0 + 5, 15, sl[5])
        px(img, lx0 + 6, 14, sl[5])
        px(img, lx0 + 5, 14, sl[4])

    draw_rye_loaf(7)
    draw_rye_loaf(16)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-hex-bunk", (48, 32), draw_hex_bunk()),
        ("fa-dwarven-boulder-armchair", (32, 32), draw_boulder_armchair()),
        ("fa-dwarven-copper-bread-drum", (32, 32), draw_copper_bread_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()