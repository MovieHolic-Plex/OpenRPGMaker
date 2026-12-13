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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img, x1, x2, y, col):
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def draw_bolt_hole(img, cx, cy):
    st = PAL["steel"]
    px(img, cx, cy, st[0])
    px(img, cx - 1, cy, st[5])
    px(img, cx, cy - 1, st[6])
    px(img, cx + 1, cy, st[3])
    px(img, cx, cy + 1, st[2])


def draw_crossed_keel_fins():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    asp = PAL["asphalt"]

    # Fin 1 (underneath): curved wooden shark-fin keel fin pointing top-left,
    # with straight bolted root edge along bottom-right (x=11..29).
    fin1_cols = {
        2: (3, 3),
        3: (2, 3),
        4: (2, 4),
        5: (1, 4),
        6: (1, 5),
        7: (1, 5),
        8: (1, 6),
        9: (1, 7),
        10: (1, 9),
        11: (1, 10),
        12: (1, 10),
        13: (1, 10),
        14: (1, 9),
        15: (2, 9),
        16: (2, 9),
        17: (2, 9),
        18: (2, 9),
        19: (2, 9),
        20: (3, 8),
        21: (3, 8),
        22: (3, 8),
        23: (4, 8),
        24: (4, 8),
        25: (4, 8),
        26: (5, 7),
        27: (5, 7),
        28: (6, 7),
        29: (6, 7),
    }

    # Fin 2 (leaning on top): curved wooden shark-fin keel fin pointing top-right,
    # with straight bolted root edge along bottom-left (x=2..20).
    fin2_cols = {
        2: (8, 9),
        3: (7, 9),
        4: (6, 9),
        5: (6, 9),
        6: (5, 10),
        7: (5, 10),
        8: (5, 10),
        9: (4, 10),
        10: (4, 10),
        11: (4, 11),
        12: (3, 11),
        13: (3, 11),
        14: (3, 11),
        15: (3, 11),
        16: (2, 12),
        17: (2, 12),
        18: (2, 12),
        19: (2, 12),
        20: (2, 12),
        21: (1, 10),
        22: (1, 8),
        23: (1, 6),
        24: (1, 5),
        25: (1, 4),
        26: (1, 4),
        27: (1, 3),
        28: (2, 3),
        29: (2, 2),
    }

    # 1. Soft opaque ground contact shadows under resting edges
    for x in range(11, 30):
        _, yb = fin1_cols[x]
        px(img, x, yb + 3, asp[0] if x < 24 else asp[1])
    for x in range(3, 22):
        _, yb = fin2_cols.get(x, (12, 12))
        sy = min(15, yb + 3)
        px(img, x, sy, asp[0] if 8 <= x <= 19 else asp[1])
    hspan(img, 20, 22, 14, asp[1])

    # 2. Draw Fin 1 (bottom fin, dark mahogany wood ramp)
    for x, (yt, yb) in fin1_cols.items():
        # 3D front/underside thickness slab
        if x <= 4:
            px(img, x, yb + 1, wd[0])
        else:
            slab_col = wd[3] if 11 <= x <= 20 else wd[2]
            if x == 29:
                px(img, x, yb + 1, wd[0])
            else:
                px(img, x, yb + 1, slab_col)
            px(img, x, yb + 2, wd[0])

        # Top sculpted wooden blade plane
        for y in range(yt, yb + 1):
            if y == yt or x in (2, 29):
                col = wd[0]
            elif y == yt + 1:
                col = wd[6] if x <= 17 else wd[5]
            elif y == yb and x >= 11:
                col = wd[2]
            elif y == yb:
                col = wd[1]
            else:
                d = y - yt
                if d == 2:
                    col = wd[5] if (x + y) % 5 != 0 else wd[4]
                elif d in (3, 4):
                    col = wd[4] if (x - y) % 4 != 0 else wd[3]
                else:
                    col = wd[3] if (x + y) % 3 != 0 else wd[2]
            px(img, x, y, col)

    # Iron bolt holes along Fin 1's straight mounting edge
    draw_bolt_hole(img, 22, 8)
    draw_bolt_hole(img, 26, 7)

    # 3. Cast shadow from leaning Fin 2 onto Fin 1
    for x, (yt2, yb2) in fin2_cols.items():
        for sx in (x + 1, x + 2):
            if sx in fin1_cols:
                yt1, yb1 = fin1_cols[sx]
                for sy in range(yt2 + 1, yb2 + 3):
                    if yt1 < sy <= yb1 + 1:
                        cur = img.getpixel((sx, sy))
                        if cur[3] == 255 and cur != wd[0]:
                            px(img, sx, sy, wd[1] if sx == x + 2 else wd[0])

    # 4. Draw Fin 2 (top leaning fin, golden cedar wood ramp)
    for x, (yt, yb) in fin2_cols.items():
        # 3D front/underside thickness slab
        if x <= 20:
            if x in (2, 20):
                px(img, x, yb + 1, cd[1] if x == 20 else cd[0])
            else:
                px(img, x, yb + 1, cd[3] if x <= 11 else cd[2])
            px(img, x, yb + 2, cd[0])
        elif x <= 24:
            px(img, x, yb + 1, cd[1])
            px(img, x, yb + 2, cd[0])
        elif x <= 28:
            px(img, x, yb + 1, cd[0])

        # Top sculpted wooden blade plane
        for y in range(yt, yb + 1):
            if y == yt or x in (2, 29):
                col = cd[0]
            elif y == yt + 1:
                col = cd[6] if 4 <= x <= 25 else cd[5]
            elif y == yb and x <= 20:
                col = cd[2] if x <= 12 else cd[1]
            elif y == yb:
                col = cd[1]
            else:
                d = y - yt
                if d == 2:
                    col = cd[5] if (x + y) % 5 != 0 else cd[6]
                elif d in (3, 4):
                    col = cd[4] if (x + 2 * y) % 5 != 0 else cd[5]
                elif d in (5, 6):
                    col = cd[3] if (x - y) % 4 != 0 else cd[4]
                else:
                    col = cd[2] if (x + y) % 3 == 0 else cd[3]
            px(img, x, y, col)

    # Wood grain curves on Fin 2 for extra tactile timber character
    for gx, gy in [(8, 7), (9, 7), (10, 7), (14, 6), (15, 6), (16, 5), (17, 5), (18, 5), (19, 4)]:
        px(img, gx, gy, cd[5])
    for gx, gy in [(11, 9), (12, 9), (15, 9), (16, 8), (17, 8), (18, 8), (19, 7)]:
        px(img, gx, gy, cd[2])

    # Iron bolt holes spaced along Fin 2's straight mounting edge
    draw_bolt_hole(img, 5, 9)
    draw_bolt_hole(img, 9, 10)
    draw_bolt_hole(img, 14, 11)
    draw_bolt_hole(img, 18, 12)

    return img


