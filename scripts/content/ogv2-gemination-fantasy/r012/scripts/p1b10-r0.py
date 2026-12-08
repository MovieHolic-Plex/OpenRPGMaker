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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-market-nesting-tables (48x32)
# ---------------------------------------------------------------------------
def draw_cabriole_leg_pair(img, x0, x1, rows_spec):
    red = PAL["red"]
    for y, dxs, left_shades, right_shades in rows_spec:
        for dx, s in zip(dxs, left_shades):
            put_px(img, x0 + dx, y, red[s])
        for dx, s in zip(dxs, right_shades):
            put_px(img, x1 - dx, y, red[s])


def draw_lacquer_table(img, x0, x1, y_top0, y_top1, y_apron1, occluded_until=None):
    red = PAL["red"]
    # Bare square top plane
    for y in range(y_top0, y_top1 + 1):
        for x in range(x0, x1 + 1):
            if y == y_top0 and (x == x0 or x == x1):
                continue
            if y == y_top0:
                put_px(img, x, y, red[0])
            elif x == x0 or x == x1:
                put_px(img, x, y, red[0])
            elif y == y_top1:
                put_px(img, x, y, red[1] if x0 + 1 < x < x1 - 1 else red[0])
            else:
                # Top-left lit lacquer grading gently toward bottom-right
                nx = (x - x0) / max(1, (x1 - x0))
                ny = (y - y_top0) / max(1, (y_top1 - y_top0))
                val = 0.55 * nx + 0.45 * ny
                col = red[3] if val < 0.62 else red[2]
                # Diagonal glossy sheen across bare lacquer top
                diag = (x - x0) + (y - y_top0) * 2
                if 6 <= diag <= 8 and ny < 0.72:
                    col = red[5] if diag == 7 and nx < 0.35 else red[4]
                put_px(img, x, y, col)

    # Crisp rim bevel highlights on bare top
    for x in range(x0 + 1, x1):
        if x < x0 + 5:
            put_px(img, x, y_top0 + 1, red[5])
        elif x < x1 - 2:
            put_px(img, x, y_top0 + 1, red[4])
        else:
            put_px(img, x, y_top0 + 1, red[3])

    for y in range(y_top0 + 1, y_top1):
        put_px(img, x0 + 1, y, red[4] if y < y_top1 - 1 else red[5])
        if x1 - 1 > x0 + 1:
            put_px(img, x1 - 1, y, red[2] if y > y_top0 + 2 else red[3])

    # Front lip catchlight right above seam
    for x in range(x0 + 1, x1):
        nx = (x - x0) / max(1, (x1 - x0))
        put_px(img, x, y_top1 - 1, red[4] if nx < 0.68 else red[3])

    # Front apron (2px rail + corner spandrel brackets)
    ya0 = y_top1 + 1
    ya1 = y_apron1
    for x in range(x0, x1 + 1):
        if x == x0 or x == x1:
            put_px(img, x, ya0, red[0])
            put_px(img, x, ya1, red[0])
        else:
            nx = (x - x0) / max(1, (x1 - x0))
            put_px(img, x, ya0, red[3] if nx < 0.35 else (red[2] if nx < 0.8 else red[1]))
            if x <= x0 + 2 or x >= x1 - 2:
                put_px(img, x, ya1, red[2] if x <= x0 + 2 else red[1])
            else:
                put_px(img, x, ya1, red[0])

    # Carved corner spandrels leading into front legs
    put_px(img, x0 + 3, ya1 + 1, red[0])
    put_px(img, x1 - 3, ya1 + 1, red[0])

    # Cast shadow from taller table overlapping from the left
    if occluded_until is not None:
        for y in range(y_top0 + 1, ya1 + 1):
            for x in range(x0 + 1, min(x1, occluded_until + 3)):
                if y == ya1 and x0 + 2 < x < x1 - 2:
                    continue
                cur = img.getpixel((x, y))
                if cur[3] == 255 and cur != red[0]:
                    put_px(img, x, y, red[1] if x <= occluded_until + 1 else red[2])


