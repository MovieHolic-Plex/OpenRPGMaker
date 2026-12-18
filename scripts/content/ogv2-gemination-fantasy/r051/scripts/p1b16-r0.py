import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for shades in RAMPS.values() for (r, g, b, _) in shades
}


def hspan(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 <= x1:
        draw.rectangle([x0, y, x1, y], fill=color)


def set_pixels(
    draw: ImageDraw.ImageDraw,
    coords: list[tuple[int, int]],
    color: tuple[int, int, int, int],
) -> None:
    if coords:
        draw.point(coords, fill=color)


def draw_white_poplar_snag() -> Image.Image:
    """32x48 px: Short white poplar trunk with two thick strips of bark peeling outward from its blunt top."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    con = RAMPS["concrete"]
    wht = RAMPS["white"]
    wod = RAMPS["wood"]
    ced = RAMPS["cedar"]

    # 1. Soft opaque contact shadow under flaring root base (shifted slightly down-right for top-left light)
    draw.polygon([(5, 42), (27, 42), (28, 44), (25, 46), (7, 46), (3, 44)], fill=ink[1])
    draw.polygon([(5, 43), (26, 43), (26, 44), (22, 45), (9, 45), (4, 44)], fill=ink[0])
    hspan(draw, 11, 20, 46, ink[0])

    # 2. Exposed warm brown wood upper cylinder (x=8..23, y=6..29)
    wood_col_shades = {
        8: wod[0],
        9: wod[4],
        10: ced[4],
        11: ced[5],
        12: ced[4],
        13: wod[6],
        14: wod[5],
        15: wod[5],
        16: ced[3],
        17: wod[4],
        18: wod[4],
        19: wod[3],
        20: wod[3],
        21: wod[2],
        22: wod[2],
        23: wod[0],
    }
    for x, shade in wood_col_shades.items():
        draw.rectangle([x, 6, x, 29], fill=shade)

    # Vertical debarked wood grain streaks & checks
    draw.line([(11, 15), (11, 22)], fill=ced[5])
    draw.line([(13, 15), (13, 24)], fill=wod[4])
    draw.line([(16, 16), (16, 27)], fill=wod[3])
    draw.line([(19, 15), (19, 23)], fill=wod[2])
    set_pixels(draw, [(10, 16), (10, 17), (12, 19), (12, 20)], ced[5])
    set_pixels(draw, [(15, 22), (15, 23), (18, 20), (18, 21)], wod[3])

    # 3. Blunt top 3/4 cross-section (ellipse at x=8..23, y=3..14, ~28% of snag height)
    top_spans = {
        3: (12, 19),
        4: (10, 21),
        5: (9, 22),
        6: (8, 23),
        7: (8, 23),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (9, 22),
        13: (10, 21),
        14: (12, 19),
    }
    cx, cy = 15.5, 8.5
    rx, ry = 7.2, 5.2
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            # Exposed outer rim outline along back & upper sides
            is_outer_top = (
                y == 3
                or (y == 4 and (x <= 11 or x >= 20))
                or (y == 5 and (x == 9 or x == 22))
                or (6 <= y <= 11 and (x == 8 or x == 23))
            )
            if is_outer_top:
                img.putpixel((x, y), wod[0])
                continue

            # Front rim lip of the cut cross-section
            is_front_lip = (
                (y == 14)
                or (y == 13 and (x <= 11 or x >= 20))
                or (y == 12 and (x == 9 or x == 22))
            )
            if is_front_lip:
                lip_shade = ced[6] if x <= 14 else (ced[5] if x <= 18 else ced[4])
                img.putpixel((x, y), lip_shade)
                continue

            # Concentric annual growth rings inside cross-section
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            lit_bias = (x - cx) + (y - cy) * 0.8
            if d < 0.20:
                c = wod[2]
            elif d < 0.40:
                c = ced[5] if lit_bias < 0 else ced[4]
            elif d < 0.54:
                c = wod[4] if lit_bias < 1.5 else wod[3]
            elif d < 0.76:
                c = ced[6] if lit_bias < -1.5 else (ced[5] if lit_bias < 2.0 else ced[4])
            elif d < 0.88:
                c = ced[3] if lit_bias < 1.5 else wod[4]
            else:
                c = ced[6] if lit_bias < 0.5 else ced[5]
            img.putpixel((x, y), c)

    # Radial weather crack on blunt top + 1px bevel shadow directly beneath front rim
    set_pixels(draw, [(16, 9), (17, 10), (18, 11), (19, 12)], wod[1])
    set_pixels(draw, [(9, 13), (10, 14), (11, 14), (12, 15), (13, 15), (14, 15), (15, 15)], wod[3])
    set_pixels(draw, [(16, 15), (17, 15), (18, 15), (19, 15), (20, 14), (21, 14), (22, 13)], wod[2])

    # 4. Lower intact white poplar bark jacket & root flare (y=22..45)
    bark_top_y = {
        7: 23,
        8: 22,
        9: 22,
        10: 23,
        11: 25,
        12: 24,
        13: 26,
        14: 28,
        15: 29,
        16: 28,
        17: 27,
        18: 25,
        19: 26,
        20: 24,
        21: 23,
        22: 22,
        23: 23,
        24: 23,
    }

    row_bounds = {}
    for y in range(23, 37):
        row_bounds[y] = (7, 24)
    row_bounds[37] = (6, 25)
    row_bounds[38] = (6, 25)
    row_bounds[39] = (5, 26)
    row_bounds[40] = (5, 26)
    row_bounds[41] = (4, 27)
    row_bounds[42] = (4, 27)
    row_bounds[43] = (4, 27)

    for y, (lx, rx_b) in row_bounds.items():
        width = rx_b - lx
        for x in range(lx, rx_b + 1):
            top_lim = bark_top_y.get(x, 23)
            if y < top_lim:
                continue
            if x == lx or x == rx_b:
                img.putpixel((x, y), con[0])
                continue
            # Cylindrical top-left lighting across white poplar bark
            t = (x - lx) / float(width)
            if t < 0.10:
                c = con[4]
            elif t < 0.30:
                c = wht[6]
            elif t < 0.46:
                c = wht[5]
            elif t < 0.60:
                c = con[6]
            elif t < 0.74:
                c = con[5]
            elif t < 0.85:
                c = con[3]
            elif t < 0.93:
                c = con[2]
            else:
                c = con[1]
            img.putpixel((x, y), c)

    # Ragged torn upper bark collar highlight & recessed step shadow on brown wood
    for x in range(8, 24):
        ty = bark_top_y[x]
        lip = wht[6] if x <= 14 else (con[6] if x <= 19 else con[5])
        img.putpixel((x, ty), lip)
        if 10 <= x <= 21 and ty - 1 >= 16:
            shadow_c = wod[2] if x <= 15 else wod[1]
            img.putpixel((x, ty - 1), shadow_c)

    # Three root toes at y=43..45 + rough dark basal bark fissures
    # Left root toe bottom outline (x=4..9 at y=44)
    hspan(draw, 4, 9, 44, con[0])
    # Right root toe bottom outline (x=21..27 at y=44)
    hspan(draw, 21, 27, 44, con[0])
    # Center-front root toe projecting to y=44..45 (x=11..18)
    img.putpixel((11, 44), con[0])
    set_pixels(draw, [(12, 44), (13, 44)], con[4])
    set_pixels(draw, [(14, 44), (15, 44)], con[3])
    set_pixels(draw, [(16, 44), (17, 44)], con[1])
    img.putpixel((18, 44), con[0])
    hspan(draw, 11, 18, 45, con[0])

    # Dark basal poplar fissures between root buttresses
    set_pixels(draw, [(10, 40)], con[3])
    set_pixels(draw, [(10, 41), (9, 42)], con[1])
    set_pixels(draw, [(10, 42), (9, 43), (10, 43)], con[0])

    set_pixels(draw, [(19, 39)], con[3])
    set_pixels(draw, [(19, 40), (20, 41)], con[2])
    set_pixels(draw, [(19, 41), (20, 42)], con[1])
    set_pixels(draw, [(19, 42), (19, 43), (20, 43)], con[0])

    # Rough dark bark texture at base of roots
    set_pixels(draw, [(6, 42), (7, 43), (14, 43), (23, 42)], con[2])
    set_pixels(draw, [(5, 43), (6, 43), (15, 43), (16, 43), (24, 42), (24, 43), (25, 43), (26, 43)], con[1])

    # Characteristic dark diamond lenticels on white poplar trunk
    set_pixels(draw, [(10, 29), (9, 30), (11, 30)], con[3])
    img.putpixel((10, 30), con[1])

    set_pixels(draw, [(17, 32), (17, 34)], con[3])
    set_pixels(draw, [(16, 33), (18, 33)], con[2])
    img.putpixel((17, 33), con[1])

    set_pixels(draw, [(12, 35), (11, 36), (13, 36)], con[3])
    img.putpixel((12, 36), con[1])

    set_pixels(draw, [(21, 28)], con[2])
    img.putpixel((20, 28), con[1])

    # 5. Two thick strips of white bark peeling outward from near the blunt top
    # Left outward-peeling curled strip (x=1..10, y=9..22)
    left_strip_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        9: [(2, con[0]), (3, con[0]), (4, con[0]), (5, con[0])],
        10: [(1, con[0]), (2, wht[6]), (3, wht[6]), (4, wht[5]), (5, con[6]), (6, con[0])],
        11: [(1, con[0]), (2, wht[6]), (3, wht[5]), (4, con[6]), (5, ced[4]), (6, con[0])],
        12: [(1, con[0]), (2, wht[5]), (3, con[4]), (4, wht[6]), (5, wht[5]), (6, con[0])],
        13: [(1, con[0]), (2, con[3]), (3, con[1]), (4, wht[6]), (5, wht[5]), (6, con[0])],
        14: [(1, con[0]), (2, con[0]), (3, con[0]), (4, wht[6]), (5, wht[5]), (6, con[0])],
        15: [(3, con[0]), (4, wht[6]), (5, wht[5]), (6, con[0])],
        16: [(3, con[0]), (4, wht[6]), (5, con[6]), (6, con[0])],
        17: [(4, con[0]), (5, wht[6]), (6, wht[5]), (7, con[0])],
        18: [(4, con[0]), (5, wht[6]), (6, wht[5]), (7, ced[3]), (8, wod[1])],
        19: [(5, con[0]), (6, wht[6]), (7, wht[5]), (8, con[5]), (9, wod[1])],
        20: [(5, con[0]), (6, wht[6]), (7, wht[5]), (8, con[6]), (9, wod[1])],
        21: [(6, con[0]), (7, wht[6]), (8, wht[5]), (9, con[6]), (10, wod[2])],
        22: [(6, con[0]), (7, wht[5]), (8, wht[6]), (9, wht[5]), (10, con[6])],
    }
    for y, row_px in left_strip_rows.items():
        for x, color in row_px:
            img.putpixel((x, y), color)

    # Right outward-peeling curled strip (x=21..30, y=10..23)
    right_strip_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        10: [(26, con[0]), (27, con[0]), (28, con[0]), (29, con[0])],
        11: [(25, con[0]), (26, ced[4]), (27, wht[5]), (28, con[6]), (29, con[5]), (30, con[0])],
        12: [(25, con[0]), (26, ced[3]), (27, con[6]), (28, con[5]), (29, con[4]), (30, con[0])],
        13: [(25, con[0]), (26, con[6]), (27, con[5]), (28, con[2]), (29, con[4]), (30, con[0])],
        14: [(25, con[0]), (26, con[6]), (27, con[4]), (28, con[1]), (29, con[3]), (30, con[0])],
        15: [(25, con[0]), (26, con[6]), (27, con[4]), (28, con[0]), (29, con[0]), (30, con[0])],
        16: [(25, con[0]), (26, con[5]), (27, con[4]), (28, con[0])],
        17: [(25, con[0]), (26, con[5]), (27, con[3]), (28, con[0])],
        18: [(24, con[0]), (25, con[5]), (26, con[4]), (27, con[0])],
        19: [(23, wod[1]), (24, ced[2]), (25, con[5]), (26, con[3]), (27, con[0])],
        20: [(22, wod[1]), (23, con[5]), (24, con[4]), (25, con[3]), (26, con[0])],
        21: [(22, wod[1]), (23, con[5]), (24, con[4]), (25, con[2]), (26, con[0])],
        22: [(22, con[5]), (23, con[4]), (24, con[2]), (25, con[0])],
        23: [(21, con[5]), (22, con[4]), (23, con[3]), (24, con[1]), (25, con[0])],
    }
    for y, row_px in right_strip_rows.items():
        for x, color in row_px:
            img.putpixel((x, y), color)

    return img


def draw_fallen_magnolia_bloom() -> Image.Image:
    """16x16 px: Fallen ivory magnolia blossom lying on its side as a cupped mass, tapering into a pink base."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    pnk = RAMPS["pink"]
    crm = RAMPS["cream"]
    wod = RAMPS["wood"]

    # 1. Soft opaque contact shadow under the fallen blossom
    hspan(draw, 3, 12, 13, ink[1])
    hspan(draw, 4, 11, 13, ink[0])
    hspan(draw, 4, 11, 14, ink[1])
    hspan(draw, 6, 9, 14, ink[0])

    # 2. Cupped ivory blossom silhouette & material outlines
    draw.polygon([(7, 2), (11, 2), (13, 3), (14, 4), (14, 10), (13, 11), (12, 12), (7, 12), (4, 4)], fill=crm[0])
    # Subtle petal cleft at (14, 6) between upper/back petal tip and front cupped petal
    img.putpixel((14, 6), (0, 0, 0, 0))

    # Tapering pink base silhouette on the left
    draw.polygon([(3, 5), (5, 5), (6, 12), (5, 12), (3, 11), (2, 10), (2, 6)], fill=pnk[0])
    # Tiny snapped stem tip at far left taper
    img.putpixel((1, 8), wod[3])
    img.putpixel((1, 9), wod[0])

    # 3. Upper/back cupped petal top plane (lit from top-left) + concave inner cup hollow on right
    set_pixels(draw, [(7, 3), (8, 3), (6, 4), (7, 4)], crm[6])
    set_pixels(draw, [(9, 3), (10, 3), (8, 4)], crm[5])
    set_pixels(draw, [(11, 3), (9, 4)], crm[4])
    # Concave inner cup visible inside right mouth
    set_pixels(draw, [(10, 4), (13, 4), (10, 5), (13, 5)], crm[3])
    set_pixels(draw, [(11, 4), (12, 4), (11, 5)], crm[2])
    set_pixels(draw, [(12, 5), (12, 6)], crm[1])

    # 4. Overlapping central-front cupped petal (broad lit crest & rounded belly)
    set_pixels(draw, [(7, 5), (8, 5), (8, 6), (9, 6)], crm[6])
    set_pixels(draw, [(6, 5), (9, 5), (6, 6), (7, 6), (10, 6), (6, 7), (7, 7), (8, 7), (9, 7), (6, 8), (7, 8)], crm[5])
    set_pixels(draw, [(11, 6), (10, 7), (8, 8), (9, 8)], crm[4])
    set_pixels(draw, [(11, 7), (12, 7), (10, 8), (13, 8)], crm[3])
    set_pixels(draw, [(11, 8), (12, 8)], crm[2])  # Overlap crease above lower petal

    # 5. Lower-front overlapping petal wrapping underside
    set_pixels(draw, [(9, 9), (10, 9), (11, 9)], crm[4])
    set_pixels(draw, [(8, 9), (12, 9), (8, 10), (9, 10), (10, 10)], crm[3])
    set_pixels(draw, [(7, 9), (13, 9), (7, 10), (11, 10), (12, 10), (8, 11), (9, 11), (10, 11)], crm[2])
    set_pixels(draw, [(13, 10), (7, 11), (11, 11), (12, 11)], crm[1])

    # 6. Tapering pink base shading & smooth blush transition into petals
    set_pixels(draw, [(5, 4), (5, 5), (5, 6), (4, 7), (5, 7), (5, 8), (6, 9)], pnk[5])
    set_pixels(draw, [(4, 5), (3, 6), (4, 6), (3, 7), (4, 8), (5, 9)], pnk[4])
    set_pixels(draw, [(2, 7), (2, 8), (3, 8), (4, 9), (6, 10)], pnk[3])
    set_pixels(draw, [(3, 9), (4, 10), (5, 10)], pnk[2])
    set_pixels(draw, [(2, 9), (3, 10), (5, 11), (6, 11)], pnk[1])

    return img


def draw_riverstone_bowl() -> Image.Image:
    """16x16 px: Squat charcoal river stone with a deep rain-filled hollow in its broad top and pale front lip."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    kur = RAMPS["kuro"]
    ibu = RAMPS["ibushi"]
    gls = RAMPS["glass"]

    # 1. Grounded opaque contact shadow beneath squat stone
    hspan(draw, 2, 13, 12, ink[1])
    hspan(draw, 3, 12, 12, ink[0])
    hspan(draw, 3, 12, 13, ink[1])
    hspan(draw, 4, 11, 13, ink[0])
    hspan(draw, 5, 10, 14, ink[1])
    hspan(draw, 7, 8, 14, ink[0])

    # 2. Squat water-worn charcoal river stone silhouette (14x11 px, x=1..14, y=2..12)
    stone_rows = {
        2: (4, 11),
        3: (2, 13),
        4: (2, 13),
        5: (1, 14),
        6: (1, 14),
        7: (1, 14),
        8: (1, 14),
        9: (1, 14),
        10: (2, 13),
        11: (3, 12),
        12: (4, 11),
    }
    for y, (x0, x1) in stone_rows.items():
        hspan(draw, x0, x1, y, kur[0])

    # Broad charcoal top rim & rounded squat front/side belly (top-left lit)
    # Row 3 (back top shoulder)
    hspan(draw, 4, 6, 3, kur[5])
    hspan(draw, 7, 9, 3, kur[4])
    hspan(draw, 10, 11, 3, kur[3])

    # Row 4 (broad top shoulders + recessed dark back wall of deep hollow)
    img.putpixel((3, 4), kur[5])
    img.putpixel((4, 4), kur[2])
    hspan(draw, 5, 7, 4, kur[1])
    hspan(draw, 8, 10, 4, kur[2])
    hspan(draw, 11, 12, 4, kur[3])

    # Left & right charcoal shoulders/front walls (rows 5..9)
    set_pixels(draw, [(3, 5)], kur[5])
    set_pixels(draw, [(2, 5), (2, 6), (3, 6), (12, 5), (3, 7)], kur[4])
    set_pixels(draw, [(11, 6), (12, 6), (2, 7), (2, 8), (3, 8), (2, 9), (4, 9), (10, 9), (3, 10)], kur[3])
    set_pixels(draw, [(4, 6), (11, 5), (13, 5), (13, 6), (12, 7), (12, 8), (3, 9), (11, 9)], kur[2])
    set_pixels(draw, [(4, 5), (13, 7), (13, 8), (12, 9), (13, 9)], kur[1])

    # Squat charcoal lower front face under the dipping lip (rows 10..11)
    hspan(draw, 4, 8, 10, kur[2])
    hspan(draw, 9, 12, 10, kur[1])
    hspan(draw, 4, 5, 11, kur[2])
    hspan(draw, 6, 11, 11, kur[1])

    # 3. Deep rain-filled hollow worn into the broad top (x=5..10, y=5..7)
    # Overhang deep water shadow on top-left of basin, refracted lighter pool toward bottom-right
    set_pixels(draw, [(5, 5), (5, 6)], gls[0])
    set_pixels(draw, [(8, 5), (6, 6)], gls[1])
    set_pixels(draw, [(9, 5), (10, 5), (7, 6), (8, 6), (5, 7)], gls[2])
    set_pixels(draw, [(9, 6), (6, 7), (7, 7), (10, 7)], gls[3])
    set_pixels(draw, [(10, 6), (8, 7), (9, 7)], gls[4])
    # Crisp rainwater surface specular glint
    img.putpixel((6, 5), gls[6])
    img.putpixel((7, 5), gls[5])

    # 4. Smooth pale mineral lip dipping downward at the front (x=4..11, y=7..9)
    img.putpixel((4, 7), kur[6])
    img.putpixel((11, 7), kur[5])
    # Dipped front saddle rim at y=8
    img.putpixel((4, 8), kur[7])
    set_pixels(draw, [(5, 8), (6, 8)], ibu[7])
    set_pixels(draw, [(7, 8), (8, 8)], kur[7])
    set_pixels(draw, [(9, 8), (10, 8)], kur[6])
    img.putpixel((11, 8), kur[5])
    # Smooth lower thickness of the pale dipping lip at y=9
    img.putpixel((5, 9), kur[6])
    set_pixels(draw, [(6, 9), (7, 9)], kur[7])
    img.putpixel((8, 9), kur[6])
    img.putpixel((9, 9), kur[5])

    return img


def verify_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wilds-white-poplar-snag", (32, 48), draw_white_poplar_snag()),
        ("fa-wilds-fallen-magnolia-bloom", (16, 16), draw_fallen_magnolia_bloom()),
        ("fa-wilds-riverstone-bowl", (16, 16), draw_riverstone_bowl()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()