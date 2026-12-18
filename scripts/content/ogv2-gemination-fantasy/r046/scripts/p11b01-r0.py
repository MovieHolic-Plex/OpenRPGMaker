import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {rgb for cols in PALETTE.values() for rgb in cols}


def C(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_double_strap_bellows():
    """32x32 px 3/4 top-down open hand bellows:
    two pear-shaped oak paddles with handles on right, three dark-creased oxblood
    accordion leather folds between them, two transverse leather straps across the
    broad oak top board, and a blunt brass nozzle pointing left.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Top pear-shaped oak board (yt, yb of top plane; front thickness is yb+1, bottom outline yb+2)
    top_bounds = {
        8: (11, 13),
        9: (10, 13),
        10: (9, 13),
        11: (8, 14),
        12: (7, 14),
        13: (6, 14),
        14: (5, 14),
        15: (4, 14),
        16: (4, 14),
        17: (4, 14),
        18: (4, 14),
        19: (4, 14),
        20: (5, 13),
        21: (5, 13),
        22: (6, 12),
        23: (6, 10),
    }

    # Lower pear-shaped oak paddle rim resting flat beneath the leather
    low_bounds = {
        8: (18, 19),
        9: (19, 20),
        10: (20, 21),
        11: (22, 23),
        12: (23, 24),
        13: (24, 25),
        14: (25, 26),
        15: (26, 27),
        16: (26, 27),
        17: (26, 27),
        18: (26, 27),
        19: (26, 27),
        20: (25, 27),
        21: (25, 26),
        22: (24, 26),
        23: (22, 25),
    }

    # 1. Soft opaque contact shadow under resting lower paddle & lower handle
    for x in range(10, 24):
        _, lyb = low_bounds[x]
        put(img, x, lyb + 1, C("asphalt", 0))
        if 14 <= x <= 21:
            put(img, x + 1, lyb + 2, C("asphalt", 1))
    put(img, 9, 21, C("asphalt", 1))
    for x in range(24, 30):
        put(img, x, 27, C("asphalt", 0))
    put(img, 30, 26, C("asphalt", 1))
    put(img, 29, 28, C("asphalt", 1))

    # 2. Lower oak paddle & lower right handle (resting on ground)
    for x, (lyt, lyb) in low_bounds.items():
        for y in range(lyt, lyb):
            shade = 5 if x <= 16 else (4 if x <= 20 else 3)
            put(img, x, y, C("wood", shade))
        put(img, x, lyb, C("wood", 0))
    # Detail on x=23 waist of lower paddle
    put(img, 23, 22, C("wood", 0))
    put(img, 23, 23, C("cedar", 4))
    put(img, 23, 24, C("wood", 3))
    put(img, 23, 25, C("wood", 0))

    # Lower oak handle extending right (x=24..30, y=21..26), separated from upper handle
    for x in range(24, 30):
        put(img, x, 21, C("wood", 0))
        put(img, x, 22, C("cedar", 4 if x < 28 else 3))
        put(img, x, 23, C("cedar", 3 if x < 28 else 2))
        put(img, x, 24, C("wood", 3))
        put(img, x, 25, C("wood", 2))
        put(img, x, 26, C("wood", 0))
    # Carved grip groove on lower handle
    put(img, 27, 22, C("wood", 4))
    put(img, 27, 23, C("wood", 3))
    # Rounded right cap of lower handle
    for y in range(22, 26):
        put(img, 30, y, C("wood", 0))

    # 3. Oxblood pleated leather front/side between the two boards (three dark folds)
    for x in range(8, 23):
        _, tyb = top_bounds[x]
        lyt, _ = low_bounds[x]
        yl0 = tyb + 3
        yl1 = lyt - 1
        h = yl1 - yl0 + 1
        for y in range(yl0, yl1 + 1):
            row = y - yl0
            if h >= 7:
                # Map row into 3 distinct accordion folds with dark creases
                c1 = max(2, round((h - 1) * 0.30))
                c2 = max(4, round((h - 1) * 0.65))
                if y == yl1 or row == c1 or row == c2:
                    col = C("maple", 0)
                elif row in (1, c1 + 1, c2 + 1):
                    # Outward convex ridge of each of the 3 pleats
                    if x <= 16 and row != c2 + 1:
                        col = C("maple", 4)
                    elif x <= 19:
                        col = C("maple", 3)
                    else:
                        col = C("maple", 2)
                elif row == 0:
                    col = C("maple", 3 if x <= 17 else 2)
                else:
                    col = C("maple", 2 if x <= 16 else 1)
            else:
                # Converging folds tapering toward the brass nozzle collar on the left
                if y == yl1:
                    col = C("maple", 0)
                elif h >= 4 and row in (1, h - 2) and row % 2 == 1:
                    col = C("maple", 1 if x == 9 else 0)
                else:
                    col = C("maple", 3 if (x >= 10 and row == 0) else 2)
            put(img, x, y, col)

    # Zigzag accordion profile on the open right side of the leather bag (x=22..23)
    # Three protruding fold teeth at y=15..16, y=18..19, y=21, with indented notches at y=17, y=20
    put(img, 22, 15, C("maple", 2))
    put(img, 23, 15, C("maple", 0))
    put(img, 22, 16, C("maple", 1))
    put(img, 23, 16, C("maple", 0))
    put(img, 22, 17, C("maple", 0))  # Notch 1 (x=23 transparent)
    put(img, 22, 18, C("maple", 2))
    put(img, 23, 18, C("maple", 0))
    put(img, 22, 19, C("maple", 1))
    put(img, 23, 19, C("maple", 0))
    put(img, 22, 20, C("maple", 0))  # Notch 2 (x=23 transparent)
    put(img, 22, 21, C("maple", 2))
    put(img, 23, 21, C("maple", 0))
    put(img, 22, 22, C("maple", 1))
    put(img, 22, 23, C("maple", 0))

    # 4. Top pear-shaped oak board & upper right handle
    for x, (yt, yb) in top_bounds.items():
        put(img, x, yt, C("wood", 0))
        for y in range(yt + 1, yb + 1):
            if y == yt + 1 and x <= 20:
                col = C("cedar", 6 if x <= 16 else 5)
            elif y <= (yt + yb) // 2:
                col = C("cedar", 5 if x <= 18 else 4)
            else:
                col = C("cedar", 4 if x <= 16 else 3)
            put(img, x, y, col)
        # Subtle oak wood grain lines along board length
        if 10 <= x <= 21 and yt + 3 <= yb - 1:
            if (x + 1) % 5 != 0:
                put(img, x, yt + 3, C("cedar", 4 if x <= 15 else 3))
        if 13 <= x <= 20 and yt + 6 <= yb:
            put(img, x, yt + 6, C("wood", 5))
        # Front vertical thickness bevel & dark oak bottom outline
        put(img, x, yb + 1, C("wood", 4 if x <= 16 else 3))
        put(img, x, yb + 2, C("wood", 0))

    # Upper oak handle extending right (x=24..30, y=6..11)
    for x in range(24, 30):
        put(img, x, 6, C("wood", 0))
        put(img, x, 7, C("cedar", 5 if x < 28 else 4))
        put(img, x, 8, C("cedar", 4))
        put(img, x, 9, C("cedar", 3))
        put(img, x, 10, C("wood", 3))
        put(img, x, 11, C("wood", 0))
    put(img, 27, 7, C("cedar", 4))
    put(img, 27, 8, C("wood", 5))
    for y in range(7, 11):
        put(img, 30, y, C("wood", 0))

    # 5. Two transverse dark leather straps across the top oak board
    # Strap 1 around x=11..12, Strap 2 around x=17..18, wrapping over the front bevel
    for base_x in (11, 17):
        for y in range(3, 18):
            sx = base_x if y <= 9 else base_x + 1
            for dx in (0, 1):
                px_x = sx + dx
                if px_x in top_bounds:
                    yt, yb = top_bounds[px_x]
                    if y == yt or y == yb + 2:
                        put(img, px_x, y, C("maple", 0))
                    elif yt < y <= yb:
                        if dx == 0:
                            put(img, px_x, y, C("maple", 3 if y <= yt + 3 else 2))
                        else:
                            put(img, px_x, y, C("maple", 1))
                    elif y == yb + 1:
                        put(img, px_x, y, C("maple", 1 if dx == 0 else 0))
            # Cast 1px subtle shadow to the right of each strap on the oak top
            sh_x = sx + 2
            if sh_x in top_bounds:
                s_yt, s_yb = top_bounds[sh_x]
                if s_yt + 1 < y <= s_yb:
                    put(img, sh_x, y, C("wood", 5))

        # Small brass tacks anchoring each strap near top and bottom of board
        yt_top, _ = top_bounds[base_x]
        _, yb_bot = top_bounds[base_x + 1]
        put(img, base_x, yt_top + 2, C("yellow", 4))
        put(img, base_x + 1, yb_bot - 1, C("yellow", 4))

    # 6. Blunt cylindrical/tapered brass nozzle pointing left (x=1..7)
    # Stepped brass mounting collar (x=6..7, y=11..18)
    for x in (6, 7):
        put(img, x, 11, C("yellow", 0))
        put(img, x, 12, C("yellow", 5 if x == 7 else 4))
        put(img, x, 13, C("yellow", 3))
        put(img, x, 14, C("yellow", 2 if x == 6 else 3))
        put(img, x, 15, C("yellow", 1 if x == 6 else 2))
        put(img, x, 16, C("yellow", 1))
        put(img, x, 17, C("yellow", 0 if x == 6 else 1))
        put(img, x, 18, C("yellow", 0))

    # Tapered brass barrel (x=4..5, y=12..17)
    for x in (4, 5):
        put(img, x, 12, C("yellow", 0))
        put(img, x, 13, C("yellow", 5 if x == 4 else 4))
        put(img, x, 14, C("yellow", 3))
        put(img, x, 15, C("yellow", 2))
        put(img, x, 16, C("yellow", 1))
        put(img, x, 17, C("yellow", 0))

    # Blunt front nozzle tip (x=1..3, y=13..16)
    for x in (1, 2, 3):
        put(img, x, 13, C("yellow", 0))
        if x == 1:
            put(img, x, 14, C("yellow", 1))
            put(img, x, 15, C("yellow", 0))
        else:
            put(img, x, 14, C("yellow", 5 if x == 3 else 4))
            put(img, x, 15, C("yellow", 2))
        put(img, x, 16, C("yellow", 0))

    # Brass collar seam outline against wood/leather at x=8
    draw.point([(7, 11), (7, 18)], fill=C("yellow", 0))

    return img


def draw_claw_foot(img, cx, pad_y, is_right_side=False):
    """Draws a 7x3 foreshortened square iron mounting pad centered at (cx, pad_y)
    with a short 3-talon iron clawed foot sticking straight up from it.
    """
    k0 = C("kuro", 0)
    k1 = C("kuro", 1)
    k2 = C("kuro", 2)
    s2 = C("steel", 2)
    s3 = C("steel", 3)
    s4 = C("steel", 4)
    s5 = C("steel", 5)
    s6 = C("steel", 6)

    hi_l = s5 if is_right_side else s6
    hi_m = s4 if is_right_side else s5
    hi_r = s3

    # Subtle 1px shadow cast to front-right of square mounting pad on the tub surface
    for dx in range(-2, 4):
        put(img, cx + dx, pad_y + 2, C("steel", 2 if dx >= 1 else 3))

    # Square mounting pad (7px wide: dx=-3..+3, 3px deep: dy=-1..+1)
    row_m1 = [k0, s5, s5, s4, s4, s3, k0]
    row_0 = [k0, k1, s4, s3, s2, k1, k0]
    row_p1 = [k0, k0, k0, k0, k0, k0, k0]
    for i, dx in enumerate(range(-3, 4)):
        put(img, cx + dx, pad_y - 1, row_m1[i])
        put(img, cx + dx, pad_y, row_0[i])
        put(img, cx + dx, pad_y + 1, row_p1[i])

    # Short tapered iron ankle stem (5px wide: dx=-2..+2, dy=-3..-2)
    stem_2 = [k0, s4, s3, k2, k0]
    stem_3 = [k0, s5 if not is_right_side else s4, s3, k2, k0]
    for i, dx in enumerate(range(-2, 3)):
        put(img, cx + dx, pad_y - 2, stem_2[i])
        put(img, cx + dx, pad_y - 3, stem_3[i])

    # Flared 3-claw crown gripping upturned ball (7px wide: dx=-3..+3, dy=-5..-4)
    palm_4 = [k0, s5 if not is_right_side else s4, s5, s4, s3, k2, k0]
    claws_5 = [k0, hi_l, k0, hi_m, k0, hi_r, k0]
    for i, dx in enumerate(range(-3, 4)):
        put(img, cx + dx, pad_y - 4, palm_4[i])
        put(img, cx + dx, pad_y - 5, claws_5[i])

    # Three distinct pointed dark-iron claw tips at dy=-6 (leaving notches between prongs)
    for dx in (-2, 0, 2):
        put(img, cx + dx, pad_y - 6, k0)


def draw_iron_bathtub_blank():
    """48x32 px 3/4 top-down unfinished long stadium-oval cast-iron bathtub
    turned upside down on the ground: wide flat rolled rim flush on the ground,
    sloped cast-iron basin wall curving into a broad gray upturned underside,
    and four short clawed iron feet sticking up from four square mounting pads.
    """
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Precompute stadium geometry per column x
    # Rolled flat rim on the ground spans x = 2..45 (straight front run x = 10..37)
    rim_top = {}
    rim_bot = {}
    for x in range(2, 46):
        dx = max(0, 10 - x, x - 37)
        if dx <= 1:
            rt, rb = 25, 27
        elif dx == 2:
            rt, rb = 24, 27
        elif dx == 3:
            rt, rb = 24, 26
        elif dx == 4:
            rt, rb = 23, 26
        elif dx == 5:
            rt, rb = 22, 25
        elif dx == 6:
            rt, rb = 21, 25
        elif dx == 7:
            rt, rb = 20, 24
        else:  # dx == 8 (x=2, 45)
            rt, rb = 20, 23
        rim_top[x] = rt
        rim_bot[x] = rb

    # Broad upturned underside (top plane) spans x = 5..42 (straight middle x = 13..34)
    top_back = {}
    top_shoulder = {}
    for x in range(5, 43):
        dx = max(0, 13 - x, x - 34)
        if dx <= 2:
            tb, ts = 7, 15
        elif dx == 3:
            tb, ts = 8, 15
        elif dx == 4:
            tb, ts = 8, 14
        elif dx == 5:
            tb, ts = 9, 14
        elif dx == 6:
            tb, ts = 9, 13
        elif dx == 7:
            tb, ts = 10, 13
        else:  # dx == 8 (x=5, 42)
            tb, ts = 11, 13
        top_back[x] = tb
        top_shoulder[x] = ts

    # 1. Soft opaque contact shadow on the ground beneath the flat rim
    for x in range(3, 46):
        yb = rim_bot[x]
        if 5 <= x <= 43:
            put(img, x, yb + 1, C("asphalt", 0))
            if 12 <= x <= 42:
                put(img, x, yb + 2, C("asphalt", 1))
        else:
            put(img, x, yb + 1, C("asphalt", 1))
    put(img, 46, 23, C("asphalt", 1))
    put(img, 46, 24, C("asphalt", 1))

    # 2. Build tub body + flat rim mask so outer silhouette gets an exact 1px steel[0] outline
    mask = [[False] * W for _ in range(H)]
    for x in range(2, 46):
        for y in range(rim_top[x], rim_bot[x] + 1):
            mask[y][x] = True

    # Sloped basin walls flare slightly from top plane (x=5..42) to rim base (x=4..43)
    for x in range(4, 44):
        if 5 <= x <= 42:
            y0 = top_back[x]
        else:
            y0 = 14  # Sloped outer wall shoulder at x=4 and x=43
        y1 = rim_top[x]
        for y in range(y0, y1 + 1):
            mask[y][x] = True

    # Fill interior shading of unfinished gray cast iron (top-left light)
    rng = random.Random(2026)
    for y in range(H):
        for x in range(W):
            if not mask[y][x]:
                continue

            # Region 1: Protruding flat rolled rim at the ground
            is_end_rim = (x <= 3 or x >= 44)
            if is_end_rim or y >= rim_top[x]:
                if y == rim_top[x]:
                    # Bright horizontal top shelf of the flat rolled rim
                    if x <= 23:
                        col = C("steel", 5)
                    elif x <= 37:
                        col = C("steel", 4)
                    else:
                        col = C("steel", 3)
                else:
                    # Vertical thickness of the flat rim
                    if x <= 18:
                        col = C("steel", 4)
                    elif x <= 32:
                        col = C("steel", 3)
                    elif x <= 40:
                        col = C("steel", 2)
                    else:
                        col = C("steel", 1)
                put(img, x, y, col)
                continue

            # Region 2: Crease immediately above the protruding flat rim
            if y == rim_top[x] - 1:
                put(img, x, y, C("steel", 2 if x <= 11 else 1))
                continue

            # Region 3: Top plane (broad gray underside) vs rounded shoulder vs front wall
            ts = top_shoulder.get(x, 14)
            if 5 <= x <= 42 and y < ts:
                # Broad upturned gray underside
                if x <= 22 and y <= 11:
                    shade = 5
                elif x <= 35:
                    shade = 4
                else:
                    shade = 3
                # Sparse raw sand-cast iron grain flecks (no grid/scute lines)
                if 19 <= x <= 28 and 9 <= y <= 13 and rng.random() < 0.16:
                    shade = max(3, shade - 1)
                put(img, x, y, C("steel", shade))
            elif y in (ts, ts + 1):
                # Continuous metallic specular highlight along rounded bottom shoulder
                if y == ts:
                    shade = 6 if x <= 24 else (5 if x <= 37 else 4)
                else:
                    shade = 5 if x <= 21 else (4 if x <= 36 else 3)
                put(img, x, y, C("steel", shade))
            else:
                # Curved/sloped front & side cast-iron basin wall
                wall_t = (y - (ts + 2)) / max(1, (rim_top[x] - 2) - (ts + 2))
                if x >= 41:
                    shade = 1
                elif x >= 36:
                    shade = 2 if wall_t < 0.55 else 1
                elif x <= 15:
                    shade = 4 if wall_t < 0.45 else 3
                else:
                    shade = 3 if wall_t < 0.45 else 2
                # Subtle 1px ground bounce light right above the rim crease
                if y == rim_top[x] - 2 and 10 <= x <= 35:
                    shade = min(4, shade + 1)
                put(img, x, y, C("steel", shade))

    # Subtle longitudinal foundry casting rib along center of upturned underside
    for x in range(21, 27):
        put(img, x, 11, C("steel", 5))
        put(img, x, 12, C("steel", 3))

    # Apply strict 1px steel[0] material outline to outer boundary of tub + flat rim
    for y in range(H):
        for x in range(W):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < W and 0 <= ny < H) or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, C("steel", 0))

    # 3. Four square mounting pads + four short clawed iron feet sticking up
    # Back pair drawn first, front pair second; horizontally staggered so all 4 read clearly
    draw_claw_foot(img, cx=17, pad_y=9, is_right_side=False)
    draw_claw_foot(img, cx=30, pad_y=9, is_right_side=True)
    draw_claw_foot(img, cx=9, pad_y=14, is_right_side=False)
    draw_claw_foot(img, cx=38, pad_y=14, is_right_side=True)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-double-strap-bellows", (32, 32), draw_double_strap_bellows()),
        ("fa-iron-bathtub-blank", (48, 32), draw_iron_bathtub_blank()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()