def build_nesting_tables():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    red = PAL["red"]
    maple = PAL["maple"]
    pav = PAL["pavement"]

    # Grounded contact shadows beneath rear and front legs (opaque pixels only)
    hline(img, 4, 7, 22, pav[1])
    hline(img, 5, 6, 22, pav[0])
    hline(img, 17, 20, 23, pav[1])
    hline(img, 39, 42, 25, pav[1])

    # Front foot contact shadows
    for sx0, sx1, sy in [
        (2, 5, 30),
        (21, 24, 30),
        (15, 18, 29),
        (32, 35, 29),
        (27, 30, 29),
        (42, 45, 29),
    ]:
        hline(img, sx0 - 1, sx1 + 1, sy, pav[1])
        hline(img, sx0, sx1, sy, pav[0])

    # Subtle floor shadow strip under lowest nested table
    hline(img, 28, 43, 28, pav[1])

    # Subtle rear legs in deep lacquer shadow for 3D depth
    for y in range(13, 22):
        put_px(img, 5, y, maple[0])
        put_px(img, 6, y, red[1] if y < 19 else red[0])
        put_px(img, 7, y, maple[0])
    hline(img, 5, 7, 21, maple[0])

    for y in range(17, 23):
        put_px(img, 18, y, maple[0])
        put_px(img, 19, y, red[0])
    for y in range(21, 25):
        put_px(img, 40, y, maple[0])
        put_px(img, 41, y, red[0])

    # --- Table 3 (Smallest, Right: x=27..45, top y=11..18, apron y=19..20) ---
    draw_lacquer_table(img, 27, 45, 11, 18, 20, occluded_until=35)
    t3_legs = [
        (21, [-1, 0, 1, 2], [0, 4, 2, 0], [0, 2, 3, 0]),
        (22, [-1, 0, 1, 2], [0, 5, 3, 0], [0, 2, 4, 0]),
        (23, [0, 1, 2],     [0, 3, 0],    [0, 2, 0]),
        (24, [0, 1, 2, 3],  [0, 3, 1, 0], [0, 1, 2, 0]),
        (25, [1, 2, 3],     [0, 2, 0],    [0, 1, 0]),
        (26, [0, 1, 2, 3],  [0, 3, 2, 0], [0, 2, 3, 0]),
        (27, [0, 1, 2],     [0, 4, 0],    [0, 3, 0]),
        (28, [0, 1, 2],     [0, 0, 0],    [0, 0, 0]),
    ]
    draw_cabriole_leg_pair(img, 27, 45, t3_legs)

    # --- Table 2 (Medium, Middle: x=15..35, top y=6..14, apron y=15..16) ---
    draw_lacquer_table(img, 15, 35, 6, 14, 16, occluded_until=24)
    t2_legs = [
        (17, [0, 1, 2, 3],  [0, 3, 2, 0], [0, 2, 3, 0]),
        (18, [-1, 0, 1, 2], [0, 4, 2, 0], [0, 2, 3, 0]),
        (19, [-1, 0, 1, 2], [0, 5, 3, 0], [0, 2, 4, 0]),
        (20, [-1, 0, 1],    [0, 4, 0],    [0, 3, 0]),
        (21, [0, 1, 2],     [0, 3, 0],    [0, 2, 0]),
        (22, [0, 1, 2, 3],  [0, 3, 1, 0], [0, 1, 2, 0]),
        (23, [1, 2, 3],     [0, 2, 0],    [0, 1, 0]),
        (24, [1, 2, 3],     [0, 2, 0],    [0, 1, 0]),
        (25, [0, 1, 2, 3],  [0, 3, 2, 0], [0, 2, 3, 0]),
        (26, [0, 1, 2],     [0, 4, 0],    [0, 3, 0]),
        (27, [0, 1, 2, 3],  [0, 3, 4, 0], [0, 2, 3, 0]),
        (28, [0, 1, 2],     [0, 0, 0],    [0, 0, 0]),
    ]
    draw_cabriole_leg_pair(img, 15, 35, t2_legs)

    # --- Table 1 (Tallest, Left: x=2..24, top y=1..10, apron y=11..12) ---
    draw_lacquer_table(img, 2, 24, 1, 10, 12, occluded_until=None)
    t1_legs = [
        (13, [0, 1, 2, 3],  [0, 3, 2, 0], [0, 2, 3, 0]),
        (14, [-1, 0, 1, 2], [0, 4, 2, 0], [0, 2, 3, 0]),
        (15, [-1, 0, 1, 2], [0, 5, 3, 0], [0, 2, 4, 0]),
        (16, [-1, 0, 1, 2], [0, 4, 2, 0], [0, 2, 3, 0]),
        (17, [-1, 0, 1],    [0, 4, 0],    [0, 3, 0]),
        (18, [0, 1, 2],     [0, 3, 0],    [0, 2, 0]),
        (19, [0, 1, 2],     [0, 3, 0],    [0, 2, 0]),
        (20, [0, 1, 2],     [0, 3, 0],    [0, 2, 0]),
        (21, [0, 1, 2, 3],  [0, 3, 1, 0], [0, 1, 2, 0]),
        (22, [1, 2, 3],     [0, 2, 0],    [0, 1, 0]),
        (23, [1, 2, 3],     [0, 2, 0],    [0, 1, 0]),
        (24, [1, 2, 3],     [0, 2, 0],    [0, 1, 0]),
        (25, [1, 2, 3],     [0, 2, 0],    [0, 1, 0]),
        (26, [0, 1, 2, 3],  [0, 3, 2, 0], [0, 2, 3, 0]),
        (27, [0, 1, 2],     [0, 4, 0],    [0, 3, 0]),
        (28, [0, 1, 2, 3],  [0, 3, 4, 0], [0, 2, 3, 0]),
        (29, [0, 1, 2],     [0, 0, 0],    [0, 0, 0]),
    ]
    draw_cabriole_leg_pair(img, 2, 24, t1_legs)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-market-melon-crate (32x32)
