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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, col)


def vline(px, w, h, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, col)


def fill_rect(draw, x0, y0, x1, y1, col):
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_image(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_blacksmiths_tilt_bin():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    steel = PAL["steel"]
    brick = PAL["brick"]
    red = PAL["red"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft-shaped opaque ground contact shadow
    hline(px, w, h, 3, 28, 27, asphalt[0])
    hline(px, w, h, 2, 29, 28, asphalt[0])
    hline(px, w, h, 2, 8, 29, asphalt[0])
    hline(px, w, h, 23, 29, 29, asphalt[0])
    hline(px, w, h, 10, 21, 26, asphalt[0])
    hline(px, w, h, 3, 8, 28, ink[0])
    hline(px, w, h, 23, 28, 28, ink[0])
    hline(px, w, h, 12, 19, 27, ink[0])

    # 2. Low connecting timber stretcher beam behind the bin's bottom V-keel
    hline(px, w, h, 6, 25, 22, wood[0])
    hline(px, w, h, 6, 25, 23, wood[2])
    hline(px, w, h, 6, 25, 24, wood[1])
    hline(px, w, h, 6, 25, 25, wood[0])

    # 3. Squat timber feet (left: x=1..7, right: x=24..30) in 3/4 view
    # Left timber pedestal top plane (y=13..16) + front face (y=17..23) + flared foot (y=24..28)
    hline(px, w, h, 2, 5, 13, wood[0])
    for y, row_cols in [
        (14, [wood[0], wood[5], wood[6], wood[5], wood[4], wood[0]]),
        (15, [wood[0], wood[5], wood[5], wood[4], wood[3], wood[0]]),
        (16, [wood[0], wood[6], wood[5], wood[4], wood[3], wood[0]]),
    ]:
        for i, col in enumerate(row_cols):
            put(px, w, h, 1 + i, y, col)

    for y in range(17, 24):
        put(px, w, h, 1, y, wood[0])
        put(px, w, h, 2, y, wood[5] if y < 19 else wood[4])
        put(px, w, h, 3, y, wood[2] if y in (19, 20, 21) else wood[3])
        put(px, w, h, 4, y, wood[3])
        put(px, w, h, 5, y, wood[2])
        put(px, w, h, 6, y, wood[0])

    # Left flared squat foot block
    for i, col in enumerate([wood[0], wood[5], wood[5], wood[4], wood[3], wood[2], wood[0]]):
        put(px, w, h, 1 + i, 24, col)
    for y in range(25, 28):
        row = [wood[0], wood[4], wood[3], wood[3], wood[2], wood[2], wood[1], wood[0]]
        if y == 26:
            row[2] = wood[2]
            row[5] = wood[1]
        for i, col in enumerate(row):
            put(px, w, h, 1 + i, y, col)
    hline(px, w, h, 2, 7, 28, wood[0])

    # Right timber pedestal (shaded slightly darker from top-left light)
    hline(px, w, h, 26, 29, 13, wood[0])
    for y, row_cols in [
        (14, [wood[0], wood[4], wood[5], wood[4], wood[3], wood[0]]),
        (15, [wood[0], wood[4], wood[4], wood[3], wood[2], wood[0]]),
        (16, [wood[0], wood[4], wood[3], wood[3], wood[2], wood[0]]),
    ]:
        for i, col in enumerate(row_cols):
            put(px, w, h, 25 + i, y, col)

    for y in range(17, 24):
        put(px, w, h, 25, y, wood[0])
        put(px, w, h, 26, y, wood[3])
        put(px, w, h, 27, y, wood[1] if y in (18, 19, 20) else wood[2])
        put(px, w, h, 28, y, wood[2])
        put(px, w, h, 29, y, wood[1])
        put(px, w, h, 30, y, wood[0])

    # Right flared squat foot block
    for i, col in enumerate([wood[0], wood[4], wood[3], wood[3], wood[2], wood[1], wood[0]]):
        put(px, w, h, 24 + i, 24, col)
    for y in range(25, 28):
        row = [wood[0], wood[3], wood[2], wood[2], wood[2], wood[1], wood[1], wood[0]]
        if y == 26:
            row[3] = wood[1]
        for i, col in enumerate(row):
            put(px, w, h, 23 + i, y, col)
    hline(px, w, h, 24, 29, 28, wood[0])

    # Iron trunnion brackets & pivot bolts on timber posts
    fill_rect(draw, 3, 15, 6, 17, steel[0])
    put(px, w, h, 4, 15, steel[5])
    put(px, w, h, 5, 15, steel[3])
    put(px, w, h, 4, 16, steel[3])
    put(px, w, h, 5, 16, steel[1])

    fill_rect(draw, 25, 15, 28, 17, steel[0])
    put(px, w, h, 26, 15, steel[4])
    put(px, w, h, 27, 15, steel[2])
    put(px, w, h, 26, 16, steel[2])
    put(px, w, h, 27, 16, steel[1])

    # 4. V-shaped iron bin tipped forward (y=2..26, x=6..25)
    # Upper/back top rim & slanted side rims (y=2..13)
    hline(px, w, h, 8, 23, 2, steel[0])
    put(px, w, h, 7, 3, steel[0])
    hline(px, w, h, 8, 16, 3, steel[5])
    hline(px, w, h, 17, 22, 3, steel[4])
    put(px, w, h, 23, 3, steel[3])
    put(px, w, h, 24, 3, steel[0])
    put(px, w, h, 10, 3, steel[6])
    put(px, w, h, 11, 3, steel[6])

    put(px, w, h, 7, 4, steel[0])
    put(px, w, h, 8, 4, steel[5])
    hline(px, w, h, 9, 22, 4, steel[1])
    put(px, w, h, 23, 4, steel[3])
    put(px, w, h, 24, 4, steel[0])

    # Rust-red interior cavity (y=5..17) exposed by forward tilt
    random.seed(101)
    for y in range(5, 14):
        xl = 7 if y <= 7 else 6
        xr = 24 if y <= 7 else 25
        put(px, w, h, xl, y, steel[0])
        put(px, w, h, xl + 1, y, steel[5] if y < 11 else steel[6])
        put(px, w, h, xr - 1, y, steel[4] if y < 10 else steel[3])
        put(px, w, h, xr, y, steel[0])

        for x in range(xl + 2, xr - 1):
            if x <= xl + 3:
                # Left inner cheek faces away from top-left light
                col = brick[1] if y >= 9 else brick[2]
            elif x >= xr - 3:
                # Right inner cheek catches direct top-left light
                col = red[4] if y <= 9 else brick[4]
            elif y == 10:
                # Deep V-fold interior crease at bottom of tilted cavity
                col = brick[0] if x % 3 == 0 else brick[1]
            elif y < 10:
                # Back inner plate sloping into V-fold
                if y == 5:
                    col = red[2]
                elif y <= 7 and x >= 12:
                    col = red[4] if (x + y) % 4 == 0 else red[3]
                elif y <= 8:
                    col = brick[4] if (x * 3 + y) % 5 == 0 else red[3]
                else:
                    col = red[2] if (x + y) % 2 == 0 else brick[3]
            else:
                # Front inner plate rising toward front lip and pouring notch
                col = red[3] if 13 <= x <= 18 else brick[3]
            put(px, w, h, x, y, col)

    # Extra oxidized rust flecks inside bin
    for rx, ry, rcol in [
        (11, 6, orange[2]), (15, 6, red[4]), (19, 7, brick[5]),
        (13, 8, orange[2]), (17, 9, brick[4]), (21, 8, orange[3]),
        (10, 11, brick[2]), (15, 12, orange[2]), (18, 12, red[3]),
    ]:
        put(px, w, h, rx, ry, rcol)

    # 5. Front V-tapered exterior face (y=13..26) with broad pouring notch (x=11..20, y=13..18)
    v_bounds = {
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (7, 24),
        17: (7, 24),
        18: (8, 23),
        19: (8, 23),
        20: (9, 22),
        21: (9, 22),
        22: (10, 21),
        23: (10, 21),
        24: (11, 20),
        25: (13, 18),
        26: (14, 17),
    }

    for y in range(13, 27):
        xl, xr = v_bounds[y]
        if y == 26:
            hline(px, w, h, xl, xr, y, steel[0])
            continue
        if y == 25:
            put(px, w, h, xl, y, steel[0])
            put(px, w, h, xl + 1, y, steel[2])
            put(px, w, h, xl + 2, y, steel[2])
            put(px, w, h, xr - 2, y, steel[1])
            put(px, w, h, xr - 1, y, steel[1])
            put(px, w, h, xr, y, steel[0])
            continue

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put(px, w, h, x, y, steel[0])
            elif y >= 24 and (x == xl + 1 or x == xr - 1):
                put(px, w, h, x, y, steel[0])
            else:
                # V-faceted front iron plating shaded top-left -> bottom-right
                if x <= 11:
                    col = steel[4] if y <= 18 else steel[3]
                elif x <= 15:
                    col = steel[3] if y <= 21 else steel[2]
                elif x <= 19:
                    col = steel[2] if y <= 21 else steel[1]
                else:
                    col = steel[2] if y <= 17 else steel[1]
                put(px, w, h, x, y, col)

    # Rolled front lip shoulders (left x=6..10, right x=21..25)
    hline(px, w, h, 7, 10, 13, steel[6])
    put(px, w, h, 10, 13, steel[5])
    hline(px, w, h, 7, 10, 14, steel[3])
    hline(px, w, h, 7, 9, 15, steel[1])

    hline(px, w, h, 21, 24, 13, steel[4])
    put(px, w, h, 21, 13, steel[5])
    hline(px, w, h, 21, 24, 14, steel[2])
    hline(px, w, h, 22, 24, 15, steel[1])

    # Carve broad trapezoidal pouring notch into front lip (y=13..18, x=10..21)
    notch_spans = {
        13: (11, 20),
        14: (11, 20),
        15: (12, 19),
        16: (12, 19),
        17: (13, 18),
    }
    for y, (nl, nr) in notch_spans.items():
        # Notch side thickness bevels
        put(px, w, h, nl - 1, y, steel[2])
        put(px, w, h, nl, y, brick[1])
        put(px, w, h, nr, y, steel[5])
        put(px, w, h, nr + 1, y, steel[3])
        # Exposed rust interior inside notch channel
        for x in range(nl + 1, nr):
            if x >= nr - 2:
                put(px, w, h, x, y, red[4] if y <= 15 else orange[2])
            elif x <= nl + 1:
                put(px, w, h, x, y, brick[2])
            else:
                put(px, w, h, x, y, red[3] if (x + y) % 2 == 0 else brick[4])

    # Broad pouring notch bottom sill (y=18, x=12..19) + rust drip on front apron
    for x, col in zip(
        range(12, 20),
        [steel[5], steel[6], steel[6], steel[5], steel[5], steel[4], steel[4], steel[3]],
    ):
        put(px, w, h, x, 18, col)
    hline(px, w, h, 13, 18, 19, steel[1])
    put(px, w, h, 14, 19, brick[3])
    put(px, w, h, 15, 19, orange[2])
    put(px, w, h, 15, 20, brick[2])

    # Heavy iron rivets & lower dump-ring handle on front V-plate
    for rx, ry, hi in [(8, 16, steel[5]), (9, 19, steel[5]), (11, 22, steel[4]),
                       (23, 16, steel[4]), (22, 19, steel[3]), (20, 22, steel[3])]:
        put(px, w, h, rx, ry, hi)
        put(px, w, h, rx, ry + 1, steel[0])

    # Small forged tilt-grab ring at front center (x=14..17, y=21..23)
    put(px, w, h, 15, 21, steel[5])
    put(px, w, h, 16, 21, steel[4])
    put(px, w, h, 14, 22, steel[4])
    put(px, w, h, 15, 22, steel[0])
    put(px, w, h, 16, 22, steel[0])
    put(px, w, h, 17, 22, steel[2])
    put(px, w, h, 15, 23, steel[3])
    put(px, w, h, 16, 23, steel[1])
    put(px, w, h, 15, 24, steel[0])
    put(px, w, h, 16, 24, steel[0])

    return img


def draw_brass_finial(px, w, h, cx, cy, yellow, bright=True):
    # 7x7 round 3D brass finial sphere centered at (cx, cy)
    row_spans = {
        -3: (-1, 1),
        -2: (-2, 2),
        -1: (-3, 3),
        0: (-3, 3),
        1: (-3, 3),
        2: (-2, 2),
        3: (-1, 1),
    }
    for dy, (dx0, dx1) in row_spans.items():
        for dx in range(dx0, dx1 + 1):
            is_border = (
                dy in (-3, 3)
                or dx in (dx0, dx1)
                or (abs(dy) == 2 and abs(dx) == 2)
            )
            if is_border:
                col = yellow[0]
            else:
                if dx <= 0 and dy <= -1:
                    col = yellow[5] if bright else yellow[4]
                elif dx == -2 and dy == 0:
                    col = yellow[5] if bright else yellow[4]
                elif dx + dy <= 0:
                    col = yellow[4] if bright else yellow[3]
                elif dx + dy == 1:
                    col = yellow[3] if bright else yellow[2]
                else:
                    col = yellow[2] if (dx == 1 and dy == 1 and bright) else yellow[1]
            put(px, w, h, cx + dx, cy + dy, col)


def draw_brass_foot(px, w, h, x0, y0, yellow, bright=True):
    # 6x3 3/4 flanged round brass foot cup at (x0..x0+5, y0..y0+2)
    top_hi = yellow[5] if bright else yellow[4]
    top_mid = yellow[4] if bright else yellow[3]
    body_mid = yellow[3] if bright else yellow[2]
    body_lo = yellow[2] if bright else yellow[1]

    for i, col in enumerate([yellow[0], top_mid, top_hi, body_mid, yellow[1], yellow[0]]):
        put(px, w, h, x0 + i, y0, col)
    for i, col in enumerate([yellow[0], body_mid, top_mid, body_lo, yellow[1], yellow[0]]):
        put(px, w, h, x0 + i, y0 + 1, col)
    hline(px, w, h, x0 + 1, x0 + 4, y0 + 2, yellow[0])


def draw_brass_bedstead_ends():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    yellow = PAL["yellow"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Four distinct opaque contact shadows under the four freestanding feet
    for sx, sy in [(1, 27), (29, 27), (16, 29), (41, 29)]:
        hline(px, w, h, sx, sx + 6, sy, asphalt[0])
        hline(px, w, h, sx + 1, sx + 5, sy + 1, asphalt[0])
        hline(px, w, h, sx + 1, sx + 5, sy, ink[0])

    # -------------------------------------------------------------------------
    # 2. TALL BRASS BEDSTEAD END (Back-Left, leaning slightly forward-right)
    # Feet at x=1..6 (y=26..28) and x=29..34 (y=26..28)
    # -------------------------------------------------------------------------
    def tall_dx(y):
        if y >= 22:
            return 0
        if y >= 13:
            return 1
        return 2

    # Tall vertical side posts (4px wide) from y=7..26
    for y in range(7, 27):
        dx = tall_dx(y)
        # Left post (base x=2..5)
        lx = 2 + dx
        for i, col in enumerate([yellow[0], yellow[4], yellow[3], yellow[0]]):
            put(px, w, h, lx + i, y, col)
        # Right post (base x=30..33)
        rx = 30 + dx
        r_hi = yellow[3] if y >= 12 else yellow[4]
        r_lo = yellow[2] if y >= 12 else yellow[3]
        for i, col in enumerate([yellow[0], r_hi, r_lo, yellow[0]]):
            put(px, w, h, rx + i, y, col)

    # Tall widely spaced vertical bars (3 bars, 3px wide, y=10..20)
    # Base x positions: 10..12, 17..19, 24..26 (4px clean gaps!)
    for bx_base in (10, 17, 24):
        for y in range(10, 21):
            dx = tall_dx(y)
            bx = bx_base + dx
            # Shade slightly deeper behind the leaning short bedstead for crisp separation
            in_overlap = (bx >= 14 and y >= 12)
            core = yellow[2] if in_overlap else (yellow[4] if y <= 14 else yellow[3])
            put(px, w, h, bx, y, yellow[0])
            put(px, w, h, bx + 1, y, core)
            put(px, w, h, bx + 2, y, yellow[0])

    # Tall Top 3/4 Horizontal Rail (y=7..10, spanning between posts x=7..32)
    hline(px, w, h, 7, 32, 7, yellow[0])
    hline(px, w, h, 7, 24, 8, yellow[5])
    hline(px, w, h, 25, 32, 8, yellow[4])
    hline(px, w, h, 7, 22, 9, yellow[3])
    hline(px, w, h, 23, 32, 9, yellow[2])
    hline(px, w, h, 7, 32, 10, yellow[0])
    # Brass joint collars on tall top rail
    for bx_top in (12, 19, 26):
        put(px, w, h, bx_top + 1, 10, yellow[3])
        put(px, w, h, bx_top, 11, yellow[0])
        put(px, w, h, bx_top + 1, 11, yellow[4])
        put(px, w, h, bx_top + 2, 11, yellow[0])

    # Tall Bottom 3/4 Horizontal Rail (y=20..23, spanning x=6..30)
    hline(px, w, h, 6, 30, 20, yellow[0])
    hline(px, w, h, 6, 15, 21, yellow[4])
    hline(px, w, h, 16, 30, 21, yellow[3])
    hline(px, w, h, 6, 15, 22, yellow[2])
    hline(px, w, h, 16, 30, 22, yellow[1])
    hline(px, w, h, 6, 30, 23, yellow[0])

    # Antique iron bed-frame hitch lugs on outer lower posts
    fill_rect(ImageDraw.Draw(img), 1, 21, 2, 23, steel[0])
    put(px, w, h, 2, 22, steel[3])

    # Tall bedstead feet on ground (Foot 1 at x=1..6, Foot 2 at x=29..34, y=26..28)
    draw_brass_foot(px, w, h, 1, 26, yellow, bright=True)
    draw_brass_foot(px, w, h, 29, 26, yellow, bright=False)

    # Tall thick round finials (7x7 globes) + neck rings above posts
    hline(px, w, h, 3, 7, 7, yellow[0])
    put(px, w, h, 4, 7, yellow[4])
    put(px, w, h, 5, 7, yellow[5])
    put(px, w, h, 6, 7, yellow[3])
    draw_brass_finial(px, w, h, 5, 4, yellow, bright=True)

    hline(px, w, h, 31, 35, 7, yellow[0])
    put(px, w, h, 32, 7, yellow[4])
    put(px, w, h, 33, 7, yellow[4])
    put(px, w, h, 34, 7, yellow[2])
    draw_brass_finial(px, w, h, 33, 4, yellow, bright=True)

    # Cast contact shadow from Short Bedstead leaning onto Tall Top Rail (x=13..20, y=8..10)
    for cx in range(13, 21):
        put(px, w, h, cx, 8, yellow[2])
        put(px, w, h, cx, 9, yellow[1])

    # -------------------------------------------------------------------------
    # 3. SHORT BRASS BEDSTEAD END (Front-Right, leaning backward-left into Tall End)
    # Feet at x=16..21 (y=28..30) and x=41..46 (y=28..30)
    # -------------------------------------------------------------------------
    def short_dx(y):
        if y >= 25:
            return 0
        if y >= 19:
            return -1
        return -2

    # Short vertical side posts (4px wide) from y=13..28
    for y in range(13, 29):
        dx = short_dx(y)
        # Left post (base x=17..20)
        lx = 17 + dx
        for i, col in enumerate([yellow[0], yellow[5] if y < 18 else yellow[4], yellow[3], yellow[0]]):
            put(px, w, h, lx + i, y, col)
        # Right post (base x=42..45)
        rx = 42 + dx
        for i, col in enumerate([yellow[0], yellow[4], yellow[2], yellow[0]]):
            put(px, w, h, rx + i, y, col)

    # Short widely spaced vertical bars (3 bars, 3px wide, y=16..22)
    # Base x positions: 23..25, 29..31, 36..38
    for bx_base in (23, 29, 36):
        for y in range(16, 23):
            dx = short_dx(y)
            bx = bx_base + dx
            core = yellow[5] if (y == 17 and bx_base == 23) else (yellow[4] if y <= 19 else yellow[3])
            put(px, w, h, bx, y, yellow[0])
            put(px, w, h, bx + 1, y, core)
            put(px, w, h, bx + 2, y, yellow[0])

    # Short Top 3/4 Horizontal Rail (y=13..16, spanning x=18..40)
    hline(px, w, h, 18, 40, 13, yellow[0])
    hline(px, w, h, 18, 32, 14, yellow[5])
    hline(px, w, h, 33, 40, 14, yellow[4])
    hline(px, w, h, 18, 30, 15, yellow[3])
    hline(px, w, h, 31, 40, 15, yellow[2])
    hline(px, w, h, 18, 40, 16, yellow[0])
    # Brass joint collars on short top rail
    for bx_top in (21, 27, 34):
        put(px, w, h, bx_top + 1, 16, yellow[4])
        put(px, w, h, bx_top, 17, yellow[0])
        put(px, w, h, bx_top + 1, 17, yellow[5])
        put(px, w, h, bx_top + 2, 17, yellow[0])

    # Short Bottom 3/4 Horizontal Rail (y=22..25, spanning x=19..41)
    hline(px, w, h, 19, 41, 22, yellow[0])
    hline(px, w, h, 19, 31, 23, yellow[4])
    hline(px, w, h, 32, 41, 23, yellow[3])
    hline(px, w, h, 19, 31, 24, yellow[2])
    hline(px, w, h, 32, 41, 24, yellow[1])
    hline(px, w, h, 19, 41, 25, yellow[0])

    # Side-rail hitch bracket on right post
    put(px, w, h, 45, 24, steel[0])
    put(px, w, h, 46, 24, steel[0])
    put(px, w, h, 45, 25, steel[4])
    put(px, w, h, 46, 25, steel[0])
    put(px, w, h, 45, 26, steel[0])

    # Short bedstead feet on ground (Foot 3 at x=16..21, Foot 4 at x=41..46, y=28..30)
    draw_brass_foot(px, w, h, 16, 28, yellow, bright=True)
    draw_brass_foot(px, w, h, 41, 28, yellow, bright=True)

    # Short thick round finials (7x7 globes) leaning back against Tall End
    hline(px, w, h, 14, 18, 13, yellow[0])
    put(px, w, h, 15, 13, yellow[4])
    put(px, w, h, 16, 13, yellow[5])
    put(px, w, h, 17, 13, yellow[3])
    draw_brass_finial(px, w, h, 16, 10, yellow, bright=True)

    hline(px, w, h, 39, 43, 13, yellow[0])
    put(px, w, h, 40, 13, yellow[4])
    put(px, w, h, 41, 13, yellow[5])
    put(px, w, h, 42, 13, yellow[2])
    draw_brass_finial(px, w, h, 41, 10, yellow, bright=True)

    return img


def draw_giants_safety_pin():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    steel = PAL["steel"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadow under broad loop, diagonal shafts, and boxy copper clasp
    hline(px, w, h, 3, 11, 12, asphalt[0])
    hline(px, w, h, 4, 10, 11, ink[0])
    hline(px, w, h, 6, 9, 5, asphalt[0])  # floor shadow inside loop opening

    for x in range(12, 34):
        sy = 11 + (x - 12) // 5
        put(px, w, h, x, sy, ink[0] if x % 2 == 0 else asphalt[0])

    hline(px, w, h, 34, 44, 14, ink[0])
    hline(px, w, h, 40, 45, 14, asphalt[0])
    vline(px, w, h, 46, 8, 13, asphalt[0])

    # 2. Broad forged-iron spring loop at left end (x=1..14, y=1..11) in 3/4 view
    # Outer oval mask + inner open floor hole (x=5..10, y=5..6)
    loop_outer = {
        1: (4, 11),
        2: (2, 13),
        3: (1, 14),
        4: (1, 14),
        5: (1, 13),
        6: (1, 12),
        7: (1, 13),
        8: (1, 14),
        9: (2, 14),
        10: (3, 13),
        11: (4, 11),
    }
    hole_spans = {
        5: (5, 10),
        6: (5, 9),
    }

    for y, (x0, x1) in loop_outer.items():
        for x in range(x0, x1 + 1):
            if y in hole_spans and hole_spans[y][0] <= x <= hole_spans[y][1]:
                continue
            # Outer boundary check
            prev_span = loop_outer.get(y - 1)
            next_span = loop_outer.get(y + 1)
            is_outer = (
                x == x0
                or x == x1
                or prev_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or next_span is None
                or x < next_span[0]
                or x > next_span[1]
            )
            # Inner hole boundary check
            is_hole_top_wall = (y == 4 and 5 <= x <= 10)
            is_hole_bot_edge = (y == 7 and 5 <= x <= 9)
            is_hole_side = (y in (5, 6) and x in (4, 10, 11) and (
                x == hole_spans[y][0] - 1 or x == hole_spans[y][1] + 1
            ))

            if is_outer or is_hole_bot_edge or is_hole_side:
                col = steel[0]
            elif is_hole_top_wall:
                # 3/4 vertical front-facing wall inside upper loop arch
                col = steel[1] if x < 9 else steel[0]
            else:
                # 3/4 top-lit cylindrical iron loop shading
                if y == 2:
                    col = steel[6] if 4 <= x <= 8 else steel[5]
                elif y == 3:
                    col = steel[5] if x <= 5 else steel[3]
                elif y in (4, 5, 6, 7) and x <= 3:
                    col = steel[5] if x == 2 else steel[3]
                elif y == 8:
                    col = steel[5] if 5 <= x <= 10 else steel[4]
                elif y == 9:
                    col = steel[3] if x <= 9 else steel[2]
                elif y == 10:
                    col = steel[1]
                else:
                    col = steel[3]
            put(px, w, h, x, y, col)

    # Helical coil overlap crease at loop throat (upper coil crosses over lower shaft at x=10..14)
    put(px, w, h, 11, 5, steel[0])
    put(px, w, h, 12, 5, steel[0])
    put(px, w, h, 10, 7, steel[0])
    put(px, w, h, 11, 7, steel[1])
    put(px, w, h, 12, 7, steel[0])
    put(px, w, h, 11, 8, steel[2])
    put(px, w, h, 12, 8, steel[2])

    # 3. Two heavy bench-length diagonal iron shafts (x=12..35) with clean gap between them
    for x in range(12, 36):
        step = (x - 12) // 5
        # Upper rigid spine shaft (4px thick in 3/4 view: outline, bright top plane, shaded front face, outline)
        uy = 1 + step
        put(px, w, h, x, uy, steel[0])
        top_col = steel[6] if x in (14, 15, 20, 21) else (steel[4] if x % 7 == 0 else steel[5])
        front_col = steel[2] if x >= 27 else steel[3]
        put(px, w, h, x, uy + 1, top_col)
        put(px, w, h, x, uy + 2, front_col)
        put(px, w, h, x, uy + 3, steel[0])

        # Lower movable pin shaft (4px thick, running parallel & tucking into copper clasp mouth)
        ly = 7 + step
        if x >= 33:
            ly = 10  # levels straight into the keeper slot
        put(px, w, h, x, ly, steel[0])
        l_top = steel[2] if x <= 13 else (steel[5] if x < 28 else steel[4])
        l_front = steel[1] if (x <= 13 or x >= 29) else steel[2]
        put(px, w, h, x, ly + 1, l_top)
        put(px, w, h, x, ly + 2, l_front)
        put(px, w, h, x, ly + 3, steel[0])

    # Clean connection where shafts emerge smoothly from the broad loop
    put(px, w, h, 12, 2, steel[5])
    put(px, w, h, 12, 3, steel[3])
    put(px, w, h, 12, 8, steel[2])
    put(px, w, h, 12, 9, steel[2])
    put(px, w, h, 13, 8, steel[4])
    put(px, w, h, 13, 9, steel[2])

    # 4. Boxy 3D copper clasp at right end (x=34..45, y=3..13) in strict 3/4 top-down view
    # Top plane: y=3..8 (approx 45% of clasp height), Front face: y=9..13, Right box end: x=43..45
    # Outline box silhouette in orange[0]
    hline(px, w, h, 35, 41, 3, orange[0])
    hline(px, w, h, 42, 44, 4, orange[0])
    vline(px, w, h, 34, 4, 9, orange[0])
    vline(px, w, h, 45, 5, 12, orange[0])
    hline(px, w, h, 35, 40, 13, orange[0])
    hline(px, w, h, 41, 44, 13, orange[0])

    # Fill 3/4 Top Plane of boxy copper clasp (y=4..8, x=35..44)
    for y in range(4, 9):
        x_end = 41 if y == 4 else 44
        for x in range(35, x_end + 1):
            if y == 8 and x <= 42:
                # Front-top edge ridge catching bright top-left specular light
                col = orange[5] if x <= 39 else orange[4]
            elif y == 4:
                col = orange[4] if x <= 39 else orange[3]
            elif y == 6 and 36 <= x <= 42:
                # Folded sheet-copper seam groove across top plane
                col = orange[2]
            else:
                col = orange[4] if x <= 40 else orange[3]
            put(px, w, h, x, y, col)

    # Two hammered copper rivets on top plane
    put(px, w, h, 37, 5, orange[5])
    put(px, w, h, 38, 5, orange[2])
    put(px, w, h, 41, 5, orange[5])
    put(px, w, h, 42, 5, orange[2])

    # Upper shaft crimped socket entry on upper-left of copper box (x=34, y=5..8)
    put(px, w, h, 34, 5, orange[0])
    put(px, w, h, 34, 6, steel[4])
    put(px, w, h, 34, 7, steel[2])
    put(px, w, h, 34, 8, orange[0])
    put(px, w, h, 35, 6, orange[2])
    put(px, w, h, 35, 7, orange[1])

    # Front vertical face of boxy copper clasp (y=9..12, x=35..42)
    for y in range(9, 13):
        for x in range(35, 43):
            if y == 9:
                col = orange[3] if x <= 39 else orange[2]
            elif y in (10, 11):
                col = orange[2] if x <= 40 else brick[3]
            else:
                col = orange[1] if x <= 40 else brick[2]
            put(px, w, h, x, y, col)

    # Recessed dark keeper slot on front-left where lower iron pin latches inside (x=34..37, y=9..12)
    put(px, w, h, 34, 9, orange[0])
    put(px, w, h, 35, 9, orange[0])
    put(px, w, h, 36, 9, orange[0])
    put(px, w, h, 37, 9, orange[1])

    put(px, w, h, 34, 10, steel[4])   # lower shaft sliding inside clasp
    put(px, w, h, 35, 10, steel[3])
    put(px, w, h, 36, 10, brick[0])   # deep interior of clasp hood
    put(px, w, h, 37, 10, orange[0])

    put(px, w, h, 34, 11, steel[2])
    put(px, w, h, 35, 11, steel[1])
    put(px, w, h, 36, 11, brick[0])
    put(px, w, h, 37, 11, orange[0])

    # Lower copper catch lip curling under the latched pin tip
    put(px, w, h, 34, 12, orange[0])
    put(px, w, h, 35, 12, orange[3])
    put(px, w, h, 36, 12, orange[2])
    put(px, w, h, 37, 12, orange[1])

    # Right vertical end face of boxy copper clasp (x=43..44, y=6..12) shaded darker for 3D box read
    vline(px, w, h, 42, 9, 12, orange[3])  # front-right vertical box corner edge
    for y in range(6, 13):
        put(px, w, h, 43, y, orange[1] if y <= 10 else brick[2])
        put(px, w, h, 44, y, brick[2] if y <= 9 else brick[1])
    put(px, w, h, 43, 5, orange[3])
    put(px, w, h, 44, 5, orange[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-blacksmiths-tilt-bin", (32, 32), draw_blacksmiths_tilt_bin()),
        ("fa-brass-bedstead-ends", (48, 32), draw_brass_bedstead_ends()),
        ("fa-giants-safety-pin", (48, 16), draw_giants_safety_pin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()