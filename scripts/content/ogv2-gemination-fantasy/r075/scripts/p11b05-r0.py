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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(px, w, h, x, y, col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_bread_roll(px, w, h, cx, variant):
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    cream = PAL["cream"]

    # Round brown malted bread loaf nestled in compartment (width 7: cx-3..cx+3, y=9..17)
    spans = {
        9: (-1, 1),
        10: (-2, 2),
        11: (-3, 3),
        12: (-3, 3),
        13: (-3, 3),
        14: (-3, 3),
        15: (-3, 3),
        16: (-3, 3),
        17: (-2, 2),
    }

    for y, (dx0, dx1) in spans.items():
        for dx in range(dx0, dx1 + 1):
            x = cx + dx
            is_top_edge = (y == 9) or (y == 10 and abs(dx) == 2) or (y == 11 and abs(dx) == 3)
            is_side_edge = abs(dx) == 3 and y >= 11

            if is_top_edge:
                col = wood[0]
            elif is_side_edge:
                col = wood[1] if dx < 0 else wood[0]
            elif y >= 16:
                col = wood[1] if dx >= 0 else wood[2]
            else:
                # Top-left lit baked malted brown dome
                dist_tl = math.hypot(dx + 1.1, (y - 11.2) * 0.95)
                if dist_tl < 1.35:
                    col = fwood[3]
                elif dist_tl < 2.25:
                    col = wood[5]
                elif dist_tl < 3.15:
                    col = wood[4]
                elif dist_tl < 3.95:
                    col = wood[3]
                else:
                    col = wood[2]
            put(px, w, h, x, y, col)

    # Diagonal baker's score slash & light flour dusting (distinct from eyes/dots)
    if variant == 0:
        put(px, w, h, cx - 1, 11, fwood[4])
        put(px, w, h, cx, 12, cream[3])
        put(px, w, h, cx + 1, 13, fwood[3])
        put(px, w, h, cx - 1, 10, cream[5])
        put(px, w, h, cx - 2, 12, cream[4])
    elif variant == 1:
        put(px, w, h, cx, 11, cream[4])
        put(px, w, h, cx - 1, 12, fwood[4])
        put(px, w, h, cx + 1, 10, cream[3])
        put(px, w, h, cx - 2, 11, cream[5])
    else:
        put(px, w, h, cx - 1, 11, cream[4])
        put(px, w, h, cx, 12, fwood[4])
        put(px, w, h, cx - 1, 13, fwood[3])
        put(px, w, h, cx, 10, cream[5])
        put(px, w, h, cx + 1, 12, cream[3])


def make_malted_bread_hamper():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    straw = PAL["straw"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under rectangular hamper
    hline(px, w, h, 3, 27, 29, asphalt[0])
    put(px, w, h, 2, 29, asphalt[1])
    put(px, w, h, 28, 29, asphalt[1])
    hline(px, w, h, 5, 25, 30, asphalt[1])

    # 2. Rectangular hamper top open plane (3/4 perspective: y=11..18, x=1..29)
    # Slight perspective taper at back corners (y=11..12: x=2..28, y=13..18: x=1..29)
    for y in range(11, 19):
        x0 = 2 if y <= 12 else 1
        x1 = 28 if y <= 12 else 29
        hline(px, w, h, x0, x1, y, wood[0])

    # Back braided rim (y=11..12)
    hline(px, w, h, 2, 28, 11, straw[0])
    for x in range(3, 28):
        shade = straw[4] if (x % 3 != 0 and x < 18) else (straw[3] if x < 22 else straw[2])
        put(px, w, h, x, 12, shade)

    # Left & right side rims of open top plane
    for y in range(12, 19):
        xL = 2 if y == 12 else 1
        xR = 28 if y == 12 else 29
        put(px, w, h, xL, y, straw[0])
        put(px, w, h, xL + 1, y, straw[5] if (y % 2 == 0) else straw[4])
        put(px, w, h, xR - 1, y, straw[3] if (y % 2 == 0) else straw[2])
        put(px, w, h, xR, y, straw[0])

    # Two interior woven compartment dividers (x=10..11 and x=19..20) creating 3 compartments in a row
    for dx in (10, 19):
        put(px, w, h, dx, 11, straw[0])
        put(px, w, h, dx + 1, 11, straw[0])
        for y in range(12, 18):
            lit = straw[4] if (y % 2 == 0) else straw[3]
            shd = straw[2] if (y % 2 == 0) else straw[1]
            if dx == 19:
                lit = straw[3] if (y % 2 == 0) else straw[2]
            put(px, w, h, dx, y, lit)
            put(px, w, h, dx + 1, y, shd)

    # Deep dark interior recess shadows around each compartment
    for c_start in (3, 12, 21):
        for y in range(13, 18):
            hline(px, w, h, c_start, c_start + 6, y, wood[0])

    # 3. Three round brown malted bread rolls in the three open compartments
    draw_bread_roll(px, w, h, 6, 0)
    draw_bread_roll(px, w, h, 15, 1)
    draw_bread_roll(px, w, h, 24, 2)

    # Reinforce top edge of dividers between loaves so compartments read unmistakably
    for dx in (10, 19):
        for y in range(12, 18):
            lit = straw[4] if (y % 2 == 0) else straw[3]
            shd = straw[1] if (y % 2 == 1) else straw[2]
            put(px, w, h, dx, y, lit)
            put(px, w, h, dx + 1, y, shd)

    # 4. Front braided top rim (y=17..19) overlapping bottoms of loaves
    hline(px, w, h, 2, 28, 17, straw[0])
    put(px, w, h, 1, 18, straw[0])
    put(px, w, h, 29, 18, straw[0])
    for x in range(2, 29):
        twist = (x // 2) % 2 == 0
        if x < 12:
            c_top = straw[5] if twist else straw[4]
            c_bot = straw[3] if twist else straw[2]
        elif x < 21:
            c_top = straw[4] if twist else straw[3]
            c_bot = straw[2] if twist else straw[1]
        else:
            c_top = straw[3] if twist else straw[2]
            c_bot = straw[1] if twist else straw[0]
        put(px, w, h, x, 18, c_top)
        put(px, w, h, x, 19, c_bot)
    put(px, w, h, 1, 19, straw[0])
    put(px, w, h, 29, 19, straw[0])

    # 5. Front rectangular woven wicker wall (y=20..28)
    for y in range(20, 28):
        x0 = 2 if y >= 27 else 1
        x1 = 28 if y >= 27 else 29
        put(px, w, h, x0, y, straw[0])
        put(px, w, h, x1, y, straw[0])

        if y == 27:
            # Braided bottom base rim
            for x in range(x0 + 1, x1):
                twist = (x // 2) % 2 == 1
                if x < 15:
                    col = straw[3] if twist else straw[2]
                else:
                    col = straw[2] if twist else straw[1]
                put(px, w, h, x, y, col)
        else:
            # Classic horizontal & vertical willow basket weave with subtle divider rib alignment
            row_idx = y - 20
            offset = (row_idx % 2) * 2
            for x in range(x0 + 1, x1):
                is_stake = ((x + offset) % 3 == 0)
                is_rib = x in (10, 11, 19, 20) and (row_idx % 2 == 1)

                if x < 11:
                    base_hi, base_mid, base_lo = straw[5], straw[4], straw[2]
                elif x < 20:
                    base_hi, base_mid, base_lo = straw[4], straw[3], straw[1]
                else:
                    base_hi, base_mid, base_lo = straw[3], straw[2], straw[1]

                if y == 26:
                    # Slight lower occlusion shading
                    col = straw[1] if is_stake else base_lo
                elif is_rib:
                    col = base_mid if (x in (10, 19)) else base_lo
                elif is_stake:
                    col = base_lo
                else:
                    col = base_hi if ((x + offset) % 3 == 1) else base_mid
                put(px, w, h, x, y, col)

    # Bottom outline of wicker hamper
    hline(px, w, h, 2, 28, 28, straw[0])

    # 6. Arched wicker carrying handle spanning across the middle plane (attaching at left & right midpoints y=14)
    core_pixels = set()
    for x in range(1, 30):
        d = abs(x - 15)
        if d <= 5:
            ys = (3, 4)
        elif d <= 8:
            ys = (4, 5)
        elif d <= 10:
            ys = (5, 6)
        elif d == 11:
            ys = (6, 7)
        elif d == 12:
            ys = (7, 8, 9)
        elif d == 13:
            ys = (9, 10, 11)
        else:
            ys = (11, 12, 13, 14)
        for y in ys:
            core_pixels.add((x, y))

    # Outline handle core with straw[0] (4-neighborhood for crisp 1px pixel-art outline)
    for cx_p, cy_p in core_pixels:
        for nx, ny in ((cx_p - 1, cy_p), (cx_p + 1, cy_p), (cx_p, cy_p - 1), (cx_p, cy_p + 1)):
            if (nx, ny) not in core_pixels and ny <= 15:
                put(px, w, h, nx, ny, straw[0])

    # Paint braided handle core with top-left light gradient
    for cx_p, cy_p in sorted(core_pixels):
        is_upper = (cx_p, cy_p - 1) not in core_pixels
        twist = ((cx_p + cy_p) % 2 == 0)
        if cx_p < 13:
            col = (straw[5] if twist else straw[4]) if is_upper else straw[3]
        elif cx_p < 21:
            col = (straw[5] if twist else straw[4]) if is_upper else straw[2]
        else:
            col = (straw[4] if twist else straw[3]) if is_upper else straw[2]
        put(px, w, h, cx_p, cy_p, col)

    # Woven binding wraps securing handle ends to the middle of left & right basket sides (y=13..15)
    for bx, side in ((1, "L"), (29, "R")):
        ox = 0 if side == "L" else 30
        put(px, w, h, ox, 13, straw[0])
        put(px, w, h, ox, 14, straw[0])
        put(px, w, h, ox, 15, straw[0])
        put(px, w, h, bx, 13, straw[4] if side == "L" else straw[3])
        put(px, w, h, bx, 14, straw[2] if side == "L" else straw[1])
        put(px, w, h, bx, 15, straw[0])

    validate_sprite(img, (32, 32))
    return img


def make_tavern_cork_footstool():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under upright cork footstool and 3 legs
    hline(px, w, h, 8, 23, 13, asphalt[1])
    hline(px, w, h, 6, 25, 14, asphalt[0])
    put(px, w, h, 4, 14, asphalt[1])
    put(px, w, h, 5, 14, asphalt[1])
    put(px, w, h, 26, 14, asphalt[1])
    put(px, w, h, 27, 14, asphalt[1])
    hline(px, w, h, 9, 22, 15, asphalt[1])

    # 2. Left & right splayed short wooden legs (drawn just behind/under tapered cork base)
    # Left leg (y=10..14, splaying slightly left)
    left_leg = [
        (10, 6, 9, [dwood[0], dwood[4], dwood[2], dwood[0]]),
        (11, 5, 9, [dwood[0], dwood[5], dwood[4], dwood[2], dwood[0]]),
        (12, 5, 8, [dwood[0], dwood[5], dwood[3], dwood[0]]),
        (13, 5, 8, [dwood[0], dwood[4], dwood[2], dwood[0]]),
        (14, 5, 7, [dwood[0], dwood[0], dwood[0]]),
    ]
    for y, x0, x1, cols in left_leg:
        for i, x in enumerate(range(x0, x1 + 1)):
            put(px, w, h, x, y, cols[i])

    # Right leg (y=10..14, splaying slightly right, darker due to top-left light)
    right_leg = [
        (10, 22, 25, [dwood[0], dwood[3], dwood[1], dwood[0]]),
        (11, 22, 26, [dwood[0], dwood[4], dwood[2], dwood[1], dwood[0]]),
        (12, 23, 26, [dwood[0], dwood[3], dwood[1], dwood[0]]),
        (13, 23, 26, [dwood[0], dwood[3], dwood[1], dwood[0]]),
        (14, 24, 26, [dwood[0], dwood[0], dwood[0]]),
    ]
    for y, x0, x1, cols in right_leg:
        for i, x in enumerate(range(x0, x1 + 1)):
            put(px, w, h, x, y, cols[i])

    # 3. Upright giant tapered bottle-cork body
    # Horizontal spans by row y (wider at top y=2..5, tapering inward toward y=9..12 like a real bottle cork)
    cork_spans = {
        0: (10, 21),
        1: (7, 24),
        2: (5, 26),
        3: (5, 26),
        4: (5, 26),
        5: (5, 26),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (7, 24),
        10: (7, 24),
        11: (8, 23),
        12: (11, 20),
    }

    # Fill cork silhouette outline first with cedar[0]
    for y, (x0, x1) in cork_spans.items():
        hline(px, w, h, x0, x1, y, cedar[0])

    # Paint cylindrical tapered front face of cork (y=4..11 interior)
    for y in range(4, 12):
        x0, x1 = cork_spans[y]
        ix0 = x0 + 1
        ix1 = x1 - 1
        if y == 11:
            ix0, ix1 = 11, 20
        for x in range(ix0, ix1 + 1):
            # Cylindrical shading across x with top-left light source
            t = (x - 5) / 20.0
            if t < 0.14:
                col = cedar[4]
            elif t < 0.36:
                col = cedar[5]
            elif t < 0.58:
                col = cedar[4]
            elif t < 0.76:
                col = cedar[3]
            elif t < 0.90:
                col = cedar[2]
            else:
                col = cedar[1]

            # Subtle downward darkening at the bottom turn of the cork
            is_bottom_inner = (y == 11) or (y == 10 and (x <= 10 or x >= 21))
            if is_bottom_inner:
                idx = cedar.index(col)
                col = cedar[max(1, idx - 1)]
            put(px, w, h, x, y, col)

    # Paint flat circular top plane of upright cork (3/4 ellipse: y=1..5)
    top_ellipse = {
        1: (10, 21),
        2: (7, 24),
        3: (6, 25),
        4: (7, 24),
        5: (10, 21),
    }
    for y, (tx0, tx1) in top_ellipse.items():
        for x in range(tx0, tx1 + 1):
            # Top flat face receives bright top-left light
            if x < 17 and y <= 3:
                col = cedar[5]
            elif x < 21:
                col = cedar[5] if y <= 2 else cedar[4]
            else:
                col = cedar[4]
            put(px, w, h, x, y, col)

    # Chamfered front rim highlight separating top flat cork face from vertical side
    for x in range(7, 10):
        put(px, w, h, x, 4, cedar[6])
    for x in range(10, 17):
        put(px, w, h, x, 5, cedar[6])
    for x in range(17, 22):
        put(px, w, h, x, 5, cedar[5])
    for x in range(22, 25):
        put(px, w, h, x, 4, cedar[4])

    # Subtle top-left rim light on upper-left edge
    for x in range(10, 16):
        put(px, w, h, x, 1, cedar[6])

    # 4. Characteristic porous tan cork texture (lenticel pits & speckles across top and sides)
    top_pores = [
        (11, 2, cedar[3]), (12, 2, cedar[3]),
        (16, 2, cedar[2]),
        (9, 3, cedar[3]),
        (14, 3, cedar[2]), (15, 3, cedar[3]),
        (20, 3, cedar[2]), (21, 3, cedar[2]),
        (12, 4, cedar[3]),
        (18, 4, cedar[2]),
    ]
    for x, y, col in top_pores:
        put(px, w, h, x, y, col)

    side_pores = [
        (8, 6, cedar[2]),
        (11, 7, cedar[2]), (12, 7, cedar[3]), (12, 8, cedar[6]),
        (15, 6, cedar[2]), (16, 6, cedar[2]),
        (9, 9, cedar[2]), (10, 9, cedar[3]),
        (14, 9, cedar[2]), (15, 9, cedar[2]),
        (12, 10, cedar[2]),
        (18, 7, cedar[1]), (19, 7, cedar[2]),
        (21, 6, cedar[1]),
        (20, 9, cedar[1]), (21, 9, cedar[1]),
        (17, 10, cedar[1]),
        (22, 8, cedar[1]),
    ]
    for x, y, col in side_pores:
        put(px, w, h, x, y, col)

    # 5. Center-front short wooden leg (y=11..15, x=14..17, foreground tripod leg)
    center_leg = [
        (11, 14, 17, [dwood[0], dwood[0], dwood[0], dwood[0]]),
        (12, 14, 17, [dwood[0], dwood[5], dwood[3], dwood[0]]),
        (13, 14, 17, [dwood[0], dwood[5], dwood[3], dwood[0]]),
        (14, 14, 17, [dwood[0], dwood[4], dwood[2], dwood[0]]),
        (15, 14, 17, [dwood[0], dwood[0], dwood[0], dwood[0]]),
    ]
    for y, x0, x1, cols in center_leg:
        for i, x in enumerate(range(x0, x1 + 1)):
            put(px, w, h, x, y, cols[i])

    validate_sprite(img, (32, 16))
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-malted-bread-hamper": (make_malted_bread_hamper(), (32, 32)),
        "fa-tavern-cork-footstool": (make_tavern_cork_footstool(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()