# ---------------------------------------------------------------------------
def draw_striped_melon(img, cx, cy, rx, ry, phase):
    fol = PAL["foliage"]

    def inside(px, py):
        return ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0

    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if not inside(x, y):
                continue
            is_border = not (
                inside(x - 1, y)
                and inside(x + 1, y)
                and inside(x, y - 1)
                and inside(x, y + 1)
            )
            if is_border:
                put_px(img, x, y, fol[0])
                continue

            lx = (x - cx) / rx
            ly = (y - cy) / ry
            d2 = lx * lx + ly * ly
            z = math.sqrt(max(0.05, 1.0 - d2))

            light = -0.60 * lx - 0.72 * ly + 0.22
            if light > 0.66:
                idx = 4
            elif light > 0.18:
                idx = 3
            elif light > -0.26:
                idx = 2
            else:
                idx = 1

            # Curved dark watermelon meridian stripes
            lon = math.atan2(lx, z)
            wiggle = 0.16 * math.sin(ly * 8.0 + phase)
            stripe = math.sin((lon + wiggle) * 4.4 + phase)
            if stripe > 0.26:
                idx = max(0, idx - 2)

            # Glossy top-left shine
            spec_d = (lx + 0.36) ** 2 + (ly + 0.42) ** 2
            if spec_d < 0.028:
                idx = 6
            elif spec_d < 0.085:
                idx = max(idx, 5)

            put_px(img, x, y, fol[idx])


