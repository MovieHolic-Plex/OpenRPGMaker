import math
import os
from pathlib import Path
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
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def line_px(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_pitch_cake_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    straw = PAL["straw"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadow under the straw & pitch stack
    hline(img, 3, 28, 14, ink[1])
    hline(img, 5, 26, 14, ink[0])
    hline(img, 6, 25, 15, ink[1])
    hline(img, 9, 22, 15, ink[0])

    # 2. Straw bedding poking out all around the base
    rect(img, 3, 10, 28, 13, straw[1])
    hline(img, 2, 29, 12, straw[0])
    hline(img, 3, 28, 13, straw[0])

    # Left straw wisps
    straw_left = [
        (2, 9, straw[0]), (3, 9, straw[3]),
        (1, 11, straw[0]), (2, 11, straw[4]), (3, 11, straw[5]),
        (1, 12, straw[0]), (2, 12, straw[3]), (3, 12, straw[2]),
        (1, 13, straw[0]), (2, 13, straw[4]), (3, 13, straw[3]), (4, 13, straw[5]),
        (2, 14, straw[0]), (3, 14, straw[2]), (4, 14, straw[3]),
    ]
    for x, y, c in straw_left:
        px(img, x, y, c)

    # Right straw wisps
    straw_right = [
        (28, 9, straw[3]), (29, 9, straw[0]),
        (28, 10, straw[4]), (29, 10, straw[3]), (30, 10, straw[0]),
        (28, 11, straw[2]), (29, 11, straw[4]), (30, 11, straw[0]),
        (27, 12, straw[4]), (28, 12, straw[5]), (29, 12, straw[2]), (30, 12, straw[0]),
        (26, 13, straw[4]), (27, 13, straw[3]), (28, 13, straw[2]), (29, 13, straw[0]),
        (26, 14, straw[2]), (27, 14, straw[0]),
    ]
    for x, y, c in straw_right:
        px(img, x, y, c)

    # Front golden straw stalks peeking beneath slabs
    front_stalks = [
        (5, 13, straw[4]), (6, 14, straw[3]), (7, 14, straw[0]),
        (8, 13, straw[3]), (9, 14, straw[4]), (10, 14, straw[5]), (11, 14, straw[0]),
        (17, 13, straw[4]), (18, 13, straw[5]), (19, 14, straw[3]), (20, 14, straw[0]),
        (20, 13, straw[3]), (21, 13, straw[4]), (22, 13, straw[5]), (23, 14, straw[3]),
        (24, 13, straw[2]), (25, 13, straw[4]), (25, 14, straw[2]),
    ]
    for x, y, c in front_stalks:
        px(img, x, y, c)

    # 3. Bottom-Right Slab (staggered back-right: x=16..28, y=5..12)
    rect(img, 16, 5, 28, 12, kuro[0])
    px(img, 28, 5, (0, 0, 0, 0))
    px(img, 27, 5, kuro[0])
    # Top plane (y=6..8)
    rect(img, 17, 6, 27, 8, kuro[2])
    hline(img, 22, 26, 6, kuro[4])
    px(img, 24, 6, kuro[5])
    px(img, 25, 6, kuro[5])
    hline(img, 23, 27, 7, kuro[3])
    px(img, 26, 7, kuro[4])
    # Front bevel of bottom-right slab (y=8)
    hline(img, 18, 26, 8, kuro[4])
    hline(img, 21, 24, 8, kuro[5])
    px(img, 27, 8, kuro[3])
    # Front face of bottom-right slab (y=9..11)
    rect(img, 17, 9, 27, 11, kuro[1])
    hline(img, 20, 25, 10, kuro[2])
    hline(img, 22, 24, 10, kuro[3])
    vline(img, 27, 9, 11, kuro[0])
    hline(img, 17, 27, 12, kuro[0])

    # 4. Bottom-Left Slab (staggered forward-left: x=3..17, y=6..13)
    rect(img, 3, 6, 17, 13, kuro[0])
    px(img, 3, 6, straw[1])
    px(img, 3, 6, (0, 0, 0, 0))
    hline(img, 4, 16, 6, kuro[0])
    # Top plane (y=7..9)
    rect(img, 4, 7, 16, 9, kuro[2])
    hline(img, 4, 8, 7, kuro[5])
    px(img, 5, 7, kuro[6])
    px(img, 6, 7, kuro[6])
    px(img, 4, 8, kuro[5])
    hline(img, 5, 7, 8, kuro[4])
    # Cast shadow from top slab onto bottom-left slab
    rect(img, 8, 7, 16, 8, kuro[1])
    # Front bevel of bottom-left slab (y=9)
    hline(img, 4, 8, 9, kuro[6])
    px(img, 5, 9, kuro[7])
    hline(img, 9, 15, 9, kuro[4])
    px(img, 16, 9, kuro[3])
    # Front face of bottom-left slab (y=10..12)
    rect(img, 4, 10, 16, 12, kuro[1])
    hline(img, 5, 9, 10, kuro[2])
    hline(img, 5, 10, 11, kuro[3])
    hline(img, 6, 8, 11, kuro[4])
    vline(img, 16, 10, 12, kuro[0])
    hline(img, 4, 16, 13, kuro[0])

    # 5. Top Slab (centered staggered atop both: x=8..23, y=1..9) with chipped upper corner
    # Base block before carving upper-right chip
    rect(img, 8, 2, 22, 9, kuro[0])
    hline(img, 9, 18, 1, kuro[0])

    # Intact top plane (x=9..18, y=2..5)
    rect(img, 9, 2, 18, 5, kuro[2])
    hline(img, 9, 15, 2, kuro[5])
    hline(img, 10, 13, 2, kuro[6])
    hline(img, 16, 17, 2, kuro[4])
    px(img, 9, 3, kuro[5])
    px(img, 9, 4, kuro[4])
    # Glossy reflection band across top plane
    hline(img, 11, 15, 3, kuro[4])
    px(img, 12, 3, kuro[5])
    px(img, 13, 3, kuro[5])
    hline(img, 10, 12, 4, kuro[1])
    hline(img, 13, 16, 4, kuro[3])
    # Front bevel of top slab (y=5)
    hline(img, 9, 18, 5, kuro[5])
    hline(img, 10, 14, 5, kuro[6])
    px(img, 11, 5, kuro[7])

    # Carve chipped upper-right corner (x=18..23, y=1..5)
    for cx in range(19, 24):
        for cy in range(1, 4):
            px(img, cx, cy, (0, 0, 0, 0))
    px(img, 22, 2, (0, 0, 0, 0))
    px(img, 23, 4, (0, 0, 0, 0))
    # Dark outer outline of the fractured corner
    px(img, 18, 1, kuro[0])
    px(img, 19, 2, kuro[0])
    px(img, 20, 2, kuro[0])
    px(img, 21, 3, kuro[0])
    px(img, 22, 3, kuro[0])
    px(img, 22, 4, kuro[0])
    vline(img, 23, 5, 8, kuro[0])
    # Sharp bright conchoidal fracture ridge & glossy facets inside chip
    px(img, 18, 2, kuro[7])
    px(img, 18, 3, kuro[6])
    px(img, 19, 3, kuro[5])
    px(img, 20, 3, kuro[4])
    px(img, 19, 4, kuro[7])
    px(img, 20, 4, kuro[5])
    px(img, 21, 4, kuro[3])
    px(img, 19, 5, kuro[4])
    px(img, 20, 5, kuro[6])
    px(img, 21, 5, kuro[4])
    px(img, 22, 5, kuro[2])

    # Front face of top slab (y=6..8, x=9..22)
    rect(img, 9, 6, 22, 8, kuro[1])
    hline(img, 10, 12, 7, kuro[3])
    px(img, 11, 7, kuro[4])
    hline(img, 19, 21, 6, kuro[2])
    vline(img, 22, 6, 8, kuro[0])
    hline(img, 9, 22, 9, kuro[0])

    # Small chipped pitch shard resting on right straw
    px(img, 25, 12, kuro[0])
    px(img, 26, 12, kuro[5])

    # 6. Thick hardened pitch drip flowing down the front (x=12..17, y=5..14)
    # Swollen lip at top slab edge
    px(img, 13, 5, kuro[6])
    px(img, 14, 5, kuro[7])
    px(img, 15, 5, kuro[5])
    px(img, 16, 5, kuro[3])
    # Drip column & bulbous teardrop bottom
    vline(img, 12, 7, 13, kuro[0])
    vline(img, 17, 8, 13, kuro[0])
    hline(img, 13, 16, 14, kuro[0])
    # Interior fill of thick drip
    rect(img, 13, 6, 16, 13, kuro[1])
    vline(img, 13, 6, 10, kuro[5])
    px(img, 13, 7, kuro[6])
    vline(img, 14, 6, 10, kuro[2])
    px(img, 14, 8, kuro[3])
    vline(img, 16, 6, 12, kuro[0])
    px(img, 16, 11, kuro[1])
    px(img, 16, 12, kuro[1])
    # High-gloss specular reflection on the bulbous hardened drop
    px(img, 13, 11, kuro[7])
    px(img, 14, 11, kuro[6])
    px(img, 13, 12, kuro[6])
    px(img, 14, 12, kuro[4])
    px(img, 15, 12, kuro[2])
    px(img, 14, 13, kuro[2])
    px(img, 15, 13, kuro[3])

    # Secondary smaller hardened bead beside main drip
    px(img, 18, 6, kuro[5])
    px(img, 18, 7, kuro[6])
    px(img, 18, 8, kuro[2])
    px(img, 19, 7, kuro[0])
    px(img, 19, 8, kuro[0])
    px(img, 18, 9, kuro[0])

    return img


def draw_hammock_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    cream = PAL["cream"]
    straw = PAL["straw"]

    # Geometry of the 3 corners in 3/4 view:
    # Corner A (front-left): top=(4, 9), base=(4, 23), teak foot y=23..28
    # Corner B (front-right): top=(21, 13), base=(21, 25), teak foot y=25..30
    # Corner C (back-right): top=(27, 3), base=(27, 18), teak foot y=18..23

    # 1. Soft opaque contact shadows under the 3 feet and bin underside
    draw = ImageDraw.Draw(img)
    draw.polygon([(5, 27), (20, 30), (28, 22), (16, 20)], fill=ink[1])
    rect(img, 2, 27, 7, 28, ink[1])
    hline(img, 3, 6, 28, ink[0])
    rect(img, 19, 29, 24, 30, ink[1])
    hline(img, 20, 23, 30, ink[0])
    rect(img, 25, 22, 30, 23, ink[1])
    hline(img, 26, 29, 23, ink[0])

    # 2. Deep visible triangular interior pocket (blue + navy ramps)
    # Fill upper triangle + area behind sagging cream front panel
    draw.polygon([(4, 9), (27, 3), (28, 12), (21, 16), (4, 15)], fill=navy[1])

    # Back-left inner pocket wall: x=4..26, sloping down from back rim (4,9)-(26,3)
    for x in range(5, 27):
        y_rim = int(round(9 + (3 - 9) * (x - 4) / 23.0))
        for dy in range(1, 12):
            y = y_rim + dy
            if y > 16:
                break
            if dy <= 2:
                c = blue[2] if x < 20 else blue[3]
            elif dy <= 4:
                c = blue[1] if x < 21 else blue[2]
            elif dy <= 6:
                c = blue[0] if x < 22 else blue[1]
            elif dy <= 8:
                c = navy[1]
            else:
                c = navy[0]
            px(img, x, y, c)

    # Back-right inner pocket wall (x=21..27, between C=(27,4) and B=(21,13)), catches top-left light
    for x in range(21, 28):
        y_top_edge = int(round(4 + (13 - 4) * (27 - x) / 6.0))
        y_back_crease = int(round(4 + (13 - 4) * (27 - x) / 11.0))
        for y in range(y_back_crease, y_top_edge + 2):
            depth = y - y_back_crease
            if depth <= 2:
                c = blue[3]
            elif depth <= 4:
                c = blue[2]
            elif depth <= 6:
                c = blue[1]
            else:
                c = navy[1]
            px(img, x, y, c)

    # Interior vertical corner seam plunging down from C=(26,4) into deep pocket
    line_px(img, 26, 4, 21, 14, navy[0])
    # Subtle interior cloth fold streaks plunging into pocket
    line_px(img, 10, 9, 13, 14, blue[0])
    line_px(img, 11, 9, 14, 13, blue[2])
    line_px(img, 17, 7, 17, 14, navy[0])
    line_px(img, 18, 7, 18, 12, blue[2])

    # 3. Rolled blue sailcloth back-top rim from A(4,9) to C(27,3)
    for x in range(4, 28):
        y_rim = int(round(9 + (3 - 9) * (x - 4) / 23.0))
        px(img, x, y_rim - 1, blue[0])
        px(img, x, y_rim, blue[5] if x < 20 else blue[4])
        px(img, x, y_rim + 1, blue[3] if x < 20 else blue[2])
        px(img, x, y_rim + 2, blue[0])

    # 4. Exterior Right Blue Sailcloth Side Wall: between B(21,13..25) and C(28,4..18)
    for x in range(21, 29):
        t = (x - 21) / 7.0
        y_top = int(round(13 + (4 - 13) * t))
        y_bot = int(round(25 + (18 - 25) * t))
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                c = blue[0]
            elif y == y_top + 1:
                c = blue[4] if x < 25 else blue[3]
            elif y == y_bot:
                c = blue[0]
            elif x == 28:
                c = blue[0]
            else:
                # Shaded right-facing sailcloth panel with diagonal tension fold
                if (x + y) % 7 in (0, 1) and y < y_bot - 2:
                    c = blue[2]
                elif y > y_bot - 3:
                    c = navy[1]
                else:
                    c = blue[1]
            px(img, x, y, c)

    # 5. Blue sailcloth structural frame around front corners & bottom sling hem
    for x in range(4, 22):
        t = (x - 4) / 17.0
        sag_bot = int(round(1.6 * math.sin(math.pi * t)))
        y_hem_bot = int(round(23 + 2 * t)) + sag_bot
        px(img, x, y_hem_bot, blue[0])
        px(img, x, y_hem_bot - 1, blue[2] if x < 14 else blue[1])
        px(img, x, y_hem_bot - 2, blue[3] if x < 13 else blue[2])

    # Left blue sailcloth side gusset at Corner A (x=3..6, y=9..23)
    for y in range(9, 24):
        px(img, 3, y, blue[0])
        px(img, 4, y, blue[4] if y < 18 else blue[3])
        px(img, 5, y, blue[3] if y < 18 else blue[2])
    # Right front seam blue sailcloth trim at Corner B (x=20..22, y=13..25)
    for y in range(13, 26):
        px(img, 21, y, blue[2] if y < 19 else blue[1])
        px(img, 22, y, blue[0])

    # 6. Cream front panel sagging between Corner A (5,10) and Corner B (20,13)
    for x in range(5, 21):
        t = (x - 5) / 15.0
        sag_top = 3.4 * math.sin(math.pi * t)
        y_top = int(round(10 + 3.0 * t + sag_top))
        sag_bot = 1.6 * math.sin(math.pi * ((x - 4) / 17.0))
        y_bot = int(round(23 + 2.0 * ((x - 4) / 17.0) + sag_bot)) - 2

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                c = cream[0]
            elif y == y_top + 1:
                c = cream[6] if x < 15 else cream[5]
            elif y == y_bot:
                c = cream[0]
            elif x == 5:
                c = cream[0] if y > y_top + 1 else cream[5]
            elif x == 20:
                c = cream[0]
            else:
                # Base lighting from top-left + two sagging catenary fold ripples
                rel_y = y - y_top
                fold1 = int(round(3.0 + 1.5 * math.sin(math.pi * t)))
                fold2 = int(round(6.0 + 1.8 * math.sin(math.pi * t)))
                if rel_y == fold1:
                    c = cream[3] if x < 14 else cream[2]
                elif rel_y == fold1 + 1:
                    c = cream[5] if x < 15 else cream[4]
                elif rel_y == fold2:
                    c = cream[2] if x > 9 else cream[3]
                elif rel_y == fold2 + 1 and y < y_bot - 1:
                    c = cream[4] if x < 15 else cream[3]
                else:
                    if x < 11 and y < y_bot - 2:
                        c = cream[5]
                    elif x < 16 and y < y_bot - 1:
                        c = cream[4]
                    else:
                        c = cream[3]
            px(img, x, y, c)

    # Brass/rope corner grommets holding the sagging cream panel at A and B
    px(img, 5, 10, straw[0])
    px(img, 6, 11, straw[4])
    px(img, 20, 13, straw[0])
    px(img, 19, 14, straw[4])

    # 7. Three short teak feet & matching teak corner caps holding the bin open
    # Foot 1: Front-Left (x=3..6, y=23..28)
    rect(img, 3, 23, 6, 28, wood[0])
    px(img, 4, 23, wood[5])
    px(img, 5, 23, wood[4])
    vline(img, 4, 24, 27, wood[6])
    px(img, 4, 27, wood[5])
    vline(img, 5, 24, 27, wood[3])
    px(img, 5, 24, wood[4])
    # Corner A top teak cap (x=3..5, y=7..9)
    rect(img, 3, 7, 5, 9, wood[0])
    px(img, 4, 8, wood[6])
    px(img, 4, 9, wood[4])

    # Foot 2: Front-Right (x=19..23, y=25..30)
    rect(img, 20, 25, 23, 30, wood[0])
    px(img, 21, 25, wood[5])
    px(img, 22, 25, wood[3])
    vline(img, 21, 26, 29, wood[5])
    px(img, 21, 29, wood[4])
    vline(img, 22, 26, 29, wood[2])
    px(img, 22, 26, wood[3])
    # Corner B top teak cap (x=20..22, y=11..13)
    rect(img, 20, 11, 22, 13, wood[0])
    px(img, 21, 12, wood[5])
    px(img, 21, 13, wood[3])

    # Foot 3: Back-Right (x=26..29, y=18..22)
    rect(img, 26, 18, 29, 22, wood[0])
    px(img, 27, 18, wood[4])
    px(img, 28, 18, wood[2])
    vline(img, 27, 19, 21, wood[4])
    vline(img, 28, 19, 21, wood[2])
    # Corner C top teak cap (x=26..28, y=2..4)
    rect(img, 26, 2, 28, 4, wood[0])
    px(img, 27, 3, wood[5])

    return img


def draw_single_citron(img, cx, cy, variant):
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]

    # Large knobbly yellow citron (~10px wide, ~14px tall)
    # Row widths / offsets around cx, cy (cy is vertical center ~10)
    if variant == 0:
        spans = {
            -6: (-1, 1),
            -5: (-3, 2),
            -4: (-4, 3),
            -3: (-4, 4),
            -2: (-5, 4),
            -1: (-4, 4),
             0: (-5, 4),
             1: (-4, 5),
             2: (-4, 4),
             3: (-4, 4),
             4: (-3, 3),
             5: (-3, 2),
             6: (-2, 2),
        }
        knobs = [(-2, -3), (1, -3), (-3, -1), (0, -1), (2, 0), (-2, 2), (1, 2), (-1, 4)]
        stem = (cx - 1, cy - 6)
    elif variant == 1:
        spans = {
            -7: (-1, 1),
            -6: (-2, 2),
            -5: (-4, 3),
            -4: (-4, 4),
            -3: (-5, 4),
            -2: (-4, 5),
            -1: (-5, 4),
             0: (-5, 5),
             1: (-4, 4),
             2: (-5, 4),
             3: (-4, 4),
             4: (-3, 3),
             5: (-3, 3),
             6: (-2, 2),
        }
        knobs = [(-1, -4), (2, -3), (-3, -2), (0, -1), (-2, 1), (2, 1), (0, 3), (-2, 3)]
        stem = (cx, cy - 7)
    else:
        spans = {
            -6: (0, 2),
            -5: (-2, 3),
            -4: (-3, 4),
            -3: (-4, 4),
            -2: (-4, 5),
            -1: (-4, 4),
             0: (-5, 4),
             1: (-4, 5),
             2: (-4, 4),
             3: (-3, 4),
             4: (-3, 3),
             5: (-2, 3),
             6: (-2, 2),
        }
        knobs = [(-1, -3), (2, -3), (-2, -1), (1, -1), (-3, 1), (0, 2), (2, 2), (0, 4)]
        stem = (cx + 1, cy - 6)

    # Fill base volume + outline
    ys = sorted(spans.keys())
    for dy in ys:
        x_min, x_max = spans[dy]
        for dx in range(x_min, x_max + 1):
            x = cx + dx
            y = cy + dy
            is_top_or_bot = (dy == ys[0]) or (dy == ys[-1])
            is_side = (dx == x_min) or (dx == x_max)
            # Check if vertical neighbor missing
            above_missing = (dy - 1 not in spans) or not (spans[dy - 1][0] <= dx <= spans[dy - 1][1])
            below_missing = (dy + 1 not in spans) or not (spans[dy + 1][0] <= dx <= spans[dy + 1][1])

            if is_top_or_bot or is_side or above_missing or below_missing:
                px(img, x, y, yellow[0])
            else:
                # Top-left directional sphere shading
                light_val = -dx * 0.9 - dy * 0.8
                if light_val >= 3.2:
                    c = yellow[5]
                elif light_val >= 1.0:
                    c = yellow[4]
                elif light_val >= -1.2:
                    c = yellow[3]
                elif light_val >= -3.2:
                    c = yellow[2]
                else:
                    c = yellow[1]
                px(img, x, y, c)

    # Stamp pronounced bumpy citron knobs (highlight top-left + dimple shadow bottom-right)
    for kdx, kdy in knobs:
        kx, ky = cx + kdx, cy + kdy
        light_area = (kdx + kdy) <= 0
        hi = yellow[5] if light_area else yellow[4]
        mid = yellow[4] if light_area else yellow[3]
        sh = yellow[2] if light_area else yellow[1]
        px(img, kx, ky, hi)
        px(img, kx + 1, ky, mid)
        px(img, kx, ky + 1, mid)
        px(img, kx + 1, ky + 1, sh)

    # Green stem / calyx button at crown
    sx, sy = stem
    px(img, sx, sy, foliage[0])
    px(img, sx, sy + 1, foliage[4])
    px(img, sx + 1, sy + 1, foliage[2])


def draw_citrus_cradle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    red = PAL["red"]
    straw = PAL["straw"]

    # 1. Opaque contact shadow beneath the carrying frame and four legs
    rect(img, 7, 27, 40, 28, ink[1])
    hline(img, 9, 38, 29, ink[1])
    rect(img, 7, 28, 11, 29, ink[0])
    rect(img, 36, 28, 40, 29, ink[0])
    rect(img, 8, 25, 11, 26, ink[1])
    rect(img, 37, 25, 40, 26, ink[1])

    # 2. Short back red wooden legs peeking behind frame
    rect(img, 8, 15, 11, 19, red[0])
    vline(img, 9, 15, 18, red[2])
    vline(img, 10, 15, 18, red[1])

    rect(img, 37, 15, 40, 19, red[0])
    vline(img, 38, 15, 18, red[2])
    vline(img, 39, 15, 18, red[1])

    # 3. Back horizontal red wooden carrying pole (x=2..46, y=11..15)
    # Blunt ends project at x=2..6 (left) and x=41..46 (right)
    rect(img, 2, 11, 46, 15, red[0])
    hline(img, 3, 44, 12, red[4])
    hline(img, 3, 9, 12, red[5])
    hline(img, 3, 44, 13, red[3])
    hline(img, 3, 44, 14, red[2])
    # Blunt left end face (x=2..3)
    vline(img, 3, 12, 14, red[4])
    px(img, 3, 12, red[5])
    # Blunt right end face (x=44..46)
    vline(img, 44, 12, 14, red[3])
    vline(img, 45, 12, 14, red[1])

    # 4. Red wooden crossbars forming 3 separate bays:
    # Bay 1: x=10..17, Bay 2: x=20..27, Bay 3: x=30..37
    # Left end beam (x=7..9, y=12..20)
    rect(img, 7, 12, 9, 20, red[0])
    vline(img, 8, 12, 20, red[4])
    vline(img, 9, 12, 20, red[3])
    vline(img, 10, 13, 19, red[0])

    # Interior divider 1 (x=18..19, y=12..20)
    vline(img, 18, 12, 20, red[3])
    vline(img, 19, 12, 20, red[2])

    # Interior divider 2 (x=28..29, y=12..20)
    vline(img, 28, 12, 20, red[3])
    vline(img, 29, 12, 20, red[2])

    # Right end beam (x=38..40, y=12..20)
    vline(img, 37, 13, 19, red[0])
    vline(img, 38, 12, 20, red[4])
    vline(img, 39, 12, 20, red[2])
    vline(img, 40, 12, 20, red[0])

    # Back rope lashings tied over the back pole for each of the 3 separate loops
    for bx in (10, 20, 30):
        for lx in (bx, bx + 6):
            px(img, lx, 11, straw[0])
            px(img, lx + 1, 11, straw[0])
            px(img, lx, 12, straw[5])
            px(img, lx + 1, 12, straw[3])
            px(img, lx, 13, straw[4])
            px(img, lx + 1, 13, straw[2])
            px(img, lx, 14, straw[2])
            px(img, lx + 1, 14, straw[1])

    # 5. Three large knobbly yellow citrons sitting in the three bays
    draw_single_citron(img, 14, 10, 0)
    draw_single_citron(img, 24, 10, 1)
    draw_single_citron(img, 34, 10, 2)

    # Re-establish clean red wooden divider tops visible between the 3 loops
    for dx in (18, 28):
        px(img, dx, 15, red[0])
        px(img, dx + 1, 15, red[0])
        vline(img, dx, 16, 20, red[4])
        vline(img, dx + 1, 16, 20, red[2])

    # 6. Front red wooden legs (x=7..10 and x=37..40, y=24..28)
    rect(img, 7, 24, 10, 28, red[0])
    vline(img, 8, 24, 27, red[4])
    vline(img, 9, 24, 27, red[2])

    rect(img, 37, 24, 40, 28, red[0])
    vline(img, 38, 24, 27, red[3])
    vline(img, 39, 24, 27, red[1])

    # 7. Front horizontal red wooden carrying pole (x=1..45, y=19..24)
    # Blunt ends project at x=1..6 (left) and x=41..45 (right)
    rect(img, 1, 19, 45, 24, red[0])
    hline(img, 2, 24, 20, red[5])
    hline(img, 25, 43, 20, red[4])
    hline(img, 2, 28, 21, red[4])
    hline(img, 29, 43, 21, red[3])
    hline(img, 2, 22, 22, red[3])
    hline(img, 23, 43, 22, red[2])
    hline(img, 2, 16, 23, red[2])
    hline(img, 17, 43, 23, red[1])
    # Blunt left end cap (x=1..2)
    vline(img, 2, 20, 23, red[4])
    px(img, 2, 20, red[5])
    # Blunt right end cap (x=43..45)
    vline(img, 43, 20, 23, red[3])
    vline(img, 44, 20, 23, red[1])

    # 8. Three separate braided rope loops cradling each citron & lashed to front pole
    for bx in (10, 20, 30):
        # Braided rope collar hugging the base of the citron (x=bx..bx+7, y=15..19)
        loop_Offsets = [0, 1, 2, 2, 2, 2, 1, 0]
        for i, dy in enumerate(loop_Offsets):
            rx = bx + i
            ry = 16 + dy
            px(img, rx, ry - 1, straw[0])
            # Alternating diagonal rope twist highlights
            if i % 2 == 0:
                px(img, rx, ry, straw[5])
                px(img, rx, ry + 1, straw[3])
            else:
                px(img, rx, ry, straw[3])
                px(img, rx, ry + 1, straw[2])
            px(img, rx, ry + 2, straw[0])

        # Vertical rope lashings wrapped over the front red pole on left & right of each loop
        for lx in (bx, bx + 6):
            px(img, lx, 19, straw[0])
            px(img, lx + 1, 19, straw[0])
            px(img, lx, 20, straw[5])
            px(img, lx + 1, 20, straw[4])
            px(img, lx, 21, straw[4])
            px(img, lx + 1, 21, straw[2])
            px(img, lx, 22, straw[3])
            px(img, lx + 1, 22, straw[1])
            px(img, lx, 23, straw[2])
            px(img, lx + 1, 23, straw[0])
            px(img, lx, 24, straw[0])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dockside-pitch-cake-stack", (32, 16), draw_pitch_cake_stack()),
        ("fa-cabin-corner-hammock-bin", (32, 32), draw_hammock_bin()),
        ("fa-dockside-citrus-cradle", (48, 32), draw_citrus_cradle()),
    ]

    for sprite_id, size, img in sprites:
        validate_image(img, size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()