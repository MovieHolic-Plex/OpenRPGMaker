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
VALID_RGBS = {c[:3] for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, col)


def draw_curling_stone():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ib = PAL["ibushi"]
    co = PAL["concrete"]
    rd = PAL["red"]
    st = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Opaque ground contact shadow
    hline(img, 7, 24, 15, asp[1])
    hline(img, 9, 22, 15, ink[0])
    hline(img, 5, 26, 14, asp[1])
    hline(img, 6, 25, 14, ink[0])

    # Stone body spans by row (3/4 squat cylinder-ellipsoid on flat base)
    spans = {
        3: (9, 22),
        4: (6, 25),
        5: (5, 26),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (4, 27),
        12: (5, 26),
        13: (7, 24),
        14: (10, 21),
    }

    def in_stone(x, y):
        if y not in spans:
            return False
        x0, x1 = spans[y]
        return x0 <= x <= x1

    def band_range(x):
        if x <= 5 or x >= 26:
            return (7, 9)
        if x <= 10 or x >= 21:
            return (8, 10)
        return (9, 11)

    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            by0, by1 = band_range(x)
            is_band = by0 <= y <= by1
            is_edge = (
                not in_stone(x - 1, y)
                or not in_stone(x + 1, y)
                or not in_stone(x, y - 1)
                or not in_stone(x, y + 1)
            )

            if is_edge:
                px(img, x, y, co[0] if is_band else ib[0])
                continue

            if is_band:
                # Pale unpolished granite striking band curving around equator
                if x <= 8:
                    col = co[6] if y == by0 else co[5]
                elif x <= 16:
                    col = co[6] if y == by0 else (co[5] if y == by0 + 1 else co[4])
                elif x <= 21:
                    col = co[4] if y < by1 else co[3]
                elif x <= 25:
                    col = co[3] if y == by0 else co[2]
                else:
                    col = co[1]
                px(img, x, y, col)
            elif y < by0:
                # Polished granite top plane and upper shoulder (top-left lit)
                if x <= 9:
                    col = ib[5]
                elif x <= 17:
                    col = ib[4]
                elif x <= 22:
                    col = ib[3]
                elif x <= 25:
                    col = ib[2]
                else:
                    col = ib[1]
                px(img, x, y, col)
            else:
                # Shaded lower polished granite bowl tapering to flat base
                if x <= 9:
                    col = ib[3]
                elif x <= 18:
                    col = ib[2]
                else:
                    col = ib[1]
                px(img, x, y, col)

    # Polished granite specular gleam on top-left shoulder & subtle mineral grain
    for gx, gy in [(6, 5), (7, 5), (8, 5), (6, 6)]:
        px(img, gx, gy, ib[7])
    for gx, gy in [(9, 5), (5, 6), (7, 6), (8, 6), (6, 7), (10, 4)]:
        px(img, gx, gy, ib[6])
    for gx, gy, gc in [
        (9, 7, ib[4]),
        (14, 7, ib[5]),
        (17, 8, ib[3]),
        (21, 6, ib[4]),
        (23, 7, ib[2]),
        (11, 12, ib[3]),
        (12, 12, ib[3]),
    ]:
        px(img, gx, gy, gc)

    # Matte texture speckles on the pale band
    for bx, by, bc in [
        (7, 8, co[6]),
        (8, 9, co[4]),
        (12, 9, co[6]),
        (14, 10, co[4]),
        (17, 9, co[5]),
        (19, 10, co[3]),
        (22, 9, co[2]),
    ]:
        px(img, bx, by, bc)

    # Red circular top plate / collar seated in center of top plane (y=5..7)
    hline(img, 11, 20, 5, rd[0])
    hline(img, 12, 15, 5, rd[3])
    hline(img, 16, 19, 5, rd[1])  # shadow cast by handle overhead

    px(img, 10, 6, rd[0])
    px(img, 11, 6, rd[3])
    px(img, 12, 6, st[6])  # recessed metal bolt
    hline(img, 13, 15, 6, rd[3])
    hline(img, 16, 19, 6, rd[2])
    px(img, 20, 6, rd[1])
    px(img, 21, 6, rd[0])
    hline(img, 11, 20, 7, rd[0])

    # Thick red gooseneck handle arcing over the top (leaving clear granite gap at y=4, x=13..19)
    # Left base neck rising from collar
    px(img, 9, 5, rd[0])
    px(img, 10, 5, rd[3])
    px(img, 11, 5, rd[2])

    px(img, 9, 4, rd[0])
    px(img, 10, 4, rd[4])
    px(img, 11, 4, rd[2])
    px(img, 12, 4, rd[0])

    # Underside of arch + cantilevered right grip tip
    px(img, 9, 3, rd[0])
    px(img, 10, 3, rd[4])
    px(img, 11, 3, rd[3])
    px(img, 12, 3, rd[1])
    hline(img, 13, 19, 3, rd[0])
    px(img, 20, 3, rd[2])
    px(img, 21, 3, rd[1])
    px(img, 22, 3, rd[0])
    hline(img, 20, 21, 4, rd[0])

    # Mid body of handle arch
    px(img, 9, 2, rd[0])
    px(img, 10, 2, rd[5])
    hline(img, 11, 14, 2, rd[4])
    hline(img, 15, 20, 2, rd[3])
    px(img, 21, 2, rd[2])
    px(img, 22, 2, rd[0])

    # Lit top of handle arch
    px(img, 10, 1, rd[0])
    hline(img, 11, 15, 1, rd[5])
    hline(img, 16, 19, 1, rd[4])
    px(img, 20, 1, rd[3])
    px(img, 21, 1, rd[0])

    # Top outline of handle arch
    hline(img, 11, 20, 0, rd[0])

    return img