def draw_sailcloth_bucket_nest():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cr = PAL["cream"]
    gl = PAL["glass"]
    st = PAL["steel"]
    rw = PAL["straw"]
    pv = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under tapered bucket base
    hspan(img, 9, 20, 15, pv[0])
    px(img, 8, 14, pv[1])
    px(img, 21, 14, pv[1])
    px(img, 22, 14, pv[1])

    # Small spilled water puddle by the half-collapsed right side
    puddle_y13 = [(23, gl[1]), (24, gl[3]), (25, gl[6]), (26, gl[4]), (27, gl[1])]
    puddle_y14 = [(22, gl[1]), (23, gl[2]), (24, gl[4]), (25, gl[5]), (26, gl[3]), (27, gl[2]), (28, gl[1])]
    for x, c in puddle_y13:
        px(img, x, 13, c)
    for x, c in puddle_y14:
        px(img, x, 14, c)

    # 2. Upright sailcloth canvas bucket body:
    # Left wall stands upright and tapers slightly inward toward base (x=6..8);
    # right wall is half collapsed with accordion zig-zag folds (x=21..24).
    body_bounds = {
        4: (6, 24),
        5: (6, 24),
        6: (7, 22),
        7: (7, 24),
        8: (7, 24),
        9: (7, 22),
        10: (8, 24),
        11: (8, 23),
        12: (8, 21),
        13: (8, 21),
        14: (9, 20),
        15: (10, 19),
    }

    for y, (xl, xr) in body_bounds.items():
        if y == 15:
            hspan(img, xl, xr, y, cr[0])
            continue
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = cr[0]
            elif y == 14 and x in (xl + 1, xr - 1):
                col = cr[0]
            elif x <= 8:
                col = cr[4]
            elif x <= 11:
                col = cr[6] if y <= 10 else cr[5]
            elif x == 12:
                # Stitched vertical sailcloth seam
                col = cr[3] if y % 2 == 0 else cr[4]
            elif x <= 15:
                col = cr[5] if y <= 10 else cr[4]
            elif x <= 18:
                col = cr[4] if y <= 10 else cr[3]
            else:
                col = cr[3] if y <= 9 else cr[2]
            px(img, x, y, col)

    # Collapsed accordion fold ridges and diagonal sag creases on right half
    for x, c in [(19, cr[5]), (20, cr[5]), (21, cr[5]), (22, cr[4]), (23, cr[4])]:
        px(img, x, 7, c)
    for x, y, c in [
        (16, 8, cr[3]), (17, 8, cr[2]), (18, 8, cr[1]), (19, 8, cr[2]), (20, 8, cr[2]), (21, 8, cr[1]), (22, 8, cr[1]), (23, 8, cr[1]),
        (18, 9, cr[2]), (19, 9, cr[1]), (20, 9, cr[1]), (21, 9, cr[1]),
    ]:
        px(img, x, y, c)

    for x, c in [(18, cr[4]), (19, cr[4]), (20, cr[4]), (21, cr[4]), (22, cr[3]), (23, cr[3])]:
        px(img, x, 10, c)
    for x, y, c in [
        (15, 11, cr[3]), (16, 11, cr[2]), (17, 11, cr[1]), (18, 11, cr[2]), (19, 11, cr[2]), (20, 11, cr[1]), (21, 11, cr[1]), (22, 11, cr[1]),
        (17, 12, cr[2]), (18, 12, cr[1]), (19, 12, cr[1]), (20, 12, cr[1]),
    ]:
        px(img, x, y, c)

    # Stiffened corded bottom ring shading
    for x in range(9, 21):
        if x <= 13:
            px(img, x, 13, cr[5])
        elif x <= 17:
            px(img, x, 13, cr[4])
        else:
            px(img, x, 13, cr[2])
    for x in range(11, 19):
        px(img, x, 14, cr[4] if x <= 14 else (cr[3] if x <= 16 else cr[1]))

    # 3. Open 3/4 tilted oval mouth (high on left y=0..2, slumped on right y=3..5)
    # showing shaded inner canvas back wall + glistening blue-teal water inside
    hspan(img, 8, 15, 0, cr[0])

    # Row y=1: upper-left corded rim
    px(img, 7, 1, cr[0])
    hspan(img, 8, 14, 1, cr[6])
    px(img, 15, 1, cr[5])
    hspan(img, 16, 19, 1, cr[0])

    # Row y=2: inner back canvas wall + sloping back-right rim
    px(img, 6, 2, cr[0])
    px(img, 7, 2, cr[6])
    hspan(img, 8, 10, 2, cr[1])
    hspan(img, 11, 13, 2, cr[2])
    hspan(img, 14, 15, 2, cr[3])
    hspan(img, 16, 18, 2, cr[5])
    px(img, 19, 2, cr[4])
    hspan(img, 20, 22, 2, cr[0])

    # Row y=3: upper water meniscus + sloping right inner wall
    px(img, 6, 3, cr[0])
    px(img, 7, 3, cr[6])
    water_y3 = [gl[1], gl[1], gl[2], gl[2], gl[3], gl[3], gl[4], gl[4]]
    for i, c in enumerate(water_y3):
        px(img, 8 + i, 3, c)
    for x, c in [(16, cr[2]), (17, cr[3]), (18, cr[3]), (19, cr[3]), (20, cr[4]), (21, cr[4]), (22, cr[4]), (23, cr[0])]:
        px(img, x, 3, c)

    # Row y=4: main water surface with crisp specular ripples
    px(img, 6, 4, cr[0])
    px(img, 7, 4, cr[5])
    px(img, 8, 4, cr[6])
    water_y4 = [gl[1], gl[2], gl[4], gl[6], gl[6], gl[5], gl[4], gl[3], gl[3], gl[4], gl[5], gl[3]]
    for i, c in enumerate(water_y4):
        px(img, 9 + i, 4, c)
    px(img, 21, 4, cr[2])
    px(img, 22, 4, cr[2])
    px(img, 23, 4, cr[4])
    px(img, 24, 4, cr[0])

    # Row y=5: front water pool against front lip
    px(img, 6, 5, cr[0])
    px(img, 7, 5, cr[4])
    px(img, 8, 5, cr[6])
    px(img, 9, 5, cr[6])
    water_y5 = [gl[2], gl[3], gl[4], gl[4], gl[3], gl[4], gl[5], gl[6], gl[4], gl[3], gl[3], gl[2]]
    for i, c in enumerate(water_y5):
        px(img, 10 + i, 5, c)
    px(img, 22, 5, cr[4])
    px(img, 23, 5, cr[4])
    px(img, 24, 5, cr[0])

    # Row y=6 & y=7: front corded rim collar and 3D under-lip crease
    px(img, 8, 6, cr[5])
    hspan(img, 9, 14, 6, cr[6])
    hspan(img, 15, 19, 6, cr[5])
    hspan(img, 20, 21, 6, cr[4])
    px(img, 22, 6, cr[0])

    hspan(img, 9, 12, 7, cr[3])
    hspan(img, 13, 18, 7, cr[2])

    # 4. Braided hemp rope handles attached via steel grommets (positioned high on sides)
    # Left rope loop handle (x=2..8, y=3..10) with open 2x2 daylight hole at (5..6, 6..7)
    left_rope = [
        (4, 3, rw[0]), (5, 3, rw[0]),
        (3, 4, rw[0]), (4, 4, rw[5]), (5, 4, rw[4]), (6, 4, rw[3]),
        (2, 5, rw[0]), (3, 5, rw[5]), (4, 5, rw[3]), (5, 5, rw[0]), (6, 5, rw[4]),
        (2, 6, rw[0]), (3, 6, rw[4]), (4, 6, rw[0]),
        (2, 7, rw[0]), (3, 7, rw[5]), (4, 7, rw[0]),
        (2, 8, rw[0]), (3, 8, rw[4]), (4, 8, rw[3]), (5, 8, rw[0]), (6, 8, rw[0]),
        (3, 9, rw[0]), (4, 9, rw[3]), (5, 9, rw[4]), (6, 9, rw[2]), (7, 9, rw[3]),
        (4, 10, rw[0]), (5, 10, rw[0]), (6, 10, rw[0]), (7, 10, rw[0]),
    ]
    for x, y, c in left_rope:
        px(img, x, y, c)
    # Left steel grommets
    px(img, 7, 5, st[0])
    px(img, 7, 4, st[5])
    px(img, 8, 9, st[0])
    px(img, 9, 9, st[4])

    # Right rope loop handle (x=22..29, y=5..12), flopped slightly lower on collapsed right side
    right_rope = [
        (25, 5, rw[0]), (26, 5, rw[0]),
        (24, 6, rw[4]), (25, 6, rw[4]), (26, 6, rw[3]), (27, 6, rw[0]),
        (25, 7, rw[0]), (26, 7, rw[0]), (27, 7, rw[4]), (28, 7, rw[0]),
        (26, 8, rw[0]), (27, 8, rw[3]), (28, 8, rw[2]), (29, 8, rw[0]),
        (26, 9, rw[0]), (27, 9, rw[4]), (28, 9, rw[2]), (29, 9, rw[0]),
        (23, 10, rw[2]), (25, 10, rw[0]), (26, 10, rw[3]), (27, 10, rw[2]), (28, 10, rw[0]),
        (24, 11, rw[2]), (25, 11, rw[3]), (26, 11, rw[2]), (27, 11, rw[0]),
        (24, 12, rw[0]), (25, 12, rw[0]), (26, 12, rw[0]),
    ]
    for x, y, c in right_rope:
        px(img, x, y, c)
    # Right steel grommets
    px(img, 23, 5, st[0])
    px(img, 23, 6, rw[3])
    px(img, 22, 10, st[0])
    px(img, 21, 10, st[4])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-crossed-keel-fins", (32, 16), draw_crossed_keel_fins()),
        ("fa-sailcloth-bucket-nest", (32, 16), draw_sailcloth_bucket_nest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()