def build_melon_crate():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    straw = PAL["straw"]
    fol = PAL["foliage"]
    red = PAL["red"]
    pav = PAL["pavement"]

    # Contact shadow under crate
    hline(img, 2, 29, 29, pav[1])
    hline(img, 3, 28, 29, pav[0])
    hline(img, 4, 27, 30, pav[1])

    # Crate 3/4 side rims & dark interior behind melons
    fill_rect(img, 3, 11, 28, 19, wood[0])
    fill_rect(img, 4, 12, 27, 18, wood[1])
    # Angled side top rails (left & right)
    for i, y in enumerate(range(11, 16)):
        lx = 3 if i < 2 else 2
        rx = 28 if i < 2 else 29
        put_px(img, lx, y, wood[0])
        put_px(img, lx + 1, y, wood[5] if i > 0 else wood[0])
        put_px(img, lx + 2, y, wood[3])
        put_px(img, rx, y, wood[0])
        put_px(img, rx - 1, y, wood[4] if i > 0 else wood[0])
        put_px(img, rx - 2, y, wood[2])

    # Straw bedding inside crate corners
    for sx, sy, sc in [(5, 15, 3), (6, 16, 4), (25, 15, 3), (26, 16, 2), (15, 14, 3)]:
        put_px(img, sx, sy, straw[sc])

    # Three dark striped melons bulging high above the low crate
    draw_striped_melon(img, 15.5, 7.2, 6.4, 5.3, 0.5)   # Back-center melon
    draw_striped_melon(img, 7.8, 11.4, 5.8, 5.2, 1.8)   # Front-left melon
    draw_striped_melon(img, 23.7, 11.4, 5.8, 5.2, 3.1)  # Front-right melon

    # Small dry vine stem curl on back-center & left melon
    put_px(img, 15, 2, straw[0])
    put_px(img, 16, 1, straw[2])
    put_px(img, 6, 8, straw[1])
    put_px(img, 5, 7, straw[3])

    # Low slatted crate front face (y=15..28) with center dip (x=9..22)
    # Dark interior backing behind slat gaps
    fill_rect(img, 4, 16, 27, 27, wood[0])

    # Left corner post (x=2..4, y=15..28) & Right corner post (x=27..29, y=15..28)
    for y in range(15, 29):
        if y == 15 or y == 28:
            hline(img, 2, 4, y, wood[0])
            hline(img, 27, 29, y, wood[0])
        else:
            put_px(img, 2, y, wood[0])
            put_px(img, 3, y, wood[5] if y < 22 else wood[4])
            put_px(img, 4, y, wood[3] if y < 23 else wood[2])

            put_px(img, 27, y, wood[3] if y < 21 else wood[2])
            put_px(img, 28, y, wood[2] if y < 21 else wood[1])
            put_px(img, 29, y, wood[0])

    # Crate corner block feet at y=28
    hline(img, 2, 5, 28, wood[0])
    hline(img, 26, 29, 28, wood[0])
    put_px(img, 3, 27, wood[2])
    put_px(img, 28, 27, wood[1])

    # Upper front rail wings (x=5..8 and x=23..26) framing the central dip
    for x in range(5, 9):
        put_px(img, x, 15, wood[0])
        put_px(img, x, 16, wood[6] if x < 7 else wood[5])
        put_px(img, x, 17, wood[4])
        put_px(img, x, 18, wood[0])
    for x in range(23, 27):
        put_px(img, x, 15, wood[0])
        put_px(img, x, 16, wood[5] if x < 25 else wood[4])
        put_px(img, x, 17, wood[3])
        put_px(img, x, 18, wood[0])

    # Vertical dip cheek framing posts at x=8 and x=23 stepping down to y=22
    for y in range(16, 22):
        put_px(img, 8, y, wood[4] if y < 20 else wood[3])
        put_px(img, 9, y, wood[0])
        put_px(img, 22, y, wood[0])
        put_px(img, 23, y, wood[3] if y < 20 else wood[2])

    # Upper slat gap (y=19) on left & right wings showing melon rind & straw inside
    put_px(img, 5, 19, fol[1])
    put_px(img, 6, 19, straw[2])
    put_px(img, 7, 19, wood[0])
    put_px(img, 24, 19, wood[0])
    put_px(img, 25, 19, straw[1])
    put_px(img, 26, 19, fol[0])

    # Middle slat wings (y=20..22) + Dipped center rail sill (x=9..22, y=21..22)
    for x in range(5, 9):
        put_px(img, x, 20, wood[5])
        put_px(img, x, 21, wood[4])
        put_px(img, x, 22, wood[2])
    for x in range(23, 27):
        put_px(img, x, 20, wood[4])
        put_px(img, x, 21, wood[3])
        put_px(img, x, 22, wood[1])
    for x in range(9, 23):
        put_px(img, x, 21, wood[4] if x < 16 else wood[3])
        put_px(img, x, 22, wood[2] if x < 16 else wood[1])

    # Full-width lower slat gap (y=23) with hints of straw
    hline(img, 5, 26, 23, wood[0])
    for sx in (6, 10, 21, 25):
        put_px(img, sx, 23, straw[1])

    # Bottom continuous front slat (y=24..27) + bottom outline (y=28)
    for x in range(5, 27):
        nx = (x - 5) / 21.0
        put_px(img, x, 24, wood[6] if nx < 0.25 else (wood[5] if nx < 0.65 else wood[4]))
        g1 = wood[4] if nx < 0.55 else wood[3]
        if x in (8, 9, 17, 18, 19):
            g1 = wood[3] if nx < 0.55 else wood[2]
        put_px(img, x, 25, g1)
        put_px(img, x, 26, wood[3] if nx < 0.45 else wood[2])
        put_px(img, x, 27, wood[2] if nx < 0.3 else wood[1])
        put_px(img, x, 28, wood[0])

    # Post nail heads
    for nx, ny in [(3, 17), (3, 25), (28, 17), (28, 25)]:
        put_px(img, nx, ny, wood[1])

    # --- Thick Red Half-Melon facing outward through the dip (x=9..22, y=11..22) ---
    # 1. Thick curved striped dark-green hemispherical bottom rind (y=12..22)
    bcx, bcy, brx, bry = 15.5, 16.3, 6.6, 5.9

    def inside_bowl(px, py):
        return py >= 12 and ((px - bcx) / brx) ** 2 + ((py - bcy) / bry) ** 2 <= 1.0

    for y in range(12, 24):
        for x in range(8, 24):
            if not inside_bowl(x, y):
                continue
            border = not (
                inside_bowl(x - 1, y)
                and inside_bowl(x + 1, y)
                and inside_bowl(x, y - 1)
                and inside_bowl(x, y + 1)
            )
            if border:
                put_px(img, x, y, fol[0])
            else:
                lx = (x - bcx) / brx
                stripe = math.sin(lx * 5.2 + 0.4)
                base = 3 if lx < -0.15 else (2 if lx < 0.35 else 1)
                if stripe > 0.25:
                    base = max(0, base - 2)
                put_px(img, x, y, fol[base])

    # 2. Outward-facing cut oval face (tilted forward: x=9..22, y=11..19)
    fcx, fcy, frx, fry = 15.5, 15.1, 6.3, 4.4

    def inside_face(px, py):
        return ((px - fcx) / frx) ** 2 + ((py - fcy) / fry) ** 2 <= 1.0

    def inside_flesh(px, py):
        return ((px - fcx) / (frx - 1.5)) ** 2 + ((py - fcy) / (fry - 1.35)) ** 2 <= 1.0

    for y in range(10, 21):
        for x in range(8, 24):
            if not inside_face(x, y):
                continue
            border = not (
                inside_face(x - 1, y)
                and inside_face(x + 1, y)
                and inside_face(x, y - 1)
                and inside_face(x, y + 1)
            )
            lx = (x - fcx) / frx
            ly = (y - fcy) / fry
            if border:
                if y <= 15:
                    put_px(img, x, y, fol[0])
                else:
                    put_px(img, x, y, fol[3] if lx < 0.0 else fol[2])
            elif not inside_flesh(x, y):
                # Pale cream/green pith ring
                if lx + ly < 0.15:
                    put_px(img, x, y, straw[5])
                elif lx + ly < 0.7:
                    put_px(img, x, y, straw[4])
                else:
                    put_px(img, x, y, fol[6])
            else:
                # Juicy red flesh
                val = -0.55 * lx - 0.65 * ly
                if val > 0.35:
                    col = red[4]
                elif val > -0.22:
                    col = red[3]
                else:
                    col = red[2]
                put_px(img, x, y, col)

    # Wet specular highlight & radial dark seeds on red cut face
    put_px(img, 13, 13, red[5])
    put_px(img, 14, 13, red[5])
    put_px(img, 12, 14, red[5])
    for sx, sy in [(12, 15), (14, 16), (16, 16), (18, 15), (16, 14)]:
        put_px(img, sx, sy, red[0])

    # Overhang shadow cast by the thick half-melon onto the dipped front rail
    hline(img, 12, 19, 22, wood[0])
    put_px(img, 11, 22, wood[1])
    put_px(img, 20, 22, wood[1])

    # Golden straw wisps tucked alongside the half-melon in the rail dip
    put_px(img, 9, 20, straw[4])
    put_px(img, 10, 21, straw[5])
    put_px(img, 22, 20, straw[3])
    put_px(img, 21, 21, straw[4])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-market-wool-bale (32x32)
