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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for ramp in PALETTE.values()
    for color in ramp
}


def px(img, x, y, color_hex):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex, 255))


def plot_row(img, x_start, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            px(img, x_start + i, y, c)


def hline(img, x1, x2, y, color_hex):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color_hex)


def vline(img, x, y1, y2, color_hex):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color_hex)


def draw_wizards_ink_cap_mushroom():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    a0, a1 = PALETTE["asphalt"][0], PALETTE["asphalt"][1]
    c0, c1, c2, c3, c4, c5, c6 = PALETTE["cream"]
    k0, k1, k2, k3, k4, k5, k6, k7 = PALETTE["kuro"]

    # 1. Opaque soft contact shadow at base
    draw.rectangle([3, 28, 12, 29], fill=hex_to_rgba(a0))
    px(img, 2, 28, a1)
    px(img, 13, 28, a1)
    px(img, 2, 29, a1)
    px(img, 13, 29, a1)
    hline(img, 5, 10, 30, a0)
    px(img, 4, 30, a1)
    px(img, 11, 30, a1)

    # 2. Stout ivory mushroom stem (3/4 cylindrical shading, bulbous lower base)
    plot_row(img, 4, 15, [c0, c1, c1, c1, c1, c1, c1, c0])
    plot_row(img, 4, 16, [c0, c1, c2, c1, c1, c1, c1, c0])
    plot_row(img, 4, 17, [c0, c3, c3, c2, c2, c1, c1, c0])
    plot_row(img, 4, 18, [c0, c5, c5, c4, c3, c2, c1, c0])
    plot_row(img, 4, 19, [c0, c5, c6, c5, c4, c3, c2, c0])
    plot_row(img, 3, 20, [c0, c4, c6, c6, c5, c4, c3, c2, c1, c0])
    plot_row(img, 3, 21, [c0, c5, c6, c5, c5, c4, c3, c2, c1, c0])
    plot_row(img, 3, 22, [c0, c5, c6, c5, c4, c4, c3, c2, c1, c0])
    plot_row(img, 3, 23, [c0, c5, c6, c5, c5, c4, c3, c2, c1, c0])
    plot_row(img, 3, 24, [c0, c4, c5, c6, c4, c4, c3, c2, c1, c0])
    plot_row(img, 3, 25, [c0, c4, c5, c5, c5, c4, c3, c2, c1, c0])
    plot_row(img, 3, 26, [c0, c3, c5, c5, c4, c4, c3, c2, c1, c0])
    plot_row(img, 3, 27, [c0, c2, c4, c4, c3, c3, c2, c2, c1, c0])
    plot_row(img, 4, 28, [c0, c1, c3, c3, c2, c2, c1, c0])
    hline(img, 5, 10, 29, c0)

    # 3. Glossy black bell-shaped cap (clear 3/4 top dome + ribbed flared bell skirt)
    hline(img, 6, 9, 1, k0)
    plot_row(img, 4, 2, [k0, k0, k3, k5, k4, k2, k0, k0])
    plot_row(img, 3, 3, [k0, k3, k6, k7, k6, k4, k3, k2, k1, k0])
    plot_row(img, 3, 4, [k0, k4, k7, k6, k5, k4, k3, k2, k1, k0])
    plot_row(img, 3, 5, [k0, k3, k5, k5, k4, k3, k3, k2, k1, k0])
    plot_row(img, 3, 6, [k0, k3, k4, k4, k3, k3, k2, k2, k1, k0])
    # Subtle dome-to-skirt transition and vertical ink-cap pleats
    plot_row(img, 3, 7, [k0, k2, k4, k3, k2, k2, k1, k2, k1, k0])
    plot_row(img, 2, 8, [k0, k2, k4, k5, k2, k3, k2, k1, k2, k1, k1, k0])
    plot_row(img, 2, 9, [k0, k3, k5, k4, k1, k3, k2, k1, k2, k1, k1, k0])
    plot_row(img, 2, 10, [k0, k3, k4, k3, k1, k3, k2, k1, k2, k1, k1, k0])
    plot_row(img, 1, 11, [k0, k2, k4, k3, k2, k1, k3, k2, k1, k2, k1, k1, k1, k0])
    plot_row(img, 1, 12, [k0, k3, k4, k2, k2, k1, k3, k2, k1, k2, k1, k1, k1, k0])
    plot_row(img, 1, 13, [k0, k3, k3, k2, k3, k2, k2, k3, k2, k1, k2, k1, k1, k0])
    # Elliptical 3/4 flared lower rim dipping lower in front
    plot_row(img, 1, 14, [k0, k2, k1, k0, k2, k3, k2, k2, k3, k1, k0, k1, k2, k0])
    plot_row(img, 4, 15, [k0, k0, k1, k2, k1, k0, k0])

    # 4. Three thick ink drops of different lengths hanging from the rim
    # Left drop: medium length (ends at y=22)
    plot_row(img, 1, 15, [k0, k3, k0])
    plot_row(img, 1, 16, [k0, k2, k0])
    plot_row(img, 1, 17, [k0, k3, k0])
    plot_row(img, 1, 18, [k0, k5, k2, k0])
    plot_row(img, 1, 19, [k0, k7, k3, k0])
    plot_row(img, 1, 20, [k0, k3, k1, k0])
    plot_row(img, 1, 21, [k0, k1, k1, k0])
    plot_row(img, 2, 22, [k0, k0])

    # Center drop: longest length (ends at y=25)
    plot_row(img, 6, 16, [k0, k3, k0])
    plot_row(img, 6, 17, [k0, k2, k0])
    plot_row(img, 6, 18, [k0, k2, k0])
    plot_row(img, 6, 19, [k0, k3, k0])
    plot_row(img, 6, 20, [k0, k5, k2, k0])
    plot_row(img, 6, 21, [k0, k7, k3, k0])
    plot_row(img, 6, 22, [k0, k4, k2, k0])
    plot_row(img, 6, 23, [k0, k2, k1, k0])
    plot_row(img, 6, 24, [k0, k1, k1, k0])
    plot_row(img, 7, 25, [k0, k0])

    # Right drop: shortest length (ends at y=19)
    plot_row(img, 12, 15, [k0, k2, k0])
    plot_row(img, 11, 16, [k0, k5, k2, k0])
    plot_row(img, 11, 17, [k0, k3, k1, k0])
    plot_row(img, 11, 18, [k0, k1, k1, k0])
    plot_row(img, 12, 19, [k0, k0])

    return img


