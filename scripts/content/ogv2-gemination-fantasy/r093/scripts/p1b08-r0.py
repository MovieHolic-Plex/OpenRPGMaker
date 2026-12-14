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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def put(px, x, y, color, w=32, h=32):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, x0, x1, y, color, w=32, h=32):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(px, x, y, color, w, h)


def draw_contact_shadow(px, cx, cy, rx, ry):
    outer = RAMP["pavement"][0]
    inner = RAMP["asphalt"][0]
    for y in range(32):
        for x in range(32):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.52:
                put(px, x, y, inner)
            elif d <= 1.0:
                put(px, x, y, outer)


def apply_mask_outline(mask, outline_color, px, color_fn):
    for (x, y) in mask:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_edge = True
                break
        if is_edge:
            put(px, x, y, outline_color)
        else:
            put(px, x, y, color_fn(x, y))


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}; expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) not in locked palette")


def make_boxwood_boom():
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), CLEAR)
    px = img.load()
    draw = ImageDraw.Draw(img)

    fol = RAMP["foliage"]
    wd = RAMP["wood"]

    # 1. Soft opaque contact shadow under bare trunk and shrub overhang
    draw_contact_shadow(px, cx=15.5, cy=28.2, rx=7.6, ry=2.1)

    # 2. Short bare wooden trunk with flared roots (y: 22..28, x: 11..20)
    trunk_spans = {
        22: (13, 18),
        23: (13, 18),
        24: (13, 18),
        25: (13, 18),
        26: (13, 18),
        27: (12, 19),
    }
    trunk_mask = set()
    for y, (x0, x1) in trunk_spans.items():
        for x in range(x0, x1 + 1):
            trunk_mask.add((x, y))
    for rx in (11, 12, 13, 15, 16, 18, 19, 20):
        trunk_mask.add((rx, 28))
    for rx in (12, 15, 19):
        trunk_mask.add((rx, 29))

    def trunk_color(x, y):
        if y <= 23:
            return wd[2] if x <= 15 else wd[1]
        if x <= 13:
            return wd[5]
        if x == 14:
            return wd[5] if y <= 25 else wd[4]
        if x == 15:
            return wd[3] if y == 25 else wd[4]
        if x == 16:
            return wd[3] if y <= 26 else wd[2]
        return wd[2] if y <= 25 else wd[1]

    apply_mask_outline(trunk_mask, wd[0], px, trunk_color)
    # Crisp root highlights so thin root toes read clearly
    put(px, 12, 28, wd[4])
    put(px, 13, 27, wd[4])
    put(px, 15, 28, wd[3])
    put(px, 18, 27, wd[2])
    put(px, 19, 28, wd[1])

    # 3. Unified clipped boxwood watering-can silhouette (body + handle + spout)
    shrub_mask = set()

    # Main cylindrical watering-can body (x: 9..22, y: 5..23)
    # Top 3/4 ellipse centered at (15.5, 8.5), rx=6.6, ry=3.6
    # Bottom 3/4 ellipse centered at (15.5, 20.3), rx=6.6, ry=3.0
    for y in range(5, 24):
        for x in range(9, 23):
            in_top = ((x - 15.5) / 6.7) ** 2 + ((y - 8.5) / 3.6) ** 2 <= 1.0
            in_mid = (9 <= x <= 22) and (9 <= y <= 20)
            in_bot = ((x - 15.5) / 6.7) ** 2 + ((y - 20.2) / 3.1) ** 2 <= 1.0
            if in_top or in_mid or in_bot:
                shrub_mask.add((x, y))

    # Subtle horticultural leaf-tuft bumps on can silhouette
    shrub_mask.add((13, 5))
    shrub_mask.add((18, 5))

    # Leafy handle loop on left (x: 1..9, y: 8..20)
    handle_rows = {
        8: (4, 9),
        9: (2, 9),
        10: (1, 9),
        11: (1, 9),
        12: (1, 9),
        13: (1, 9),
        14: (1, 9),
        15: (1, 9),
        16: (1, 9),
        17: (1, 9),
        18: (1, 9),
        19: (2, 9),
        20: (4, 9),
    }
    for y, (x0, x1) in handle_rows.items():
        for x in range(x0, x1 + 1):
            shrub_mask.add((x, y))

    # Clear daylight loop cut straight through the leafy handle (24 transparent px)
    daylight_hole = set()
    for x in (6, 7):
        daylight_hole.add((x, 11))
        daylight_hole.add((x, 17))
    for y in range(12, 17):
        for x in range(5, 9):
            daylight_hole.add((x, y))
    shrub_mask -= daylight_hole

    # Thick rising spout + flared 3/4 watering-can rose head on right (x: 21..30, y: 5..20)
    spout_rows = {
        5: (26, 28),
        6: (25, 29),
        7: (24, 30),
        8: (24, 30),
        9: (24, 30),
        10: (25, 30),
        11: (24, 29),
        12: (24, 28),
        13: (23, 28),
        14: (23, 28),
        15: (22, 27),
        16: (21, 27),
        17: (21, 26),
        18: (21, 26),
        19: (21, 25),
        20: (21, 24),
    }
    for y, (x0, x1) in spout_rows.items():
        for x in range(x0, x1 + 1):
            shrub_mask.add((x, y))

    def shrub_color(x, y):
        # Handle region (x <= 8)
        if x <= 8:
            if y <= 9:
                return fol[6] if x <= 5 else fol[5]
            if y == 10:
                return fol[5] if x <= 4 else fol[4]
            if y <= 16:
                return fol[5] if x == 2 else (fol[4] if y <= 14 else fol[3])
            if y == 17:
                return fol[4] if x == 2 else fol[3]
            if y == 18:
                return fol[3] if x <= 4 else fol[2]
            return fol[2] if x <= 5 else fol[1]

        # Spout & flared rose head (x >= 23, or joining zone)
        if x >= 23 or (x == 22 and y >= 15):
            # Flared rose head (y <= 11, x >= 24)
            if y <= 11 and x >= 24:
                # Top-left bright collar of rose nozzle
                if y == 6 or (x == 25 and y <= 9):
                    return fol[6] if y <= 7 else fol[5]
                # 3/4 oval rose sprinkler face
                if (x, y) in ((27, 7), (28, 8), (27, 9)):
                    return fol[1]  # sprinkler perforations
                if x >= 28 and y >= 9:
                    return fol[2]
                return fol[4] if (x + y) % 2 == 0 else fol[3]
            # Thick rising spout neck
            # Distance across neck from upper-left lit edge to lower-right shaded edge
            diag = (x - 22) + (y - 14) * 0.55
            if diag <= 2.2:
                return fol[5] if y <= 16 else fol[4]
            if diag <= 3.6:
                return fol[4] if y <= 17 else fol[3]
            return fol[2] if y <= 18 else fol[1]

        # Top 3/4 elliptical deck of the watering-can body (x: 10..21, y: 6..12)
        top_d = ((x - 15.5) / 6.2) ** 2 + ((y - 8.7) / 3.2) ** 2
        if top_d <= 1.05 and y <= 12:
            # Recessed circular watering-can filling hole in center-back of top deck
            hole_d = ((x - 15.8) / 2.8) ** 2 + ((y - 8.3) / 1.45) ** 2
            if hole_d <= 1.0:
                if y <= 8:
                    return fol[1]
                return fol[2] if x >= 16 else fol[3]
            # Bright front-top clipped rim lip defining the 3/4 top plane
            if y >= 10:
                if x <= 15:
                    return fol[6]
                if x <= 19:
                    return fol[5]
                return fol[4]
            return fol[5] if x <= 16 else fol[4]

        # Cylindrical front face of clipped boxwood watering can (y: 12..22)
        if x <= 11:
            base = 4 if y <= 19 else 3
        elif x <= 14:
            base = 5 if y <= 18 else 4
        elif x <= 17:
            base = 4 if y <= 19 else 3
        elif x <= 19:
            base = 3 if y <= 19 else 2
        else:
            base = 2 if y <= 18 else 1

        if y >= 21:
            base = max(1, base - 1)

        # Leafy boxwood micro-clusters
        if (x * 7 + y * 13 + rng.randint(0, 1)) % 7 == 0 and 13 <= y <= 19:
            if base == 5 and x <= 14 and y <= 17:
                return fol[6]
            if base >= 2:
                return fol[min(5, base + 1)] if (x + y) % 2 == 0 else fol[max(1, base - 1)]
        return fol[base]

    apply_mask_outline(shrub_mask, fol[0], px, shrub_color)

    # Interior seam creases so handle and spout attach with crisp 3D volume
    for sy in (9, 10):
        put(px, 9, sy, fol[2])
    for sy in (18, 19):
        put(px, 9, sy, fol[1])
    for sy in range(15, 20):
        put(px, 21, sy, fol[2] if sy <= 16 else fol[1])
    # Highlight flecks on clipped top rim & upper spout
    put(px, 12, 11, fol[6])
    put(px, 13, 11, fol[6])
    put(px, 14, 11, fol[6])
    put(px, 25, 13, fol[5])
    put(px, 26, 12, fol[5])
    put(px, 3, 9, fol[6])
    put(px, 4, 9, fol[6])

    # Guarantee clear transparent daylight loop through the handle
    draw.point(list(daylight_hole), fill=CLEAR)

    return img