# ---------------------------------------------------------------------------
def build_wool_bale():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cr = PAL["cream"]
    nv = PAL["navy"]
    pav = PAL["pavement"]

    # Grounded contact shadow beneath bale and protruding lower-left tuft
    hline(img, 2, 29, 29, pav[1])
    hline(img, 4, 27, 29, pav[0])
    hline(img, 2, 8, 30, pav[1])
    hline(img, 4, 7, 30, pav[0])

    # Scalloped crown top profile & cinched bottom profile across x=3..29
    top_y = {
        3: 6, 4: 4, 5: 3, 6: 3, 7: 4,
        8: 4, 9: 4, 10: 4, 11: 4, 12: 4,
        13: 3, 14: 2, 15: 2, 16: 3, 17: 2, 18: 2, 19: 3,
        20: 4, 21: 4, 22: 4, 23: 4, 24: 4,
        25: 4, 26: 3, 27: 3, 28: 4, 29: 6,
    }
    bot_y = {
        3: 26, 4: 28, 5: 28, 6: 28, 7: 28,
        8: 27, 9: 27, 10: 27, 11: 27, 12: 27,
        13: 28, 14: 28, 15: 28, 16: 28, 17: 28, 18: 28, 19: 28,
        20: 27, 21: 27, 22: 27, 23: 27, 24: 27,
        25: 28, 26: 28, 27: 28, 28: 28, 29: 26,
    }

    # 1. Draw main compressed cream fleece block (left flank, center bulge, right flank)
    for x in range(3, 30):
        ty = top_y[x]
        by = bot_y[x]
        for y in range(ty, by + 1):
            # Soft scallop indents on left/right outer walls
            if x == 3 and y == 13:
                continue
            if x == 29 and y in (13, 20):
                continue

            is_outline = (
                y == ty
                or y == by
                or x == 3
                or x == 29
                or (x == 4 and (y < top_y[3] or y > bot_y[3] or y == 13))
                or (x == 28 and (y < top_y[29] or y > bot_y[29] or y in (13, 20)))
            )
            if is_outline:
                put_px(img, x, y, cr[0])
                continue

            # Top crown region (y <= 13) vs Front compressed block face (y >= 14)
            if y <= 13:
                if x < 20:
                    col = cr[5] if y < 11 else cr[4]
                else:
                    col = cr[4] if x < 27 else cr[3]
            else:
                ny = (y - 14) / 14.0
                if x <= 7:
                    # Left lit flank
                    col = cr[5] if ny < 0.28 else (cr[4] if ny < 0.68 else cr[3])
                    if x == 7:
                        col = cr[2] if ny < 0.6 else cr[1]
                elif x <= 19:
                    # Center pillow bulge between the two straps
                    if x == 13 or x == 19:
                        col = cr[2] if ny < 0.55 else cr[1]
                    else:
                        if ny < 0.35:
                            col = cr[5] if x < 17 else cr[4]
                        elif ny < 0.72:
                            col = cr[4] if x < 17 else cr[3]
                        elif ny < 0.9:
                            col = cr[2]
                        else:
                            col = cr[1]
                else:
                    # Right shaded flank
                    if x == 25:
                        col = cr[2] if ny < 0.5 else cr[1]
                    elif x == 28:
                        col = cr[2] if ny < 0.4 else cr[1]
                    else:
                        col = cr[3] if ny < 0.45 else (cr[2] if ny < 0.8 else cr[1])
            put_px(img, x, y, col)

    # Sculpt scalloped woolly crown puffs & overhang ridge (3/4 top plane detail)
    # Bright highlights on crown puffs
    for hx, hy in [
        (5, 4), (6, 4), (4, 5), (5, 5), (5, 9), (6, 9), (4, 10), (5, 10),
        (14, 3), (15, 3), (14, 4), (17, 3), (18, 3),
        (14, 7), (15, 7), (16, 7), (14, 8), (15, 8), (17, 8),
        (13, 10), (14, 10), (16, 10), (17, 10),
        (26, 4), (25, 9), (26, 9),
    ]:
        put_px(img, hx, hy, cr[6] if hx < 20 else cr[5])

    # Curved scallop valleys separating woolly puffs on crown and crown-to-front overhang
    for vx, vy, vc in [
        # Back-to-front puff valleys on crown
        (5, 7, 3), (6, 8, 3), (7, 7, 2),
        (16, 4, 3), (16, 5, 3),
        (14, 6, 3), (15, 6, 3), (17, 6, 3), (18, 7, 3),
        (15, 9, 3), (18, 9, 2),
        (26, 7, 3), (27, 8, 2),
        # Scalloped overhanging crown lip at y=12..14
        (4, 12, 3), (5, 13, 2), (6, 13, 2), (7, 12, 2),
        (13, 12, 2), (14, 13, 2), (15, 13, 3), (16, 12, 3), (17, 13, 2), (18, 13, 2), (19, 12, 1),
        (25, 12, 1), (26, 13, 2), (27, 13, 1), (28, 12, 1),
    ]:
        put_px(img, vx, vy, cr[vc])

    # Tactile compressed wool curls & pinch creases on front face
    for fx, fy, fc in [
        (15, 15, 6), (16, 15, 5), (15, 16, 5),
        (15, 18, 3), (16, 19, 2), (17, 18, 3),
        (14, 17, 3), (18, 16, 2),
        (15, 21, 5), (16, 21, 5),
        (14, 23, 2), (15, 24, 2), (16, 24, 2), (17, 23, 2),
        (5, 16, 5), (5, 18, 2), (6, 18, 2),
        (26, 16, 4), (26, 18, 1), (27, 18, 1), (26, 23, 1), (27, 23, 1),
    ]:
        put_px(img, fx, fy, cr[fc])

    # 2. Two broad indigo straps (x=8..12 and x=20..24, 5px wide each)
    for sx, is_right in [(8, False), (20, True)]:
        for y in range(4, 28):
            put_px(img, sx, y, nv[0])
            put_px(img, sx + 4, y, nv[0])
            if y == 4 or y == 27:
                hline(img, sx, sx + 4, y, nv[0])
                continue

            if y <= 11:
                # Top plane strap running across crown
                c1, c2, c3 = (4, 3, 3) if not is_right else (4, 3, 2)
                if y in (6, 9):
                    c1, c2, c3 = (3, 2, 2) if not is_right else (3, 2, 1)
            elif y == 12:
                # Crisp 3/4 shoulder bend highlight
                c1, c2, c3 = (5, 5, 4) if not is_right else (5, 4, 3)
            elif y == 13:
                c1, c2, c3 = (4, 4, 3) if not is_right else (4, 3, 2)
            elif y == 19:
                # Woven cinch lashing overlap ridge on front
                c1, c2, c3 = (5, 4, 3) if not is_right else (4, 3, 2)
            elif y == 20:
                # Shadow directly under cinch overlap
                c1, c2, c3 = (1, 0, 1) if not is_right else (1, 0, 0)
            else:
                # Vertical front strap body with woven ribs
                if y < 22:
                    c1, c2, c3 = (3, 2, 2) if not is_right else (3, 2, 1)
                elif y < 26:
                    c1, c2, c3 = (2, 1, 1) if not is_right else (2, 1, 0)
                else:
                    c1, c2, c3 = (1, 1, 0)
                if y in (16, 23):
                    c1 = min(5, c1 + 1)

            put_px(img, sx + 1, y, nv[c1])
            put_px(img, sx + 2, y, nv[c2])
            put_px(img, sx + 3, y, nv[c3])

    # 3. Loose woolly tuft pushing out at the lower-left front corner (x=1..9, y=20..29)
    # Deep pocket shadow where the tuft bursts out of the compressed corner
    hline(img, 4, 7, 20, cr[0])
    put_px(img, 7, 21, cr[0])
    put_px(img, 8, 22, cr[0])
    put_px(img, 8, 23, cr[0])

    tuft_rows = {
        21: [(2, 0), (3, 0), (4, 0), (5, 0), (6, 1)],
        22: [(1, 0), (2, 6), (3, 6), (4, 5), (5, 4), (6, 3), (7, 1)],
        23: [(1, 0), (2, 6), (3, 5), (4, 5), (5, 3), (6, 4), (7, 2)],
        24: [(1, 0), (2, 4), (3, 3), (4, 2), (5, 6), (6, 6), (7, 5), (8, 0)],
        25: [(1, 0), (2, 0), (3, 2), (4, 5), (5, 6), (6, 5), (7, 4), (8, 3), (9, 0)],
        26: [(2, 0), (3, 4), (4, 5), (5, 5), (6, 4), (7, 3), (8, 2), (9, 0)],
        27: [(2, 0), (3, 2), (4, 3), (5, 4), (6, 3), (7, 2), (8, 1), (9, 0)],
        28: [(3, 0), (4, 2), (5, 2), (6, 1), (7, 1), (8, 0)],
        29: [(4, 0), (5, 0), (6, 0), (7, 0)],
    }
    for y, cols in tuft_rows.items():
        for x, c_idx in cols:
            put_px(img, x, y, cr[c_idx])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-nesting-tables", (48, 32), build_nesting_tables()),
        ("fa-market-melon-crate", (32, 32), build_melon_crate()),
        ("fa-market-wool-bale", (32, 32), build_wool_bale()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()