def draw_crescent_runner(img, x_min, x_max, cx, y_lowest, curvature, max_thick, shades):
    k0, k1, k2, k3 = shades
    mask = set()
    for x in range(x_min, x_max + 1):
        dx = x - cx
        yb = y_lowest - curvature * (dx * dx)
        frac = abs(dx) / max(1.0, (x_max - x_min) / 2.0)
        thick = max(1.1, max_thick * (1.0 - 0.68 * (frac ** 1.3)))
        yt = yb - thick + 1.0
        y_start = int(math.floor(yt + 0.25))
        y_end = int(math.floor(yb + 0.5))
        if y_end < y_start:
            y_end = y_start
        for y in range(y_start, y_end + 1):
            mask.add((x, y))

    for (x, y) in sorted(mask):
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_edge:
            # Keep outer boundary strictly outlined in darkest shade of ramp
            px(img, x, y, k0)
        else:
            if (x, y - 1) in mask and (x, y - 2) not in mask:
                px(img, x, y, k3)
            elif (x, y + 1) in mask and (x, y + 2) not in mask:
                px(img, x, y, k1)
            else:
                px(img, x, y, k2)

    # Add crisp inner bevel highlight along upper interior curve where 2px thick
    for x in range(x_min + 2, x_max - 1):
        ys = sorted(y for (mx, y) in mask if mx == x)
        if len(ys) == 2:
            # Top pixel is outline k0, bottom pixel is k0; if 3px, middle gets k3
            pass
        elif len(ys) >= 3:
            px(img, x, ys[1], k3)


