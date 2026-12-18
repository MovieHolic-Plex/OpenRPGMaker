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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=color)


def draw_blanket_sling() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    brick = PAL["brick"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]

    # Opaque contact shadow beneath both blanket rolls
    hline(img, 3, 14, 15, asphalt[0])
    hline(img, 17, 28, 15, asphalt[0])
    hline(img, 14, 17, 14, asphalt[0])
    px(img, 2, 14, asphalt[1])
    px(img, 29, 14, asphalt[1])

    # Left blanket roll (rust-red wool) - top cylinder plane (y=3..6)
    hline(img, 4, 12, 3, brick[0])
    hline(img, 2, 3, 4, brick[0])
    hline(img, 4, 9, 4, brick[5])
    hline(img, 10, 12, 4, brick[4])
    hline(img, 13, 14, 4, brick[0])

    px(img, 1, 5, brick[0])
    hline(img, 2, 3, 5, brick[4])
    hline(img, 4, 8, 5, brick[6])
    hline(img, 9, 11, 5, brick[5])
    hline(img, 12, 13, 5, brick[3])
    px(img, 14, 5, brick[2])
    px(img, 15, 5, brick[0])

    px(img, 1, 6, brick[0])
    px(img, 2, 6, brick[3])
    hline(img, 3, 4, 6, brick[4])
    hline(img, 5, 9, 6, brick[5])
    hline(img, 10, 12, 6, brick[3])
    hline(img, 13, 14, 6, brick[2])
    px(img, 15, 6, brick[0])

    # Subtle wool texture on left top plane
    px(img, 5, 4, brick[6])
    px(img, 11, 5, brick[4])

    # Left blanket roll - front spiral face (y=7..14, x=1..15)
    for y in range(7, 13):
        px(img, 1, y, brick[0])
        px(img, 15, y, brick[0])
        for x in range(2, 15):
            d = x + y
            if x == 2:
                col = brick[4] if y <= 9 else brick[3]
            elif x == 14:
                col = brick[2]
            elif d <= 16:
                col = brick[5]
            elif d <= 20:
                col = brick[4]
            elif d <= 23:
                col = brick[3]
            else:
                col = brick[2]
            px(img, x, y, col)

    hline(img, 2, 3, 13, brick[0])
    hline(img, 4, 8, 13, brick[3])
    hline(img, 9, 12, 13, brick[2])
    hline(img, 13, 14, 13, brick[0])
    hline(img, 4, 12, 14, brick[0])

    # Rust-red spiral coil facing forward (non-touching turns)
    px(img, 12, 11, brick[0])
    hline(img, 9, 11, 12, brick[0])
    hline(img, 6, 8, 12, brick[1])
    vline(img, 5, 9, 11, brick[1])
    hline(img, 6, 10, 8, brick[1])
    vline(img, 10, 9, 10, brick[0])
    px(img, 9, 10, brick[0])
    px(img, 8, 10, brick[0])
    px(img, 7, 10, brick[1])
    # Spiral inner wool highlight
    hline(img, 6, 8, 9, brick[6])
    vline(img, 6, 10, 11, brick[5])

    # Right blanket roll (cream wool) - top cylinder plane (y=3..6)
    hline(img, 19, 27, 3, cream[0])
    hline(img, 17, 18, 4, cream[0])
    hline(img, 19, 24, 4, cream[5])
    hline(img, 25, 27, 4, cream[4])
    hline(img, 28, 29, 4, cream[0])

    px(img, 16, 5, cream[0])
    hline(img, 17, 18, 5, cream[4])
    hline(img, 19, 23, 5, cream[6])
    hline(img, 24, 26, 5, cream[5])
    hline(img, 27, 28, 5, cream[3])
    px(img, 29, 5, cream[2])
    px(img, 30, 5, cream[0])

    px(img, 16, 6, cream[0])
    px(img, 17, 6, cream[3])
    hline(img, 18, 19, 6, cream[4])
    hline(img, 20, 24, 6, cream[5])
    hline(img, 25, 27, 6, cream[3])
    hline(img, 28, 29, 6, cream[2])
    px(img, 30, 6, cream[0])

    px(img, 20, 4, cream[6])
    px(img, 26, 5, cream[4])

    # Right blanket roll - front spiral face (y=7..14, x=16..30)
    for y in range(7, 13):
        px(img, 16, y, cream[0])
        px(img, 30, y, cream[0])
        for x in range(17, 30):
            d = (x - 15) + y
            if x == 17:
                col = cream[4] if y <= 9 else cream[3]
            elif x == 29:
                col = cream[2]
            elif d <= 16:
                col = cream[5]
            elif d <= 20:
                col = cream[4]
            elif d <= 23:
                col = cream[3]
            else:
                col = cream[2]
            px(img, x, y, col)

    hline(img, 17, 18, 13, cream[0])
    hline(img, 19, 23, 13, cream[3])
    hline(img, 24, 27, 13, cream[2])
    hline(img, 28, 29, 13, cream[0])
    hline(img, 19, 27, 14, cream[0])

    # Cream spiral coil facing forward
    px(img, 19, 11, cream[1])
    hline(img, 20, 22, 12, cream[1])
    hline(img, 23, 25, 12, cream[0])
    vline(img, 26, 9, 11, cream[0])
    hline(img, 21, 25, 8, cream[1])
    vline(img, 21, 9, 10, cream[1])
    px(img, 22, 10, cream[1])
    px(img, 23, 10, cream[0])
    px(img, 24, 10, cream[0])
    # Spiral inner wool highlight
    hline(img, 22, 24, 9, cream[6])
    vline(img, 20, 9, 10, cream[6])

    # Leather roll straps & center saddle strap
    for sx, light_side in ((6, True), (22, False)):
        vline(img, sx, 4, 5, wood[1])
        vline(img, sx + 3, 4, 5, wood[1])
        hline(img, sx + 1, sx + 2, 3, wood[0])
        hline(img, sx + 1, sx + 2, 4, wood[5] if light_side else wood[4])
        hline(img, sx + 1, sx + 2, 5, wood[4] if light_side else wood[3])
        hline(img, sx + 1, sx + 2, 6, wood[1])

    # Outer side strap cinches
    px(img, 1, 7, wood[0])
    px(img, 2, 7, wood[4])
    px(img, 1, 8, wood[0])
    px(img, 2, 8, wood[3])
    px(img, 30, 7, wood[0])
    px(img, 29, 7, wood[3])
    px(img, 30, 8, wood[0])
    px(img, 29, 8, wood[2])

    # Center bridge strap low across the cleft so the raised handle arches cleanly over an open gap
    hline(img, 10, 12, 5, wood[3])
    hline(img, 19, 21, 5, wood[2])
    hline(img, 13, 18, 5, wood[0])
    hline(img, 13, 18, 6, wood[3])
    hline(img, 13, 18, 7, wood[0])

    # Brass strap rings
    px(img, 9, 4, yellow[4])
    px(img, 10, 4, yellow[5])
    px(img, 9, 5, yellow[2])
    px(img, 21, 4, yellow[5])
    px(img, 22, 4, yellow[3])
    px(img, 22, 5, yellow[1])

    # Single raised leather carry handle (y=0..3, with clear open space at x=12..19, y=3..4)
    hline(img, 12, 19, 0, wood[0])
    px(img, 10, 1, wood[0])
    px(img, 11, 1, wood[0])
    hline(img, 12, 16, 1, wood[6])
    hline(img, 17, 19, 1, wood[4])
    px(img, 20, 1, wood[0])
    px(img, 21, 1, wood[0])

    px(img, 9, 2, wood[0])
    px(img, 10, 2, wood[5])
    px(img, 11, 2, wood[4])
    hline(img, 12, 19, 2, wood[0])
    px(img, 20, 2, wood[3])
    px(img, 21, 2, wood[2])
    px(img, 22, 2, wood[0])

    px(img, 9, 3, wood[0])
    px(img, 10, 3, wood[4])
    px(img, 11, 3, wood[0])
    px(img, 20, 3, wood[0])
    px(img, 21, 3, wood[2])
    px(img, 22, 3, wood[0])

    return img


