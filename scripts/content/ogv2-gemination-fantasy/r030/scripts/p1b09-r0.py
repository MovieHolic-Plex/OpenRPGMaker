import os
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for shades in PAL.values() for rgba in shades}


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        set_px(img, x, y, color)


def draw_outlined_pixels(img, pixel_map, outline_color):
    for (x, y) in pixel_map:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pixel_map:
                set_px(img, nx, ny, outline_color)
    for (x, y), col in pixel_map.items():
        set_px(img, x, y, col)


def draw_five_pointed_pear(img, cx, top_y, yel):
    # Five-pointed golden pear: narrow 3/4 lit upper neck flaring into a heavy 5-pointed body
    interior_rel = {
        # Pear neck (top plane lit from top-left)
        (0, 1): yel[4],
        (-1, 2): yel[5], (0, 2): yel[4], (1, 2): yel[3],
        (-1, 3): yel[5], (0, 3): yel[4], (1, 3): yel[3],
        # Pear shoulder top-plane swell
        (-2, 4): yel[4], (-1, 4): yel[5], (0, 4): yel[4], (1, 4): yel[3], (2, 4): yel[2],
        (-2, 5): yel[4], (-1, 5): yel[4], (0, 5): yel[4], (1, 5): yel[3], (2, 5): yel[2],
        # Upper left & right star points (Point 1 at dx=-4, Point 5 at dx=+4)
        (-4, 6): yel[5], (-3, 6): yel[4], (-2, 6): yel[4], (-1, 6): yel[3],
        (0, 6): yel[4], (1, 6): yel[3], (2, 6): yel[2], (3, 6): yel[2], (4, 6): yel[1],
        (-3, 7): yel[4], (-2, 7): yel[3], (-1, 7): yel[3], (0, 7): yel[4],
        (1, 7): yel[3], (2, 7): yel[2], (3, 7): yel[1],
        # Slight waist before lower points
        (-2, 8): yel[4], (-1, 8): yel[3], (0, 8): yel[3], (1, 8): yel[2], (2, 8): yel[2],
        # Lower diagonal swell
        (-3, 9): yel[4], (-2, 9): yel[3], (-1, 9): yel[2], (0, 9): yel[3],
        (1, 9): yel[2], (2, 9): yel[2], (3, 9): yel[1],
        # Lower-left point (Point 2), center lobe, lower-right point (Point 4)
        (-3, 10): yel[3], (-1, 10): yel[2], (0, 10): yel[3], (1, 10): yel[2], (3, 10): yel[1],
        # Bottom-center point (Point 3)
        (0, 11): yel[2],
    }
    pixel_map = {(cx + dx, top_y + dy): col for (dx, dy), col in interior_rel.items()}
    draw_outlined_pixels(img, pixel_map, yel[0])
    # Stem connection pixel at top_y
    set_px(img, cx, top_y, yel[0])