def make_rhubarb_stool_planter():
    img = Image.new("RGBA", (32, 32), CLEAR)
    px = img.load()

    wd = RAMP["wood"]
    cd = RAMP["cedar"]
    br = RAMP["brick"]
    sl = RAMP["soil"]
    rd = RAMP["red"]
    pk = RAMP["pink"]
    fol = RAMP["foliage"]

    # 1. Ground contact shadow pad under the square stool legs
    draw_contact_shadow(px, cx=15.5, cy=28.4, rx=11.0, ry=2.0)

    # 2. Recessed back stool legs + terracotta pot bottom peeking through cutout seat
    for y in range(22, 27):
        # Back-left leg (x: 9..11)
        put(px, 9, y, wd[0])
        put(px, 10, y, wd[2] if y <= 25 else wd[0])
        put(px, 11, y, wd[0])
        # Back-right leg (x: 20..22)
        put(px, 20, y, wd[0])
        put(px, 21, y, wd[1] if y <= 25 else wd[0])
        put(px, 22, y, wd[0])

    # Rounded clay pot bottom suspended beneath the cutout seat (x: 13..19, y: 22..24)
    hline(px, 13, 19, 22, br[1])
    put(px, 13, 23, br[0])
    put(px, 14, 23, br[2])
    put(px, 15, 23, br[2])
    put(px, 16, 23, br[1])
    put(px, 17, 23, br[1])
    put(px, 18, 23, br[1])
    put(px, 19, 23, br[0])
    hline(px, 14, 18, 24, br[0])

    # 3. Square oak stool: 3/4 foreshortened top plane (y: 11..19), front apron (y: 20..22), front legs (y: 22..29)
    for y in range(11, 20):
        # Gentle 3/4 perspective widening from back (x: 6..25) to front (x: 4..27)
        inset = (19 - y) // 4
        x0, x1 = 4 + inset, 27 - inset
        for x in range(x0, x1 + 1):
            if y == 11 or x == x0 or x == x1:
                put(px, x, y, wd[0])
            elif y == 19:
                # Crisp lit front bevel of oak seat
                put(px, x, y, cd[6] if x <= 11 else (cd[5] if x <= 20 else cd[4]))
            elif y in (14, 17):
                # Horizontal oak plank join lines
                put(px, x, y, cd[3] if x <= 13 else cd[2])
            else:
                if x <= 10:
                    c = cd[5] if y <= 15 else cd[4]
                elif x <= 19:
                    c = cd[4]
                else:
                    c = cd[3]
                # Subtle wood grain flecks
                if (x + y * 3) % 9 == 0:
                    c = cd[6] if x <= 9 and y <= 13 else cd[3]
                put(px, x, y, c)

    # Seat slab front face & apron (y: 20..22, x: 4..27)
    put(px, 4, 20, wd[0])
    put(px, 27, 20, wd[0])
    for x in range(5, 27):
        put(px, x, 20, cd[3] if x <= 14 else (cd[2] if x <= 22 else wd[4]))
    put(px, 4, 21, wd[0])
    put(px, 27, 21, wd[0])
    for x in range(5, 27):
        put(px, x, 21, wd[4] if x <= 14 else (wd[3] if x <= 22 else wd[2]))
    hline(px, 5, 26, 22, wd[0])

    # Sturdy square oak front legs: front-left (x: 5..8, y: 21..29) & front-right (x: 23..26, y: 21..29)
    for y in range(22, 30):
        if y == 29:
            hline(px, 5, 8, y, wd[0])
            hline(px, 23, 26, y, wd[0])
        else:
            put(px, 5, y, wd[0])
            put(px, 6, y, cd[4] if y <= 26 else cd[3])
            put(px, 7, y, cd[3] if y <= 25 else wd[4])
            put(px, 8, y, wd[0])

            put(px, 23, y, wd[0])
            put(px, 24, y, cd[3] if y <= 25 else cd[2])
            put(px, 25, y, wd[3] if y <= 25 else wd[2])
            put(px, 26, y, wd[0])

    # 4. Circular seat cutout & terracotta clay pot with rolled rim + dark soil (x: 8..23, y: 9..17)
    # Dark oak cutout seat seam ring around pot waist
    for y in range(12, 18):
        for x in range(8, 24):
            d_cut = ((x - 15.5) / 7.6) ** 2 + ((y - 14.3) / 2.9) ** 2
            if d_cut <= 1.0:
                put(px, x, y, wd[0] if d_cut >= 0.72 else br[2])

    # Pot outer collar sitting inside cutout (y: 11..16)
    pot_collar = set()
    for y in range(11, 17):
        for x in range(9, 23):
            if ((x - 15.5) / 6.8) ** 2 + ((y - 13.6) / 2.6) ** 2 <= 1.0:
                pot_collar.add((x, y))

    def collar_col(x, y):
        if x <= 12:
            return br[4]
        if x <= 16:
            return br[3]
        if x <= 19:
            return br[2]
        return br[1]

    apply_mask_outline(pot_collar, br[0], px, collar_col)

    # Thick rolled terracotta pot rim (x: 8..23, y: 9..15)
    pot_rim = set()
    for y in range(9, 16):
        for x in range(8, 24):
            if ((x - 15.5) / 7.4) ** 2 + ((y - 12.1) / 3.2) ** 2 <= 1.0:
                pot_rim.add((x, y))

    def rim_col(x, y):
        # Inner potting soil cavity
        in_soil = ((x - 15.5) / 5.4) ** 2 + ((y - 12.1) / 1.9) ** 2
        if in_soil <= 1.0:
            if y <= 11:
                return br[1] if y == 10 else sl[0]
            if (x * 5 + y * 7) % 5 == 0:
                return sl[3] if x <= 15 else sl[2]
            return sl[2] if x <= 14 else sl[1]
        # Rolled clay rim shading
        if x <= 13 and y <= 12:
            return br[6] if (x <= 11 and y <= 11) else br[5]
        if x <= 16:
            return br[5] if y <= 11 else br[4]
        if x <= 19:
            return br[4] if y <= 11 else br[3]
        return br[3] if y <= 11 else br[2]

    apply_mask_outline(pot_rim, br[0], px, rim_col)

    # 5. One vivid red rhubarb stalk rising above the back-right corner (x: 16..26, y: 1..12)
    stalk_mask = set()
    stalk_rows = {
        3: (18, 22),
        4: (18, 22),
        5: (18, 22),
        6: (17, 21),
        7: (17, 21),
        8: (17, 21),
        9: (17, 21),
        10: (16, 20),
        11: (16, 20),
        12: (16, 20),
    }
    for y, (x0, x1) in stalk_rows.items():
        for x in range(x0, x1 + 1):
            stalk_mask.add((x, y))

    def stalk_col(x, y):
        x0 = stalk_rows[y][0]
        rel = x - x0
        if rel <= 1:
            return pk[3] if y <= 8 else rd[4]
        if rel == 2:
            return rd[3]
        return rd[2] if y <= 9 else rd[1]

    apply_mask_outline(stalk_mask, rd[0], px, stalk_col)
    # Open bottom of stalk into soil so it grows cleanly out of the pot
    put(px, 17, 12, rd[4])
    put(px, 18, 12, rd[3])
    put(px, 19, 12, rd[2])
    put(px, 16, 13, sl[0])
    put(px, 17, 13, sl[1])

    # Small furled green rhubarb crown/leaf crest tipping the tall red stalk (x: 18..26, y: 1..5)
    crown_rows = {
        1: (20, 24),
        2: (19, 25),
        3: (19, 26),
        4: (21, 25),
    }
    crown_mask = set()
    for y, (x0, x1) in crown_rows.items():
        for x in range(x0, x1 + 1):
            crown_mask.add((x, y))

    def crown_col(x, y):
        if y <= 2 and x <= 22:
            return fol[6]
        if x <= 22:
            return fol[5]
        return fol[4] if y <= 2 else fol[3]

    apply_mask_outline(crown_mask, fol[0], px, crown_col)
    put(px, 20, 3, rd[4])  # Red rib feeding up into crown leaf base

    # 6. Drop shadow on oak seat & front apron cast by the broad spilling front leaf
    for y in range(16, 23):
        put(px, 19, y, wd[1] if y >= 20 else cd[2])
        if 17 <= y <= 21:
            put(px, 20, y, wd[2] if y >= 20 else cd[2])

    # 7. Short front red stem + broad ruffled green rhubarb leaf spilling over the front (x: 7..19, y: 12..25)
    # Short red petiole stem emerging from front-center soil
    put(px, 13, 12, rd[0])
    put(px, 14, 12, rd[4])
    put(px, 15, 12, rd[2])
    put(px, 16, 12, rd[0])
    put(px, 13, 13, rd[0])
    put(px, 14, 13, pk[3])
    put(px, 15, 13, rd[3])
    put(px, 16, 13, rd[0])

    leaf_rows = {
        14: (10, 17),
        15: (9, 18),
        16: (8, 19),
        17: (7, 19),
        18: (7, 19),
        19: (8, 19),
        20: (8, 18),
        21: (9, 18),
        22: (9, 17),
        23: (10, 16),
        24: (11, 15),
        25: (12, 14),
    }
    leaf_mask = set()
    for y, (x0, x1) in leaf_rows.items():
        for x in range(x0, x1 + 1):
            leaf_mask.add((x, y))

    def front_leaf_col(x, y):
        # Rhubarb main midrib (reddish-pink at petiole base transitioning to bright pale green)
        if x == 14 and 14 <= y <= 16:
            return pk[3] if y == 14 else fol[6]
        if x == 13 and 17 <= y <= 23:
            return fol[6] if y <= 20 else fol[5]
        # Branching lateral leaf veins
        if (x, y) in ((11, 16), (10, 17), (16, 17), (17, 18), (11, 19), (10, 20), (15, 20), (16, 21)):
            return fol[6] if y <= 18 else fol[5]
        # Top-lit arch over the pot rim (y: 14..18) vs downward-draping front blade (y: 19..24)
        if y <= 16:
            return fol[6] if x <= 12 else (fol[5] if x <= 16 else fol[4])
        if y <= 19:
            return fol[5] if x <= 12 else (fol[4] if x <= 16 else fol[3])
        if y <= 22:
            return fol[4] if x <= 12 else (fol[3] if x <= 15 else fol[2])
        return fol[3] if x <= 13 else fol[2]

    apply_mask_outline(leaf_mask, fol[0], px, front_leaf_col)
    put(px, 13, 24, fol[4])

    return img


