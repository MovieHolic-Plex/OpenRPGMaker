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
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_pineapple_jam_crock():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yel = PAL["yellow"]
    ora = PAL["orange"]
    fol = PAL["foliage"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the squat crock
    hspan(img, 28, 7, 25, asp[1])
    hspan(img, 29, 6, 26, asp[1])
    hspan(img, 29, 8, 25, ink[0])
    hspan(img, 30, 8, 24, asp[1])
    hspan(img, 30, 10, 22, ink[0])

    # 2. Squat ochre crock silhouette (x0, x1 per row y=11..28)
    crock_spans = {
        11: (7, 24),
        12: (6, 25),
        13: (5, 26),
        14: (5, 26),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }

    for y, (x0, x1) in crock_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 28
                or (y - 1 in crock_spans and (x < crock_spans[y - 1][0] or x > crock_spans[y - 1][1]))
                or (y + 1 in crock_spans and (x < crock_spans[y + 1][0] or x > crock_spans[y + 1][1]))
            )
            if is_edge:
                put(img, x, y, yel[0])
                continue

            u = (x - 4.0) / 23.0
            v = (y - 11.0) / 17.0

            # Base 3D ochre volume with top-left light
            if u < 0.16:
                idx = 3
            elif u < 0.42:
                idx = 4 if v < 0.62 else 3
            elif u < 0.66:
                idx = 3 if v < 0.72 else 2
            elif u < 0.84:
                idx = 2
            else:
                idx = 1

            if v > 0.82:
                idx = max(1, idx - 1)

            # Collar molding (y=12..13) and foot-ring molding (y=26..27)
            if y == 12:
                idx = min(5, idx + 1) if u < 0.48 else idx
            elif y == 13:
                idx = max(1, idx - 1)
            elif y == 26:
                idx = max(1, idx - 1)
            elif y == 27:
                idx = min(4, idx + 1) if 0.18 < u < 0.55 else max(1, idx)

            # Broad diamond pattern pressed into the belly (y=14..25)
            if 14 <= y <= 25:
                norm_x = max(-0.94, min(0.94, (x - 15.5) / 11.5))
                arc_s = int(round(math.asin(norm_x) * 9.6)) + 30
                d1 = (arc_s + (y - 14)) % 6
                d2 = (arc_s - (y - 14) + 60) % 6

                if d1 == 0 or d2 == 0:
                    # Pressed diagonal lattice grooves
                    if d1 == 0 and d2 == 0:
                        col = yel[1] if idx <= 2 else ora[3]
                    else:
                        col = yel[max(1, idx - 1)]
                    put(img, x, y, col)
                    continue
                elif d1 in (1, 2) and d2 in (1, 2) and u < 0.68:
                    # Raised upper-left facet of each broad diamond pillow
                    if d1 == 1 and d2 == 1 and 0.18 <= u <= 0.45 and 15 <= y <= 21:
                        idx = 5
                    else:
                        idx = min(4, idx + 1)
                elif d1 == 3 and d2 == 3:
                    # Subtle central pineapple pip at diamond center
                    if u < 0.52:
                        put(img, x, y, ora[4])
                        continue
                    else:
                        put(img, x, y, ora[3] if idx >= 3 else yel[1])
                        continue
                elif d1 == 5 or d2 == 5:
                    if u > 0.58:
                        idx = max(1, idx - 1)

            put(img, x, y, yel[idx])

    # Ceramic specular highlight on upper-left shoulder
    put(img, 9, 12, yel[5])
    put(img, 10, 12, yel[5])

    # 3. Green ceramic lid base seated in the crock mouth (3/4 top plane)
    for y in range(6, 14):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.2
            dy = (y - 9.5) / 3.6
            dist = dx * dx + dy * dy
            if dist <= 1.0:
                dx_in = (x - 15.5) / 8.1
                dy_in = (y - 9.3) / 2.7
                if dx_in * dx_in + dy_in * dy_in > 1.0:
                    put(img, x, y, fol[0])
                else:
                    if x < 13 and y < 10:
                        c = fol[4]
                    elif x < 18 and y < 11:
                        c = fol[3]
                    else:
                        c = fol[2]
                    put(img, x, y, c)

    # Subtle lid cast shadow on the crock collar
    for x in range(8, 24):
        if img.getpixel((x, 13))[3] == 255 and img.getpixel((x, 12)) == fol[0]:
            if x not in (5, 26):
                put(img, x, 13, yel[1])

    # 4. Five sculpted pineapple leaves forming the green lid crown
    def paint_leaf(rows_dict, shade_fn, internal_seam=True):
        interior = set()
        for ly, (lx0, lx1) in rows_dict.items():
            for lx in range(lx0, lx1 + 1):
                interior.add((lx, ly))
        outline = set()
        for (lx, ly) in interior:
            for nx, ny in ((lx - 1, ly), (lx + 1, ly), (lx, ly - 1), (lx, ly + 1)):
                if (nx, ny) not in interior:
                    outline.add((nx, ny))
        for (ox, oy) in outline:
            if internal_seam and 11 <= ox <= 20 and 6 <= oy <= 9 and img.getpixel((ox, oy))[3] == 255:
                cur = img.getpixel((ox, oy))
                if cur in fol:
                    put(img, ox, oy, fol[1])
                else:
                    put(img, ox, oy, fol[0])
            else:
                put(img, ox, oy, fol[0])
        for (lx, ly) in interior:
            put(img, lx, ly, shade_fn(lx, ly))

    # Leaf 1: Back-center upright pineapple leaf (tip at x=15, y=1)
    leaf_back = {
        2: (15, 15),
        3: (14, 16),
        4: (14, 17),
        5: (13, 17),
        6: (13, 18),
        7: (14, 17),
    }
    paint_leaf(
        leaf_back,
        lambda x, y: fol[6] if x == 15 and y <= 5 else (fol[5] if x <= 15 else fol[3]),
    )

    # Leaf 2: Upper-left arching leaf (tip curling to x=4, y=5)
    leaf_ul = {
        4: (7, 11),
        5: (4, 13),
        6: (6, 14),
        7: (9, 14),
    }
    paint_leaf(
        leaf_ul,
        lambda x, y: fol[6] if y == 5 and 6 <= x <= 11 else (fol[5] if y <= 5 else fol[4]),
    )

    # Leaf 3: Upper-right arching leaf (tip curling to x=27, y=5)
    leaf_ur = {
        4: (20, 24),
        5: (18, 27),
        6: (17, 25),
        7: (17, 22),
    }
    paint_leaf(
        leaf_ur,
        lambda x, y: fol[5] if y == 4 or (y == 5 and x <= 23) else (fol[4] if y == 5 else fol[2]),
    )

    # Leaf 4: Front-left draping leaf overhanging crock shoulder (tip at x=5, y=13)
    leaf_fl = {
        8: (11, 14),
        9: (9, 14),
        10: (7, 13),
        11: (6, 11),
        12: (5, 9),
    }
    paint_leaf(
        leaf_fl,
        lambda x, y: fol[6]
        if (x + y in (19, 20) and y <= 11)
        else (fol[5] if x + y <= 21 else fol[3]),
    )

    # Leaf 5: Front-right draping leaf overhanging crock shoulder (tip at x=26, y=13)
    leaf_fr = {
        8: (17, 20),
        9: (17, 22),
        10: (18, 24),
        11: (20, 25),
        12: (22, 26),
    }
    paint_leaf(
        leaf_fr,
        lambda x, y: fol[5]
        if (y - (x - 17) <= 8)
        else (fol[4] if y <= 10 else fol[2]),
    )

    # Sculpted central crown rosette knob where the 5 leaves meet
    for cx, cy, col in (
        (14, 7, fol[5]),
        (15, 6, fol[6]),
        (16, 6, fol[5]),
        (15, 7, fol[6]),
        (16, 7, fol[4]),
        (17, 7, fol[3]),
        (15, 8, fol[4]),
        (16, 8, fol[3]),
    ):
        put(img, cx, cy, col)

    # Overhang cast shadows from front leaf tips onto ochre shoulder
    for sx, sy in ((6, 14), (7, 14), (8, 14), (23, 14), (24, 14), (25, 14)):
        if img.getpixel((sx, sy)) != yel[0]:
            put(img, sx, sy, yel[1])

    return img