def draw_split_pack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    midori = PAL["midori"]

    # Contact shadow under the two flat bottoms
    hline(img, 2, 14, 29, asphalt[0])
    hline(img, 3, 13, 30, asphalt[0])
    hline(img, 17, 29, 29, asphalt[0])
    hline(img, 18, 28, 30, asphalt[0])
    hline(img, 14, 17, 28, asphalt[0])
    hline(img, 15, 16, 29, asphalt[1])

    # Standing open-book rigid brown travel case - Top plane (~35% height: y=2..11)
    # Left half top surface (x=2..15)
    hline(img, 10, 15, 2, cha[0])
    hline(img, 2, 9, 3, cha[0])
    hline(img, 10, 14, 3, cha[5])
    rect(img, 3, 4, 14, 9, cha[5])
    hline(img, 3, 9, 10, cha[6])
    hline(img, 10, 14, 9, cha[6])
    hline(img, 3, 9, 4, cha[6])
    vline(img, 3, 4, 10, cha[6])
    hline(img, 3, 9, 11, cha[1])
    hline(img, 10, 14, 10, cha[1])
    vline(img, 2, 3, 28, cha[0])

    # Right half top surface (x=16..29)
    hline(img, 16, 21, 2, cha[0])
    hline(img, 22, 29, 3, cha[0])
    hline(img, 17, 21, 3, cha[4])
    rect(img, 17, 4, 28, 9, cha[4])
    vline(img, 27, 4, 9, cha[3])
    vline(img, 28, 4, 9, cha[3])
    hline(img, 17, 21, 9, cha[5])
    hline(img, 22, 28, 10, cha[5])
    hline(img, 17, 21, 4, cha[5])
    hline(img, 17, 21, 10, cha[1])
    hline(img, 22, 28, 11, cha[1])
    vline(img, 29, 3, 28, cha[0])

    # Exterior luggage straps crossing top plane front-to-back
    for y in range(4, 11):
        px(img, 7, y, wood[4])
        px(img, 8, y, wood[2])
        px(img, 23, y, wood[3])
        px(img, 24, y, wood[2])

    # Front rigid case walls & center book spine
    vline(img, 3, 11, 27, cha[5])
    vline(img, 14, 10, 27, cha[3])
    vline(img, 15, 2, 27, cha[1])
    vline(img, 16, 2, 27, cha[0])
    vline(img, 17, 10, 27, cha[4])
    vline(img, 28, 11, 27, cha[3])

    # Two distinct flat rigid bottoms resting on the ground (x=2..14 and x=17..29)
    hline(img, 3, 14, 26, cha[5])
    hline(img, 3, 13, 27, cha[3])
    px(img, 14, 27, cha[1])
    hline(img, 2, 14, 28, cha[0])

    hline(img, 17, 28, 26, cha[4])
    px(img, 17, 27, cha[1])
    hline(img, 18, 28, 27, cha[2])
    hline(img, 17, 29, 28, cha[0])

    # Recessed dark interior compartments
    rect(img, 4, 11, 13, 25, darkwood[1])
    hline(img, 4, 13, 11, darkwood[0])
    hline(img, 4, 13, 12, darkwood[0])

    rect(img, 18, 11, 27, 25, darkwood[2])
    hline(img, 18, 27, 11, darkwood[0])
    hline(img, 18, 27, 12, darkwood[0])
    vline(img, 18, 12, 25, darkwood[1])
    for qy in (14, 18, 22):
        for qx in (19, 26):
            px(img, qx, qy, darkwood[1])

    # Brass corner caps, side clasps, and center book-hinges
    # Top outer corners
    px(img, 2, 3, yellow[0])
    px(img, 3, 3, yellow[0])
    px(img, 3, 4, yellow[5])
    px(img, 4, 4, yellow[4])
    px(img, 2, 10, yellow[0])
    px(img, 3, 10, yellow[5])
    px(img, 3, 11, yellow[3])

    px(img, 28, 3, yellow[0])
    px(img, 29, 3, yellow[0])
    px(img, 27, 4, yellow[3])
    px(img, 28, 4, yellow[4])
    px(img, 29, 10, yellow[0])
    px(img, 28, 10, yellow[4])
    px(img, 28, 11, yellow[2])

    # Bottom flat-base brass corners
    px(img, 2, 27, yellow[0])
    px(img, 3, 26, yellow[5])
    px(img, 4, 26, yellow[4])
    px(img, 3, 27, yellow[3])
    px(img, 13, 26, yellow[4])
    px(img, 14, 26, yellow[2])

    px(img, 17, 26, yellow[4])
    px(img, 18, 26, yellow[3])
    px(img, 27, 26, yellow[3])
    px(img, 28, 26, yellow[4])
    px(img, 28, 27, yellow[2])
    px(img, 29, 27, yellow[0])

    # Side latches
    px(img, 1, 18, yellow[0])
    px(img, 1, 19, yellow[4])
    px(img, 2, 19, yellow[5])
    px(img, 1, 20, yellow[0])

    px(img, 30, 18, yellow[0])
    px(img, 30, 19, yellow[3])
    px(img, 29, 19, yellow[2])
    px(img, 30, 20, yellow[0])

    # Center spine hinge plates
    for hy in (14, 22):
        px(img, 14, hy, yellow[4])
        px(img, 15, hy, yellow[3])
        px(img, 16, hy, yellow[1])
        px(img, 17, hy, yellow[4])
        px(img, 14, hy + 1, yellow[2])
        px(img, 15, hy + 1, yellow[2])
        px(img, 16, hy + 1, yellow[0])
        px(img, 17, hy + 1, yellow[2])

    # LEFT HALF CONTENT: Folded blue shirt (x=4..13, y=12..25)
    rect(img, 4, 13, 8, 24, blue[4])
    rect(img, 9, 13, 13, 24, blue[3])
    vline(img, 4, 13, 24, blue[2])
    vline(img, 13, 13, 24, blue[1])
    hline(img, 4, 13, 25, blue[1])
    hline(img, 5, 12, 24, blue[2])

    # Top-left shoulder highlight
    px(img, 5, 13, blue[5])
    px(img, 6, 13, blue[5])
    px(img, 5, 14, blue[5])

    # Horizontal fold crease across middle of folded shirt
    hline(img, 4, 13, 19, blue[1])
    hline(img, 5, 8, 20, blue[5])
    hline(img, 9, 12, 20, blue[4])

    # Crisp folded shirt collar (x=6..11, y=12..16)
    px(img, 8, 12, blue[0])
    px(img, 9, 12, blue[0])
    px(img, 8, 13, blue[2])
    px(img, 9, 13, blue[2])
    px(img, 8, 14, blue[1])
    px(img, 9, 14, blue[1])

    # Left & right collar points
    for cx, cy in ((7, 12), (6, 13), (7, 13), (6, 14), (7, 14), (7, 15)):
        px(img, cx, cy, blue[5])
    px(img, 6, 15, blue[1])
    px(img, 7, 16, blue[1])

    for cx, cy in ((10, 12), (10, 13), (11, 13), (10, 14), (11, 14), (10, 15)):
        px(img, cx, cy, blue[4])
    px(img, 10, 16, blue[1])
    px(img, 11, 15, blue[1])

    # Center button placket & buttons
    vline(img, 8, 15, 24, blue[4])
    vline(img, 9, 15, 24, blue[2])
    px(img, 8, 19, blue[1])
    px(img, 9, 19, blue[0])
    px(img, 8, 17, cream[6])
    px(img, 8, 22, cream[6])

    # Corner packing keeper straps over lower corners of shirt
    for i in range(4):
        px(img, 4 + i, 22 + i, cedar[4])
        if 23 + i <= 25:
            px(img, 4 + i, 23 + i, cedar[2])
        px(img, 13 - i, 22 + i, cedar[3])
        if 23 + i <= 25:
            px(img, 13 - i, 23 + i, cedar[1])

    # RIGHT HALF CONTENT: Round felt cap (x=18..27, y=14..24)
    # Upper corner keeper straps inside right compartment
    px(img, 18, 14, cedar[4])
    px(img, 19, 13, cedar[4])
    px(img, 20, 12, cedar[3])
    px(img, 27, 14, cedar[3])
    px(img, 26, 13, cedar[3])
    px(img, 25, 12, cedar[2])

    # Round domed felt crown
    hline(img, 21, 24, 14, midori[0])

    hline(img, 19, 20, 15, midori[0])
    hline(img, 21, 23, 15, midori[6])
    px(img, 24, 15, midori[5])
    hline(img, 25, 26, 15, midori[0])

    px(img, 18, 16, midori[0])
    hline(img, 19, 22, 16, midori[6])
    hline(img, 23, 25, 16, midori[5])
    px(img, 26, 16, midori[4])
    px(img, 27, 16, midori[0])

    px(img, 18, 17, midori[0])
    hline(img, 19, 21, 17, midori[6])
    hline(img, 22, 24, 17, midori[5])
    hline(img, 25, 26, 17, midori[4])
    px(img, 27, 17, midori[0])

    px(img, 18, 18, midori[0])
    hline(img, 19, 20, 18, midori[6])
    hline(img, 21, 24, 18, midori[5])
    hline(img, 25, 26, 18, midori[3])
    px(img, 27, 18, midori[0])

    px(img, 18, 19, midori[0])
    hline(img, 19, 20, 19, midori[5])
    hline(img, 21, 23, 19, midori[4])
    hline(img, 24, 26, 19, midori[3])
    px(img, 27, 19, midori[0])

    px(img, 18, 20, midori[0])
    px(img, 19, 20, midori[5])
    hline(img, 20, 23, 20, midori[4])
    hline(img, 24, 26, 20, midori[2])
    px(img, 27, 20, midori[0])

    px(img, 18, 21, midori[0])
    hline(img, 19, 20, 21, midori[4])
    hline(img, 21, 24, 21, midori[3])
    hline(img, 25, 26, 21, midori[2])
    px(img, 27, 21, midori[0])

    # Cap panel seams & top center button pip
    px(img, 20, 16, midori[4])
    px(img, 21, 17, midori[4])
    px(img, 25, 16, midori[3])
    px(img, 24, 17, midori[3])
    px(img, 21, 19, midori[3])
    px(img, 20, 20, midori[3])
    px(img, 24, 19, midori[2])
    px(img, 25, 20, midori[2])
    px(img, 22, 18, midori[7])
    px(img, 23, 18, midori[2])

    # Cap sweatband trim & curved front visor lip
    px(img, 19, 22, midori[0])
    hline(img, 20, 22, 22, wood[4])
    hline(img, 23, 25, 22, wood[2])
    px(img, 26, 22, midori[0])

    px(img, 19, 23, midori[0])
    hline(img, 20, 22, 23, midori[4])
    hline(img, 23, 24, 23, midori[3])
    px(img, 25, 23, midori[0])
    hline(img, 20, 24, 24, midori[0])

    return img


