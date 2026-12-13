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


ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, rgba)


def rect(img, x0, y0, x1, y1, rgba):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_bread_bowl_warming_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Soft contact shadow beneath legs and warming drawer base (opaque dark shades)
    hline(img, 2, 29, 29, c("asphalt", 1))
    hline(img, 3, 28, 29, c("ink", 0))
    hline(img, 3, 8, 30, c("ink", 0))
    hline(img, 9, 18, 30, c("asphalt", 0))
    hline(img, 19, 28, 30, c("ink", 0))
    put(img, 2, 30, c("asphalt", 1))
    put(img, 29, 30, c("asphalt", 1))

    # Backrest left post (x=3..6, y=1..14)
    rect(img, 3, 1, 6, 14, c("wood", 0))
    hline(img, 4, 5, 2, c("cedar", 5))
    hline(img, 4, 5, 3, c("wood", 6))
    vline(img, 4, 4, 13, c("wood", 5))
    vline(img, 5, 4, 13, c("wood", 4))
    put(img, 4, 7, c("wood", 6))

    # Backrest right post (x=21..24, y=1..12)
    rect(img, 21, 1, 24, 12, c("wood", 0))
    hline(img, 22, 23, 2, c("wood", 6))
    hline(img, 22, 23, 3, c("wood", 5))
    vline(img, 22, 4, 11, c("wood", 4))
    vline(img, 23, 4, 11, c("wood", 3))

    # Chunky arched crest rail & tongue-and-groove backrest (x=7..20, y=1..14)
    for x in range(7, 21):
        y_top = 1 if 10 <= x <= 17 else 2
        put(img, x, y_top, c("wood", 0))
        put(img, x, y_top + 1, c("cedar", 5) if x < 16 else c("wood", 6))
        put(img, x, y_top + 2, c("wood", 5) if x < 17 else c("wood", 4))
        for y in range(y_top + 3, 7):
            put(img, x, y, c("wood", 4) if x < 15 else c("wood", 3))
        put(img, x, 7, c("wood", 1))
        # Recessed vertical oak back planks
        for y in range(8, 15):
            if x in (7, 11, 15, 20):
                put(img, x, y, c("wood", 1))
            elif x in (8, 12, 16):
                put(img, x, y, c("wood", 4) if y < 13 else c("wood", 3))
            else:
                put(img, x, y, c("wood", 3) if y < 13 else c("wood", 2))
    # Subtle wood grain on crest rail
    hline(img, 9, 13, 4, c("wood", 5))
    hline(img, 15, 18, 5, c("wood", 2))

    # Left front leg (x=3..7, y=20..29)
    rect(img, 3, 20, 7, 29, c("wood", 0))
    vline(img, 4, 20, 28, c("wood", 5))
    vline(img, 5, 20, 28, c("wood", 4))
    vline(img, 6, 20, 28, c("wood", 2))
    hline(img, 4, 6, 20, c("wood", 2))
    hline(img, 4, 5, 27, c("wood", 6))

    # Right broad-arm support cabinet / twin legs (x=19..29, y=20..29)
    rect(img, 19, 20, 29, 29, c("wood", 0))
    # Left post of right base
    vline(img, 20, 21, 28, c("wood", 5))
    vline(img, 21, 21, 28, c("wood", 4))
    # Recessed oak side/front panel under broad arm
    rect(img, 22, 21, 25, 27, c("wood", 2))
    vline(img, 22, 21, 27, c("wood", 1))
    hline(img, 22, 25, 21, c("wood", 1))
    vline(img, 23, 22, 26, c("wood", 3))
    hline(img, 22, 25, 28, c("wood", 3))
    # Outer right post
    vline(img, 26, 21, 28, c("wood", 4))
    vline(img, 27, 21, 28, c("wood", 3))
    vline(img, 28, 21, 28, c("wood", 2))

    # Square Warming Drawer below seat (x=8..18, y=21..29)
    # Outer housing & dark drawer seam
    rect(img, 8, 21, 18, 29, c("darkwood", 0))
    hline(img, 8, 18, 29, c("wood", 0))
    # Square drawer front (9x7 interior face inside 11x8 square frame)
    rect(img, 9, 22, 17, 28, c("wood", 3))
    # Top-left lit bevel on square drawer
    hline(img, 9, 17, 22, c("cedar", 4))
    vline(img, 9, 22, 27, c("cedar", 4))
    # Right/bottom shadow bevel on square drawer
    vline(img, 17, 23, 28, c("wood", 2))
    hline(img, 9, 17, 28, c("wood", 2))
    # Recessed inner square & warm ember vent slots along upper seam
    rect(img, 10, 23, 16, 27, c("wood", 4))
    hline(img, 10, 16, 23, c("wood", 2))
    for vx in (11, 13, 15):
        put(img, vx, 21, c("orange", 2))
        put(img, vx, 23, c("orange", 4) if vx != 15 else c("orange", 3))
    put(img, 13, 21, c("orange", 3))
    # Brass drawer pull knob in center
    put(img, 13, 25, c("yellow", 5))
    put(img, 14, 25, c("yellow", 3))
    put(img, 13, 26, c("yellow", 2))
    put(img, 14, 26, c("wood", 1))

    # Seat in 3/4 top-down view (x=7..18, y=14..20)
    rect(img, 7, 14, 18, 19, c("wood", 5))
    hline(img, 7, 18, 14, c("wood", 2))
    # Plank seams & rich oak highlights
    hline(img, 8, 15, 15, c("cedar", 4))
    hline(img, 7, 18, 16, c("wood", 3))
    hline(img, 8, 15, 17, c("cedar", 5))
    hline(img, 7, 18, 18, c("wood", 3))
    hline(img, 8, 16, 19, c("cedar", 5))
    # Cast shadow on right side of seat from broad arm & tall bread loaf
    vline(img, 17, 14, 19, c("wood", 3))
    vline(img, 18, 14, 19, c("wood", 2))
    # Chunky seat front apron/lip (y=20)
    hline(img, 7, 13, 20, c("wood", 6))
    hline(img, 14, 17, 20, c("wood", 4))
    put(img, 18, 20, c("wood", 2))

    # Left chunky oak armrest (x=2..7, y=11..19)
    rect(img, 2, 11, 7, 19, c("wood", 0))
    # Top plane of left arm (y=12..16)
    rect(img, 3, 12, 6, 16, c("wood", 5))
    vline(img, 3, 12, 16, c("cedar", 5))
    vline(img, 4, 12, 16, c("wood", 6))
    hline(img, 3, 6, 16, c("cedar", 5))
    # Front knuckle face of left arm (y=17..19)
    hline(img, 3, 6, 17, c("wood", 4))
    hline(img, 3, 6, 18, c("wood", 3))
    put(img, 3, 17, c("wood", 5))
    put(img, 6, 18, c("wood", 2))

    # Broad right oak arm holding the bread bowl (x=18..30, y=11..20)
    rect(img, 18, 11, 30, 20, c("wood", 0))
    # Top plane of broad arm (y=12..17)
    rect(img, 19, 12, 29, 17, c("wood", 5))
    hline(img, 19, 28, 12, c("wood", 6))
    vline(img, 19, 12, 17, c("cedar", 5))
    hline(img, 19, 25, 17, c("cedar", 5))
    hline(img, 26, 29, 17, c("wood", 6))
    vline(img, 29, 12, 17, c("wood", 4))
    # Front slab thickness of broad arm (y=18..19)
    hline(img, 19, 25, 18, c("wood", 4))
    hline(img, 26, 29, 18, c("wood", 3))
    hline(img, 19, 29, 19, c("wood", 2))
    put(img, 19, 18, c("wood", 5))

    # Sunk socket cutout & contact shadow in broad right arm
    for y in range(13, 17):
        for x in range(19, 30):
            dx = x - 24
            dy = (y - 14.5) * 1.35
            if dx * dx + dy * dy <= 27:
                put(img, x, y, c("darkwood", 0))
    put(img, 29, 15, c("wood", 2))
    put(img, 29, 16, c("wood", 3))
    put(img, 28, 17, c("wood", 3))

    # Round Bread Bowl (hollow loaf rising above the seat at y=6..15, sunk into arm)
    loaf_spans = {
        6: (22, 26),
        7: (20, 28),
        8: (19, 29),
        9: (19, 29),
        10: (19, 29),
        11: (19, 29),
        12: (19, 29),
        13: (19, 29),
        14: (20, 28),
        15: (21, 27),
    }
    for y, (x0, x1) in loaf_spans.items():
        for x in range(x0, x1 + 1):
            if y == 6 or y == 15 or x == x0 or x == x1:
                put(img, x, y, c("orange", 0) if y < 14 else c("floorwood", 0))
            else:
                if x <= 21:
                    col = c("orange", 4)
                elif x <= 24:
                    col = c("orange", 3)
                elif x <= 26:
                    col = c("floorwood", 3)
                else:
                    col = c("orange", 2)
                if y >= 13 and x >= 24:
                    col = c("orange", 1) if x >= 27 else c("orange", 2)
                put(img, x, y, col)

    # Top crust highlight & baker's score slash on front belly
    hline(img, 21, 25, 7, c("orange", 5))
    hline(img, 26, 27, 7, c("orange", 4))
    put(img, 20, 8, c("orange", 5))
    put(img, 20, 9, c("orange", 5))
    put(img, 20, 11, c("orange", 4))
    put(img, 21, 12, c("orange", 4))
    # Crispy diagonal baker's slash across front loaf belly
    put(img, 22, 13, c("orange", 5))
    put(img, 23, 13, c("cream", 4))
    put(img, 24, 14, c("orange", 4))

    # Hollowed bread bowl cavity at top (y=8..11, x=21..27)
    # Inverted interior shading: inner top-left wall in shadow, inner bottom-right lit
    hollow_pixels = {
        (22, 8): c("cream", 1),
        (23, 8): c("cream", 1),
        (24, 8): c("cream", 2),
        (25, 8): c("cream", 2),
        (26, 8): c("cream", 3),
        (21, 9): c("cream", 1),
        (22, 9): c("cream", 2),
        (23, 9): c("cream", 2),
        (24, 9): c("cream", 3),
        (25, 9): c("cream", 4),
        (26, 9): c("cream", 5),
        (27, 9): c("cream", 4),
        (21, 10): c("cream", 2),
        (22, 10): c("cream", 3),
        (23, 10): c("cream", 4),
        (24, 10): c("cream", 5),
        (25, 10): c("cream", 6),
        (26, 10): c("cream", 5),
        (27, 10): c("cream", 4),
        (22, 11): c("cream", 4),
        (23, 11): c("cream", 5),
        (24, 11): c("cream", 6),
        (25, 11): c("cream", 5),
        (26, 11): c("cream", 4),
    }
    for (hx, hy), col in hollow_pixels.items():
        put(img, hx, hy, col)

    # Cut front rim lip of the bread bowl
    hline(img, 22, 25, 12, c("orange", 5))
    put(img, 21, 11, c("orange", 5))
    put(img, 26, 12, c("orange", 4))

    return img


