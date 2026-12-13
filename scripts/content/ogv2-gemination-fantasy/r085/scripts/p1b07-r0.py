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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for size {img.size}")
    img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x1 < x0:
        return
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y1 < y0:
        return
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_giants_chalk_slate():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Soft opaque contact shadow under the felt-side-down eraser pad
    hline(img, 3, 28, 14, P["ink"][0])
    px(img, 2, 14, P["asphalt"][1])
    px(img, 29, 14, P["asphalt"][1])
    hline(img, 5, 26, 15, P["asphalt"][0])
    hline(img, 3, 4, 15, P["asphalt"][1])
    hline(img, 27, 28, 15, P["asphalt"][1])

    # Black felt pad: 3/4 top plane (y=5..8)
    hline(img, 3, 28, 5, P["kuro"][0])

    px(img, 2, 6, P["kuro"][0])
    hline(img, 3, 15, 6, P["kuro"][4])
    hline(img, 16, 26, 6, P["kuro"][3])
    hline(img, 27, 28, 6, P["kuro"][2])
    px(img, 29, 6, P["kuro"][0])
    # Shadow under the oak loop arch on the pad's top surface
    hline(img, 12, 19, 6, P["kuro"][2])

    px(img, 1, 7, P["kuro"][0])
    hline(img, 2, 6, 7, P["kuro"][5])
    hline(img, 7, 15, 7, P["kuro"][4])
    hline(img, 16, 26, 7, P["kuro"][3])
    hline(img, 27, 29, 7, P["kuro"][2])
    px(img, 30, 7, P["kuro"][0])
    px(img, 14, 7, P["kuro"][2])
    px(img, 18, 7, P["kuro"][2])

    # Top-front bevel edge of the black pad (y=8)
    px(img, 1, 8, P["kuro"][0])
    hline(img, 2, 17, 8, P["kuro"][5])
    hline(img, 18, 25, 8, P["kuro"][4])
    hline(img, 26, 29, 8, P["kuro"][3])
    px(img, 30, 8, P["kuro"][0])
    px(img, 9, 8, P["kuro"][4])
    px(img, 15, 8, P["kuro"][4])
    px(img, 23, 8, P["kuro"][3])
    px(img, 5, 8, P["white"][1])

    # Black felt pad: front face above chalk band (y=9..10)
    px(img, 1, 9, P["kuro"][0])
    hline(img, 2, 8, 9, P["kuro"][3])
    hline(img, 9, 22, 9, P["kuro"][2])
    hline(img, 23, 29, 9, P["kuro"][1])
    px(img, 30, 9, P["kuro"][0])
    px(img, 6, 9, P["kuro"][2])
    px(img, 14, 9, P["kuro"][1])
    px(img, 20, 9, P["kuro"][1])

    px(img, 1, 10, P["kuro"][0])
    hline(img, 2, 7, 10, P["kuro"][2])
    hline(img, 8, 24, 10, P["kuro"][1])
    hline(img, 25, 29, 10, P["kuro"][0])
    px(img, 30, 10, P["kuro"][0])
    # Fine chalk dust specks feathering onto black felt above the white band
    px(img, 5, 10, P["white"][2])
    px(img, 11, 10, P["white"][1])
    px(img, 17, 10, P["white"][2])
    px(img, 23, 10, P["white"][0])

    # Chalk-white band along the front edge of the black pad (y=11..12)
    px(img, 1, 11, P["white"][0])
    hline(img, 2, 11, 11, P["white"][6])
    hline(img, 12, 21, 11, P["white"][5])
    hline(img, 22, 26, 11, P["white"][4])
    hline(img, 27, 29, 11, P["white"][2])
    px(img, 30, 11, P["white"][0])
    px(img, 8, 11, P["white"][5])
    px(img, 16, 11, P["white"][4])
    px(img, 24, 11, P["white"][3])

    px(img, 1, 12, P["white"][0])
    hline(img, 2, 10, 12, P["white"][5])
    hline(img, 11, 20, 12, P["white"][4])
    hline(img, 21, 25, 12, P["white"][3])
    hline(img, 26, 29, 12, P["white"][1])
    px(img, 30, 12, P["white"][0])
    px(img, 6, 12, P["white"][6])
    px(img, 14, 12, P["white"][3])
    px(img, 22, 12, P["white"][2])

    # Compressed felt-side-down bottom rim with chalk residue (y=13)
    hline(img, 2, 29, 13, P["kuro"][0])
    px(img, 4, 13, P["kuro"][1])
    px(img, 7, 13, P["white"][2])
    px(img, 8, 13, P["kuro"][1])
    px(img, 13, 13, P["white"][1])
    px(img, 18, 13, P["kuro"][1])
    px(img, 19, 13, P["white"][1])

    # Thick oak loop on top (y=0..7, x=7..24), leaving open arch gap at x=12..19, y=4
    hline(img, 9, 22, 0, P["wood"][0])

    px(img, 8, 1, P["wood"][0])
    hline(img, 9, 13, 1, P["cedar"][6])
    hline(img, 14, 18, 1, P["cedar"][5])
    hline(img, 19, 22, 1, P["wood"][6])
    px(img, 23, 1, P["wood"][0])
    px(img, 12, 1, P["cedar"][5])
    px(img, 17, 1, P["wood"][5])

    px(img, 7, 2, P["wood"][0])
    hline(img, 8, 11, 2, P["cedar"][5])
    hline(img, 12, 18, 2, P["wood"][6])
    hline(img, 19, 21, 2, P["wood"][5])
    hline(img, 22, 23, 2, P["wood"][4])
    px(img, 24, 2, P["wood"][0])
    hline(img, 13, 14, 2, P["wood"][5])
    px(img, 18, 2, P["wood"][4])

    px(img, 7, 3, P["wood"][0])
    px(img, 8, 3, P["cedar"][5])
    px(img, 9, 3, P["wood"][5])
    px(img, 10, 3, P["wood"][4])
    px(img, 11, 3, P["wood"][3])
    hline(img, 12, 19, 3, P["wood"][0])
    px(img, 20, 3, P["wood"][3])
    px(img, 21, 3, P["wood"][4])
    px(img, 22, 3, P["wood"][3])
    px(img, 23, 3, P["wood"][2])
    px(img, 24, 3, P["wood"][0])

    # Left & right thick oak loop posts (y=4..7)
    for y, lcols, rcols in [
        (4, (P["wood"][6], P["wood"][5], P["wood"][3]), (P["wood"][4], P["wood"][3], P["wood"][2])),
        (5, (P["wood"][5], P["wood"][4], P["wood"][3]), (P["wood"][4], P["wood"][3], P["wood"][1])),
        (6, (P["wood"][5], P["wood"][4], P["wood"][2]), (P["wood"][3], P["wood"][2], P["wood"][1])),
    ]:
        px(img, 7, y, P["wood"][0])
        px(img, 8, y, lcols[0])
        px(img, 9, y, lcols[1])
        px(img, 10, y, lcols[2])
        px(img, 11, y, P["wood"][0])

        px(img, 20, y, P["wood"][0])
        px(img, 21, y, rcols[0])
        px(img, 22, y, rcols[1])
        px(img, 23, y, rcols[2])
        px(img, 24, y, P["wood"][0])

    px(img, 12, 6, P["kuro"][1])
    px(img, 25, 6, P["kuro"][1])
    hline(img, 8, 10, 7, P["wood"][0])
    hline(img, 11, 12, 7, P["kuro"][1])
    hline(img, 21, 23, 7, P["wood"][0])
    hline(img, 24, 25, 7, P["kuro"][1])

    return img