def draw_silver_slipper_rocker():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    a0, a1 = PALETTE["asphalt"][0], PALETTE["asphalt"][1]
    k0, k1, k2, k3, k4 = PALETTE["kuro"][:5]
    s0, s1, s2, s3, s4, s5, s6 = PALETTE["steel"]
    cw = PALETTE["coolwhite"][5]
    b0, b1, b2, b3, b4, b5 = PALETTE["blue"]

    # 1. Contact shadows on floor (under fore-sole, far crescent runner, near crescent runner)
    hline(img, 9, 17, 25, a0)
    px(img, 8, 25, a1)
    px(img, 18, 25, a1)

    hline(img, 31, 41, 25, a0)
    px(img, 30, 25, a1)
    px(img, 42, 25, a1)
    hline(img, 33, 40, 26, a0)

    draw.rectangle([23, 29, 38, 30], fill=hex_to_rgba(a0))
    px(img, 22, 29, a1)
    px(img, 39, 29, a1)
    px(img, 21, 30, a1)
    px(img, 22, 30, a0)
    px(img, 39, 30, a0)
    px(img, 40, 30, a1)

    # 2. Far dark crescent runner visible beneath & behind the heel (3/4 parallel offset)
    draw_crescent_runner(
        img, x_min=22, x_max=46, cx=34.0, y_lowest=25.0,
        curvature=0.046, max_thick=3.2, shades=(k0, k1, k2, k3)
    )
    # Far heel rocker mount strut
    draw.rectangle([36, 22, 39, 23], fill=hex_to_rgba(k1))
    vline(img, 36, 22, 23, k0)
    vline(img, 39, 22, 23, k0)

    # 3. Slipper far collar rim (3/4 wide opening)
    hline(img, 23, 33, 7, s0)
    hline(img, 19, 22, 8, s0)
    plot_row(img, 23, 8, [s6, cw, cw, s6, s6, s5, s5, s5, s4, s4, s3])
    hline(img, 34, 37, 8, s0)

    hline(img, 16, 18, 9, s0)
    plot_row(img, 19, 9, [s5, s6, cw, s6, s4])
    plot_row(img, 33, 9, [s4, s5, s5, s4, s3])
    hline(img, 38, 39, 9, s0)

    px(img, 15, 10, s0)
    plot_row(img, 16, 10, [s5, s6, s5, s3])
    plot_row(img, 36, 10, [s3, s5, s4, s3])
    hline(img, 40, 41, 10, s0)

    # 4. Folded blue blanket nestled inside the slipper opening (3 distinct folded layers)
    # Base interior fill so zero gaps exist
    draw.rectangle([18, 9, 37, 16], fill=hex_to_rgba(b3))

    # Top/back bolster fold (y=9..12)
    hline(img, 24, 32, 8, b0)
    plot_row(img, 20, 9, [b0, b4, b5, b5, b5, b5, b4, b4, b4, b3, b3, b2, b0])
    plot_row(img, 19, 10, [b0, b4, b5, b5, b4, b4, b4, b3, b3, b3, b2, b2, b2, b1, b0])
    plot_row(img, 18, 11, [b0, b3, b4, b4, b3, b3, b3, b2, b2, b2, b2, b1, b1, b2, b3, b2, b0])

    # Fold crease separating upper bolster & middle folded layer
    plot_row(img, 18, 12, [b0, b1, b1, b0, b0, b1, b1, b1, b0, b0, b1, b1, b2, b4, b4, b3, b2, b0])

    # Middle overlapping folded blanket layer with visible U-fold on right (y=13..15)
    plot_row(img, 18, 13, [b0, b4, b5, b5, b5, b4, b4, b4, b3, b3, b3, b2, b1, b0, b4, b3, b2, b1, b0])
    plot_row(img, 18, 14, [b0, b3, b4, b5, b4, b4, b3, b3, b3, b2, b2, b2, b1, b1, b3, b2, b1, b1, b0])
    plot_row(img, 19, 15, [b0, b1, b2, b2, b1, b1, b1, b0, b0, b1, b2, b2, b2, b1, b1, b1, b0])

    # 5. High curled silver toe & 3/4 top-plane vamp on the left (x=2..20, y=2..24)
    hline(img, 6, 11, 2, s0)
    plot_row(img, 4, 3, [s0, s0, s6, cw, cw, s6, s5, s4, s0, s0])
    plot_row(img, 3, 4, [s0, s6, cw, s6, s5, s4, s3, s4, s5, s4, s2, s0])
    plot_row(img, 3, 5, [s0, cw, s6, s5, s4, s0, s0, s0, s0, s5, s4, s2, s0])
    # Hollow spiral curl gap at x=8..10, y=6 and x=8..9, y=7
    plot_row(img, 2, 6, [s0, s6, cw, s5, s3, s0, None, None, None, s0, s6, s5, s3, s0])
    plot_row(img, 2, 7, [s0, cw, s6, s5, s3, s0, None, None, s0, s5, s6, s4, s2, s0])
    plot_row(img, 2, 8, [s0, cw, s6, s5, s4, s3, s0, s0, s4, s5, s3, s1, s0])
    plot_row(img, 2, 9, [s0, s6, cw, s6, s5, s4, s3, s0, s0, s0, s0, s0])
    plot_row(img, 2, 10, [s0, s6, cw, s6, s5, s5, s4, s4, s3, s0])
    plot_row(img, 2, 11, [s0, s6, cw, s6, s6, s5, s5, s5, s4, s4, s4, s3, s4, s5, s6, s5, s0])
    plot_row(img, 2, 12, [s0, s5, s6, cw, s6, s6, s5, s5, s5, s4, s4, s4, s3, s5, cw, s4, s0])
    plot_row(img, 2, 13, [s0, s5, s5, s6, cw, s6, s6, s5, s5, s5, s4, s4, s4, s3, s6, s5, s3, s0])
    plot_row(img, 2, 14, [s0, s4, s5, s5, s6, cw, s6, s6, s5, s5, s5, s4, s4, s3, s5, s6, s4, s0])
    plot_row(img, 2, 15, [s0, s3, s4, s5, s5, s6, s6, s5, s5, s5, s4, s4, s4, s3, s4, s5, s6, s3, s0])
    plot_row(img, 2, 16, [s0, s2, s3, s4, s5, s5, s5, s5, s4, s4, s4, s4, s3, s3, s4, s5, s6, s5, s4])
    plot_row(img, 3, 17, [s0, s2, s3, s4, s4, s5, s5, s4, s4, s4, s3, s3, s3, s4, s5, s5, s4, s4])
    plot_row(img, 3, 18, [s0, s1, s2, s3, s4, s4, s4, s4, s3, s3, s3, s3, s4, s4, s4, s4, s3, s3])
    plot_row(img, 4, 19, [s0, s1, s2, s3, s3, s4, s4, s3, s3, s3, s5, s3, s5, s3, s5, s3, s5])
    plot_row(img, 4, 20, [s0, s1, s2, s2, s3, s3, s3, s3, s2, s2, s2, s2, s2, s2, s2, s2, s1])
    plot_row(img, 5, 21, [s0, s0, s1, s2, s2, s2, s2, s2, s2, s2, s2, s2, s1, s1, s1, s0])
    plot_row(img, 7, 22, [s0, s0, s1, s1, s2, s2, s2, s2, s1, s1, s1, s0, s0])
    plot_row(img, 9, 23, [s0, s0, s1, s1, s1, s1, s1, s1, s0, s0])
    hline(img, 11, 17, 24, s0)

    # 6. Right silver heel counter, arch side wall, near collar & heel block (x=21..42)
    # Right rounded heel rim (y=11..15)
    plot_row(img, 37, 11, [s3, s5, s4, s3, s0])
    plot_row(img, 37, 12, [s2, s5, s4, s3, s2, s0])
    plot_row(img, 37, 13, [s2, s5, s4, s3, s2, s0])
    plot_row(img, 36, 14, [s3, s6, s5, s4, s3, s2, s0])
    plot_row(img, 35, 15, [s4, s6, s5, s4, s3, s2, s1, s0])

    # Near collar and continuous side wall from arch (x=21) to heel back (x=42)
    plot_row(img, 20, 15, [s0, s0, s0, s0, s0, s0, s0, s0, s0, s0, s0, s0, s0, s0, s0])
    plot_row(img, 21, 16, [s6, cw, s6, s6, s6, s6, s6, s6, s6, s6, s6, cw, s6, s5, s5, s4, s4, s3, s2, s1, s0])
    plot_row(img, 21, 17, [s5, s5, s5, s4, s4, s4, s4, s4, s4, s4, s5, s5, s5, s4, s4, s3, s3, s2, s2, s1, s0])
    plot_row(img, 21, 18, [s4, s4, s4, s4, s3, s3, s3, s3, s4, s4, s4, s4, s4, s4, s3, s3, s2, s2, s1, s1, s0])
    plot_row(img, 21, 19, [s3, s5, s3, s5, s3, s5, s3, s5, s3, s5, s3, s5, s3, s4, s3, s2, s2, s2, s1, s0])
    plot_row(img, 21, 20, [s2, s1, s1, s1, s1, s1, s1, s1, s1, s2, s3, s3, s3, s3, s2, s2, s1, s1, s1, s0])
    # Arch bottom outline at y=21 (x=21..29), stepping into sculpted silver heel block (x=30..41)
    hline(img, 21, 29, 21, s0)
    plot_row(img, 30, 21, [s0, s1, s1, s1, s1, s1, s1, s1, s1, s0, s0])
    plot_row(img, 30, 22, [s0, s4, s5, s4, s4, s3, s3, s2, s2, s1, s0])
    plot_row(img, 30, 23, [s0, s2, s3, s2, s2, s1, s1, s1, s1, s0])
    hline(img, 31, 39, 24, s0)

    # 7. Cozy folded blue blanket corner draping over the near silver collar (x=23..31, y=15..19)
    plot_row(img, 23, 15, [b0, b4, b5, b5, b4, b4, b3, b2, b0])
    plot_row(img, 23, 16, [b0, b5, b5, b4, b4, b3, b3, b2, b0])
    plot_row(img, 23, 17, [b0, b4, b4, b3, b3, b2, b1, b2, b0])
    plot_row(img, 24, 18, [b0, b2, b2, b2, b1, b1, b0])
    hline(img, 25, 29, 19, b0)
    # Cast shadow of blanket flap onto silver side wall
    hline(img, 25, 30, 20, s1)

    # 8. Near dark crescent runner & heel mount strut in foreground beneath heel
    draw.rectangle([33, 25, 36, 27], fill=hex_to_rgba(k1))
    vline(img, 33, 25, 26, k0)
    vline(img, 36, 25, 26, k0)
    px(img, 34, 25, k2)

    draw_crescent_runner(
        img, x_min=18, x_max=44, cx=31.0, y_lowest=29.0,
        curvature=0.045, max_thick=3.3, shades=(k0, k1, k2, k4)
    )

    return img


