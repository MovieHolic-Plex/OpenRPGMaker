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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def draw_wedge_pack():
    """fa-camp-wedge-pack: 32x32 russet canvas wedge pack standing open,
    cream flap folded behind dark mouth, two bulging front pockets."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    R = PAL["aka"]       # russet canvas
    C = PAL["cream"]     # cream folded flap
    W = PAL["wood"]      # leather straps
    B = PAL["yellow"]    # brass buckles
    SH0 = PAL["ink"][0]
    SH1 = PAL["asphalt"][0]
    DK0 = PAL["darkwood"][0]
    DK1 = PAL["ink"][0]
    DK2 = PAL["ink"][1]

    # 1. Soft opaque contact shadow under broad wedge base & two pockets
    hline(img, 4, 27, 28, SH1)
    hline(img, 5, 26, 29, SH0)
    hline(img, 7, 14, 30, SH1)
    hline(img, 17, 24, 30, SH1)

    # 2. Cream flap folded over the back edge behind the open mouth (y=2..9)
    hline(img, 8, 23, 2, C[0])
    hline(img, 6, 7, 3, C[0])
    hline(img, 24, 25, 3, C[0])
    px(img, 5, 4, C[0])
    px(img, 26, 4, C[0])
    vline(img, 5, 5, 9, C[0])
    vline(img, 26, 5, 9, C[0])

    # Folded cream flap top roll & body
    hline(img, 8, 15, 3, C[6])
    hline(img, 16, 23, 3, C[5])
    hline(img, 6, 13, 4, C[6])
    hline(img, 14, 20, 4, C[5])
    hline(img, 21, 25, 4, C[4])
    hline(img, 6, 12, 5, C[5])
    hline(img, 13, 20, 5, C[4])
    hline(img, 21, 25, 5, C[3])
    hline(img, 6, 15, 6, C[4])
    hline(img, 16, 25, 6, C[3])
    # Side edges of cream flap hanging down behind upper shoulders
    vline(img, 6, 7, 9, C[3])
    vline(img, 25, 7, 9, C[2])
    # Stitched seam dots along folded cream crest
    for sx in range(8, 24, 2):
        px(img, sx, 4, C[3])
    # Two leather hinge straps folding back over the cream flap
    for lx in (10, 20):
        px(img, lx, 2, W[0])
        px(img, lx + 1, 2, W[0])
        px(img, lx, 3, W[4])
        px(img, lx + 1, 3, W[3])
        px(img, lx, 4, W[3])
        px(img, lx + 1, 4, W[2])
        px(img, lx, 5, W[2])
        px(img, lx + 1, 5, W[1])

    # 3. Broad standing wedge russet body silhouette (widening toward base)
    # Row-by-row horizontal bounds (x_left, x_right)
    body_bounds = {
        6: (7, 24),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (3, 28),
        25: (3, 28),
        26: (3, 28),
        27: (4, 27),
    }

    for y, (xl, xr) in body_bounds.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 6 or y == 27:
                px(img, x, y, R[0])
            else:
                # Base russet body shading (top-left lit, right/bottom darker)
                if x <= xl + 2:
                    col = R[5] if y < 18 else R[4]
                elif x >= xr - 2:
                    col = R[2] if y < 19 else R[1]
                elif x < 16:
                    col = R[4] if y < 20 else R[3]
                else:
                    col = R[3] if y < 19 else R[2]
                px(img, x, y, col)

    # Left wedge side gusset seam line showing 3/4 depth
    for y in range(10, 27):
        xl, _ = body_bounds[y]
        px(img, xl + 1, y, R[5] if y < 20 else R[4])
        if y >= 14:
            px(img, xl + 2, y, R[3])

    # 4. Broad open dark mouth (wedge-shaped 3/4 opening at y=6..14)
    # Rolled back russet lip in front of cream flap
    hline(img, 7, 15, 7, R[5])
    hline(img, 16, 24, 7, R[4])

    # Open hollow dark interior (y=8..13)
    for y in range(8, 14):
        in_l = 8 if y <= 10 else 7
        in_r = 23 if y <= 10 else 24
        if y == 13:
            in_l, in_r = 9, 22
        for x in range(in_l, in_r + 1):
            # Deep cavity shadow on left/front, faint inner gusset catchlight on back-right
            if x >= in_r - 2 and y <= 11:
                px(img, x, y, R[1] if x == in_r else DK2)
            elif x >= 18 and y <= 10:
                px(img, x, y, DK2)
            elif x <= in_l + 3 or y >= 12:
                px(img, x, y, DK0)
            else:
                px(img, x, y, DK1)

    # Inner wedge gusset fold line on right interior wall
    px(img, 21, 8, R[1])
    px(img, 22, 9, R[2])
    px(img, 22, 10, R[1])

    # Thick rolled side & front russet canvas collar around the dark mouth
    for y in range(8, 13):
        px(img, 6, y, R[5] if y <= 10 else R[6])
        if y <= 10:
            px(img, 7, y, R[6] if y == 8 else R[5])
            px(img, 24, y, R[4] if y == 8 else R[3])
        px(img, 25, y, R[3] if y <= 10 else R[2])

    # Curved sagging front mouth rim (y=13..14)
    px(img, 7, 13, R[5])
    px(img, 8, 13, R[6])
    px(img, 23, 13, R[4])
    px(img, 24, 13, R[3])
    hline(img, 8, 15, 14, R[5])
    hline(img, 16, 23, 14, R[4])
    px(img, 10, 14, R[6])
    px(img, 11, 14, R[6])
    # Shadow crease directly under front rim
    hline(img, 7, 24, 15, R[1])
    vline(img, 15, 15, 27, R[1])
    vline(img, 16, 15, 27, R[0])

    # 5. Two bulging pockets on the front (left: x=5..15, right: x=16..26, y=16..28)
    pockets = [
        (5, 15, True),   # left pocket (more top-left lit)
        (16, 26, False), # right pocket (slightly more right-shaded)
    ]
    for px1, px2, is_left in pockets:
        # Outline of bulging pocket
        hline(img, px1 + 1, px2 - 1, 16, R[1])
        hline(img, px1 + 1, px2 - 1, 28, R[0])
        vline(img, px1, 18, 27, R[0])
        vline(img, px2, 18, 27, R[0])
        px(img, px1 + 1, 17, R[0])
        px(img, px2 - 1, 17, R[0])

        # 3/4 Pocket top plane (y=17..18)
        top_hi = R[6] if is_left else R[5]
        top_mid = R[5] if is_left else R[4]
        hline(img, px1 + 2, px2 - 2, 17, top_mid)
        hline(img, px1 + 2, px1 + 5, 17, top_hi)
        hline(img, px1 + 1, px2 - 1, 18, top_mid)
        px(img, px2 - 1, 18, R[3])

        # Rounded pocket flap (y=19..20) + flap underside shadow (y=21)
        flap_l = R[5] if is_left else R[4]
        flap_r = R[4] if is_left else R[3]
        for y in (19, 20):
            hline(img, px1 + 1, px1 + 5, y, flap_l)
            hline(img, px1 + 6, px2 - 1, y, flap_r)
        hline(img, px1 + 1, px2 - 1, 21, R[1])

        # Plump bulging lower pouch (y=22..27)
        for y in range(22, 28):
            for x in range(px1 + 1, px2):
                dx = x - (px1 + 1)
                dy = y - 22
                if y == 27 or x == px2 - 1:
                    col = R[2] if is_left and x < px2 - 2 else R[1]
                elif dx <= 2 and dy <= 2:
                    col = R[6] if (is_left and dx == 1 and dy == 1) else R[5]
                elif dx <= 5 and dy <= 3:
                    col = R[4] if is_left else R[4]
                elif dx <= 6 and dy <= 4:
                    col = R[3]
                else:
                    col = R[2]
                px(img, x, y, col)

        # Vertical leather cinch strap & brass buckle on pocket center
        sx = px1 + 5
        px(img, sx, 18, W[4])
        px(img, sx, 19, W[3])
        px(img, sx, 20, W[2])
        # Brass buckle (3x2) at y=21..22
        px(img, sx - 1, 21, B[5])
        px(img, sx, 21, B[4])
        px(img, sx + 1, 21, B[3])
        px(img, sx - 1, 22, B[4])
        px(img, sx, 22, W[1])
        px(img, sx + 1, 22, B[1])
        # Lower strap tail
        px(img, sx, 23, W[3])
        px(img, sx, 24, W[2])
        px(img, sx, 25, W[0])

    return img


def draw_kettle_cradle():
    """fa-camp-kettle-cradle: 32x32 squat copper kettle resting between two
    crescent-shaped oak runners, broad loop above lid, spout projecting past front runner."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Cu = PAL["orange"]   # copper kettle, lid & spout
    Oak = PAL["wood"]    # crescent oak runners
    St = PAL["steel"]    # broad forged loop handle
    SH0 = PAL["ink"][0]
    SH1 = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under cradle runners & projecting spout
    hline(img, 8, 23, 26, SH0)
    hline(img, 10, 21, 27, SH0)
    hline(img, 7, 9, 27, SH1)
    hline(img, 22, 24, 27, SH1)
    # Drop shadow under the projecting spout tip
    hline(img, 8, 10, 29, SH0)
    px(img, 11, 29, SH1)

    # 2. Back crescent-shaped oak runner (x=3..28, horns rising on left & right)
    back_runner_cols = {
        3: (7, 10),
        4: (6, 12),
        5: (7, 14),
        6: (9, 15),
        7: (10, 16),
        8: (11, 16),
        23: (11, 16),
        24: (10, 16),
        25: (9, 15),
        26: (7, 14),
        27: (6, 12),
        28: (7, 10),
    }
    for x, (yt, yb) in back_runner_cols.items():
        is_left = x < 16
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (3, 28):
                px(img, x, y, Oak[0])
            elif y == yt + 1:
                px(img, x, y, Oak[6] if (is_left and x <= 5) else (Oak[5] if is_left else Oak[4]))
            elif y <= yt + 3:
                px(img, x, y, Oak[4] if is_left else Oak[3])
            else:
                px(img, x, y, Oak[3] if is_left else Oak[2])

    # Oak side stretcher bars connecting back runner to front runner
    for x in (4, 5, 6):
        px(img, x, 12, Oak[0])
        px(img, x, 13, Oak[5])
        px(img, x, 14, Oak[3])
    for x in (25, 26, 27):
        px(img, x, 12, Oak[0])
        px(img, x, 13, Oak[4])
        px(img, x, 14, Oak[2])

    # 3. Squat copper kettle body nestled between back & front runners (x=8..23, y=8..22)
    kettle_rows = {
        8: (12, 19),
        9: (10, 21),
        10: (9, 22),
        11: (9, 22),
        12: (8, 23),
        13: (8, 23),
        14: (8, 23),
        15: (8, 23),
        16: (8, 23),
        17: (8, 23),
        18: (8, 23),
        19: (8, 23),
        20: (9, 22),
        21: (9, 22),
        22: (10, 21),
    }
    for y, (xl, xr) in kettle_rows.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 8 or y == 22:
                px(img, x, y, Cu[0])
            else:
                # 3/4 top shoulder plane (y=9..14) + squat rounded belly (y=15..21)
                if y <= 14:
                    if x <= 13:
                        col = Cu[5] if (x in (10, 11) and y in (11, 12)) else Cu[4]
                    elif x <= 18:
                        col = Cu[3]
                    else:
                        col = Cu[2]
                else:
                    if x == 9:
                        col = Cu[3]
                    elif x in (10, 11):
                        col = Cu[5] if y <= 18 else Cu[4]
                    elif x in (12, 13):
                        col = Cu[4]
                    elif x <= 17:
                        col = Cu[3]
                    elif x <= 20:
                        col = Cu[2]
                    else:
                        col = Cu[2] if y in (17, 18) else Cu[1]
                px(img, x, y, col)

    # Subtle horizontal hammered shoulder seam on squat copper kettle
    hline(img, 9, 12, 14, Cu[4])
    hline(img, 13, 18, 15, Cu[2])
    hline(img, 19, 22, 14, Cu[1])

    # Inset circular copper lid on 3/4 top plane (x=11..20, y=9..13)
    hline(img, 13, 18, 9, Cu[0])
    hline(img, 13, 18, 13, Cu[1])
    px(img, 11, 11, Cu[0])
    px(img, 12, 10, Cu[0])
    px(img, 12, 12, Cu[1])
    px(img, 20, 11, Cu[0])
    px(img, 19, 10, Cu[0])
    px(img, 19, 12, Cu[1])

    # Domed lid surface
    hline(img, 13, 15, 10, Cu[5])
    hline(img, 16, 18, 10, Cu[4])
    hline(img, 12, 14, 11, Cu[5])
    hline(img, 15, 17, 11, Cu[3])
    hline(img, 18, 19, 11, Cu[2])
    hline(img, 13, 15, 12, Cu[4])
    hline(img, 16, 18, 12, Cu[2])

    # Lid central knob (x=15..16, y=8..10)
    px(img, 15, 8, Cu[0])
    px(img, 16, 8, Cu[0])
    px(img, 15, 9, Cu[5])
    px(img, 16, 9, Cu[3])
    px(img, 15, 10, Cu[2])
    px(img, 16, 10, Cu[1])

    # 4. Broad forged steel loop handle rising high above the lid (x=8..23, y=1..11)
    # Top arch bar (y=1..3)
    hline(img, 11, 20, 1, St[0])
    px(img, 10, 2, St[0])
    hline(img, 11, 15, 2, St[5])
    hline(img, 16, 19, 2, St[4])
    px(img, 20, 2, St[3])
    px(img, 21, 2, St[0])

    px(img, 9, 3, St[0])
    px(img, 10, 3, St[4])
    px(img, 11, 3, St[3])
    hline(img, 12, 19, 3, St[0])
    px(img, 20, 3, St[3])
    px(img, 21, 3, St[2])
    px(img, 22, 3, St[0])

    # Left & right broad vertical loop arms (y=4..10)
    px(img, 8, 4, St[0])
    px(img, 9, 4, St[5])
    px(img, 10, 4, St[3])
    px(img, 11, 4, St[0])

    px(img, 20, 4, St[0])
    px(img, 21, 4, St[3])
    px(img, 22, 4, St[2])
    px(img, 23, 4, St[0])

    for y in range(5, 11):
        px(img, 8, y, St[0])
        px(img, 9, y, St[4] if y <= 8 else St[3])
        px(img, 10, y, St[0])

        px(img, 21, y, St[0])
        px(img, 22, y, St[2] if y <= 8 else St[1])
        px(img, 23, y, St[0])

    # Copper rivets anchoring loop ears on kettle shoulders
    px(img, 9, 11, Cu[5])
    px(img, 8, 11, Cu[0])
    px(img, 10, 11, Cu[1])
    px(img, 22, 11, Cu[4])
    px(img, 21, 11, Cu[1])
    px(img, 23, 11, Cu[0])

    # 5. Front crescent-shaped oak runner sweeping across lower front (x=2..29, y=13..26)
    front_runner_cols = {
        2: (14, 16),
        3: (13, 18),
        4: (13, 20),
        5: (15, 21),
        6: (17, 22),
        7: (18, 23),
        8: (19, 24),
        9: (20, 24),
        10: (20, 25),
        11: (21, 25),
        12: (21, 26),
        13: (21, 26),
        14: (21, 26),
        15: (21, 26),
        16: (21, 26),
        17: (21, 26),
        18: (21, 26),
        19: (21, 26),
        20: (21, 25),
        21: (20, 25),
        22: (20, 24),
        23: (19, 24),
        24: (18, 23),
        25: (17, 22),
        26: (15, 21),
        27: (13, 20),
        28: (13, 18),
        29: (14, 16),
    }
    for x, (yt, yb) in front_runner_cols.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (2, 29):
                px(img, x, y, Oak[0])
            elif y == yt + 1:
                # 3/4 top bevel along concave crescent & horn tips
                if x <= 14:
                    px(img, x, y, Oak[6] if x <= 7 else Oak[5])
                elif x <= 21:
                    px(img, x, y, Oak[5])
                else:
                    px(img, x, y, Oak[4])
            elif y == yb - 1:
                px(img, x, y, Oak[2] if x < 18 else Oak[1])
            else:
                # Curved oak wood grain along runner face
                grain = (x + y) % 5 == 0
                if x < 12:
                    px(img, x, y, Oak[3] if grain else Oak[4])
                elif x < 21:
                    px(img, x, y, Oak[2] if grain else Oak[3])
                else:
                    px(img, x, y, Oak[1] if grain else Oak[2])

    # Wooden dowel pins on front crescent horns
    px(img, 5, 18, Oak[5])
    px(img, 5, 19, Oak[1])
    px(img, 26, 18, Oak[4])
    px(img, 26, 19, Oak[1])

    # Cast shadow on front oak runner right next to projecting spout
    px(img, 14, 22, Oak[1])
    px(img, 13, 23, Oak[1])
    px(img, 14, 23, Oak[1])
    px(img, 13, 24, Oak[1])
    px(img, 12, 25, Oak[1])

    # 6. Copper spout emerging from kettle front and projecting past the front runner (y=17..28)
    spout_rows = {
        17: [(12, Cu[1]), (13, Cu[4]), (14, Cu[3]), (15, Cu[1])],
        18: [(11, Cu[0]), (12, Cu[5]), (13, Cu[4]), (14, Cu[2]), (15, Cu[0])],
        19: [(10, Cu[0]), (11, Cu[5]), (12, Cu[4]), (13, Cu[3]), (14, Cu[1]), (15, Cu[0])],
        20: [(10, Cu[0]), (11, Cu[5]), (12, Cu[4]), (13, Cu[2]), (14, Cu[0])],
        21: [(9, Cu[0]), (10, Cu[5]), (11, Cu[4]), (12, Cu[3]), (13, Cu[1]), (14, Cu[0])],
        22: [(9, Cu[0]), (10, Cu[5]), (11, Cu[4]), (12, Cu[2]), (13, Cu[0])],
        23: [(8, Cu[0]), (9, Cu[5]), (10, Cu[4]), (11, Cu[3]), (12, Cu[1]), (13, Cu[0])],
        24: [(8, Cu[0]), (9, Cu[5]), (10, Cu[4]), (11, Cu[2]), (12, Cu[0])],
        25: [(7, Cu[0]), (8, Cu[5]), (9, Cu[4]), (10, Cu[3]), (11, Cu[1]), (12, Cu[0])],
        26: [(7, Cu[0]), (8, Cu[5]), (9, SH0), (10, Cu[4]), (11, Cu[2]), (12, Cu[0])],
        27: [(7, Cu[0]), (8, SH0), (9, SH0), (10, Cu[3]), (11, Cu[0])],
        28: [(7, Cu[0]), (8, Cu[4]), (9, Cu[3]), (10, Cu[0])],
    }
    for y, row_pixels in spout_rows.items():
        for x, col in row_pixels:
            px(img, x, y, col)

    return img