def make_wishbone_sapling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    soil = PAL["soil"]
    st = PAL["steel"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]

    # 1. Ground contact shadow under soil mound
    hspan(img, 10, 21, 30, ink[0])
    set_px(img, 9, 30, ink[1])
    set_px(img, 22, 30, ink[1])
    set_px(img, 8, 29, ink[0])
    set_px(img, 9, 29, ink[0])
    set_px(img, 22, 29, ink[0])
    set_px(img, 23, 29, ink[0])
    set_px(img, 23, 28, ink[1])

    # 2. 3/4 Top-down soil mound around roots
    draw.polygon([(10, 25), (21, 25), (23, 27), (21, 29), (10, 29), (8, 27)], fill=soil[0])
    # Top plane of soil (y=26..27)
    hspan(img, 9, 12, 26, soil[4])
    hspan(img, 13, 18, 26, soil[3])
    hspan(img, 19, 22, 26, soil[2])
    set_px(img, 10, 26, soil[5])
    set_px(img, 11, 26, soil[5])

    hspan(img, 9, 11, 27, soil[3])
    hspan(img, 12, 13, 27, soil[4])
    hspan(img, 14, 18, 27, soil[2])
    hspan(img, 19, 22, 27, soil[2])

    # Front face of soil (y=28)
    hspan(img, 9, 12, 28, soil[2])
    hspan(img, 13, 22, 28, soil[1])
    set_px(img, 11, 28, soil[3])
    set_px(img, 16, 28, soil[2])
    hspan(img, 10, 21, 29, soil[0])
    set_px(img, 8, 28, soil[0])
    set_px(img, 23, 28, soil[0])

    # 3. Silver-barked sapling root base & low fork close to soil
    root_rows = {
        27: [(12, 0), (13, 4), (14, 3), (15, 2), (16, 2), (17, 1), (18, 1), (19, 0)],
        26: [(13, 0), (14, 5), (15, 4), (16, 3), (17, 2), (18, 0)],
        25: [(14, 0), (15, 5), (16, 4), (17, 2), (18, 0)],
        24: [(14, 0), (15, 6), (16, 4), (17, 2), (18, 0)],
    }
    for y, cols in root_rows.items():
        for x, idx in cols:
            set_px(img, x, y, st[idx])

    # 4. Back-left wishbone branch (graceful S-curve up to left-top hook & drooping tip)
    left_branch = {
        23: [(13, 0), (14, 5), (15, 4), (16, 0)],
        22: [(12, 0), (13, 5), (14, 4), (15, 2), (16, 0)],
        21: [(12, 0), (13, 6), (14, 4), (15, 0)],
        20: [(11, 0), (12, 5), (13, 3), (14, 0)],
        19: [(11, 0), (12, 5), (13, 4), (14, 0)],
        18: [(11, 0), (12, 6), (13, 3), (14, 0)],
        17: [(11, 0), (12, 5), (13, 2), (14, 0)],
        16: [(11, 0), (12, 5), (13, 3), (14, 0)],
        15: [(12, 0), (13, 6), (14, 3), (15, 0)],
        14: [(12, 0), (13, 5), (14, 3), (15, 0)],
        13: [(12, 0), (13, 5), (14, 2), (15, 0)],
        12: [(12, 0), (13, 6), (14, 3), (15, 0)],
        11: [(11, 0), (12, 5), (13, 3), (14, 0)],
        10: [(11, 0), (12, 5), (13, 2), (14, 0)],
        9:  [(10, 0), (11, 6), (12, 3), (13, 0)],
        8:  [(10, 0), (11, 5), (12, 2), (13, 0)],
        7:  [(9, 0), (10, 5), (11, 3), (12, 0)],
        6:  [(4, 0), (5, 4), (6, 0), (8, 0), (9, 5), (10, 3), (11, 0)],
        5:  [(4, 0), (5, 5), (6, 2), (7, 0), (8, 5), (9, 3), (10, 0)],
        4:  [(4, 0), (5, 6), (6, 4), (7, 3), (8, 4), (9, 2), (10, 0)],
        3:  [(5, 0), (6, 6), (7, 5), (8, 4), (9, 0)],
        2:  [(6, 0), (7, 0), (8, 0)],
    }
    for y, cols in left_branch.items():
        for x, idx in cols:
            set_px(img, x, y, st[idx])

    # 5. Front-right wishbone branch (steps forward in front at the fork)
    right_branch = {
        24: [(15, 0), (16, 6), (17, 4), (18, 2), (19, 0)],
        23: [(15, 0), (16, 6), (17, 5), (18, 3), (19, 0)],
        22: [(16, 0), (17, 5), (18, 4), (19, 2), (20, 0)],
        21: [(17, 0), (18, 5), (19, 3), (20, 0)],
        20: [(18, 0), (19, 6), (20, 3), (21, 0)],
        19: [(18, 0), (19, 5), (20, 3), (21, 0)],
        18: [(18, 0), (19, 5), (20, 2), (21, 0)],
        17: [(18, 0), (19, 6), (20, 3), (21, 0)],
        16: [(17, 0), (18, 5), (19, 3), (20, 0)],
        15: [(17, 0), (18, 5), (19, 2), (20, 0)],
        14: [(17, 0), (18, 6), (19, 3), (20, 0)],
        13: [(17, 0), (18, 5), (19, 3), (20, 0)],
        12: [(18, 0), (19, 5), (20, 2), (21, 0)],
        11: [(18, 0), (19, 6), (20, 3), (21, 0)],
        10: [(19, 0), (20, 5), (21, 3), (22, 0)],
        9:  [(19, 0), (20, 5), (21, 2), (22, 0)],
        8:  [(20, 0), (21, 6), (22, 3), (23, 0)],
        7:  [(21, 0), (22, 5), (23, 2), (24, 0), (25, 0), (26, 3), (27, 0)],
        6:  [(21, 0), (22, 5), (23, 3), (24, 0), (25, 4), (26, 2), (27, 0)],
        5:  [(21, 0), (22, 6), (23, 4), (24, 3), (25, 4), (26, 1), (27, 0)],
        4:  [(22, 0), (23, 6), (24, 5), (25, 3), (26, 0)],
        3:  [(23, 0), (24, 0), (25, 0)],
    }
    for y, cols in right_branch.items():
        for x, idx in cols:
            set_px(img, x, y, st[idx])

    # 6. Single dark leaf sprouting on the lower front branch beneath the hanging pears
    leaf_interior = {
        (21, 21): fol[3], (22, 21): fol[3],
        (21, 22): fol[3], (22, 22): fol[4], (23, 22): fol[4], (24, 22): fol[3], (25, 22): fol[2],
        (22, 23): fol[3], (23, 23): fol[2], (24, 23): fol[3], (25, 23): fol[3], (26, 23): fol[2], (27, 23): fol[1],
        (23, 24): fol[2], (24, 24): fol[2], (25, 24): fol[1], (26, 24): fol[2], (27, 24): fol[2], (28, 24): fol[1],
        (25, 25): fol[1], (26, 25): fol[1], (27, 25): fol[2], (28, 25): fol[1],
    }
    draw_outlined_pixels(img, leaf_interior, fol[0])

    # 7. Heavy five-pointed golden pears hanging from each tip
    draw_five_pointed_pear(img, 5, 7, yel)
    draw_five_pointed_pear(img, 26, 8, yel)

    return img


