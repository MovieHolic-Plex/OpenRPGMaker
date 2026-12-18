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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in C.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_sea_bottle(img, cx, y_top, water_y, y_bot=25):
    teal = C["teal"]
    glint = C["coolwhite"][5]

    # 3/4 open mouth rim (3px deep oval showing hollow dark bore)
    put(img, cx - 2, y_top, teal[0])
    put(img, cx - 1, y_top, teal[4])
    put(img, cx, y_top, teal[4])
    put(img, cx + 1, y_top, teal[3])
    put(img, cx + 2, y_top, teal[0])

    put(img, cx - 3, y_top + 1, teal[0])
    put(img, cx - 2, y_top + 1, teal[5])
    put(img, cx - 1, y_top + 1, teal[0])
    put(img, cx, y_top + 1, teal[0])
    put(img, cx + 1, y_top + 1, teal[1])
    put(img, cx + 2, y_top + 1, teal[3])
    put(img, cx + 3, y_top + 1, teal[0])

    put(img, cx - 3, y_top + 2, teal[0])
    put(img, cx - 2, y_top + 2, teal[4])
    put(img, cx - 1, y_top + 2, glint)
    put(img, cx, y_top + 2, teal[5])
    put(img, cx + 1, y_top + 2, teal[4])
    put(img, cx + 2, y_top + 2, teal[2])
    put(img, cx + 3, y_top + 2, teal[0])

    # Open neck shaft (3 rows, 5px wide, well clear above front rail)
    for dy in range(3, 6):
        y = y_top + dy
        put(img, cx - 2, y, teal[0])
        put(img, cx - 1, y, teal[5] if dy == 3 else teal[4])
        put(img, cx, y, teal[3])
        put(img, cx + 1, y, teal[2])
        put(img, cx + 2, y, teal[0])

    # 3/4 top-lit rounded glass shoulder widening 5 -> 7 -> 9 px
    ys1 = y_top + 6
    put(img, cx - 3, ys1, teal[0])
    put(img, cx - 2, ys1, teal[5])
    put(img, cx - 1, ys1, glint)
    put(img, cx, ys1, teal[4])
    put(img, cx + 1, ys1, teal[3])
    put(img, cx + 2, ys1, teal[2])
    put(img, cx + 3, ys1, teal[0])

    ys2 = y_top + 7
    put(img, cx - 4, ys2, teal[0])
    put(img, cx - 3, ys2, teal[4])
    put(img, cx - 2, ys2, glint)
    put(img, cx - 1, ys2, teal[5])
    put(img, cx, ys2, teal[4])
    put(img, cx + 1, ys2, teal[3])
    put(img, cx + 2, ys2, teal[2])
    put(img, cx + 3, ys2, teal[1])
    put(img, cx + 4, ys2, teal[0])

    # Cylindrical sea-green glass body with tuned water meniscus inside
    for y in range(y_top + 8, y_bot + 1):
        put(img, cx - 4, y, teal[0])
        put(img, cx + 4, y, teal[0])
        if y < water_y:
            put(img, cx - 3, y, teal[3])
            put(img, cx - 2, y, teal[5])
            put(img, cx - 1, y, teal[3])
            put(img, cx, y, teal[2])
            put(img, cx + 1, y, teal[2])
            put(img, cx + 2, y, teal[1])
            put(img, cx + 3, y, teal[1])
        elif y == water_y:
            put(img, cx - 3, y, teal[4])
            put(img, cx - 2, y, glint)
            put(img, cx - 1, y, teal[5])
            put(img, cx, y, teal[4])
            put(img, cx + 1, y, teal[3])
            put(img, cx + 2, y, teal[2])
            put(img, cx + 3, y, teal[1])
        else:
            put(img, cx - 3, y, teal[2])
            put(img, cx - 2, y, teal[4])
            put(img, cx - 1, y, teal[3])
            put(img, cx, y, teal[2])
            put(img, cx + 1, y, teal[1])
            put(img, cx + 2, y, teal[1])
            put(img, cx + 3, y, teal[1])


