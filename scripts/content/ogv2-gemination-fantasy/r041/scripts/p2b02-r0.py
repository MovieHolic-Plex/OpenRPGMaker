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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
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
    draw = ImageDraw.Draw(img, "RGBA")
    draw.rectangle([x1, y1, x2, y2], fill=color)


def outline_rect(img, x1, y1, x2, y2, color):
    hline(img, x1, x2, y1, color)
    hline(img, x1, x2, y2, color)
    vline(img, x1, y1, y2, color)
    vline(img, x2, y1, y2, color)


def draw_hunters_split_backpack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    russet = PAL["orange"]
    green_roll = PAL["foliage"]
    strap = PAL["darkwood"]
    brass = PAL["yellow"]
    cavity = PAL["ink"]
    cloth = PAL["cream"]
    shadow = PAL["kuro"]

    # Ground contact shadow
    hline(img, 2, 8, 25, shadow[0])
    hline(img, 3, 8, 26, shadow[1])
    hline(img, 23, 29, 25, shadow[0])
    hline(img, 24, 30, 26, shadow[1])
    hline(img, 8, 23, 28, shadow[0])
    hline(img, 9, 23, 29, shadow[1])

    # Rolled green canvas flap behind the pack opening (x=8..23, y=3..9)
    hline(img, 10, 21, 3, green_roll[0])
    put(img, 9, 4, green_roll[0])
    put(img, 22, 4, green_roll[0])
    vline(img, 8, 5, 8, green_roll[0])
    vline(img, 23, 5, 8, green_roll[0])
    hline(img, 9, 22, 9, green_roll[0])

    hline(img, 10, 21, 4, green_roll[4])
    hline(img, 10, 16, 4, green_roll[5])
    hline(img, 9, 22, 5, green_roll[4])
    hline(img, 17, 22, 5, green_roll[3])
    hline(img, 9, 22, 6, green_roll[3])
    hline(img, 19, 22, 6, green_roll[2])
    hline(img, 9, 22, 7, green_roll[2])
    hline(img, 9, 22, 8, green_roll[1])

    # Spiral roll end detail on left and tuck on right
    put(img, 9, 5, green_roll[5])
    put(img, 10, 5, green_roll[3])
    put(img, 10, 6, green_roll[1])
    put(img, 9, 6, green_roll[4])
    put(img, 9, 7, green_roll[3])
    put(img, 10, 7, green_roll[2])
    put(img, 11, 6, green_roll[4])
    put(img, 21, 6, green_roll[1])
    put(img, 22, 5, green_roll[2])
    put(img, 22, 7, green_roll[1])

    # Roll tie-down leather straps
    for sx in (13, 18):
        put(img, sx, 3, strap[0])
        put(img, sx, 4, strap[4])
        put(img, sx, 5, brass[3])
        put(img, sx, 6, strap[3])
        put(img, sx, 7, strap[2])
        put(img, sx, 8, strap[1])

    # Left broad side pouch spread outward (x=1..8, y=11..25)
    hline(img, 4, 8, 11, russet[0])
    put(img, 3, 12, russet[0])
    hline(img, 4, 7, 12, russet[4])
    put(img, 8, 12, russet[3])

    put(img, 2, 13, russet[0])
    hline(img, 3, 6, 13, russet[4])
    hline(img, 7, 8, 13, russet[3])

    put(img, 2, 14, russet[0])
    hline(img, 3, 5, 14, russet[4])
    hline(img, 6, 8, 14, russet[3])

    put(img, 1, 15, russet[0])
    hline(img, 2, 5, 15, russet[3])
    hline(img, 6, 7, 15, russet[2])
    put(img, 8, 15, russet[1])

    # Left pouch flap lip and front body
    put(img, 1, 16, russet[0])
    hline(img, 2, 6, 16, russet[4])
    put(img, 7, 16, russet[3])
    put(img, 8, 16, russet[1])

    put(img, 1, 17, russet[0])
    hline(img, 2, 7, 17, russet[1])

    for y in range(18, 24):
        put(img, 1, y, russet[0])
        hline(img, 2, 3, y, russet[3])
        hline(img, 4, 6, y, russet[2])
        put(img, 7, y, russet[1])

    put(img, 1, 24, russet[0])
    hline(img, 2, 6, 24, russet[1])
    put(img, 7, 24, russet[0])
    hline(img, 2, 7, 25, russet[0])

    # Left pouch vertical strap + brass buckle
    for y in range(13, 16):
        put(img, 4, y, strap[4])
        put(img, 5, y, strap[3])
    put(img, 4, 16, strap[5])
    put(img, 5, 16, strap[4])
    put(img, 4, 17, brass[5])
    put(img, 5, 17, brass[3])
    put(img, 4, 18, brass[3])
    put(img, 5, 18, brass[2])
    for y in range(19, 22):
        put(img, 4, y, strap[2])
        put(img, 5, y, strap[1])

    # Right broad side pouch spread outward (x=23..30, y=11..25)
    hline(img, 23, 27, 11, russet[0])
    put(img, 23, 12, russet[2])
    hline(img, 24, 27, 12, russet[3])
    put(img, 28, 12, russet[0])

    hline(img, 23, 26, 13, russet[3])
    hline(img, 27, 28, 13, russet[2])
    put(img, 29, 13, russet[0])

    hline(img, 23, 25, 14, russet[3])
    hline(img, 26, 28, 14, russet[2])
    put(img, 29, 14, russet[0])

    put(img, 23, 15, russet[1])
    hline(img, 24, 26, 15, russet[2])
    hline(img, 27, 29, 15, russet[1])
    put(img, 30, 15, russet[0])

    put(img, 23, 16, russet[1])
    hline(img, 24, 27, 16, russet[3])
    hline(img, 28, 29, 16, russet[2])
    put(img, 30, 16, russet[0])

    hline(img, 24, 29, 17, russet[1])
    put(img, 30, 17, russet[0])

    for y in range(18, 24):
        hline(img, 24, 26, y, russet[2])
        hline(img, 27, 29, y, russet[1])
        put(img, 30, y, russet[0])

    put(img, 24, 24, russet[0])
    hline(img, 25, 29, 24, russet[1])
    put(img, 30, 24, russet[0])
    hline(img, 24, 29, 25, russet[0])

    # Right pouch vertical strap + brass buckle
    for y in range(13, 17):
        put(img, 26, y, strap[3])
        put(img, 27, y, strap[2])
    put(img, 26, 17, brass[4])
    put(img, 27, 17, brass[2])
    put(img, 26, 18, brass[2])
    put(img, 27, 18, brass[0])
    for y in range(19, 22):
        put(img, 26, y, strap[2])
        put(img, 27, y, strap[1])

    # Central russet pack body sitting open on its flat base (x=8..23, y=9..27)
    vline(img, 8, 9, 26, russet[0])
    vline(img, 23, 9, 26, russet[0])

    # Open mouth leather collar rim (top plane)
    vline(img, 9, 9, 15, russet[4])
    vline(img, 10, 10, 14, russet[3])
    vline(img, 21, 10, 14, russet[2])
    vline(img, 22, 9, 15, russet[2])
    hline(img, 10, 21, 9, russet[1])

    # Open dark interior cavity + folded canvas gear inside
    rect(img, 11, 10, 20, 14, cavity[0])
    rect(img, 12, 11, 20, 14, cavity[1])
    hline(img, 13, 18, 12, cloth[3])
    hline(img, 14, 16, 12, cloth[4])
    hline(img, 13, 19, 13, cloth[2])
    hline(img, 13, 19, 14, cloth[1])

    # Front rim of open mouth
    hline(img, 9, 22, 15, russet[3])
    hline(img, 10, 17, 15, russet[4])
    hline(img, 9, 22, 16, russet[2])
    hline(img, 10, 15, 16, russet[3])

    # Main pack front face
    hline(img, 9, 22, 17, russet[1])
    rect(img, 9, 18, 12, 24, russet[3])
    vline(img, 9, 18, 23, russet[4])
    rect(img, 13, 18, 18, 24, russet[2])
    rect(img, 19, 18, 22, 24, russet[1])

    # Front panel stitch seam & grommet straps
    hline(img, 11, 20, 19, russet[1])
    hline(img, 12, 17, 20, russet[3])
    vline(img, 11, 19, 24, russet[1])
    vline(img, 20, 19, 24, russet[0])

    put(img, 12, 17, brass[4])
    put(img, 19, 17, brass[3])
    vline(img, 12, 18, 23, strap[3])
    put(img, 12, 21, brass[4])
    vline(img, 19, 18, 23, strap[2])
    put(img, 19, 21, brass[3])

    # Reinforced flat base
    hline(img, 9, 14, 25, strap[4])
    hline(img, 15, 19, 25, strap[3])
    hline(img, 20, 22, 25, strap[2])
    hline(img, 9, 14, 26, strap[3])
    hline(img, 15, 19, 26, strap[2])
    hline(img, 20, 22, 26, strap[1])
    hline(img, 8, 23, 27, strap[0])

    return img


