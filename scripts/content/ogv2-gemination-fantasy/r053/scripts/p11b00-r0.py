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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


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


def draw_anvil_iron_board():
    """48x32 3/4 top-down wooden ironing board on folding X-legs with anvil horn,
    cream cloth cover, broad copper heel, and heavy flatiron resting on top."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    orange = PAL["orange"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under the folding X-leg feet (opaque pixels only)
    hline(img, 17, 22, 27, pavement[0])
    hline(img, 34, 39, 27, pavement[0])
    hline(img, 15, 22, 28, pavement[0])
    hline(img, 33, 39, 28, pavement[0])
    hline(img, 13, 38, 29, pavement[0])
    hline(img, 14, 20, 30, pavement[0])
    hline(img, 32, 37, 30, pavement[0])
    hline(img, 14, 19, 29, ink[0])
    hline(img, 33, 37, 29, ink[0])

    # 2. Recessed back pair of folding black iron X-legs (3/4 depth offset right & up)
    back_pts_a = []
    back_pts_b = []
    for x in range(18, 38):
        ya = int(round(19 + (x - 18) * 8.0 / 19.0))
        yb = int(round(27 - (x - 18) * 8.0 / 19.0))
        back_pts_a.append((x, ya))
        back_pts_b.append((x, yb))

    for x, y in back_pts_a + back_pts_b:
        for dy in (-1, 0, 1):
            put(img, x, y + dy, kuro[0])
    for x, y in back_pts_b:
        put(img, x, y, kuro[1])
    for x, y in back_pts_a:
        put(img, x, y, kuro[2] if x < 28 else kuro[1])

    # 3. 3/4 floor foot bars connecting front and back X-leg tips
    left_foot = [(15, 29), (16, 29), (17, 28), (18, 28), (19, 27)]
    right_foot = [(34, 29), (35, 29), (36, 28), (37, 28), (38, 27)]
    for x, y in left_foot + right_foot:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    put(img, x + dx, y + dy, kuro[0])
    for x, y in left_foot:
        put(img, x, y, kuro[3])
    for x, y in right_foot:
        put(img, x, y, kuro[3] if x < 37 else kuro[2])

    # 4. Foreground folding black iron X-legs
    front_pts_a = []
    front_pts_b = []
    for x in range(15, 36):
        ya = int(round(19 + (x - 15) * 10.0 / 20.0))
        yb = int(round(29 - (x - 15) * 10.0 / 20.0))
        front_pts_a.append((x, ya))
        front_pts_b.append((x, yb))

    for x, y in front_pts_b + front_pts_a:
        for dy in (-1, 0, 1):
            put(img, x, y + dy, kuro[0])
        put(img, x - 1, y, kuro[0])
        put(img, x + 1, y, kuro[0])

    for x, y in front_pts_b:
        put(img, x, y, kuro[3] if x <= 25 else kuro[2])
    for x, y in front_pts_a:
        put(img, x, y, kuro[4] if x <= 25 else kuro[3])

    # Copper center hinge rivet on the X-leg intersection
    rect(img, 24, 23, 26, 25, kuro[0])
    put(img, 25, 24, orange[4])
    put(img, 26, 24, orange[2])

    # Under-board wooden mounting cleats for folding frame
    rect(img, 14, 18, 19, 19, wood[0])
    hline(img, 15, 18, 18, wood[2])
    rect(img, 32, 18, 37, 19, wood[0])
    hline(img, 33, 36, 18, wood[2])

    # 5. Main Wooden Ironing Board + Padded Cream Cloth Cover (x=12..37, y=7..18)
    for x in range(12, 38):
        y_top = 8 if x <= 13 else 7
        # Wooden plank visible beneath the cloth cover (y=16..18)
        put(img, x, 18, wood[0])
        put(img, x, 17, wood[4] if x < 26 else wood[3])
        put(img, x, 16, cedar[4] if x < 24 else wood[5])
        if x in (16, 22, 29, 34):
            put(img, x, 16, wood[4])
            put(img, x + 1, 17, wood[2])

        # Draped cream cloth cover & stitched/pleated lower hem (y_top..15)
        put(img, x, y_top, cream[0])
        for y in range(y_top + 1, 15):
            if y == y_top + 1:
                put(img, x, y, cream[6] if x < 30 else cream[5])
            elif y <= 12:
                put(img, x, y, cream[5] if (x < 26 and y <= 10) else cream[4])
            elif y == 13:
                put(img, x, y, cream[4])
            else:
                put(img, x, y, cream[3])

        # Subtle quilted weave dots on padded cloth top plane
        if (x % 4 == 1) and 14 <= x <= 26:
            put(img, x, 10, cream[4])
            put(img, x + 2, 12, cream[3])

        # Scalloped/gathered cloth edge wrapping over the wooden frame at y=15
        put(img, x, 15, cream[1] if (x % 3 != 0) else cream[2])
        if x % 3 == 0:
            put(img, x, 14, cream[2])

    # 6. Tapered Dwarven Anvil Horn Nose (x=2..12, y=8..17)
    # Forged iron collar seam at x=12
    vline(img, 12, 8, 17, steel[0])
    vline(img, 12, 9, 15, steel[2])
    put(img, 12, 10, steel[5])
    put(img, 12, 14, steel[4])

    horn_slices = {
        11: (8, 14, 16, 17),
        10: (8, 14, 16, 17),
        9: (9, 13, 15, 16),
        8: (9, 13, 15, 16),
        7: (9, 13, 14, 15),
        6: (10, 13, 14, 15),
        5: (10, 12, 13, 14),
        4: (10, 12, 13, 14),
        3: (11, 12, 13, 14),
    }
    for x, (yt, y_flat_end, y_side_end, yb) in horn_slices.items():
        put(img, x, yt, steel[0])
        for y in range(yt + 1, y_flat_end + 1):
            if y == yt + 1:
                put(img, x, y, steel[5] if x >= 5 else steel[4])
            else:
                put(img, x, y, steel[4] if y == yt + 2 else steel[3])
        for y in range(y_flat_end + 1, y_side_end + 1):
            put(img, x, y, steel[2] if y == y_flat_end + 1 else steel[1])
        put(img, x, yb, steel[0])

    # Blunt forged horn tip at x=2
    vline(img, 2, 11, 13, steel[0])
    put(img, 3, 11, steel[4])
    put(img, 3, 12, steel[3])

    # Anvil hardy hole near horn shoulder (x=9..10, y=11..12)
    rect(img, 9, 11, 10, 12, steel[0])
    put(img, 10, 12, steel[2])
    put(img, 10, 13, steel[5])

    # 7. Broad Copper Heel Plate / Iron Rest at right end (x=38..45, y=7..18)
    draw.rectangle([38, 7, 44, 18], fill=orange[3], outline=orange[0])
    vline(img, 45, 8, 17, orange[0])
    vline(img, 44, 8, 14, orange[3])
    vline(img, 44, 15, 17, orange[1])
    vline(img, 38, 8, 17, orange[0])

    # Top copper plane highlights & cooling slots
    hline(img, 39, 43, 8, orange[5])
    put(img, 44, 8, orange[4])
    rect(img, 39, 9, 43, 13, orange[4])
    hline(img, 39, 44, 14, orange[5])

    # Perforated heat-vent slots on copper heel
    hline(img, 40, 43, 10, orange[1])
    hline(img, 40, 43, 12, orange[1])
    put(img, 40, 10, orange[0])
    put(img, 40, 12, orange[0])

    # Front copper apron bevel & corner rivets
    hline(img, 39, 44, 15, orange[2])
    rect(img, 39, 16, 44, 17, orange[1])
    put(img, 39, 16, orange[4])
    put(img, 43, 16, orange[4])
    put(img, 38, 9, orange[4])
    put(img, 38, 13, orange[4])

    # 8. Heavy Cast-Iron Flatiron (sad-iron) resting on top of the cloth cover (x=26..36, y=3..12)
    # Soft contact shadow cast onto the cream cloth pad
    hline(img, 28, 36, 13, cream[2])
    put(img, 37, 11, cream[2])
    put(img, 37, 12, cream[2])

    # Triangular heavy iron base pointing left
    hline(img, 30, 35, 8, kuro[0])
    hline(img, 28, 36, 9, kuro[0])
    hline(img, 30, 34, 9, steel[5])
    put(img, 29, 9, steel[4])
    put(img, 35, 9, kuro[4])

    hline(img, 26, 36, 10, kuro[0])
    put(img, 27, 10, steel[5])
    hline(img, 28, 33, 10, kuro[4])
    hline(img, 34, 35, 10, kuro[3])

    hline(img, 27, 36, 11, kuro[0])
    hline(img, 28, 31, 11, kuro[3])
    hline(img, 32, 35, 11, kuro[2])

    hline(img, 28, 36, 12, kuro[0])

    # Arched D-handle with open window at y=6 and wooden grip at y=3..5
    # Front and rear iron handle posts
    vline(img, 29, 5, 8, kuro[0])
    vline(img, 30, 5, 8, kuro[4])
    vline(img, 35, 5, 8, kuro[2])
    vline(img, 36, 5, 8, kuro[0])
    # Clear open air window inside the handle loop above the board (x=31..34, y=6)
    for x in range(31, 35):
        img.putpixel((x, 6), (0, 0, 0, 0))
    hline(img, 31, 34, 7, cream[0])

    # Turned wooden handle grip at top (y=3..5)
    hline(img, 30, 35, 3, wood[0])
    hline(img, 31, 34, 4, wood[6])
    put(img, 33, 4, wood[5])
    put(img, 34, 4, wood[5])
    hline(img, 31, 34, 5, wood[0])
    put(img, 30, 4, kuro[4])
    put(img, 35, 4, kuro[3])

    return img


def draw_cog_waffle_stove():
    """32x32 3/4 top-down squat red iron stove with rear-right chimney pipe and
    open hinged gear-toothed round waffle press showing a golden cog waffle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    red = PAL["red"]
    maple = PAL["maple"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    wood = PAL["wood"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under squat stove feet (opaque pixels only)
    hline(img, 6, 28, 28, pavement[0])
    hline(img, 5, 29, 29, pavement[0])
    hline(img, 6, 28, 30, pavement[0])
    hline(img, 5, 9, 30, ink[0])
    hline(img, 25, 29, 30, ink[0])
    hline(img, 9, 25, 29, ink[0])

    # 2. Squat Red Iron Stove Top Plane (3/4 view, x=5..29, y=13..20)
    hline(img, 7, 27, 13, red[0])
    hline(img, 6, 28, 14, red[0])
    hline(img, 7, 15, 14, red[5])
    hline(img, 16, 27, 14, red[4])

    for y in range(15, 19):
        put(img, 5, y, red[0])
        put(img, 6, y, red[5] if y <= 16 else red[4])
        # Recessed dark cast-iron cooktop deck
        for x in range(7, 28):
            put(img, x, y, kuro[1] if (y == 15 or x == 7) else kuro[2])
        put(img, 28, y, red[2])
        put(img, 29, y, red[0])

    # Front top bevel & overhanging lip of the stove top
    put(img, 5, 19, red[0])
    hline(img, 6, 14, 19, red[5])
    hline(img, 15, 22, 19, red[4])
    hline(img, 23, 28, 19, red[3])
    put(img, 29, 19, red[0])

    put(img, 5, 20, red[0])
    hline(img, 6, 16, 20, red[3])
    hline(img, 17, 24, 20, red[2])
    hline(img, 25, 28, 20, red[1])
    put(img, 29, 20, red[0])

    # 3. Squat Red Stove Front Body & Four Splayed Feet (x=5..29, y=21..30)
    for y in range(21, 28):
        put(img, 6, y, red[0])
        put(img, 28, y, red[0])
        for x in range(7, 28):
            if y == 21:
                put(img, x, y, red[1] if x < 22 else maple[1])
            elif x == 7:
                put(img, x, y, red[4])
            elif x <= 17:
                put(img, x, y, red[3])
            elif x <= 23:
                put(img, x, y, red[2])
            else:
                put(img, x, y, red[1])

    # Base molding at y=27..28
    put(img, 5, 27, red[0])
    hline(img, 6, 15, 27, red[3])
    hline(img, 16, 23, 27, red[2])
    hline(img, 24, 28, 27, red[1])
    put(img, 29, 27, red[0])
    hline(img, 6, 28, 28, red[0])

    # Left & right splayed cabriole stove legs (y=28..30)
    rect(img, 5, 28, 8, 30, red[0])
    put(img, 6, 28, red[4])
    put(img, 7, 28, red[3])
    put(img, 6, 29, red[3])
    put(img, 7, 29, red[2])

    rect(img, 26, 28, 29, 30, red[0])
    put(img, 27, 28, red[2])
    put(img, 28, 28, red[1])
    put(img, 27, 29, red[1])
    put(img, 28, 29, maple[1])

    # Asymmetric Front Details: left-offset firebox door + right recessed side panel
    rect(img, 9, 22, 16, 26, kuro[0])
    rect(img, 10, 23, 15, 25, kuro[2])
    vline(img, 10, 23, 25, kuro[3])
    # Left door hinges
    put(img, 8, 23, kuro[3])
    put(img, 8, 25, kuro[3])
    # Warm glowing ember draft slits inside firebox door
    put(img, 11, 24, yellow[4])
    put(img, 11, 25, orange[3])
    put(img, 13, 24, yellow[4])
    put(img, 13, 25, orange[3])
    # Brass door latch on right edge of firebox door
    put(img, 15, 24, orange[5])
    put(img, 16, 24, orange[3])

    # Right side stamped enamel panel with copper draft slider (breaks any symmetry)
    rect(img, 19, 22, 26, 26, red[1])
    rect(img, 20, 23, 25, 25, maple[2])
    hline(img, 20, 25, 26, red[2])
    put(img, 22, 24, orange[4])
    put(img, 23, 24, orange[2])

    # 4. Rear-Right Cast-Iron Chimney Pipe (x=23..27, y=1..16)
    # Mounting flange on back-right of stove top
    hline(img, 23, 27, 16, kuro[0])
    hline(img, 22, 28, 15, kuro[0])
    hline(img, 23, 27, 15, kuro[3])
    put(img, 23, 15, kuro[5])
    put(img, 26, 15, kuro[4])

    for y in range(2, 15):
        put(img, 23, y, kuro[0])
        put(img, 24, y, kuro[5])
        put(img, 25, y, kuro[3])
        put(img, 26, y, kuro[1])
        put(img, 27, y, kuro[0])

    # Riveted pipe collar band at y=8
    put(img, 24, 8, steel[5])
    put(img, 25, 8, kuro[4])
    put(img, 26, 8, kuro[2])

    # 3/4 hollow pipe mouth at top (y=1..3)
    hline(img, 24, 26, 1, kuro[0])
    hline(img, 24, 26, 2, ink[0])
    put(img, 24, 3, steel[5])
    put(img, 25, 3, kuro[5])
    put(img, 26, 3, kuro[3])

    # 5. Lower Round Waffle Plate resting flat on stove top (x=7..20, y=14..20)
    for y in range(14, 21):
        for x in range(7, 21):
            dx = (x - 13.5) / 6.8
            dy = (y - 17.0) / 3.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.08:
                if d2 > 0.74:
                    put(img, x, y, kuro[0])
                else:
                    put(img, x, y, kuro[4] if (x + y < 30) else kuro[2])

    # Protruding cog teeth along front rim of lower plate
    for tx in (10, 12, 14, 16, 18):
        put(img, tx, 20, kuro[3] if tx <= 14 else kuro[2])
        put(img, tx, 21, kuro[0])

    # Golden Cog-Shaped Baked Waffle inside the lower plate (x=9..18, y=15..19)
    for y in range(15, 20):
        x_start, x_end = (10, 17) if y in (15, 19) else (9, 18)
        for x in range(x_start, x_end + 1):
            if y == 15:
                put(img, x, y, yellow[5] if x <= 14 else yellow[4])
            elif y == 19:
                put(img, x, y, orange[3] if (x % 2 == 0) else yellow[3])
            else:
                put(img, x, y, yellow[5] if (x + y) % 2 == 0 else yellow[4])

    # Toasted deep waffle pockets on the golden waffle
    for py in (16, 18):
        for px in (10, 12, 14, 16):
            put(img, px, py, orange[2] if py == 18 else yellow[2])
    # Golden cog-tooth notches around waffle perimeter
    put(img, 8, 17, orange[4])
    put(img, 19, 17, orange[3])

    # Lower waffle-iron wooden handle extending front-left (x=2..7, y=17..21)
    put(img, 7, 17, kuro[0])
    put(img, 7, 18, kuro[4])
    put(img, 7, 19, kuro[0])
    hline(img, 2, 6, 18, wood[0])
    put(img, 2, 19, wood[0])
    hline(img, 3, 5, 19, wood[6])
    put(img, 6, 19, kuro[3])
    put(img, 2, 20, wood[0])
    hline(img, 3, 5, 20, wood[4])
    put(img, 6, 20, wood[0])
    hline(img, 2, 5, 21, wood[0])

    # 6. Rear Hinge + Upright Open Gear-Toothed Waffle Lid (x=7..20, y=0..13)
    # Hinge knuckle joining lower and upper plates at back
    rect(img, 12, 13, 15, 14, kuro[0])
    hline(img, 13, 14, 13, steel[4])
    hline(img, 13, 14, 14, kuro[3])

    # Circular upright cast-iron lid centered at (13.5, 6.5), leaving x=21..22 open air before chimney
    for y in range(1, 13):
        for x in range(8, 20):
            dx = x - 13.5
            dy = y - 6.5
            d2 = dx * dx + dy * dy
            if d2 <= 35.5:
                if d2 > 25.5:
                    put(img, x, y, kuro[0])
                else:
                    put(img, x, y, steel[4] if (x + y <= 19) else kuro[3])

    # Protruding radial gear/cog teeth around the upright circular lid
    # Top (N) cog tooth
    hline(img, 13, 14, 0, kuro[0])
    put(img, 12, 0, kuro[0])
    put(img, 15, 0, kuro[0])
    put(img, 13, 1, steel[5])
    put(img, 14, 1, steel[4])

    # NE cog tooth
    put(img, 18, 1, kuro[0])
    put(img, 19, 2, kuro[0])
    put(img, 18, 2, kuro[4])

    # Right (E) cog tooth (reaches x=20, preserving clean 2px transparent gap x=21..22 to chimney)
    vline(img, 20, 6, 7, kuro[0])
    put(img, 19, 5, kuro[0])
    put(img, 19, 8, kuro[0])
    put(img, 19, 6, kuro[3])
    put(img, 19, 7, kuro[2])

    # SE cog tooth
    put(img, 19, 10, kuro[0])
    put(img, 18, 11, kuro[0])
    put(img, 18, 10, kuro[2])

    # SW cog tooth
    put(img, 8, 10, kuro[0])
    put(img, 9, 11, kuro[0])
    put(img, 9, 10, kuro[3])

    # Left-lower (WSW) cog tooth
    vline(img, 7, 7, 8, kuro[0])
    put(img, 8, 7, steel[4])
    put(img, 8, 8, kuro[4])

    # NW cog tooth
    put(img, 9, 1, kuro[0])
    put(img, 8, 2, kuro[0])
    put(img, 9, 2, steel[5])

    # 3x3 matrix of 9 deep 2x2 square waffle pockets inside the upright lid (x=10..17, y=3..10)
    # Raised cast-iron waffle ribs at x=12, 15 and y=5, 8
    for x in range(10, 18):
        put(img, x, 5, steel[4] if x <= 14 else kuro[4])
        put(img, x, 8, kuro[4] if x <= 13 else kuro[3])
    for y in range(3, 11):
        put(img, 12, y, steel[4] if y <= 7 else kuro[4])
        put(img, 15, y, kuro[4] if y <= 6 else kuro[3])

    # Rib intersection highlights
    put(img, 12, 5, steel[5])
    put(img, 15, 5, steel[4])
    put(img, 12, 8, steel[4])

    # Carve the 9 deep 2x2 square pockets (eliminates any two-eye pareidolia)
    pocket_xs = [10, 13, 16]
    pocket_ys = [3, 6, 9]
    for py in pocket_ys:
        for px in pocket_xs:
            put(img, px, py, ink[0])
            put(img, px + 1, py, kuro[0])
            put(img, px, py + 1, kuro[0])
            put(img, px + 1, py + 1, kuro[2])

    # Upper lid wooden handle jutting out to the upper-left (x=2..8, y=3..6)
    hline(img, 2, 6, 3, wood[0])
    put(img, 7, 4, kuro[0])
    put(img, 2, 4, wood[0])
    hline(img, 3, 5, 4, wood[6])
    put(img, 6, 4, wood[5])
    put(img, 7, 5, kuro[4])
    put(img, 8, 5, steel[4])
    put(img, 2, 5, wood[0])
    hline(img, 3, 5, 5, wood[4])
    put(img, 6, 5, kuro[3])
    hline(img, 2, 7, 6, wood[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-anvil-iron-board", (48, 32), draw_anvil_iron_board()),
        ("fa-dwarven-cog-waffle-stove", (32, 32), draw_cog_waffle_stove()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()