def draw_cider_pear_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Grounded contact shadow beside hearth (opaque dark pixels only)
    hline(img, 6, 23, 15, c("ink", 0))
    put(img, 5, 15, c("asphalt", 1))
    put(img, 24, 15, c("asphalt", 1))
    hline(img, 3, 6, 13, c("asphalt", 1))
    hline(img, 4, 7, 14, c("ink", 0))
    hline(img, 22, 26, 14, c("asphalt", 1))
    hline(img, 26, 29, 10, c("asphalt", 1))

    # Lower carved oak handle peeking beneath (x=2..6, y=9..12)
    hline(img, 3, 6, 9, c("wood", 0))
    put(img, 2, 10, c("wood", 0))
    put(img, 3, 10, c("wood", 5))
    put(img, 4, 10, c("wood", 4))
    put(img, 5, 10, c("wood", 3))
    put(img, 2, 11, c("wood", 0))
    put(img, 3, 11, c("wood", 3))
    put(img, 4, 11, c("wood", 2))
    put(img, 5, 11, c("wood", 1))
    hline(img, 3, 6, 12, c("wood", 0))

    # Pear profile columns x=6..23: (y_top, y_front_rim) for the green leather top
    pear_top_cols = {
        6: (2, 5),
        7: (2, 5),
        8: (1, 6),
        9: (1, 6),
        10: (1, 6),
        11: (1, 6),
        12: (1, 6),
        13: (1, 6),
        14: (1, 6),
        15: (1, 6),
        16: (1, 6),
        17: (2, 5),
        18: (2, 5),
        19: (2, 5),
        20: (3, 5),
        21: (3, 5),
        22: (3, 5),
        23: (4, 5),
    }

    # Bottom oak paddle edge beneath the three folds
    for x, (_, y_rim) in pear_top_cols.items():
        y_oak = y_rim + 7
        if x <= 21:
            put(img, x, y_oak, c("wood", 4) if x < 15 else c("wood", 3))
            put(img, x, y_oak + 1, c("wood", 0))
        else:
            put(img, x, y_oak - 1, c("wood", 0))

    # Three ochre folds in front (each fold has a lit protruding ridge and deep crease)
    for x in range(6, 24):
        _, y_rim = pear_top_cols[x]
        for fold_idx in range(3):
            y_ridge = y_rim + 1 + fold_idx * 2
            y_crease = y_ridge + 1
            if x >= 22 and fold_idx == 2:
                put(img, x, y_ridge, c("orange", 0))
                continue

            # Horizontal shading across the curved ochre leather pleat
            if x <= 8:
                ridge_col = c("orange", 4)
                crease_col = c("orange", 2)
            elif x <= 14:
                ridge_col = c("yellow", 3) if fold_idx < 2 else c("orange", 4)
                crease_col = c("orange", 1)
            elif x <= 18:
                ridge_col = c("orange", 3)
                crease_col = c("orange", 1)
            else:
                ridge_col = c("yellow", 2)
                crease_col = c("yellow", 0)

            put(img, x, y_ridge, ridge_col)
            put(img, x, y_crease, crease_col)

    # Crisp accordion zig-zag teeth on left and right contours of the 3 ochre folds
    for fold_idx in range(3):
        yr_l = 6 + fold_idx * 2
        yc_l = yr_l + 1
        put(img, 5, yr_l, c("orange", 0))
        put(img, 6, yr_l, c("orange", 4))
        put(img, 6, yc_l, c("orange", 0))

        yr_r = 6 + fold_idx * 2
        yc_r = yr_r + 1
        if fold_idx < 2:
            put(img, 24, yr_r, c("yellow", 0))
            put(img, 23, yr_r, c("yellow", 2))
            put(img, 23, yc_r, c("yellow", 0))
        else:
            put(img, 23, yr_r, c("yellow", 0))
            put(img, 22, yr_r, c("yellow", 2))
            put(img, 22, yc_r, c("yellow", 0))

    # Upper carved oak handle attached to top paddle (x=1..5, y=3..6)
    hline(img, 2, 5, 3, c("wood", 0))
    put(img, 1, 4, c("wood", 0))
    put(img, 2, 4, c("cedar", 5))
    put(img, 3, 4, c("wood", 6))
    put(img, 4, 4, c("wood", 5))
    put(img, 5, 4, c("wood", 5))
    put(img, 1, 5, c("wood", 0))
    put(img, 2, 5, c("wood", 4))
    put(img, 3, 5, c("wood", 4))
    put(img, 4, 5, c("wood", 3))
    put(img, 5, 5, c("wood", 3))
    hline(img, 2, 5, 6, c("wood", 0))

    # Green leather pear-shaped top plane (x=5..24, y=1..6)
    put(img, 5, 3, c("foliage", 0))
    put(img, 5, 4, c("foliage", 3))
    put(img, 5, 5, c("foliage", 0))

    for x, (y_top, y_rim) in pear_top_cols.items():
        for y in range(y_top, y_rim + 1):
            if y == y_top:
                put(img, x, y, c("foliage", 0))
            elif y == y_rim:
                put(img, x, y, c("foliage", 1) if 8 <= x <= 20 else c("foliage", 0))
            else:
                # Top-left plump pear dome lighting
                if 8 <= x <= 14 and y <= 3:
                    col = c("foliage", 6) if (9 <= x <= 12 and y == 2) else c("foliage", 5)
                elif x <= 16 and y <= 4:
                    col = c("foliage", 4)
                elif x <= 19:
                    col = c("foliage", 3)
                else:
                    col = c("foliage", 2)
                put(img, x, y, col)

    # Soft pear-skin leather sheen & subtle brass tack accents
    put(img, 10, 3, c("moss", 5))
    put(img, 11, 3, c("foliage", 5))
    put(img, 7, 3, c("foliage", 5))
    put(img, 8, 5, c("foliage", 3))
    put(img, 15, 5, c("foliage", 3))

    # Short stem-shaped brass nozzle curving slightly upward at the narrow pear tip (x=24..30)
    # Brass collar ferrule (x=24..25)
    vline(img, 24, 4, 9, c("yellow", 0))
    put(img, 24, 5, c("yellow", 5))
    put(img, 24, 6, c("yellow", 4))
    put(img, 24, 7, c("yellow", 3))
    put(img, 24, 8, c("yellow", 2))

    put(img, 25, 4, c("yellow", 0))
    put(img, 25, 5, c("yellow", 4))
    put(img, 25, 6, c("yellow", 3))
    put(img, 25, 7, c("yellow", 2))
    put(img, 25, 8, c("yellow", 0))

    # Curved stem barrel (x=26..29)
    for x, y0 in ((26, 4), (27, 4), (28, 3), (29, 3)):
        put(img, x, y0, c("yellow", 0))
        put(img, x, y0 + 1, c("yellow", 5) if x in (26, 28) else c("yellow", 4))
        put(img, x, y0 + 2, c("yellow", 3) if x < 28 else c("yellow", 2))
        put(img, x, y0 + 3, c("yellow", 0))

    # Flared stem-tip nozzle opening at x=30
    put(img, 30, 3, c("yellow", 0))
    put(img, 30, 4, c("yellow", 4))
    put(img, 30, 5, c("ink", 0))
    put(img, 30, 6, c("yellow", 2))
    put(img, 30, 7, c("yellow", 0))

    return img