def draw_lodge_toboggan_settle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["cedar"]
    frame = PAL["darkwood"]
    wool = PAL["red"]
    metal = PAL["steel"]
    shadow = PAL["kuro"]

    # Contact shadow on lodge floor
    put(img, 5, 28, shadow[1])
    hline(img, 6, 44, 28, shadow[0])
    hline(img, 7, 45, 29, shadow[1])

    # Low settle skid rail and sturdy leg blocks (y=24..28)
    hline(img, 8, 42, 25, frame[0])
    hline(img, 8, 24, 26, frame[3])
    hline(img, 25, 42, 26, frame[2])
    hline(img, 8, 42, 27, frame[0])

    for bx1, bx2 in ((7, 11), (23, 27), (38, 42)):
        outline_rect(img, bx1, 24, bx2, 28, frame[0])
        vline(img, bx1 + 1, 25, 27, frame[4])
        vline(img, bx1 + 2, 25, 27, frame[3])
        vline(img, bx1 + 3, 25, 27, frame[2])

    # Broad slatted wooden toboggan seat deck (x=8..45, y=13..24)
    hline(img, 11, 44, 13, wood[0])

    # 4 parallel wooden slats and grooves with rounded right tips
    hline(img, 11, 25, 14, wood[5])
    hline(img, 26, 44, 14, wood[4])
    put(img, 45, 14, wood[0])

    hline(img, 11, 44, 15, wood[1])
    put(img, 45, 15, wood[0])

    hline(img, 10, 25, 16, wood[5])
    hline(img, 26, 44, 16, wood[4])
    put(img, 45, 16, wood[0])

    hline(img, 10, 44, 17, wood[1])
    put(img, 45, 17, wood[0])

    hline(img, 9, 25, 18, wood[5])
    hline(img, 26, 44, 18, wood[4])
    put(img, 45, 18, wood[0])

    hline(img, 9, 44, 19, wood[1])
    put(img, 45, 19, wood[0])

    hline(img, 8, 25, 20, wood[5])
    hline(img, 26, 44, 20, wood[4])
    put(img, 45, 20, wood[0])

    hline(img, 8, 28, 21, wood[6])
    hline(img, 29, 44, 21, wood[5])
    put(img, 45, 21, wood[0])

    # Front thickness of front toboggan slat
    hline(img, 7, 25, 22, wood[3])
    hline(img, 26, 43, 22, wood[2])
    put(img, 44, 22, wood[0])

    hline(img, 7, 25, 23, wood[2])
    hline(img, 26, 43, 23, wood[1])
    put(img, 44, 23, wood[0])

    hline(img, 7, 43, 24, wood[0])

    # Cross-cleats (battens) binding slats on left and right
    for cx in (12, 41):
        put(img, cx, 13, frame[0])
        put(img, cx + 1, 13, frame[0])
        vline(img, cx, 14, 21, frame[4])
        vline(img, cx + 1, 14, 21, frame[3])
        put(img, cx, 22, frame[3])
        put(img, cx + 1, 22, frame[2])
        put(img, cx, 23, frame[2])
        put(img, cx + 1, 23, frame[1])
        put(img, cx, 24, frame[0])
        put(img, cx + 1, 24, frame[0])
        put(img, cx, 15, metal[5])
        put(img, cx, 20, metal[5])

    # Curled toboggan nose serving as one high left arm (x=2..12, y=3..24)
    # Column x=2: leftmost outer belly outline
    vline(img, 2, 7, 17, wood[0])

    # Column x=3: rising outer-left curve with slat lines
    vline(img, 3, 5, 6, wood[0])
    put(img, 3, 7, wood[5])
    put(img, 3, 8, wood[5])
    put(img, 3, 9, wood[2])
    put(img, 3, 10, wood[6])
    put(img, 3, 11, wood[2])
    put(img, 3, 12, wood[6])
    put(img, 3, 13, wood[2])
    put(img, 3, 14, wood[5])
    put(img, 3, 15, wood[5])
    put(img, 3, 16, wood[4])
    put(img, 3, 17, wood[4])
    vline(img, 3, 18, 19, wood[0])

    # Column x=4: rising curved slats turning into front spiral
    put(img, 4, 4, wood[0])
    put(img, 4, 5, wood[6])
    put(img, 4, 6, wood[6])
    put(img, 4, 7, wood[2])
    put(img, 4, 8, wood[6])
    put(img, 4, 9, wood[2])
    put(img, 4, 10, wood[6])
    put(img, 4, 11, wood[6])
    put(img, 4, 12, wood[4])
    put(img, 4, 13, wood[1])
    vline(img, 4, 14, 17, wood[4])
    vline(img, 4, 18, 19, wood[3])
    vline(img, 4, 20, 21, wood[0])

    # Columns x=5..8: broad 4-slat curved top arch + shaded inner hollow underneath
    for x in range(5, 9):
        top_hi = wood[6] if x <= 7 else wood[5]
        front_rim = wood[4] if x <= 7 else wood[3]
        put(img, x, 3, wood[0])
        put(img, x, 4, top_hi)
        put(img, x, 5, wood[2])
        put(img, x, 6, top_hi)
        put(img, x, 7, wood[2])
        put(img, x, 8, top_hi)
        put(img, x, 9, wood[2])
        put(img, x, 10, wood[6] if x <= 8 else wood[5])
        put(img, x, 11, front_rim)
        put(img, x, 12, wood[0])
        vline(img, x, 13, 15, wood[1])
        vline(img, x, 16, 18, wood[2])

    # Lower curve transitions for x=5..8 into flat seat deck
    vline(img, 5, 20, 21, wood[3])
    put(img, 5, 19, wood[2])
    put(img, 5, 22, wood[0])

    vline(img, 6, 19, 20, wood[4])
    vline(img, 6, 21, 22, wood[3])
    put(img, 6, 23, wood[0])

    put(img, 7, 19, wood[3])
    vline(img, 7, 20, 21, wood[5])
    vline(img, 7, 22, 23, wood[3])
    put(img, 7, 24, wood[0])

    # Column x=9: arch top + inward curl dowel inside C-hook
    put(img, 9, 3, wood[0])
    for y_slat in (4, 6, 8, 10):
        put(img, 9, y_slat, wood[5])
    for y_grv in (5, 7, 9):
        put(img, 9, y_grv, wood[2])
    put(img, 9, 11, wood[3])
    put(img, 9, 12, wood[0])
    put(img, 9, 13, wood[1])
    put(img, 9, 14, frame[4])
    put(img, 9, 15, frame[2])
    put(img, 9, 16, wood[0])
    put(img, 9, 17, wood[2])
    put(img, 9, 18, wood[3])

    # Column x=10: downward-curling nose tip
    put(img, 10, 4, wood[0])
    for y_slat in (5, 7, 9, 10):
        put(img, 10, y_slat, wood[4])
    for y_grv in (6, 8):
        put(img, 10, y_grv, wood[1])
    vline(img, 10, 11, 12, wood[4])
    vline(img, 10, 13, 14, wood[3])
    put(img, 10, 15, wood[0])
    put(img, 10, 16, frame[2])
    put(img, 10, 17, wood[2])
    put(img, 10, 18, wood[3])

    # Column x=11..12: outer-right tip of curl + diagonal tension strap to cleat
    put(img, 11, 5, wood[0])
    for y_slat in (6, 8, 10, 11):
        put(img, 11, y_slat, wood[3])
    for y_grv in (7, 9):
        put(img, 11, y_grv, wood[1])
    vline(img, 11, 12, 13, wood[2])
    put(img, 11, 14, wood[0])
    vline(img, 11, 17, 18, frame[2])
    vline(img, 12, 6, 12, wood[0])

    # Red wool pad across the slats (x=15..39, y=13..22)
    hline(img, 16, 38, 13, wool[0])
    vline(img, 15, 14, 21, wool[0])
    vline(img, 39, 14, 21, wool[0])
    hline(img, 16, 38, 22, wool[0])

    # Wool pad top plane
    rect(img, 16, 14, 28, 17, wool[4])
    rect(img, 29, 14, 38, 17, wool[3])
    rect(img, 16, 18, 27, 19, wool[3])
    rect(img, 28, 18, 38, 19, wool[2])
    hline(img, 17, 27, 14, wool[5])
    vline(img, 16, 14, 17, wool[5])
    hline(img, 17, 26, 19, wool[4])
    hline(img, 27, 36, 19, wool[3])

    # Wool pad front overhang thickness
    hline(img, 16, 26, 20, wool[3])
    hline(img, 27, 38, 20, wool[2])
    hline(img, 16, 24, 21, wool[2])
    hline(img, 25, 38, 21, wool[1])

    # Quilted bolster seams and button tufts
    for sx in (23, 31):
        vline(img, sx, 14, 19, wool[2])
        put(img, sx, 20, wool[1])
        put(img, sx, 21, wool[0])
        put(img, sx + 1, 14, wool[5])
        put(img, sx + 1, 15, wool[4])

    for tx in (19, 27, 35):
        put(img, tx, 16, wool[1])
        put(img, tx + 1, 16, wool[2])
        put(img, tx - 1, 15, wool[5])

    # Small dark straps tying wool pad to front slat
    put(img, 18, 22, frame[3])
    put(img, 18, 23, frame[1])
    put(img, 36, 22, frame[2])
    put(img, 36, 23, frame[1])

    return img


