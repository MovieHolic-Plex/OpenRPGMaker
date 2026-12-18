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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(draw, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def compute_perimeter(mask):
    outline = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            outline.add((x, y))
    return outline


def draw_rain_frog_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    stone = PAL["stone"]
    moss = PAL["moss"]
    midori = PAL["midori"]
    blue = PAL["blue"]

    # 1. Soft opaque contact shadow under the plinth
    hline(draw, 4, 27, 30, ink[0])
    px(img, 3, 30, asphalt[1])
    hline(draw, 28, 29, 30, asphalt[1])
    px(img, 29, 29, asphalt[1])
    px(img, 29, 28, asphalt[2])

    # 2. Square stone plinth in 3/4 top-down view
    # Top plane (y=17..22), slight perspective flare from 5..26 to 3..28
    hline(draw, 5, 26, 17, stone[0])
    for y, (xl, xr) in [
        (18, (4, 27)),
        (19, (4, 27)),
        (20, (3, 28)),
        (21, (3, 28)),
    ]:
        px(img, xl, y, stone[0])
        px(img, xr, y, stone[0])
        for x in range(xl + 1, xr):
            if x == xl + 1:
                col = stone[6]
            elif x <= 17:
                col = stone[5]
            elif x <= 25:
                col = stone[4]
            else:
                col = stone[3]
            px(img, x, y, col)

    # Ambient contact shadow of frog statue on plinth top plane (shifted slightly right)
    for y in range(18, 22):
        for x in range(7, 27):
            if x >= 24:
                px(img, x, y, stone[2])
            elif y >= 20:
                px(img, x, y, stone[3])

    # Bright front horizontal bevel of plinth top slab (y=22)
    px(img, 3, 22, stone[0])
    px(img, 28, 22, stone[0])
    hline(draw, 4, 14, 22, stone[6])
    hline(draw, 15, 24, 22, stone[5])
    hline(draw, 25, 27, 22, stone[3])

    # Front vertical face of plinth (y=23..29)
    vline(draw, 3, 23, 29, stone[0])
    vline(draw, 28, 23, 29, stone[0])

    # Upper lip face (y=23) and recessed overhang shadow groove (y=24)
    hline(draw, 4, 14, 23, stone[4])
    hline(draw, 15, 23, 23, stone[3])
    hline(draw, 24, 27, 23, stone[2])
    px(img, 15, 23, stone[2])

    px(img, 4, 24, stone[3])
    hline(draw, 5, 27, 24, stone[1])

    # Carved plinth block body (y=25..27)
    for y in range(25, 28):
        px(img, 4, y, stone[4])
        px(img, 5, y, stone[3])
        for x in range(6, 26):
            if y == 25:
                col = stone[2] if x <= 16 else stone[1]
            else:
                if x == 15:
                    col = stone[1]
                elif x <= 14:
                    col = stone[3]
                elif x <= 23:
                    col = stone[2]
                else:
                    col = stone[1]
            px(img, x, y, col)
        px(img, 26, y, stone[2])
        px(img, 27, y, stone[1])

    # Stepped base molding (y=28) & bottom outline (y=29)
    hline(draw, 4, 13, 28, stone[4])
    hline(draw, 14, 22, 28, stone[3])
    hline(draw, 23, 27, 28, stone[1])
    hline(draw, 3, 28, 29, stone[0])

    # Subtle weathered temple moss specks on plinth front
    px(img, 4, 27, moss[3])
    px(img, 5, 28, moss[2])
    px(img, 24, 28, moss[1])
    px(img, 25, 27, moss[2])

    # 3. Squat green stone frog statue
    frog_mask = set()
    for y in range(2, 27):
        for x in range(3, 29):
            # Domed upper back / rain bowl mound
            in_back = ((x - 15.5) / 8.6) ** 2 + ((y - 8.2) / 5.3) ** 2 <= 1.0
            # Squat broad head & chest
            in_body = ((x - 15.5) / 8.5) ** 2 + ((y - 14.8) / 6.0) ** 2 <= 1.0 and y <= 20
            # Two bulging frog eyes on head shoulders
            in_leye = ((x - 7.7) / 2.5) ** 2 + ((y - 11.6) / 2.4) ** 2 <= 1.0
            in_reye = ((x - 23.3) / 2.5) ** 2 + ((y - 11.6) / 2.4) ** 2 <= 1.0
            # Squat folded hind legs resting on plinth sides
            in_lhind = ((x - 6.5) / 2.4) ** 2 + ((y - 16.5) / 3.8) ** 2 <= 1.0 and y <= 20
            in_rhind = ((x - 24.5) / 2.4) ** 2 + ((y - 16.5) / 3.8) ** 2 <= 1.0 and y <= 20
            if in_back or in_body or in_leye or in_reye or in_lhind or in_rhind:
                frog_mask.add((x, y))

    # Two broad forelegs & 3-toed forefeet projecting over the front edge (y=22) down to y=25
    for y in range(18, 25):
        for x in range(7 if y < 21 else 6, 12 if y < 21 else 13):
            frog_mask.add((x, y))
        for x in range(20 if y < 21 else 19, 25 if y < 21 else 26):
            frog_mask.add((x, y))
    for x in (6, 7, 9, 11, 12, 19, 20, 22, 24, 25):
        frog_mask.add((x, 25))

    frog_outline = compute_perimeter(frog_mask)

    # Cast drop-shadows from the projecting forefeet onto the plinth front face
    for x in range(6, 13):
        px(img, x, 26, stone[0] if x in (6, 7, 9, 11, 12) else stone[1])
    for x in (8, 10):
        px(img, x, 25, stone[0])
    for x in range(19, 26):
        px(img, x, 26, stone[0] if x in (19, 20, 22, 24, 25) else stone[1])
    for x in (21, 23):
        px(img, x, 25, stone[0])
    px(img, 13, 22, stone[4])
    px(img, 18, 22, stone[4])

    # Shade frog body interior with top-left directional stone volume
    for x, y in frog_mask:
        if (x, y) in frog_outline:
            px(img, x, y, midori[0])
            continue
        nx = (x - 15.5) / 10.0
        ny = (y - 12.5) / 10.0
        light = -0.62 * nx - 0.58 * ny + 0.35
        if light > 0.68:
            col = midori[6]
        elif light > 0.45:
            col = midori[5]
        elif light > 0.22:
            col = midori[4]
        elif light > -0.02:
            col = midori[3]
        elif light > -0.25:
            col = midori[2]
        else:
            col = midori[1]
        px(img, x, y, col)

    # Specular weathered green-stone highlights on top-left bowl rim & brow
    for x in range(10, 15):
        if (x, 4) in frog_mask and (x, 4) not in frog_outline:
            px(img, x, 4, midori[7])
    px(img, 9, 5, midori[7])
    px(img, 8, 6, midori[6])

    # Carved blue rain bowl in the frog's back (x=10..21, y=5..11)
    # Inner back carved stone wall of basin (shaded from top-left light)
    hline(draw, 11, 16, 5, midori[1])
    hline(draw, 17, 20, 5, midori[2])
    px(img, 10, 6, midori[1])
    px(img, 10, 7, midori[1])
    px(img, 21, 6, midori[3])

    # Rainwater pool inside bowl (6 shades of blue)
    water_rows = {
        6: [(11, 13, blue[0]), (14, 18, blue[1]), (19, 20, blue[2])],
        7: [(10, 12, blue[1]), (13, 16, blue[2]), (17, 19, blue[3]), (20, 21, blue[4])],
        8: [(10, 10, blue[1]), (11, 12, blue[2]), (13, 14, blue[3]), (15, 17, blue[5]), (18, 21, blue[4])],
        9: [(10, 11, blue[2]), (12, 13, blue[4]), (14, 17, blue[3]), (18, 19, blue[4]), (20, 20, blue[5]), (21, 21, blue[3])],
        10: [(12, 14, blue[3]), (15, 18, blue[4]), (19, 19, blue[3])],
    }
    for y, spans in water_rows.items():
        for x0, x1, col in spans:
            hline(draw, x0, x1, y, col)

    # Raised front stone lip of the carved bowl catching top-left light
    hline(draw, 11, 16, 11, midori[6])
    hline(draw, 17, 20, 11, midori[5])
    px(img, 10, 10, midori[5])
    px(img, 11, 10, midori[1])
    px(img, 20, 10, midori[2])
    px(img, 21, 10, midori[4])

    # Bulging frog eyes detail
    px(img, 7, 10, midori[7])
    px(img, 8, 10, midori[7])
    px(img, 9, 10, midori[6])
    px(img, 7, 12, midori[0])
    px(img, 8, 12, midori[0])
    px(img, 9, 12, midori[1])
    px(img, 7, 13, midori[4])
    px(img, 8, 13, midori[4])
    px(img, 10, 11, midori[2])
    px(img, 10, 12, midori[2])

    px(img, 22, 10, midori[5])
    px(img, 23, 10, midori[5])
    px(img, 24, 10, midori[4])
    px(img, 22, 12, midori[1])
    px(img, 23, 12, midori[0])
    px(img, 24, 12, midori[0])
    px(img, 23, 13, midori[2])
    px(img, 24, 13, midori[2])
    px(img, 21, 11, midori[2])
    px(img, 21, 12, midori[2])

    # Squat hind-leg anatomical folds
    vline(draw, 8, 15, 18, midori[1])
    px(img, 7, 19, midori[1])
    px(img, 6, 14, midori[6])
    px(img, 6, 15, midori[5])
    vline(draw, 23, 15, 18, midori[1])
    px(img, 24, 19, midori[1])

    # Blunt snout, nostrils, and wide carved frog mouth
    px(img, 13, 13, midori[6])
    px(img, 13, 14, midori[1])
    px(img, 18, 14, midori[1])
    hline(draw, 11, 15, 15, midori[5])
    hline(draw, 16, 20, 15, midori[4])
    px(img, 10, 15, midori[1])
    px(img, 21, 15, midori[1])
    hline(draw, 11, 14, 16, midori[1])
    hline(draw, 15, 20, 16, midori[0])
    hline(draw, 12, 16, 17, midori[4])
    hline(draw, 17, 19, 17, midori[3])
    hline(draw, 13, 18, 19, midori[2])

    # Broad projecting forefeet knuckles & carved toe clefts
    hline(draw, 7, 9, 21, midori[6])
    hline(draw, 10, 11, 21, midori[5])
    hline(draw, 7, 11, 22, midori[5])
    for x in (7, 9, 11):
        px(img, x, 23, midori[5] if x < 11 else midori[4])
        px(img, x, 24, midori[4] if x < 11 else midori[3])
    for x in (8, 10):
        px(img, x, 23, midori[0])
        px(img, x, 24, midori[0])

    hline(draw, 20, 22, 21, midori[5])
    hline(draw, 23, 24, 21, midori[3])
    hline(draw, 20, 23, 22, midori[4])
    px(img, 24, 22, midori[3])
    for x, c_top, c_bot in [(20, midori[4], midori[3]), (22, midori[3], midori[2]), (24, midori[3], midori[2])]:
        px(img, x, 23, c_top)
        px(img, x, 24, c_bot)
    for x in (21, 23):
        px(img, x, 23, midori[0])
        px(img, x, 24, midori[0])

    return img


def draw_crown_cushion():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    navy = PAL["navy"]
    aka = PAL["aka"]

    # 1. Soft opaque contact shadow under the low square cushion
    hline(draw, 7, 23, 29, ink[0])
    hline(draw, 2, 6, 30, ink[0])
    hline(draw, 24, 28, 30, ink[0])
    hline(draw, 7, 23, 30, asphalt[1])
    px(img, 29, 30, asphalt[1])
    px(img, 30, 29, asphalt[1])
    px(img, 30, 28, asphalt[2])

    # 2. Low square indigo cushion whose 4 corners bulge beyond the x=6..24 metal band
    cushion_mask = set()
    row_spans = {
        13: [(4, 6), (24, 26)],
        14: [(3, 27)],
        15: [(3, 27)],
        16: [(3, 27)],
        17: [(4, 26)],
        18: [(4, 26)],
        19: [(3, 27)],
        20: [(2, 28)],
        21: [(1, 29)],
        22: [(1, 29)],
        23: [(1, 29)],
        24: [(1, 29)],
        25: [(1, 29)],
        26: [(1, 29)],
        27: [(2, 28)],
        28: [(2, 28)],
        29: [(3, 6), (24, 27)],
    }
    for y, spans in row_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                cushion_mask.add((x, y))

    cushion_outline = compute_perimeter(cushion_mask)

    for x, y in cushion_mask:
        if (x, y) in cushion_outline:
            px(img, x, y, navy[0])
            continue
        # Top plane of low square cushion (y=14..23)
        if y <= 23:
            col = navy[3]
            if x <= 13 and y <= 23:
                col = navy[4]
            if x >= 25:
                col = navy[2] if x >= 27 else navy[3]
            px(img, x, y, col)
        # Upper roll above horizontal piped pillow seam (y=24)
        elif y == 24:
            if x <= 11:
                col = navy[4]
            elif x <= 21:
                col = navy[3]
            else:
                col = navy[2]
            px(img, x, y, col)
        # Stitched horizontal pillow seam (y=25)
        elif y == 25:
            px(img, x, y, navy[1])
        # Lower front pillow belly (y=26..28)
        elif y == 26:
            if x <= 6:
                col = navy[3]
            elif x <= 18:
                col = navy[2]
            else:
                col = navy[1]
            px(img, x, y, col)
        else:
            col = navy[2] if (x <= 9 and y == 27) else navy[1]
            px(img, x, y, col)

    # Plush highlights on the 4 bulging cushion corners & stitched gather folds
    for x, y in [(4, 14), (5, 14), (4, 15), (3, 21), (4, 21), (5, 21), (3, 22), (4, 22), (2, 22)]:
        px(img, x, y, navy[5])
    for x, y in [(25, 15), (25, 21), (26, 21), (26, 22)]:
        px(img, x, y, navy[4])
    px(img, 2, 24, navy[1])
    px(img, 28, 24, navy[1])

    # Sunken indigo depression & radial compression folds around/inside crown base
    for y in range(15, 23):
        for x in range(5, 26):
            d = ((x - 15.0) / 9.8) ** 2 + ((y - 18.2) / 4.2) ** 2
            if d <= 1.08 and (x, y) not in cushion_outline:
                px(img, x, y, navy[1] if x >= 15 or y >= 20 else navy[2])
    # Puffed indigo cushion center visible inside open 3/4 crown ring
    hline(draw, 11, 19, 15, navy[2])
    hline(draw, 10, 20, 16, navy[2])
    hline(draw, 12, 16, 16, navy[3])
    px(img, 5, 18, navy[2])
    px(img, 4, 17, navy[2])
    px(img, 25, 18, navy[2])
    px(img, 26, 17, navy[2])

    # 3. Broad copper crown (x=6..24 band) with five solid sun-ray points
    # Stage 3A: Back half of circular copper band (3/4 hollow interior view)
    for x in range(6, 25):
        y_top = int(round(11.0 + 3.2 * ((x - 15.0) / 9.0) ** 2))
        px(img, x, y_top, aka[0])
        for dy in range(1, 4):
            if x <= 10:
                c = aka[1]
            elif x <= 12:
                c = aka[2]
            elif x <= 15:
                c = aka[3]
            elif x <= 17:
                c = aka[4]
            elif x <= 21:
                c = aka[5]
            else:
                c = aka[3]
            px(img, x, y_top + dy, c)
        px(img, x, y_top + 4, aka[0])

    # Stage 3B: Unified front copper band + 5 solid sun-ray points
    front_crown_mask = set()
    y_bot_map = {}
    y_val_map = {}
    for x in range(6, 25):
        yb = int(round(21.4 - 3.4 * ((x - 15.0) / 9.0) ** 2))
        yv = yb - 4
        y_bot_map[x] = yb
        y_val_map[x] = yv
        for y in range(yv, yb + 1):
            front_crown_mask.add((x, y))

    # Ray 3: Center solid sun-ray point (tip at x=15, y=3)
    ray3 = {
        3: (15, 15),
        4: (14, 16),
        5: (14, 16),
        6: (13, 17),
        7: (13, 17),
        8: (13, 17),
        9: (13, 17),
        10: (13, 17),
        11: (13, 17),
        12: (13, 17),
        13: (13, 17),
        14: (13, 17),
        15: (12, 18),
        16: (12, 18),
        17: (12, 18),
    }
    # Ray 2 & Ray 4: Mid-left & mid-right solid sun-ray points (tips at y=4)
    ray2 = {
        4: (9, 9),
        5: (8, 10),
        6: (8, 10),
        7: (8, 11),
        8: (8, 11),
        9: (8, 11),
        10: (8, 11),
        11: (8, 11),
        12: (8, 11),
        13: (8, 11),
        14: (8, 11),
        15: (8, 12),
        16: (8, 12),
    }
    ray4 = {y: (30 - x1, 30 - x0) for y, (x0, x1) in ray2.items()}

    # Ray 1 & Ray 5: Far-left & far-right solid sun-ray points (tips at y=7)
    ray1 = {
        7: (3, 3),
        8: (3, 5),
        9: (3, 6),
        10: (3, 6),
        11: (4, 6),
        12: (4, 7),
        13: (5, 7),
        14: (6, 8),
        15: (6, 8),
    }
    ray5 = {y: (30 - x1, 30 - x0) for y, (x0, x1) in ray1.items()}

    for ray in (ray1, ray2, ray3, ray4, ray5):
        for y, (x0, x1) in ray.items():
            for x in range(x0, x1 + 1):
                front_crown_mask.add((x, y))

    crown_outline = compute_perimeter(front_crown_mask)

    for x, y in front_crown_mask:
        if (x, y) in crown_outline:
            px(img, x, y, aka[0])
            continue

        # Shade the 5 solid sun-ray points with sharp metallic facets
        if x in y_val_map and y >= y_val_map[x]:
            # Broad cylindrical copper metal band shading
            if x <= 8:
                col = aka[5]
            elif x == 9:
                col = aka[6]
            elif x == 10:
                col = aka[7]
            elif x == 11:
                col = aka[6]
            elif x <= 15:
                col = aka[5]
            elif x <= 18:
                col = aka[4]
            elif x <= 20:
                col = aka[3]
            elif x == 21:
                col = aka[2]
            elif x == 22:
                col = aka[1]
            else:
                col = aka[2]

            # Engraved lower copper band groove 1px above bottom outline
            if y == y_bot_map[x] - 1:
                col = aka[3] if x <= 12 else (aka[2] if x <= 18 else aka[1])
            px(img, x, y, col)
        else:
            # Faceted ray interiors (left facet bright top-left light, right facet warm/shaded)
            if x <= 7:
                col = aka[7] if x <= 5 else aka[6]
            elif x <= 11:
                col = aka[7] if x <= 9 else aka[5]
            elif x <= 18:
                if x <= 14:
                    col = aka[7]
                elif x == 15:
                    col = aka[6] if y <= 10 else aka[5]
                else:
                    col = aka[4] if y >= 12 else aka[3]
            elif x <= 22:
                col = aka[6] if x <= 20 else aka[3]
            else:
                col = aka[5] if x <= 25 else aka[3]
            px(img, x, y, col)

    # Embossed copper sun-rivet accents along the front band
    px(img, 10, 18, aka[7])
    px(img, 15, 19, aka[7])
    px(img, 16, 19, aka[3])
    px(img, 20, 18, aka[5])
    px(img, 21, 18, aka[1])

    return img


def draw_cymbal_cradle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow under the low red wooden cradle
    hline(draw, 9, 22, 29, ink[0])
    hline(draw, 4, 8, 30, ink[0])
    hline(draw, 23, 27, 30, ink[0])
    hline(draw, 9, 22, 30, asphalt[1])
    hline(draw, 28, 29, 30, asphalt[1])
    px(img, 29, 29, asphalt[1])
    px(img, 29, 28, asphalt[2])

    # 2. Back rail, side walls, and recessed trough of low red wooden cradle (3/4 top-down)
    hline(draw, 5, 26, 16, maple[0])
    px(img, 4, 17, maple[0])
    hline(draw, 5, 16, 17, maple[4])
    hline(draw, 17, 26, 17, maple[3])
    px(img, 27, 17, maple[0])

    px(img, 3, 18, maple[0])
    hline(draw, 4, 5, 18, maple[5])
    hline(draw, 6, 25, 18, maple[1])
    hline(draw, 26, 27, 18, maple[3])
    px(img, 28, 18, maple[0])

    for y in range(19, 23):
        px(img, 3, y, maple[0])
        hline(draw, 4, 5, y, maple[4])
        px(img, 6, y, maple[0])
        hline(draw, 7, 24, y, maple[1] if y <= 20 else maple[0])
        # Interior wooden trough divider separating the two leaning cymbals
        px(img, 11, y, maple[3])
        px(img, 12, y, maple[1])
        px(img, 25, y, maple[0])
        hline(draw, 26, 27, y, maple[3])
        px(img, 28, y, maple[0])

    # 3. Cymbal 1 (Mate): leaning top-left (\) in left slot, showing its curved brass edge
    mate_mask = set()
    cos_a = math.cos(0.28)
    sin_a = math.sin(0.28)
    cx1, cy1 = 7.6, 13.0
    for y in range(3, 24):
        for x in range(2, 15):
            dx = x - cx1
            dy = y - cy1
            u = dx * cos_a - dy * sin_a
            v = dx * sin_a + dy * cos_a
            in_disc = (u / 3.5) ** 2 + (v / 9.0) ** 2 <= 1.0
            # Profile bump of its convex central boss on the outer left curve
            in_boss_profile = (u + 3.1) ** 2 + (v / 2.2) ** 2 <= 1.1 and u < -2.0
            if (in_disc or in_boss_profile) and y <= 22:
                mate_mask.add((x, y))

    mate_outline = compute_perimeter(mate_mask)
    for x, y in mate_mask:
        if (x, y) in mate_outline:
            px(img, x, y, yellow[0])
            continue
        dx = x - cx1
        dy = y - cy1
        u = dx * cos_a - dy * sin_a
        v = dx * sin_a + dy * cos_a
        # Gleaming curved outer edge/lip on the left & top; shaded concave inner face on right
        if u <= -0.7:
            if v < -1.0:
                col = yellow[5]
            elif v < 3.5:
                col = yellow[4]
            else:
                col = yellow[3]
        elif u <= 0.4:
            col = yellow[3] if v < 1.0 else yellow[2]
        else:
            if u >= 2.1 and v < -2.5:
                col = yellow[3]
            else:
                col = yellow[1] if v < 1.5 else yellow[2]
        px(img, x, y, col)

    # 4. Cymbal 2 (Main): leaning apart to front-right (/), broad circular face + raised central boss
    main_mask = set()
    cx2, cy2 = 19.5, 13.5
    r_main = 8.6
    for y in range(4, 24):
        for x in range(10, 30):
            if ((x - cx2) / r_main) ** 2 + ((y - cy2) / r_main) ** 2 <= 1.0:
                main_mask.add((x, y))

    main_outline = compute_perimeter(main_mask)
    bx, by = 19.1, 13.1  # Raised central boss shifted slightly toward top-left viewer

    for x, y in main_mask:
        if (x, y) in main_outline:
            px(img, x, y, yellow[0])
            continue
        dx = x - cx2
        dy = y - cy2
        dist = math.hypot(dx, dy)
        dbx = x - bx
        dby = y - by
        dist_boss = math.hypot(dbx, dby)

        # Raised central boss (dome + step groove + cast shadow + center hole)
        if dist_boss <= 3.15:
            if abs(x - 19) == 0 and abs(y - 13) == 0:
                col = yellow[0]
            elif dist_boss > 2.3:
                if dbx + dby > 1.8:
                    col = yellow[0] if (x, y) in ((21, 15), (20, 15), (21, 14)) else yellow[1]
                elif dbx + dby > 0.0:
                    col = yellow[2]
                else:
                    col = yellow[2]
            else:
                if dbx + dby < -1.0:
                    col = yellow[5]
                elif dbx + dby < 0.6:
                    col = yellow[4]
                elif dbx + dby < 2.0:
                    col = yellow[3]
                else:
                    col = yellow[2]
            px(img, x, y, col)
            continue

        # Broad convex circular brass face with spun-metal sheen & top-left lighting
        light = (-0.65 * dx - 0.65 * dy) / r_main
        sheen = abs(dx - dy) <= 1.5
        concentric = 4.9 <= dist <= 5.5

        if dist >= 7.1 and (dx + dy < -2.5):
            col = yellow[5]
        elif light > 0.45 and sheen:
            col = yellow[5]
        elif light > 0.28 or (light > -0.05 and sheen):
            col = yellow[4]
        elif light > -0.22:
            col = yellow[4] if (concentric and light > 0.05) else yellow[3]
        elif light > -0.58:
            col = yellow[1] if (concentric and dx + dy > 6.0) else yellow[2]
        else:
            col = yellow[3] if (sheen and dist < 6.8) else yellow[1]
        px(img, x, y, col)

    # 5. Front wooden posts, scooped cradle rail, and block feet (holding cymbals inside)
    # Left corner post (x=3..6, y=20..29)
    px(img, 3, 20, maple[0])
    hline(draw, 4, 5, 20, maple[5])
    px(img, 6, 20, maple[0])
    for y in range(21, 29):
        px(img, 3, y, maple[0])
        px(img, 4, y, maple[4])
        px(img, 5, y, maple[3])
        px(img, 6, y, maple[1])
    hline(draw, 3, 7, 29, maple[0])

    # Right corner post (x=25..28, y=20..29)
    px(img, 25, 20, maple[0])
    hline(draw, 26, 27, 20, maple[4])
    px(img, 28, 20, maple[0])
    for y in range(21, 29):
        px(img, 25, y, maple[1])
        px(img, 26, y, maple[2])
        px(img, 27, y, maple[1])
        px(img, 28, y, maple[0])
    hline(draw, 24, 28, 29, maple[0])

    # Scooped center front rail (x=7..24, y=21..28)
    hline(draw, 7, 8, 21, maple[0])
    hline(draw, 23, 24, 21, maple[0])
    hline(draw, 7, 8, 22, maple[5])
    hline(draw, 9, 22, 22, maple[0])
    hline(draw, 23, 24, 22, maple[3])

    hline(draw, 7, 8, 23, maple[4])
    hline(draw, 9, 14, 23, maple[5])
    hline(draw, 15, 20, 23, maple[4])
    hline(draw, 21, 24, 23, maple[3])

    # Red wooden front apron with subtle horizontal lacquer wood grain
    hline(draw, 7, 13, 24, maple[4])
    hline(draw, 14, 19, 24, maple[3])
    hline(draw, 20, 24, 24, maple[2])

    hline(draw, 7, 11, 25, maple[3])
    hline(draw, 12, 15, 25, maple[4])
    hline(draw, 16, 20, 25, maple[2])
    hline(draw, 21, 24, 25, maple[1])

    hline(draw, 7, 14, 26, maple[3])
    hline(draw, 15, 20, 26, maple[2])
    hline(draw, 21, 24, 26, maple[1])

    px(img, 7, 27, maple[3])
    hline(draw, 8, 23, 27, maple[1])
    px(img, 24, 27, maple[1])

    px(img, 7, 28, maple[2])
    hline(draw, 8, 23, 28, maple[0])
    px(img, 24, 28, maple[1])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: image size must be (32, 32), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-rain-frog-statue": draw_rain_frog_statue(),
        "fa-temple-crown-cushion": draw_crown_cushion(),
        "fa-temple-cymbal-cradle": draw_cymbal_cradle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()