def draw_candlewick_cello():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    a0, a1, a2, a3, a4, a5 = PALETTE["asphalt"]
    c0, c1, c2, c3, c4, c5, c6 = PALETTE["cream"]
    k0, k1, k2, k3 = PALETTE["kuro"][:4]
    s2, s4, s5, s6 = PALETTE["steel"][2], PALETTE["steel"][4], PALETTE["steel"][5], PALETTE["steel"][6]
    ch1, ch3, ch5, ch6 = PALETTE["cha"][1], PALETTE["cha"][3], PALETTE["cha"][5], PALETTE["cha"][6]
    y0, y1, y3, y4, y5 = (
        PALETTE["yellow"][0],
        PALETTE["yellow"][1],
        PALETTE["yellow"][3],
        PALETTE["yellow"][4],
        PALETTE["yellow"][5],
    )
    o3, o4 = PALETTE["orange"][3], PALETTE["orange"][4]

    # 1. Opaque soft contact shadow on floor under charcoal cradle
    hline(img, 4, 27, 44, k0)
    hline(img, 4, 27, 45, k0)
    hline(img, 7, 24, 46, k0)

    # 2. Rear portion of charcoal floor cradle (3/4 top-down back bar & rear skids)
    # Back support arch behind cello lower bout
    hline(img, 6, 25, 33, a0)
    hline(img, 6, 25, 34, a4)
    hline(img, 6, 25, 35, a2)
    # Rear left & right floor skid top planes
    draw.rectangle([3, 36, 8, 43], fill=hex_to_rgba(a4))
    vline(img, 3, 36, 43, a0)
    hline(img, 4, 7, 36, a0)
    vline(img, 4, 37, 42, a5)

    draw.rectangle([23, 36, 28, 43], fill=hex_to_rgba(a3))
    vline(img, 28, 36, 43, a0)
    hline(img, 24, 27, 36, a0)
    vline(img, 27, 37, 42, a2)

    # 3. Ivory cello body in 3/4 top-down perspective (visible top shoulders, tilted soundboard, 3D right & bottom ribs)
    body_rows = [
        # (y, x_left, x_soundboard_right, rib_extra)
        (15, 10, 20, 0),
        (16, 8, 22, 1),
        (17, 7, 23, 1),
        (18, 7, 23, 2),
        (19, 7, 23, 2),
        (20, 7, 23, 2),
        (21, 7, 23, 2),
        (22, 8, 22, 2),
        # Pinched C-bout waist (y=23..27)
        (23, 9, 21, 2),
        (24, 10, 20, 2),
        (25, 10, 20, 2),
        (26, 10, 20, 2),
        (27, 9, 21, 2),
        # Wide lower bout (y=28..37)
        (28, 7, 23, 2),
        (29, 6, 24, 2),
        (30, 5, 24, 2),
        (31, 5, 24, 2),
        (32, 5, 24, 2),
        (33, 5, 24, 2),
        (34, 5, 24, 2),
        (35, 6, 24, 2),
        (36, 7, 23, 2),
        (37, 9, 21, 2),
    ]

    for (y, xl, xr, rib_w) in body_rows:
        # Top outline row
        if y == 15:
            hline(img, xl, xr, y, c0)
            continue
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, c0)
            elif y in (16, 17):
                # Clearly visible 3/4 top plane of upper bout shoulders
                px(img, x, y, c6 if x < 16 else c5)
            elif y == 18:
                # Shoulder bevel edge transitioning to soundboard
                px(img, x, y, c6 if x < 14 else (c5 if x < 19 else c4))
            elif y in (28, 29) and (x <= xl + 3 or x >= xr - 3):
                # Top-facing flare of lower bout hips below pinched waist
                px(img, x, y, c6 if x < 15 else c5)
            elif y == 37:
                # Bottom soundboard rim edge above 3D bottom rib
                px(img, x, y, c2 if x < 16 else c1)
            else:
                # Tilted ivory soundboard lit from top-left
                if x == xl + 1:
                    px(img, x, y, c5)
                elif x < 14 and y < 33:
                    px(img, x, y, c5 if (x + y) % 5 != 0 else c4)
                elif x < 18:
                    px(img, x, y, c4)
                elif x == xr - 1:
                    px(img, x, y, c2)
                else:
                    px(img, x, y, c3)

        # 3D right side rib showing hollow cello body depth
        if rib_w == 1:
            px(img, xr, y, c2)
            px(img, xr + 1, y, c0)
        elif rib_w == 2:
            px(img, xr, y, c2)
            px(img, xr + 1, y, c2 if y < 28 else c1)
            px(img, xr + 2, y, c0)

    # 3D bottom rib under lower bout (y=38..40)
    plot_row(img, 8, 38, [c0, c2, c3, c2, c2, c2, c2, c2, c1, c1, c1, c1, c1, c1, c0])
    plot_row(img, 9, 39, [c0, c2, c2, c2, c2, c1, c1, c1, c1, c1, c1, c1, c0])
    hline(img, 11, 19, 40, c0)

    # 4. Cello neck, dark fingerboard, f-holes, carved bridge, tailpiece, strings & endpin
    # Neck & fingerboard (x=13..17, y=13..22)
    for y in range(13, 23):
        px(img, 13, y, c0 if y < 16 else c3)
        px(img, 14, y, k0)
        px(img, 15, y, k3 if y % 2 == 0 else s5)
        px(img, 16, y, k2 if y % 2 == 1 else s4)
        px(img, 17, y, k0)

    # Classic dark f-holes flanking waist/upper-lower bout (partially crossed by wax drips)
    for fy in range(25, 32):
        px(img, 10 if fy >= 29 else 11, fy, k0)
        px(img, 20 if fy >= 29 else 19, fy, k0)
    px(img, 9, 31, k0)
    px(img, 12, 26, k0)
    px(img, 18, 26, k0)
    px(img, 21, 31, k0)

    # Strings below waist down to bridge
    vline(img, 15, 28, 31, s5)
    vline(img, 16, 28, 31, s4)

    # Carved wooden bridge at y=31..32
    plot_row(img, 12, 31, [ch1, ch6, ch6, ch5, ch5, ch3, ch1])
    plot_row(img, 12, 32, [ch1, ch5, ch1, ch1, ch1, ch3, ch1])

    # Dark charcoal/ebony tailpiece (y=33..38) & steel endpin (y=39..41)
    for ty in range(33, 37):
        plot_row(img, 14, ty, [k0, k3, k1, k0])
    plot_row(img, 14, 37, [k0, k2, k1, k0])
    plot_row(img, 15, 38, [k0, k0])
    plot_row(img, 15, 39, [s6, s2])
    plot_row(img, 15, 40, [s5, s2])
    plot_row(img, 15, 41, [s4, k0])

    # 5. Thick wax drips crossing the cello's pinched waist (x=9..22, y=22..31)
    # Horizontal/diagonal thick pooled wax ridge spanning all the way across the pinched waist
    plot_row(img, 10, 22, [c0, c6, c6, c0, c6, c6, c5, c0, c5, c5, c0])
    plot_row(img, 9, 23, [c0, c6, c6, c6, c6, c6, c6, c5, c6, c5, c5, c5, c0])
    plot_row(img, 9, 24, [c0, c5, c6, c5, c6, c5, c5, c5, c5, c5, c4, c5, c4, c0])
    plot_row(img, 9, 25, [c0, c5, c4, c1, c6, c5, c4, c1, c6, c5, c1, c5, c4, c0])

    # Four thick hanging wax drips of varied lengths + crisp 3D under-drip cast shadows (c0/c1)
    # Drip A (left C-bout edge, x=9..10, down to y=28)
    plot_row(img, 9, 26, [c0, c6, c4, c1])
    plot_row(img, 9, 27, [c0, c5, c4, c1])
    plot_row(img, 9, 28, [c0, c0, c1])

    # Drip B (thick center-left drip, x=12..14, down to y=30)
    plot_row(img, 12, 26, [c1, c6, c5, c1])
    plot_row(img, 12, 27, [c0, c6, c5, c1])
    plot_row(img, 12, 28, [c0, c6, c4, c0])
    plot_row(img, 12, 29, [c0, c5, c4, c0])
    plot_row(img, 13, 30, [c0, c0])

    # Drip C (thick center-right drip crossing strings, x=16..18, down to y=29)
    plot_row(img, 16, 26, [c1, c6, c5, c1])
    plot_row(img, 16, 27, [c0, c6, c4, c0])
    plot_row(img, 16, 28, [c0, c5, c3, c0])
    plot_row(img, 17, 29, [c0, c0])

    # Drip D (right waist C-bout edge drip, x=20..22, down to y=29)
    plot_row(img, 20, 26, [c1, c5, c4, c0])
    plot_row(img, 20, 27, [c0, c5, c3, c0])
    plot_row(img, 20, 28, [c0, c4, c2, c0])
    plot_row(img, 21, 29, [c0, c0])

    # 6. Ivory scroll with tuning pegs, dark candlewick & single golden flame at top
    # Tuning pegs (left x=11..12, right x=18..19 at y=10 and y=12)
    plot_row(img, 11, 10, [k0, k3])
    plot_row(img, 11, 12, [k0, k2])
    plot_row(img, 18, 10, [k2, k0])
    plot_row(img, 18, 12, [k1, k0])

    # Carved ivory scroll with 3/4 top wax candle-cup (x=13..17, y=8..13)
    plot_row(img, 13, 8, [c0, c6, c5, c6, c0])
    plot_row(img, 13, 9, [c0, c6, c6, c5, c0])
    plot_row(img, 12, 10, [c0, c6, c5, c3, c4, c2, c0])  # tiny scroll wax bead at x=13
    plot_row(img, 13, 11, [c5, c4, c2, c3, c1])
    plot_row(img, 13, 12, [c0, c4, c5, c3, c0])

    # Dark candlewick emerging from scroll top plane (x=15, y=6..8)
    px(img, 15, 8, k0)
    px(img, 15, 7, k1)
    px(img, 15, 6, o3)

    # Single golden flame touching the wick at its scroll (x=13..17, y=1..7)
    px(img, 15, 1, y0)
    plot_row(img, 14, 2, [y0, o3, y0])
    plot_row(img, 13, 3, [y0, o4, y4, o3, y0])
    plot_row(img, 13, 4, [y0, y3, y5, y4, y0])
    plot_row(img, 13, 5, [y0, y4, y5, y4, y0])
    plot_row(img, 13, 6, [y0, o4, y5, o4, y0])  # golden core touches wick at (15, 7)
    px(img, 14, 7, y1)
    px(img, 16, 7, y1)

    # 7. Foreground charcoal floor cradle arms & front base rail hugging the lower bout
    # Left cradle arm (x=3..7, y=31..41) with visible 3/4 top cap
    hline(img, 4, 6, 31, a0)
    plot_row(img, 3, 32, [a0, a5, a5, a4, a0])
    plot_row(img, 3, 33, [a0, a5, a4, a3, a0])
    for cy in range(34, 41):
        plot_row(img, 3, cy, [a0, a4, a3, a2, a0])

    # Right cradle arm (x=24..28, y=31..41) with visible 3/4 top cap
    hline(img, 25, 27, 31, a0)
    plot_row(img, 24, 32, [a0, a5, a4, a3, a0])
    plot_row(img, 24, 33, [a0, a4, a3, a2, a0])
    for cy in range(34, 41):
        plot_row(img, 24, cy, [a0, a3, a2, a1, a0])

    # Front horizontal 3/4 floor base rail & recessed endpin cradle cup (y=40..44)
    plot_row(img, 4, 40, [a5, a5, a4, a4, a0, None, None, None, None, a0, a1, None, None, a1, a0, None, None, None, None, a0, a4, a3, a3, a2])
    hline(img, 7, 13, 41, a0)
    hline(img, 18, 24, 41, a0)
    plot_row(img, 4, 41, [a5, a5, a4, a4, a5, a5, a4, a4, a3, a0, a1, s4, k0, a1, a0, a3, a4, a4, a3, a3, a3, a3, a2, a2])
    plot_row(img, 4, 42, [a4, a4, a5, a5, a5, a4, a4, a4, a4, a3, a2, a2, a2, a2, a3, a4, a4, a3, a3, a3, a3, a2, a2, a1])
    vline(img, 3, 40, 43, a0)
    vline(img, 28, 40, 43, a0)

    # Vertical front face of charcoal floor base (y=43..44)
    plot_row(img, 4, 43, [a0, a2, a2, a2, a2, a2, a2, a2, a2, a2, a1, a1, a1, a1, a2, a2, a2, a1, a1, a1, a1, a1, a1, a0])
    hline(img, 5, 26, 44, a0)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wizards-ink-cap-mushroom", (16, 32), draw_wizards_ink_cap_mushroom()),
        ("fa-silver-slipper-rocker", (48, 32), draw_silver_slipper_rocker()),
        ("fa-candlewick-cello", (32, 48), draw_candlewick_cello()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()