def draw_quilt_horse():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cd = PAL["cedar"]
    bl = PAL["blue"]
    wh = PAL["white"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Opaque ground contact shadows under both splayed trestle feet
    for ox in (0, 34):
        hline(img, ox + 1, ox + 12, 29, asp[1])
        hline(img, ox + 1, ox + 5, 29, ink[0])
        hline(img, ox + 8, ox + 12, 29, ink[0])
        hline(img, ox + 1, ox + 5, 30, asp[1])
        hline(img, ox + 2, ox + 4, 30, ink[0])
        hline(img, ox + 8, ox + 12, 30, asp[1])
        hline(img, ox + 9, ox + 11, 30, ink[0])

    def draw_splayed_foot(cx_left, is_right_foot):
        # 12px wide splayed pine trestle foot (x = cx_left - 4 .. cx_left + 7, y = 23..29)
        x0 = cx_left - 4
        t_hi = cd[5] if is_right_foot else cd[6]
        t_mid = cd[4] if is_right_foot else cd[5]
        f_lit = cd[3] if is_right_foot else cd[4]
        f_mid = cd[2] if is_right_foot else cd[3]
        f_shd = cd[1] if is_right_foot else cd[2]

        # y = 23 collar joining post to splayed foot
        px(img, x0 + 3, 23, cd[0])
        hline(img, x0 + 4, x0 + 5, 23, f_lit)
        hline(img, x0 + 6, x0 + 7, 23, f_mid)
        px(img, x0 + 8, 23, cd[0])

        # y = 24 upper splay
        px(img, x0 + 2, 24, cd[0])
        hline(img, x0 + 3, x0 + 4, 24, t_hi)
        hline(img, x0 + 5, x0 + 6, 24, f_lit)
        hline(img, x0 + 7, x0 + 8, 24, t_mid)
        px(img, x0 + 9, 24, cd[0])

        # y = 25 mid splay showing 3/4 top bevels on both angled legs
        px(img, x0 + 1, 25, cd[0])
        hline(img, x0 + 2, x0 + 3, 25, t_hi)
        hline(img, x0 + 4, x0 + 6, 25, f_lit)
        px(img, x0 + 7, 25, f_mid)
        hline(img, x0 + 8, x0 + 9, 25, t_mid)
        px(img, x0 + 10, 25, cd[0])

        # y = 26 wide splay + arched underside cutout
        px(img, x0, 26, cd[0])
        hline(img, x0 + 1, x0 + 2, 26, t_hi)
        hline(img, x0 + 3, x0 + 4, 26, f_lit)
        hline(img, x0 + 5, x0 + 6, 26, cd[0])
        hline(img, x0 + 7, x0 + 8, 26, f_mid)
        hline(img, x0 + 9, x0 + 10, 26, t_mid)
        px(img, x0 + 11, 26, cd[0])

        # y = 27 separated splayed toes
        px(img, x0, 27, cd[0])
        hline(img, x0 + 1, x0 + 2, 27, f_lit)
        px(img, x0 + 3, 27, f_mid)
        px(img, x0 + 4, 27, cd[0])

        px(img, x0 + 7, 27, cd[0])
        hline(img, x0 + 8, x0 + 9, 27, f_mid)
        px(img, x0 + 10, 27, f_shd)
        px(img, x0 + 11, 27, cd[0])

        # y = 28 lower front faces of splayed toes
        px(img, x0, 28, cd[0])
        hline(img, x0 + 1, x0 + 2, 28, f_mid)
        px(img, x0 + 3, 28, cd[0])

        px(img, x0 + 8, 28, cd[0])
        hline(img, x0 + 9, x0 + 10, 28, f_shd)
        px(img, x0 + 11, 28, cd[0])

        # y = 29 grounded bottom outlines
        hline(img, x0, x0 + 3, 29, cd[0])
        hline(img, x0 + 8, x0 + 11, 29, cd[0])

    draw_splayed_foot(5, False)
    draw_splayed_foot(39, True)

    # Two freestanding vertical pine posts (left x=5..8, right x=39..42, y=8..22)
    for y in range(8, 23):
        # Left post
        px(img, 5, y, cd[0])
        px(img, 6, y, cd[2] if y == 9 else (cd[6] if 11 <= y <= 15 else cd[5]))
        px(img, 7, y, cd[2] if y == 9 else (cd[3] if y in (14, 19) else cd[4]))
        px(img, 8, y, cd[0])
        # Right post
        px(img, 39, y, cd[0])
        px(img, 40, y, cd[2] if y == 9 else (cd[3] if y in (12, 17) else cd[4]))
        px(img, 41, y, cd[1] if y == 9 else (cd[2] if y in (14, 20) else cd[3]))
        px(img, 42, y, cd[0])

    # Wooden dowel joinery pegs on posts
    px(img, 6, 10, cd[3])
    px(img, 40, 10, cd[2])

    # Rounded top pine rail (x=3..44, y=4..8) protruding cleanly on both sides of quilt
    hline(img, 4, 43, 4, cd[0])
    px(img, 3, 5, cd[0])
    hline(img, 4, 11, 5, cd[6])
    hline(img, 36, 42, 5, cd[5])
    px(img, 43, 5, cd[4])
    px(img, 44, 5, cd[0])

    px(img, 3, 6, cd[0])
    px(img, 4, 6, cd[6])
    hline(img, 5, 11, 6, cd[5])
    hline(img, 36, 42, 6, cd[4])
    px(img, 43, 6, cd[3])
    px(img, 44, 6, cd[0])

    px(img, 3, 7, cd[0])
    hline(img, 4, 9, 7, cd[3])
    px(img, 10, 7, cd[2])  # cast shadow beside thick quilt
    px(img, 37, 7, cd[1])  # cast shadow on right of thick quilt
    hline(img, 38, 43, 7, cd[2])
    px(img, 44, 7, cd[0])

    hline(img, 4, 43, 8, cd[0])
    # Smooth mortise transition into posts
    hline(img, 6, 7, 8, cd[1])
    hline(img, 40, 41, 8, cd[1])

    # Thick blue quilt folded over rounded top of pine rail (x=11..36, y=2..23)
    # Top rounded fold outline & 3/4 top plane (y=2..9)
    hline(img, 13, 34, 2, bl[0])

    px(img, 12, 3, bl[0])
    hline(img, 13, 25, 3, bl[4])
    hline(img, 26, 34, 3, bl[3])
    px(img, 35, 3, bl[0])

    for y in range(4, 10):
        px(img, 11, y, bl[0])
        px(img, 36, y, bl[0])
        for x in range(12, 36):
            if y <= 6:
                col = bl[4] if x <= 29 else bl[3]
            elif y in (7, 8):
                # Rounded top-front crest catching direct top-left light
                col = bl[5] if x <= 26 else (bl[4] if x <= 32 else bl[3])
            else:
                # y == 9 curve down into front hanging face
                col = bl[4] if x <= 20 else (bl[3] if x <= 30 else bl[2])
            px(img, x, y, col)

    # Foreshortened white diamond patches wrapping across the curved 3/4 top plane (y=4..8)
    top_diamond_spans = {4: 0, 5: 2, 6: 3, 7: 2, 8: 0}
    for cx, is_right in ((18, False), (29, True)):
        for y, hw in top_diamond_spans.items():
            for x in range(cx - hw, cx + hw + 1):
                if abs(x - cx) == hw and hw > 0:
                    col = wh[4] if (is_right and x > cx) else wh[5]
                else:
                    col = wh[5] if (is_right and x > cx) else wh[6]
                px(img, x, y, col)

    # Vertical hanging front face of thick blue quilt (y=10..21)
    for y in range(10, 22):
        px(img, 11, y, bl[0])
        px(img, 36, y, bl[0])
        for x in range(12, 36):
            if x == 12 and y <= 18:
                col = bl[4]  # thick left folded edge highlight
            elif x <= 19:
                col = bl[3] if y <= 15 else bl[2]
            elif x <= 27:
                if x == 23 and y >= 13:
                    col = bl[1]  # soft central fabric drape crease
                elif x == 24 and y <= 18:
                    col = bl[3]
                else:
                    col = bl[2]
            elif x <= 33:
                col = bl[2] if y <= 16 else bl[1]
            else:
                col = bl[1]  # shaded right edge for plush volume
            px(img, x, y, col)

    # Subtle quilted stitch accents in blue border corners
    for sx, sy in [(13, 11), (23, 11), (24, 11), (34, 11), (13, 20), (34, 20)]:
        px(img, sx, sy, bl[1])

    # Two large 9x9 white diamond patches on hanging front face (centers at x=18, 29; y=16)
    for cx, is_right in ((18, False), (29, True)):
        for y in range(12, 21):
            dy = y - 16
            hw = 4 - abs(dy)
            for x in range(cx - hw, cx + hw + 1):
                dx = x - cx
                manhattan = abs(dx) + abs(dy)
                if dx == 0 and dy == 0:
                    col = wh[3]  # subtle quilted center tack stitch
                elif manhattan == 4:
                    if dx > 0 or dy > 0:
                        col = wh[2] if is_right else wh[3]
                    else:
                        col = wh[5] if is_right else wh[6]
                else:
                    if dx <= 0 and dy <= 0:
                        col = wh[6]
                    elif dx > 0 and dy > 0:
                        col = wh[3] if is_right else wh[4]
                    else:
                        col = wh[4] if is_right else wh[5]
                px(img, x, y, col)

    # Plush wavy bound bottom hem + glimpse of back hanging quilt layer at corners (y=22..23)
    px(img, 11, 22, bl[0])
    px(img, 36, 22, bl[0])
    for x in range(12, 36):
        if 15 <= x <= 21 or 26 <= x <= 32:
            px(img, x, 22, bl[2] if x <= 20 else bl[1])
            px(img, x, 23, bl[0])
        else:
            px(img, x, 22, bl[0])
    # Back quilt flap corners peeking 1px lower behind left/right edges
    hline(img, 12, 13, 23, bl[0])
    hline(img, 34, 35, 23, bl[0])

    return img


def draw_ski_pair():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    rt = PAL["rooftile"]
    rd = PAL["red"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    st = PAL["steel"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Ground contact shadow pads under both grounded ski tails
    hline(img, 1, 11, 45, asp[1])
    hline(img, 2, 10, 45, ink[0])
    hline(img, 2, 9, 46, asp[1])
    hline(img, 3, 8, 46, ink[0])
    hline(img, 1, 10, 44, ink[0])

    hline(img, 20, 30, 45, asp[1])
    hline(img, 21, 29, 45, ink[0])
    hline(img, 22, 29, 46, asp[1])
    hline(img, 23, 28, 46, ink[0])
    hline(img, 21, 30, 44, ink[0])

    def ski_b_x0(y):
        # Front ski (\): top-left to bottom-right
        if y <= 4:
            return 4
        if y <= 7:
            return 4
        if y <= 9:
            return 5
        if y <= 11:
            return 6
        if y == 12:
            return 7
        return 8 + (y - 13) // 2

    def ski_a_x0(y):
        # Back ski (/): exact horizontal mirror (top-right to bottom-left)
        return 24 - ski_b_x0(y)

    def paint_upturned_tip(is_front_left):
        # Draws upturned red tip (y=2..12) curving forward in 3/4 perspective
        for y in range(2, 13):
            if y == 2:
                x0, w = (6, 3) if is_front_left else (23, 3)
            elif y == 3:
                x0, w = (5, 5) if is_front_left else (22, 5)
            elif y == 4:
                x0, w = (4, 7) if is_front_left else (21, 7)
            else:
                x0 = ski_b_x0(y) if is_front_left else ski_a_x0(y)
                w = 8

            x1 = x0 + w - 1
            for x in range(x0, x1 + 1):
                if y == 2 or x == x0 or x == x1:
                    px(img, x, y, rd[0])
                    continue

                rel = x - x0
                if y == 12:
                    # Decorative cream-gold trim band separating red tip from birch shaft
                    col = cr[6] if rel <= 2 else (rt[6] if rel <= 4 else cd[4])
                elif y in (3, 4):
                    # Curled upper tip bevel facing upward
                    col = rd[5] if rel <= (w // 2) else rd[4]
                elif y <= 7:
                    # Forward-angled concave 3/4 upper scoop + 3D side bevel
                    if is_front_left and rel == 6:
                        col = rd[5]  # upward-facing thickness edge
                    elif (not is_front_left) and rel == 1:
                        col = rd[5]  # top-left lit thickness edge
                    elif rel <= 3:
                        col = rd[4] if y >= 6 else rd[5]
                    elif rel <= 5:
                        col = rd[3]
                    else:
                        col = rd[2]
                elif y in (8, 9):
                    # Specular forward-curving bend apex closest to viewer
                    col = rd[5] if rel <= 4 else (rd[4] if rel <= 5 else rd[3])
                else:
                    # y in (10, 11): shaded underside of forward tip bend
                    col = rd[3] if rel <= 2 else (rd[2] if rel <= 4 else rd[1])
                px(img, x, y, col)

    def paint_birch_shaft(is_front_left):
        # Broad 8px honey-colored birch shaft (y=13..43) with 3D side thickness & central fuller groove
        for y in range(13, 44):
            x0 = ski_b_x0(y) if is_front_left else ski_a_x0(y)
            x1 = x0 + 7
            if y == 43:
                hline(img, x0, x1, y, fw[0])
                continue

            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    px(img, x, y, fw[0])
                    continue
                rel = x - x0
                if y == 42:
                    # Grounded 3/4 bottom tail bevel
                    col = fw[3] if rel <= 3 else fw[2]
                elif is_front_left:
                    # Front ski (\): rel=6 is upward-facing 3D thickness edge
                    if rel == 1:
                        col = fw[3]
                    elif rel == 2:
                        col = fw[5]
                    elif rel == 3:
                        col = fw[3]  # central fuller groove shadow
                    elif rel == 4:
                        col = rt[6] if (y % 7 != 0) else fw[5]  # lit groove ridge
                    elif rel == 5:
                        col = fw[4]
                    else:
                        col = cd[6]  # upward-facing 3/4 thickness plane
                else:
                    # Back ski (/): rel=1 is top-left-facing 3D thickness edge
                    if rel == 1:
                        col = rt[6]  # bright top-left 3/4 thickness plane
                    elif rel == 2:
                        col = fw[5]
                    elif rel == 3:
                        col = fw[3]  # central fuller groove shadow
                    elif rel == 4:
                        col = fw[5]
                    elif rel == 5:
                        col = fw[4] if (y % 6 != 0) else fw[3]
                    else:
                        col = fw[3]
                px(img, x, y, col)

    # 1. Draw back ski (Ski A: top-right to bottom-left)
    paint_upturned_tip(False)
    paint_birch_shaft(False)

    # Cast overlap drop-shadow from front ski onto back ski around crossing (y=18..27)
    for y in range(18, 28):
        ax0 = ski_a_x0(y)
        bx0 = ski_b_x0(y)
        for x in range(ax0 + 1, ax0 + 7):
            if bx0 - 2 <= x <= bx0 + 9:
                px(img, x, y, fw[1] if (bx0 - 1 <= x <= bx0 + 8) else fw[2])

    # 2. Draw front ski (Ski B: top-left to bottom-right) crossing cleanly over Ski A
    paint_upturned_tip(True)
    paint_birch_shaft(True)

    # 3. Draw blocky 3D leather bindings on both honey-colored front faces (y=29..34)
    def draw_binding(x_top, shift_right, is_right_ski):
        # 9px wide protruding 3/4 leather binding block with visible top plane, boot opening & buckle
        # Top outline (y=29)
        hline(img, x_top + 1, x_top + 7, 29, dw[0])

        # 3/4 Top plane of blocky leather binding + dark boot-toe cavity (y=30)
        px(img, x_top, 30, dw[0])
        hline(img, x_top + 1, x_top + 2, 30, wd[5])
        hline(img, x_top + 3, x_top + 5, 30, dw[1])
        px(img, x_top + 4, 30, dw[0])
        hline(img, x_top + 6, x_top + 7, 30, wd[4])
        px(img, x_top + 8, 30, dw[0])

        # Lit front-top bevel of thick leather toe strap (y=31)
        px(img, x_top, 31, dw[0])
        hline(img, x_top + 1, x_top + 5, 31, wd[5] if not is_right_ski else wd[4])
        px(img, x_top + 1, 31, wd[6] if not is_right_ski else wd[5])
        hline(img, x_top + 6, x_top + 7, 31, wd[4] if not is_right_ski else wd[3])
        px(img, x_top + 8, 31, dw[0])

        # Vertical front face of blocky leather strap + metal buckle (y=32..33)
        xb = x_top + (1 if shift_right else -1)
        px(img, xb, 32, dw[0])
        hline(img, xb + 1, xb + 2, 32, wd[3])
        px(img, xb + 3, 32, dw[4])
        px(img, xb + 4, 32, st[6])  # bright steel buckle pin
        px(img, xb + 5, 32, st[4])  # shaded buckle frame
        hline(img, xb + 6, xb + 7, 32, dw[2])
        px(img, xb + 8, 32, dw[0])

        px(img, xb, 33, dw[0])
        hline(img, xb + 1, xb + 2, 33, dw[4])
        hline(img, xb + 3, xb + 5, 33, dw[3])
        hline(img, xb + 6, xb + 7, 33, dw[1])
        px(img, xb + 8, 33, dw[0])

        # Bottom outline of blocky binding (y=34)
        hline(img, xb + 1, xb + 7, 34, dw[0])

    # Cast shadows directly beneath both protruding bindings on the honey birch faces (y=35)
    ax35 = ski_a_x0(35)
    for x in range(ax35 + 1, ax35 + 7):
        px(img, x, 35, fw[1] if x <= ax35 + 4 else fw[2])

    bx35 = ski_b_x0(35)
    for x in range(bx35 + 1, bx35 + 7):
        px(img, x, 35, fw[1] if x <= bx35 + 4 else fw[2])

    # Left binding on Ski A (x=6..14 -> 5..13) and Right binding on Ski B (x=17..25 -> 18..26)
    draw_binding(6, False, False)
    draw_binding(17, True, True)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            raise ValueError(
                f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at pixel {idx}"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-curling-stone", (32, 16), draw_curling_stone()),
        ("fa-quilt-horse", (48, 32), draw_quilt_horse()),
        ("fa-ski-pair", (32, 48), draw_ski_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()