def make_sailors_bottle_harp():
    # 48x32: Four sea-green bottles step down in height across a low oak cradle,
    # with their open necks clear above the thick front rail.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = C["wood"]
    yellow = C["yellow"]
    sh_dark = C["asphalt"][0]
    sh_soft = C["pavement"][0]

    # Soft opaque contact shadow under cradle and feet
    hline(img, 3, 44, 30, sh_soft)
    hline(img, 2, 8, 30, sh_dark)
    hline(img, 39, 45, 30, sh_dark)
    hline(img, 2, 45, 29, sh_dark)
    put(img, 1, 29, sh_soft)
    put(img, 46, 29, sh_soft)

    # Low oak cradle back rail (3/4 top plane + inner shaded trough behind bottles)
    hline(img, 4, 42, 13, wood[0])
    hline(img, 4, 24, 14, wood[5])
    hline(img, 25, 42, 14, wood[4])
    hline(img, 4, 24, 15, wood[4])
    hline(img, 25, 42, 15, wood[3])
    rect(img, 4, 16, 42, 25, wood[1])

    # Left oak cheek post (x = 1..3, back-to-front 3/4 top plane y=12..17)
    hline(img, 2, 3, 12, wood[0])
    for y in range(13, 17):
        put(img, 1, y, wood[0])
        put(img, 2, y, wood[6])
        put(img, 3, y, wood[5])
        put(img, 4, y, wood[0])
    for y in range(17, 29):
        put(img, 1, y, wood[0])
        put(img, 2, y, wood[5])
        put(img, 3, y, wood[4])

    # Right oak cheek post (x = 43..45, back-to-front 3/4 top plane y=12..17)
    hline(img, 43, 44, 12, wood[0])
    for y in range(13, 17):
        put(img, 42, y, wood[0])
        put(img, 43, y, wood[5])
        put(img, 44, y, wood[4])
        put(img, 45, y, wood[0])
    for y in range(17, 29):
        put(img, 43, y, wood[3])
        put(img, 44, y, wood[1])
        put(img, 45, y, wood[0])

    # Four sea-green bottles stepping cleanly down in height (y_top = 1, 3, 5, 7)
    # Thick front rail begins at y = 17, keeping all four open necks & shoulders clear above it
    bottles = [
        (8, 1, 11),
        (18, 3, 13),
        (28, 5, 15),
        (38, 7, 16),
    ]
    for cx, y_top, water_y in bottles:
        draw_sea_bottle(img, cx, y_top, water_y, y_bot=25)

    # Oak divider slats between bottle bays (x = 13, 23, 33)
    for dx in (13, 23, 33):
        put(img, dx, 13, wood[0])
        put(img, dx, 14, wood[5])
        put(img, dx, 15, wood[3])
        put(img, dx, 16, wood[2])
        put(img, dx, 24, wood[3])
        put(img, dx, 25, wood[2])

    # Thick oak front rail: 3px deep 3/4 top plane (y = 17..19) + 4px chunky front face (y = 20..23)
    hline(img, 4, 42, 17, wood[0])
    put(img, 2, 17, wood[6])
    put(img, 3, 17, wood[6])
    put(img, 43, 17, wood[5])
    put(img, 44, 17, wood[4])

    hline(img, 2, 26, 18, wood[6])
    hline(img, 27, 44, 18, wood[5])
    put(img, 11, 18, wood[5])
    put(img, 22, 18, wood[5])
    put(img, 35, 18, wood[4])

    hline(img, 2, 19, 19, wood[6])
    hline(img, 20, 36, 19, wood[5])
    hline(img, 37, 44, 19, wood[4])

    # Front face of thick oak rail (y = 20..22) with oak grain & brass tacks
    hline(img, 2, 29, 20, wood[4])
    hline(img, 30, 43, 20, wood[3])
    put(img, 44, 20, wood[1])
    hline(img, 6, 12, 20, wood[5])
    hline(img, 20, 25, 20, wood[5])

    hline(img, 2, 24, 21, wood[4])
    hline(img, 25, 43, 21, wood[3])
    put(img, 44, 21, wood[1])
    hline(img, 14, 18, 21, wood[3])
    hline(img, 31, 37, 21, wood[2])

    hline(img, 2, 19, 22, wood[3])
    hline(img, 20, 43, 22, wood[2])
    put(img, 44, 22, wood[1])

    # Brass shipwright pins along the thick front rail
    for px in (3, 13, 23, 33, 43):
        put(img, px, 21, yellow[4] if px < 30 else yellow[3])
        put(img, px, 22, yellow[1])

    # Bottom edge of thick front rail (leaving y=24..25 open cradle slot showing bottle bases)
    hline(img, 4, 42, 23, wood[0])

    # Low cradle base runner & corner block feet (y = 26..29)
    hline(img, 2, 27, 26, wood[5])
    hline(img, 28, 43, 26, wood[4])
    put(img, 44, 26, wood[2])

    hline(img, 2, 24, 27, wood[4])
    hline(img, 25, 43, 27, wood[3])
    put(img, 44, 27, wood[1])
    hline(img, 9, 15, 27, wood[3])
    hline(img, 30, 36, 27, wood[2])

    # Center underside outline + stepped corner feet
    hline(img, 8, 38, 28, wood[0])
    hline(img, 2, 6, 28, wood[3])
    put(img, 7, 28, wood[0])
    put(img, 39, 28, wood[0])
    hline(img, 40, 43, 28, wood[2])
    put(img, 44, 28, wood[1])

    hline(img, 1, 7, 29, wood[0])
    hline(img, 39, 45, 29, wood[0])

    return img


