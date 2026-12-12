import math
import os
import pathlib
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_copper_colander():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    cu = PAL["orange"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow under the ring foot
    hline(img, 8, 23, 28, ink[1])
    hline(img, 9, 22, 28, ink[0])
    hline(img, 10, 21, 29, ink[0])
    put(img, 9, 29, ink[1])
    put(img, 22, 29, ink[1])

    # Short flared ring foot (y=25..28)
    hline(img, 9, 22, 25, cu[0])
    for x in range(10, 22):
        put(img, x, 25, cu[1] if x < 18 else cu[0])

    for y in (26, 27):
        put(img, 8, y, cu[0])
        put(img, 23, y, cu[0])
        for x in range(9, 23):
            if x <= 11:
                c = cu[4] if y == 26 else cu[3]
            elif x <= 15:
                c = cu[3] if y == 26 else cu[2]
            elif x <= 19:
                c = cu[2] if y == 26 else cu[1]
            else:
                c = cu[1]
            put(img, x, y, c)
    put(img, 9, 27, cu[0])
    put(img, 22, 27, cu[0])
    hline(img, 10, 21, 28, cu[0])

    # Curved washbasin belly (y=11..24)
    belly_spans = {
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (7, 24),
        21: (7, 24),
        22: (8, 23),
        23: (9, 22),
        24: (10, 21),
    }

    for y, (xl, xr) in belly_spans.items():
        put(img, xl, y, cu[0])
        put(img, xr, y, cu[0])
        span = max(1, xr - xl - 2)
        for x in range(xl + 1, xr):
            u = (x - (xl + 1)) / span
            if u < 0.16:
                idx = 4
            elif u < 0.30:
                idx = 5 if 14 <= y <= 21 else 4
            elif u < 0.54:
                idx = 3
            elif u < 0.78:
                idx = 2
            elif u < 0.92:
                idx = 1
            else:
                idx = 2 if y <= 21 else 1
            if y >= 23:
                idx = max(1, idx - 1)
            if y == 24:
                idx = max(1, idx - 1)
            put(img, x, y, cu[idx])

    # Two squared side handles (left x=1..5, right x=26..30, y=9..16)
    # Left handle: crisp right-angled C-loop with open transparent hole
    hline(img, 1, 4, 9, cu[0])
    put(img, 1, 10, cu[0])
    hline(img, 2, 4, 10, cu[5])
    put(img, 1, 11, cu[0])
    put(img, 2, 11, cu[4])
    hline(img, 3, 4, 11, cu[0])
    for y in (12, 13):
        put(img, 1, y, cu[0])
        put(img, 2, y, cu[4])
        put(img, 3, y, cu[0])
        put(img, 4, y, TRANSPARENT)
        put(img, 5, y, cu[0])
    put(img, 1, 14, cu[0])
    put(img, 2, 14, cu[4])
    hline(img, 3, 4, 14, cu[0])
    put(img, 1, 15, cu[0])
    hline(img, 2, 4, 15, cu[3])
    put(img, 2, 15, cu[4])
    hline(img, 1, 4, 16, cu[0])

    # Right handle: symmetric squared loop shaded darker on right side
    hline(img, 27, 30, 9, cu[0])
    hline(img, 27, 29, 10, cu[3])
    put(img, 28, 10, cu[4])
    put(img, 30, 10, cu[0])
    hline(img, 27, 28, 11, cu[0])
    put(img, 29, 11, cu[2])
    put(img, 30, 11, cu[0])
    for y in (12, 13):
        put(img, 26, y, cu[0])
        put(img, 27, y, TRANSPARENT)
        put(img, 28, y, cu[0])
        put(img, 29, y, cu[2])
        put(img, 30, y, cu[0])
    hline(img, 27, 28, 14, cu[0])
    put(img, 29, 14, cu[2])
    put(img, 30, 14, cu[0])
    hline(img, 27, 29, 15, cu[1])
    put(img, 27, 15, cu[2])
    put(img, 30, 15, cu[0])
    hline(img, 27, 30, 16, cu[0])

    # Bright open rolled rim & deep 3/4 interior basin (y=3..14)
    rim_outer = {
        3: (12, 19),
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (12, 19),
    }
    rim_inner = {
        5: (11, 20),
        6: (8, 23),
        7: (7, 24),
        8: (6, 25),
        9: (6, 25),
        10: (7, 24),
        11: (9, 22),
        12: (12, 19),
    }

    # Fill rolled rim surface first
    for y, (xl, xr) in rim_outer.items():
        for x in range(xl, xr + 1):
            if x < 16:
                c = cu[5]
            elif x < 23:
                c = cu[4]
            else:
                c = cu[3]
            put(img, x, y, c)

    # Outer outline of the top rim and front lower lip overhang
    for y, (xl, xr) in rim_outer.items():
        put(img, xl, y, cu[0])
        put(img, xr, y, cu[0])
        if y == 3 or y == 14:
            hline(img, xl, xr, y, cu[0])
        elif y == 4:
            for x in range(xl, xr + 1):
                if x < rim_outer[3][0] or x > rim_outer[3][1]:
                    put(img, x, y, cu[0])
        elif y == 13:
            for x in range(xl, xr + 1):
                if x < rim_outer[14][0] or x > rim_outer[14][1]:
                    put(img, x, y, cu[0])
        elif y in (5, 6, 7):
            prev_l, prev_r = rim_outer[y - 1]
            for x in range(xl, prev_l):
                put(img, x, y, cu[0])
            for x in range(prev_r + 1, xr + 1):
                put(img, x, y, cu[0])
        elif y in (10, 11, 12):
            next_l, next_r = rim_outer[y + 1]
            for x in range(xl, next_l):
                put(img, x, y, cu[0])
            for x in range(next_r + 1, xr + 1):
                put(img, x, y, cu[0])

    # Interior open basin (top-left light hits right inner wall; left inner wall is shaded)
    for y, (il, ir) in rim_inner.items():
        for x in range(il, ir + 1):
            u = (x - 6) / 19.0
            if u < 0.25:
                c = cu[1]
            elif u < 0.48:
                c = cu[2]
            elif u < 0.78:
                c = cu[3]
            else:
                c = cu[4]
            if y >= 11:
                c = cu[2] if u < 0.55 else cu[3]
            put(img, x, y, c)

    # Inner rim edge definition & interior drain hole hints
    for y, (il, ir) in rim_inner.items():
        put(img, il, y, cu[0])
        put(img, ir, y, cu[2] if y <= 9 else cu[1])
        if y == 5:
            for x in range(il, ir + 1):
                put(img, x, y, cu[0] if x < 15 else cu[1])
        elif y == 6:
            prev_l, prev_r = rim_inner[5]
            for x in range(il, prev_l):
                put(img, x, y, cu[0])
            for x in range(prev_r + 1, ir + 1):
                put(img, x, y, cu[2])
        elif y == 12:
            hline(img, il, ir, y, cu[1])

    for hx, hy in ((11, 8), (16, 7), (21, 8)):
        put(img, hx, hy, cu[0])

    # Five large punched holes across the front copper belly
    holes = [
        (8, 16, True),
        (15, 17, True),
        (22, 16, False),
        (11, 20, True),
        (19, 20, False),
    ]
    for hx, hy, bright_side in holes:
        put(img, hx, hy, ink[0])
        put(img, hx + 1, hy, cu[0])
        put(img, hx, hy + 1, cu[0])
        put(img, hx + 1, hy + 1, cu[0])
        lip_hi = cu[5] if bright_side else cu[3]
        lip_mid = cu[4] if bright_side else cu[2]
        put(img, hx + 1, hy + 2, lip_hi)
        put(img, hx + 2, hy + 1, lip_hi)
        put(img, hx, hy + 2, lip_mid)

    return img


def draw_flatiron_bookends():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    wood = PAL["wood"]
    red = PAL["red"]
    yel = PAL["yellow"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]

    # Ground contact shadow beneath the low plank
    hline(img, 2, 29, 29, ink[0])
    put(img, 2, 29, ink[1])
    put(img, 29, 29, ink[1])

    # Low wooden plank (x=1..30, y=20..28) with 3/4 top plane and front thickness
    hline(img, 2, 29, 20, wood[0])
    hline(img, 2, 29, 28, wood[0])
    vline(img, 1, 21, 27, wood[0])
    vline(img, 30, 21, 27, wood[0])

    # Plank top plane (y=21..25)
    for y in range(21, 26):
        for x in range(2, 30):
            if x < 10:
                c = wood[5]
            elif x < 22:
                c = wood[4]
            else:
                c = wood[3]
            if y == 21 and x < 11:
                c = wood[6]
            if y == 23 and (x in (3, 4, 25, 26, 27)):
                c = wood[3] if x < 12 else wood[2]
            put(img, x, y, c)

    # Plank front bevel & thickness (y=25..27)
    for x in range(2, 30):
        put(img, x, 25, wood[5] if x < 14 else wood[4])
        put(img, x, 26, wood[3] if x < 12 else (wood[2] if x < 23 else wood[1]))
        put(img, x, 27, wood[2] if x < 15 else wood[1])

    # Ambient cast shadows on plank around flatirons and book
    hline(img, 4, 27, 25, wood[2])
    hline(img, 9, 23, 25, wood[1])

    # Thick upright red pattern book (x=10..21, y=3..25)
    # Left & right red cover boards
    vline(img, 10, 4, 25, red[0])
    vline(img, 21, 4, 25, red[0])
    put(img, 11, 3, red[0])
    put(img, 20, 3, red[0])
    vline(img, 11, 4, 11, red[5])
    vline(img, 11, 12, 24, red[4])
    vline(img, 20, 4, 11, red[3])
    vline(img, 20, 12, 24, red[1])
    hline(img, 10, 21, 25, red[0])

    # Pale page block on 3/4 top plane (x=12..19, y=3..11)
    hline(img, 12, 19, 3, cream[0])
    for y in range(4, 12):
        for x in range(12, 20):
            if y == 11:
                c = cream[4] if x < 16 else cream[3]
            elif x == 19:
                c = cream[3]
            elif x in (13, 15, 17) and (y % 2 == 1):
                c = cream[4]
            elif x <= 15 and y <= 7:
                c = cream[6]
            else:
                c = cream[5]
            put(img, x, y, c)

    # Front red spine face with embossed gold pattern (x=12..19, y=12..24)
    for x in range(12, 20):
        put(img, x, 12, red[5] if x <= 14 else (red[4] if x <= 17 else red[3]))
    for y in range(13, 25):
        for x in range(12, 20):
            if x <= 14:
                idx = 4
            elif x <= 17:
                idx = 3
            else:
                idx = 2
            if y == 24:
                idx = max(1, idx - 1)
            put(img, x, y, red[idx])

    # Decorative gold binding bands & tailor diamond motif on the red book
    for band_y in (14, 22):
        for x in range(12, 20):
            put(img, x, band_y, yel[4] if x <= 15 else (yel[3] if x <= 18 else yel[2]))

    diamond_pts = [
        (15, 16, yel[4]), (16, 16, yel[4]),
        (14, 17, yel[4]), (17, 17, yel[3]),
        (13, 18, yel[4]), (18, 18, yel[3]),
        (14, 19, yel[3]), (17, 19, yel[3]),
        (15, 20, yel[3]), (16, 20, yel[3]),
        (15, 18, cream[5]), (16, 18, cream[4]),
        (12, 16, red[5]), (19, 16, red[3]),
        (12, 20, red[5]), (19, 20, red[3]),
    ]
    for px, py, col in diamond_pts:
        put(img, px, py, col)

    # Wedge-shaped black flatiron bases (left x=2..9 pointing left, right x=22..29 pointing right)
    # Columns indexed by distance dx from flat heel (dx=0 against book) to sharp nose (dx=7)
    wedge_cols = [
        # (y_top_out, y_deck_s, y_deck_e, y_wall_e, y_bot_out)
        (15, 16, 22, 24, 25),  # dx=0 (heel against book)
        (15, 16, 22, 24, 25),  # dx=1
        (15, 16, 21, 23, 24),  # dx=2
        (16, 17, 21, 23, 24),  # dx=3
        (16, 17, 20, 22, 23),  # dx=4
        (17, 18, 20, 22, 23),  # dx=5
        (17, 18, 19, 21, 22),  # dx=6
    ]

    # Draw left flatiron wedge base
    for dx, (yto, yds, yde, ywe, ybo) in enumerate(wedge_cols):
        xl = 9 - dx
        put(img, xl, yto, kuro[0])
        for y in range(yds, yde + 1):
            if y == yds:
                c = kuro[5] if 2 <= dx <= 5 else kuro[4]
            elif y == yde:
                c = kuro[4]
            else:
                c = kuro[3] if dx >= 3 else kuro[2]
            put(img, xl, y, c)
        for y in range(yde + 1, ywe + 1):
            put(img, xl, y, kuro[2] if dx >= 5 and y == yde + 1 else kuro[1])
        put(img, xl, ybo, kuro[0])
    # Pointed left nose at x=2
    vline(img, 2, 18, 21, kuro[0])
    put(img, 3, 19, kuro[5])

    # Draw right flatiron wedge base (top-left light kept consistent)
    for dx, (yto, yds, yde, ywe, ybo) in enumerate(wedge_cols):
        xr = 22 + dx
        put(img, xr, yto, kuro[0])
        for y in range(yds, yde + 1):
            if y == yds:
                c = kuro[4] if dx <= 3 else kuro[3]
            elif y == yde:
                c = kuro[3]
            else:
                c = kuro[2]
            put(img, xr, y, c)
        for y in range(yde + 1, ywe + 1):
            put(img, xr, y, kuro[1])
        put(img, xr, ybo, kuro[0])
    # Pointed right nose at x=29
    vline(img, 29, 18, 21, kuro[0])

    # Raised bow handles flanking the book's pale page block (y=6..17)
    # Left bow handle (x=3..9) with open 2x6 window at x=6..7, y=9..14
    hline(img, 4, 8, 6, kuro[0])
    put(img, 3, 7, kuro[0])
    put(img, 4, 7, kuro[4])
    put(img, 5, 7, kuro[6])
    hline(img, 6, 7, 7, kuro[5])
    put(img, 8, 7, kuro[3])
    put(img, 9, 7, kuro[0])

    put(img, 3, 8, kuro[0])
    put(img, 4, 8, kuro[5])
    put(img, 5, 8, kuro[3])
    hline(img, 6, 7, 8, kuro[0])
    put(img, 8, 8, kuro[3])
    put(img, 9, 8, kuro[2])

    for y in range(9, 15):
        put(img, 3, y, kuro[0])
        put(img, 4, y, kuro[4] if y <= 12 else kuro[3])
        put(img, 5, y, kuro[0])
        # (6..7, y) stays transparent so the arched bow loop is unmistakably open
        put(img, 8, y, kuro[0])
        put(img, 9, y, kuro[2])
    put(img, 3, 15, kuro[0])
    put(img, 4, 15, kuro[3])
    put(img, 5, 15, kuro[0])
    put(img, 3, 16, kuro[0])
    put(img, 4, 16, kuro[3])

    # Right bow handle (x=22..28) with open 2x6 window at x=24..25, y=9..14
    hline(img, 23, 27, 6, kuro[0])
    put(img, 22, 7, kuro[0])
    put(img, 23, 7, kuro[4])
    put(img, 24, 7, kuro[5])
    hline(img, 25, 26, 7, kuro[4])
    put(img, 27, 7, kuro[3])
    put(img, 28, 7, kuro[0])

    put(img, 22, 8, kuro[3])
    put(img, 23, 8, kuro[3])
    hline(img, 24, 25, 8, kuro[0])
    put(img, 26, 8, kuro[2])
    put(img, 27, 8, kuro[3])
    put(img, 28, 8, kuro[0])

    for y in range(9, 15):
        put(img, 22, y, kuro[3] if y <= 11 else kuro[2])
        put(img, 23, y, kuro[0])
        # (24..25, y) stays transparent
        put(img, 26, y, kuro[0])
        put(img, 27, y, kuro[3] if y <= 11 else kuro[2])
        put(img, 28, y, kuro[0])
    put(img, 26, 15, kuro[0])
    put(img, 27, 15, kuro[2])
    put(img, 28, 15, kuro[0])
    put(img, 27, 16, kuro[2])
    put(img, 28, 16, kuro[0])

    return img


def draw_single_ash_handle(img, x0, y0, x1, y1, cedar, ink):
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    ux = dx / length
    uy = dy / length
    # Perpendicular vector pointing toward bottom-right / shaded side
    nx = -uy
    ny = ux
    if nx + ny < 0:
        nx = -nx
        ny = -ny

    # Ground contact shadow underneath the swollen lower grip
    for py in range(14, 31):
        for px in range(1, 31):
            vx = px - x0
            vy = (py - 1.4) - y0
            t = (vx * ux + vy * uy) / length
            if 0.62 <= t <= 1.03:
                s = vx * nx + vy * ny
                swell = math.sin(min(1.0, max(0.0, (t - 0.35) / 0.65)) * math.pi * 0.78)
                rad = 1.45 + 0.90 * swell
                if t > 0.94:
                    cap_d = math.hypot((t - 0.94) * length, s)
                    inside = cap_d <= rad + 0.35
                else:
                    inside = abs(s) <= rad + 0.35
                if inside and img.getpixel((px, py))[3] == 0:
                    put(img, px, py, ink[0])

    # Collect shaft + rounded grip pixels (from neck down to rounded butt)
    body_pixels = {}
    for py in range(2, 31):
        for px in range(1, 31):
            vx = px - x0
            vy = py - y0
            t = (vx * ux + vy * uy) / length
            s = vx * nx + vy * ny
            if t < 0.12 or t > 1.08:
                continue

            if t <= 0.42:
                rad = 1.45
            else:
                u_grip = min(1.0, (t - 0.42) / 0.50)
                rad = 1.45 + 0.95 * math.sin(u_grip * math.pi * 0.76)

            if t <= 0.93:
                dist = abs(s)
                eff_r = rad
            else:
                dist = math.hypot((t - 0.93) * length, s)
                eff_r = rad * 0.96

            if dist <= eff_r + 0.55:
                if dist > eff_r - 0.38:
                    col = cedar[0]
                else:
                    norm_s = s / max(0.5, eff_r)
                    if norm_s < -0.35:
                        col = cedar[6] if t > 0.55 else cedar[5]
                    elif norm_s < 0.18:
                        col = cedar[5] if t > 0.50 else cedar[4]
                    elif norm_s < 0.58:
                        col = cedar[4] if t < 0.85 else cedar[3]
                    else:
                        col = cedar[2]
                    if t > 0.95:
                        col = cedar[2] if norm_s >= 0 else cedar[3]
                body_pixels[(px, py)] = col

    # Add 1px 3/4 vertical front-bottom thickness wall under the rounded grip
    front_wall = {}
    for (px, py), col in list(body_pixels.items()):
        vx = px - x0
        vy = py - y0
        t = (vx * ux + vy * uy) / length
        if t >= 0.52 and col != cedar[0]:
            if (px, py + 1) not in body_pixels or body_pixels.get((px, py + 1)) == cedar[0]:
                front_wall[(px, py + 1)] = cedar[2] if px < 16 else cedar[1]
                front_wall[(px, py + 2)] = cedar[0]

    for pos, col in front_wall.items():
        put(img, pos[0], pos[1], col)
    for pos, col in body_pixels.items():
        put(img, pos[0], pos[1], col)


def stamp_squared_tenon(img, x_left, y_top, tilt, cream, cedar):
    # Draws a 3/4 top-down pale squared ashwood tenon block (4px wide, 5px tall)
    # tilt: -1 (angled left), 0 (upright), +1 (angled right)
    x_right = x_left + 3
    y_bot = y_top + 4

    # Dark outline around top & sides of squared block
    hline(img, x_left, x_right, y_top, cedar[0])
    vline(img, x_left, y_top + 1, y_bot, cedar[0])
    vline(img, x_right, y_top + 1, y_bot, cedar[0])

    # 3/4 flat pale end-grain top plane (2 rows deep)
    put(img, x_left + 1, y_top + 1, cream[6])
    put(img, x_left + 2, y_top + 1, cream[5])
    put(img, x_left + 1, y_top + 2, cream[5])
    put(img, x_left + 2, y_top + 2, cream[4] if tilt >= 0 else cream[5])

    # Squared front/side tenon walls above the neck shoulder
    shift = 1 if tilt < 0 else (-1 if tilt > 0 else 0)
    sx_l = x_left + shift
    sx_r = x_right + shift
    put(img, sx_l, y_top + 3, cedar[0])
    put(img, sx_r, y_top + 3, cedar[0])
    put(img, sx_l + 1, y_top + 3, cream[4])
    put(img, sx_l + 2, y_top + 3, cream[3])

    put(img, sx_l, y_top + 4, cedar[0])
    put(img, sx_r, y_top + 4, cedar[0])
    put(img, sx_l + 1, y_top + 4, cream[3])
    put(img, sx_l + 2, y_top + 4, cream[2])


def draw_hammer_handle_bundle():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    ink = PAL["ink"]

    # Ground contact shadow beneath the central bundle waist
    for y in range(15, 19):
        hline(img, 11, 20, y, ink[0])

    # Five straight handles crossing inside the leather binding (y=10..15)
    # Ordered bottom-to-top in the 3D pile
    handles = [
        (4.5, 5.5, 26.5, 22.0),   # Top-1 (far-left) -> Bottom-5 (far-right)
        (26.5, 5.5, 4.5, 22.0),   # Top-5 (far-right) -> Bottom-1 (far-left)
        (9.5, 3.5, 21.2, 26.0),   # Top-2 (mid-left) -> Bottom-4 (mid-right)
        (21.5, 3.5, 9.8, 26.0),   # Top-4 (mid-right) -> Bottom-2 (mid-left)
        (15.5, 2.5, 15.5, 27.5),  # Top-3 (center) -> Bottom-3 (center)
    ]

    for x0, y0, x1, y1 in handles:
        draw_single_ash_handle(img, x0, y0, x1, y1, cedar, ink)

    # Crisp pale squared tenon ends across the top (all 5 separated by clean gaps)
    stamp_squared_tenon(img, 3, 4, -1, cream, cedar)
    stamp_squared_tenon(img, 8, 2, -1, cream, cedar)
    stamp_squared_tenon(img, 14, 1, 0, cream, cedar)
    stamp_squared_tenon(img, 20, 2, 1, cream, cedar)
    stamp_squared_tenon(img, 25, 4, 1, cream, cedar)

    # Subtle shadow cast by the leather binding onto the ashwood shafts just below
    for x in range(10, 22):
        sy = 16 if (x <= 12 or x >= 19) else 15
        r, g, b, a = img.getpixel((x, sy))
        if a == 255 and (r, g, b, 255) in cedar[2:]:
            put(img, x, sy, cedar[1])

    # Single dark leather binding arched in 3/4 view over the bundle waist (x=10..21, y=10..16)
    for x in range(10, 22):
        arch = 1 if (x <= 11 or x >= 20) else 0
        yt = 10 + arch
        yb = 15 + arch
        put(img, x, yt, dwood[0])
        put(img, x, yb, dwood[0])
        if x == 10 or x == 21:
            vline(img, x, yt, yb, dwood[0])
            continue

        # Top plane of leather strap (2px deep)
        if x <= 14:
            top_c1, top_c2 = wood[4], dwood[5]
        elif x <= 18:
            top_c1, top_c2 = dwood[5], dwood[4]
        else:
            top_c1, top_c2 = dwood[4], dwood[3]
        put(img, x, yt + 1, top_c1)
        put(img, x, yt + 2, top_c2)

        # Front cinched face of leather strap (2px tall)
        if x <= 14:
            fr_c1, fr_c2 = dwood[3], dwood[2]
        elif x <= 18:
            fr_c1, fr_c2 = dwood[2], dwood[2]
        else:
            fr_c1, fr_c2 = dwood[2], dwood[1]
        put(img, x, yt + 3, fr_c1)
        put(img, x, yt + 4, fr_c2)

    # Central cinched leather knot & short tucked tie tail
    put(img, 14, 12, dwood[1])
    put(img, 17, 12, dwood[1])
    put(img, 14, 13, dwood[1])
    put(img, 17, 13, dwood[1])
    put(img, 15, 11, wood[5])
    put(img, 16, 11, wood[4])
    put(img, 15, 12, wood[4])
    put(img, 16, 12, dwood[4])
    put(img, 15, 13, dwood[3])
    put(img, 16, 13, dwood[2])
    # Knot tail hanging 1px over front edge
    put(img, 14, 15, dwood[0])
    put(img, 15, 15, dwood[3])
    put(img, 16, 15, dwood[1])
    put(img, 17, 15, dwood[0])
    hline(img, 15, 16, 16, dwood[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-copper-colander": draw_copper_colander(),
        "fa-flatiron-bookends": draw_flatiron_bookends(),
        "fa-hammer-handle-bundle": draw_hammer_handle_bundle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()