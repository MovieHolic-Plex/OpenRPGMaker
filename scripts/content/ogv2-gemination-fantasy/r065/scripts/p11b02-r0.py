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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for shades in PAL.values() for rgb in shades}


def rgba(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = PAL[ramp][idx]
    return (r, g, b, 255)


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_worn_giant_kneepad() -> Image.Image:
    """32x16 3/4 top-down curved leather knee pad with 2 buckled straps, worn corner padding, and dented riveted iron plate."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Grounded contact shadows (opaque dark ramp shades)
    draw.line([(2, 7), (6, 7)], fill=rgba("ink", 0))
    draw.line([(25, 7), (29, 7)], fill=rgba("ink", 0))
    draw.line([(2, 13), (6, 13)], fill=rgba("ink", 0))
    draw.line([(25, 13), (29, 13)], fill=rgba("ink", 0))

    draw.line([(9, 14), (22, 14)], fill=rgba("ink", 0))
    put(img, 8, 14, rgba("asphalt", 0))
    put(img, 23, 14, rgba("asphalt", 0))
    draw.line([(11, 15), (20, 15)], fill=rgba("ink", 0))
    put(img, 10, 15, rgba("asphalt", 0))
    put(img, 21, 15, rgba("asphalt", 0))

    # 2. Two horizontal leather straps with brass buckles (left) and belt holes (right)
    for y0 in (2, 8):
        # Left strap segment (x=1..7)
        for dy in (1, 2, 3):
            put(img, 1, y0 + dy, rgba("wood", 0))
        for x in range(2, 8):
            put(img, x, y0, rgba("wood", 0))
            put(img, x, y0 + 1, rgba("wood", 5 if x < 6 else 3))
            put(img, x, y0 + 2, rgba("wood", 4 if x < 6 else 2))
            put(img, x, y0 + 3, rgba("wood", 2 if x < 6 else 1))
            put(img, x, y0 + 4, rgba("wood", 0))

        # Square brass buckle on left strap (x=3..6, y=y0..y0+4)
        put(img, 3, y0, rgba("yellow", 4))
        put(img, 4, y0, rgba("yellow", 5))
        put(img, 5, y0, rgba("yellow", 4))
        put(img, 6, y0, rgba("yellow", 2))

        put(img, 3, y0 + 4, rgba("yellow", 2))
        put(img, 4, y0 + 4, rgba("yellow", 2))
        put(img, 5, y0 + 4, rgba("yellow", 1))
        put(img, 6, y0 + 4, rgba("yellow", 0))

        put(img, 3, y0 + 1, rgba("yellow", 5))
        put(img, 3, y0 + 2, rgba("yellow", 4))
        put(img, 3, y0 + 3, rgba("yellow", 3))

        put(img, 6, y0 + 1, rgba("yellow", 3))
        put(img, 6, y0 + 2, rgba("yellow", 2))
        put(img, 6, y0 + 3, rgba("yellow", 1))

        put(img, 4, y0 + 1, rgba("wood", 2))
        put(img, 5, y0 + 1, rgba("wood", 1))
        put(img, 4, y0 + 2, rgba("yellow", 5))  # Buckle prong highlight
        put(img, 5, y0 + 2, rgba("yellow", 4))  # Buckle prong base
        put(img, 4, y0 + 3, rgba("wood", 1))
        put(img, 5, y0 + 3, rgba("wood", 0))

        # Right strap segment (x=24..30)
        for x in range(24, 30):
            put(img, x, y0, rgba("wood", 0))
            put(img, x, y0 + 1, rgba("wood", 3 if x == 24 else 4))
            put(img, x, y0 + 2, rgba("wood", 2 if x == 24 else 3))
            put(img, x, y0 + 3, rgba("wood", 1))
            put(img, x, y0 + 4, rgba("wood", 0))
        for dy in (1, 2, 3):
            put(img, 30, y0 + dy, rgba("wood", 0))
        put(img, 29, y0 + 2, rgba("wood", 4))

        # Punched adjustment holes on right strap
        for hx in (26, 28):
            put(img, hx, y0 + 2, rgba("darkwood", 0))
            put(img, hx, y0 + 1, rgba("wood", 5))

    # 3. Curved main saddle-leather knee pad body (x=6..25, y=0..13)
    pad_spans = {
        0: (10, 21),
        1: (8, 23),
        2: (7, 24),
        3: (6, 25),
        4: (6, 25),
        5: (6, 25),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (7, 24),
        12: (8, 23),
        13: (10, 21),
    }
    pad_mask = set()
    col_max_y = {}
    for y, (x0, x1) in pad_spans.items():
        for x in range(x0, x1 + 1):
            pad_mask.add((x, y))
            col_max_y[x] = max(col_max_y.get(x, 0), y)

    pad_outline = set()
    for x, y in pad_mask:
        if any((x + dx, y + dy) not in pad_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            pad_outline.add((x, y))

    for x, y in pad_mask:
        if (x, y) in pad_outline:
            put(img, x, y, rgba("cha", 0))
            continue

        # Front 3D leather thickness face along lower edge
        ymax = col_max_y[x]
        if y == ymax - 1:
            shade = 3 if x < 13 else (2 if x < 19 else 1)
            put(img, x, y, rgba("cha", shade))
            continue
        if y == ymax - 2 and y >= 10:
            # Front bevel rim catching light above thickness face
            shade = 6 if x < 13 else (5 if x < 19 else 3)
            put(img, x, y, rgba("cha", shade))
            continue

        # Curved top leather plane shaded from top-left
        nx = (x - 15.5) / 10.0
        ny = (y - 6.0) / 6.5
        light = -0.65 * nx - 0.65 * ny + 0.35 * (1.0 - 0.5 * (nx * nx + ny * ny))
        if light > 0.62:
            shade = 6
        elif light > 0.25:
            shade = 5
        elif light > -0.10:
            shade = 4
        elif light > -0.42:
            shade = 3
        else:
            shade = 2
        put(img, x, y, rgba("cha", shade))

    # Top-left rim highlight & perimeter saddle stitching on leather pad
    for x in range(9, 15):
        put(img, x, 1, rgba("cha", 7 if x % 2 == 0 else 6))
    for y in range(2, 10):
        x_left = pad_spans[y][0] + 1
        x_right = pad_spans[y][1] - 1
        put(img, x_left, y, rgba("cha", 7 if y % 2 == 0 else 4))
        if y < 8:
            put(img, x_right, y, rgba("cha", 4 if y % 2 == 0 else 2))

    # 4. Worn-through bottom-right corner revealing fibrous brown/buff padding
    tear_border = [(19, 9), (19, 10), (19, 11), (20, 8), (21, 8), (22, 8), (23, 8), (24, 9)]
    for tx, ty in tear_border:
        if (tx, ty) in pad_mask and (tx, ty) not in pad_outline:
            put(img, tx, ty, rgba("cha", 1))

    padding_pixels = {
        (20, 9): ("earth", 2),
        (21, 9): ("cream", 4),
        (22, 9): ("cream", 3),
        (23, 9): ("earth", 3),
        (20, 10): ("cream", 3),
        (21, 10): ("cream", 5),
        (22, 10): ("earth", 4),
        (23, 10): ("cream", 2),
        (24, 10): ("earth", 1),
        (20, 11): ("earth", 1),
        (21, 11): ("earth", 3),
        (22, 11): ("cream", 3),
        (23, 11): ("earth", 2),
        (20, 12): ("soil", 1),
        (21, 12): ("earth", 1),
        (22, 12): ("soil", 1),
    }
    for (px, py), (ramp, idx) in padding_pixels.items():
        put(img, px, py, rgba(ramp, idx))
    # Dark soil outline along exposed torn corner bottom edge
    for px, py in ((23, 12), (24, 11), (21, 13)):
        if (px, py) in pad_outline:
            put(img, px, py, rgba("soil", 0))

    # 5. Central round domed & dented iron plate (x=10..21, y=2..11)
    plate_spans = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (10, 21),
        6: (10, 21),
        7: (10, 21),
        8: (10, 21),
        9: (10, 21),
        10: (11, 20),
        11: (13, 18),
    }
    plate_mask = set()
    for y, (x0, x1) in plate_spans.items():
        for x in range(x0, x1 + 1):
            plate_mask.add((x, y))

    # Subtle drop shadow cast by raised iron plate onto leather pad
    for x, y in plate_mask:
        sx, sy = x + 1, y + 1
        if (sx, sy) in pad_mask and (sx, sy) not in plate_mask and (sx, sy) not in pad_outline:
            if (sx, sy) not in padding_pixels:
                put(img, sx, sy, rgba("cha", 1))

    plate_outline = set()
    for x, y in plate_mask:
        if any((x + dx, y + dy) not in plate_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            plate_outline.add((x, y))

    for x, y in plate_mask:
        if (x, y) in plate_outline:
            put(img, x, y, rgba("steel", 0))
            continue
        nx = (x - 15.5) / 5.5
        ny = (y - 6.5) / 4.5
        r2 = min(1.0, nx * nx + ny * ny)
        nz = math.sqrt(max(0.0, 1.0 - r2))
        dot = -0.62 * nx - 0.62 * ny + 0.48 * nz
        if dot > 0.72:
            shade = 5
        elif dot > 0.44:
            shade = 4
        elif dot > 0.14:
            shade = 3
        elif dot > -0.18:
            shade = 2
        else:
            shade = 1
        put(img, x, y, rgba("steel", shade))

    # Specular dome highlight (top-left) and subtle lower-right reflected bounce light
    for hx, hy in ((13, 4), (14, 4), (15, 3), (13, 5)):
        put(img, hx, hy, rgba("steel", 6))
    for bx, by in ((17, 9), (18, 9), (18, 8)):
        put(img, bx, by, rgba("steel", 3))

    # 4 distinct corner rivets fastening the iron plate
    put(img, 12, 4, rgba("steel", 6))
    put(img, 12, 5, rgba("steel", 2))
    put(img, 19, 4, rgba("steel", 5))
    put(img, 19, 5, rgba("steel", 1))
    put(img, 12, 8, rgba("steel", 5))
    put(img, 12, 9, rgba("steel", 1))
    put(img, 19, 8, rgba("steel", 4))
    put(img, 19, 9, rgba("steel", 0))

    # Sharp diagonal battle dent in the center of the iron dome
    put(img, 15, 6, rgba("steel", 2))
    put(img, 16, 5, rgba("steel", 2))
    put(img, 15, 7, rgba("steel", 0))
    put(img, 16, 6, rgba("steel", 0))
    put(img, 17, 5, rgba("steel", 1))
    put(img, 16, 7, rgba("steel", 6))
    put(img, 17, 6, rgba("steel", 6))
    put(img, 17, 7, rgba("steel", 5))
    put(img, 18, 6, rgba("steel", 4))

    return img


def draw_dungeon_supply_cocoon() -> Image.Image:
    """32x32 3/4 top-down tall dark/blue-glazed clay water jug in a clear woven wicker cage with 3 willow hoops, front gap, and top rope handle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Contact shadow under base of wicker-wrapped jug
    draw.line([(7, 29), (24, 29)], fill=rgba("ink", 0))
    put(img, 6, 29, rgba("asphalt", 0))
    put(img, 25, 29, rgba("asphalt", 0))
    draw.line([(9, 30), (22, 30)], fill=rgba("ink", 0))
    put(img, 8, 30, rgba("asphalt", 0))
    put(img, 23, 30, rgba("asphalt", 0))
    draw.line([(12, 31), (19, 31)], fill=rgba("ink", 0))

    # 2. Upper clay water jug: wide 3/4 elliptical mouth, neck, and dark blue-glazed shoulder (y=6..17)
    jug_spans = {
        6: (12, 19),
        7: (10, 21),
        8: (10, 21),
        9: (10, 21),
        10: (11, 20),
        11: (9, 22),
        12: (8, 23),
        13: (7, 24),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
    }
    jug_mask = set()
    for y, (x0, x1) in jug_spans.items():
        for x in range(x0, x1 + 1):
            jug_mask.add((x, y))

    jug_outline = set()
    for x, y in jug_mask:
        if any((x + dx, y + dy) not in jug_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            jug_outline.add((x, y))

    # Base fill for jug shoulder & neck (dark clay vessel with blue-black glaze)
    for x, y in jug_mask:
        if (x, y) in jug_outline:
            put(img, x, y, rgba("glass", 0))
            continue
        if y >= 11:
            nx = (x - 15.5) / 8.5
            ny = (y - 13.5) / 4.0
            light = -0.7 * nx - 0.5 * ny
            if light > 0.48:
                col = rgba("glass", 5)
            elif light > 0.22:
                col = rgba("glass", 4)
            elif light > -0.02:
                col = rgba("glass", 3)
            elif light > -0.26:
                col = rgba("glass", 2)
            elif light > -0.50:
                col = rgba("glass", 1)
            else:
                col = rgba("kuro", 1)
            put(img, x, y, col)

    # Specular ceramic sheen & small chipped clay spot on exposed upper shoulder
    for sx, sy in ((10, 12), (11, 11), (11, 12), (12, 12)):
        put(img, sx, sy, rgba("glass", 6))
    put(img, 15, 12, rgba("glass", 5))
    put(img, 16, 12, rgba("soil", 3))
    put(img, 17, 12, rgba("soil", 2))
    put(img, 16, 13, rgba("soil", 2))
    put(img, 17, 13, rgba("soil", 1))

    # 3/4 Open Wide Mouth & Overhanging Glazed Lip (y=6..10)
    # Back rim highlight
    put(img, 11, 7, rgba("glass", 4))
    put(img, 12, 7, rgba("glass", 5))
    put(img, 19, 7, rgba("glass", 2))
    put(img, 20, 7, rgba("glass", 1))
    # Deep dark vessel opening inside mouth
    for x in range(13, 19):
        put(img, x, 7, rgba("kuro", 0) if x < 18 else rgba("glass", 1))
    for x in range(12, 20):
        put(img, x, 8, rgba("kuro", 0) if x < 18 else rgba("glass", 1))
    put(img, 11, 8, rgba("glass", 5))
    put(img, 20, 8, rgba("glass", 2))

    # Front rounded overhanging mouth lip (y=9) with top-left glaze glint & small clay chip
    front_lip = [
        (11, "glass", 4),
        (12, "glass", 6),
        (13, "glass", 6),
        (14, "glass", 5),
        (15, "glass", 4),
        (16, "glass", 3),
        (17, "glass", 3),
        (18, "soil", 3),
        (19, "glass", 2),
        (20, "glass", 1),
    ]
    for lx, lramp, lidx in front_lip:
        put(img, lx, 9, rgba(lramp, lidx))

    # Shadowed neck crease right beneath front mouth lip (y=10)
    for nx in range(12, 20):
        shade = 2 if nx < 14 else (1 if nx < 17 else 0)
        put(img, nx, 10, rgba("glass", shade) if shade > 0 else rgba("kuro", 1))

    # 3. Woven wicker cage with 3 thick horizontal willow hoops curving in 3/4 perspective
    def perspective_drop(x: int) -> int:
        if x in (5, 6, 25, 26):
            return 0
        if x in (7, 8, 9, 10, 21, 22, 23, 24):
            return 1
        return 2

    # y_local spans: protruding thick hoops at 0..2, 7..8, 13..14; clear woven wicker panels at 3..6, 9..12
    local_spans = {
        0: (5, 26),   # Top hoop upper outline
        1: (5, 26),   # Top thick willow hoop (upper bevel)
        2: (5, 26),   # Top thick willow hoop (lower roundness)
        3: (6, 25),   # Upper woven wicker row 1
        4: (6, 25),   # Upper woven wicker row 2
        5: (6, 25),   # Upper woven wicker row 3
        6: (6, 25),   # Upper woven wicker row 4
        7: (5, 26),   # Middle thick willow hoop (upper bevel)
        8: (5, 26),   # Middle thick willow hoop (lower roundness)
        9: (7, 24),   # Lower woven wicker row 1
        10: (7, 24),  # Lower woven wicker row 2
        11: (7, 24),  # Lower woven wicker row 3
        12: (7, 24),  # Lower woven wicker row 4
        13: (7, 24),  # Bottom thick willow hoop (upper bevel)
        14: (7, 24),  # Bottom thick willow hoop (lower roundness)
        15: (8, 23),  # Bottom base outline
    }

    y_base = 13
    cage_cells = {}  # (x, y) -> y_local
    for yl, (x0, x1) in local_spans.items():
        for x in range(x0, x1 + 1):
            y = y_base + yl + perspective_drop(x)
            cage_cells[(x, y)] = yl

    cage_outline = set()
    for (x, y), yl in cage_cells.items():
        if yl in (0, 15):
            cage_outline.add((x, y))
        elif any((x + dx, y + dy) not in cage_cells for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            cage_outline.add((x, y))

    def wicker_zone(x: int) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int]]:
        if x <= 8:
            return rgba("cedar", 5), rgba("cedar", 4), rgba("wood", 2)
        if x <= 14:
            return rgba("cedar", 6), rgba("cedar", 5), rgba("cedar", 2)
        if x <= 18:
            return rgba("cedar", 4), rgba("cedar", 3), rgba("wood", 2)
        if x <= 21:
            return rgba("cedar", 3), rgba("cedar", 2), rgba("wood", 1)
        return rgba("cedar", 2), rgba("wood", 3), rgba("wood", 0)

    def hoop_color(x: int, is_upper: bool) -> tuple[int, int, int, int]:
        # Vertical lashing ticks every 5 px across the thick willow hoops
        if x in (9, 14, 19, 22):
            return rgba("cedar", 6 if x <= 14 else 4) if is_upper else rgba("wood", 2 if x <= 19 else 1)
        if is_upper:
            if x <= 8:
                return rgba("cedar", 5)
            if x <= 14:
                return rgba("cedar", 6)
            if x <= 19:
                return rgba("floorwood", 5)
            if x <= 22:
                return rgba("floorwood", 4)
            return rgba("floorwood", 2)
        else:
            if x <= 8:
                return rgba("floorwood", 3)
            if x <= 14:
                return rgba("floorwood", 4)
            if x <= 19:
                return rgba("floorwood", 3)
            if x <= 22:
                return rgba("floorwood", 1)
            return rgba("floorwood", 0)

    for (x, y), yl in cage_cells.items():
        if (x, y) in cage_outline:
            put(img, x, y, rgba("wood", 0))
            continue

        if yl in (1, 7, 13):
            put(img, x, y, hoop_color(x, True))
        elif yl in (2, 8, 14):
            put(img, x, y, hoop_color(x, False))
        else:
            # Crisp staggered over-under basketweave pattern
            hi, mid, crev = wicker_zone(x)
            wx = x - 6
            block = ((wx // 2) + yl) % 2
            pos = wx % 2
            if block == 0:
                put(img, x, y, hi if pos == 0 else mid)
            else:
                put(img, x, y, crev if pos == 0 else mid)

    # 4. Broken gap in the front middle willow hoop revealing dark vessel & chipped blue glaze
    # Broken hoop ends at x=13 and x=18 (yl=7..8)
    for yl in (7, 8):
        put(img, 13, y_base + yl + perspective_drop(13), rgba("wood", 0))
        put(img, 12, y_base + yl + perspective_drop(12), rgba("cedar", 6 if yl == 7 else 4))
        put(img, 18, y_base + yl + perspective_drop(18), rgba("wood", 0))
        put(img, 19, y_base + yl + perspective_drop(19), rgba("floorwood", 4 if yl == 7 else 2))

    # Exposed vessel window at x=14..17, yl=6..9 (screen y=21..24)
    gap_window = {
        (14, 6): ("glass", 0),
        (15, 6): ("glass", 0),
        (16, 6): ("kuro", 0),
        (17, 6): ("kuro", 0),
        (14, 7): ("glass", 5),
        (15, 7): ("glass", 6),
        (16, 7): ("glass", 4),
        (17, 7): ("soil", 3),
        (14, 8): ("glass", 4),
        (15, 8): ("glass", 3),
        (16, 8): ("soil", 2),
        (17, 8): ("soil", 1),
        (14, 9): ("wood", 0),
        (15, 9): ("glass", 1),
        (16, 9): ("kuro", 1),
        (17, 9): ("wood", 0),
    }
    for (gx, gyl), (gramp, gidx) in gap_window.items():
        gy = y_base + gyl + perspective_drop(gx)
        put(img, gx, gy, rgba(gramp, gidx))

    # 5. Braided rope handle arching cleanly above mouth and knotted to sides of top willow hoop
    rope_core = [
        # Top arch (y=2..3) leaving open air at y=4..5 above the jug mouth (y=6)
        (12, 2), (13, 2), (14, 2), (15, 2), (16, 2), (17, 2), (18, 2), (19, 2),
        (10, 3), (11, 3), (12, 3),
        (19, 3), (20, 3), (21, 3),
        # Left rising rope arm
        (9, 4), (10, 4),
        (8, 5), (9, 5),
        (7, 6), (8, 6),
        (7, 7),
        (6, 8), (7, 8),
        (6, 9), (7, 9),
        (6, 10), (7, 10),
        (6, 11), (7, 11),
        (6, 12), (7, 12),
        # Right descending rope arm
        (21, 4), (22, 4),
        (22, 5), (23, 5),
        (23, 6), (24, 6),
        (24, 7),
        (24, 8), (25, 8),
        (24, 9), (25, 9),
        (24, 10), (25, 10),
        (24, 11), (25, 11),
        (24, 12), (25, 12),
        # Left & right rope tie knots anchored onto top willow hoop ears (y=13..15)
        (6, 13), (7, 13), (8, 13),
        (6, 14), (7, 14), (8, 14),
        (7, 15),
        (23, 13), (24, 13), (25, 13),
        (23, 14), (24, 14), (25, 14),
        (24, 15),
    ]
    rope_set = set(rope_core)

    # Dark straw[0] 4-neighbor outline around the rope handle
    for rx, ry in rope_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ox, oy = rx + dx, ry + dy
            if (ox, oy) not in rope_set:
                put(img, ox, oy, rgba("straw", 0))

    # Braided rope texture (alternating diagonal twist highlights and grooves)
    for rx, ry in rope_set:
        twist = (rx + ry) % 2
        if ry >= 13:
            # Wrapped tie knots on left and right ears
            if rx < 16:
                shade = 5 if ry == 13 else (3 if twist == 0 else 4)
            else:
                shade = 4 if ry == 13 else (2 if twist == 0 else 3)
        elif ry <= 3:
            # Top lit arch of rope handle
            if rx <= 16:
                shade = 5 if twist == 0 else 3
            else:
                shade = 4 if twist == 0 else 2
        elif rx < 16:
            # Left lit arm of rope
            shade = 5 if (rx == 6 or twist == 0) else 3
        else:
            # Right shaded arm of rope
            shade = 3 if twist == 0 else 1
        put(img, rx, ry, rgba("straw", shade))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-worn-giant-kneepad", (32, 16), draw_worn_giant_kneepad()),
        ("fa-dungeon-supply-cocoon", (32, 32), draw_dungeon_supply_cocoon()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        image.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()