def make_cabin_corner_cupboard():
    # 32x48: A wedge-shaped stern cupboard stands on a broad heel, with a curved
    # gold crest above two open shelves and a bowed blue drawer.
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = C["wood"]
    dwood = C["darkwood"]
    gold = C["yellow"]
    blue = C["blue"]
    sh_dark = C["asphalt"][0]
    sh_soft = C["pavement"][0]

    # Soft opaque contact shadow under broad heel
    hline(img, 4, 27, 46, sh_dark)
    put(img, 3, 46, sh_soft)
    put(img, 28, 46, sh_soft)
    put(img, 2, 45, sh_soft)
    put(img, 29, 45, sh_soft)

    # 1. Triangular wedge-shaped 3/4 top plane (y = 2..11, rear corner apex at x=15..16, y=2)
    wedge_spans = {
        2: (15, 16),
        3: (14, 17),
        4: (13, 18),
        5: (11, 20),
        6: (10, 21),
        7: (9, 22),
        8: (7, 24),
        9: (6, 25),
        10: (5, 26),
        11: (4, 27),
    }
    for y, (lx, rx) in wedge_spans.items():
        if y == 2:
            hline(img, lx, rx, y, wood[0])
            continue
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                put(img, x, y, wood[0])
            elif x <= lx + 2:
                put(img, x, y, wood[6])
            elif x == 15:
                put(img, x, y, wood[4])
            elif x < 15:
                put(img, x, y, wood[4] if (y in (6, 9) and x % 3 == 0) else wood[5])
            else:
                put(img, x, y, wood[3] if (y in (7, 10) and x % 3 == 1) else wood[4])

    # Front brow of splayed left & right corner cheeks (y = 12..39)
    put(img, 4, 12, wood[0])
    put(img, 5, 12, wood[6])
    put(img, 6, 12, wood[6])
    put(img, 25, 12, wood[5])
    put(img, 26, 12, wood[4])
    put(img, 27, 12, wood[0])

    for y in range(13, 40):
        # Left splayed corner stile (lit by top-left light)
        put(img, 4, y, wood[0])
        put(img, 5, y, wood[4] if y in (19, 27, 35) else wood[5])
        put(img, 6, y, wood[4])
        # Right splayed corner stile (shaded on right)
        put(img, 25, y, wood[3])
        put(img, 26, y, wood[1] if y in (20, 28, 36) else wood[2])
        put(img, 27, y, wood[0])

    # 2. Two open shelves (x = 7..24) showing recessed interior V-corner wedge walls & flat top shelf planes
    # Upper open shelf interior (y = 13..19)
    for y in range(13, 20):
        for x in range(7, 25):
            if x == 15:
                put(img, x, y, dwood[0])
            elif x < 15:
                put(img, x, y, dwood[1] if x < 10 else dwood[2])
            else:
                put(img, x, y, dwood[3] if x < 22 else dwood[2])

    # Upper open shelf visible 3/4 top plane (y = 20..21) + front rail (y = 22)
    hline(img, 7, 14, 20, wood[3])
    hline(img, 15, 22, 20, wood[4])
    hline(img, 23, 24, 20, wood[3])

    hline(img, 7, 9, 21, wood[4])
    hline(img, 10, 21, 21, wood[5])
    hline(img, 22, 24, 21, wood[4])

    hline(img, 7, 18, 22, wood[4])
    hline(img, 19, 24, 22, wood[3])

    # Lower open shelf interior (y = 23..27)
    hline(img, 7, 24, 23, dwood[0])
    hline(img, 7, 15, 24, dwood[1])
    hline(img, 16, 24, 24, dwood[2])
    for y in range(25, 28):
        for x in range(7, 25):
            if x == 15:
                put(img, x, y, dwood[0])
            elif x < 15:
                put(img, x, y, dwood[1] if x < 10 else dwood[2])
            else:
                put(img, x, y, dwood[3] if x < 22 else dwood[2])

    # Lower open shelf visible 3/4 top plane (y = 28..29) + front frame rail (y = 30)
    hline(img, 7, 14, 28, wood[3])
    hline(img, 15, 22, 28, wood[4])
    hline(img, 23, 24, 28, wood[3])

    hline(img, 7, 9, 29, wood[4])
    hline(img, 10, 21, 29, wood[5])
    hline(img, 22, 24, 29, wood[4])

    hline(img, 7, 18, 30, wood[4])
    hline(img, 19, 24, 30, wood[3])

    # 3. Curved gold crest crowning the brow above the two open shelves (x = 6..25, y = 7..15)
    for x in range(6, 26):
        dx = min(abs(x - 15), abs(x - 16))
        if dx <= 1:
            top_y, bot_y = 7, 13
        elif dx <= 3:
            top_y, bot_y = 8, 13
        elif dx <= 5:
            top_y, bot_y = 9, 14
        elif dx <= 7:
            top_y, bot_y = 10, 15
        else:
            top_y, bot_y = 11, 14

        # Cast shadow under the curved gold crest onto the upper shelf alcove
        if 7 <= x <= 24:
            put(img, x, bot_y + 1, dwood[0])
            if bot_y + 2 <= 18:
                put(img, x, bot_y + 2, dwood[1])

        for y in range(top_y, bot_y + 1):
            if y == top_y or y == bot_y or x in (6, 25):
                put(img, x, y, gold[0])
            elif y == top_y + 1:
                put(img, x, y, gold[5] if x <= 18 else gold[4])
            else:
                if x <= 11:
                    put(img, x, y, gold[4])
                elif x <= 14:
                    put(img, x, y, gold[5])
                elif x <= 17:
                    put(img, x, y, gold[4])
                elif x <= 21:
                    put(img, x, y, gold[3])
                else:
                    put(img, x, y, gold[2])

    # Carved sunburst shell relief in the center of the gold crest
    put(img, 15, 9, gold[5])
    put(img, 16, 9, gold[5])
    put(img, 14, 10, gold[3])
    put(img, 15, 10, gold[5])
    put(img, 16, 10, gold[4])
    put(img, 17, 10, gold[2])
    put(img, 13, 11, gold[5])
    put(img, 15, 11, gold[2])
    put(img, 16, 11, gold[2])
    put(img, 18, 11, gold[4])
    put(img, 8, 12, gold[5])
    put(img, 23, 12, gold[1])

    # 4. Broad heel base (x = 2..29, y = 39..45) drawn before the overhanging bowed drawer bottom
    hline(img, 2, 4, 39, wood[0])
    hline(img, 5, 26, 39, wood[2])
    hline(img, 27, 29, 39, wood[0])

    # Visible 3/4 stepped top ledge of the broad heel (y = 40..41)
    put(img, 2, 40, wood[0])
    hline(img, 3, 11, 40, wood[6])
    hline(img, 12, 20, 40, wood[4])
    hline(img, 21, 28, 40, wood[4])
    put(img, 29, 40, wood[0])

    put(img, 2, 41, wood[0])
    hline(img, 3, 15, 41, wood[5])
    hline(img, 16, 25, 41, wood[4])
    hline(img, 26, 28, 41, wood[3])
    put(img, 29, 41, wood[0])

    # Heavy front timber face of the broad heel (y = 42..44) + grounded bottom edge (y = 45)
    for y in range(42, 45):
        put(img, 2, y, wood[0])
        hline(img, 3, 5, y, wood[4])
        hline(img, 6, 18, y, wood[3])
        hline(img, 19, 25, y, wood[2])
        hline(img, 26, 28, y, wood[1])
        put(img, 29, y, wood[0])

    hline(img, 7, 14, 42, wood[4])
    hline(img, 12, 20, 44, wood[2])
    put(img, 6, 43, wood[1])
    put(img, 25, 43, wood[1])
    put(img, 2, 44, wood[0])
    put(img, 29, 44, wood[0])
    hline(img, 3, 28, 45, wood[0])

    # 5. Bowed blue drawer (x = 7..24, bulging forward with crescent top plane & curved bottom edge)
    hline(img, 7, 24, 31, blue[0])
    for x in range(7, 25):
        if x in (7, 8, 23, 24):
            bow = 0
        elif x in (9, 10, 11, 20, 21, 22):
            bow = 1
        else:
            bow = 2

        bot_y = 37 + bow
        if x in (7, 24):
            vline(img, x, 31, bot_y, blue[0])
            continue

        # Crescent protruding 3/4 top lip of the bowed drawer
        top_lip_end = 32 + (1 if bow == 2 else 0)
        for y in range(32, top_lip_end + 1):
            put(img, x, y, blue[5] if x <= 16 else blue[4])

        # Cylindrical shaded front face of the bowed blue drawer
        if x <= 9:
            face_col = blue[3]
        elif x <= 12:
            face_col = blue[5]
        elif x <= 14:
            face_col = blue[4]
        elif x <= 18:
            face_col = blue[3]
        elif x <= 21:
            face_col = blue[2]
        else:
            face_col = blue[1]

        for y in range(top_lip_end + 1, bot_y):
            put(img, x, y, face_col)

        put(img, x, bot_y, blue[0])
        # Subtle shadow cast onto the heel ledge right below the bowed center
        if bow == 2:
            put(img, x, bot_y + 1, wood[1])

    # Brass/gold pull knob centered on the bowed blue drawer
    put(img, 15, 35, gold[5])
    put(img, 16, 35, gold[4])
    put(img, 15, 36, gold[3])
    put(img, 16, 36, gold[1])
    put(img, 17, 36, blue[1])

    return img


