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


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def C(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=color)


def box(img, x0, y0, x1, y1, outline, fill=None):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=fill, outline=outline)


def draw_lectern_drawer_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contact shadows under chest feet and pulled-out drawer
    rect(img, 3, 27, 27, 28, C("asphalt", 0))
    px(img, 2, 27, C("asphalt", 1))
    px(img, 28, 27, C("asphalt", 1))
    rect(img, 6, 29, 23, 30, C("asphalt", 0))
    px(img, 5, 29, C("asphalt", 1))
    px(img, 24, 29, C("asphalt", 1))
    px(img, 6, 30, C("asphalt", 1))
    px(img, 23, 30, C("asphalt", 1))

    # Chest feet
    box(img, 3, 25, 6, 27, C("blue", 0), C("blue", 2))
    px(img, 4, 26, C("blue", 3))
    box(img, 24, 25, 27, 27, C("blue", 0), C("blue", 1))

    # Main lower chest carcass
    box(img, 3, 15, 27, 26, C("blue", 0), C("blue", 2))
    vline(img, 4, 16, 25, C("blue", 4))
    vline(img, 5, 16, 25, C("blue", 3))
    vline(img, 25, 16, 25, C("blue", 2))
    vline(img, 26, 16, 25, C("blue", 1))
    hline(img, 4, 24, 16, C("blue", 1))
    hline(img, 5, 18, 17, C("blue", 3))
    hline(img, 19, 25, 17, C("blue", 2))
    hline(img, 5, 24, 18, C("blue", 0))

    # Right-side open chest rim & cavity under propped lid
    box(img, 24, 11, 27, 15, C("blue", 0), C("blue", 2))
    hline(img, 25, 26, 12, C("blue", 4))
    hline(img, 25, 26, 13, C("blue", 3))
    rect(img, 24, 7, 25, 13, C("cedar", 1))
    vline(img, 24, 7, 13, C("cedar", 0))
    px(img, 25, 11, C("cedar", 3))

    # Brass side prop arm bracing the raised sloping lid
    arm_outline = [
        (24, 4), (25, 4), (25, 5), (26, 5), (26, 6), (26, 7),
        (27, 7), (27, 8), (27, 9), (28, 9), (28, 10), (28, 11),
        (28, 12), (28, 13), (27, 14),
        (24, 7), (25, 8), (25, 9), (25, 10), (26, 11), (26, 12), (26, 13),
    ]
    for ax, ay in arm_outline:
        px(img, ax, ay, C("yellow", 0))

    px(img, 24, 5, C("yellow", 5))
    px(img, 24, 6, C("yellow", 4))
    px(img, 25, 6, C("yellow", 5))
    px(img, 25, 7, C("yellow", 4))
    px(img, 26, 8, C("yellow", 5))
    px(img, 26, 9, C("yellow", 4))
    px(img, 26, 10, C("yellow", 3))
    px(img, 27, 10, C("yellow", 4))
    px(img, 27, 11, C("yellow", 4))
    px(img, 27, 12, C("yellow", 3))
    px(img, 27, 13, C("yellow", 5))

    # Sloping blue lectern lid
    box(img, 3, 2, 24, 15, C("blue", 0), C("blue", 3))
    hline(img, 4, 16, 3, C("blue", 5))
    hline(img, 17, 23, 3, C("blue", 4))
    vline(img, 4, 3, 13, C("blue", 4))
    vline(img, 23, 4, 13, C("blue", 2))

    # Recessed sloping lid tray
    hline(img, 5, 22, 4, C("blue", 1))
    vline(img, 5, 4, 12, C("blue", 1))
    rect(img, 6, 5, 22, 12, C("blue", 3))
    rect(img, 6, 5, 13, 7, C("blue", 4))
    rect(img, 15, 9, 22, 12, C("blue", 2))
    hline(img, 6, 8, 8, C("blue", 4))
    hline(img, 18, 21, 7, C("blue", 2))

    # Front book-stop ledge across bottom of sloping lid
    hline(img, 4, 15, 13, C("blue", 5))
    hline(img, 16, 23, 13, C("blue", 4))
    hline(img, 4, 17, 14, C("blue", 3))
    hline(img, 18, 23, 14, C("blue", 2))
    rect(img, 4, 13, 5, 14, C("yellow", 4))
    px(img, 4, 13, C("yellow", 5))
    rect(img, 22, 13, 23, 14, C("yellow", 3))
    px(img, 22, 13, C("yellow", 4))
    hline(img, 3, 24, 15, C("blue", 0))

    # Thick red dictionary volume laid in the sloping lid
    vline(img, 21, 5, 12, C("blue", 1))
    box(img, 8, 3, 20, 12, C("red", 0), C("red", 3))

    # Rounded leather spine with gold ribs
    vline(img, 8, 3, 12, C("red", 0))
    vline(img, 9, 4, 10, C("red", 4))
    px(img, 9, 4, C("red", 5))
    vline(img, 10, 4, 10, C("red", 2))
    for ry in (5, 7, 9):
        px(img, 9, ry, C("yellow", 5))
        px(img, 10, ry, C("yellow", 3))

    # Front red cover and gold emblem
    rect(img, 11, 4, 18, 9, C("red", 3))
    hline(img, 11, 16, 4, C("red", 4))
    vline(img, 11, 4, 7, C("red", 4))
    px(img, 11, 4, C("red", 5))
    rect(img, 15, 8, 18, 9, C("red", 2))
    hline(img, 10, 18, 10, C("red", 1))

    px(img, 14, 6, C("yellow", 5))
    px(img, 15, 6, C("yellow", 4))
    px(img, 13, 7, C("yellow", 4))
    px(img, 16, 7, C("yellow", 3))
    px(img, 14, 8, C("yellow", 4))
    px(img, 15, 8, C("yellow", 3))

    # Thick cream page block & clasp
    hline(img, 10, 15, 11, C("cream", 5))
    hline(img, 16, 19, 11, C("cream", 4))
    px(img, 10, 11, C("cream", 6))
    vline(img, 19, 4, 8, C("cream", 4))
    vline(img, 19, 9, 11, C("cream", 3))
    px(img, 19, 7, C("yellow", 4))
    vline(img, 20, 4, 12, C("red", 0))
    hline(img, 9, 20, 12, C("red", 0))

    # Shallow drawer pulled forward: open cedar sides and interior slips
    vline(img, 6, 19, 21, C("cedar", 0))
    vline(img, 7, 19, 21, C("cedar", 5))
    px(img, 7, 19, C("cedar", 6))
    vline(img, 22, 19, 21, C("cedar", 4))
    vline(img, 23, 19, 21, C("cedar", 0))

    hline(img, 8, 21, 19, C("cedar", 0))
    rect(img, 8, 20, 21, 21, C("cedar", 2))
    rect(img, 9, 20, 14, 21, C("cream", 5))
    hline(img, 9, 13, 20, C("cream", 6))
    hline(img, 10, 13, 21, C("cream", 3))
    rect(img, 16, 20, 20, 21, C("cream", 4))
    hline(img, 16, 19, 20, C("cream", 5))

    # Pulled-forward blue drawer front face
    box(img, 5, 22, 24, 28, C("blue", 0), C("blue", 3))
    hline(img, 6, 16, 23, C("blue", 5))
    hline(img, 17, 23, 23, C("blue", 4))
    vline(img, 6, 23, 27, C("blue", 4))
    rect(img, 7, 26, 22, 27, C("blue", 2))
    vline(img, 23, 24, 27, C("blue", 1))

    # Brass drawer bail pull
    px(img, 12, 25, C("yellow", 4))
    px(img, 17, 25, C("yellow", 3))
    hline(img, 13, 15, 26, C("yellow", 5))
    px(img, 16, 26, C("yellow", 4))
    hline(img, 12, 17, 27, C("blue", 1))

    return img