def draw_felt_basin() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    moss = PAL["moss"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]
    stone = PAL["stone"]

    # Opaque contact shadow under resting brim and pebble
    hline(img, 2, 23, 14, asphalt[0])
    hline(img, 6, 22, 15, asphalt[0])
    hline(img, 24, 29, 15, asphalt[0])
    px(img, 30, 14, asphalt[0])

    # Pebble on the right ground (x=24..30, y=9..14)
    hline(img, 25, 28, 9, stone[1])
    px(img, 24, 10, stone[0])
    hline(img, 25, 27, 10, stone[2])
    px(img, 28, 10, stone[3])
    px(img, 29, 10, stone[0])

    px(img, 24, 11, stone[0])
    px(img, 25, 11, stone[4])
    hline(img, 26, 27, 11, stone[5])
    px(img, 28, 11, stone[4])
    px(img, 29, 11, stone[2])
    px(img, 30, 11, stone[0])

    px(img, 24, 12, stone[0])
    px(img, 25, 12, stone[3])
    hline(img, 26, 27, 12, stone[4])
    px(img, 28, 12, stone[3])
    px(img, 29, 12, stone[1])
    px(img, 30, 12, stone[0])

    px(img, 24, 13, stone[0])
    hline(img, 25, 27, 13, stone[2])
    hline(img, 28, 29, 13, stone[1])
    px(img, 30, 13, stone[0])
    hline(img, 25, 29, 14, stone[0])

    # Broad olive felt brim - back & left/front resting flat on ground
    hline(img, 5, 22, 4, moss[0])
    px(img, 3, 5, moss[0])
    px(img, 4, 5, moss[0])
    hline(img, 5, 22, 5, moss[3])

    px(img, 2, 6, moss[0])
    hline(img, 3, 7, 6, moss[4])

    px(img, 1, 7, moss[0])
    hline(img, 2, 6, 7, moss[5])
    px(img, 7, 7, moss[4])

    px(img, 1, 8, moss[0])
    hline(img, 2, 6, 8, moss[5])
    px(img, 7, 8, moss[4])

    px(img, 1, 9, moss[0])
    hline(img, 2, 5, 9, moss[4])
    hline(img, 6, 7, 9, moss[3])

    px(img, 1, 10, moss[0])
    px(img, 2, 10, moss[2])
    hline(img, 3, 7, 10, moss[4])

    px(img, 2, 11, moss[0])
    hline(img, 3, 5, 11, moss[2])
    hline(img, 6, 8, 11, moss[4])
    hline(img, 21, 22, 11, moss[3])

    hline(img, 3, 5, 12, moss[0])
    hline(img, 6, 13, 12, moss[4])
    hline(img, 14, 21, 12, moss[3])
    px(img, 22, 12, moss[2])
    px(img, 23, 12, moss[0])

    hline(img, 6, 8, 13, moss[0])
    hline(img, 9, 15, 13, moss[2])
    hline(img, 16, 21, 13, moss[1])
    px(img, 22, 13, moss[0])
    hline(img, 9, 21, 14, moss[0])

    # Right side of broad brim curling upward and arching over the pebble (x=21..30, y=3..10)
    hline(img, 24, 27, 3, moss[0])

    hline(img, 22, 23, 4, moss[0])
    hline(img, 24, 27, 4, moss[5])
    px(img, 28, 4, moss[4])
    px(img, 29, 4, moss[0])

    px(img, 22, 5, moss[4])
    hline(img, 23, 27, 5, moss[5])
    hline(img, 28, 29, 5, moss[4])
    px(img, 30, 5, moss[0])

    hline(img, 21, 25, 6, moss[4])
    hline(img, 26, 28, 6, moss[3])
    px(img, 29, 6, moss[2])
    px(img, 30, 6, moss[0])

    hline(img, 21, 23, 7, moss[3])
    hline(img, 24, 28, 7, moss[1])
    px(img, 29, 7, moss[2])
    px(img, 30, 7, moss[0])

    px(img, 21, 8, moss[3])
    px(img, 22, 8, moss[2])
    px(img, 23, 8, moss[1])
    hline(img, 24, 28, 8, moss[0])
    px(img, 29, 8, moss[1])
    px(img, 30, 8, moss[0])

    px(img, 22, 9, moss[2])
    px(img, 23, 9, moss[1])
    px(img, 24, 9, moss[0])
    px(img, 29, 9, moss[0])

    px(img, 22, 10, moss[2])
    px(img, 23, 10, moss[0])

    # Upturned olive felt crown basin rim & front depth wall (x=7..22, y=2..11)
    hline(img, 10, 19, 2, moss[0])

    hline(img, 8, 9, 3, moss[0])
    hline(img, 10, 11, 3, moss[4])
    hline(img, 18, 19, 3, moss[3])
    hline(img, 20, 21, 3, moss[0])

    px(img, 7, 4, moss[0])
    hline(img, 8, 9, 4, moss[5])
    hline(img, 20, 21, 4, moss[3])
    px(img, 22, 4, moss[0])

    for y in (5, 6):
        px(img, 7, y, moss[1])
        px(img, 8, y, moss[5])
        px(img, 21, y, moss[3])
        px(img, 22, y, moss[1])

    px(img, 7, 7, moss[1])
    hline(img, 8, 9, 7, moss[5])
    hline(img, 20, 21, 7, moss[3])
    px(img, 22, 7, moss[1])

    px(img, 8, 8, moss[1])
    hline(img, 9, 11, 8, moss[5])
    hline(img, 18, 20, 8, moss[3])
    px(img, 21, 8, moss[1])

    px(img, 8, 9, moss[1])
    hline(img, 9, 14, 9, moss[4])
    hline(img, 15, 20, 9, moss[3])
    px(img, 21, 9, moss[1])

    px(img, 8, 10, moss[1])
    hline(img, 9, 13, 10, moss[3])
    hline(img, 14, 19, 10, moss[2])
    px(img, 20, 10, moss[1])

    # Leather hatband with tiny buckle along crown-to-brim junction
    px(img, 9, 11, wood[1])
    hline(img, 10, 11, 11, wood[4])
    hline(img, 12, 13, 11, cream[4])
    hline(img, 14, 17, 11, wood[3])
    hline(img, 18, 20, 11, wood[1])

    # Shallow oval of blue water inside the upturned hat (x=9..20, y=3..8)
    hline(img, 12, 17, 3, blue[1])

    hline(img, 10, 11, 4, blue[1])
    hline(img, 12, 19, 4, blue[2])

    px(img, 9, 5, blue[2])
    px(img, 10, 5, blue[4])
    px(img, 11, 5, coolwhite[4])
    hline(img, 12, 13, 5, blue[5])
    hline(img, 14, 18, 5, blue[3])
    hline(img, 19, 20, 5, blue[2])

    px(img, 9, 6, blue[2])
    hline(img, 10, 14, 6, blue[4])
    hline(img, 15, 16, 6, blue[5])
    hline(img, 17, 20, 6, blue[3])

    px(img, 10, 7, blue[3])
    hline(img, 11, 18, 7, blue[4])
    px(img, 19, 7, blue[3])

    hline(img, 12, 17, 8, blue[4])

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-camp-blanket-sling", (32, 16), draw_blanket_sling()),
        ("fa-camp-split-pack", (32, 32), draw_split_pack()),
        ("fa-camp-felt-basin", (32, 16), draw_felt_basin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()