def draw_cane_segment(img, x_top, y_top, x_bot, y_bot, width, shades, node_y=None, split_side=None):
    # Draws a thick green cane stalk segment with material outline, cylindrical volume, and node ring
    out_c, sh1, sh2, mid_c, lit_c, hi_c = shades
    steps = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / float(steps)
        xc = int(round(x_top + (x_bot - x_top) * t))
        x0 = xc - width // 2
        x1 = x0 + width - 1
        is_node = (node_y is not None) and (y == node_y)
        is_node_shadow = (node_y is not None) and (y == node_y + 1)

        if y == y_bot:
            hline(img, x0, x1, y, out_c)
            continue

        for x in range(x0, x1 + 1):
            rel = x - x0
            if rel == 0 or rel == width - 1:
                put(img, x, y, out_c)
            elif is_node:
                c = C["moss"][5] if rel <= width // 2 else C["moss"][4]
                put(img, x, y, c)
            elif is_node_shadow:
                put(img, x, y, sh2 if rel <= width // 2 else sh1)
            elif y == y_bot - 1 and 1 <= rel <= width - 2:
                # Subtle pale cut bevel at bottom tip of cane foot
                put(img, x, y, C["cream"][3] if rel <= width // 2 else C["cream"][2])
            else:
                if split_side == "right" and rel == width - 2:
                    put(img, x, y, C["moss"][4])
                elif split_side == "left" and rel == 1:
                    put(img, x, y, C["moss"][5])
                elif rel == 1:
                    put(img, x, y, hi_c)
                elif rel == 2:
                    put(img, x, y, lit_c)
                elif rel == width - 2:
                    put(img, x, y, sh1)
                else:
                    put(img, x, y, mid_c if rel <= width // 2 else sh2)


def make_split_sugarcane_stool():
    # 32x32: Five thick green cane stalks flare below a red rope binding,
    # with their pale cut ends forming one level seat.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = C["foliage"]
    cream = C["cream"]
    red = C["red"]
    sh_dark = C["asphalt"][0]
    sh_soft = C["pavement"][0]

    # 1. Soft opaque contact shadow connecting the 5 splayed cane feet
    hline(img, 7, 24, 26, sh_soft)
    hline(img, 7, 11, 26, sh_dark)
    hline(img, 20, 24, 26, sh_dark)
    hline(img, 4, 27, 27, sh_soft)
    hline(img, 2, 29, 28, sh_soft)
    hline(img, 1, 6, 29, sh_dark)
    hline(img, 25, 30, 29, sh_dark)
    hline(img, 12, 19, 29, sh_soft)
    hline(img, 13, 18, 30, sh_dark)
    put(img, 12, 30, sh_soft)
    put(img, 19, 30, sh_soft)

    back_shades = (fol[0], fol[1], fol[2], fol[2], fol[3], fol[4])
    front_left_shades = (fol[0], fol[2], fol[3], fol[4], fol[5], fol[6])
    front_mid_shades = (fol[0], fol[1], fol[2], fol[3], fol[4], fol[5])
    front_right_shades = (fol[0], fol[1], fol[2], fol[3], fol[4], fol[4])

    # 2. Five thick flared green cane legs below the waist (y = 17..29)
    # Rear 2 flared stalks (A: back-left, B: back-right)
    draw_cane_segment(img, 11, 17, 9, 25, 5, back_shades, node_y=21)
    draw_cane_segment(img, 20, 17, 22, 25, 5, back_shades, node_y=21)

    # Upper bundled stalks converging from the level seat down into the red rope waist (y = 8..16)
    draw_cane_segment(img, 8, 8, 9, 16, 6, front_left_shades, node_y=12, split_side="right")
    draw_cane_segment(img, 23, 8, 22, 16, 6, front_right_shades, node_y=12, split_side="left")
    draw_cane_segment(img, 15, 9, 15, 16, 7, front_mid_shades, node_y=13)

    # Front 3 flared stalks (C: front-left, D: front-right, E: front-center)
    draw_cane_segment(img, 8, 17, 3, 28, 6, front_left_shades, node_y=23, split_side="right")
    draw_cane_segment(img, 23, 17, 27, 28, 6, front_right_shades, node_y=23, split_side="left")
    draw_cane_segment(img, 15, 18, 15, 29, 6, front_mid_shades, node_y=24)

    # 3. Tight red rope binding around the waist (x = 7..24, curving down 1px in front for 3/4 cylinder wrap)
    for x in range(7, 25):
        curve = 1 if 11 <= x <= 20 else 0
        y0 = 14 + curve
        y1 = 18 + curve
        if x in (7, 24):
            vline(img, x, y0, y1, red[0])
            continue

        put(img, x, y0, red[0])
        put(img, x, y1, red[0])

        # 3 twisted horizontal rope coils shaded left-to-right
        if x <= 11:
            c_top, c_mid, c_low = red[5], red[4], red[3]
        elif x <= 18:
            c_top, c_mid, c_low = red[4], red[3], red[2]
        else:
            c_top, c_mid, c_low = red[3], red[2], red[1]

        put(img, x, y0 + 1, c_top if (x % 2 == 0) else c_mid)
        put(img, x, y0 + 2, red[1] if (x % 3 == 0) else c_mid)
        put(img, x, y0 + 3, c_low)

    # Chunky vertical cross-lashing knot at the front center of the red rope binding (x = 14..17, y = 15..19)
    rect(img, 14, 15, 17, 19, red[0])
    put(img, 14, 16, red[5])
    put(img, 15, 15, red[5])
    put(img, 16, 15, red[4])
    put(img, 15, 16, red[4])
    put(img, 16, 16, red[3])
    put(img, 17, 16, red[2])
    put(img, 14, 17, red[4])
    put(img, 15, 17, red[5])
    put(img, 16, 17, red[3])
    put(img, 17, 17, red[1])
    put(img, 15, 18, red[3])
    put(img, 16, 18, red[2])

    # 4. Level seat top plane (y = 2..11, x = 4..27): five pale cut ends flush on one horizontal plane
    # Outer 5-lobed level seat silhouette filled with green rind base first
    seat_rows = {
        2: [(9, 14), (17, 22)],
        3: [(8, 23)],
        4: [(7, 24)],
        5: [(5, 26)],
        6: [(4, 27)],
        7: [(4, 27)],
        8: [(4, 27)],
        9: [(5, 26)],
        10: [(7, 24)],
        11: [(12, 19)],
    }

    seat_mask = set()
    for y, spans in seat_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                seat_mask.add((x, y))

    # Draw outer outline (foliage[0]) and thin green cane rind rim around the level seat
    for x, y in seat_mask:
        is_border = any(
            (x + dx, y + dy) not in seat_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, fol[0])
        else:
            put(img, x, y, fol[4] if (x + y < 22) else fol[2])

    # Five flush pale cut-pith compartments tessellated cleanly across the single level seat plane
    # 1) Back-left cut end (A)
    for y, (x1, x2) in ((3, (9, 14)), (4, (8, 14)), (5, (8, 14))):
        for x in range(x1, x2 + 1):
            put(img, x, y, cream[6] if (x <= 12 and y <= 4) else cream[5])
    put(img, 11, 4, cream[3])

    # 2) Back-right cut end (B)
    for y, (x1, x2) in ((3, (17, 22)), (4, (17, 23)), (5, (17, 23))):
        for x in range(x1, x2 + 1):
            put(img, x, y, cream[5] if (x <= 20 and y <= 4) else cream[4])
    put(img, 20, 4, cream[3])

    # 3) Front-left cut end (C)
    for y, (x1, x2) in ((6, (6, 10)), (7, (5, 10)), (8, (5, 10)), (9, (6, 10))):
        for x in range(x1, x2 + 1):
            put(img, x, y, cream[6] if (x <= 8 and y <= 7) else cream[5])
    put(img, 8, 7, cream[3])

    # 4) Front-right cut end (D)
    for y, (x1, x2) in ((6, (21, 25)), (7, (21, 26)), (8, (21, 26)), (9, (21, 25))):
        for x in range(x1, x2 + 1):
            put(img, x, y, cream[5] if (x <= 23 and y <= 7) else cream[4])
    put(img, 23, 7, cream[3])

    # 5) Front-center cut end (E)
    for y, (x1, x2) in ((7, (12, 19)), (8, (12, 19)), (9, (12, 19)), (10, (12, 19))):
        for x in range(x1, x2 + 1):
            put(img, x, y, cream[6] if (x <= 15 and y <= 8) else cream[5] if x <= 17 else cream[4])
    put(img, 15, 8, cream[3])
    put(img, 16, 8, cream[3])

    # Crisp 1px green split-rind seams separating the 5 flush cut ends on the level seat
    vline(img, 15, 3, 5, fol[3])
    vline(img, 16, 3, 5, fol[2])
    hline(img, 9, 14, 6, fol[3])
    hline(img, 15, 16, 6, fol[2])
    hline(img, 17, 22, 6, fol[2])
    vline(img, 11, 6, 9, fol[3])
    vline(img, 20, 6, 9, fol[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sailors-bottle-harp", (48, 32), make_sailors_bottle_harp()),
        ("fa-cabin-corner-cupboard", (32, 48), make_cabin_corner_cupboard()),
        ("fa-split-sugarcane-stool", (32, 32), make_split_sugarcane_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()