def draw_oversized_peg(img, hx, hy, ramp_name, shades):
    """Draw a turned cribbage peg (6px wide bulbous head & collar, 9px tall) plugged at (hx..hx+1, hy)."""
    s0, s1, s2, s3, s4, s5 = [c(ramp_name, idx) for idx in shades]
    top_y = hy - 7

    # Cast shadow on the oak rail to bottom-right of peg base
    put(img, hx + 2, hy, c("wood", 3))
    put(img, hx + 2, hy + 1, c("wood", 2))
    put(img, hx + 3, hy + 1, c("wood", 3))

    # Row 0: top cap outline (4px)
    hline(img, hx - 1, hx + 2, top_y, s0)

    # Row 1: bulbous turned head upper (6px)
    row1 = [s0, s5, s5, s4, s3, s0]
    for i, col in enumerate(row1):
        put(img, hx - 2 + i, top_y + 1, col)

    # Row 2: bulbous turned head middle (6px)
    row2 = [s0, s5, s4, s3, s2, s0]
    for i, col in enumerate(row2):
        put(img, hx - 2 + i, top_y + 2, col)

    # Row 3: bulbous head lower curve (6px)
    row3 = [s0, s3, s3, s2, s1, s0]
    for i, col in enumerate(row3):
        put(img, hx - 2 + i, top_y + 3, col)

    # Row 4: pinched neck (4px)
    row4 = [s0, s4, s2, s0]
    for i, col in enumerate(row4):
        put(img, hx - 1 + i, top_y + 4, col)

    # Row 5: flared cribbage collar ring (6px)
    row5 = [s0, s5, s4, s3, s2, s0]
    for i, col in enumerate(row5):
        put(img, hx - 2 + i, top_y + 5, col)

    # Row 6: tapered lower body (4px)
    row6 = [s0, s4, s3, s0]
    for i, col in enumerate(row6):
        put(img, hx - 1 + i, top_y + 6, col)

    # Row 7 (at hy): peg shoulder seating cleanly over the 2px scoring hole
    row7 = [s0, s3, s2, s0]
    for i, col in enumerate(row7):
        put(img, hx - 1 + i, top_y + 7, col)

    # Row 8 (at hy+1): peg pin sunk into the deep hole
    put(img, hx, top_y + 8, s2)
    put(img, hx + 1, top_y + 8, s1)