def draw_stone_accordion_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow (leaving y=26..27, x=13..18 transparent under center arch)
    hline(img, 4, 12, 28, P["pavement"][0])
    hline(img, 13, 18, 28, P["asphalt"][1])
    hline(img, 19, 27, 28, P["pavement"][0])

    px(img, 3, 29, P["pavement"][0])
    hline(img, 10, 21, 29, P["asphalt"][0])
    px(img, 28, 29, P["pavement"][0])

    px(img, 3, 30, P["pavement"][0])
    hline(img, 4, 9, 30, P["ink"][0])
    hline(img, 10, 21, 30, P["pavement"][0])
    hline(img, 22, 27, 30, P["ink"][0])
    px(img, 28, 30, P["pavement"][0])

    # Pale flat seat: 3/4 top plane (y=2..9, ~29% of stool height)
    hline(img, 5, 26, 2, P["concrete"][0])

    px(img, 4, 3, P["concrete"][0])
    hline(img, 5, 21, 3, P["concrete"][6])
    hline(img, 22, 26, 3, P["concrete"][5])
    px(img, 27, 3, P["concrete"][0])

    for y in range(4, 9):
        px(img, 3, y, P["concrete"][0])
        px(img, 4, y, P["concrete"][6])
        for x in range(5, 27):
            if x + y < 22:
                col = P["concrete"][6]
            elif x < 21 and y < 8:
                col = P["stone"][6]
            else:
                col = P["concrete"][5]
            px(img, x, y, col)
        px(img, 27, y, P["concrete"][4])
        px(img, 28, y, P["concrete"][0])

    # Subtle weathered stone flecks on pale flat seat
    px(img, 9, 5, P["concrete"][5])
    px(img, 10, 5, P["concrete"][4])
    px(img, 21, 4, P["concrete"][4])
    px(img, 15, 7, P["concrete"][5])
    px(img, 25, 6, P["concrete"][4])
    px(img, 26, 6, P["concrete"][3])

    # Front-top crisp bevel of pale flat seat (y=9)
    px(img, 3, 9, P["concrete"][0])
    hline(img, 4, 18, 9, P["concrete"][6])
    hline(img, 19, 25, 9, P["stone"][6])
    hline(img, 26, 27, 9, P["concrete"][4])
    px(img, 28, 9, P["concrete"][0])
    px(img, 13, 9, P["concrete"][5])

    # Pale flat seat front slab thickness (y=10..12)
    px(img, 3, 10, P["concrete"][0])
    hline(img, 4, 10, 10, P["stone"][5])
    hline(img, 11, 22, 10, P["concrete"][4])
    hline(img, 23, 27, 10, P["concrete"][3])
    px(img, 28, 10, P["concrete"][0])
    px(img, 14, 10, P["concrete"][3])

    px(img, 3, 11, P["concrete"][0])
    hline(img, 4, 9, 11, P["concrete"][4])
    hline(img, 10, 21, 11, P["concrete"][3])
    hline(img, 22, 27, 11, P["concrete"][2])
    px(img, 28, 11, P["concrete"][0])
    px(img, 8, 11, P["concrete"][3])
    px(img, 20, 11, P["concrete"][2])

    px(img, 3, 12, P["stone"][0])
    hline(img, 4, 10, 12, P["stone"][2])
    hline(img, 11, 23, 12, P["stone"][1])
    hline(img, 24, 27, 12, P["concrete"][0])
    px(img, 28, 12, P["stone"][0])

    # Three deep accordion folds (y=13..24), creating pronounced 4px zigzag on both sides
    fold_bases = [13, 17, 21]
    for idx, y0 in enumerate(fold_bases):
        # Row y0: downward-sloping recessed facet (x=5..26)
        y_down = y0
        px(img, 5, y_down, P["stone"][0])
        hline(img, 6, 10, y_down, P["stone"][2])
        hline(img, 11, 21, y_down, P["stone"][1])
        hline(img, 22, 25, y_down, P["concrete"][0])
        px(img, 26, y_down, P["stone"][0])

        # Row y0+1: deepest accordion crease (x=7..24, indented 4px on each side)
        y_in = y0 + 1
        px(img, 7, y_in, P["stone"][0])
        hline(img, 8, 10, y_in, P["stone"][1])
        hline(img, 11, 18, y_in, P["concrete"][0])
        hline(img, 19, 23, y_in, P["stone"][0])
        px(img, 24, y_in, P["stone"][0])

        # Row y0+2: upward-facing stone facet catching top-left light (x=5..26)
        y_up = y0 + 2
        px(img, 5, y_up, P["stone"][0])
        hline(img, 6, 11, y_up, P["stone"][5])
        hline(img, 12, 20, y_up, P["stone"][4])
        hline(img, 21, 23, y_up, P["stone"][3])
        hline(img, 24, 25, y_up, P["stone"][2])
        px(img, 26, y_up, P["stone"][0])
        px(img, 9 + idx * 4, y_up, P["stone"][3])

        # Row y0+3: outer zigzag ridge crest / base collar (x=3..28)
        y_out = y0 + 3
        px(img, 3, y_out, P["stone"][0])
        if idx < 2:
            hline(img, 4, 10, y_out, P["stone"][6])
            hline(img, 11, 19, y_out, P["stone"][5])
            hline(img, 20, 24, y_out, P["stone"][4])
            hline(img, 25, 27, y_out, P["stone"][2])
        else:
            hline(img, 4, 9, y_out, P["stone"][5])
            hline(img, 10, 19, y_out, P["stone"][4])
            hline(img, 20, 24, y_out, P["stone"][3])
            hline(img, 25, 27, y_out, P["stone"][2])
        px(img, 28, y_out, P["stone"][0])
        px(img, 16 - idx * 2, y_out, P["stone"][3])

    # Underside center span between feet (y=25)
    hline(img, 10, 21, 25, P["stone"][0])

    # Glimpsed back square feet in 3/4 depth (y=25..27)
    for y in (25, 26):
        px(img, 10, y, P["stone"][2])
        px(img, 11, y, P["stone"][1])
        px(img, 12, y, P["stone"][0])

        px(img, 19, y, P["stone"][0])
        px(img, 20, y, P["stone"][1])
        px(img, 21, y, P["stone"][1])
    hline(img, 10, 12, 27, P["stone"][0])
    hline(img, 19, 21, 27, P["stone"][0])

    # Front-left square foot (x=4..9, y=25..29)
    for y in range(25, 29):
        px(img, 4, y, P["stone"][0])
        px(img, 5, y, P["stone"][5] if y < 28 else P["stone"][4])
        px(img, 6, y, P["stone"][4] if y < 28 else P["stone"][3])
        px(img, 7, y, P["stone"][3])
        px(img, 8, y, P["stone"][2])
        px(img, 9, y, P["stone"][0])
    hline(img, 4, 9, 29, P["stone"][0])

    # Front-right square foot (x=22..27, y=25..29)
    for y in range(25, 29):
        px(img, 22, y, P["stone"][0])
        px(img, 23, y, P["stone"][4] if y < 27 else P["stone"][3])
        px(img, 24, y, P["stone"][3] if y < 28 else P["stone"][2])
        px(img, 25, y, P["stone"][2])
        px(img, 26, y, P["stone"][1])
        px(img, 27, y, P["stone"][0])
    hline(img, 22, 27, 29, P["stone"][0])

    return img


