import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=color)


def draw_book_press():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    WOOD = PAL["wood"]
    CEDAR = PAL["cedar"]
    STEEL = PAL["steel"]
    BLUE = PAL["blue"]
    CREAM = PAL["cream"]
    ASPHALT = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the press
    hline(img, 4, 28, 31, ASPHALT[0])
    px(img, 3, 31, ASPHALT[1])
    px(img, 29, 31, ASPHALT[1])
    hline(img, 9, 22, 30, ASPHALT[0])
    vline(img, 30, 28, 30, ASPHALT[0])
    vline(img, 30, 25, 27, ASPHALT[1])

    # 2. Heavy oak base bed (3/4 top plane y=22..27, front face y=28..29, feet y=30)
    fill_rect(img, 3, 23, 15, 26, WOOD[5])
    fill_rect(img, 16, 23, 28, 26, WOOD[4])
    hline(img, 3, 28, 22, WOOD[0])
    vline(img, 2, 23, 29, WOOD[0])
    vline(img, 29, 23, 29, WOOD[0])
    px(img, 3, 23, WOOD[6])
    px(img, 3, 24, WOOD[6])
    vline(img, 28, 23, 26, WOOD[3])

    # Front bevel of base top plane
    hline(img, 3, 11, 27, WOOD[6])
    hline(img, 12, 21, 27, WOOD[5])
    hline(img, 22, 28, 27, WOOD[4])
    hline(img, 9, 14, 27, WOOD[4])
    hline(img, 15, 22, 27, WOOD[3])

    # Front face of base bed
    hline(img, 3, 10, 28, WOOD[4])
    hline(img, 11, 20, 28, WOOD[3])
    hline(img, 21, 28, 28, WOOD[2])
    hline(img, 4, 7, 28, WOOD[5])
    hline(img, 13, 15, 28, WOOD[4])
    hline(img, 24, 27, 28, WOOD[1])
    hline(img, 2, 29, 29, WOOD[0])

    # Corner oak block feet
    hline(img, 4, 6, 29, WOOD[3])
    px(img, 7, 29, WOOD[2])
    hline(img, 3, 8, 30, WOOD[0])

    hline(img, 24, 26, 29, WOOD[2])
    px(img, 27, 29, WOOD[1])
    hline(img, 23, 28, 30, WOOD[0])

    # 3. Left & right upright oak cheeks (x=3..7 and x=24..28, y=13..26)
    vline(img, 3, 13, 26, WOOD[0])
    vline(img, 4, 14, 25, WOOD[5])
    vline(img, 5, 14, 25, WOOD[4])
    vline(img, 6, 14, 25, WOOD[3])
    vline(img, 7, 13, 26, WOOD[0])
    hline(img, 4, 6, 13, WOOD[2])
    vline(img, 4, 15, 19, WOOD[6])
    vline(img, 5, 18, 21, WOOD[5])
    vline(img, 6, 21, 24, WOOD[2])
    hline(img, 3, 7, 26, WOOD[0])

    vline(img, 24, 13, 26, WOOD[0])
    vline(img, 25, 14, 25, WOOD[4])
    vline(img, 26, 14, 25, WOOD[3])
    vline(img, 27, 14, 25, WOOD[2])
    vline(img, 28, 13, 26, WOOD[0])
    hline(img, 25, 27, 13, WOOD[1])
    vline(img, 25, 16, 20, WOOD[5])
    vline(img, 27, 20, 25, WOOD[1])
    hline(img, 24, 28, 26, WOOD[0])

    # 4. Blue book with cream page edges between the two oak cheeks (x=8..23, y=17..26)
    fill_rect(img, 8, 17, 23, 22, BLUE[3])
    vline(img, 8, 17, 26, BLUE[0])
    vline(img, 23, 17, 22, BLUE[0])
    vline(img, 9, 18, 20, BLUE[4])
    vline(img, 22, 18, 20, BLUE[2])

    # Visible 3/4 top strip & front bevel of blue book top cover
    hline(img, 9, 15, 21, BLUE[4])
    hline(img, 16, 21, 21, BLUE[3])
    px(img, 22, 21, BLUE[2])
    hline(img, 9, 14, 22, BLUE[5])
    hline(img, 15, 20, 22, BLUE[4])
    hline(img, 21, 22, 22, BLUE[2])

    # Bottom blue cover board
    px(img, 8, 26, BLUE[0])
    px(img, 23, 26, BLUE[0])
    hline(img, 9, 14, 26, BLUE[4])
    hline(img, 15, 20, 26, BLUE[3])
    hline(img, 21, 22, 26, BLUE[2])

    # Rounded blue book spine on left with subtle raised bands
    px(img, 9, 22, BLUE[5])
    px(img, 10, 22, BLUE[4])
    px(img, 9, 23, BLUE[5])
    px(img, 10, 23, BLUE[3])
    px(img, 9, 24, BLUE[3])
    px(img, 10, 24, BLUE[1])
    px(img, 9, 25, BLUE[5])
    px(img, 10, 25, BLUE[3])
    px(img, 9, 26, BLUE[3])
    px(img, 10, 26, BLUE[2])

    # Cream page edges showing clearly between the two oak cheeks (x=11..23, y=23..25)
    vline(img, 23, 23, 25, CREAM[0])
    hline(img, 11, 15, 23, CREAM[4])
    hline(img, 16, 20, 23, CREAM[3])
    hline(img, 21, 22, 23, CREAM[2])
    px(img, 11, 23, CREAM[2])

    hline(img, 11, 15, 24, CREAM[6])
    hline(img, 16, 19, 24, CREAM[5])
    hline(img, 20, 22, 24, CREAM[4])

    hline(img, 11, 13, 25, CREAM[5])
    hline(img, 14, 17, 25, CREAM[4])
    hline(img, 18, 20, 25, CREAM[3])
    hline(img, 21, 22, 25, CREAM[2])

    # 5. Square wooden platen driven onto the blue book (x=10..21, y=15..20)
    hline(img, 10, 21, 15, CEDAR[0])
    vline(img, 10, 15, 20, CEDAR[0])
    vline(img, 21, 15, 20, CEDAR[0])
    fill_rect(img, 11, 16, 15, 17, CEDAR[5])
    fill_rect(img, 16, 16, 20, 17, CEDAR[4])
    hline(img, 11, 15, 18, CEDAR[6])
    hline(img, 16, 20, 18, CEDAR[5])

    hline(img, 11, 14, 19, CEDAR[4])
    hline(img, 15, 18, 19, CEDAR[3])
    hline(img, 19, 20, 19, CEDAR[2])
    hline(img, 10, 21, 20, CEDAR[0])

    # Steel thrust collar in center of square platen
    px(img, 12, 17, STEEL[0])
    px(img, 13, 17, STEEL[5])
    px(img, 14, 17, STEEL[5])
    px(img, 15, 17, STEEL[4])
    px(img, 16, 17, STEEL[3])
    px(img, 17, 17, STEEL[2])
    px(img, 18, 17, STEEL[2])
    px(img, 19, 17, STEEL[0])
    hline(img, 13, 18, 18, STEEL[0])

    # 6. Heavy oak top crossbeam (3/4 top plane y=6..9, front face y=10..12)
    hline(img, 3, 28, 6, WOOD[0])
    vline(img, 2, 7, 12, WOOD[0])
    vline(img, 29, 7, 12, WOOD[0])
    fill_rect(img, 3, 7, 14, 8, WOOD[5])
    fill_rect(img, 15, 7, 28, 8, WOOD[4])

    # Cheek tenon end-grain details on top of crossbeam
    hline(img, 4, 6, 7, WOOD[3])
    hline(img, 4, 6, 8, WOOD[6])
    hline(img, 25, 27, 7, WOOD[2])
    hline(img, 25, 27, 8, WOOD[3])

    # Cast shadow from handle onto crossbeam top
    hline(img, 8, 11, 7, WOOD[3])
    hline(img, 20, 24, 7, WOOD[2])

    # Crossbeam front bevel & front face
    hline(img, 3, 12, 9, WOOD[6])
    hline(img, 13, 21, 9, WOOD[5])
    hline(img, 22, 28, 9, WOOD[4])

    hline(img, 3, 11, 10, WOOD[4])
    hline(img, 12, 20, 10, WOOD[3])
    hline(img, 21, 28, 10, WOOD[2])
    hline(img, 5, 9, 10, WOOD[5])
    hline(img, 14, 17, 10, WOOD[4])

    hline(img, 3, 10, 11, WOOD[3])
    hline(img, 11, 20, 11, WOOD[2])
    hline(img, 21, 28, 11, WOOD[1])
    hline(img, 2, 29, 12, WOOD[0])

    # 7. Broad wooden screw & cross handle
    # Lower helical threads (y=13..16)
    vline(img, 13, 13, 16, CEDAR[0])
    vline(img, 18, 13, 16, CEDAR[0])
    lower_threads = [
        (13, [CEDAR[5], CEDAR[4], CEDAR[2], CEDAR[1]]),
        (14, [CEDAR[2], CEDAR[1], CEDAR[5], CEDAR[4]]),
        (15, [CEDAR[6], CEDAR[5], CEDAR[2], CEDAR[1]]),
        (16, [CEDAR[2], CEDAR[1], CEDAR[5], CEDAR[4]]),
    ]
    for y, cols in lower_threads:
        for i, col in enumerate(cols):
            px(img, 14 + i, y, col)

    # Central nut collar on crossbeam top & upper helical threads (y=5..8)
    px(img, 12, 7, WOOD[0])
    px(img, 19, 7, WOOD[0])
    px(img, 12, 8, WOOD[0])
    hline(img, 13, 15, 8, WOOD[5])
    hline(img, 16, 18, 8, WOOD[3])
    px(img, 19, 8, WOOD[0])

    vline(img, 13, 5, 7, CEDAR[0])
    vline(img, 18, 5, 7, CEDAR[0])
    upper_threads = [
        (5, [CEDAR[2], CEDAR[1], CEDAR[5], CEDAR[4]]),
        (6, [CEDAR[6], CEDAR[5], CEDAR[2], CEDAR[1]]),
        (7, [CEDAR[2], CEDAR[1], CEDAR[5], CEDAR[4]]),
    ]
    for y, cols in upper_threads:
        for i, col in enumerate(cols):
            px(img, 14 + i, y, col)

    # Screw cap top & horizontal turned cross handle (x=3..28, y=1..5)
    hline(img, 14, 17, 1, CEDAR[0])
    px(img, 13, 2, CEDAR[0])
    px(img, 14, 2, CEDAR[6])
    px(img, 15, 2, CEDAR[6])
    px(img, 16, 2, CEDAR[5])
    px(img, 17, 2, CEDAR[4])
    px(img, 18, 2, CEDAR[0])

    hline(img, 4, 12, 2, CEDAR[0])
    hline(img, 19, 27, 2, CEDAR[0])
    vline(img, 3, 3, 4, CEDAR[0])
    vline(img, 28, 3, 4, CEDAR[0])

    # Lit top surface of cross handle & central screw hub (y=3)
    px(img, 4, 3, CEDAR[6])
    px(img, 5, 3, CEDAR[5])
    px(img, 6, 3, CEDAR[2])
    hline(img, 7, 8, 3, CEDAR[6])
    hline(img, 9, 11, 3, CEDAR[5])
    px(img, 12, 3, CEDAR[0])
    px(img, 13, 3, CEDAR[5])
    px(img, 14, 3, CEDAR[6])
    px(img, 15, 3, CEDAR[5])
    px(img, 16, 3, CEDAR[5])
    px(img, 17, 3, CEDAR[4])
    px(img, 18, 3, CEDAR[3])
    px(img, 19, 3, CEDAR[0])
    hline(img, 20, 21, 3, CEDAR[5])
    hline(img, 22, 24, 3, CEDAR[4])
    px(img, 25, 3, CEDAR[2])
    px(img, 26, 3, CEDAR[5])
    px(img, 27, 3, CEDAR[4])

    # Shaded lower cylinder of cross handle & hub (y=4)
    px(img, 4, 4, CEDAR[4])
    px(img, 5, 4, CEDAR[3])
    px(img, 6, 4, CEDAR[1])
    hline(img, 7, 8, 4, CEDAR[4])
    hline(img, 9, 11, 4, CEDAR[3])
    px(img, 12, 4, CEDAR[0])
    px(img, 13, 4, CEDAR[4])
    px(img, 14, 4, CEDAR[4])
    px(img, 15, 4, CEDAR[3])
    px(img, 16, 4, CEDAR[3])
    px(img, 17, 4, CEDAR[2])
    px(img, 18, 4, CEDAR[2])
    px(img, 19, 4, CEDAR[0])
    hline(img, 20, 21, 4, CEDAR[3])
    hline(img, 22, 24, 4, CEDAR[2])
    px(img, 25, 4, CEDAR[1])
    px(img, 26, 4, CEDAR[3])
    px(img, 27, 4, CEDAR[2])

    hline(img, 4, 12, 5, CEDAR[0])
    hline(img, 19, 27, 5, CEDAR[0])

    return img


