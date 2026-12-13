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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), TRANSPARENT if color is None else color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_grain_scoop_chair():
    """fa-oasis-grain-scoop-chair (32x32):
    A large ochre grain scoop rests upright on a square foot, its cutaway lip
    framing a turquoise seat and its wide wooden handle forming the back.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    W = RAMPS["wood"]
    Y = RAMPS["yellow"]
    O = RAMPS["orange"]
    T = RAMPS["teal"]
    INK = RAMPS["ink"]
    PAV = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under the square foot
    hline(img, 8, 23, 30, INK[0])
    for sx in (6, 7, 24, 25):
        px(img, sx, 30, PAV[0])
    px(img, 5, 29, PAV[0])
    px(img, 26, 29, PAV[0])

    # 2. Square wooden foot (3/4 top-down: horizontal top ledge y=23..25, front face y=26..29)
    hline(img, 7, 24, 23, W[0])
    # Top plane of square foot
    px(img, 6, 24, W[0])
    hline(img, 7, 13, 24, W[6])
    hline(img, 14, 20, 24, W[5])
    hline(img, 21, 24, 24, W[4])
    px(img, 25, 24, W[0])

    px(img, 6, 25, W[0])
    hline(img, 7, 14, 25, W[6])
    hline(img, 15, 21, 25, W[5])
    hline(img, 22, 24, 25, W[4])
    px(img, 25, 25, W[0])

    # Front vertical face of square foot
    for fy in range(26, 29):
        px(img, 6, fy, W[0])
        px(img, 25, fy, W[0])
    hline(img, 7, 12, 26, W[4])
    hline(img, 13, 20, 26, W[3])
    hline(img, 21, 24, 26, W[2])

    hline(img, 7, 10, 27, W[4])
    hline(img, 11, 17, 27, W[3])
    hline(img, 18, 21, 27, W[2])
    hline(img, 22, 24, 27, W[1])
    px(img, 9, 27, W[5])
    px(img, 15, 27, W[4])

    hline(img, 7, 10, 28, W[3])
    px(img, 11, 28, W[2])
    hline(img, 12, 19, 28, W[1])  # carved foot apron recess
    hline(img, 20, 21, 28, W[2])
    hline(img, 22, 24, 28, W[1])

    hline(img, 6, 12, 29, W[0])
    hline(img, 13, 18, 29, INK[0])
    hline(img, 19, 25, 29, W[0])

    # 3. Large ochre grain scoop upper shoulders & shell (y=9..25, x=4..27)
    # Upper curved shoulders behind/flanking the wide handle
    hline(img, 7, 9, 9, Y[0])
    hline(img, 22, 24, 9, Y[0])

    px(img, 5, 10, Y[0])
    px(img, 6, 10, Y[0])
    hline(img, 7, 9, 10, Y[5])
    hline(img, 22, 24, 10, Y[3])
    px(img, 25, 10, Y[0])
    px(img, 26, 10, Y[0])

    for sy in (11, 12):
        px(img, 4, sy, Y[0])
        hline(img, 5, 7, sy, Y[5] if sy == 11 else Y[4])
        px(img, 8, sy, Y[4])
        px(img, 23, sy, Y[3])
        hline(img, 24, 26, sy, Y[3] if sy == 11 else Y[2])
        px(img, 27, sy, Y[0])
    px(img, 5, 11, Y[4])
    px(img, 26, 12, O[2])

    # Wide wooden handle forming the chair back (x=9..22, y=1..12)
    # Top plane of thick wooden paddle handle (y=1..3)
    hline(img, 10, 21, 1, W[0])
    px(img, 9, 2, W[0])
    hline(img, 10, 16, 2, W[6])
    hline(img, 17, 21, 2, W[5])
    px(img, 22, 2, W[0])

    px(img, 9, 3, W[0])
    hline(img, 10, 14, 3, W[6])
    hline(img, 15, 20, 3, W[5])
    px(img, 21, 3, W[4])
    px(img, 22, 3, W[0])

    # Front backrest face of wide wooden handle (y=4..11)
    for hy in range(4, 12):
        px(img, 9, hy, W[0])
        px(img, 22, hy, W[0])
        hline(img, 10, 11, hy, W[5])
        hline(img, 12, 15, hy, W[4])
        hline(img, 16, 19, hy, W[3])
        px(img, 20, hy, W[2])
        px(img, 21, hy, W[2] if hy < 7 else W[1])

    # Top bevel highlight & wood plank grain on handle
    hline(img, 10, 15, 4, W[5])
    px(img, 10, 4, W[6])
    vline(img, 12, 5, 10, W[5])
    vline(img, 15, 8, 11, W[3])
    vline(img, 18, 5, 10, W[2])

    # Traditional carved grain-scoop grip slot in the wide handle (x=13..18, y=5..7)
    hline(img, 13, 18, 5, W[0])
    px(img, 13, 6, W[1])
    for gx in range(14, 18):
        px(img, gx, 6, None)  # transparent cutout slot
    px(img, 18, 6, W[0])
    px(img, 13, 7, W[3])
    hline(img, 14, 16, 7, W[6])  # sunlit bottom inner sill of slot
    px(img, 17, 7, W[5])
    px(img, 18, 7, W[2])

    # Handle mortise collar & ochre rivets joining handle to scoop back (y=11..12)
    px(img, 11, 10, Y[5])
    px(img, 11, 11, Y[2])
    px(img, 20, 10, Y[4])
    px(img, 20, 11, Y[1])
    hline(img, 9, 22, 12, W[0])

    # 4. Turquoise seat cushion nestled inside the scoop (x=8..23, y=13..19)
    # Seat horizontal top plane (y=13..17)
    for ty in range(13, 18):
        px(img, 8, ty, T[0])
        px(img, 23, ty, T[0])

    hline(img, 9, 14, 13, T[4])
    hline(img, 15, 20, 13, T[3])
    hline(img, 21, 22, 13, T[2])

    hline(img, 9, 12, 14, T[5])
    hline(img, 13, 17, 14, T[4])
    hline(img, 18, 21, 14, T[3])
    px(img, 22, 14, T[2])

    hline(img, 9, 15, 15, T[4])
    hline(img, 16, 20, 15, T[3])
    hline(img, 21, 22, 15, T[2])
    # Tufted cushion dimples
    px(img, 12, 15, T[2])
    px(img, 13, 15, T[5])
    px(img, 18, 15, T[1])
    px(img, 19, 15, T[4])

    hline(img, 9, 14, 16, T[4])
    hline(img, 15, 19, 16, T[3])
    hline(img, 20, 22, 16, T[2])

    # Rounded front cushion roll & bolster (y=17..19)
    hline(img, 9, 13, 17, T[5])
    hline(img, 14, 18, 17, T[4])
    hline(img, 19, 22, 17, T[3])

    px(img, 8, 18, T[0])
    hline(img, 9, 14, 18, T[3])
    hline(img, 15, 20, 18, T[2])
    hline(img, 21, 22, 18, T[1])
    px(img, 23, 18, T[0])

    hline(img, 9, 22, 19, T[0])

    # 5. Ochre cutaway side walls & front U-shaped cutaway lip framing the seat
    for cy in range(13, 19):
        # Left side wall & bright cutaway rim
        px(img, 4, cy, Y[0])
        px(img, 5, cy, Y[3])
        px(img, 6, cy, Y[4])
        px(img, 7, cy, Y[5])  # inner sunlit cutaway lip
        # Right side wall & cutaway rim
        px(img, 24, cy, Y[4] if cy < 17 else Y[3])  # inner cutaway lip catching top-left light
        px(img, 25, cy, Y[3] if cy < 16 else Y[2])
        px(img, 26, cy, O[2] if cy >= 15 else Y[2])
        px(img, 27, cy, Y[0])

    # Lower sweep of cutaway lip wrapping under the front of the turquoise seat (y=19..20)
    px(img, 4, 19, Y[0])
    px(img, 5, 19, Y[3])
    px(img, 6, 19, Y[4])
    hline(img, 7, 8, 19, Y[5])
    hline(img, 23, 24, 19, Y[3])
    px(img, 25, 19, Y[2])
    px(img, 26, 19, O[2])
    px(img, 27, 19, Y[0])

    # Continuous front cutaway lip rim at y=20
    px(img, 4, 20, Y[0])
    px(img, 5, 20, Y[3])
    hline(img, 6, 8, 20, Y[4])
    hline(img, 9, 15, 20, Y[5])  # gleaming front cutaway lip edge
    hline(img, 16, 21, 20, Y[4])
    hline(img, 22, 24, 20, Y[3])
    px(img, 25, 20, O[2])
    px(img, 26, 20, Y[1])
    px(img, 27, 20, Y[0])

    # 6. Lower rounded ochre scoop belly resting upright on the square foot (y=21..25)
    for by in (21, 22):
        px(img, 4, by, Y[0])
        px(img, 5, by, Y[3] if by == 21 else Y[2])
        hline(img, 6, 10, by, Y[4] if by == 21 else Y[3])
        hline(img, 11, 16, by, Y[3])
        hline(img, 17, 21, by, Y[2])
        hline(img, 22, 24, by, O[2])
        hline(img, 25, 26, by, Y[1])
        px(img, 27, by, Y[0])
    # Subtle carved grain-scoop band highlight on belly
    hline(img, 8, 13, 21, Y[4])
    px(img, 7, 21, Y[5])

    px(img, 5, 23, Y[0])
    hline(img, 6, 10, 23, Y[3])
    hline(img, 11, 16, 23, Y[2])
    hline(img, 17, 21, 23, O[2])
    hline(img, 22, 25, 23, Y[1])
    px(img, 26, 23, Y[0])

    px(img, 7, 24, Y[0])
    px(img, 8, 24, Y[0])
    hline(img, 9, 13, 24, Y[2])
    hline(img, 14, 18, 24, O[2])
    hline(img, 19, 22, 24, Y[1])
    px(img, 23, 24, Y[0])
    px(img, 24, 24, Y[0])

    hline(img, 9, 22, 25, Y[0])

    return img


def draw_caravan_gourd_water_cart():
    """fa-caravan-gourd-water-cart (48x32):
    A single tan bottle gourd lies lengthwise on a two-wheeled cart, with a
    turquoise stopper in its narrow end and a broad red strap across its belly.
    """
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    W = RAMPS["wood"]
    DW = RAMPS["darkwood"]
    C = RAMPS["cedar"]
    CRM = RAMPS["cream"]
    R = RAMPS["red"]
    T = RAMPS["teal"]
    Y = RAMPS["yellow"]
    S = RAMPS["steel"]
    INK = RAMPS["ink"]
    PAV = RAMPS["pavement"]

    # 1. Ground contact shadows (under near wheel, rear skid, and front prop leg)
    hline(img, 18, 26, 30, INK[0])
    for sx in (16, 17, 27, 28):
        px(img, sx, 30, PAV[0])
    hline(img, 15, 29, 29, PAV[0])

    hline(img, 6, 10, 27, INK[0])
    px(img, 5, 27, PAV[0])
    px(img, 11, 27, PAV[0])

    hline(img, 38, 42, 28, INK[0])
    px(img, 37, 28, PAV[0])
    px(img, 43, 28, PAV[0])

    # 2. Far wheel (second wheel peeking above the back rail in 3/4 top-down, center=(22, 8))
    fcx, fcy = 22, 8
    for dy in range(-6, 2):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            if d2 <= 41:
                x, y = fcx + dx, fcy + dy
                is_edge = any(
                    (dx + ndx) ** 2 + (dy + ndy) ** 2 > 41
                    for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    px(img, x, y, S[0])
                elif d2 >= 26:
                    px(img, x, y, S[3] if dx + dy < -2 else S[2])
                elif d2 >= 15:
                    px(img, x, y, W[4] if dx < 0 else W[2])
                else:
                    # Spokes on far wheel with transparent gaps between spokes
                    if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                        px(img, x, y, W[3])

    # 3. Two-wheeled wooden cart platform, support legs & twin pulling shafts
    # Rear left wooden skid/chock under bed (x=7..9, y=24..26)
    fill_rect(img, 7, 24, 9, 26, W[0])
    vline(img, 8, 24, 25, W[3])

    # Front right wooden prop stand under near shaft (x=39..41, y=22..27)
    fill_rect(img, 39, 22, 41, 27, W[0])
    vline(img, 40, 22, 26, W[4])
    px(img, 40, 26, W[2])

    # Twin pulling shafts extending right (x=37..46)
    # Far (upper) shaft: y=9..11 (shows top face y=10)
    hline(img, 37, 45, 9, W[0])
    hline(img, 37, 45, 10, W[5])
    px(img, 46, 10, W[0])
    hline(img, 37, 45, 11, W[2])
    px(img, 45, 11, W[0])

    # Near (lower) shaft: y=19..22 (shows top plane y=20, front thickness y=21)
    hline(img, 37, 45, 19, W[0])
    hline(img, 37, 45, 20, W[6])
    px(img, 45, 20, W[5])
    px(img, 46, 20, W[0])
    hline(img, 37, 45, 21, W[3])
    px(img, 46, 21, W[0])
    hline(img, 37, 45, 22, W[0])

    # Cart rectangular slat bed in 3/4 top-down (x=4..38, y=9..23)
    # Top horizontal frame & slats (y=9..20)
    hline(img, 5, 37, 9, W[0])
    for cy in range(10, 20):
        px(img, 4, cy, W[0])
        px(img, 38, cy, W[0])
        for cx in range(5, 38):
            if cy in (10, 11):
                px(img, cx, cy, W[5] if cx < 22 else W[4])
            elif cy in (14, 15, 18, 19):
                # Wooden deck planks
                px(img, cx, cy, W[4] if cx < 24 else W[3])
            else:
                # Recessed cradle slat shadow slots
                px(img, cx, cy, DW[2] if (cx % 5 != 0) else W[0])

    # Front rail top bevel (y=20) & front vertical beam face (y=21..23)
    px(img, 4, 20, W[0])
    hline(img, 5, 24, 20, W[6])
    hline(img, 25, 37, 20, W[5])
    px(img, 38, 20, W[0])

    for fy in (21, 22):
        px(img, 4, fy, W[0])
        hline(img, 5, 20, fy, W[4] if fy == 21 else W[3])
        hline(img, 21, 37, fy, W[3] if fy == 21 else W[2])
        px(img, 38, fy, W[0])
    hline(img, 4, 38, 23, W[0])

    # Iron corner bindings on cart bed
    for bx in (5, 6, 36, 37):
        px(img, bx, 20, S[4])
        px(img, bx, 21, S[3])
        px(img, bx, 22, S[1])

    # 4. Single tan bottle gourd lying lengthwise (x=5..39, y=4..20)
    # Profile mapping x -> (y_top, y_bottom) for plump left belly, pinched waist, upper bulb, narrow neck
    gourd_spans = {
        5: (10, 15),
        6: (8, 17),
        7: (6, 18),
        8: (5, 19),
        9: (5, 20),
        10: (4, 20),
        11: (4, 20),
        12: (4, 20),
        13: (4, 20),
        14: (4, 20),
        15: (4, 20),
        16: (4, 20),
        17: (4, 20),
        18: (4, 20),
        19: (4, 20),
        20: (5, 20),
        21: (5, 19),
        22: (6, 19),
        23: (7, 18),
        24: (8, 18),  # pinched waist
        25: (8, 17),
        26: (8, 17),
        27: (8, 18),
        28: (7, 18),  # swelling into upper bulb
        29: (6, 19),
        30: (6, 19),
        31: (6, 19),
        32: (6, 19),
        33: (7, 19),
        34: (8, 18),
        35: (9, 17),  # tapering to narrow neck
        36: (10, 16),
        37: (11, 16),
        38: (10, 17),  # flared gourd nozzle lip
        39: (10, 17),
    }

    # Interior shading of gourd with clear 3/4 top plane (top ~42% sunlit) and curved front face
    for gx, (yt, yb) in gourd_spans.items():
        h = max(1, yb - yt)
        for gy in range(yt, yb + 1):
            # Check perimeter outline against gourd mask
            is_outline = (gy == yt or gy == yb or gx == 5 or gx == 39)
            if not is_outline:
                for nx in (gx - 1, gx + 1):
                    nyt, nyb = gourd_spans[nx]
                    if gy < nyt or gy > nyb:
                        is_outline = True
                        break
            if is_outline:
                px(img, gx, gy, C[0])
            else:
                rel = (gy - yt) / float(h)
                # Flared lip shading at x=38
                if gx == 38:
                    px(img, gx, gy, C[5] if rel < 0.48 else C[3])
                    continue
                # Waist crease shadow
                waist_dark = -1 if 24 <= gx <= 26 else 0
                if rel < 0.16:
                    shade = 4 + waist_dark
                elif rel < 0.44:
                    # Sunlit 3/4 top plane of the gourd
                    shade = 6 if (gx < 22 or 29 <= gx <= 33) else 5
                    shade += waist_dark
                elif rel < 0.68:
                    shade = 4 + waist_dark
                elif rel < 0.85:
                    shade = 3 + waist_dark
                else:
                    shade = 1 if gx > 20 else 2
                shade = max(1, min(6, shade))
                px(img, gx, gy, C[shade])

    # Specular desert-sun highlights on top-left plane of belly & upper bulb, plus subtle ribs
    hline(img, 9, 11, 7, CRM[5])
    px(img, 10, 6, CRM[5])
    hline(img, 18, 20, 7, CRM[5])
    hline(img, 30, 32, 8, CRM[5])
    # Organic longitudinal gourd rib lines
    for rx in range(8, 22):
        if rx % 2 == 0:
            px(img, rx, 12, C[5])
            px(img, rx, 16, C[2])
    for rx in range(29, 35):
        if rx % 2 == 1:
            px(img, rx, 13, C[5])
    # Stem dimple at left base of gourd
    px(img, 5, 12, DW[2])
    px(img, 6, 12, C[1])

    # 5. Turquoise stopper in the gourd's narrow end (x=39..44, y=11..16)
    # Tapered neck plug entering gourd mouth (x=39..40) + bulbous turquoise knob (x=41..44)
    stopper_spans = {
        39: (12, 15),
        40: (12, 15),
        41: (11, 16),
        42: (11, 16),
        43: (11, 16),
        44: (12, 15),
    }
    for tx, (yt, yb) in stopper_spans.items():
        for ty in range(yt, yb + 1):
            is_edge = (ty == yt or ty == yb or tx == 44)
            if not is_edge and tx > 39:
                pyt, pyb = stopper_spans[tx - 1]
                if ty < pyt or ty > pyb:
                    is_edge = True
            if not is_edge and tx < 44:
                nyt, nyb = stopper_spans[tx + 1]
                if ty < nyt or ty > nyb:
                    is_edge = True
            if tx == 39 and ty in (13, 14):
                is_edge = False
            if is_edge:
                px(img, tx, ty, T[0])
            else:
                if ty == 12:
                    px(img, tx, ty, T[5] if tx in (41, 42) else T[4])
                elif ty == 13:
                    px(img, tx, ty, T[4] if tx <= 42 else T[3])
                elif ty == 14:
                    px(img, tx, ty, T[3] if tx <= 42 else T[2])
                else:
                    px(img, tx, ty, T[1])
    # Crisp dark gourd mouth seam around stopper entry
    px(img, 39, 11, C[0])
    px(img, 39, 16, C[0])

    # 6. Broad red strap across the gourd's belly (6px wide, wrapping 3D contour y=4..21)
    for sy in range(4, 22):
        # Curve 1px left over the bulging 3/4 crown & front equator so it wraps cylindrically
        x_left = 12 if (sy <= 5 or sy >= 19) else 11
        x_right = x_left + 5  # 6px broad strap
        if sy == 4:
            hline(img, x_left, x_right, sy, R[0])
            continue
        px(img, x_left, sy, R[0])
        px(img, x_right, sy, R[0])
        for sx in range(x_left + 1, x_right):
            if sy <= 7:
                # Top plane of broad red strap
                col = R[5] if sx == x_left + 1 else R[4]
            elif sy <= 11:
                col = R[5] if (sy in (8, 9) and sx <= x_left + 2) else R[4]
            elif sy <= 15:
                # Front curved face of strap
                col = R[3] if sx <= x_left + 2 else R[2]
            elif sy <= 19:
                col = R[2] if sx <= x_left + 2 else R[1]
            else:
                col = R[1]
            px(img, sx, sy, col)

    # Small brass cinch buckle on front lower strap & iron tie-down ring at cart rail
    hline(img, 12, 15, 15, Y[1])
    px(img, 12, 16, Y[5])
    px(img, 13, 16, R[2])
    px(img, 14, 16, Y[4])
    px(img, 15, 16, Y[1])
    hline(img, 12, 15, 17, Y[3])
    px(img, 12, 17, Y[4])
    hline(img, 13, 16, 21, S[3])
    hline(img, 13, 16, 22, S[0])

    # 7. Near wheel in foreground (center=(22, 23), 13x13 pixel circle overlapping front rail)
    ncx, ncy = 22, 23
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            if d2 <= 41:
                x, y = ncx + dx, ncy + dy
                is_edge = any(
                    (dx + ndx) ** 2 + (dy + ndy) ** 2 > 41
                    for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    px(img, x, y, S[0])
                elif d2 >= 26:
                    # Iron tire with top-left rim bevel
                    px(img, x, y, S[4] if (dx + dy <= -3) else (S[3] if dx + dy <= 1 else S[2]))
                elif d2 >= 15:
                    # Wooden felloe rim
                    if dx + dy <= -3:
                        px(img, x, y, W[6])
                    elif dx + dy <= 1:
                        px(img, x, y, W[5])
                    else:
                        px(img, x, y, W[3] if dx < 2 else W[2])
                elif d2 <= 2:
                    # Projecting wheel hub
                    if dx == 0 and dy == 0:
                        px(img, x, y, S[5])
                    elif abs(dx) + abs(dy) == 1:
                        px(img, x, y, W[5] if (dx + dy < 0) else W[3])
                    else:
                        px(img, x, y, S[0])
                else:
                    # Spokes vs recessed gaps
                    if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                        px(img, x, y, W[5] if (dx + dy <= 0) else W[3])
                    else:
                        # Above y=23 cart bed sits behind wheel; below y=23 open sky/shadow shows through
                        if y <= 23:
                            px(img, x, y, DW[1])
                        elif y >= 28:
                            px(img, x, y, PAV[0])
                        else:
                            px(img, x, y, None)

    return img


def draw_sandstone_roadrunner_statue():
    """fa-sandstone-road-runner-statue (48x32):
    A rust-red sandstone roadrunner strides across a low plinth, with a swept
    crest, long level tail and a wide triangular gap between its legs.
    """
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    STN = RAMPS["stone"]
    B = RAMPS["brick"]
    AKA = RAMPS["aka"]
    INK = RAMPS["ink"]
    PAV = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under the low plinth
    hline(img, 5, 42, 30, INK[0])
    for sx in (3, 4, 43, 44):
        px(img, sx, 30, PAV[0])
    px(img, 3, 29, PAV[0])
    px(img, 44, 29, PAV[0])

    # 2. Low stone plinth in strict 3/4 top-down perspective (x=4..43, y=20..29)
    # Top horizontal plane: y=20..25 (6px deep horizontal stage)
    hline(img, 6, 41, 20, STN[0])

    px(img, 5, 21, STN[0])
    hline(img, 6, 22, 21, STN[6])
    hline(img, 23, 35, 21, STN[5])
    hline(img, 36, 41, 21, STN[4])
    px(img, 42, 21, STN[0])

    px(img, 5, 22, STN[0])
    px(img, 6, 22, STN[6])
    hline(img, 7, 32, 22, STN[5])
    hline(img, 33, 41, 22, STN[4])
    px(img, 42, 22, STN[0])

    for py in (23, 24):
        px(img, 4, py, STN[0])
        px(img, 5, py, STN[6])
        hline(img, 6, 31, py, STN[5])
        hline(img, 32, 42, py, STN[4])
        px(img, 43, py, STN[0])

    # Subtle stone joint lines & cast shadow under tail (keeping triangular leg gap x=20..32 bright!)
    hline(img, 7, 14, 22, STN[3])
    hline(img, 8, 13, 23, STN[4])
    vline(img, 14, 21, 24, STN[4])
    vline(img, 31, 21, 24, STN[3])

    # Bright front lip bevel of plinth top plane (y=25)
    px(img, 4, 25, STN[0])
    hline(img, 5, 29, 25, STN[6])
    hline(img, 30, 42, 25, STN[5])
    px(img, 43, 25, STN[0])

    # Plinth front vertical face (y=26..29)
    for fy in range(26, 29):
        px(img, 4, fy, STN[0])
        px(img, 43, fy, STN[0])
    hline(img, 5, 24, 26, STN[3])
    hline(img, 25, 42, 26, STN[2])

    hline(img, 5, 15, 27, STN[4])
    hline(img, 16, 30, 27, STN[3])
    hline(img, 31, 42, 27, STN[2])

    hline(img, 5, 15, 28, STN[3])
    hline(img, 16, 30, 28, STN[2])
    hline(img, 31, 42, 28, STN[1])

    # Carved masonry block joints on front face
    vline(img, 16, 26, 28, STN[1])
    vline(img, 17, 27, 28, STN[4])
    vline(img, 31, 26, 28, STN[1])
    vline(img, 32, 27, 27, STN[3])

    hline(img, 4, 43, 29, STN[0])

    # 3. Rust-red sandstone roadrunner statue striding right across the plinth
    # Build silhouette mask first for clean brick[0] material outline, then shade 3/4 planes
    bird = set()

    def add_span(y, x1, x2):
        for x in range(x1, x2 + 1):
            bird.add((x, y))

    # Swept crest (streaming backward from crown, y=1..6, cleanly separated from back at y=7!)
    add_span(1, 27, 31)
    add_span(2, 26, 33)
    add_span(3, 27, 38)  # joins top of head at x=34..38
    add_span(4, 26, 41)  # lower crest plume x=26..32 + head/upper beak base x=33..41
    add_span(5, 28, 43)  # lower crest underside x=28..32 + head x=33..39 + beak x=40..43
    add_span(6, 30, 31)  # lower crest feather tip notch
    add_span(6, 33, 45)  # head/cheek x=33..39 + long pointed beak tip x=40..45

    # Neck (y=7..9)
    add_span(7, 32, 39)
    add_span(7, 41, 43)  # subtle lower beak hook underside at y=7? Keep beak sleek: remove extra
    bird.difference_update({(41, 7), (42, 7), (43, 7)})
    add_span(8, 20, 36)  # broad back top begins x=20..30 + neck x=31..36

    # Long level tail (x=2..19, y=9..14 — 18px horizontal counterbalance) + sculpted torso (x=19..35)
    add_span(9, 3, 35)
    add_span(10, 2, 35)
    add_span(11, 2, 35)
    add_span(12, 2, 35)
    add_span(13, 3, 35)
    add_span(14, 4, 34)

    # Lower torso & hip transition (y=15..16)
    add_span(15, 19, 33)
    add_span(16, 21, 30)

    # Striding legs framing a wide, razor-sharp triangular gap between them!
    # Triangle apex at (25..26, 17), widening evenly by 2px per row down to x=19..33 at y=22!
    # Rear leg (striding back-left):
    add_span(17, 20, 23)
    add_span(18, 19, 22)
    add_span(19, 18, 21)
    add_span(20, 17, 20)
    add_span(21, 16, 19)
    add_span(22, 14, 19)  # rear foot & toes planted on plinth top
    add_span(23, 15, 19)

    # Front leg (striding forward-right):
    add_span(17, 28, 31)
    add_span(18, 29, 32)
    add_span(19, 30, 33)
    add_span(20, 31, 34)
    add_span(21, 32, 35)
    add_span(22, 33, 36)
    add_span(23, 33, 39)  # front foot & forward toes planted on plinth top
    add_span(24, 34, 38)

    # Small cast shadows directly under planted sandstone toes on plinth
    hline(img, 15, 20, 24, STN[3])
    px(img, 20, 23, STN[2])
    hline(img, 34, 40, 25, STN[4])
    px(img, 40, 24, STN[3])

    # Render brick[0] (#2e1830) outline & rich 3/4 top-down sandstone shading
    for (x, y) in sorted(bird):
        is_outline = any(
            (x + dx, y + dy) not in bird
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, B[0])
            continue

        # Interior material shading by anatomical region & 3/4 top-left light
        if y <= 6 and x <= 33:
            # Swept crest interior
            px(img, x, y, B[6] if y <= 3 else (B[5] if y == 4 else B[4]))
        elif y <= 7 and x >= 39:
            # Pointed sandstone beak interior
            px(img, x, y, B[6] if y == 5 else B[3])
        elif y <= 8 and x >= 32:
            # Head & upper neck: sunlit crown top plane (y=4), cheek/neck below
            if y == 4:
                px(img, x, y, B[6])
            elif y == 5:
                px(img, x, y, B[5] if x < 37 else B[4])
            else:
                px(img, x, y, B[5] if x <= 34 else (B[4] if x <= 36 else B[3]))
        elif x <= 18:
            # Long level tail: broad 3/4 top feather plane (y=10..11) above shaded front face (y=12..13)
            if y == 10:
                px(img, x, y, AKA[7] if x <= 9 else B[6])
            elif y == 11:
                px(img, x, y, B[5])
            elif y == 12:
                px(img, x, y, B[4] if x % 5 != 0 else B[2])  # carved feather tier notches
            else:
                px(img, x, y, B[2])
        elif y <= 15:
            # Torso: broad sunlit back top plane (y=9..10) + carved wing relief (y=11..14) + chest
            if y == 9:
                px(img, x, y, B[6] if x <= 29 else B[5])
            elif y == 10:
                px(img, x, y, B[6] if x <= 25 else (B[5] if x <= 31 else B[4]))
            elif y == 11:
                px(img, x, y, B[5] if x <= 30 else B[4])
            elif y in (12, 13):
                px(img, x, y, B[4] if x <= 29 else B[3])
            elif y == 14:
                px(img, x, y, B[3] if x <= 28 else B[2])
            else:
                px(img, x, y, B[2])
        else:
            # Striding sandstone legs & planted toes (y >= 16)
            if x < 26:
                # Rear leg (left side sunlit, right inner edge shaded)
                px(img, x, y, B[5] if (x + y) % 3 == 0 else B[4])
            else:
                # Front leg (top-left ridge sunlit, lower-right shaded)
                px(img, x, y, B[5] if x <= 33 else B[3])

    # Crisp sculpted details: eye, crest feather groove, wing relief, sandstone grain, toe highlights
    # Fierce carved sandstone eye & brow ridge
    px(img, 36, 4, AKA[7])
    px(img, 37, 4, B[6])
    px(img, 37, 5, B[0])
    px(img, 36, 5, B[5])
    # Beak ridge gleam
    hline(img, 40, 42, 5, B[6])

    # Swept crest plume separation groove
    hline(img, 28, 32, 3, B[5])
    px(img, 28, 2, AKA[7])
    px(img, 29, 2, AKA[7])
    px(img, 29, 4, B[2])
    px(img, 30, 4, B[3])

    # Folded wing relief & diagonal carved feather striations on flank
    hline(img, 22, 29, 11, B[6])
    hline(img, 21, 28, 14, B[2])
    px(img, 29, 13, B[2])
    for wx in (23, 25, 27):
        px(img, wx, 12, B[3])
        px(img, wx - 1, 13, B[2])

    # Sandstone texture speckles & sunlit toe ridges
    px(img, 22, 9, AKA[7])
    px(img, 26, 10, B[4])
    px(img, 12, 11, B[6])
    px(img, 6, 11, B[6])
    hline(img, 15, 17, 22, B[5])
    hline(img, 34, 37, 23, B[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-grain-scoop-chair", (32, 32), draw_grain_scoop_chair()),
        ("fa-caravan-gourd-water-cart", (48, 32), draw_caravan_gourd_water_cart()),
        ("fa-sandstone-road-runner-statue", (48, 32), draw_sandstone_roadrunner_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()