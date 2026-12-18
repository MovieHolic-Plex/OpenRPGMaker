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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(draw, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    draw.line([(x1, y), (x2, y)], fill=color)


def vline(draw, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    draw.line([(x, y1), (x, y2)], fill=color)


def draw_salt_cone():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    W = PAL["white"]
    N = PAL["navy"]
    P = PAL["pavement"]

    # Soft ground contact shadow beneath wide curved base
    hline(draw, 1, 2, 13, P[2])
    hline(draw, 13, 14, 13, P[1])
    hline(draw, 2, 3, 14, P[1])
    hline(draw, 12, 13, 14, P[0])
    hline(draw, 4, 6, 15, P[2])
    hline(draw, 7, 11, 15, P[1])
    px(img, 12, 15, P[2])

    # Blunt chipped top plane (3/4 top-down plateau + chipped right step, y=1..4)
    hline(draw, 6, 8, 1, W[0])

    px(img, 5, 2, W[0])
    hline(draw, 6, 7, 2, W[6])
    px(img, 8, 2, W[5])
    px(img, 9, 2, W[0])

    px(img, 4, 3, W[0])
    px(img, 5, 3, W[6])
    hline(draw, 6, 7, 3, W[5])
    px(img, 8, 3, W[3])  # fracture edge of chip
    px(img, 9, 3, W[4])  # lower chipped facet
    px(img, 10, 3, W[0])

    px(img, 4, 4, W[0])
    hline(draw, 5, 7, 4, W[6])  # bright front-left rim of top plateau
    px(img, 8, 4, W[4])
    px(img, 9, 4, W[2])  # chipped slope in lavender shadow
    px(img, 10, 4, W[1])
    px(img, 11, 4, W[0])

    # Conical coarse salt body widening to a wide flat circular base (y=5..14)
    rows = {
        5:  (3, [W[0], W[6], W[6], W[5], W[6], W[3], W[2], W[2], W[0]]),
        6:  (3, [W[0], W[6], W[5], W[6], W[4], W[5], W[2], N[5], W[2], W[0]]),
        7:  (2, [W[0], W[6], W[6], W[4], W[6], W[5], W[3], W[2], W[3], W[1], W[0]]),
        8:  (2, [W[0], W[6], W[5], W[6], W[5], W[4], W[5], W[3], W[2], N[5], W[1], W[0]]),
        9:  (2, [W[0], W[5], W[6], W[5], W[4], W[5], W[3], W[2], W[1], W[2], W[1], W[0]]),
        10: (1, [W[0], W[5], W[6], W[4], W[5], W[5], W[4], W[3], W[4], W[2], W[2], N[5], W[1], W[0]]),
        11: (1, [W[0], W[5], W[5], W[6], W[4], W[5], W[4], W[3], W[3], W[2], W[1], W[2], W[1], W[0]]),
        12: (1, [W[0], W[4], W[5], W[5], W[4], W[5], W[3], W[3], W[2], W[1], N[5], W[2], W[1], W[0]]),
        13: (2, [W[0], W[0], W[4], W[4], W[3], W[3], W[2], W[2], W[1], W[1], W[0], W[0]]),
    }
    for y, (start_x, cols) in rows.items():
        for i, c in enumerate(cols):
            px(img, start_x + i, y, c)

    # Bottom outline of the 3/4 flat circular base
    hline(draw, 4, 11, 14, W[0])

    return img


def draw_measuring_tubs():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    WD = PAL["wood"]
    ST = PAL["steel"]
    YL = PAL["yellow"]
    IK = PAL["ink"]

    # Ground contact shadow under all three tubs
    hline(draw, 2, 29, 14, IK[0])
    hline(draw, 3, 10, 15, IK[1])
    hline(draw, 14, 20, 15, IK[1])
    hline(draw, 23, 29, 15, IK[1])
    px(img, 11, 15, IK[0])
    px(img, 13, 15, IK[0])
    px(img, 21, 15, IK[0])
    px(img, 22, 15, IK[0])

    # ---------------------------------------------------------
    # TUB 1 (Left, tallest: x=1..12, y=1..14, heaped with millet)
    # ---------------------------------------------------------
    # Cylindrical stave body fill (y=6..13)
    stave_cols_1 = {
        2: WD[4], 3: WD[6], 4: WD[6], 5: WD[3],
        6: WD[5], 7: WD[5], 8: WD[4], 9: WD[2],
        10: WD[3], 11: WD[2],
    }
    for y in range(6, 13):
        px(img, 1, y, WD[0])
        px(img, 12, y, WD[0])
        for x, c in stave_cols_1.items():
            px(img, x, y, c)

    # Curved base of Tub 1
    px(img, 2, 13, WD[0])
    px(img, 3, 13, WD[0])
    px(img, 4, 13, WD[5])
    px(img, 5, 13, WD[3])
    px(img, 6, 13, WD[4])
    px(img, 7, 13, WD[4])
    px(img, 8, 13, WD[3])
    px(img, 9, 13, WD[2])
    px(img, 10, 13, WD[0])
    px(img, 11, 13, WD[0])
    hline(draw, 4, 9, 14, WD[0])

    # Two curved iron binding hoops on Tub 1
    for hy in (8, 11):
        px(img, 1, hy, ST[0])
        px(img, 2, hy, ST[3])
        px(img, 3, hy, ST[4])
        px(img, 10, hy, ST[2])
        px(img, 11, hy, ST[1])
        px(img, 12, hy, ST[0])
        hoop_front = [ST[5], ST[4], ST[4], ST[3], ST[3], ST[2]]
        for i, c in enumerate(hoop_front):
            px(img, 4 + i, hy + 1, c)

    # Top oval rim & heaped golden millet mound (y=1..6)
    hline(draw, 4, 9, 1, YL[0])
    mound_rows = {
        2: (3, [YL[0], YL[5], YL[5], YL[4], YL[5], YL[3], YL[3], YL[0]]),
        3: (2, [WD[0], YL[5], YL[4], YL[5], YL[4], YL[3], YL[4], YL[2], YL[3], WD[0]]),
        4: (1, [WD[0], WD[6], YL[5], YL[4], YL[5], YL[3], YL[4], YL[3], YL[2], YL[1], WD[4], WD[0]]),
        5: (1, [WD[0], WD[5], WD[6], YL[4], YL[5], YL[3], YL[4], YL[2], YL[2], WD[4], WD[3], WD[0]]),
    }
    for y, (sx, cols) in mound_rows.items():
        for i, c in enumerate(cols):
            px(img, sx + i, y, c)

    # Front curved wooden rim lip of Tub 1
    rim1_front = [WD[0], WD[4], WD[5], WD[6], WD[6], WD[6], WD[5], WD[5], WD[4], WD[3], WD[2], WD[0]]
    for i, c in enumerate(rim1_front):
        px(img, 1 + i, 6, c)

    # ---------------------------------------------------------
    # TUB 2 (Middle, medium: x=12..22, y=3..14, dark oval opening)
    # ---------------------------------------------------------
    stave_cols_2 = {
        13: WD[4], 14: WD[6], 15: WD[6], 16: WD[3],
        17: WD[5], 18: WD[5], 19: WD[2], 20: WD[3], 21: WD[2],
    }
    for y in range(8, 13):
        px(img, 12, y, WD[0])
        px(img, 22, y, WD[0])
        for x, c in stave_cols_2.items():
            px(img, x, y, c)

    # Curved base of Tub 2
    px(img, 13, 13, WD[0])
    px(img, 14, 13, WD[0])
    px(img, 15, 13, WD[5])
    px(img, 16, 13, WD[3])
    px(img, 17, 13, WD[4])
    px(img, 18, 13, WD[4])
    px(img, 19, 13, WD[2])
    px(img, 20, 13, WD[0])
    px(img, 21, 13, WD[0])
    hline(draw, 15, 19, 14, WD[0])

    # Curved iron binding hoop on Tub 2
    px(img, 12, 10, ST[0])
    px(img, 13, 10, ST[3])
    px(img, 14, 10, ST[4])
    px(img, 20, 10, ST[2])
    px(img, 21, 10, ST[1])
    px(img, 22, 10, ST[0])
    for i, c in enumerate([ST[5], ST[4], ST[4], ST[3], ST[2]]):
        px(img, 15 + i, 11, c)

    # Top wooden rim & dark oval opening of Tub 2 (y=3..8)
    hline(draw, 15, 19, 3, WD[0])
    tub2_top = {
        4: (13, [WD[0], WD[0], WD[5], WD[5], WD[5], WD[4], WD[4], WD[0], WD[0]]),
        5: (12, [WD[0], WD[5], WD[6], WD[0], WD[0], WD[1], WD[1], WD[2], WD[4], WD[3], WD[0]]),
        6: (12, [WD[0], WD[6], WD[0], WD[0], WD[0], WD[1], WD[1], WD[2], WD[3], WD[4], WD[0]]),
        7: (12, [WD[0], WD[5], WD[6], WD[0], WD[0], WD[1], WD[1], WD[2], WD[4], WD[3], WD[0]]),
        8: (12, [WD[0], WD[4], WD[5], WD[6], WD[6], WD[6], WD[5], WD[5], WD[4], WD[2], WD[0]]),
    }
    for y, (sx, cols) in tub2_top.items():
        for i, c in enumerate(cols):
            px(img, sx + i, y, c)

    # ---------------------------------------------------------
    # TUB 3 (Right, smallest: x=22..30, y=5..14, dark oval opening)
    # ---------------------------------------------------------
    stave_cols_3 = {
        23: WD[4], 24: WD[6], 25: WD[6], 26: WD[3],
        27: WD[5], 28: WD[3], 29: WD[2],
    }
    for y in range(9, 13):
        px(img, 22, y, WD[0])
        px(img, 30, y, WD[0])
        for x, c in stave_cols_3.items():
            px(img, x, y, c)

    # Curved base of Tub 3
    px(img, 23, 13, WD[0])
    px(img, 24, 13, WD[5])
    px(img, 25, 13, WD[5])
    px(img, 26, 13, WD[3])
    px(img, 27, 13, WD[4])
    px(img, 28, 13, WD[3])
    px(img, 29, 13, WD[0])
    hline(draw, 24, 28, 14, WD[0])

    # Curved iron binding hoop on Tub 3
    px(img, 22, 11, ST[0])
    px(img, 23, 11, ST[4])
    px(img, 29, 11, ST[1])
    px(img, 30, 11, ST[0])
    for i, c in enumerate([ST[5], ST[4], ST[4], ST[3], ST[2]]):
        px(img, 24 + i, 12, c)

    # Top wooden rim & dark oval opening of Tub 3 (y=5..9)
    hline(draw, 24, 28, 5, WD[0])
    tub3_top = {
        6: (23, [WD[0], WD[5], WD[5], WD[5], WD[4], WD[4], WD[0]]),
        7: (22, [WD[0], WD[6], WD[1], WD[0], WD[0], WD[1], WD[2], WD[4], WD[0]]),
        8: (22, [WD[0], WD[5], WD[2], WD[0], WD[1], WD[2], WD[3], WD[3], WD[0]]),
        9: (22, [WD[0], WD[4], WD[5], WD[6], WD[6], WD[5], WD[4], WD[2], WD[0]]),
    }
    for y, (sx, cols) in tub3_top.items():
        for i, c in enumerate(cols):
            px(img, sx + i, y, c)

    return img


def render_thick_millstone(img, cx, cy, rx, ry, thick_y, IB, tone_shift=0):
    w, h = img.size
    mask = set()
    front_inner = set()

    rx_in = rx - 0.95
    ry_in = ry - 0.95

    for y in range(h):
        for x in range(w):
            dx = x - cx
            in_front = (dx * dx) / (rx * rx) + ((y - cy) ** 2) / (ry * ry) <= 1.0
            in_back = (dx * dx) / (rx * rx) + ((y - (cy - thick_y)) ** 2) / (ry * ry) <= 1.0
            in_bridge = (abs(dx) <= rx) and ((cy - thick_y) <= y <= cy)
            if in_front or in_back or in_bridge:
                mask.add((x, y))
            if (dx * dx) / (rx_in * rx_in) + ((y - cy) ** 2) / (ry_in * ry_in) <= 1.0:
                front_inner.add((x, y))

    outline = set()
    rim_ridge = set()
    top_plane = set()
    grinding_face = set()

    for (x, y) in mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge:
            outline.add((x, y))
            px(img, x, y, IB[0])
        elif (x, y) in front_inner:
            if (x, y - 1) not in front_inner and y <= cy + 1:
                rim_ridge.add((x, y))
                if x <= cx - 1:
                    c_idx = 7 + tone_shift
                elif x <= cx + 4:
                    c_idx = 6 + tone_shift
                else:
                    c_idx = 5 + tone_shift
                px(img, x, y, IB[max(1, min(7, c_idx))])
            else:
                grinding_face.add((x, y))
                light_val = -0.65 * ((x - cx) / rx) - 0.55 * ((y - cy) / ry)
                if light_val > 0.35:
                    c_idx = 5 + tone_shift
                elif light_val > -0.22:
                    c_idx = 4 + tone_shift
                else:
                    c_idx = 3 + tone_shift
                # Subtle stone grain speckle
                if (x * 7 + y * 13) % 11 == 0:
                    c_idx -= 1
                px(img, x, y, IB[max(1, min(7, c_idx))])
        else:
            top_plane.add((x, y))
            rel_x = (x - cx) / rx
            if rel_x < -0.35:
                c_idx = 7 + tone_shift
            elif rel_x < 0.15:
                c_idx = 6 + tone_shift
            elif rel_x < 0.55:
                c_idx = 5 + tone_shift
            else:
                c_idx = 4 + tone_shift
            # Dressed stone edge cross-marks on thick top rim
            if int(round(x - cx)) % 4 == 0 and (y + int(x)) % 2 == 0:
                c_idx -= 1
            px(img, x, y, IB[max(1, min(7, c_idx))])

    return {
        "mask": mask,
        "outline": outline,
        "rim_ridge": rim_ridge,
        "top_plane": top_plane,
        "grinding_face": grinding_face,
    }


def draw_millstone_pair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    IB = PAL["ibushi"]
    WD = PAL["wood"]
    CD = PAL["cedar"]
    ST = PAL["steel"]
    IK = PAL["ink"]

    # 1. Ground contact shadow
    hline(draw, 6, 9, 30, IK[0])
    hline(draw, 10, 21, 30, IK[1])
    hline(draw, 22, 25, 30, IK[0])
    hline(draw, 2, 6, 31, IK[1])
    hline(draw, 25, 29, 31, IK[0])

    # 2. Back rail & receding side timbers of the cradle (3/4 top-down frame)
    hline(draw, 2, 28, 17, WD[0])
    for y in (18, 19):
        px(img, 1, y, WD[0])
        hline(draw, 2, 22, y, WD[5] if y == 18 else WD[4])
        hline(draw, 23, 28, y, WD[4] if y == 18 else WD[3])
        px(img, 29, y, WD[0])
    hline(draw, 5, 26, 20, WD[0])

    # Interior dark cradle slot
    draw.rectangle([5, 21, 26, 25], fill=WD[1])

    # Left receding side timber top plane (x=1..5, y=18..25)
    for y in range(18, 26):
        px(img, 1, y, WD[0])
        px(img, 2, y, WD[6])
        px(img, 3, y, WD[5])
        px(img, 4, y, WD[5] if y < 24 else WD[4])
        if y >= 20:
            px(img, 5, y, WD[0])

    # Right receding side timber top plane (x=26..30, y=18..25)
    for y in range(18, 26):
        if y >= 20:
            px(img, 26, y, WD[0])
        px(img, 27, y, WD[5])
        px(img, 28, y, WD[4])
        px(img, 29, y, WD[4] if y < 23 else WD[3])
        px(img, 30, y, WD[0])

    # 3. Larger Back Millstone (slightly deeper gray tone so front stone pops)
    back_stone = render_thick_millstone(
        img, cx=13.0, cy=13.8, rx=10.1, ry=8.8, thick_y=4.0, IB=IB, tone_shift=-1
    )
    bf = back_stone["grinding_face"]
    # Exposed radiating grooves on left face of back millstone
    back_grooves_dark = [
        (5, 14), (6, 14), (7, 14), (8, 14),
        (6, 10), (7, 11), (8, 11), (8, 12),
        (6, 18), (7, 17), (8, 17),
    ]
    back_grooves_lit = [
        (5, 13), (6, 13), (7, 13), (8, 13),
        (6, 11), (7, 12),
        (7, 18), (8, 18),
    ]
    for gx, gy in back_grooves_dark:
        if (gx, gy) in bf:
            px(img, gx, gy, IB[2])
    for gx, gy in back_grooves_lit:
        if (gx, gy) in bf:
            px(img, gx, gy, IB[5])

    # Back cedar chocks & center cradle divider rail between the two stones
    # Back-left chock
    hline(draw, 4, 5, 18, CD[0])
    px(img, 3, 19, CD[0])
    px(img, 4, 19, CD[6])
    px(img, 5, 19, CD[5])
    px(img, 6, 19, CD[0])
    px(img, 3, 20, CD[0])
    px(img, 4, 20, CD[5])
    px(img, 5, 20, CD[4])
    px(img, 6, 20, CD[0])
    hline(draw, 3, 6, 21, CD[0])

    # Back-right chock
    hline(draw, 23, 24, 17, CD[0])
    px(img, 22, 18, CD[0])
    px(img, 23, 18, CD[5])
    px(img, 24, 18, CD[4])
    px(img, 25, 18, CD[0])
    px(img, 22, 19, CD[0])
    px(img, 23, 19, CD[4])
    px(img, 24, 19, CD[3])
    px(img, 25, 19, CD[0])
    hline(draw, 22, 25, 20, CD[0])

    # Middle divider rail peeking left and right between stones
    hline(draw, 5, 9, 21, WD[0])
    hline(draw, 6, 9, 22, WD[4])
    hline(draw, 23, 26, 21, WD[0])
    hline(draw, 23, 25, 22, WD[3])

    # 4. Smaller Front Millstone (featured disc with square axle hole & broad grooves)
    front_stone = render_thick_millstone(
        img, cx=17.0, cy=17.5, rx=8.2, ry=7.6, thick_y=3.3, IB=IB, tone_shift=0
    )
    ff = front_stone["grinding_face"]

    def set_face_px(gx, gy, color):
        if (gx, gy) in ff:
            px(img, gx, gy, color)

    # 8 broad radiating grooves across front grinding face
    # North groove
    for gy in (12, 13, 14):
        set_face_px(17, gy, IB[2])
        set_face_px(18, gy, IB[3])
        set_face_px(16, gy, IB[7])
    # South groove
    for gy in (20, 21, 22, 23):
        set_face_px(17, gy, IB[1])
        set_face_px(16, gy, IB[2])
        set_face_px(18, gy, IB[6])
    # West groove
    for gx in (11, 12, 13, 14):
        set_face_px(gx, 17, IB[2])
        set_face_px(gx, 18, IB[3])
        set_face_px(gx, 16, IB[7])
    # East groove
    for gx in (20, 21, 22, 23):
        set_face_px(gx, 17, IB[1])
        set_face_px(gx, 16, IB[2])
        set_face_px(gx, 18, IB[5])
    # North-West broad diagonal groove
    for gx, gy in ((13, 13), (13, 14), (14, 14), (14, 15)):
        set_face_px(gx, gy, IB[2])
    for gx, gy in ((12, 14), (13, 15)):
        set_face_px(gx, gy, IB[7])
    # North-East broad diagonal groove
    for gx, gy in ((21, 13), (21, 14), (20, 14), (20, 15)):
        set_face_px(gx, gy, IB[2])
    for gx, gy in ((21, 15), (22, 14)):
        set_face_px(gx, gy, IB[6])
    # South-West broad diagonal groove
    for gx, gy in ((14, 20), (13, 20), (13, 21), (12, 21)):
        set_face_px(gx, gy, IB[2])
    for gx, gy in ((14, 21), (13, 22)):
        set_face_px(gx, gy, IB[6])
    # South-East broad diagonal groove
    for gx, gy in ((20, 20), (21, 20), (21, 21), (22, 21)):
        set_face_px(gx, gy, IB[1])
    for gx, gy in ((20, 21), (21, 22)):
        set_face_px(gx, gy, IB[5])

    # Crisp square axle hole in center of front millstone (x=15..19, y=15..19)
    # Beveled square collar around the 3x3 square opening
    hline(draw, 15, 19, 15, IB[2])
    vline(draw, 15, 16, 18, IB[2])
    vline(draw, 19, 16, 18, IB[6])
    hline(draw, 15, 19, 19, IB[7])
    px(img, 19, 19, IB[6])

    # 3x3 square hole interior showing 3/4 depth (dark upper void + lit lower inner shelf)
    hline(draw, 16, 18, 16, IB[0])
    px(img, 16, 17, IB[0])
    px(img, 17, 17, IB[1])
    px(img, 18, 17, IB[1])
    px(img, 16, 18, IB[3])
    px(img, 17, 18, IB[4])
    px(img, 18, 18, IB[4])

    # 5. Front cedar wedge chocks wedged tightly against the front stone
    # Front-left chock (x=6..11, y=21..25)
    hline(draw, 9, 10, 21, CD[0])
    for i, c in enumerate([CD[0], CD[0], CD[6], CD[6], CD[0]]):
        px(img, 7 + i, 22, c)
    for i, c in enumerate([CD[0], CD[6], CD[6], CD[5], CD[4], CD[0]]):
        px(img, 6 + i, 23, c)
    for i, c in enumerate([CD[0], CD[4], CD[4], CD[3], CD[3], CD[0]]):
        px(img, 6 + i, 24, c)
    hline(draw, 6, 11, 25, CD[0])

    # Front-right chock (x=23..28, y=21..25)
    hline(draw, 24, 25, 21, CD[0])
    for i, c in enumerate([CD[0], CD[5], CD[5], CD[0], CD[0]]):
        px(img, 23 + i, 22, c)
    for i, c in enumerate([CD[0], CD[4], CD[5], CD[5], CD[4], CD[0]]):
        px(img, 23 + i, 23, c)
    for i, c in enumerate([CD[0], CD[3], CD[3], CD[2], CD[2], CD[0]]):
        px(img, 23 + i, 24, c)
    hline(draw, 23, 28, 25, CD[0])

    # 6. Front heavy timber beam of the cradle (y=25..30)
    # Row 25: back edge of front beam & slot seam
    px(img, 1, 25, WD[0])
    hline(draw, 2, 5, 25, WD[5])
    hline(draw, 12, 13, 25, WD[4])
    hline(draw, 14, 20, 25, WD[0])  # stone tucked behind front beam
    hline(draw, 21, 22, 25, WD[4])
    px(img, 29, 25, WD[4])
    px(img, 30, 25, WD[0])

    # Row 26: sunlit top horizontal plane of front timber beam
    px(img, 1, 26, WD[0])
    hline(draw, 2, 12, 26, WD[6])
    px(img, 5, 26, WD[5])
    px(img, 9, 26, WD[5])
    hline(draw, 13, 14, 26, WD[4])
    hline(draw, 15, 19, 26, WD[3])  # ambient shadow under round belly of stone
    hline(draw, 20, 21, 26, WD[4])
    hline(draw, 22, 26, 26, WD[5])
    hline(draw, 27, 29, 26, WD[4])
    px(img, 30, 26, WD[0])

    # Row 27: upper row of front vertical face of front beam
    px(img, 1, 27, WD[0])
    px(img, 2, 27, WD[4])
    px(img, 3, 27, ST[4])  # left iron bolt
    px(img, 4, 27, ST[2])
    hline(draw, 5, 14, 27, WD[4])
    hline(draw, 6, 10, 27, WD[5])
    hline(draw, 15, 26, 27, WD[3])
    hline(draw, 18, 20, 27, WD[4])
    px(img, 27, 27, ST[3])  # right iron bolt
    px(img, 28, 27, ST[1])
    px(img, 29, 27, WD[2])
    px(img, 30, 27, WD[0])

    # Row 28: lower row of front vertical face of front beam
    px(img, 1, 28, WD[0])
    px(img, 2, 28, WD[3])
    px(img, 3, 28, ST[1])
    px(img, 4, 28, ST[0])
    hline(draw, 5, 13, 28, WD[3])
    hline(draw, 8, 11, 28, WD[2])
    hline(draw, 14, 26, 28, WD[2])
    hline(draw, 16, 17, 28, WD[3])
    px(img, 27, 28, ST[1])
    px(img, 28, 28, ST[0])
    px(img, 29, 28, WD[1])
    px(img, 30, 28, WD[0])

    # Row 29 & 30: notched corner block feet & raised center beam outline
    px(img, 1, 29, WD[0])
    px(img, 2, 29, WD[3])
    px(img, 3, 29, WD[3])
    px(img, 4, 29, WD[2])
    px(img, 5, 29, WD[2])
    px(img, 6, 29, WD[0])
    hline(draw, 7, 24, 29, WD[0])
    px(img, 25, 29, WD[0])
    px(img, 26, 29, WD[2])
    px(img, 27, 29, WD[2])
    px(img, 28, 29, WD[1])
    px(img, 29, 29, WD[1])
    px(img, 30, 29, WD[0])

    hline(draw, 2, 5, 30, WD[0])
    hline(draw, 26, 29, 30, WD[0])

    return img


def validate_image(sprite_id, img, expected_size):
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
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-salt-cone", (16, 16), draw_salt_cone()),
        ("fa-market-measuring-tubs", (32, 16), draw_measuring_tubs()),
        ("fa-market-millstone-pair", (32, 32), draw_millstone_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()