def draw_cribbage_peg_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Grounded contact shadow beneath chunky trestle legs & stretcher
    hline(img, 4, 43, 29, c("asphalt", 0))
    hline(img, 5, 42, 30, c("asphalt", 1))
    hline(img, 4, 11, 29, c("ink", 0))
    hline(img, 5, 10, 30, c("ink", 0))
    hline(img, 36, 43, 29, c("ink", 0))
    hline(img, 37, 42, 30, c("ink", 0))

    # Rear leg depth hints (x=4 and x=43, y=25..28)
    vline(img, 4, 25, 28, c("wood", 0))
    vline(img, 43, 25, 28, c("wood", 0))

    # Heavy oak stretcher beam & under-seat apron (x=11..36, y=25..28)
    hline(img, 11, 36, 25, c("wood", 1))
    hline(img, 11, 36, 26, c("wood", 4))
    hline(img, 11, 24, 26, c("wood", 5))
    hline(img, 11, 36, 27, c("wood", 2))
    hline(img, 11, 36, 28, c("wood", 0))
    # Center support tenon block on stretcher (x=22..25, y=25..28)
    rect(img, 22, 25, 25, 28, c("wood", 0))
    vline(img, 23, 25, 27, c("wood", 4))
    vline(img, 24, 25, 27, c("wood", 3))

    # Left thick oak trestle leg (x=5..10, y=25..29)
    rect(img, 5, 25, 10, 29, c("wood", 0))
    vline(img, 6, 25, 28, c("wood", 5))
    vline(img, 7, 25, 28, c("wood", 4))
    vline(img, 8, 25, 28, c("wood", 4))
    vline(img, 9, 25, 28, c("wood", 2))
    hline(img, 6, 9, 25, c("wood", 2))
    hline(img, 6, 8, 27, c("wood", 6))

    # Right thick oak trestle leg (x=37..42, y=25..29)
    rect(img, 37, 25, 42, 29, c("wood", 0))
    vline(img, 38, 25, 28, c("wood", 4))
    vline(img, 39, 25, 28, c("wood", 3))
    vline(img, 40, 25, 28, c("wood", 3))
    vline(img, 41, 25, 28, c("wood", 2))
    hline(img, 38, 41, 25, c("wood", 1))
    hline(img, 38, 40, 27, c("wood", 5))

    # Symmetric arch helper for thick curved backrest (x=4..43)
    def arch_offset(x):
        if 22 <= x <= 25:
            return 0
        if 16 <= x <= 21 or 26 <= x <= 31:
            return 1
        if 10 <= x <= 15 or 32 <= x <= 37:
            return 2
        if 6 <= x <= 9 or 38 <= x <= 41:
            return 3
        return 4

    # Thick curved oak backrest: broad 6px cribbage-track top plane + vertical front panel down to y=15
    for x in range(4, 44):
        y_top = 5 + arch_offset(x)
        y_bullnose = y_top + 5

        if x in (4, 43):
            vline(img, x, y_top, 15, c("wood", 0))
            continue

        # Top outline
        put(img, x, y_top, c("wood", 0))
        # Upper bevel of thick curved backrest rail
        put(img, x, y_top + 1, c("cedar", 5) if x < 30 else c("cedar", 4))
        # Broad cribbage scoring track plane (3 rows deep)
        for ty in range(y_top + 2, y_top + 5):
            put(img, x, ty, c("cedar", 4) if x < 32 else c("wood", 6))
        # Front bullnose lip of thick top rail
        put(img, x, y_bullnose, c("cedar", 5) if x < 26 else c("wood", 5))

        # Front elevation of backrest below the overhanging rail (down to seat at y=15)
        for fy in range(y_bullnose + 1, 16):
            if fy == y_bullnose + 1:
                put(img, x, fy, c("wood", 1))
            elif x in (7, 15, 23, 32, 40):
                put(img, x, fy, c("wood", 2))
            elif x in (5, 8, 16, 24, 33):
                put(img, x, fy, c("wood", 4))
            else:
                put(img, x, fy, c("wood", 3) if x < 34 else c("wood", 2))

    # Subtle inlaid cribbage track framing lines on the curved top plane
    for x in range(7, 41):
        yt = 5 + arch_offset(x)
        if x in (7, 40):
            vline(img, x, yt + 2, yt + 4, c("wood", 4))

    # Curved row of 11 deep 2x2 scoring holes along the arched back
    hole_xs = [8, 11, 14, 17, 20, 23, 26, 29, 32, 35, 38]
    for hx in hole_xs:
        hy = 5 + arch_offset(hx) + 2
        put(img, hx, hy, c("darkwood", 0))
        put(img, hx + 1, hy, c("wood", 0))
        put(img, hx, hy + 1, c("wood", 0))
        put(img, hx + 1, hy + 1, c("darkwood", 2))
        # Crisp lit oak rim catchlight below/right of each deep drilled hole
        put(img, hx, hy + 2, c("cedar", 5))
        put(img, hx + 1, hy + 2, c("cedar", 6))

    # Clear, uncluttered thick oak seat in 3/4 top-down view (x=3..44, y=15..24)
    # Slight perspective widening from x=4..43 at back (y=15..17) to x=3..44 at front (y=18..24)
    hline(img, 4, 43, 15, c("wood", 1))
    for y in range(16, 22):
        x_left = 4 if y < 18 else 3
        x_right = 43 if y < 18 else 44
        put(img, x_left, y, c("wood", 0))
        put(img, x_right, y, c("wood", 0))
        for x in range(x_left + 1, x_right):
            if y in (17, 19):
                # Plank groove seams across the clear seat
                col = c("wood", 4) if x < 34 else c("wood", 3)
            elif y in (18, 20):
                # Fresh plank leading-edge highlight
                col = c("cedar", 5) if x < 30 else c("cedar", 4)
            else:
                col = c("cedar", 4) if x < 34 else c("wood", 6)
            put(img, x, y, col)

    # Subtle oak grain streaks & joinery pegs on the clear seat planks
    hline(img, 10, 18, 16, c("cedar", 5))
    hline(img, 26, 33, 18, c("cedar", 6))
    hline(img, 14, 24, 21, c("cedar", 5))
    for px in (7, 40):
        for py in (16, 18, 21):
            put(img, px, py, c("wood", 3))

    # Chunky 3px front slab edge of the oak seat (y=22..24)
    put(img, 3, 22, c("wood", 0))
    hline(img, 4, 29, 22, c("cedar", 5))
    hline(img, 30, 43, 22, c("wood", 6))
    put(img, 44, 22, c("wood", 0))

    put(img, 3, 23, c("wood", 0))
    hline(img, 4, 27, 23, c("wood", 4))
    hline(img, 28, 43, 23, c("wood", 3))
    put(img, 7, 23, c("wood", 2))
    put(img, 40, 23, c("wood", 2))
    put(img, 44, 23, c("wood", 0))

    hline(img, 3, 44, 24, c("wood", 0))

    # Two oversized red and cream cribbage pegs rising from scoring holes behind the clear seat
    draw_oversized_peg(img, 14, 5 + arch_offset(14) + 2, "red", [0, 1, 2, 3, 4, 5])
    draw_oversized_peg(img, 26, 5 + arch_offset(26) + 2, "cream", [0, 2, 3, 4, 5, 6])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bread-bowl-warming-chair", (32, 32), draw_bread_bowl_warming_chair()),
        ("fa-cider-pear-bellows", (32, 16), draw_cider_pear_bellows()),
        ("fa-cribbage-peg-bench", (48, 32), draw_cribbage_peg_bench()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()