def draw_hornbook_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contact shadow under low walnut bin
    rect(img, 3, 29, 28, 30, C("asphalt", 0))
    px(img, 2, 29, C("asphalt", 1))
    px(img, 29, 29, C("asphalt", 1))
    px(img, 3, 30, C("asphalt", 1))
    px(img, 28, 30, C("asphalt", 1))

    # Back & side rims and deep dark walnut bin interior
    box(img, 3, 13, 28, 22, C("darkwood", 0), C("darkwood", 1))
    hline(img, 4, 19, 14, C("wood", 5))
    hline(img, 20, 27, 14, C("darkwood", 5))
    hline(img, 6, 25, 15, C("darkwood", 2))
    vline(img, 4, 14, 20, C("wood", 5))
    vline(img, 5, 15, 20, C("darkwood", 4))
    vline(img, 26, 15, 20, C("darkwood", 3))
    vline(img, 27, 14, 20, C("darkwood", 5))
    rect(img, 6, 16, 25, 18, C("darkwood", 1))
    rect(img, 6, 19, 25, 21, C("darkwood", 0))

    # --- Board 1: Back-Left Hornbook (handle-up, broad ivory panel underneath) ---
    hline(img, 9, 10, 1, C("cha", 0))
    rect(img, 8, 2, 11, 6, C("cha", 0))
    vline(img, 9, 2, 6, C("cha", 7))
    vline(img, 10, 2, 6, C("cha", 5))
    px(img, 10, 3, C("cha", 0))
    px(img, 9, 3, C("cha", 5))

    hline(img, 6, 13, 7, C("cha", 0))
    hline(img, 7, 10, 7, C("cha", 7))
    hline(img, 11, 12, 7, C("cha", 5))

    box(img, 4, 8, 15, 20, C("cha", 0), C("cha", 5))
    hline(img, 5, 11, 8, C("cha", 7))
    hline(img, 12, 14, 8, C("cha", 6))
    vline(img, 5, 8, 19, C("cha", 6))
    vline(img, 14, 9, 19, C("cha", 4))

    # Broad ivory panel on Board 1
    rect(img, 6, 9, 13, 19, C("cream", 5))
    hline(img, 6, 11, 9, C("cream", 6))
    vline(img, 6, 9, 15, C("cream", 6))
    px(img, 6, 9, C("white", 6))
    rect(img, 10, 15, 13, 19, C("cream", 4))
    px(img, 6, 10, C("yellow", 4))
    px(img, 13, 10, C("yellow", 3))
    px(img, 7, 11, C("red", 3))
    hline(img, 9, 11, 11, C("cream", 1))
    hline(img, 7, 12, 13, C("cream", 1))
    px(img, 10, 13, C("cream", 5))
    hline(img, 7, 11, 15, C("cream", 1))
    px(img, 9, 15, C("cream", 5))
    hline(img, 7, 10, 17, C("cream", 2))

    # --- Board 2: Back-Right Hornbook (handle-up, broad ivory panel underneath) ---
    hline(img, 21, 22, 2, C("cha", 0))
    rect(img, 20, 3, 23, 7, C("cha", 0))
    vline(img, 21, 3, 7, C("cha", 6))
    px(img, 21, 3, C("cha", 7))
    vline(img, 22, 3, 7, C("cha", 4))
    px(img, 22, 4, C("cha", 0))
    px(img, 21, 4, C("cha", 5))

    hline(img, 18, 25, 8, C("cha", 0))
    hline(img, 19, 22, 8, C("cha", 6))
    hline(img, 23, 24, 8, C("cha", 5))

    box(img, 16, 9, 27, 20, C("cha", 0), C("cha", 4))
    hline(img, 17, 23, 9, C("cha", 6))
    hline(img, 24, 26, 9, C("cha", 5))
    vline(img, 17, 9, 19, C("cha", 5))
    vline(img, 26, 10, 19, C("cha", 3))

    # Broad ivory panel on Board 2
    rect(img, 18, 10, 25, 19, C("cream", 5))
    hline(img, 18, 22, 10, C("cream", 6))
    vline(img, 18, 10, 15, C("cream", 6))
    rect(img, 21, 15, 25, 19, C("cream", 4))
    vline(img, 25, 14, 19, C("cream", 3))
    px(img, 18, 11, C("yellow", 4))
    px(img, 25, 11, C("yellow", 3))
    px(img, 19, 12, C("red", 3))
    hline(img, 21, 24, 12, C("cream", 1))
    hline(img, 19, 24, 14, C("cream", 1))
    px(img, 22, 14, C("cream", 5))
    hline(img, 19, 23, 16, C("cream", 1))
    px(img, 21, 16, C("cream", 4))

    # Subtle occlusion shadow from foremost board onto rear boards
    vline(img, 8, 10, 19, C("cream", 2))
    vline(img, 23, 12, 19, C("cream", 2))

    # --- Board 3: Foremost Hornbook (turned slightly sideways) ---
    # Turned handle with visible right side-thickness edge
    px(img, 14, 4, C("cha", 0))
    px(img, 15, 4, C("cha", 0))
    px(img, 16, 5, C("cha", 0))
    px(img, 17, 5, C("cha", 0))
    vline(img, 13, 5, 9, C("cha", 0))
    vline(img, 14, 5, 9, C("cha", 7))
    vline(img, 15, 5, 10, C("cha", 6))
    px(img, 15, 6, C("cha", 0))
    px(img, 15, 7, C("cha", 1))
    vline(img, 16, 6, 10, C("cha", 5))
    vline(img, 17, 6, 10, C("cha", 3))
    vline(img, 18, 6, 10, C("cha", 0))

    # Skewed paddle shoulders & wooden frame (stepping down-right)
    vline(img, 9, 10, 21, C("cha", 0))
    hline(img, 10, 13, 9, C("cha", 0))
    hline(img, 18, 21, 10, C("cha", 0))

    for x in range(10, 20):
        ty = 10 if x <= 12 else (11 if x <= 16 else 12)
        vline(img, x, ty, 21, C("cha", 6))
    vline(img, 10, 10, 21, C("cha", 7))
    hline(img, 10, 12, 10, C("cha", 7))
    vline(img, 19, 12, 21, C("cha", 5))

    # Visible 2px right side-thickness plane of turned board
    vline(img, 20, 11, 21, C("cha", 4))
    vline(img, 21, 11, 21, C("cha", 2))
    vline(img, 22, 11, 21, C("cha", 0))

    # Skewed broad ivory panel on Board 3
    vline(img, 11, 11, 21, C("cream", 6))
    vline(img, 12, 11, 21, C("cream", 6))
    px(img, 11, 11, C("white", 6))
    for x in (13, 14, 15):
        vline(img, x, 12, 21, C("cream", 5))
        px(img, x, 12, C("cream", 6))
    for x in (16, 17, 18):
        vline(img, x, 13, 21, C("cream", 4))
    vline(img, 18, 16, 21, C("cream", 3))

    px(img, 11, 12, C("yellow", 5))
    px(img, 18, 14, C("yellow", 3))

    # Diagonal primer lines following the sideways angle
    px(img, 12, 13, C("red", 3))
    px(img, 14, 14, C("cream", 1))
    px(img, 15, 14, C("cream", 1))
    px(img, 17, 15, C("cream", 1))

    px(img, 12, 16, C("cream", 1))
    px(img, 13, 16, C("cream", 1))
    px(img, 15, 17, C("cream", 1))
    px(img, 16, 17, C("cream", 1))
    px(img, 17, 18, C("cream", 1))

    px(img, 12, 19, C("cream", 2))
    px(img, 14, 20, C("cream", 2))
    px(img, 15, 20, C("cream", 2))

    # --- Low Walnut Bin: Front Wall & Scooped Display Rim ---
    rect(img, 4, 20, 8, 27, C("darkwood", 3))
    hline(img, 4, 8, 19, C("darkwood", 0))
    hline(img, 4, 8, 20, C("wood", 5))
    vline(img, 8, 19, 21, C("darkwood", 0))

    rect(img, 23, 20, 27, 27, C("darkwood", 2))
    hline(img, 23, 27, 19, C("darkwood", 0))
    hline(img, 23, 27, 20, C("darkwood", 5))
    vline(img, 23, 19, 21, C("darkwood", 0))

    hline(img, 9, 22, 21, C("darkwood", 0))
    hline(img, 9, 17, 22, C("wood", 5))
    hline(img, 18, 22, 22, C("wood", 4))
    rect(img, 9, 23, 22, 27, C("darkwood", 3))

    # Walnut front face molding, grain, dovetails & corner feet
    vline(img, 3, 19, 29, C("darkwood", 0))
    vline(img, 28, 19, 29, C("darkwood", 0))
    vline(img, 4, 20, 27, C("darkwood", 5))
    vline(img, 27, 21, 27, C("darkwood", 1))

    for jy in (22, 24, 26):
        hline(img, 4, 5, jy, C("wood", 4))
        hline(img, 26, 27, jy, C("darkwood", 4))

    hline(img, 7, 24, 24, C("darkwood", 2))
    hline(img, 7, 16, 25, C("darkwood", 4))
    hline(img, 17, 24, 25, C("darkwood", 3))
    hline(img, 6, 25, 27, C("darkwood", 1))
    hline(img, 3, 28, 28, C("darkwood", 0))

    box(img, 3, 27, 6, 29, C("darkwood", 0), C("darkwood", 3))
    box(img, 25, 27, 28, 29, C("darkwood", 0), C("darkwood", 2))

    return img