def draw_split_pine_billet():
    """fa-camp-split-pine-billet: 16x16 wedge of split pine lying bark-side down,
    buttery yellow top tapering to a point, thick amber resin streak down blunt cut end."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    Y = PAL["yellow"]    # buttery yellow split pine top
    ST = PAL["straw"]    # cut pine end-grain tones
    W = PAL["wood"]      # dark rough pine bark underside
    O = PAL["orange"]    # thick amber resin streak
    SH0 = PAL["ink"][0]
    SH1 = PAL["asphalt"][0]

    # 1. Opaque contact shadow beneath bark-side-down belly & blunt end
    shadow_pts = [
        (4, 11, SH1), (5, 12, SH1), (6, 13, SH0), (7, 13, SH0),
        (8, 14, SH0), (9, 14, SH0), (10, 14, SH0), (11, 14, SH0),
        (12, 14, SH1), (13, 13, SH1),
    ]
    for x, y, c in shadow_pts:
        px(img, x, y, c)

    # 2. Rough dark pine bark underside ("lies bark-side down")
    bark_cols = {
        2: [(8, W[0])],
        3: [(8, W[2]), (9, W[0])],
        4: [(8, W[3]), (9, W[1]), (10, W[0])],
        5: [(8, W[3]), (9, W[2]), (10, W[1]), (11, W[0])],
        6: [(9, W[3]), (10, W[2]), (11, W[1]), (12, W[0])],
        7: [(9, W[2]), (10, W[1]), (11, W[2]), (12, W[0])],
        8: [(9, W[3]), (10, W[2]), (11, W[1]), (12, W[1]), (13, W[0])],
        9: [(9, W[2]), (10, W[3]), (11, W[1]), (12, W[1]), (13, W[0])],
        10: [(13, W[0])],
        11: [(13, W[0])],
        12: [(13, W[0])],
        13: [(12, W[0])],
        14: [(8, W[1]), (9, W[0])],
    }
    for x, col_pts in bark_cols.items():
        for y, c in col_pts:
            px(img, x, y, c)

    # 3. Buttery yellow split top plane tapering to a point at (1, 7)
    top_cols = {
        1: [(7, Y[0])],
        2: [(6, Y[0]), (7, Y[5])],
        3: [(5, Y[0]), (6, Y[5]), (7, Y[4])],
        4: [(5, Y[0]), (6, Y[5]), (7, Y[4])],
        5: [(4, Y[0]), (5, Y[5]), (6, Y[4]), (7, Y[3])],
        6: [(4, Y[0]), (5, Y[5]), (6, Y[5]), (7, Y[4]), (8, Y[2])],
        7: [(3, Y[0]), (4, Y[5]), (5, Y[4]), (6, Y[3]), (7, Y[4]), (8, Y[2])],
        8: [(3, Y[0]), (4, Y[5]), (5, Y[5]), (6, Y[4]), (7, Y[4]), (8, Y[3])],
        9: [(2, Y[0]), (3, Y[5]), (4, Y[4]), (5, Y[4]), (6, Y[3]), (7, Y[4]), (8, Y[2])],
        10: [(2, Y[0]), (3, Y[5]), (4, Y[4]), (5, Y[3]), (6, Y[4]), (7, Y[3])],
        11: [(2, Y[0]), (3, Y[4]), (4, Y[4]), (5, Y[3]), (6, Y[3])],
        12: [(2, Y[0]), (3, Y[4]), (4, Y[3]), (5, Y[3])],
        13: [(2, Y[0]), (3, Y[3]), (4, Y[2])],
        14: [(3, Y[0])],
    }
    for x, col_pts in top_cols.items():
        for y, c in col_pts:
            px(img, x, y, c)

    # 4. Blunt saw-cut end face (x=10..14, y=4..12)
    cut_end_pts = [
        # Sharp saw-cut upper ridge
        (10, 8, Y[2]), (11, 7, Y[2]), (12, 6, Y[2]), (13, 5, Y[2]), (14, 4, Y[0]),
        # Left side of cut end-grain
        (10, 9, ST[3]), (10, 10, ST[2]), (10, 11, ST[3]), (10, 12, Y[1]),
        # Right side of cut end-grain + outer wood outline
        (13, 6, ST[3]), (13, 7, ST[3]), (13, 8, ST[2]), (13, 9, ST[2]),
        (13, 10, Y[1]), (13, 11, Y[1]),
        (14, 5, Y[0]), (14, 6, Y[1]), (14, 7, Y[0]),
    ]
    for x, y, c in cut_end_pts:
        px(img, x, y, c)

    # 5. Thick amber resin streak running down the blunt cut end (x=11..12, y=6..12)
    resin_pts = [
        (12, 6, O[4]),
        (11, 7, O[4]), (12, 7, O[5]),
        (11, 8, O[5]), (12, 8, O[3]),
        (11, 9, O[4]), (12, 9, O[3]),
        (11, 10, O[3]), (12, 10, O[2]),
        (11, 11, O[4]), (12, 11, O[2]),
        (11, 12, O[3]), (12, 12, O[1]),
    ]
    for x, y, c in resin_pts:
        px(img, x, y, c)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-wedge-pack", (32, 32), draw_wedge_pack()),
        ("fa-camp-kettle-cradle", (32, 32), draw_kettle_cradle()),
        ("fa-camp-split-pine-billet", (16, 16), draw_split_pine_billet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()