def make_giant_wax_seal():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    r = PAL["red"]
    y = PAL["yellow"]
    k = PAL["ink"]

    # Base crimson disk fill via polygon, then sculpted pixel-precisely for scallops & depth
    draw.polygon([(3, 1), (11, 1), (14, 4), (14, 11), (12, 13), (9, 14), (5, 14), (2, 13), (0, 11), (0, 4)], fill=r[2])

    R0, R1, R2, R3, R4, R5 = r[0], r[1], r[2], r[3], r[4], r[5]
    Y0, Y1, Y2, Y3, Y4, Y5 = y[0], y[1], y[2], y[3], y[4], y[5]
    K0 = k[0]
    _ = None

    # 16x16 pixel map: 3/4 top plane (back scallops, recessed well, raised 5-pointed gold star)
    # above a palm-thick front face with 3 bulging front scallops & ground contact shadow
    grid = [
        # 0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15
        [ _,  _,  _, R0, R0,  _, R0, R0, R0,  _, R0, R0,  _,  _,  _,  _],  # y=0: back scallop outlines
        [ _,  _, R0, R4, R5, R3, R4, R5, R4, R3, R4, R3, R0,  _,  _,  _],  # y=1: scalloped back rim
        [ _, R0, R4, R5, R2, R1, R1, Y0, R1, R1, R2, R3, R2, R0,  _,  _],  # y=2: recessed well + star top outline
        [R0, R4, R5, R2, Y0, Y0, Y0, Y5, Y0, Y0, Y0, R1, R3, R2, R0,  _],  # y=3: star top point
        [R0, R5, R4, Y0, Y5, Y4, Y4, Y4, Y3, Y3, Y2, Y0, R3, R3, R0,  _],  # y=4: star horizontal points
        [ _, R0, R3, R2, Y0, Y0, Y4, Y4, Y3, Y0, Y0, R1, R2, R0,  _,  _],  # y=5: side scallop waist + star waist
        [R0, R4, R5, R2, Y0, Y4, Y3, Y1, Y3, Y2, Y0, R1, R3, R2, R0,  _],  # y=6: lower side scallops + star legs
        [R0, R4, R3, R2, Y0, Y3, Y0, Y0, Y0, Y2, Y0, R1, R2, R1, R0,  _],  # y=7: star lower-left & lower-right points
        [R0, R3, R2, R1, R1, Y0, R1, R2, R1, Y0, R1, R1, R2, R1, R0,  _],  # y=8: front of recessed stamp well
        [R0, R4, R5, R4, R2, R4, R5, R5, R4, R3, R2, R3, R4, R2, R0,  _],  # y=9: bulging front scalloped rim crest
        [R0, R3, R4, R3, R1, R3, R4, R4, R3, R3, R1, R2, R3, R2, R0,  _],  # y=10: upper palm-thick front face
        [R0, R2, R3, R2, R1, R3, R3, R3, R2, R2, R1, R2, R2, R1, R0,  _],  # y=11: mid palm-thick front face & lobe creases
        [ _, R0, R2, R1, R0, R2, R3, R2, R2, R1, R0, R1, R1, R0, K0,  _],  # y=12: side lobes round off, center bulges
        [ _,  _, R0, R0, R0, R1, R2, R2, R1, R1, R0, R0, R0, K0,  _,  _],  # y=13: center front scallop bulges forward
        [ _,  _,  _, K0, K0, R0, R0, R0, R0, R0, K0, K0,  _,  _,  _,  _],  # y=14: center bulge outline + contact shadow
        [ _,  _,  _,  _,  _,  _, K0, K0, K0,  _,  _,  _,  _,  _,  _,  _],  # y=15: front ground contact shadow
    ]

    for py in range(16):
        for px in range(16):
            val = grid[py][px]
            img.putpixel((px, py), (0, 0, 0, 0) if val is None else val)

    return img