def draw_bindery_sewing_frame():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    WOOD = PAL["wood"]
    MAPLE = PAL["maple"]
    STRAW = PAL["straw"]
    CREAM = PAL["cream"]
    RED = PAL["red"]
    ASPHALT = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the flat base
    hline(img, 3, 29, 31, ASPHALT[0])
    px(img, 2, 31, ASPHALT[1])
    px(img, 30, 31, ASPHALT[1])
    hline(img, 7, 23, 30, ASPHALT[0])
    vline(img, 30, 21, 30, ASPHALT[0])
    vline(img, 30, 17, 20, ASPHALT[1])

    # 2. Flat wooden base (large 3/4 top plane y=15..26, front face y=27..29, cleats y=30)
    hline(img, 2, 28, 15, WOOD[0])
    vline(img, 1, 16, 29, WOOD[0])
    vline(img, 29, 16, 29, WOOD[0])

    fill_rect(img, 2, 16, 15, 25, WOOD[5])
    fill_rect(img, 16, 16, 28, 25, WOOD[4])
    vline(img, 2, 16, 22, WOOD[6])
    vline(img, 28, 16, 25, WOOD[3])
    hline(img, 2, 5, 19, WOOD[4])
    hline(img, 26, 28, 21, WOOD[3])

    # Drop shadow of pages & uprights onto flat base
    vline(img, 26, 17, 24, WOOD[3])
    px(img, 5, 24, WOOD[3])

    # Front anchor sewing slot cut into the flat base (y=25)
    hline(img, 7, 23, 25, WOOD[0])
    px(img, 6, 25, WOOD[2])
    px(img, 24, 25, WOOD[2])

    # Front bevel of flat base top plane
    hline(img, 2, 12, 26, WOOD[6])
    hline(img, 13, 21, 26, WOOD[5])
    hline(img, 22, 28, 26, WOOD[4])

    # Front face of flat base
    hline(img, 2, 11, 27, WOOD[4])
    hline(img, 12, 20, 27, WOOD[3])
    hline(img, 21, 28, 27, WOOD[2])
    hline(img, 3, 6, 27, WOOD[5])

    hline(img, 2, 11, 28, WOOD[3])
    hline(img, 12, 20, 28, WOOD[2])
    hline(img, 21, 28, 28, WOOD[1])

    # Recessed front tie-off channel hints for the three flax cords
    for cx, shade in ((9, STRAW[4]), (15, STRAW[3]), (21, STRAW[2])):
        px(img, cx - 1, 27, WOOD[1])
        px(img, cx, 27, shade)
        px(img, cx + 1, 27, WOOD[1])

    hline(img, 1, 29, 29, WOOD[0])

    # Corner cleats under base
    hline(img, 3, 5, 29, WOOD[2])
    hline(img, 2, 6, 30, WOOD[0])
    hline(img, 25, 27, 29, WOOD[1])
    hline(img, 24, 28, 30, WOOD[0])

    # 3. Folded cream pages on the flat base (top plane y=15..19, exposed front spine y=20..24)
    hline(img, 6, 24, 15, CREAM[0])
    vline(img, 5, 16, 24, CREAM[0])
    vline(img, 25, 16, 24, CREAM[0])

    fill_rect(img, 6, 16, 15, 18, CREAM[6])
    fill_rect(img, 16, 16, 24, 18, CREAM[5])
    vline(img, 24, 16, 19, CREAM[4])
    hline(img, 6, 18, 19, CREAM[6])
    hline(img, 19, 23, 19, CREAM[5])

    # Exposed front spine showing stacked folded cream signatures
    hline(img, 6, 16, 20, CREAM[5])
    hline(img, 17, 24, 20, CREAM[4])
    px(img, 6, 20, CREAM[3])
    px(img, 24, 20, CREAM[2])

    hline(img, 6, 16, 21, CREAM[2])
    hline(img, 17, 24, 21, CREAM[1])

    hline(img, 6, 16, 22, CREAM[6])
    hline(img, 17, 24, 22, CREAM[5])
    px(img, 6, 22, CREAM[3])
    px(img, 24, 22, CREAM[2])

    hline(img, 6, 15, 23, CREAM[4])
    hline(img, 16, 24, 23, CREAM[3])
    px(img, 6, 23, CREAM[2])
    px(img, 24, 23, CREAM[1])

    hline(img, 5, 25, 24, CREAM[0])

    # 4. Threaded maple uprights & maple crossbar
    # Left upright post (x=2..4, y=1..23)
    hline(img, 2, 4, 1, MAPLE[0])
    vline(img, 2, 8, 23, MAPLE[0])
    vline(img, 4, 8, 23, MAPLE[0])
    for y in range(10, 23):
        px(img, 3, y, MAPLE[5] if y % 2 == 0 else MAPLE[3])
    hline(img, 2, 4, 23, MAPLE[0])

    # Left wooden adjustment cheek-nut under crossbar
    px(img, 1, 8, MAPLE[0])
    px(img, 2, 8, MAPLE[5])
    px(img, 3, 8, MAPLE[4])
    px(img, 4, 8, MAPLE[3])
    px(img, 5, 8, MAPLE[0])
    hline(img, 2, 4, 9, MAPLE[0])

    # Right upright post (x=26..28, y=1..23)
    hline(img, 26, 28, 1, MAPLE[0])
    vline(img, 26, 8, 23, MAPLE[0])
    vline(img, 28, 8, 23, MAPLE[0])
    for y in range(10, 23):
        px(img, 27, y, MAPLE[4] if y % 2 == 0 else MAPLE[2])
    hline(img, 26, 28, 23, MAPLE[0])

    # Right wooden adjustment cheek-nut under crossbar
    px(img, 25, 8, MAPLE[0])
    px(img, 26, 8, MAPLE[4])
    px(img, 27, 8, MAPLE[3])
    px(img, 28, 8, MAPLE[2])
    px(img, 29, 8, MAPLE[0])
    hline(img, 26, 28, 9, MAPLE[0])

    # Maple crossbar (3/4 top plane y=2..4, front face y=5..7)
    hline(img, 2, 28, 2, MAPLE[0])
    px(img, 3, 2, MAPLE[5])
    px(img, 27, 2, MAPLE[4])
    vline(img, 1, 3, 7, MAPLE[0])
    vline(img, 29, 3, 7, MAPLE[0])

    hline(img, 2, 16, 3, MAPLE[5])
    hline(img, 17, 28, 3, MAPLE[4])
    px(img, 3, 3, MAPLE[3])
    px(img, 27, 3, MAPLE[2])

    hline(img, 2, 14, 4, MAPLE[5])
    hline(img, 15, 28, 4, MAPLE[4])

    hline(img, 2, 13, 5, MAPLE[4])
    hline(img, 14, 23, 5, MAPLE[3])
    hline(img, 24, 28, 5, MAPLE[2])

    hline(img, 2, 12, 6, MAPLE[3])
    hline(img, 13, 22, 6, MAPLE[2])
    hline(img, 23, 28, 6, MAPLE[1])

    hline(img, 1, 29, 7, MAPLE[0])

    # 5. Three flax cords descending from maple crossbar into folded cream pages & front spine
    for cx in (9, 15, 21):
        # Loops wrapped around maple crossbar
        hline(img, cx - 1, cx + 1, 2, STRAW[0])
        for y, shade in ((3, STRAW[5]), (4, STRAW[4]), (5, STRAW[4]), (6, STRAW[3]), (7, STRAW[2])):
            px(img, cx - 1, y, STRAW[0])
            px(img, cx, y, shade)
            px(img, cx + 1, y, STRAW[0])

        # Open-air descent from crossbar (y=8..14)
        for y in range(8, 15):
            px(img, cx - 1, y, STRAW[0])
            px(img, cx, y, STRAW[5] if y % 2 == 0 else STRAW[3])
            px(img, cx + 1, y, STRAW[0])

        # Descent into folded cream pages (y=15..19) with subtle cast shadow on top sheet
        px(img, cx - 1, 15, STRAW[0])
        px(img, cx, 15, STRAW[4])
        px(img, cx + 1, 15, STRAW[0])
        for y in range(16, 20):
            px(img, cx - 1, y, STRAW[1])
            px(img, cx, y, STRAW[5] if y % 2 == 0 else STRAW[3])
            px(img, cx + 1, y, STRAW[1])
            px(img, cx + 2, y, CREAM[3])

        # Embedded down exposed front spine (y=20..24) & entering base sewing slot (y=25)
        for y in range(20, 25):
            px(img, cx - 1, y, STRAW[1])
            px(img, cx, y, STRAW[5] if y % 2 == 0 else STRAW[4])
            px(img, cx + 1, y, STRAW[1])
        px(img, cx - 1, 25, STRAW[0])
        px(img, cx, 25, STRAW[3])
        px(img, cx + 1, 25, STRAW[0])

    # 6. Red sewing thread stitches across spine cords & hanging red sewing thread
    for cx in (9, 15, 21):
        for y in (20, 22):
            px(img, cx - 1, y, RED[3])
            px(img, cx, y, RED[5])
            px(img, cx + 1, y, RED[2])

    # Hanging red sewing thread draping from the exposed front spine down over the flat base
    px(img, 17, 21, RED[0])
    px(img, 16, 22, RED[4])
    px(img, 17, 22, RED[5])
    px(img, 18, 22, RED[0])

    px(img, 16, 23, RED[0])
    px(img, 17, 23, RED[4])
    px(img, 18, 23, RED[0])

    px(img, 16, 24, RED[0])
    px(img, 17, 24, RED[5])
    px(img, 18, 24, RED[3])
    px(img, 19, 24, RED[0])

    px(img, 17, 25, RED[0])
    px(img, 18, 25, RED[4])
    px(img, 19, 25, RED[0])

    px(img, 17, 26, RED[0])
    px(img, 18, 26, RED[5])
    px(img, 19, 26, RED[0])

    px(img, 17, 27, RED[0])
    px(img, 18, 27, RED[4])
    px(img, 19, 27, RED[0])

    px(img, 16, 28, RED[0])
    px(img, 17, 28, RED[5])
    px(img, 18, 28, RED[3])
    px(img, 19, 28, RED[0])

    px(img, 16, 29, RED[0])
    px(img, 17, 29, RED[4])
    px(img, 18, 29, RED[0])

    px(img, 17, 30, RED[0])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: image size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-book-press": draw_book_press(),
        "fa-bindery-sewing-frame": draw_bindery_sewing_frame(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()