def draw_saltwater_soap_loaf():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    blu = PAL["blue"]
    cw = PAL["coolwhite"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow along the floor (y=15)
    put(img, 2, 15, asp[1])
    hspan(img, 15, 3, 29, ink[0])
    put(img, 30, 15, asp[1])
    put(img, 24, 14, ink[0])

    # 2. U-shaped cutting bow raised behind the trough (x=8..26, y=0..6)
    # Top steel arch of the raised U-bow
    hspan(img, 0, 10, 20, stl[0])
    put(img, 9, 1, stl[0])
    hspan(img, 1, 10, 15, stl[6])
    hspan(img, 1, 16, 20, stl[4])
    put(img, 21, 1, stl[0])

    # Upper corners and dark inner edge leaving open sky at y=3 and y=5
    put(img, 8, 2, stl[0])
    put(img, 9, 2, stl[5])
    put(img, 10, 2, stl[3])
    hspan(img, 2, 11, 19, stl[0])
    put(img, 20, 2, stl[3])
    put(img, 21, 2, stl[4])
    put(img, 22, 2, stl[0])

    # Left & right vertical bow arms down to behind the trough (y=3..6)
    for by in (3, 4, 5, 6):
        put(img, 8, by, stl[0])
        put(img, 9, by, stl[5] if by <= 4 else stl[4])
        put(img, 10, by, stl[0])
        put(img, 20, by, stl[0])
        put(img, 21, by, stl[4] if by == 3 else stl[3])
        put(img, 22, by, stl[0])

    # Taut steel cutting wire stretched horizontally across open U-bow at y=4
    hspan(img, 4, 11, 16, stl[6])
    hspan(img, 4, 17, 19, stl[5])

    # Turned oak grip handle extending from the right side of the cutting bow
    hspan(img, 2, 23, 25, wood[0])
    put(img, 22, 3, wood[2])
    put(img, 23, 3, wood[6])
    put(img, 24, 3, wood[5])
    put(img, 25, 3, wood[4])
    put(img, 26, 3, wood[0])
    hspan(img, 4, 23, 25, wood[0])

    # 3. Low oak trough back rim & closed left end-board
    hspan(img, 6, 1, 23, wood[0])
    put(img, 23, 7, wood[3])
    put(img, 24, 7, wood[0])
    put(img, 23, 8, wood[2])
    put(img, 24, 8, wood[0])

    # Closed left oak end-board (x=1..3, y=6..14)
    for ty in range(7, 14):
        put(img, 1, ty, wood[0])
        put(img, 2, ty, wood[6] if ty <= 8 else (wood[5] if ty <= 11 else wood[4]))
        put(img, 3, ty, wood[2] if ty >= 10 else wood[3])
    hspan(img, 14, 1, 24, wood[0])

    # Open oak floor chute extending out at the open cutting end (x=20..24, y=12..13)
    hspan(img, 13, 20, 24, wood[3])
    put(img, 21, 13, wood[4])
    put(img, 24, 13, wood[2])

    # 4. Long blue saltwater soap loaf filling the trough (x=3..22, y=6..12)
    hspan(img, 6, 4, 21, blu[0])
    put(img, 22, 6, blu[0])
    for sy in (7, 8, 9):
        for sx in range(4, 22):
            if sy == 7:
                c = blu[4] if sx < 17 else blu[3]
            elif sy == 8:
                c = blu[5] if sx < 15 else blu[4]
            else:
                c = blu[5] if sx < 13 else (blu[4] if sx < 19 else blu[3])
            put(img, sx, sy, c)

    # Sea-salt crystals and pale saltwater swirl across the loaf top plane
    for mx, my, mc in (
        (6, 7, blu[5]),
        (7, 7, cw[5]),
        (8, 8, cw[4]),
        (11, 7, blu[5]),
        (12, 8, cw[5]),
        (13, 8, blu[5]),
        (16, 7, cw[4]),
        (17, 8, blu[5]),
        (19, 8, cw[4]),
    ):
        put(img, mx, my, mc)

    # Exposed vertical cross-section of the soap loaf at the open front/cutting end
    for cy in range(7, 13):
        put(img, 22, cy, blu[0] if cy == 7 else blu[1])
        for cx in (20, 21):
            if cy == 7:
                put(img, cx, cy, blu[4])
            elif cy <= 10:
                put(img, cx, cy, blu[3] if cx == 20 else blu[2])
            else:
                put(img, cx, cy, blu[2] if cx == 20 else blu[1])
    put(img, 20, 9, cw[4])
    put(img, 21, 10, blu[4])

    # 5. Low oak front wall (x=2..19, y=10..14) with vertical cutting kerf slot at x=18
    for fx in range(3, 20):
        if fx == 18:
            # Wire-cutting kerf slot in front oak wall
            put(img, fx, 10, wood[1])
            put(img, fx, 11, wood[0])
            put(img, fx, 12, wood[0])
            put(img, fx, 13, wood[1])
            continue
        if fx == 19:
            put(img, fx, 10, wood[4])
            put(img, fx, 11, wood[3])
            put(img, fx, 12, wood[2])
            put(img, fx, 13, wood[1])
            put(img, 20, 11, wood[0])
            put(img, 20, 12, wood[0])
            continue

        # Top rim highlight of low oak front plank
        put(img, fx, 10, wood[6] if fx < 12 else wood[5])
        # Wood grain across front face
        g11 = wood[4] if (fx % 5 != 0) else wood[5]
        g12 = wood[3] if (fx % 4 != 1) else wood[4]
        g13 = wood[2] if fx > 8 else wood[3]
        put(img, fx, 11, g11)
        put(img, fx, 12, g12)
        put(img, fx, 13, g13)

    # Oak joinery pegs on front plank
    put(img, 4, 12, wood[1])
    put(img, 16, 12, wood[1])

    # 6. One thick blue soap slice tipped against the open end (x=23..30, y=6..14)
    slice_map = {
        6: {23: blu[0], 24: blu[0], 25: blu[0], 26: blu[0]},
        7: {23: blu[0], 24: blu[5], 25: cw[5], 26: blu[4], 27: blu[0], 28: blu[0]},
        8: {23: blu[0], 24: blu[4], 25: blu[5], 26: blu[3], 27: blu[3], 28: blu[4], 29: blu[0]},
        9: {24: blu[0], 25: blu[4], 26: blu[3], 27: cw[4], 28: blu[3], 29: blu[0]},
        10: {24: blu[0], 25: blu[4], 26: blu[5], 27: blu[3], 28: blu[2], 29: blu[3], 30: blu[0]},
        11: {25: blu[0], 26: blu[4], 27: blu[3], 28: blu[3], 29: blu[2], 30: blu[0]},
        12: {25: blu[0], 26: blu[3], 27: blu[4], 28: blu[2], 29: blu[2], 30: blu[0]},
        13: {25: blu[0], 26: blu[3], 27: blu[2], 28: blu[1], 29: blu[1], 30: blu[0]},
        14: {25: blu[0], 26: blu[0], 27: blu[0], 28: blu[0], 29: blu[0], 30: blu[0]},
    }
    for sy, row in slice_map.items():
        for sx, scol in row.items():
            put(img, sx, sy, scol)

    return img


def draw_crated_ship_basin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    strw = PAL["straw"]
    tl = PAL["teal"]
    cw = PAL["coolwhite"]
    wht = PAL["white"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath the square straw packing frame
    put(img, 3, 29, asp[1])
    hspan(img, 29, 4, 28, ink[0])
    put(img, 29, 29, asp[1])
    put(img, 4, 30, asp[1])
    hspan(img, 30, 5, 27, ink[0])
    put(img, 28, 30, asp[1])

    # 2. Square straw packing frame (x=3..28, y=4..29)
    # Top plane footprint (x=3..28, y=4..21) + thick bundled front face (y=21..29)
    for y in range(4, 30):
        for x in range(3, 29):
            # Rounded-square corner clip at outer corners
            if (x in (3, 28) and y in (4, 29)):
                continue
            is_border = (
                x == 3
                or x == 28
                or y == 4
                or y == 29
                or (x in (4, 27) and y in (4, 29))
            )
            if is_border:
                put(img, x, y, strw[0])
                continue

            # Top plane of square straw frame (y=5..20)
            if y <= 20:
                if x < 16 and y < 13:
                    idx = 5 if ((x + y) % 3 == 0) else 4
                elif x < 16 or y < 12:
                    idx = 4 if ((x * 2 + y) % 3 != 0) else 3
                else:
                    idx = 3 if ((x + y) % 2 == 0) else 2

                # Corner binding lashing straps on straw frame corners
                if (y == 8 or y == 18) and (x <= 7 or x >= 24):
                    idx = max(1, idx - 2)
                if (x == 7 or x == 24) and (y <= 8 or y >= 17):
                    idx = max(1, idx - 1)

                # Cast shadow on straw side rails directly beneath the anchor handles
                if 9 <= y <= 19 and (x <= 7 or x >= 24):
                    if 12 <= y <= 16:
                        idx = 1
                    elif 10 <= y <= 18:
                        idx = max(1, idx - 1)

                put(img, x, y, strw[idx])
            else:
                # Front face of square straw packing frame (y=21..28)
                # Top bolster lip at left/right corner posts (x=4..8, x=23..27, y=21..22)
                if y == 21:
                    idx = 5 if x < 11 else (4 if x < 21 else 3)
                elif y in (22, 24, 26):
                    # Bundled horizontal golden straw strands
                    idx = 4 if x < 14 else (3 if x < 23 else 2)
                elif y in (23, 25):
                    # Texture crevices between horizontal straw bundles
                    idx = 3 if x < 12 else (2 if x < 22 else 1)
                elif y == 27:
                    idx = 2 if x < 16 else 1
                else:
                    idx = 1

                # Vertical twine/straw binding wraps cinching the front packing rail
                if x in (8, 13, 18, 23):
                    if y in (21, 28):
                        idx = 1
                    else:
                        idx = max(1, idx - 1)

                put(img, x, y, strw[idx])

    # Inner cradle shadow line along front straw bolster top edge
    for x in range(4, 28):
        if x <= 8 or x >= 23:
            put(img, x, 20, strw[2] if x < 16 else strw[1])

    # 3. Deep teal enamel basin exterior front belly nestled into the straw cradle
    # Centered at cx=15.5, dipping cleanly down to y=23 in the middle of the straw frame
    for y in range(13, 25):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.2
            dy = (y - 13.8) / 9.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dx_in = (x - 15.5) / 8.2
                dy_in = (y - 13.5) / 8.8
                if dx_in * dx_in + dy_in * dy_in > 1.0 and y >= 17:
                    put(img, x, y, tl[0])
                elif y >= 16:
                    u = (x - 7.0) / 17.0
                    if u < 0.18:
                        c = tl[3]
                    elif u < 0.44:
                        c = tl[4] if y <= 20 else tl[3]
                    elif u < 0.68:
                        c = tl[3] if y <= 20 else tl[2]
                    elif u < 0.85:
                        c = tl[2] if y <= 19 else tl[1]
                    else:
                        c = tl[1]
                    put(img, x, y, c)

    # Glossy specular highlight on the curved teal enamel front belly
    put(img, 10, 19, tl[5])
    put(img, 11, 20, tl[5])
    put(img, 12, 20, tl[5])

    # 4. Rolled teal enamel rim & deep concave pale enamel interior (y=5..19, x=6..25)
    for y in range(5, 20):
        for x in range(6, 26):
            dx_out = (x - 15.5) / 9.2
            dy_out = (y - 12.0) / 7.1
            r_out = dx_out * dx_out + dy_out * dy_out
            if r_out > 1.0:
                continue

            dx_rim_in = (x - 15.5) / 8.1
            dy_rim_in = (y - 12.0) / 6.0
            r_rim_in = dx_rim_in * dx_rim_in + dy_rim_in * dy_rim_in

            dx_bowl = (x - 15.5) / 6.8
            dy_bowl = (y - 12.1) / 4.8
            r_bowl = dx_bowl * dx_bowl + dy_bowl * dy_bowl

            if r_rim_in > 1.0:
                # Outer 1px dark teal outline of rolled rim
                put(img, x, y, tl[0])
            elif r_bowl > 1.0:
                # Rolled glossy teal enamel rim top surface
                angle_light = (x - 15.5) * 0.7 + (y - 12.0) * 0.9
                if angle_light < -4.5:
                    c = tl[5]
                elif angle_light < 0.5:
                    c = tl[4]
                elif angle_light < 4.5:
                    c = tl[3]
                else:
                    c = tl[2]
                # Bright front-left rim specular catchlight
                if 9 <= x <= 14 and 16 <= y <= 17:
                    c = tl[5]
                put(img, x, y, c)
            else:
                # Deep concave pale enamel interior (reverse shading for hollow depth!)
                dx_inner_edge = (x - 15.5) / 5.9
                dy_inner_edge = (y - 12.3) / 4.0
                if dx_inner_edge * dx_inner_edge + dy_inner_edge * dy_inner_edge > 1.0 and (
                    x < 18 and y < 14
                ):
                    # Crisp rim overhang shadow seam inside upper-left wall
                    put(img, x, y, cw[0] if (x + y < 22) else cw[1])
                    continue

                # Concave bowl wall vs recessed flat basin bottom well
                dx_well = (x - 15.8) / 4.2
                dy_well = (y - 12.8) / 2.6
                in_well = (dx_well * dx_well + dy_well * dy_well) <= 1.0

                shade_val = (x - 15.5) * 0.75 + (y - 12.0) * 1.05
                if in_well:
                    # Deep recessed bottom well of the basin
                    if dx_well * dx_well + dy_well * dy_well > 0.72 and (x < 16 or y < 13):
                        c = cw[3]
                    elif shade_val < 0.0:
                        c = cw[4]
                    elif shade_val < 3.2:
                        c = cw[5]
                    else:
                        c = wht[6]
                else:
                    # Steep inner enamel walls curving down into the basin
                    if shade_val < -3.8:
                        c = cw[1]
                    elif shade_val < -1.2:
                        c = cw[2]
                    elif shade_val < 1.8:
                        c = cw[3]
                    elif shade_val < 4.2:
                        c = cw[4]
                    elif shade_val < 6.0:
                        c = cw[5]
                    else:
                        c = wht[6]
                put(img, x, y, c)

    # 5. Two broad anchor-shaped side handles jutting left (x=0..6) and right (x=25..31)
    O = tl[0]
    D = tl[1]
    S = tl[2]
    M = tl[3]
    L = tl[4]
    H = tl[5]

    left_anchor = {
        7: {2: O, 3: O, 4: O},
        8: {1: O, 2: H, 3: L, 4: L, 5: O},
        9: {0: O, 1: H, 2: L, 3: O, 4: O, 6: O},
        10: {0: O, 1: H, 2: M, 3: O, 5: O, 6: L},
        11: {0: O, 1: L, 2: M, 3: O, 5: O, 6: L},
        12: {0: O, 1: H, 2: L, 3: L, 4: O, 5: O, 6: H},
        13: {0: O, 1: H, 2: L, 3: L, 4: L, 5: L, 6: H},
        14: {0: O, 1: M, 2: L, 3: M, 4: M, 5: M, 6: L},
        15: {0: O, 1: S, 2: M, 3: O, 4: O, 5: O, 6: M},
        16: {0: O, 1: M, 2: S, 3: O, 5: O, 6: S},
        17: {0: O, 1: M, 2: S, 3: O, 4: O, 6: O},
        18: {1: O, 2: L, 3: M, 4: M, 5: O},
        19: {2: O, 3: O, 4: O},
    }

    right_shade_map = {
        O: O,
        D: D,
        S: D,
        M: S,
        L: M,
        H: L,
    }

    for ay, row in left_anchor.items():
        for ax, acol in row.items():
            put(img, ax, ay, acol)
            rx = 31 - ax
            rcol = right_shade_map[acol]
            # Keep crisp top-left glint on upper fluke & shank of right anchor handle
            if ay in (8, 13) and acol == H:
                rcol = L
            put(img, rx, ay, rcol)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pineapple-jam-crock", (32, 32), draw_pineapple_jam_crock()),
        ("fa-saltwater-soap-loaf", (32, 16), draw_saltwater_soap_loaf()),
        ("fa-crated-ship-basin", (32, 32), draw_crated_ship_basin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()