def draw_ring_bound_slate_book():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Contact shadow under flat left leaf & drop shadow under lifted right leaf
    hline(img, 2, 14, 14, C("asphalt", 0))
    px(img, 1, 14, C("asphalt", 1))
    hline(img, 15, 16, 13, C("ink", 0))
    hline(img, 15, 16, 14, C("asphalt", 0))

    hline(img, 17, 28, 14, C("asphalt", 0))
    px(img, 29, 14, C("asphalt", 1))
    hline(img, 18, 21, 13, C("asphalt", 0))
    hline(img, 22, 23, 13, C("asphalt", 1))

    # --- Left Leaf: Flat on Floor (x=1..14, y=2..13) ---
    hline(img, 2, 14, 2, C("cedar", 0))
    hline(img, 2, 14, 13, C("cedar", 0))
    vline(img, 1, 3, 12, C("cedar", 0))
    vline(img, 14, 2, 13, C("cedar", 0))

    # Pale wood frame top plane
    rect(img, 2, 3, 13, 8, C("cedar", 5))
    hline(img, 2, 10, 3, C("cedar", 6))
    px(img, 2, 3, C("cream", 5))
    vline(img, 2, 4, 8, C("cedar", 6))
    hline(img, 2, 10, 8, C("cream", 5))
    hline(img, 11, 13, 8, C("cedar", 6))

    # Sunken black slate panel 1 (x=3..12, y=4..7)
    hline(img, 3, 12, 4, C("kuro", 0))
    vline(img, 3, 4, 7, C("kuro", 0))
    rect(img, 4, 5, 12, 7, C("kuro", 2))
    rect(img, 9, 6, 12, 7, C("kuro", 1))
    px(img, 5, 5, C("kuro", 3))
    px(img, 6, 5, C("kuro", 3))
    px(img, 4, 6, C("kuro", 3))
    hline(img, 6, 8, 6, C("kuro", 5))
    px(img, 10, 5, C("kuro", 4))

    # Thick front face of pale wood frame 1 (y=9..12)
    hline(img, 2, 13, 9, C("cedar", 5))
    hline(img, 2, 13, 10, C("cedar", 4))
    hline(img, 2, 13, 11, C("cedar", 3))
    hline(img, 2, 13, 12, C("cedar", 2))
    hline(img, 5, 8, 10, C("cedar", 5))
    px(img, 3, 10, C("cedar", 2))
    px(img, 12, 10, C("cedar", 2))

    # Spine hinge cleft
    rect(img, 15, 4, 16, 12, C("ink", 0))

    # --- Right Leaf: Lifted Slightly Above the Floor (x=17..30) ---
    for x in range(17, 31):
        lift = 0 if x <= 19 else (1 if x <= 24 else 2)
        yt = 2 - lift
        yb = 13 - lift

        if x == 17:
            vline(img, 17, yt, yb, C("cedar", 0))
        elif x == 18:
            px(img, 18, yt, C("cedar", 0))
            vline(img, 18, yt + 1, yt + 5, C("cedar", 5))
            px(img, 18, yt + 6, C("cedar", 6))
            px(img, 18, yt + 7, C("cedar", 4))
            px(img, 18, yt + 8, C("cedar", 3))
            px(img, 18, yt + 9, C("cedar", 2))
            px(img, 18, yt + 10, C("cedar", 2))
            px(img, 18, yb, C("cedar", 0))
        elif 19 <= x <= 28:
            px(img, x, yt, C("cedar", 0))
            px(img, x, yt + 1, C("cedar", 6) if x < 25 else C("cedar", 5))

            # Sunken black slate panel 2
            px(img, x, yt + 2, C("kuro", 0))
            if x == 19:
                vline(img, 19, yt + 3, yt + 5, C("kuro", 0))
            else:
                vline(img, x, yt + 3, yt + 5, C("kuro", 2))
                if 21 <= x <= 25:
                    px(img, x, yt + 3, C("kuro", 3))
                if x >= 26:
                    px(img, x, yt + 5, C("kuro", 1))

            # Front pale wood bevel & thick front face
            px(img, x, yt + 6, C("cream", 5) if x < 24 else C("cedar", 6))
            px(img, x, yt + 7, C("cedar", 5) if x < 25 else C("cedar", 4))
            px(img, x, yt + 8, C("cedar", 4) if x < 26 else C("cedar", 3))
            px(img, x, yt + 9, C("cedar", 3) if x < 26 else C("cedar", 2))
            px(img, x, yt + 10, C("cedar", 2) if x < 25 else C("cedar", 1))
            px(img, x, yb, C("cedar", 0))
        elif x == 29:
            px(img, 29, yt, C("cedar", 0))
            vline(img, 29, yt + 1, yt + 5, C("cedar", 5))
            px(img, 29, yt + 6, C("cedar", 6))
            px(img, 29, yt + 7, C("cedar", 4))
            px(img, 29, yt + 8, C("cedar", 3))
            px(img, 29, yt + 9, C("cedar", 2))
            px(img, 29, yt + 10, C("cedar", 1))
            px(img, 29, yb, C("cedar", 0))
        elif x == 30:
            vline(img, 30, yt + 1, yb - 1, C("cedar", 0))

    # Chalk marks & frame tenon pins on lifted right leaf
    px(img, 22, 5, C("kuro", 5))
    px(img, 23, 5, C("kuro", 5))
    px(img, 26, 3, C("kuro", 4))
    px(img, 20, 9, C("cedar", 2))
    px(img, 28, 8, C("cedar", 1))

    # --- Twin Copper Rings at the Spine (x=13..18) ---
    for ry in (1, 6):
        hline(img, 14, 17, ry, C("aka", 0))
        px(img, 13, ry + 1, C("aka", 0))
        px(img, 14, ry + 1, C("aka", 6))
        px(img, 15, ry + 1, C("aka", 7))
        px(img, 16, ry + 1, C("aka", 5))
        px(img, 17, ry + 1, C("aka", 4))
        px(img, 18, ry + 1, C("aka", 0))

        px(img, 13, ry + 2, C("aka", 5))
        px(img, 14, ry + 2, C("aka", 3))
        px(img, 15, ry + 2, C("ink", 0))
        px(img, 16, ry + 2, C("ink", 0))
        px(img, 17, ry + 2, C("aka", 3))
        px(img, 18, ry + 2, C("aka", 0))

        px(img, 13, ry + 3, C("aka", 0))
        px(img, 18, ry + 3, C("aka", 0))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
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

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lectern-drawer-case", (32, 32), draw_lectern_drawer_case()),
        ("fa-hornbook-bin", (32, 32), draw_hornbook_bin()),
        ("fa-ring-bound-slate-book", (32, 16), draw_ring_bound_slate_book()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()