def make_bicolor_corn_basket():
    img = Image.new("RGBA", (32, 32), CLEAR)
    px = img.load()

    st = RAMP["straw"]
    cr = RAMP["cream"]
    yl = RAMP["yellow"]
    og = RAMP["orange"]
    fol = RAMP["foliage"]
    ms = RAMP["moss"]

    # 1. Broad opaque contact shadow under harvest basket
    draw_contact_shadow(px, cx=15.5, cy=28.6, rx=11.2, ry=1.9)

    # 2. Basket back braided rim + shaded husk-lined interior cavity + woven side handles
    back_cavity = set()
    for y in range(10, 19):
        for x in range(3, 29):
            if ((x - 15.5) / 12.6) ** 2 + ((y - 14.5) / 4.3) ** 2 <= 1.0:
                back_cavity.add((x, y))

    # Woven side loop handles (x: 1..3 and x: 28..30, y: 14..18)
    for y in range(14, 19):
        for x in (1, 2, 3, 28, 29, 30):
            if y in (14, 18) and x in (1, 30):
                continue
            back_cavity.add((x, y))

    def back_basket_col(x, y):
        # Left & right side loop handles
        if x <= 3:
            return cr[5] if y <= 16 else cr[3]
        if x >= 28:
            return cr[3] if y <= 16 else st[2]
        # Back braided rim (y <= 12)
        if y <= 12:
            twist = (x + y) % 3
            if twist == 0:
                return cr[5] if x <= 15 else cr[4]
            if twist == 1:
                return cr[3] if x <= 15 else st[3]
            return st[2]
        # Shaded basket interior & husk bedding
        if (x + y) % 3 == 0:
            return ms[2] if y <= 15 else ms[1]
        return st[1] if y >= 15 else st[2]

    apply_mask_outline(back_cavity, st[0], px, back_basket_col)
    # Darken center of side handle loops to suggest loop hollows
    put(px, 2, 16, st[1])
    put(px, 29, 16, st[0])

    # 3. Two upright golden bicolor ears of corn + peeled green husk cradles inside basket
    def draw_upright_ear(cx_left, y_top, y_bot, seed_offset):
        # Peeled green husk leaves cupping the lower left and right flanks
        husk_mask = set()
        for y in range(y_top + 7, y_bot + 1):
            spread = 1 if y <= y_top + 9 else 0
            for x in range(cx_left - 1 - spread, cx_left + 2):
                husk_mask.add((x, y))
            for x in range(cx_left + 4, cx_left + 7 + spread):
                husk_mask.add((x, y))

        def husk_col(x, y):
            is_left_leaf = x < cx_left + 3
            if is_left_leaf:
                return fol[5] if y <= y_top + 9 else (fol[4] if x <= cx_left else fol[3])
            return fol[4] if y <= y_top + 9 else (fol[3] if x <= cx_left + 5 else fol[2])

        apply_mask_outline(husk_mask, fol[0], px, husk_col)

        # Upright cob mask (6 px wide body tapering cleanly at rounded apex)
        cob_mask = set()
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if dy == 0:
                x0, x1 = cx_left + 2, cx_left + 3
            elif dy <= 2:
                x0, x1 = cx_left + 1, cx_left + 4
            else:
                x0, x1 = cx_left, cx_left + 5
            for x in range(x0, x1 + 1):
                cob_mask.add((x, y))

        bicolor_spots = {
            (cx_left + 1, y_top + 3),
            (cx_left + 2, y_top + 5),
            (cx_left + 1, y_top + 7),
            (cx_left + 3, y_top + 4),
            (cx_left + 2, y_top + 9),
            (cx_left + 1, y_top + 11),
            (cx_left + 3, y_top + 8),
        }

        def cob_col(x, y):
            col_idx = x - (cx_left + 1)  # 0..3 across 4 kernel columns
            row_sep = (y + (col_idx % 2) + seed_offset) % 3 == 0
            if (x, y) in bicolor_spots:
                return cr[6] if col_idx <= 1 else cr[5]
            if col_idx <= 0:
                return yl[4] if row_sep else yl[5]
            if col_idx == 1:
                return og[3] if row_sep else yl[4]
            if col_idx == 2:
                return yl[2] if row_sep else yl[3]
            return yl[1] if row_sep else yl[2]

        apply_mask_outline(cob_mask, yl[0], px, cob_col)
        # Re-overlap front tips of husk leaves slightly around cob base (y >= y_top + 9)
        for y in range(y_top + 10, y_bot):
            put(px, cx_left, y, fol[0])
            put(px, cx_left - 1, y, fol[4] if y <= y_top + 11 else fol[3])
            put(px, cx_left + 5, y, fol[0])
            put(px, cx_left + 6, y, fol[3] if y <= y_top + 11 else fol[2])

    # Left upright ear (x: 7..12, y: 1..16) & Right upright ear (x: 17..22, y: 2..16)
    draw_upright_ear(cx_left=7, y_top=1, y_bot=16, seed_offset=0)
    draw_upright_ear(cx_left=17, y_top=2, y_bot=16, seed_offset=1)

    # 4. Broad pale corn-husk basket front woven body (y: 18..28) & braided front rim (y: 15..20)
    basket_front = set()
    front_spans = {
        16: (3, 5),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }
    for y, (x0, x1) in front_spans.items():
        if y == 16:
            for x in range(3, 7):
                basket_front.add((x, y))
            for x in range(25, 29):
                basket_front.add((x, y))
        else:
            for x in range(x0, x1 + 1):
                basket_front.add((x, y))

    def front_basket_col(x, y):
        # Curved braided front rim (top 3 rows of the front basket wall)
        rim_top = 16 if (x <= 6 or x >= 25) else 17
        if y <= rim_top + 2:
            twist = (x + y) % 3
            if x <= 11:
                return cr[6] if twist == 0 else (cr[4] if twist == 1 else st[3])
            if x <= 20:
                return cr[5] if twist == 0 else (cr[3] if twist == 1 else st[2])
            return cr[4] if twist == 0 else (st[3] if twist == 1 else st[1])

        # Under-rim 1px crease shadow
        if y == rim_top + 3:
            return cr[2] if x <= 12 else st[1]

        # Pale corn-husk checkerboard/plait weave across broad front wall
        brick_phase = ((x + (y % 2) * 2) % 4)
        is_crevice = brick_phase == 0
        if x <= 11 and y <= 25:
            if is_crevice:
                return cr[3]
            return cr[6] if brick_phase == 1 else cr[5]
        if x <= 19 and y <= 26:
            if is_crevice:
                return st[2] if y >= 25 else cr[2]
            return cr[5] if brick_phase == 1 else cr[4]
        # Shaded right & lower curve of woven husk basket
        if is_crevice:
            return st[1]
        return cr[3] if brick_phase == 1 else st[3]

    apply_mask_outline(basket_front, st[0], px, front_basket_col)

    # 5. Cast shadow of crosswise third ear onto the braided front rim & upper basket weave
    for x in range(8, 25):
        put(px, x, 21, st[1] if x <= 18 else st[0])

    # 6. Third golden bicolor ear lying crosswise over the braided front rim (x: 6..26, y: 14..20)
    # Exposed horizontal golden cob on left-to-center (x: 6..20, y: 15..20), tapering left to x=6
    cross_cob = set()
    cross_spans = {
        15: (9, 20),
        16: (7, 20),
        17: (6, 20),
        18: (6, 20),
        19: (7, 20),
        20: (9, 20),
    }
    for y, (x0, x1) in cross_spans.items():
        for x in range(x0, x1 + 1):
            cross_cob.add((x, y))

    cross_bicolor = {(9, 16), (12, 17), (15, 16), (17, 17), (11, 18), (14, 18), (18, 16)}

    def cross_cob_col(x, y):
        k_sep = (x + (y % 2)) % 3 == 0
        if (x, y) in cross_bicolor:
            return cr[6] if y <= 17 else cr[4]
        if y == 16:
            return yl[4] if k_sep else yl[5]
        if y == 17:
            return og[3] if k_sep else yl[4]
        if y == 18:
            return yl[2] if k_sep else yl[3]
        return yl[1] if k_sep else yl[2]

    apply_mask_outline(cross_cob, yl[0], px, cross_cob_col)
    put(px, 7, 17, yl[5])
    put(px, 7, 18, yl[3])
    put(px, 8, 16, yl[5])

    # Peeled green husk sheath wrapping the right base of the crosswise ear & flaring over rim (x: 19..26, y: 14..20)
    cross_husk = set()
    husk_cross_spans = {
        14: (23, 25),
        15: (20, 26),
        16: (19, 25),
        17: (19, 24),
        18: (18, 25),
        19: (19, 26),
        20: (20, 25),
    }
    for y, (x0, x1) in husk_cross_spans.items():
        for x in range(x0, x1 + 1):
            cross_husk.add((x, y))

    def cross_husk_col(x, y):
        if y <= 16:
            return fol[6] if (y == 15 and x >= 23) else fol[5]
        if y == 17:
            return fol[4] if x <= 22 else fol[3]
        if y == 18:
            return fol[3]
        return fol[2] if x <= 23 else fol[1]

    apply_mask_outline(cross_husk, fol[0], px, cross_husk_col)
    put(px, 24, 15, fol[5])
    put(px, 24, 19, fol[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-boxwood-boom": make_boxwood_boom(),
        "fa-garden-rhubarb-stool-planter": make_rhubarb_stool_planter(),
        "fa-garden-bicolor-corn-basket": make_bicolor_corn_basket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()