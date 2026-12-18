import math
import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_wharf_sandals():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    cream = PAL["cream"]
    navy = PAL["navy"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Opaque contact shadow beneath squat wicker basket
    hline(img, 7, 24, 28, ink[0])
    hline(img, 6, 25, 29, pave[0])
    hline(img, 8, 23, 29, ink[0])
    hline(img, 10, 21, 30, pave[0])

    # Back half of squat wicker basket mouth & dark interior cavity
    hline(img, 9, 22, 10, straw[0])
    hline(img, 6, 25, 11, straw[0])
    hline(img, 9, 16, 11, straw[4])
    hline(img, 17, 22, 11, straw[3])

    hline(img, 4, 27, 12, straw[0])
    hline(img, 6, 8, 12, straw[4])
    hline(img, 9, 22, 12, wood[0])
    hline(img, 23, 25, 12, straw[2])

    hline(img, 3, 28, 13, straw[0])
    hline(img, 4, 5, 13, straw[4])
    hline(img, 6, 25, 13, wood[0])
    hline(img, 26, 27, 13, straw[2])

    for y in range(14, 20):
        put(img, 3, y, straw[0])
        put(img, 4, y, straw[3])
        hline(img, 5, 26, y, wood[0])
        put(img, 27, y, straw[2])
        put(img, 28, y, straw[0])

    # --- Sandal 1 (Back-center, tallest, warm wood footboard + indigo strap, heel-up) ---
    hline(img, 12, 18, 2, fwood[0])
    put(img, 11, 3, fwood[0])
    hline(img, 12, 15, 3, fwood[5])
    hline(img, 16, 18, 3, fwood[4])
    put(img, 19, 3, fwood[0])

    put(img, 11, 4, fwood[0])
    hline(img, 12, 14, 4, fwood[5])
    hline(img, 15, 17, 4, fwood[4])
    put(img, 18, 4, fwood[3])
    put(img, 19, 4, fwood[0])

    for y in range(5, 17):
        put(img, 11, y, fwood[0])
        put(img, 19, y, fwood[0])
        hline(img, 12, 13, y, fwood[4])
        hline(img, 14, 16, y, fwood[3])
        hline(img, 17, 18, y, fwood[2] if y < 12 else fwood[1])
        if y in (6, 7):
            put(img, 13, y, fwood[3])
            put(img, 15, y, fwood[4])

    # Indigo strap on Sandal 1 (heel-up orientation: arch wings + downward toe thong)
    for px, py in [
        (12, 8), (13, 9), (14, 9), (15, 9), (16, 9), (17, 9), (18, 8),
        (12, 12), (13, 12), (14, 13), (16, 13), (17, 12), (18, 12),
        (14, 14), (16, 14), (14, 15), (16, 15),
    ]:
        put(img, px, py, navy[0])
    put(img, 12, 9, navy[4])
    put(img, 12, 10, navy[3])
    put(img, 12, 11, navy[2])
    put(img, 13, 10, navy[4])
    put(img, 13, 11, navy[3])
    put(img, 14, 10, navy[4])
    put(img, 15, 10, navy[5])
    put(img, 16, 10, navy[3])
    put(img, 14, 11, navy[3])
    put(img, 15, 11, navy[4])
    put(img, 16, 11, navy[2])
    put(img, 14, 12, navy[2])
    put(img, 15, 12, navy[3])
    put(img, 16, 12, navy[1])
    put(img, 17, 10, navy[3])
    put(img, 17, 11, navy[2])
    put(img, 18, 9, navy[3])
    put(img, 18, 10, navy[2])
    put(img, 18, 11, navy[1])
    put(img, 15, 13, navy[3])
    put(img, 15, 14, navy[2])
    put(img, 15, 15, navy[2])

    # --- Sandal 2 (Left-front, leaning slightly left, broad wood + indigo strap, heel-up) ---
    hline(img, 5, 11, 5, fwood[0])
    put(img, 4, 6, fwood[0])
    hline(img, 5, 8, 6, fwood[5])
    hline(img, 9, 11, 6, fwood[4])
    put(img, 12, 6, fwood[0])

    put(img, 4, 7, fwood[0])
    hline(img, 5, 7, 7, fwood[5])
    hline(img, 8, 10, 7, fwood[4])
    put(img, 11, 7, fwood[3])
    put(img, 12, 7, fwood[0])

    for y in range(8, 19):
        xl = 4 if y <= 11 else 5
        xr = 12 if y <= 11 else 13
        put(img, xl, y, fwood[0])
        put(img, xr, y, fwood[0])
        hline(img, xl + 1, xl + 2, y, fwood[4])
        hline(img, xl + 3, xl + 5, y, fwood[3])
        hline(img, xl + 6, xr - 1, y, fwood[2] if y < 15 else fwood[1])
        if y in (8, 9):
            put(img, xl + 1, y, fwood[5])
            put(img, xl + 3, y, fwood[4])

    # Indigo strap on Sandal 2
    for px, py in [
        (6, 11), (7, 12), (8, 12), (9, 12), (10, 12), (11, 12), (12, 11),
        (6, 14), (7, 15), (8, 15), (10, 15), (11, 15), (12, 14),
        (8, 16), (10, 16), (8, 17), (10, 17),
    ]:
        put(img, px, py, navy[0])
    put(img, 6, 12, navy[4])
    put(img, 6, 13, navy[3])
    put(img, 7, 13, navy[4])
    put(img, 7, 14, navy[2])
    put(img, 8, 13, navy[4])
    put(img, 9, 13, navy[5])
    put(img, 10, 13, navy[3])
    put(img, 8, 14, navy[3])
    put(img, 9, 14, navy[4])
    put(img, 10, 14, navy[2])
    put(img, 11, 13, navy[3])
    put(img, 11, 14, navy[1])
    put(img, 12, 12, navy[2])
    put(img, 12, 13, navy[1])
    put(img, 9, 15, navy[3])
    put(img, 9, 16, navy[2])
    put(img, 9, 17, navy[1])

    # --- Sandal 3 (Right-front, turned so its PALE SOLE faces viewer, heel-up) ---
    hline(img, 20, 26, 5, cream[0])
    put(img, 19, 6, cream[0])
    hline(img, 20, 22, 6, cream[6])
    hline(img, 23, 25, 6, cream[5])
    put(img, 26, 6, cream[4])
    put(img, 27, 6, cream[0])

    put(img, 19, 7, cream[0])
    hline(img, 20, 23, 7, cream[5])
    hline(img, 24, 26, 7, cream[4])
    put(img, 27, 7, cream[0])

    for y in range(8, 19):
        xl = 19 if y <= 11 else 18
        xr = 27 if y <= 11 else 26
        put(img, xl, y, cream[0])
        put(img, xr, y, cream[0])
        hline(img, xl + 1, xl + 2, y, cream[4])
        hline(img, xl + 3, xl + 5, y, cream[3])
        hline(img, xl + 6, xr - 1, y, cream[2])

    # Raised wooden cross-cleats on the pale sole + cast cleat shadows
    hline(img, 20, 23, 9, cream[5])
    hline(img, 24, 25, 9, cream[4])
    put(img, 26, 9, cream[3])
    hline(img, 20, 22, 10, cream[4])
    hline(img, 23, 25, 10, cream[3])
    put(img, 26, 10, cream[2])
    hline(img, 20, 26, 11, cream[1])

    hline(img, 19, 22, 14, cream[5])
    hline(img, 23, 24, 14, cream[4])
    put(img, 25, 14, cream[3])
    hline(img, 19, 21, 15, cream[4])
    hline(img, 22, 24, 15, cream[3])
    put(img, 25, 15, cream[2])
    hline(img, 19, 25, 16, cream[1])

    # Indigo strap tie-knots on pale sole & indigo strap peeking around sandal sides
    put(img, 20, 12, navy[3])
    put(img, 20, 13, navy[1])
    put(img, 24, 12, navy[2])
    put(img, 24, 13, navy[0])

    put(img, 17, 11, navy[0])
    put(img, 16, 12, navy[0])
    put(img, 17, 12, navy[4])
    put(img, 16, 13, navy[0])
    put(img, 17, 13, navy[2])
    put(img, 17, 14, navy[0])

    put(img, 27, 11, navy[0])
    put(img, 27, 12, navy[2])
    put(img, 28, 12, navy[0])
    put(img, 27, 13, navy[1])
    put(img, 28, 13, navy[0])
    put(img, 27, 14, navy[0])

    # --- Squat Wicker Basket Front Rim & Woven Belly (drawn over lower ends of sandals) ---
    def rim_y(x):
        if x in (3, 28):
            return 15
        if x in (4, 5, 26, 27):
            return 16
        if x in (6, 7, 8, 23, 24, 25):
            return 17
        return 18

    def basket_x_bounds(y):
        if y <= 23:
            return 3, 28
        if y <= 25:
            return 4, 27
        if y == 26:
            return 5, 26
        if y == 27:
            return 6, 25
        return 8, 23

    for y in range(15, 29):
        xl, xr = basket_x_bounds(y)
        for x in range(xl, xr + 1):
            ry = rim_y(x)
            if y < ry:
                continue
            is_outline = (
                x == xl
                or x == xr
                or y == 28
                or y == ry
                or (y == 27 and x in (6, 7, 24, 25))
            )
            if is_outline:
                put(img, x, y, straw[0])
            elif y in (ry + 1, ry + 2):
                twist = 1 if (x + y) % 3 == 0 else 0
                if x < 13:
                    idx = 5 - twist
                elif x <= 20:
                    idx = 4 - twist
                else:
                    idx = 3 - twist
                put(img, x, y, straw[idx])
            elif y == ry + 3:
                put(img, x, y, straw[1] if x < 23 else straw[0])
            else:
                row_band = (y - 19) // 2
                phase = (x + (row_band % 2) * 2) % 4
                if x < 12 and y < 25:
                    base = 4
                elif x < 19 and y < 26:
                    base = 3
                elif x < 24 and y < 27:
                    base = 2
                else:
                    base = 1
                if phase == 0:
                    idx = max(1, base - 1)
                elif (y - 19) % 2 == 1:
                    idx = base
                else:
                    idx = min(5, base + (1 if phase in (1, 2) and base >= 3 else 0))
                put(img, x, y, straw[idx])

    # Small woven wicker side ear-handles
    for hy in range(17, 22):
        put(img, 2, hy, straw[0])
        put(img, 29, hy, straw[0])
    put(img, 3, 17, straw[0])
    put(img, 3, 18, straw[5])
    put(img, 3, 19, straw[4])
    put(img, 3, 20, straw[3])
    put(img, 3, 21, straw[0])
    put(img, 28, 17, straw[0])
    put(img, 28, 18, straw[3])
    put(img, 28, 19, straw[2])
    put(img, 28, 20, straw[1])
    put(img, 28, 21, straw[0])

    return img


def draw_rolled_cork_mat():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    navy = PAL["navy"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Opaque contact shadow under half-unrolled mat
    put(img, 3, 14, pave[0])
    hline(img, 4, 29, 14, ink[0])
    put(img, 30, 14, pave[0])
    put(img, 30, 13, pave[0])

    # --- Flat unrolled half (right side, x=11..29, y=5..13) ---
    hline(img, 11, 28, 5, cedar[0])
    vline(img, 29, 6, 13, cedar[0])
    hline(img, 11, 29, 13, cedar[0])

    # Top plane of flat unrolled cork sheet (y=6..10)
    hline(img, 11, 28, 6, cedar[5])
    fill_rect(img, 11, 7, 28, 9, cedar[4])
    hline(img, 11, 28, 10, cedar[5])
    for hx in (15, 16, 19, 20, 27):
        put(img, hx, 10, cedar[6])

    # Cork granule speckles on flat top plane
    for px, py in [(15, 7), (18, 8), (20, 7), (22, 9), (26, 7), (27, 8)]:
        put(img, px, py, cedar[5])
    for px, py in [(16, 6), (21, 6), (26, 6)]:
        put(img, px, py, cedar[6])
    for px, py in [(14, 8), (17, 7), (19, 9), (21, 8), (27, 9), (28, 7)]:
        put(img, px, py, cedar[3])

    # Cast shadow from the chunky roll onto adjacent flat cork top
    fill_rect(img, 11, 6, 12, 10, cedar[2])
    vline(img, 13, 6, 10, cedar[3])
    put(img, 13, 8, cedar[2])
    put(img, 13, 9, cedar[2])

    # Thick front cork face of unrolled half (y=11..12)
    hline(img, 11, 28, 11, cedar[3])
    hline(img, 11, 28, 12, cedar[2])
    for px in (14, 18, 21, 27):
        put(img, px, 11, cedar[2])
    for px in (13, 16, 20, 28):
        put(img, px, 12, cedar[1])

    # One dark blue binding stripe crossing the flat end (x=23..25, wrapping front thickness)
    hline(img, 23, 25, 5, navy[0])
    hline(img, 23, 25, 13, navy[0])
    for y in range(6, 10):
        put(img, 23, y, navy[4])
        put(img, 24, y, navy[3] if y != 8 else navy[2])
        put(img, 25, y, navy[1])
    put(img, 23, 10, navy[5])
    put(img, 24, 10, navy[4])
    put(img, 25, 10, navy[2])
    put(img, 23, 11, navy[2])
    put(img, 24, 11, navy[2])
    put(img, 25, 11, navy[1])
    put(img, 23, 12, navy[1])
    put(img, 24, 12, navy[1])
    put(img, 25, 12, navy[0])

    # --- Rolled half with receding 3/4 cylinder top & chunky spiral at the side (x=1..11, y=1..13) ---
    cmap = {
        "O": cedar[0],
        "D": cedar[1],
        "S": cedar[2],
        "M": cedar[3],
        "L": cedar[4],
        "H": cedar[5],
        "W": cedar[6],
    }
    roll_grid = [
        (1, "..OOOOOOO.."),
        (2, ".OWWWWHHLO."),
        (3, "OWWWHHHLMSO"),
        (4, "OHHHLLLMSSO"),
        (5, "OHSSSSDDDSO"),
        (6, "OHHHHLLLMSS"),
        (7, "OHDDDOODMSO"),
        (8, "OHOHHLHOMSO"),
        (9, "OLOHDOOOMSO"),
        (10, "OLOLLLLLMOS"),
        (11, ".OMOOOOODMM"),
        (12, "..OSMLMMMSM"),
        (13, "...OOOOOOOO"),
    ]
    for y, row_str in roll_grid:
        for idx, ch in enumerate(row_str):
            x = 1 + idx
            if ch != ".":
                put(img, x, y, cmap[ch])
    put(img, 11, 6, cedar[0])
    put(img, 7, 3, cedar[4])
    put(img, 3, 4, cedar[6])

    return img


def draw_apricot_cargo():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Opaque contact shadow beneath square willow basket
    hline(img, 5, 26, 28, ink[0])
    hline(img, 5, 26, 29, pave[0])
    hline(img, 7, 24, 29, ink[0])
    hline(img, 8, 23, 30, pave[0])

    # Rear half of split lid / back square rim & dark basket interior
    hline(img, 6, 25, 4, soil[0])
    put(img, 5, 5, soil[0])
    hline(img, 6, 17, 5, soil[5])
    hline(img, 18, 25, 5, soil[4])
    put(img, 26, 5, soil[0])

    put(img, 4, 6, soil[0])
    hline(img, 5, 16, 6, soil[4])
    hline(img, 17, 26, 6, soil[3])
    put(img, 27, 6, soil[0])

    fill_rect(img, 5, 7, 26, 14, soil[0])
    fill_rect(img, 6, 5, 25, 14, orange[1])

    # Plump 7x6 golden apricot stamp with cleft crease and top-left golden glint
    apricot_map = {
        "O": orange[0],
        "A": orange[1],
        "B": orange[2],
        "C": orange[3],
        "F": orange[4],
        "G": orange[5],
        "Y": yellow[4],
        "W": yellow[5],
    }
    apricot_stamp = [
        ".OOOOO.",
        "OYWGCFO",
        "OGYCFCO",
        "OFFFCBO",
        "OCCBBAO",
        ".OOAAO.",
    ]

    def stamp_apricot(ox, oy):
        for dy, row_str in enumerate(apricot_stamp):
            for dx, ch in enumerate(row_str):
                if ch != ".":
                    put(img, ox + dx, oy + dy, apricot_map[ch])

    # Back-to-front mound of bulging golden apricots
    apricot_positions = [
        (8, 2), (16, 2), (12, 2),
        (5, 4), (20, 4),
        (8, 5), (16, 5), (12, 6),
        (4, 7), (21, 7),
        (6, 9), (19, 9), (10, 8), (15, 8),
        (5, 10), (20, 10), (9, 10), (16, 10), (12, 10),
    ]
    for ax, ay in apricot_positions:
        stamp_apricot(ax, ay)

    # Receding left and right square willow basket side rims containing the fruit mound
    for y in range(7, 14):
        put(img, 4, y, soil[0])
        put(img, 5, y, soil[5] if y % 2 == 0 else soil[4])
        put(img, 26, y, soil[3] if y % 2 == 0 else soil[2])
        put(img, 27, y, soil[0])

    # --- Square Willow Shipping Basket Front Face (bulging slightly at mid-height) ---
    def body_bounds(y):
        if y <= 16:
            return 4, 27
        if y <= 23:
            return 3, 28
        if y <= 26:
            return 4, 27
        if y == 27:
            return 5, 26
        return 6, 25

    for y in range(14, 29):
        xl, xr = body_bounds(y)
        for x in range(xl, xr + 1):
            if y == 14 or y == 28 or x == xl or x == xr:
                put(img, x, y, soil[0])
            elif y == 15:
                twist = 1 if x % 3 == 0 else 0
                base = 5 if x < 14 else (4 if x < 22 else 3)
                put(img, x, y, soil[base - twist])
            else:
                if x <= xl + 2:
                    put(img, x, y, soil[5] if (x + y) % 2 == 0 else soil[4])
                elif x >= xr - 2:
                    put(img, x, y, soil[2] if (x + y) % 2 == 0 else soil[1])
                else:
                    stake = ((x + (y // 2) * 2) % 5 == 0)
                    if y % 2 == 0:
                        rod = 4 if x < 14 else (3 if x < 22 else 2)
                        put(img, x, y, soil[max(1, rod - 1)] if stake else soil[rod])
                    else:
                        groove = 2 if x < 18 else 1
                        put(img, x, y, soil[min(4, groove + 2)] if stake else soil[groove])

    # --- Split Lid Folded Down Like a Flap Across the Near Side (x=5..26, y=16..22) ---
    # Drop shadow cast by the folded-down flap onto lower & right willow basket weave
    hline(img, 6, 26, 23, soil[0])
    hline(img, 7, 26, 24, soil[1])
    vline(img, 27, 17, 23, soil[1])

    # Flap outer outline & rounded bottom corners
    vline(img, 5, 16, 21, soil[0])
    vline(img, 26, 16, 21, soil[0])
    hline(img, 6, 25, 22, soil[0])
    put(img, 5, 22, soil[1])
    put(img, 26, 22, soil[0])

    # Braided perimeter frame of the folded-down lid flap
    hline(img, 6, 16, 16, soil[2])
    hline(img, 17, 25, 16, soil[1])
    vline(img, 6, 17, 21, soil[5])
    vline(img, 25, 17, 21, soil[3])
    hline(img, 6, 14, 21, soil[5])
    hline(img, 15, 21, 21, soil[4])
    hline(img, 22, 25, 21, soil[3])

    # Vertical woven willow slats inside the folded-down lid flap (contrasts horizontal basket ribs)
    for y in range(17, 21):
        for x in range(7, 25):
            if y == 19 and x % 2 == 1:
                idx = 3 if x < 17 else 2
            else:
                if x % 2 == 0:
                    idx = 5 if x < 13 else (4 if x < 20 else 3)
                else:
                    idx = 3 if x < 16 else 2
            put(img, x, y, soil[idx])

    # Three twisted-willow hinge loops along front rim (y=14..16)
    for hx in (8, 15, 22):
        put(img, hx, 14, soil[0])
        put(img, hx + 1, 14, soil[0])
        put(img, hx, 15, soil[5])
        put(img, hx + 1, 15, soil[2])
        put(img, hx, 16, soil[4])
        put(img, hx + 1, 16, soil[0])

    # Woven clasp/eyelet loop hanging from the bottom center of the folded-down lid flap
    put(img, 14, 22, soil[0])
    put(img, 15, 22, soil[1])
    put(img, 16, 22, soil[0])
    put(img, 17, 22, soil[0])
    put(img, 14, 23, soil[0])
    put(img, 15, 23, soil[5])
    put(img, 16, 23, soil[3])
    put(img, 17, 23, soil[0])
    put(img, 15, 24, soil[0])
    put(img, 16, 24, soil[0])

    return img


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-wharf-sandals", (32, 32), draw_wharf_sandals()),
        ("fa-harbor-rolled-cork-mat", (32, 16), draw_rolled_cork_mat()),
        ("fa-harbor-apricot-cargo", (32, 32), draw_apricot_cargo()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()