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
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def hline(px, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(px, x, y, col)


def vline(px, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(px, x, y, col)


def rect(px, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(px, x, y, col)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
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


# ---------------------------------------------------------------------------
# Sprite 1: fa-market-pineapple-peel-cup
# Two hollow pineapple halves stand upright on a low board, with wide yellow
# mouths and a single spiky green crown laid between them.
# ---------------------------------------------------------------------------
def draw_pineapple_cup_unit(px, x0, y0):
    yel = PAL["yellow"]
    org = PAL["orange"]
    mos = PAL["moss"]

    # Wide yellow mouth top plane (dy = 0..6, 7px tall out of 19px total height)
    hline(px, x0 + 2, x0 + 8, y0 + 0, yel[0])

    put(px, x0 + 1, y0 + 1, yel[0])
    hline(px, x0 + 2, x0 + 5, y0 + 1, yel[5])
    hline(px, x0 + 6, x0 + 8, y0 + 1, yel[4])
    put(px, x0 + 9, y0 + 1, yel[0])

    put(px, x0 + 0, y0 + 2, yel[0])
    put(px, x0 + 1, y0 + 2, yel[5])
    hline(px, x0 + 2, x0 + 4, y0 + 2, yel[1])
    hline(px, x0 + 5, x0 + 7, y0 + 2, yel[2])
    put(px, x0 + 8, y0 + 2, yel[3])
    put(px, x0 + 9, y0 + 2, yel[4])
    put(px, x0 + 10, y0 + 2, yel[0])

    put(px, x0 + 0, y0 + 3, yel[0])
    put(px, x0 + 1, y0 + 3, yel[5])
    hline(px, x0 + 2, x0 + 3, y0 + 3, yel[1])
    hline(px, x0 + 4, x0 + 6, y0 + 3, org[1])
    hline(px, x0 + 7, x0 + 8, y0 + 3, yel[3])
    put(px, x0 + 9, y0 + 3, yel[4])
    put(px, x0 + 10, y0 + 3, yel[0])

    put(px, x0 + 0, y0 + 4, org[0])
    put(px, x0 + 1, y0 + 4, yel[5])
    put(px, x0 + 2, y0 + 4, yel[4])
    hline(px, x0 + 3, x0 + 5, y0 + 4, yel[1])
    hline(px, x0 + 6, x0 + 7, y0 + 4, yel[2])
    hline(px, x0 + 8, x0 + 9, y0 + 4, yel[4])
    put(px, x0 + 10, y0 + 4, org[0])

    put(px, x0 + 0, y0 + 5, org[0])
    put(px, x0 + 1, y0 + 5, yel[4])
    hline(px, x0 + 2, x0 + 5, y0 + 5, yel[5])
    hline(px, x0 + 6, x0 + 8, y0 + 5, yel[4])
    put(px, x0 + 9, y0 + 5, yel[3])
    put(px, x0 + 10, y0 + 5, org[0])

    put(px, x0 + 0, y0 + 6, org[0])
    put(px, x0 + 1, y0 + 6, org[4])
    hline(px, x0 + 2, x0 + 4, y0 + 6, yel[4])
    hline(px, x0 + 5, x0 + 7, y0 + 6, yel[3])
    put(px, x0 + 8, y0 + 6, org[3])
    put(px, x0 + 9, y0 + 6, org[2])
    put(px, x0 + 10, y0 + 6, org[0])

    # Scaly pineapple barrel front face (dy = 7..18)
    for dy in range(7, 17):
        y = y0 + dy
        if dy <= 14:
            left_x, right_x = 0, 10
        else:
            left_x, right_x = 1, 9
        put(px, x0 + left_x, y, org[0])
        put(px, x0 + right_x, y, org[0])

        for dx in range(left_x + 1, right_x):
            is_scale = ((dx + dy) % 2 == 0)
            if is_scale:
                if dx <= 2:
                    col = org[5] if dy <= 11 else org[4]
                elif dx <= 5:
                    col = org[4] if dy <= 12 else org[3]
                elif dx <= 7:
                    col = org[3] if dy <= 13 else org[2]
                else:
                    col = org[2]
            else:
                if dx <= 3:
                    col = mos[2] if dy in (9, 13) else org[2]
                elif dx <= 6:
                    col = org[1]
                else:
                    col = mos[1] if dy == 12 else org[1]
            put(px, x0 + dx, y, col)

    # Bottom taper (dy = 17, 18)
    put(px, x0 + 2, y0 + 17, org[0])
    put(px, x0 + 3, y0 + 17, org[3])
    put(px, x0 + 4, y0 + 17, org[2])
    put(px, x0 + 5, y0 + 17, org[3])
    put(px, x0 + 6, y0 + 17, org[1])
    put(px, x0 + 7, y0 + 17, org[2])
    put(px, x0 + 8, y0 + 17, org[0])
    hline(px, x0 + 3, x0 + 7, y0 + 18, org[0])


def make_pineapple_peel_cup():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    ced = PAL["cedar"]
    wod = PAL["wood"]
    asp = PAL["asphalt"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    org = PAL["orange"]

    # Contact shadow under low board
    hline(px, 3, 28, 29, asp[0])
    put(px, 2, 29, asp[1])
    put(px, 29, 29, asp[1])
    put(px, 2, 28, asp[1])
    put(px, 29, 28, asp[1])

    # Low wooden display board: top plane y=16..24, front face y=25..28
    hline(px, 2, 29, 16, ced[0])
    for y in range(17, 25):
        put(px, 1, y, ced[0])
        put(px, 30, y, ced[0])
        for x in range(2, 30):
            base = ced[5] if x < 23 else ced[4]
            if y == 17 and x < 24:
                base = ced[6]
            elif y == 24:
                base = ced[6] if x < 20 else ced[5]
            put(px, x, y, base)

    # Subtle wood grain on board top plane
    hline(px, 4, 11, 19, ced[6])
    hline(px, 19, 26, 20, ced[4])
    hline(px, 5, 14, 23, ced[4])
    hline(px, 20, 27, 18, ced[4])

    # Front thickness of low board (y=25..28)
    put(px, 1, 25, ced[0])
    hline(px, 2, 20, 25, ced[4])
    hline(px, 21, 29, 25, ced[3])
    put(px, 30, 25, ced[0])

    for y in (26, 27):
        put(px, 1, y, ced[0])
        for x in range(2, 30):
            if x < 12:
                col = ced[2]
            elif x < 22:
                col = wod[4]
            else:
                col = ced[1]
            put(px, x, y, col)
        put(px, 30, y, wod[0])

    # Board end-grain / wood knots on front face
    put(px, 6, 26, ced[3])
    put(px, 7, 26, ced[3])
    put(px, 15, 27, ced[1])
    put(px, 16, 27, ced[1])
    put(px, 24, 26, wod[2])
    hline(px, 2, 29, 28, wod[0])

    # Cast shadows of cups and crown on board top surface
    rect(px, 4, 21, 12, 23, ced[3])
    rect(px, 20, 21, 28, 23, ced[3])
    rect(px, 12, 21, 19, 24, ced[2])

    # Draw left and right upright hollow pineapple cups
    draw_pineapple_cup_unit(px, 2, 4)
    draw_pineapple_cup_unit(px, 19, 4)

    # Single spiky green crown laid on the board between the two cups (x=10..21, y=10..24)
    # Back-center & upper radiating spikes
    crown_pixels = [
        # Central tall spike pointing back-up
        (15, 10, fol[0]), (16, 10, fol[0]),
        (15, 11, fol[0]), (16, 11, fol[6]), (17, 11, fol[0]),
        (14, 12, fol[0]), (15, 12, fol[6]), (16, 12, fol[5]), (17, 12, fol[0]),
        # Upper-left spike
        (12, 11, fol[0]),
        (12, 12, fol[0]), (13, 12, fol[6]), (14, 12, fol[0]),
        (12, 13, fol[0]), (13, 13, fol[5]), (14, 13, fol[4]),
        # Upper-right spike
        (19, 11, fol[0]),
        (17, 12, fol[0]), (18, 12, fol[5]), (19, 12, fol[0]),
        (17, 13, fol[3]), (18, 13, fol[4]), (19, 13, fol[0]),
        # Upper core merge (y=13..15)
        (15, 13, fol[5]), (16, 13, fol[4]),
        (13, 14, fol[0]), (14, 14, fol[5]), (15, 14, fol[4]), (16, 14, fol[3]), (17, 14, fol[4]), (18, 14, fol[0]),
        # Mid-left splaying spike
        (10, 15, fol[0]), (11, 15, fol[0]), (12, 15, fol[6]), (13, 15, fol[5]),
        (11, 16, fol[0]), (12, 16, fol[5]), (13, 16, fol[4]),
        # Mid-right splaying spike
        (18, 15, fol[4]), (19, 15, fol[5]), (20, 15, fol[0]), (21, 15, fol[0]),
        (18, 16, fol[3]), (19, 16, fol[4]), (20, 16, fol[0]),
        # Mid rosette core (y=15..18)
        (14, 15, fol[2]), (15, 15, fol[5]), (16, 15, fol[4]), (17, 15, fol[2]),
        (14, 16, fol[5]), (15, 16, fol[6]), (16, 16, fol[4]), (17, 16, fol[3]),
        (12, 17, fol[0]), (13, 17, fol[2]), (14, 17, fol[4]), (15, 17, fol[5]),
        (16, 17, fol[3]), (17, 17, fol[2]), (18, 17, fol[3]), (19, 17, fol[0]),
        # Lower-left & lower-right laid leaves on board (y=18..21)
        (10, 19, fol[0]), (11, 18, fol[0]), (12, 18, fol[6]), (13, 18, fol[5]),
        (11, 19, fol[5]), (12, 19, fol[4]), (13, 19, fol[3]),
        (11, 20, fol[0]), (12, 20, fol[0]), (13, 20, fol[2]),
        (18, 18, fol[4]), (19, 18, fol[5]), (20, 18, fol[0]), (21, 19, fol[0]),
        (18, 19, fol[2]), (19, 19, fol[3]), (20, 19, fol[4]),
        (18, 20, fol[1]), (19, 20, fol[0]), (20, 20, fol[0]),
        # Lower center leaf sheaf leading into cut crown stalk
        (14, 18, fol[2]), (15, 18, fol[6]), (16, 18, fol[4]), (17, 18, fol[2]),
        (14, 19, fol[4]), (15, 19, fol[5]), (16, 19, fol[3]), (17, 19, fol[1]),
        (13, 21, fol[0]), (14, 20, fol[3]), (15, 20, fol[4]), (16, 20, fol[3]), (17, 20, fol[2]), (18, 21, fol[0]),
        (14, 21, fol[2]), (15, 21, fol[3]), (16, 21, fol[2]), (17, 21, fol[1]),
        # Severed golden-brown pineapple crown base resting on board at front (y=22..24)
        (13, 22, org[0]), (14, 22, yel[4]), (15, 22, yel[5]), (16, 22, yel[3]), (17, 22, org[2]), (18, 22, org[0]),
        (13, 23, org[0]), (14, 23, yel[3]), (15, 23, yel[4]), (16, 23, org[3]), (17, 23, org[1]), (18, 23, org[0]),
        (14, 24, org[0]), (15, 24, org[0]), (16, 24, org[0]), (17, 24, org[0]),
    ]
    for x, y, col in crown_pixels:
        put(px, x, y, col)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-market-radish-fan-crate
# Three large white radishes fan out of a low red crate, their green tops
# rising behind the rim and one tapered root hanging over the front.
# ---------------------------------------------------------------------------
def draw_leaf_cluster(px, cx, cy, lean):
    fol = PAL["foliage"]
    grn = PAL["green"]

    # Lush scalloped radish leaf plume
    for dy in range(-5, 4):
        for dx in range(-4, 5):
            sx = dx - (dy * lean) // 3
            dist = sx * sx + (dy * 1.15) * (dy * 1.15)
            if dist <= 15.5:
                x, y = cx + dx, cy + dy
                if dist >= 10.5:
                    put(px, x, y, fol[0])
                elif sx == 0 and dy >= -3:
                    put(px, x, y, grn[5] if dy < 1 else fol[6])
                elif sx < 0 and dy < 0:
                    put(px, x, y, fol[6] if (x + y) % 2 == 0 else fol[5])
                elif sx <= 1 and dy <= 1:
                    put(px, x, y, fol[4])
                else:
                    put(px, x, y, fol[3] if dy < 1 else fol[2])


def make_radish_fan_crate():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    asp = PAL["asphalt"]
    red = PAL["red"]
    mpl = PAL["maple"]
    wht = PAL["white"]
    mid = PAL["midori"]
    fol = PAL["foliage"]
    grn = PAL["green"]

    # Contact shadow
    hline(px, 4, 27, 29, asp[0])
    put(px, 3, 29, asp[1])
    put(px, 28, 29, asp[1])
    put(px, 3, 28, asp[1])
    put(px, 28, 28, asp[1])

    # 1. Green radish tops rising behind the back rim (y=1..12)
    draw_leaf_cluster(px, 8, 7, -1)
    draw_leaf_cluster(px, 23, 7, 1)
    draw_leaf_cluster(px, 15, 6, 0)

    # Extra crisp serrated radish leaf tips & dark separations between the 3 plumes
    extra_greens = [
        (5, 2, fol[0]), (6, 2, fol[0]), (5, 3, fol[0]), (6, 3, fol[6]), (7, 3, fol[5]), (8, 3, fol[0]),
        (25, 2, fol[0]), (26, 2, fol[0]), (23, 3, fol[0]), (24, 3, fol[5]), (25, 3, fol[4]), (26, 3, fol[0]),
        (15, 1, fol[0]), (16, 1, fol[0]), (14, 2, fol[0]), (15, 2, fol[6]), (16, 2, fol[5]), (17, 2, fol[0]),
        # Deep separation grooves between left, center, and right leaf bunches
        (11, 5, fol[1]), (11, 6, fol[1]), (12, 7, fol[1]), (12, 8, fol[2]),
        (20, 5, fol[1]), (20, 6, fol[1]), (19, 7, fol[1]), (19, 8, fol[1]),
        # Bright midrib stems feeding into the 3 radish crowns
        (9, 8, grn[5]), (10, 9, grn[5]),
        (15, 7, grn[5]), (15, 8, grn[5]), (16, 8, fol[6]),
        (22, 8, fol[6]), (21, 9, grn[5]),
    ]
    for x, y, col in extra_greens:
        put(px, x, y, col)

    # 2. Low red crate back rim, side top planes, and dark interior (y=11..18)
    hline(px, 4, 27, 11, mpl[0])
    hline(px, 4, 27, 12, red[2])
    rect(px, 6, 12, 25, 18, mpl[0])
    rect(px, 7, 13, 24, 18, mpl[1])

    # Left side wall 3/4 top rim (x=3..5, y=12..18)
    for y in range(12, 19):
        put(px, 3, y, mpl[0])
        put(px, 4, y, red[5] if y < 16 else red[4])
        put(px, 5, y, mpl[0])

    # Right side wall 3/4 top rim (x=26..28, y=12..18)
    for y in range(12, 19):
        put(px, 26, y, mpl[0])
        put(px, 27, y, red[3] if y < 16 else red[2])
        put(px, 28, y, mpl[0])

    # Re-poke leaf stems slightly overlapping back rim so tops clearly connect to radishes
    for x in (9, 10, 15, 16, 21, 22):
        put(px, x, 10, fol[4] if x % 2 else grn[5])
        put(px, x, 11, fol[3] if x % 2 else fol[5])
    put(px, 8, 11, fol[0])
    put(px, 11, 11, fol[0])
    put(px, 14, 10, fol[0])
    put(px, 17, 10, fol[0])
    put(px, 20, 11, fol[0])
    put(px, 23, 11, fol[0])

    # 3. Left large white radish fanning forward-left inside crate (y=10..18)
    left_rows = [
        (10, 8, 12, True),
        (11, 7, 13, True),
        (12, 6, 13, False),
        (13, 6, 12, False),
        (14, 5, 12, False),
        (15, 5, 11, False),
        (16, 5, 11, False),
        (17, 5, 10, False),
        (18, 5, 10, False),
    ]
    for y, x1, x2, is_neck in left_rows:
        put(px, x1, y, mid[2] if is_neck else wht[0])
        put(px, x2, y, mid[2] if is_neck else wht[0])
        for x in range(x1 + 1, x2):
            pos = x - (x1 + 1)
            span = max(1, (x2 - 1) - (x1 + 1))
            if is_neck:
                col = mid[7] if pos <= span // 2 else mid[6]
            else:
                if pos == 0:
                    col = wht[6]
                elif pos <= span // 2:
                    col = wht[5]
                elif pos < span:
                    col = wht[4]
                else:
                    col = wht[2]
            put(px, x, y, col)
    # Subtle root dimples on left radish
    put(px, 8, 14, wht[3])
    put(px, 7, 16, wht[3])

    # 4. Right large white radish fanning forward-right inside crate (y=10..18)
    right_rows = [
        (10, 19, 23, True),
        (11, 18, 24, True),
        (12, 18, 25, False),
        (13, 19, 25, False),
        (14, 19, 26, False),
        (15, 20, 26, False),
        (16, 20, 26, False),
        (17, 21, 26, False),
        (18, 21, 26, False),
    ]
    for y, x1, x2, is_neck in right_rows:
        put(px, x1, y, mid[2] if is_neck else wht[0])
        put(px, x2, y, mid[2] if is_neck else wht[0])
        for x in range(x1 + 1, x2):
            pos = x - (x1 + 1)
            span = max(1, (x2 - 1) - (x1 + 1))
            if is_neck:
                col = mid[7] if pos == 0 else mid[6]
            else:
                if pos == 0:
                    col = wht[6]
                elif pos == 1:
                    col = wht[5]
                elif pos < span:
                    col = wht[4]
                else:
                    col = wht[2]
            put(px, x, y, col)
    put(px, 23, 14, wht[3])
    put(px, 24, 16, wht[3])

    # 5. Low red crate front wall (y=18..28, x=3..28)
    hline(px, 3, 28, 18, mpl[0])
    put(px, 3, 19, mpl[0])
    hline(px, 4, 14, 19, red[5])
    hline(px, 15, 22, 19, red[4])
    hline(px, 23, 27, 19, red[3])
    put(px, 28, 19, mpl[0])

    for y in range(20, 28):
        put(px, 3, y, mpl[0])
        put(px, 28, y, mpl[0])
        if y == 24:
            # Slat gap between upper and lower front planks, broken by corner posts
            put(px, 4, y, red[3])
            put(px, 5, y, red[2])
            hline(px, 6, 25, y, mpl[0])
            put(px, 26, y, red[2])
            put(px, 27, y, red[1])
        else:
            for x in range(4, 28):
                if x in (4, 5):
                    col = red[4] if y < 24 else red[3]
                elif x in (26, 27):
                    col = red[2] if y < 24 else red[1]
                elif x < 14:
                    col = red[3] if y in (20, 25) else red[2]
                elif x < 22:
                    col = red[3] if y == 20 else red[2]
                else:
                    col = red[2] if y == 20 else red[1]
                put(px, x, y, col)

    # Corner post vertical seams and nail heads
    vline(px, 6, 20, 27, mpl[1])
    vline(px, 25, 20, 27, mpl[0])
    for nx, ny in ((4, 21), (4, 26), (27, 21), (27, 26)):
        put(px, nx, ny, mpl[0])
    hline(px, 3, 28, 28, mpl[0])

    # 6. Center large white radish bulging forward + tapered root hanging over the front!
    # Cast shadow of overhanging root on red crate planks
    for sy in range(20, 24):
        put(px, 18, sy, mpl[0])
    put(px, 17, 24, mpl[0])
    put(px, 17, 25, mpl[0])
    put(px, 16, 26, mpl[0])

    center_rows = [
        (9, 13, 18, "top"),
        (10, 12, 19, "neck"),
        (11, 12, 19, "neck2"),
        (12, 11, 20, "body"),
        (13, 11, 20, "body"),
        (14, 11, 20, "body"),
        (15, 11, 20, "body"),
        (16, 12, 19, "body"),
        (17, 12, 19, "body"),
        (18, 12, 19, "body"),
        (19, 12, 18, "taper"),
        (20, 13, 18, "taper"),
        (21, 13, 17, "taper"),
        (22, 13, 17, "taper"),
        (23, 14, 17, "taper"),
        (24, 14, 16, "tip"),
        (25, 14, 16, "tip2"),
    ]
    for y, x1, x2, kind in center_rows:
        if kind == "top":
            hline(px, x1, x2, y, mid[1])
            put(px, 15, y, grn[5])
            put(px, 16, y, fol[5])
            continue
        out_col = mid[2] if kind == "neck" else wht[0]
        put(px, x1, y, out_col)
        put(px, x2, y, out_col)
        inner_w = (x2 - 1) - (x1 + 1) + 1
        for i, x in enumerate(range(x1 + 1, x2)):
            if kind == "neck":
                col = mid[7] if i < inner_w // 2 else mid[6]
            elif kind == "neck2":
                col = wht[6] if i == 0 else (mid[7] if i < inner_w - 1 else mid[5])
            elif kind in ("tip", "tip2"):
                col = wht[5] if kind == "tip" else wht[4]
            else:
                if i == 0:
                    col = wht[6]
                elif i <= max(1, inner_w // 2 - 1):
                    col = wht[6] if y < 17 else wht[5]
                elif i < inner_w - 1:
                    col = wht[5] if i < inner_w - 2 else wht[4]
                else:
                    col = wht[2]
            put(px, x, y, col)

    # Fine 1px tapered root tip hanging at y=26
    put(px, 15, 26, wht[0])

    # Subtle horizontal rootlet scars on center radish
    put(px, 16, 13, wht[3])
    put(px, 17, 13, wht[3])
    put(px, 14, 16, wht[4])
    put(px, 15, 16, wht[3])
    put(px, 15, 20, wht[3])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-market-caramel-apple-block
# Three glossy red candy apples stand at staggered heights in a low drilled
# timber block, their short sticks leaving clear gaps beneath the fruit.
# ---------------------------------------------------------------------------
def draw_glossy_candy_apple(px, x0, y0):
    red = PAL["red"]
    mpl = PAL["maple"]
    wht = PAL["white"]
    pnk = PAL["pink"]
    wod = PAL["wood"]

    # 9x9 glossy red candy apple in 3/4 top-down view
    # Row widths:
    # dy=0: dx=2..6 (5px)
    # dy=1: dx=1..7 (7px)
    # dy=2..5: dx=0..8 (9px plump shoulders)
    # dy=6..7: dx=1..7 (7px lower taper)
    # dy=8: dx=2..6 (5px glossy candy drip base)
    spans = {
        0: (2, 6),
        1: (1, 7),
        2: (0, 8),
        3: (0, 8),
        4: (0, 8),
        5: (0, 8),
        6: (1, 7),
        7: (1, 7),
        8: (2, 6),
    }

    for dy, (lx, rx) in spans.items():
        y = y0 + dy
        for dx in range(lx, rx + 1):
            x = x0 + dx
            is_border = (dx == lx or dx == rx or dy == 0 or dy == 8)
            if not is_border and dy == 1 and dx in (1, 7):
                is_border = True
            if not is_border and dy == 2 and dx in (0, 8):
                is_border = True
            if not is_border and dy == 5 and dx in (0, 8):
                is_border = True
            if not is_border and dy == 7 and dx in (1, 7):
                is_border = True

            if is_border:
                col = red[0] if (dx + dy) <= 6 else mpl[0]
            else:
                # Base spherical candy shading (lit from top-left)
                dist_tl = (dx - 2.2) ** 2 + (dy - 2.5) ** 2
                if dist_tl < 3.2:
                    col = red[4]
                elif dist_tl < 11.5:
                    col = red[3]
                elif dist_tl < 22.0:
                    col = red[2]
                else:
                    col = red[1]
            put(px, x, y, col)

    # 3/4 top-plane apple crown basin & dimple (dy=1..2)
    put(px, x0 + 3, y0 + 1, red[4])
    put(px, x0 + 4, y0 + 1, wod[2])  # tiny top calyx/stem dimple center
    put(px, x0 + 5, y0 + 1, red[3])
    put(px, x0 + 3, y0 + 2, red[2])
    put(px, x0 + 4, y0 + 2, mpl[1])  # curved dark-ruby 3/4 crown hollow
    put(px, x0 + 5, y0 + 2, red[1])
    put(px, x0 + 6, y0 + 2, red[3])

    # High-contrast glossy candy window highlight on upper-left cheek
    put(px, x0 + 2, y0 + 2, wht[6])
    put(px, x0 + 1, y0 + 3, wht[6])
    put(px, x0 + 2, y0 + 3, pnk[5])
    put(px, x0 + 1, y0 + 4, pnk[5])

    # Secondary glossy Fresnel rim bounce on lower-left curve
    put(px, x0 + 2, y0 + 6, pnk[4])
    put(px, x0 + 3, y0 + 6, red[4])

    # Thick pooled candy bead collar at bottom around the stick entry (dy=8)
    put(px, x0 + 3, y0 + 7, red[3])
    put(px, x0 + 4, y0 + 7, red[4])
    put(px, x0 + 5, y0 + 7, red[2])
    put(px, x0 + 3, y0 + 8, mpl[0])
    put(px, x0 + 4, y0 + 8, red[2])
    put(px, x0 + 5, y0 + 8, mpl[0])


def make_caramel_apple_block():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    asp = PAL["asphalt"]
    ced = PAL["cedar"]
    wod = PAL["wood"]
    crm = PAL["cream"]

    # Contact shadow under timber block
    hline(px, 2, 29, 30, asp[0])
    put(px, 1, 30, asp[1])
    put(px, 30, 30, asp[1])
    put(px, 1, 29, asp[1])
    put(px, 30, 29, asp[1])

    # 1. Low drilled timber block: top plane y=18..23 (6px), front face y=24..29 (6px)
    hline(px, 2, 29, 18, ced[0])
    for y in range(19, 24):
        put(px, 1, y, ced[0])
        put(px, 30, y, ced[0])
        for x in range(2, 30):
            if y == 23:
                col = ced[6] if x < 21 else ced[5]
            elif y == 19 and x < 18:
                col = ced[6]
            else:
                col = ced[5] if x < 23 else ced[4]
            put(px, x, y, col)

    # Subtle planed wood grain on top plane
    hline(px, 3, 9, 20, ced[6])
    hline(px, 17, 23, 22, ced[4])
    hline(px, 23, 28, 20, ced[4])

    # Cast shadows on timber block top plane directly under the 3 elevated apples
    rect(px, 3, 20, 8, 22, ced[3])
    rect(px, 13, 19, 18, 21, ced[3])
    rect(px, 23, 21, 28, 23, ced[3])

    # Empty extra drilled peg holes on the timber block top plane (proves "drilled block")
    put(px, 10, 21, wod[0])
    put(px, 11, 21, wod[1])
    put(px, 10, 22, ced[6])
    put(px, 20, 19, wod[0])
    put(px, 21, 19, wod[1])
    put(px, 20, 20, ced[6])

    # Occupied drilled socket holes for the 3 sticks
    for hx, hy in ((5, 21), (15, 19), (25, 22)):
        put(px, hx - 1, hy, wod[0])
        put(px, hx, hy, wod[0])
        put(px, hx + 1, hy, wod[0])
        put(px, hx, hy + 1, ced[6])

    # Front face of thick timber block (y=24..29)
    put(px, 1, 24, ced[0])
    hline(px, 2, 14, 24, ced[4])
    hline(px, 15, 23, 24, ced[3])
    hline(px, 24, 29, 24, ced[2])
    put(px, 30, 24, wod[0])

    for y in range(25, 29):
        put(px, 1, y, wod[0])
        put(px, 30, y, wod[0])
        for x in range(2, 30):
            if x < 11:
                col = wod[5] if y < 27 else ced[2]
            elif x < 21:
                col = wod[4] if y < 28 else wod[3]
            else:
                col = wod[3] if y < 27 else wod[2]
            put(px, x, y, col)

    # Timber grain lines, growth rings, and end-checks on front face
    hline(px, 3, 9, 26, ced[3])
    hline(px, 12, 19, 27, wod[3])
    hline(px, 14, 17, 25, ced[2])
    hline(px, 22, 28, 26, wod[2])
    put(px, 8, 27, wod[2])
    put(px, 9, 27, wod[3])
    put(px, 21, 25, wod[2])
    put(px, 21, 26, wod[2])
    hline(px, 2, 29, 29, wod[0])

    # 2. Three short wooden sticks rising from drilled holes, leaving clear gaps under each apple
    # Left stick: apple at y=5..13 -> stick visible y=14..21 (4px open sky + 3px block top)
    # Center stick: apple at y=2..10 -> stick visible y=11..19 (7px open sky + 1px block top)
    # Right stick: apple at y=7..15 -> stick visible y=16..22 (2px open sky + 4px block top)
    sticks = [
        (5, 14, 21),
        (15, 11, 19),
        (25, 16, 22),
    ]
    for cx, y_top, y_bot in sticks:
        for y in range(y_top, y_bot + 1):
            put(px, cx - 1, y, ced[0])
            # Slight dark shadow right under the apple collar at y_top
            if y == y_top:
                put(px, cx, y, ced[4])
            else:
                put(px, cx, y, crm[5])
            put(px, cx + 1, y, wod[1] if y < y_bot else wod[0])

    # 3. Three glossy red candy apples at clearly staggered heights (y=5, y=3, y=7)
    # Re-trim center stick top by 1px for y0=3..11 so stick length is crisp and short (y=12..19)
    put(px, 14, 11, (0, 0, 0, 0))
    put(px, 15, 11, (0, 0, 0, 0))
    put(px, 16, 11, (0, 0, 0, 0))
    put(px, 15, 12, ced[4])

    draw_glossy_candy_apple(px, 1, 5)    # Left: medium height (y=5..13)
    draw_glossy_candy_apple(px, 11, 3)   # Center: tallest height (y=3..11)
    draw_glossy_candy_apple(px, 21, 7)   # Right: lowest height (y=7..15), still 2px sky + 4px block gap!

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-pineapple-peel-cup": make_pineapple_peel_cup(),
        "fa-market-radish-fan-crate": make_radish_fan_crate(),
        "fa-market-caramel-apple-block": make_caramel_apple_block(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()