def make_fortune_cookie_ottoman():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    o = PAL["orange"]
    c = PAL["cream"]
    k = PAL["ink"]

    O0, O1, O2, O3, O4, O5 = o[0], o[1], o[2], o[3], o[4], o[5]
    C0, C2, C3, C4, C5, C6 = c[0], c[2], c[3], c[4], c[5], c[6]
    K0, K1 = k[0], k[1]

    # 1. Base crescent cushion silhouette via polygons (left lobe, center pinch, right lobe)
    draw.polygon([(6, 1), (11, 1), (14, 3), (15, 4), (15, 10), (12, 12), (10, 13), (5, 13), (2, 11), (1, 9), (1, 4), (4, 2)], fill=O3)
    draw.polygon([(20, 1), (25, 1), (27, 2), (30, 4), (30, 9), (29, 11), (26, 13), (21, 13), (19, 12), (16, 10), (16, 4), (17, 3)], fill=O3)

    # Clear & sculpt exact pixel rows for crisp crescent curves, central pinch, split front seam & blank ivory ribbon
    img.paste((0, 0, 0, 0), [0, 0, 32, 16])

    # Row y=1: top dome outlines of left and right crescent lobes
    hspan(img, 6, 11, 1, O0)
    hspan(img, 20, 25, 1, O0)

    # Row y=2: top-left lit cushion crowns
    hspan(img, 4, 5, 2, O0)
    hspan(img, 6, 9, 2, O5)
    hspan(img, 10, 11, 2, O4)
    hspan(img, 12, 13, 2, O0)

    hspan(img, 18, 19, 2, O0)
    hspan(img, 20, 21, 2, O5)
    hspan(img, 22, 24, 2, O4)
    set_px(img, 25, 2, O3)
    hspan(img, 26, 27, 2, O0)

    # Row y=3: lobes sloping inward toward central fortune-cookie pinch
    hspan(img, 2, 3, 3, O0)
    hspan(img, 4, 5, 3, O4)
    hspan(img, 6, 9, 3, O5)
    hspan(img, 10, 11, 3, O4)
    hspan(img, 12, 13, 3, O3)
    set_px(img, 14, 3, O0)

    set_px(img, 17, 3, O0)
    hspan(img, 18, 19, 3, O3)
    hspan(img, 20, 23, 3, O4)
    hspan(img, 24, 26, 3, O3)
    set_px(img, 27, 3, O2)
    hspan(img, 28, 29, 3, O0)

    # Row y=4: top plane + central pinched saddle outline at x=15..16
    set_px(img, 1, 4, O0)
    hspan(img, 2, 9, 4, O4)
    hspan(img, 10, 12, 4, O3)
    hspan(img, 13, 14, 4, O2)
    hspan(img, 15, 16, 4, O0)
    set_px(img, 17, 4, O2)
    set_px(img, 18, 4, O3)
    hspan(img, 19, 23, 4, O4)
    hspan(img, 24, 26, 4, O3)
    hspan(img, 27, 29, 4, O2)
    set_px(img, 30, 4, O0)

    # Row y=5: plush top plane + pinched center pleat
    set_px(img, 1, 5, O0)
    hspan(img, 2, 8, 5, O4)
    hspan(img, 9, 12, 5, O3)
    set_px(img, 13, 5, O2)
    hspan(img, 14, 15, 5, O1)
    hspan(img, 16, 17, 5, O2)
    hspan(img, 18, 27, 5, O3)
    hspan(img, 28, 29, 5, O2)
    set_px(img, 30, 5, O0)

    # Row y=6: lower top plane curving into central pinch
    set_px(img, 1, 6, O0)
    hspan(img, 2, 6, 6, O4)
    hspan(img, 7, 11, 6, O3)
    hspan(img, 12, 13, 6, O2)
    hspan(img, 14, 16, 6, O1)
    set_px(img, 17, 6, O2)
    hspan(img, 18, 24, 6, O3)
    hspan(img, 25, 28, 6, O2)
    set_px(img, 29, 6, O1)
    set_px(img, 30, 6, O0)

    # Row y=7: front shoulder of top plane + deep central pinch dimple
    set_px(img, 1, 7, O0)
    hspan(img, 2, 10, 7, O3)
    hspan(img, 11, 13, 7, O2)
    set_px(img, 14, 7, O1)
    hspan(img, 15, 16, 7, O0)
    set_px(img, 17, 7, O1)
    hspan(img, 18, 22, 7, O3)
    hspan(img, 23, 27, 7, O2)
    hspan(img, 28, 29, 7, O1)
    set_px(img, 30, 7, O0)

    # Row y=8: overhanging upper folded lip + split front seam rising into center & overhanging ribbon
    set_px(img, 1, 8, O0)
    set_px(img, 2, 8, O2)
    set_px(img, 3, 8, O1)
    hspan(img, 4, 9, 8, O3)
    hspan(img, 10, 11, 8, O2)
    hspan(img, 12, 13, 8, O0)
    hspan(img, 14, 16, 8, O1)
    hspan(img, 17, 24, 8, O0)
    hspan(img, 25, 27, 8, O2)
    hspan(img, 28, 29, 8, O1)
    set_px(img, 30, 8, O0)

    # Row y=9: deep split front seam across both lobes + wide ivory ribbon emerging from seam
    set_px(img, 1, 9, O0)
    hspan(img, 2, 3, 9, O2)
    hspan(img, 4, 11, 9, O0)
    hspan(img, 12, 13, 9, O2)
    hspan(img, 14, 16, 9, O1)
    set_px(img, 17, 9, O2)
    hspan(img, 25, 28, 9, O0)
    set_px(img, 29, 9, O1)
    set_px(img, 30, 9, O0)

    # Row y=10: plump lower cushion lip + center crescent bottom arch at x=15..16
    set_px(img, 1, 10, O0)
    set_px(img, 2, 10, O2)
    hspan(img, 3, 4, 10, O3)
    hspan(img, 5, 9, 10, O4)
    hspan(img, 10, 12, 10, O3)
    set_px(img, 13, 10, O2)
    set_px(img, 14, 10, O1)
    hspan(img, 15, 16, 10, O0)
    set_px(img, 17, 10, O1)
    hspan(img, 25, 27, 10, O2)
    hspan(img, 28, 29, 10, O1)
    set_px(img, 30, 10, O0)

    # Row y=11: lower cushion front face + crescent bottom arch stepping outward
    set_px(img, 2, 11, O0)
    hspan(img, 3, 8, 11, O3)
    hspan(img, 9, 11, 11, O2)
    set_px(img, 12, 11, O1)
    hspan(img, 13, 14, 11, O0)
    hspan(img, 15, 16, 11, K0)
    hspan(img, 17, 18, 11, O0)
    hspan(img, 26, 27, 11, O2)
    set_px(img, 28, 11, O1)
    set_px(img, 29, 11, O0)

    # Row y=12: lower horns rounding down + tucked contact shadow in crescent arch
    hspan(img, 3, 4, 12, O0)
    hspan(img, 5, 8, 12, O2)
    hspan(img, 9, 10, 12, O1)
    hspan(img, 11, 12, 12, O0)
    hspan(img, 13, 14, 12, K0)
    hspan(img, 15, 16, 12, K1)
    hspan(img, 17, 18, 12, K0)
    set_px(img, 26, 12, O1)
    hspan(img, 27, 28, 12, O0)

    # Row y=13: forward tips of crescent horns + ground contact shadow
    hspan(img, 3, 4, 13, K1)
    hspan(img, 5, 10, 13, O0)
    hspan(img, 11, 12, 13, K0)
    set_px(img, 26, 13, O0)
    hspan(img, 27, 28, 13, K0)

    # Row y=14..15: ground contact shadows under horns and protruding ribbon
    hspan(img, 5, 10, 14, K0)
    set_px(img, 11, 14, K1)
    set_px(img, 26, 14, K0)
    set_px(img, 27, 14, K1)
    hspan(img, 20, 25, 15, K0)
    set_px(img, 26, 15, K1)

    # 2. Wide blank ivory ribbon protruding from the split front seam (x=18..25, y=9..14)
    draw.rectangle([18, 9, 24, 10], fill=C0)
    draw.rectangle([19, 11, 25, 14], fill=C0)

    # Seam exit shadow (y=9)
    set_px(img, 19, 9, C2)
    hspan(img, 20, 22, 9, C3)
    set_px(img, 23, 9, C2)

    # Arching out into top-left light (y=10..13), completely blank ivory face
    set_px(img, 19, 10, C5)
    hspan(img, 20, 21, 10, C6)
    set_px(img, 22, 10, C5)
    set_px(img, 23, 10, C4)

    hspan(img, 20, 21, 11, C6)
    hspan(img, 22, 23, 11, C5)
    set_px(img, 24, 11, C4)

    hspan(img, 20, 21, 12, C6)
    hspan(img, 22, 23, 12, C5)
    set_px(img, 24, 12, C4)

    hspan(img, 20, 22, 13, C5)
    set_px(img, 23, 13, C4)
    set_px(img, 24, 13, C3)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for py in range(h):
        for px in range(w):
            r, g, b, a = img.getpixel((px, py))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({px}, {py})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({px}, {py})")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wishbone-sapling", (32, 32), make_wishbone_sapling()),
        ("fa-giant-wax-seal", (16, 16), make_giant_wax_seal()),
        ("fa-fortune-cookie-ottoman", (32, 16), make_fortune_cookie_ottoman()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()