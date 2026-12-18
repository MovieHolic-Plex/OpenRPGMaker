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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def rect_fill(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB ({r}, {g}, {b}) at ({x}, {y})")


def draw_cave_surveyor_map_knapsack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    moss = PAL["moss"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the backpack
    hspan(img, 27, 4, 27, asphalt[0])
    hspan(img, 28, 3, 28, asphalt[1])
    hspan(img, 28, 5, 26, asphalt[0])
    hspan(img, 29, 5, 26, asphalt[1])
    hspan(img, 29, 8, 23, asphalt[0])
    hspan(img, 30, 10, 21, asphalt[1])

    # 2. Left canvas side pocket (x=2..7, y=14..26) with 3/4 top flap
    for y in range(14, 27):
        for x in range(2, 8):
            if (x == 2 and y in (14, 26)):
                continue
            px(img, x, y, moss[0])
    # Top plane & mini-flap of left side pocket
    px(img, 3, 15, moss[5])
    px(img, 4, 15, moss[5])
    px(img, 5, 15, moss[4])
    px(img, 6, 15, moss[4])
    px(img, 3, 16, moss[4])
    px(img, 4, 16, moss[4])
    px(img, 5, 16, moss[3])
    px(img, 6, 16, moss[3])
    hspan(img, 17, 3, 6, moss[2])
    px(img, 4, 17, yellow[4])  # brass stud
    hspan(img, 18, 3, 6, moss[1])
    for y in range(19, 25):
        px(img, 3, y, moss[4])
        px(img, 4, y, moss[3])
        px(img, 5, y, moss[3])
        px(img, 6, y, moss[2])
    hspan(img, 25, 3, 6, moss[1])

    # 3. Right canvas side pocket (x=24..29, y=14..26) shaded darker on right
    for y in range(14, 27):
        for x in range(24, 30):
            if (x == 29 and y in (14, 26)):
                continue
            px(img, x, y, moss[0])
    px(img, 25, 15, moss[4])
    px(img, 26, 15, moss[4])
    px(img, 27, 15, moss[3])
    px(img, 28, 15, moss[3])
    px(img, 25, 16, moss[3])
    px(img, 26, 16, moss[3])
    px(img, 27, 16, moss[2])
    px(img, 28, 16, moss[2])
    hspan(img, 17, 25, 28, moss[1])
    px(img, 27, 17, yellow[3])  # brass stud
    px(img, 25, 18, moss[1])
    px(img, 26, 18, moss[1])
    px(img, 27, 18, moss[0])
    px(img, 28, 18, moss[0])
    for y in range(19, 25):
        px(img, 25, y, moss[2])
        px(img, 26, y, moss[2])
        px(img, 27, y, moss[1])
        px(img, 28, y, moss[1])
    px(img, 25, 25, moss[1])
    hspan(img, 25, 26, 28, moss[0])

    # 4. Main canvas backpack body (x=7..24, y=8..28)
    for y in range(8, 29):
        for x in range(7, 25):
            if (x in (7, 24) and y in (8, 28)):
                continue
            px(img, x, y, moss[0])

    # 3/4 Top plane of backpack (y=9..14)
    hspan(img, 9, 8, 23, moss[1])   # shadow directly behind/under map roll
    hspan(img, 10, 8, 20, moss[3])
    hspan(img, 10, 21, 23, moss[2])
    for y in range(11, 14):
        hspan(img, y, 8, 14, moss[5] if y in (11, 12) else moss[4])
        hspan(img, y, 15, 20, moss[4])
        hspan(img, y, 21, 23, moss[3])
    # Front ridge crease of top flap (y=14)
    hspan(img, 14, 8, 15, moss[5])
    hspan(img, 14, 16, 21, moss[4])
    hspan(img, 14, 22, 23, moss[3])

    # Front drop of top flap (y=15..18)
    for y in (15, 16):
        hspan(img, y, 8, 16, moss[3])
        hspan(img, y, 17, 23, moss[2])
    hspan(img, 17, 9, 14, moss[3])
    hspan(img, 17, 15, 22, moss[2])
    px(img, 8, 17, moss[0])
    px(img, 23, 17, moss[0])
    hspan(img, 18, 9, 22, moss[0])  # bottom stitched border of flap
    px(img, 8, 18, moss[2])
    px(img, 23, 18, moss[1])

    # Lower front canvas face (y=19..27)
    hspan(img, 19, 9, 22, moss[1])  # cast shadow under flap
    px(img, 8, 19, moss[2])
    px(img, 23, 19, moss[1])
    for y in range(20, 27):
        hspan(img, y, 8, 10, moss[3])
        hspan(img, y, 11, 18, moss[2])
        hspan(img, y, 19, 23, moss[1])
        if y <= 24:
            px(img, 8, y, moss[4])  # left edge highlight

    # Lower stitched pouch seam on front-left (x=9..15, y=21..26)
    hspan(img, 21, 9, 13, moss[4])
    hspan(img, 21, 14, 15, moss[3])
    for y in range(22, 26):
        hspan(img, y, 9, 12, moss[3])
        hspan(img, y, 13, 14, moss[2])
        px(img, 15, y, moss[1])
    hspan(img, 26, 9, 15, moss[1])
    hspan(img, 27, 8, 18, moss[1])
    hspan(img, 27, 19, 23, moss[0])

    # 5. Rolled-up map cylinder tied horizontally on top (x=4..26, y=2..9)
    hspan(img, 2, 6, 24, cream[0])
    hspan(img, 9, 6, 24, cream[0])

    # Left spiral roll end (x=4..8, y=3..8)
    px(img, 5, 3, cream[0])
    px(img, 6, 3, cream[5])
    px(img, 7, 3, cream[5])
    px(img, 8, 3, cream[1])

    px(img, 4, 4, cream[0])
    px(img, 5, 4, cream[5])
    px(img, 6, 4, cream[1])
    px(img, 7, 4, cream[4])
    px(img, 8, 4, cream[1])

    px(img, 4, 5, cream[0])
    px(img, 5, 5, cream[5])
    px(img, 6, 5, cream[0])  # inner spiral core
    px(img, 7, 5, cream[5])
    px(img, 8, 5, cream[1])

    px(img, 4, 6, cream[0])
    px(img, 5, 6, cream[3])
    px(img, 6, 6, cream[0])  # inner spiral core
    px(img, 7, 6, cream[4])
    px(img, 8, 6, cream[1])

    px(img, 4, 7, cream[0])
    px(img, 5, 7, cream[2])
    px(img, 6, 7, cream[3])
    px(img, 7, 7, cream[1])
    px(img, 8, 7, cream[0])

    px(img, 5, 8, cream[0])
    px(img, 6, 8, cream[2])
    px(img, 7, 8, cream[2])
    px(img, 8, 8, cream[1])

    # Cylindrical parchment body (x=9..24, y=3..8)
    hspan(img, 3, 9, 18, cream[5])
    hspan(img, 3, 19, 24, cream[4])
    hspan(img, 4, 9, 17, cream[6])
    hspan(img, 4, 18, 24, cream[5])
    hspan(img, 5, 9, 16, cream[5])
    hspan(img, 5, 17, 24, cream[4])
    hspan(img, 6, 9, 15, cream[4])
    hspan(img, 6, 16, 24, cream[3])
    hspan(img, 7, 9, 15, cream[3])
    hspan(img, 7, 16, 24, cream[2])
    hspan(img, 8, 9, 24, cream[1])

    # Right rounded cap of rolled map (x=25..26, y=3..8)
    px(img, 25, 3, cream[0])
    px(img, 25, 4, cream[4])
    px(img, 25, 5, cream[3])
    px(img, 25, 6, cream[2])
    px(img, 25, 7, cream[1])
    px(img, 25, 8, cream[0])
    for y in range(4, 8):
        px(img, 26, y, cream[0])

    # 6. Leather straps tying rolled map on top & buckling front flap
    # Left strap wrapping map roll (x=11..12, y=2..9)
    for x in (11, 12):
        px(img, x, 2, cha[1])
        px(img, x, 3, cha[5])
        px(img, x, 5, cha[5])
        px(img, x, 6, cha[4])
        px(img, x, 7, cha[3])
        px(img, x, 8, cha[2])
        px(img, x, 9, cha[0])
    px(img, 11, 4, cha[7])
    px(img, 12, 4, cha[6])
    # Subtle strap shadow on parchment at x=13
    for y, c in ((3, cream[3]), (4, cream[4]), (5, cream[3]), (6, cream[2]), (7, cream[1])):
        px(img, 13, y, c)

    # Left strap continuing over top plane and down front flap
    for y in range(10, 15):
        px(img, 11, y, cha[5] if y < 14 else cha[6])
        px(img, 12, y, cha[3] if y < 14 else cha[5])
    for y in (15, 16):
        px(img, 11, y, cha[4])
        px(img, 12, y, cha[2])
    # Single off-center brass buckle (x=10..13, y=17..19)
    px(img, 10, 17, yellow[5])
    px(img, 11, 17, yellow[4])
    px(img, 12, 17, yellow[4])
    px(img, 13, 17, yellow[2])
    px(img, 10, 18, yellow[4])
    px(img, 11, 18, cha[1])
    px(img, 12, 18, yellow[3])
    px(img, 13, 18, yellow[2])
    hspan(img, 19, 10, 13, yellow[2])
    px(img, 10, 19, yellow[3])
    # Strap tail below buckle
    for y in (20, 21):
        px(img, 11, y, cha[3])
        px(img, 12, y, cha[1])
    px(img, 11, 22, cha[0])
    px(img, 12, 22, cha[0])

    # Right strap wrapping map roll (x=19..20, y=2..9) & anchoring rope coil
    for x in (19, 20):
        px(img, x, 2, cha[1])
        px(img, x, 3, cha[4])
        px(img, x, 5, cha[4])
        px(img, x, 6, cha[3])
        px(img, x, 7, cha[2])
        px(img, x, 8, cha[1])
        px(img, x, 9, cha[0])
    px(img, 19, 4, cha[6])
    px(img, 20, 4, cha[5])
    for y, c in ((3, cream[3]), (4, cream[3]), (5, cream[2]), (6, cream[2]), (7, cream[1])):
        px(img, 21, y, c)
    for y in range(10, 14):
        px(img, 19, y, cha[4])
        px(img, 20, y, cha[2])
    # Brass D-ring mount at y=14 holding the hanging rope coil
    px(img, 19, 14, yellow[4])
    px(img, 20, 14, yellow[2])

    # 7. Hanging coil of braided rope on front-right (x=15..24, y=15..27)
    # Leather cinch loop at top of coil (y=15..16)
    px(img, 18, 15, cha[1])
    px(img, 19, 15, cha[5])
    px(img, 20, 15, cha[4])
    px(img, 21, 15, cha[1])

    # Top arc of rope coil (y=16..18)
    px(img, 16, 16, straw[0])
    px(img, 17, 16, straw[4])
    px(img, 18, 16, straw[5])
    px(img, 19, 16, cha[3])
    px(img, 20, 16, cha[2])
    px(img, 21, 16, straw[4])
    px(img, 22, 16, straw[3])
    px(img, 23, 16, straw[0])

    px(img, 15, 17, straw[0])
    px(img, 16, 17, straw[5])
    px(img, 17, 17, straw[4])
    px(img, 18, 17, straw[1])
    px(img, 19, 17, straw[4])
    px(img, 20, 17, straw[3])
    px(img, 21, 17, straw[1])
    px(img, 22, 17, straw[3])
    px(img, 23, 17, straw[2])
    px(img, 24, 17, straw[0])

    px(img, 15, 18, straw[0])
    px(img, 16, 18, straw[4])
    px(img, 17, 18, straw[5])
    px(img, 18, 18, straw[3])
    px(img, 19, 18, straw[0])  # top inner hole outline
    px(img, 20, 18, straw[0])
    px(img, 21, 18, straw[4])
    px(img, 22, 18, straw[3])
    px(img, 23, 18, straw[1])
    px(img, 24, 18, straw[0])

    # Left & right vertical braided rope sides with open canvas center (x=19..20, y=19..22)
    left_twists = [
        (straw[1], straw[4]),
        (straw[5], straw[3]),
        (straw[4], straw[1]),
        (straw[5], straw[4]),
    ]
    right_twists = [
        (straw[3], straw[2]),
        (straw[1], straw[3]),
        (straw[4], straw[2]),
        (straw[3], straw[1]),
    ]
    for idx, y in enumerate(range(19, 23)):
        c_l0, c_l1 = left_twists[idx]
        c_r0, c_r1 = right_twists[idx]
        px(img, 15, y, straw[0])
        px(img, 16, y, c_l0)
        px(img, 17, y, c_l1)
        px(img, 18, y, straw[0])
        # Open hole showing shaded canvas underneath
        px(img, 19, y, moss[1] if y > 19 else moss[0])
        px(img, 20, y, moss[1] if y > 19 else moss[0])
        px(img, 21, y, straw[0])
        px(img, 22, y, c_r0)
        px(img, 23, y, c_r1)
        px(img, 24, y, straw[0])

    # Bottom arc of rope coil (y=23..25)
    px(img, 15, 23, straw[0])
    px(img, 16, 23, straw[4])
    px(img, 17, 23, straw[3])
    px(img, 18, 23, straw[2])
    px(img, 19, 23, straw[0])
    px(img, 20, 23, straw[0])
    px(img, 21, 23, straw[3])
    px(img, 22, 23, straw[2])
    px(img, 23, 23, straw[1])
    px(img, 24, 23, straw[0])

    px(img, 16, 24, straw[0])
    px(img, 17, 24, straw[4])
    px(img, 18, 24, straw[1])
    px(img, 19, 24, straw[4])
    px(img, 20, 24, straw[3])
    px(img, 21, 24, straw[1])
    px(img, 22, 24, straw[2])
    px(img, 23, 24, straw[0])

    hspan(img, 25, 17, 22, straw[0])

    # Dangling rope tail below coil (x=16..19, y=25..27)
    px(img, 16, 25, straw[0])
    px(img, 17, 25, straw[4])
    px(img, 18, 25, straw[2])
    px(img, 16, 26, straw[0])
    px(img, 17, 26, straw[3])
    px(img, 18, 26, straw[1])
    px(img, 19, 26, straw[0])
    px(img, 17, 27, straw[0])
    px(img, 18, 27, straw[0])

    return img


def draw_slumped_shield_pannier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    brick = PAL["brick"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under basket and shield
    hspan(img, 27, 4, 27, asphalt[0])
    hspan(img, 28, 3, 28, asphalt[1])
    hspan(img, 28, 5, 26, asphalt[0])
    hspan(img, 29, 6, 26, asphalt[1])
    hspan(img, 29, 9, 25, asphalt[0])
    hspan(img, 30, 14, 24, asphalt[1])

    # 2. Woven wicker basket 3/4 top oval rim & recessed open mouth (x=2..27, y=5..12)
    rim_spans = {
        5: (7, 22),
        6: (4, 25),
        7: (3, 26),
        8: (2, 27),
        9: (2, 27),
        10: (2, 27),
        11: (2, 27),
        12: (3, 26),
    }
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            px(img, x, y, cedar[0])

    # Fill braided wicker rim texture inside outline
    for y in range(6, 13):
        x0, x1 = rim_spans[y]
        ix0 = x0 + 1
        ix1 = x1 - 1
        if y in (6, 12):
            ix0 += 1
            ix1 -= 1
        for x in range(ix0, ix1 + 1):
            twist = (x + y) % 3
            if x < 14:
                col = straw[5] if twist == 0 else (straw[4] if twist == 1 else cedar[4])
            elif x < 21:
                col = straw[4] if twist == 0 else (cedar[4] if twist == 1 else cedar[3])
            else:
                col = cedar[4] if twist == 0 else (cedar[3] if twist == 1 else cedar[2])
            if y == 12:
                col = cedar[3] if x < 16 else cedar[2]
            px(img, x, y, col)

    # Carve recessed dark oval basket opening (x=6..23, y=8..10)
    hspan(img, 7, 7, 22, wood[0])  # inner back rim lip
    for y, (mx0, mx1) in ((8, (7, 22)), (9, (7, 22)), (10, (8, 21))):
        px(img, mx0 - 1, y, wood[0])
        px(img, mx1 + 1, y, wood[0])
        for x in range(mx0, mx1 + 1):
            if y == 10:
                # Deep shadow right behind front wicker rim
                px(img, x, y, darkwood[0])
            elif x < 13:
                # Left inner wall in cast shadow from top-left light
                px(img, x, y, darkwood[1] if (x + y) % 2 == 0 else darkwood[0])
            else:
                # Right-back inner wicker wall catching angled top-left light
                px(img, x, y, wood[2] if (x + y) % 2 == 0 else wood[1])

    # 3. Woven wicker basket body (x=3..26, y=13..27)
    body_spans = {}
    for y in range(13, 23):
        body_spans[y] = (3, 26)
    for y in range(23, 26):
        body_spans[y] = (4, 25)
    body_spans[26] = (5, 24)
    body_spans[27] = (7, 22)

    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            px(img, x, y, cedar[0])

    # Under-rim shadow crease at y=13
    hspan(img, 13, 4, 15, cedar[1])
    hspan(img, 13, 16, 25, cedar[0])

    # Interlocking staggered wicker reed basketweave (y=14..25)
    for y in range(14, 26):
        x0, x1 = body_spans[y]
        row = (y - 14) // 2
        sub_y = (y - 14) % 2
        for x in range(x0 + 1, x1):
            phase = (x - 4 + (row % 2) * 2) % 4
            if x <= 11:
                if phase == 0:
                    c = cedar[2] if sub_y == 0 else cedar[1]
                elif phase == 1:
                    c = straw[5] if sub_y == 0 else straw[4]
                elif phase == 2:
                    c = straw[4] if sub_y == 0 else straw[3]
                else:
                    c = cedar[4] if sub_y == 0 else cedar[2]
            elif x <= 18:
                if phase == 0:
                    c = cedar[1]
                elif phase == 1:
                    c = straw[4] if sub_y == 0 else cedar[4]
                elif phase == 2:
                    c = cedar[4] if sub_y == 0 else cedar[3]
                else:
                    c = cedar[2]
            else:
                if phase == 0:
                    c = cedar[0]
                elif phase == 1:
                    c = cedar[3] if sub_y == 0 else cedar[2]
                elif phase == 2:
                    c = cedar[2] if sub_y == 0 else cedar[1]
                else:
                    c = cedar[1]
            if y >= 24 and c in (straw[5], straw[4]):
                c = cedar[4]
            px(img, x, y, c)

    # Bottom braided wicker foot at y=26
    for x in range(7, 23):
        px(img, x, 26, cedar[2] if (x % 2 == 0 and x < 16) else cedar[1])

    # 4. Arched leather carrying strap on top of basket (x=4..25, y=2..10)
    hspan(img, 2, 11, 18, brick[0])

    px(img, 9, 3, brick[0])
    px(img, 10, 3, brick[0])
    hspan(img, 3, 11, 14, brick[5])
    hspan(img, 3, 15, 18, brick[4])
    px(img, 19, 3, brick[0])
    px(img, 20, 3, brick[0])

    px(img, 8, 4, brick[0])
    px(img, 9, 4, brick[5])
    px(img, 10, 4, brick[5])
    hspan(img, 4, 11, 14, brick[4])
    hspan(img, 4, 15, 18, brick[3])
    px(img, 19, 4, brick[4])
    px(img, 20, 4, brick[3])
    px(img, 21, 4, brick[0])

    px(img, 7, 5, brick[0])
    px(img, 8, 5, brick[5])
    px(img, 9, 5, brick[4])
    hspan(img, 5, 10, 19, brick[0])  # underside outline of top strap arch
    px(img, 20, 5, brick[3])
    px(img, 21, 5, brick[4])
    px(img, 22, 5, brick[0])

    strap_legs = [
        (6, (6, brick[0]), (7, brick[5]), (8, brick[3]), (9, brick[0]),
            (20, brick[0]), (21, brick[2]), (22, brick[3]), (23, brick[0])),
        (7, (5, brick[0]), (6, brick[5]), (7, brick[3]), (8, brick[0]),
            (21, brick[0]), (22, brick[2]), (23, brick[3]), (24, brick[0])),
        (8, (4, brick[0]), (5, brick[4]), (6, brick[3]), (7, brick[0]),
            (22, brick[0]), (23, brick[2]), (24, brick[3]), (25, brick[0])),
        (9, (4, brick[0]), (5, yellow[4]), (6, brick[2]), (7, brick[0]),
            (22, brick[0]), (23, brick[2]), (24, yellow[3]), (25, brick[0])),
    ]
    for row_data in strap_legs:
        y = row_data[0]
        for x, col in row_data[1:]:
            px(img, x, y, col)
    px(img, 5, 10, brick[0])
    px(img, 6, 10, brick[0])
    px(img, 23, 10, brick[0])
    px(img, 24, 10, brick[0])

    # 5. Subtle contact shadow cast by shield onto wicker basket
    cx, cy = 19.5, 19.5
    for y in range(13, 27):
        for x in range(11, 26):
            dx = (x + 1.0) - cx
            dy = (y - 0.5) - cy
            if dx * dx + dy * dy <= 63.0:
                if img.getpixel((x, y))[3] == 255:
                    px(img, x, y, cedar[0] if y > 22 else cedar[1])

    # 6. Round wooden shield strapped flat against basket side (16x16 at x=12..27, y=12..27)
    def in_shield(x, y):
        dx = x - cx
        dy = y - cy
        return (dx * dx + dy * dy) <= 63.0

    for y in range(12, 28):
        for x in range(12, 28):
            if not in_shield(x, y):
                continue
            dx = x - cx
            dy = y - cy
            r2 = dx * dx + dy * dy

            # 1px crisp circular dark steel outline
            is_outline = (
                not in_shield(x - 1, y)
                or not in_shield(x + 1, y)
                or not in_shield(x, y - 1)
                or not in_shield(x, y + 1)
            )
            if is_outline:
                px(img, x, y, steel[0])
            elif r2 > 33.0:
                # Steel rim bezel shaded top-left to bottom-right
                diag = dx + dy
                if diag < -4.5:
                    c = steel[6]
                elif diag < -0.5:
                    c = steel[5]
                elif diag < 4.0:
                    c = steel[4]
                else:
                    c = steel[2]
                px(img, x, y, c)
            else:
                # Vertical dark walnut/oak shield planks
                if x in (16, 22):
                    c = wood[1]  # vertical plank groove
                else:
                    diag = dx + dy
                    if diag < -3.0:
                        c = wood[5]
                    elif diag < 1.5:
                        c = wood[4]
                    elif diag < 5.5:
                        c = wood[3]
                    else:
                        c = wood[2]
                    # Subtle wood grain highlight on upper-left planks
                    if (x, y) in ((15, 16), (15, 17), (18, 15), (18, 16)):
                        c = wood[6]
                px(img, x, y, c)

    # Central domed steel shield boss / umbo around (19.5, 19.5)
    for y in range(17, 23):
        for x in range(17, 23):
            dx = x - cx
            dy = y - cy
            r2 = dx * dx + dy * dy
            if r2 <= 2.6:
                if (x, y) == (19, 19):
                    px(img, x, y, steel[6])
                elif dx + dy < 0:
                    px(img, x, y, steel[5])
                elif dx + dy == 0:
                    px(img, x, y, steel[4])
                else:
                    px(img, x, y, steel[2])
            elif r2 <= 6.6:
                px(img, x, y, steel[0])

    # 7. Leather straps holding the round shield flat against the basket side
    # Two upper rim lashing loops hooking basket rim to top of shield
    for sx in (15, 22):
        px(img, sx, 11, brick[4])
        px(img, sx + 1, 11, brick[2])
        px(img, sx, 12, brick[5])
        px(img, sx + 1, 12, brick[3])
        px(img, sx, 13, brick[3])
        px(img, sx + 1, 13, brick[1])
        px(img, sx, 14, brick[0])
        px(img, sx + 1, 14, brick[0])

    # Horizontal cinch strap wrapping around basket & across lower shield (y=23..24)
    px(img, 4, 23, brick[0])
    px(img, 4, 24, brick[0])
    for x in range(5, 27):
        if x < 12:
            # Across left wicker basket face
            px(img, x, 23, brick[4])
            px(img, x, 24, brick[2])
        elif x == 12:
            # Steps onto left steel rim of shield
            px(img, x, 23, brick[5])
            px(img, x, 24, brick[3])
        elif x < 26:
            # Flat across lower wooden shield face
            px(img, x, 23, brick[4] if x < 21 else brick[3])
            px(img, x, 24, brick[2] if x < 21 else brick[1])
        else:
            px(img, x, 23, brick[0])
            px(img, x, 24, brick[0])

    # Brass buckle fastening the cinch strap on left wicker face (x=7..9, y=22..24)
    px(img, 7, 22, yellow[5])
    px(img, 8, 22, yellow[4])
    px(img, 9, 22, yellow[3])
    px(img, 7, 23, yellow[4])
    px(img, 8, 23, yellow[3])
    px(img, 9, 23, yellow[2])
    px(img, 7, 24, yellow[3])
    px(img, 8, 24, yellow[2])
    px(img, 9, 24, yellow[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cave-surveyor-map-knapsack": draw_cave_surveyor_map_knapsack(),
        "fa-slumped-shield-pannier": draw_slumped_shield_pannier(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()