def draw_gear_rimmed_water_scoop():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contact shadow beneath the flat heel
    px(img, 6, 30, P["asphalt"][1])
    px(img, 7, 30, P["asphalt"][0])
    hline(img, 8, 23, 30, P["ink"][0])
    px(img, 24, 30, P["asphalt"][0])
    px(img, 25, 30, P["asphalt"][1])

    # Broken iron handle at the back (y=1..7, jagged forked fracture at top)
    px(img, 15, 1, P["steel"][0])
    hline(img, 18, 19, 1, P["steel"][0])

    px(img, 14, 2, P["steel"][0])
    px(img, 15, 2, P["steel"][6])
    px(img, 16, 2, P["steel"][0])
    px(img, 17, 2, P["steel"][0])
    px(img, 18, 2, P["steel"][6])
    px(img, 19, 2, P["steel"][4])
    px(img, 20, 2, P["steel"][0])

    px(img, 14, 3, P["steel"][0])
    px(img, 15, 3, P["steel"][6])
    px(img, 16, 3, P["steel"][2])
    px(img, 17, 3, P["steel"][5])
    px(img, 18, 3, P["steel"][4])
    px(img, 19, 3, P["steel"][1])
    px(img, 20, 3, P["steel"][0])

    px(img, 13, 4, P["steel"][0])
    px(img, 14, 4, P["steel"][5])
    px(img, 15, 4, P["steel"][4])
    px(img, 16, 4, P["steel"][3])
    px(img, 17, 4, P["steel"][2])
    px(img, 18, 4, P["steel"][1])
    px(img, 19, 4, P["steel"][0])

    px(img, 13, 5, P["steel"][0])
    px(img, 14, 5, P["steel"][5])
    px(img, 15, 5, P["steel"][3])
    px(img, 16, 5, P["steel"][3])
    px(img, 17, 5, P["steel"][2])
    px(img, 18, 5, P["steel"][0])

    # Riveted rear handle boss/collar attached to back of scoop (y=6..7)
    px(img, 12, 6, P["steel"][0])
    px(img, 13, 6, P["steel"][4])
    hline(img, 14, 16, 6, P["steel"][3])
    hline(img, 17, 18, 6, P["steel"][2])
    px(img, 19, 6, P["steel"][0])

    # Lower exterior iron bowl belly (y=18..26), tapering down toward the flat heel
    belly_spans = {
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (5, 26),
        24: (6, 25),
        25: (7, 24),
        26: (9, 22),
    }
    for y, (x0, x1) in belly_spans.items():
        px(img, x0, y, P["steel"][0])
        px(img, x1, y, P["steel"][0])
        for x in range(x0 + 1, x1):
            if y == 26:
                col = P["steel"][1] if x < 18 else P["steel"][0]
            elif y <= 21:
                col = P["steel"][1]
            else:
                if x < x0 + 4:
                    col = P["steel"][4] if y >= 24 else P["steel"][3]
                elif x < 17:
                    col = P["steel"][3] if y >= 24 else P["steel"][2]
                elif x < x1 - 3:
                    col = P["steel"][2]
                else:
                    col = P["steel"][1]
            px(img, x, y, col)

    # Flat heel base on which the broad scoop rests (y=27..29, x=8..23)
    px(img, 8, 27, P["steel"][0])
    hline(img, 9, 13, 27, P["steel"][5])
    hline(img, 14, 18, 27, P["steel"][4])
    hline(img, 19, 22, 27, P["steel"][2])
    px(img, 23, 27, P["steel"][0])

    px(img, 8, 28, P["steel"][0])
    hline(img, 9, 12, 28, P["steel"][3])
    hline(img, 13, 18, 28, P["steel"][2])
    hline(img, 19, 22, 28, P["steel"][1])
    px(img, 23, 28, P["steel"][0])

    hline(img, 8, 23, 29, P["steel"][0])

    # Broad upward-facing iron bowl rim & interior (y=7..19)
    bowl_outer = {
        7: (8, 23),
        8: (5, 26),
        9: (4, 27),
        10: (3, 28),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (3, 28),
        17: (4, 27),
        18: (6, 25),
        19: (9, 22),
    }
    for y, (x0, x1) in bowl_outer.items():
        px(img, x0, y, P["steel"][0])
        px(img, x1, y, P["steel"][0])
        for x in range(x0 + 1, x1):
            if y == 7:
                col = P["steel"][0]
            elif x + y < 22:
                col = P["steel"][5]
            elif x < 22:
                col = P["steel"][4]
            else:
                col = P["steel"][3]
            px(img, x, y, col)

    # Rear boss rivets blending handle collar onto back rim
    px(img, 13, 7, P["steel"][5])
    hline(img, 14, 17, 7, P["steel"][3])
    px(img, 18, 7, P["steel"][5])
    px(img, 12, 7, P["steel"][0])
    px(img, 19, 7, P["steel"][0])

    # Rim highlight along top-left arc
    hline(img, 7, 12, 8, P["steel"][6])
    px(img, 5, 9, P["steel"][6])
    px(img, 6, 9, P["steel"][6])
    px(img, 4, 10, P["steel"][6])
    px(img, 3, 11, P["steel"][6])
    px(img, 3, 12, P["steel"][6])

    # Concave inner bowl depression: dark back wall (y=9..10) + water pool (y=11..17)
    bowl_inner = {
        9: (7, 24),
        10: (5, 26),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (5, 26),
        16: (6, 25),
        17: (8, 23),
    }
    for y, (ix0, ix1) in bowl_inner.items():
        px(img, ix0, y, P["steel"][0])
        px(img, ix1, y, P["steel"][1])
        for x in range(ix0 + 1, ix1):
            if y == 9:
                col = P["steel"][1] if x < 17 else P["steel"][2]
            elif y == 10:
                col = P["steel"][1] if x < 15 else (P["steel"][2] if x < 22 else P["steel"][3])
            else:
                # Water visible inside the upward-facing bowl
                if y == 11:
                    col = P["glass"][2] if x < 18 else P["glass"][3]
                elif x < ix0 + 3 and y < 15:
                    col = P["glass"][2]
                elif x + y < 27:
                    col = P["glass"][3]
                elif y >= 16 or x > ix1 - 3:
                    col = P["glass"][5]
                else:
                    col = P["glass"][4]
            px(img, x, y, col)

    # Crisp water surface ripples, meniscus & bright specular highlights
    hline(img, 9, 22, 17, P["glass"][5])
    px(img, 10, 12, P["coolwhite"][5])
    px(img, 11, 12, P["coolwhite"][5])
    px(img, 12, 12, P["glass"][6])
    px(img, 9, 13, P["glass"][6])
    px(img, 10, 13, P["glass"][5])
    hline(img, 17, 20, 14, P["glass"][5])
    px(img, 18, 14, P["glass"][6])
    px(img, 19, 14, P["glass"][6])
    hline(img, 12, 15, 15, P["glass"][5])
    px(img, 14, 15, P["glass"][6])

    # Recessed front lip edges inside the 3 notches between the 4 gear teeth
    hline(img, 7, 9, 18, P["steel"][4])
    hline(img, 7, 9, 19, P["steel"][0])

    hline(img, 15, 16, 19, P["steel"][4])
    hline(img, 15, 16, 20, P["steel"][0])

    hline(img, 22, 24, 18, P["steel"][3])
    hline(img, 22, 24, 19, P["steel"][0])

    # Four blunt gear teeth projecting along the front lip
    # Tooth 1 (far-left: x=3..6, y=17..22)
    for y in (17, 18):
        px(img, 3, y, P["steel"][0])
        px(img, 4, y, P["steel"][6])
        px(img, 5, y, P["steel"][5])
        px(img, 6, y, P["steel"][0])
    for y in range(19, 22):
        px(img, 3, y, P["steel"][0])
        px(img, 4, y, P["steel"][4] if y < 21 else P["steel"][3])
        px(img, 5, y, P["steel"][3] if y < 21 else P["steel"][2])
        px(img, 6, y, P["steel"][0])
    hline(img, 3, 6, 22, P["steel"][0])
    hline(img, 5, 6, 23, P["steel"][1])

    # Tooth 2 (center-left: x=10..14, y=19..24)
    for y in (19, 20):
        px(img, 10, y, P["steel"][0])
        px(img, 11, y, P["steel"][6] if y == 19 else P["steel"][5])
        px(img, 12, y, P["steel"][5])
        px(img, 13, y, P["steel"][4])
        px(img, 14, y, P["steel"][0])
    for y in range(21, 24):
        px(img, 10, y, P["steel"][0])
        px(img, 11, y, P["steel"][4] if y < 23 else P["steel"][3])
        px(img, 12, y, P["steel"][3])
        px(img, 13, y, P["steel"][2])
        px(img, 14, y, P["steel"][0])
    hline(img, 10, 14, 24, P["steel"][0])
    hline(img, 11, 14, 25, P["steel"][1])

    # Tooth 3 (center-right: x=17..21, y=19..24)
    for y in (19, 20):
        px(img, 17, y, P["steel"][0])
        px(img, 18, y, P["steel"][5])
        px(img, 19, y, P["steel"][4])
        px(img, 20, y, P["steel"][3])
        px(img, 21, y, P["steel"][0])
    for y in range(21, 24):
        px(img, 17, y, P["steel"][0])
        px(img, 18, y, P["steel"][3])
        px(img, 19, y, P["steel"][2])
        px(img, 20, y, P["steel"][1])
        px(img, 21, y, P["steel"][0])
    hline(img, 17, 21, 24, P["steel"][0])
    hline(img, 17, 21, 25, P["steel"][1])

    # Tooth 4 (far-right: x=25..28, y=17..22)
    for y in (17, 18):
        px(img, 25, y, P["steel"][0])
        px(img, 26, y, P["steel"][4])
        px(img, 27, y, P["steel"][3])
        px(img, 28, y, P["steel"][0])
    for y in range(19, 22):
        px(img, 25, y, P["steel"][0])
        px(img, 26, y, P["steel"][2])
        px(img, 27, y, P["steel"][1])
        px(img, 28, y, P["steel"][0])
    hline(img, 25, 28, 22, P["steel"][0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-chalk-slate", (32, 16), draw_giants_chalk_slate()),
        ("fa-stone-accordion-stool", (32, 32), draw_stone_accordion_stool()),
        ("fa-gear-rimmed-water-scoop", (32, 32), draw_gear_rimmed_water_scoop()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()