def draw_cork_block(img, x1, y1, x2, y2, top_rows, is_left):
    ochre = PAL["yellow"]
    outline_rect(img, x1, y1, x2, y2, ochre[0])

    # Top plane of cork block
    for y in range(y1 + 1, y1 + 1 + top_rows):
        for x in range(x1 + 1, x2):
            if is_left:
                col = ochre[4] if x < x2 - 1 else ochre[3]
            else:
                col = ochre[3] if x < x2 - 1 else ochre[2]
            put(img, x, y, col)

    # Top-left light highlight along block top bevel
    if is_left:
        hline(img, x1 + 1, min(x1 + 3, x2 - 1), y1 + 1, ochre[5])
        put(img, x1 + 1, y1 + 2, ochre[5])
    else:
        hline(img, x1 + 1, max(x1 + 1, x2 - 2), y1 + 1, ochre[4])

    # Cork pore texture speckle on top plane
    put(img, x1 + 2, y1 + top_rows, ochre[2])
    if x2 - x1 >= 7:
        put(img, x2 - 3, y1 + 1, ochre[2] if not is_left else ochre[3])

    # Front vertical thickness face of cork block
    front_start = y1 + 1 + top_rows
    for y in range(front_start, y2):
        is_first_front = (y == front_start)
        for x in range(x1 + 1, x2):
            if is_first_front:
                if is_left:
                    col = ochre[3] if x == x1 + 1 else (ochre[2] if x < x2 - 1 else ochre[1])
                else:
                    col = ochre[2] if x < x2 - 2 else ochre[1]
            else:
                if is_left:
                    col = ochre[2] if x <= x1 + 2 else ochre[1]
                else:
                    col = ochre[1]
            put(img, x, y, col)

    # Subtle cork pore dot on front face
    if y2 - front_start >= 2 and x2 - x1 >= 6:
        put(img, (x1 + x2) // 2, y2 - 1, ochre[0] if not is_left else ochre[1])


def draw_hunters_cork_vest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    canvas = PAL["moss"]
    neck_dark = PAL["ink"]
    strap = PAL["darkwood"]
    metal = PAL["steel"]
    shadow = PAL["kuro"]

    # Ground contact shadow split at front opening
    put(img, 2, 26, shadow[1])
    put(img, 3, 27, shadow[0])
    hline(img, 3, 14, 28, shadow[0])
    hline(img, 4, 14, 29, shadow[1])

    put(img, 29, 26, shadow[0])
    put(img, 30, 27, shadow[1])
    hline(img, 17, 29, 28, shadow[0])
    hline(img, 18, 29, 29, shadow[1])

    hline(img, 15, 16, 21, shadow[0])
    hline(img, 15, 16, 22, shadow[1])

    # Upper back collar and prominent dark neck opening (x=12..19, y=4..20)
    hline(img, 12, 19, 4, canvas[0])
    hline(img, 12, 15, 5, canvas[3])
    hline(img, 16, 19, 5, canvas[2])
    hline(img, 12, 19, 6, canvas[0])

    # Deep dark neck opening cavity + quilted upper back lining inside split
    rect(img, 12, 7, 19, 10, neck_dark[0])
    rect(img, 12, 11, 19, 13, neck_dark[1])
    put(img, 15, 9, neck_dark[1])
    put(img, 16, 12, neck_dark[2])

    rect(img, 14, 14, 17, 17, neck_dark[1])
    rect(img, 14, 18, 17, 19, neck_dark[0])
    hline(img, 14, 17, 20, canvas[0])

    # Left open canvas vest panel with armhole scoop (x=2..14, y=3..27)
    hline(img, 8, 11, 3, canvas[0])
    put(img, 7, 4, canvas[0])
    hline(img, 8, 11, 4, canvas[4])
    put(img, 12, 4, canvas[0])

    vline(img, 6, 5, 9, canvas[0])
    put(img, 5, 10, canvas[0])
    put(img, 6, 10, canvas[4])
    put(img, 4, 11, canvas[0])
    hline(img, 5, 6, 11, canvas[4])
    put(img, 3, 12, canvas[0])
    hline(img, 4, 5, 12, canvas[4])

    vline(img, 2, 13, 25, canvas[0])
    put(img, 3, 26, canvas[0])
    vline(img, 14, 13, 26, canvas[0])

    rect(img, 3, 13, 13, 24, canvas[3])
    rect(img, 3, 13, 4, 23, canvas[4])
    hline(img, 3, 13, 25, canvas[2])
    hline(img, 4, 13, 26, canvas[1])
    hline(img, 4, 14, 27, canvas[0])

    # Right open canvas vest panel with armhole scoop (x=17..29, y=3..27)
    hline(img, 20, 23, 3, canvas[0])
    put(img, 19, 4, canvas[0])
    hline(img, 20, 23, 4, canvas[3])
    put(img, 24, 4, canvas[0])

    vline(img, 25, 5, 9, canvas[0])
    put(img, 25, 10, canvas[2])
    put(img, 26, 10, canvas[0])
    hline(img, 25, 26, 11, canvas[2])
    put(img, 27, 11, canvas[0])
    hline(img, 26, 27, 12, canvas[2])
    put(img, 28, 12, canvas[0])

    vline(img, 29, 13, 25, canvas[0])
    put(img, 28, 26, canvas[0])
    vline(img, 17, 13, 26, canvas[0])

    rect(img, 18, 13, 26, 24, canvas[2])
    rect(img, 27, 13, 28, 24, canvas[1])
    hline(img, 18, 28, 25, canvas[2])
    hline(img, 18, 27, 26, canvas[1])
    hline(img, 17, 27, 27, canvas[0])

    # Two thick rows of ochre cork blocks flanking the dark neck opening
    # Left thick row (3 stacked chunky 3/4 cork blocks)
    draw_cork_block(img, 7, 5, 12, 10, top_rows=2, is_left=True)
    draw_cork_block(img, 5, 11, 13, 17, top_rows=3, is_left=True)
    draw_cork_block(img, 5, 18, 13, 25, top_rows=3, is_left=True)

    # Right thick row (3 stacked chunky 3/4 cork blocks)
    draw_cork_block(img, 19, 5, 24, 10, top_rows=2, is_left=False)
    draw_cork_block(img, 18, 11, 26, 17, top_rows=3, is_left=False)
    draw_cork_block(img, 18, 18, 26, 25, top_rows=3, is_left=False)

    # Retaining strap tabs on outer sides and unfastened clasps at open center split
    for y_strap in (14, 21):
        hline(img, 3, 5, y_strap, strap[3])
        put(img, 3, y_strap + 1, strap[1])
        hline(img, 26, 28, y_strap, strap[2])
        put(img, 28, y_strap + 1, strap[1])

    # Open tie tabs + steel D-rings along central split
    hline(img, 13, 14, 14, strap[4])
    put(img, 15, 14, metal[5])
    hline(img, 17, 18, 14, strap[3])
    put(img, 16, 15, strap[2])

    hline(img, 13, 14, 21, strap[4])
    put(img, 14, 22, metal[5])
    hline(img, 17, 18, 21, strap[3])
    put(img, 17, 22, metal[3])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunters-split-backpack", (32, 32), draw_hunters_split_backpack()),
        ("fa-lodge-toboggan-settle", (48, 32), draw_lodge_toboggan_settle()),
        ("fa-hunters-cork-vest", (32, 32), draw_hunters_cork_vest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()