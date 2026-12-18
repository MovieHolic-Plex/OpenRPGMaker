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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vspan(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def draw_sailmakers_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = RAMPS["wood"]
    navy = RAMPS["navy"]
    cream = RAMPS["cream"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Opaque grounded contact shadows (offset slightly down-right from top-left light)
    # Left leg cluster shadow
    hspan(img, 8, 12, 24, asphalt[1])
    hspan(img, 9, 11, 24, asphalt[0])
    hspan(img, 8, 12, 25, pavement[1])
    draw.rectangle([5, 27, 10, 28], fill=asphalt[0])
    put_px(img, 4, 28, asphalt[1])
    put_px(img, 11, 28, asphalt[1])
    hspan(img, 6, 10, 29, pavement[1])

    # Shadow under low-hanging central sail & right leg
    hspan(img, 18, 35, 26, asphalt[1])
    hspan(img, 19, 34, 27, asphalt[0])
    hspan(img, 26, 33, 28, pavement[1])
    draw.rectangle([38, 27, 43, 28], fill=asphalt[0])
    put_px(img, 37, 28, asphalt[1])
    put_px(img, 44, 28, asphalt[1])
    hspan(img, 39, 43, 29, pavement[1])

    # 2. Back-left recessed oak leg & under-bench stretcher bar (3/4 depth)
    draw.rectangle([9, 18, 11, 24], fill=wood[1], outline=wood[0])
    vspan(img, 10, 19, 23, wood[1])
    put_px(img, 10, 20, wood[2])

    # Stretcher rail running between left and right trestles
    hspan(img, 9, 19, 21, wood[0])
    hspan(img, 9, 14, 22, wood[3])
    hspan(img, 15, 16, 22, wood[2])
    hspan(img, 17, 19, 22, wood[1])
    hspan(img, 9, 19, 23, wood[0])

    # Glimpse of stretcher meeting right trestle under the lifted hem of the sail
    hspan(img, 36, 38, 22, wood[1])
    hspan(img, 36, 38, 23, wood[0])

    # 3. Front-right oak leg (emerging beneath draped navy sail)
    draw.rectangle([38, 21, 42, 27], fill=wood[2], outline=wood[0])
    hspan(img, 39, 41, 22, wood[1])  # Cast shadow from overhanging sail hem
    vspan(img, 39, 23, 26, wood[3])
    vspan(img, 40, 23, 26, wood[2])
    vspan(img, 41, 23, 26, wood[1])  # Darker right side face of leg

    # 4. Recessed under-slab apron & Front-left oak leg
    hspan(img, 9, 19, 18, wood[1])
    hspan(img, 9, 19, 19, wood[0])

    draw.rectangle([5, 17, 9, 27], fill=wood[3], outline=wood[0])
    hspan(img, 6, 8, 18, wood[1])  # Overhang shadow under bench top
    vspan(img, 6, 19, 23, wood[4])
    vspan(img, 6, 24, 26, wood[3])
    vspan(img, 7, 19, 24, wood[3])
    vspan(img, 7, 25, 26, wood[2])
    put_px(img, 7, 22, wood[1])  # Tenon dowel peg
    vspan(img, 8, 19, 26, wood[1])  # Shaded right side plane of square leg

    # 5. Bare oak workbench top plane & thick front slab (left side x=3..20, y=6..17)
    # Top plane (y=6..12, ~36% of total bench height for strict 3/4 top-down view)
    hspan(img, 4, 20, 6, wood[0])
    vspan(img, 3, 7, 16, wood[0])

    # Back plank (y=7..9)
    draw.rectangle([4, 7, 19, 9], fill=wood[5])
    hspan(img, 4, 14, 7, wood[6])  # Top-left lit bevel
    hspan(img, 9, 12, 8, wood[4])  # Subtle oak grain
    hspan(img, 15, 17, 7, wood[4])
    hspan(img, 5, 7, 9, wood[4])
    put_px(img, 6, 8, wood[3])     # Joinery dowel peg over trestle
    put_px(img, 7, 8, wood[6])

    # Center lengthwise plank seam (y=10)
    hspan(img, 4, 18, 10, wood[3])
    hspan(img, 10, 11, 10, wood[4])
    hspan(img, 15, 18, 10, wood[2])

    # Front plank (y=11..12)
    draw.rectangle([4, 11, 18, 12], fill=wood[5])
    hspan(img, 8, 11, 11, wood[4])
    hspan(img, 14, 16, 11, wood[4])
    put_px(img, 6, 11, wood[3])    # Front joinery dowel peg
    put_px(img, 7, 11, wood[6])
    hspan(img, 4, 15, 12, wood[6])  # Crisp front-edge top highlight

    # Cast shadow on bare oak top immediately left of thick draped sail
    vspan(img, 18, 7, 9, wood[3])
    vspan(img, 17, 10, 12, wood[3])

    # Front vertical face of oak slab (y=13..17)
    hspan(img, 4, 11, 13, wood[5])
    hspan(img, 12, 16, 13, wood[4])
    put_px(img, 17, 13, wood[3])

    draw.rectangle([4, 14, 12, 15], fill=wood[4])
    draw.rectangle([13, 14, 16, 15], fill=wood[3])
    vspan(img, 17, 14, 15, wood[2])
    hspan(img, 7, 9, 14, wood[3])   # Slab edge wood grain
    hspan(img, 5, 6, 15, wood[3])
    hspan(img, 13, 15, 15, wood[2])

    hspan(img, 4, 16, 16, wood[2])
    put_px(img, 17, 16, wood[1])
    hspan(img, 4, 18, 17, wood[0])  # Bottom outline of thick oak slab

    # 6. Draped Navy Sail over the right end of the bench (x=17..45, y=4..26)
    sail_top = {
        17: 20, 18: 10, 19: 7,
        20: 5, 21: 5, 22: 5, 23: 5,
        24: 4, 25: 4, 26: 4, 27: 4, 28: 4, 29: 4, 30: 4, 31: 4, 32: 4, 33: 4,
        34: 5, 35: 5, 36: 5, 37: 5, 38: 5, 39: 5, 40: 5, 41: 5,
        42: 6, 43: 6, 44: 8, 45: 11,
    }
    sail_bot = {
        17: 24, 18: 25, 19: 25, 20: 25, 21: 25,
        22: 24, 23: 24, 24: 24,
        25: 25, 26: 25,
        27: 26, 28: 26, 29: 26, 30: 26, 31: 26, 32: 26,
        33: 25, 34: 24, 35: 23,
        36: 22, 37: 22,
        38: 21, 39: 21, 40: 21,
        41: 22, 42: 22, 43: 23, 44: 23, 45: 22,
    }

    # Fill navy sail base planes (top plane vs front/side drape)
    for x in range(17, 46):
        yt = sail_top[x]
        yb = sail_bot[x]
        for y in range(yt, yb + 1):
            if y <= 12:
                col = navy[3] if x <= 40 else navy[2]
            elif y == 13:
                col = navy[4] if x <= 40 else navy[2]
            else:
                col = navy[2] if x <= 41 else navy[1]
            put_px(img, x, y, col)

    # Top-plane cloth folds & rolled left hem (y=5..12)
    hspan(img, 25, 32, 5, navy[4])
    hspan(img, 25, 29, 5, navy[5])
    hspan(img, 24, 34, 6, navy[4])
    hspan(img, 24, 27, 6, navy[5])
    hspan(img, 26, 36, 7, navy[4])
    hspan(img, 28, 37, 8, navy[4])

    # Rolled left sail hem across top plane
    put_px(img, 21, 6, navy[5])
    vspan(img, 20, 7, 9, navy[5])
    vspan(img, 21, 7, 9, navy[4])
    vspan(img, 19, 10, 12, navy[5])
    vspan(img, 20, 10, 12, navy[4])
    vspan(img, 22, 7, 12, navy[2])  # Soft fold trough behind rolled hem

    # Diagonal cloth fold on right side of top plane
    draw.line([(34, 6), (40, 11)], fill=navy[2])
    draw.line([(36, 6), (41, 10)], fill=navy[4])
    draw.line([(37, 6), (42, 10)], fill=navy[3])

    # Front fold bend highlight along y=13 (left and right of the cream patch)
    hspan(img, 19, 21, 13, navy[5])
    hspan(img, 22, 23, 13, navy[4])
    hspan(img, 35, 39, 13, navy[4])
    hspan(img, 40, 42, 13, navy[3])

    # Vertical hanging pleats on front face of navy sail (y=14..25)
    # Left hanging pleat
    vspan(img, 19, 14, 22, navy[3])
    vspan(img, 19, 14, 17, navy[4])
    vspan(img, 20, 14, 23, navy[3])
    vspan(img, 18, 20, 23, navy[3])
    vspan(img, 22, 14, 23, navy[1])
    vspan(img, 23, 15, 22, navy[1])

    # Central fold beneath triangular patch
    vspan(img, 27, 21, 25, navy[3])
    vspan(img, 28, 22, 25, navy[3])
    vspan(img, 31, 21, 25, navy[1])
    vspan(img, 32, 20, 25, navy[1])

    # Right hanging pleats & shaded right-end waterfall drape
    draw.line([(37, 14), (36, 21)], fill=navy[3])
    draw.line([(38, 14), (37, 20)], fill=navy[3])
    draw.line([(35, 14), (34, 22)], fill=navy[1])
    draw.line([(40, 14), (40, 20)], fill=navy[1])
    draw.line([(41, 14), (42, 21)], fill=navy[2])
    vspan(img, 43, 9, 22, navy[1])
    vspan(img, 44, 10, 22, navy[1])

    # Material outline in darkest navy shade (navy[0]) around the entire sail silhouette
    sail_mask = {(x, y) for x in range(17, 46) for y in range(sail_top[x], sail_bot[x] + 1)}
    for (x, y) in sail_mask:
        if (
            (x - 1, y) not in sail_mask
            or (x + 1, y) not in sail_mask
            or (x, y - 1) not in sail_mask
            or (x, y + 1) not in sail_mask
        ):
            put_px(img, x, y, navy[0])

    # Subtle bottom-left sail clew grommet eyelet & stitched hem sheen
    put_px(img, 19, 23, cream[3])
    put_px(img, 20, 23, navy[1])
    hspan(img, 19, 20, 24, navy[3])
    hspan(img, 28, 29, 25, navy[3])

    # 7. Large Cream Triangular Patch folded over the front edge (x=22..36, y=8..23)
    # Upper base sits on the foreshortened top plane (y=8..12), creases over y=13,
    # and tapers cleanly down the vertical front drape (y=14..23) to apex (29, 23).
    patch_spans = {
        8: (22, 36),
        9: (22, 36),
        10: (23, 35),
        11: (23, 35),
        12: (24, 34),
        13: (24, 34),  # Front bench-edge fold crease
        14: (24, 34),
        15: (25, 33),
        16: (25, 33),
        17: (26, 32),
        18: (26, 32),
        19: (27, 31),
        20: (27, 31),
        21: (28, 30),
        22: (28, 30),
        23: (29, 29),
    }

    # Drop shadow cast by folded patch flap onto hanging navy sail (down-right)
    for y in range(14, 24):
        _, xr = patch_spans[y]
        if (xr + 1, y) in sail_mask:
            put_px(img, xr + 1, y, navy[0])

    # Draw cream triangular patch interior & own-ramp dark outline (cream[0])
    for y, (xl, xr) in patch_spans.items():
        if y == 8 or y == 23:
            hspan(img, xl, xr, y, cream[0])
            continue

        put_px(img, xl, y, cream[0])
        put_px(img, xr, y, cream[0])

        for x in range(xl + 1, xr):
            if y <= 12:
                # Top plane of folded patch (lit from top-left)
                col = cream[5] if x <= 29 else cream[4]
                if y == 9 and x % 2 == 0:
                    col = cream[2]  # Running tacking stitches along top edge
                elif y == 12:
                    col = cream[5] if x <= 31 else cream[4]
            elif y == 13:
                # Crisp bright fold crease right over the front edge of the workbench
                col = cream[6] if x <= 30 else cream[5]
            else:
                # Vertical front-hanging plane of the triangular patch
                if x == xl + 1:
                    col = cream[4] if y <= 18 else cream[3]
                elif x == xr - 1:
                    col = cream[1] if y >= 18 else cream[2]
                elif x < 29:
                    col = cream[3]
                elif x == 29:
                    col = cream[3] if y <= 17 else cream[2]
                else:
                    col = cream[2]
                # Subtle 1px fold inflection right under the y=13 crease
                if y == 14 and x >= 31:
                    col = cream[2]
            put_px(img, x, y, col)

    return img


def draw_stranded_seaweed():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    moss = RAMPS["moss"]
    yellow = RAMPS["yellow"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Grounded shore contact shadows (opaque dark ramp shades)
    hspan(img, 2, 9, 12, asphalt[0])
    hspan(img, 3, 8, 13, asphalt[1])
    hspan(img, 25, 28, 5, pavement[1])
    hspan(img, 19, 28, 11, asphalt[0])
    put_px(img, 29, 10, asphalt[1])
    hspan(img, 9, 13, 13, asphalt[0])
    hspan(img, 13, 23, 14, asphalt[0])
    put_px(img, 12, 14, asphalt[1])
    put_px(img, 24, 13, asphalt[1])

    # 2. Blade 1: Broad upper-right olive kelp blade (fanned up-right, x=8..28, y=1..6)
    b1_cols = {
        8: (4, 6), 9: (3, 6), 10: (3, 6),
        11: (2, 6), 12: (2, 6), 13: (2, 6),
        14: (1, 5), 15: (1, 5), 16: (1, 5), 17: (1, 5), 18: (1, 5),
        19: (1, 5), 20: (1, 5), 21: (1, 5),
        22: (2, 5), 23: (2, 5), 24: (2, 5), 25: (2, 5), 26: (2, 4),
        27: (2, 4), 28: (3, 3),
    }
    for x, (yt, yb) in b1_cols.items():
        if yt == yb:
            put_px(img, x, yt, moss[0])
            continue
        put_px(img, x, yt, moss[0])
        put_px(img, x, yb, moss[0])
        for y in range(yt + 1, yb):
            if y == yt + 1:
                col = moss[4] if x <= 23 else moss[3]
            elif y == yb - 1:
                # Wavy thick front edge in 3/4 view
                col = moss[1] if (x % 3 == 0) else moss[2]
            else:
                col = moss[3]
            put_px(img, x, y, col)
    # Wet sheen & midrib detail on Blade 1
    put_px(img, 15, 2, moss[5])
    put_px(img, 16, 2, moss[5])
    put_px(img, 19, 3, moss[4])
    put_px(img, 20, 3, moss[4])

    # 3. Blade 2: Broad middle/far-right olive kelp blade (fanned right, x=8..30, y=5..11)
    b2_cols = {
        8: (6, 9), 9: (6, 9), 10: (6, 9),
        11: (5, 10), 12: (5, 10), 13: (5, 10), 14: (5, 10),
        15: (5, 10), 16: (5, 10), 17: (5, 10), 18: (5, 10), 19: (5, 10),
        20: (6, 11), 21: (6, 11), 22: (6, 11), 23: (6, 11), 24: (6, 11),
        25: (6, 10), 26: (6, 10), 27: (6, 10),
        28: (7, 10), 29: (7, 9), 30: (8, 8),
    }
    for x, (yt, yb) in b2_cols.items():
        if yt == yb:
            put_px(img, x, yt, moss[0])
            continue
        put_px(img, x, yt, moss[0])
        put_px(img, x, yb, moss[0])
        for y in range(yt + 1, yb):
            if y == yt + 1:
                col = moss[4] if x <= 26 else moss[3]
            elif y == yb - 1:
                # Undulating ruffled 3/4 front face
                col = moss[2] if (x % 2 == 0) else moss[1]
            else:
                col = moss[3]
            put_px(img, x, y, col)
    # Midrib ridge & wet specular highlights on Blade 2 top plane
    hspan(img, 16, 18, 6, moss[5])
    hspan(img, 13, 15, 7, moss[4])
    hspan(img, 21, 23, 8, moss[4])
    put_px(img, 22, 7, moss[5])

    # 4. Blade 3A: Proximal olive section of front blade rising into forward fold (x=7..14, y=8..12)
    b3_olive = {
        7: (8, 12), 8: (8, 12), 9: (8, 12), 10: (8, 12),
        11: (8, 12), 12: (8, 11), 13: (8, 10), 14: (8, 9),
    }
    for x, (yt, yb) in b3_olive.items():
        put_px(img, x, yt, moss[0])
        put_px(img, x, yb, moss[0])
        for y in range(yt + 1, yb):
            if y == 9:
                col = moss[5] if x == 11 else moss[4]
            elif y == 10:
                col = moss[3]
            else:
                col = moss[1] if x >= 10 else moss[2]
            put_px(img, x, y, col)

    # 5. Single knotted holdfast on the left (x=1..8, y=4..12) with 3/4 top dome & gnarled root face
    holdfast_rows = {
        4: (4, 6),
        5: (3, 7),
        6: (2, 7),
        7: (2, 7),
        8: (1, 7),
        9: (1, 7),
        10: (2, 7),
        11: (2, 7),
    }
    for y, (xl, xr) in holdfast_rows.items():
        put_px(img, xl, y, moss[0])
        for x in range(xl + 1, xr + 1):
            if y <= 6:
                col = moss[4]
            elif y <= 8:
                col = moss[3]
            else:
                col = moss[2]
            put_px(img, x, y, col)

    # Sculpt knotted tendrils, top dome wet glints, dark crevices & shore-gripping haptera claws
    hspan(img, 4, 6, 4, moss[0])
    put_px(img, 7, 5, moss[0])
    put_px(img, 5, 5, moss[5])
    put_px(img, 4, 6, moss[5])
    put_px(img, 6, 6, moss[3])
    put_px(img, 7, 6, moss[2])  # Crevice above middle stipe

    # Intertwined knot crevices & lit tendril knuckles
    put_px(img, 4, 7, moss[2])
    put_px(img, 5, 7, moss[4])
    put_px(img, 6, 7, moss[4])
    put_px(img, 7, 7, moss[3])  # Seamless stipe 2 junction
    put_px(img, 8, 5, moss[3])  # Seamless stipe 1 junction

    put_px(img, 2, 8, moss[3])
    put_px(img, 3, 8, moss[4])
    put_px(img, 4, 8, moss[1])  # Deep knot hollow
    put_px(img, 5, 8, moss[3])
    put_px(img, 6, 8, moss[2])
    put_px(img, 7, 8, moss[1])  # Separation crease above stipe 3

    put_px(img, 2, 9, moss[2])
    put_px(img, 3, 9, moss[1])
    put_px(img, 4, 9, moss[3])  # Front coiled root knuckle
    put_px(img, 5, 9, moss[3])
    put_px(img, 6, 9, moss[1])
    put_px(img, 7, 9, moss[3])  # Seamless stipe 3 junction

    # Lower gnarled root toes gripping shore (y=10..12)
    put_px(img, 3, 10, moss[2])
    put_px(img, 4, 10, moss[0])
    put_px(img, 5, 10, moss[2])
    put_px(img, 6, 10, moss[1])
    put_px(img, 7, 10, moss[2])

    put_px(img, 3, 11, moss[1])
    put_px(img, 4, 11, moss[0])
    put_px(img, 5, 11, moss[1])
    put_px(img, 6, 11, moss[1])
    put_px(img, 7, 11, moss[0])

    put_px(img, 3, 12, moss[0])
    put_px(img, 5, 12, moss[0])
    put_px(img, 6, 12, moss[0])

    # 6. Blade 3B: Folded-forward flap showing broad GOLDEN underside (x=11..24, y=8..14)
    # Rolls over diagonal fold ridge (15,8)->(12,11) and fans forward-right to (24,12)
    golden_cols = {
        12: (11, 13),
        13: (10, 13),
        14: (9, 14),
        15: (8, 14),
        16: (9, 14),
        17: (9, 14),
        18: (9, 14),
        19: (9, 14),
        20: (9, 14),
        21: (10, 14),
        22: (10, 13),
        23: (11, 13),
        24: (12, 12),
    }
    put_px(img, 11, 12, yellow[0])  # Outer fold tuck pixel

    for x, (yt, yb) in golden_cols.items():
        if yt == yb:
            put_px(img, x, yt, yellow[0])
            continue

        # Along diagonal fold ridge (x=12..14), top pixel rolls directly from olive without harsh cut
        if x >= 15:
            put_px(img, x, yt, yellow[0])
        else:
            put_px(img, x, yt, yellow[4])

        put_px(img, x, yb, yellow[0])

        for y in range(yt + 1, yb):
            if y == yt + 1:
                col = yellow[4] if x <= 20 else yellow[3]
            elif y == yb - 1:
                # Fleshy golden front thickness edge (y=12..13)
                col = yellow[2] if (x % 3 == 1) else yellow[1]
            else:
                col = yellow[3] if x <= 19 else yellow[2]
            put_px(img, x, y, col)

    # Specular fold-crest highlights & golden underside midrib detail
    put_px(img, 15, 9, yellow[5])
    put_px(img, 14, 10, yellow[5])
    put_px(img, 13, 11, yellow[4])
    put_px(img, 12, 12, yellow[2])
    hspan(img, 17, 19, 11, yellow[2])  # Subtle underside midrib groove
    put_px(img, 20, 12, yellow[2])

    return img


def validate_sprite(img, sprite_id, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-sailmakers-bench", (48, 32), draw_sailmakers_bench()),
        ("fa-pirate-stranded-seaweed", (32, 16), draw_stranded_seaweed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()