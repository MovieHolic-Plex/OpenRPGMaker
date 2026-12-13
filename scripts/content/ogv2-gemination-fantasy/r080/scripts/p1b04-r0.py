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


PALETTE = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PALETTE.values()
    for rgba in shades
}


def pal(ramp, idx):
    return PALETTE[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def is_col_boundary(bounds, x, y, open_right_x=None, open_y_range=None):
    yt, yb = bounds[x]
    if y == yt or y == yb:
        return True
    if x - 1 not in bounds or y < bounds[x - 1][0] or y > bounds[x - 1][1]:
        return True
    if x == open_right_x and open_y_range is not None:
        if open_y_range[0] <= y <= open_y_range[1]:
            return False
    if x + 1 not in bounds or y < bounds[x + 1][0] or y > bounds[x + 1][1]:
        return True
    return False


def draw_giants_collapsed_goblet():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    B0 = pal("yellow", 0)
    B1 = pal("yellow", 1)
    B2 = pal("yellow", 2)
    B3 = pal("yellow", 3)
    B4 = pal("yellow", 4)
    B5 = pal("yellow", 5)
    BT1 = pal("straw", 1)
    BT2 = pal("straw", 2)
    VOID = pal("darkwood", 1)
    S0 = pal("asphalt", 0)
    S1 = pal("asphalt", 1)

    # 1. Soft opaque ground contact shadow
    draw.rectangle([3, 14, 18, 14], fill=S0)
    draw.rectangle([6, 15, 15, 15], fill=S1)
    px(img, 2, 13, S1)
    px(img, 19, 13, S1)
    draw.rectangle([19, 11, 23, 12], fill=S0)
    draw.rectangle([20, 13, 23, 13], fill=S1)
    draw.rectangle([24, 14, 29, 14], fill=S0)
    draw.rectangle([25, 15, 29, 15], fill=S1)
    px(img, 30, 13, S1)

    # 2. Crushed sideways oval bowl (x=1..19)
    bowl_bounds = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (2, 13),
        6: (1, 14),
        7: (1, 14),
        8: (1, 14),
        9: (2, 14),
        10: (2, 14),
        11: (2, 14),
        12: (2, 14),
        13: (1, 14),
        14: (2, 13),
        15: (2, 13),
        16: (3, 12),
        17: (4, 12),
        18: (5, 11),
        19: (5, 11),
    }

    for x, (yt, yb) in bowl_bounds.items():
        for y in range(yt, yb + 1):
            if is_col_boundary(bowl_bounds, x, y, open_right_x=19, open_y_range=(6, 10)):
                px(img, x, y, B0)
            else:
                # Base fill across top plane (y <= 8) vs folded front wall (y >= 9)
                if y <= yt + 1:
                    c = B4 if x in (6, 7, 8, 13, 14) else B3
                elif y <= 4:
                    c = B3
                elif y == 5:
                    c = B1 if x <= 10 else (BT1 if x <= 13 else B2)
                elif y == 6:
                    c = BT1 if x <= 7 else (BT2 if x <= 11 else B2)
                elif y == 7:
                    c = B2 if x in (5, 6, 15, 16) else B3
                elif y == 8:
                    # Sharp folded front ridge catching top-left light
                    c = B4 if 7 <= x <= 12 else B3
                elif y == 9:
                    c = B3 if 6 <= x <= 9 else B2
                elif y == 10:
                    c = B2 if x <= 11 else B1
                elif y == 11:
                    c = B1 if x <= 14 else BT1
                else:
                    c = BT1 if x <= 13 else B1
                px(img, x, y, c)

    # Specular glint on upper-left shoulder
    px(img, 7, 2, B5)

    # Deep crushed fold crease and crumpled dent on the flattened bowl top plane
    hline(img, 9, 12, 4, B0)
    px(img, 7, 4, B1)
    px(img, 8, 4, B1)
    px(img, 13, 4, B1)
    px(img, 14, 4, B1)
    px(img, 11, 6, B1)
    px(img, 12, 6, B1)
    px(img, 12, 7, B1)
    px(img, 13, 7, BT2)

    # Decorative chased giant's rim band & rivets following the crushed curve
    vline(img, 5, 4, 11, B2)
    px(img, 5, 4, B3)
    px(img, 5, 8, B3)
    px(img, 5, 10, B1)
    px(img, 5, 11, B1)
    vline(img, 6, 5, 7, B1)
    vline(img, 6, 9, 12, B1)
    px(img, 8, 10, B3)
    px(img, 8, 11, B1)
    px(img, 11, 10, B3)
    px(img, 11, 11, B1)
    px(img, 14, 9, B3)
    px(img, 14, 10, B1)

    # Fluted calyx ribs tapering into stem
    px(img, 16, 5, B3)
    px(img, 16, 6, B4)
    px(img, 16, 7, B2)
    px(img, 16, 8, B3)
    px(img, 16, 9, B1)
    px(img, 16, 10, B2)
    px(img, 16, 11, B1)
    px(img, 17, 5, B3)
    px(img, 17, 6, B3)
    px(img, 17, 7, B1)
    px(img, 17, 8, B3)
    px(img, 17, 9, B1)
    px(img, 17, 10, B1)
    px(img, 18, 6, B4)
    px(img, 18, 7, B3)
    px(img, 18, 8, B2)
    px(img, 18, 9, B1)
    px(img, 18, 10, B1)
    px(img, 19, 6, B0)
    px(img, 19, 7, B4)
    px(img, 19, 8, B3)
    px(img, 19, 9, B1)
    px(img, 19, 10, B0)

    # Folded/pinched oval mouth opening on the left (x=2..4, y=3..12)
    px(img, 3, 3, B4)
    px(img, 4, 3, B4)
    px(img, 2, 4, B3)
    px(img, 3, 4, B4)
    px(img, 4, 4, B3)
    px(img, 2, 5, B3)
    px(img, 3, 5, B3)
    px(img, 4, 5, B2)
    px(img, 2, 6, B2)
    px(img, 3, 6, B2)
    px(img, 4, 6, B1)
    # Narrow pinched dark hollow inside the crushed rim
    px(img, 2, 7, B0)
    px(img, 3, 7, VOID)
    px(img, 4, 7, B0)
    px(img, 2, 8, VOID)
    px(img, 3, 8, VOID)
    px(img, 4, 8, B0)
    px(img, 2, 9, B0)
    px(img, 3, 9, B0)
    px(img, 4, 9, B1)
    # Lower rolled bronze lip
    px(img, 2, 10, B2)
    px(img, 3, 10, B3)
    px(img, 4, 10, B2)
    px(img, 2, 11, B1)
    px(img, 3, 11, B2)
    px(img, 4, 11, B1)
    px(img, 3, 12, B1)
    px(img, 4, 12, B1)

    # 3. Broad circular foot tilted on edge at the right (x=23..30, y=2..14)
    foot_bounds = {
        23: (6, 10),
        24: (4, 12),
        25: (2, 14),
        26: (2, 14),
        27: (2, 14),
        28: (2, 14),
        29: (3, 13),
        30: (5, 11),
    }

    for x, (yt, yb) in foot_bounds.items():
        for y in range(yt, yb + 1):
            if is_col_boundary(foot_bounds, x, y):
                px(img, x, y, B0)
            else:
                if y <= 4:
                    c = B4 if x <= 27 else B3
                elif y <= 7:
                    c = B3 if x <= 27 else B2
                elif y <= 10:
                    c = B2 if x <= 27 else B1
                else:
                    c = B1 if x <= 26 else BT1
                px(img, x, y, c)

    # Foot rim specular & inner stepped ring detail
    px(img, 26, 3, B5)
    px(img, 24, 5, B4)
    px(img, 28, 5, B1)
    vline(img, 28, 6, 11, B1)
    vline(img, 29, 6, 10, B2)
    px(img, 27, 12, B0)
    px(img, 26, 13, BT1)
    px(img, 27, 13, BT1)

    # 4. Short stem, central knop, and conical hub plugging into center of foot
    for x in range(19, 25):
        px(img, x, 6, B0)
        px(img, x, 7, B4)
        px(img, x, 8, B3)
        px(img, x, 9, B1)
        px(img, x, 10, B0)

    # Central knop collar (x=21..22, y=5..11)
    hline(img, 21, 22, 5, B0)
    px(img, 21, 6, B5)
    px(img, 22, 6, B4)
    px(img, 21, 7, B4)
    px(img, 22, 7, B3)
    px(img, 21, 8, B3)
    px(img, 22, 8, B2)
    px(img, 21, 9, B2)
    px(img, 22, 9, B1)
    px(img, 21, 10, B1)
    px(img, 22, 10, B1)
    hline(img, 21, 22, 11, B0)

    # Conical center hub on circular foot (x=25..27, y=6..10)
    px(img, 25, 6, B3)
    px(img, 26, 6, B2)
    px(img, 25, 7, B4)
    px(img, 26, 7, B3)
    px(img, 27, 7, B2)
    px(img, 25, 8, B3)
    px(img, 26, 8, B3)
    px(img, 27, 8, B2)
    px(img, 25, 9, B1)
    px(img, 26, 9, B1)
    px(img, 27, 9, B1)
    px(img, 25, 10, B0)
    px(img, 26, 10, B0)

    return img


def draw_cave_porters_shoulder_pad():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    L0 = pal("brick", 0)
    L1 = pal("brick", 1)
    L2 = pal("brick", 2)
    L3 = pal("brick", 3)
    L4 = pal("brick", 4)
    L5 = pal("brick", 5)
    L6 = pal("brick", 6)

    H1 = pal("cha", 1)
    H2 = pal("cha", 2)
    H3 = pal("cha", 3)
    H4 = pal("cha", 4)
    H5 = pal("cha", 5)

    ST0 = pal("cha", 0)
    ST1 = pal("cha", 2)
    ST2 = pal("cha", 4)
    ST3 = pal("cha", 5)
    ST4 = pal("cha", 6)
    ST5 = pal("cha", 7)

    M0 = pal("steel", 1)
    M1 = pal("steel", 4)
    M2 = pal("steel", 6)

    S0 = pal("asphalt", 0)
    S1 = pal("asphalt", 1)

    # 1. Soft ground contact shadow
    draw.rectangle([3, 13, 10, 13], fill=S0)
    draw.rectangle([4, 14, 11, 14], fill=S1)
    draw.rectangle([10, 14, 21, 14], fill=S0)
    draw.rectangle([7, 15, 24, 15], fill=S1)
    draw.rectangle([21, 13, 28, 13], fill=S0)
    draw.rectangle([20, 14, 27, 14], fill=S1)

    # 2. Thick russet leather shoulder pad lying underside up (x=1..30)
    # Each entry: x -> (y_top, y_rim, y_bot)
    pad_spec = {
        1: (6, 7, 9),
        2: (4, 7, 11),
        3: (2, 7, 12),
        4: (1, 7, 12),
        5: (1, 7, 12),
        6: (1, 7, 12),
        7: (1, 8, 12),
        8: (2, 8, 13),
        9: (3, 8, 13),
        10: (3, 8, 13),
        11: (4, 9, 13),
        12: (4, 9, 13),
        13: (4, 9, 13),
        14: (4, 9, 13),
        15: (4, 9, 13),
        16: (4, 9, 13),
        17: (4, 9, 13),
        18: (4, 9, 13),
        19: (4, 9, 13),
        20: (4, 9, 13),
        21: (3, 8, 13),
        22: (3, 8, 13),
        23: (2, 8, 13),
        24: (1, 8, 12),
        25: (1, 7, 12),
        26: (1, 7, 12),
        27: (1, 7, 12),
        28: (2, 7, 12),
        29: (4, 7, 11),
        30: (6, 7, 9),
    }
    pad_bounds = {x: (v[0], v[2]) for x, v in pad_spec.items()}

    for x, (yt, yrim, yb) in pad_spec.items():
        for y in range(yt, yb + 1):
            if is_col_boundary(pad_bounds, x, y):
                px(img, x, y, L0)
            elif y < yrim:
                # Top plane: raised bolsters on left/right + deep saddle hollow in center
                if x <= 6:
                    if y <= 3:
                        c = L6 if (x, y) in ((4, 2), (5, 2), (3, 3)) else L5
                    elif y <= 5:
                        c = L5 if x <= 4 else L4
                    else:
                        c = L4
                elif x == 7:
                    if y == 2:
                        c = L4
                    elif y <= 4:
                        c = L3
                    else:
                        c = H1
                elif 8 <= x <= 23:
                    if y == yt + 1:
                        # Stitched back welt rim dipping into the saddle
                        c = L3 if x <= 15 else L4
                    else:
                        # Concave saddle hollow: dark on left inner wall, lit on right inner wall
                        if x <= 10:
                            c = H1
                        elif x <= 12:
                            c = H2
                        elif x <= 15:
                            c = H3
                        elif x <= 17:
                            c = L3
                        elif x <= 19:
                            c = H4
                        elif x <= 21:
                            c = L4
                        else:
                            c = H5 if y >= 5 else L5
                else:
                    # Right raised bolster
                    if x in (24, 25):
                        c = L6 if (x, y) == (25, 2) else L5
                    elif x == 26:
                        c = L4 if y <= 4 else L3
                    elif x == 27:
                        c = L3
                    elif x == 28:
                        c = L2
                    else:
                        c = L1
                px(img, x, y, c)
            elif y == yrim:
                # Rolled front edge ridge
                if x <= 6:
                    c = L5
                elif x <= 14:
                    c = L4
                elif x <= 20:
                    c = L3
                elif x <= 24:
                    c = L4
                elif x <= 26:
                    c = L3
                else:
                    c = L2
                px(img, x, y, c)
            else:
                # Thick vertical russet leather front face
                dy = y - yrim
                if x <= 16:
                    c = L3 if dy == 1 else (L2 if dy == 2 else L1)
                else:
                    c = L2 if dy == 1 else L1
                px(img, x, y, c)

    # Quilted underside padding stitches inside the saddle hollow + welt stitch marks
    px(img, 13, 6, H1)
    px(img, 14, 7, H1)
    px(img, 16, 6, H2)
    px(img, 17, 7, H2)
    px(img, 4, 7, ST4)
    px(img, 13, 9, ST4)
    px(img, 17, 9, ST4)
    px(img, 26, 7, ST4)
    px(img, 5, 8, L4)
    px(img, 15, 10, L3)
    px(img, 26, 9, L1)

    # 3. Two broad straps folded over the front edge (x=7..11 and x=19..23)
    for sx, is_left in ((7, True), (19, False)):
        # Anchored inside the underside hollow (y=6..7)
        hline(img, sx + 1, sx + 3, 6, ST0)
        px(img, sx, 7, ST0)
        px(img, sx + 1, 7, ST2)
        px(img, sx + 2, 7, ST3)
        px(img, sx + 3, 7, ST1)
        px(img, sx + 4, 7, ST0)

        # Rounded fold crest wrapping up and over the front edge (y=8..9)
        px(img, sx, 8, ST0)
        px(img, sx + 1, 8, ST5 if is_left else ST4)
        px(img, sx + 2, 8, ST4)
        px(img, sx + 3, 8, ST3)
        px(img, sx + 4, 8, ST0)

        px(img, sx, 9, ST0)
        px(img, sx + 1, 9, ST4)
        px(img, sx + 2, 9, ST4 if is_left else ST3)
        px(img, sx + 3, 9, ST3 if is_left else ST2)
        px(img, sx + 4, 9, ST0)

        # Hanging vertically down across the thick front leather face (y=10..13)
        px(img, sx, 10, ST0)
        px(img, sx + 1, 10, ST3)
        px(img, sx + 2, 10, ST3)
        px(img, sx + 3, 10, ST2)
        px(img, sx + 4, 10, ST0)

        px(img, sx, 11, ST0)
        px(img, sx + 1, 11, ST3)
        px(img, sx + 2, 11, M2 if is_left else M1)
        px(img, sx + 3, 11, ST2)
        px(img, sx + 4, 11, ST0)

        px(img, sx, 12, ST0)
        px(img, sx + 1, 12, ST2)
        px(img, sx + 2, 12, M0)
        px(img, sx + 3, 12, ST1)
        px(img, sx + 4, 12, ST0)

        px(img, sx, 13, ST0)
        px(img, sx + 1, 13, ST2)
        px(img, sx + 2, 13, ST1)
        px(img, sx + 3, 13, ST1)
        px(img, sx + 4, 13, ST0)

        # Rounded strap tip overhanging onto ground (y=14)
        hline(img, sx + 1, sx + 3, 14, ST0)

        # Cast shadow on pad's front face right next to folded strap
        px(img, sx + 5, 9, L0)
        px(img, sx + 5, 10, L1)
        px(img, sx + 5, 11, L1)
        px(img, sx + 5, 12, L0)

    return img


def make_tilted_brim_mask(w, h, cx, cy, rx, ry, angle_deg, lip_dy=1.0):
    rad = math.radians(angle_deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    mask = set()
    top_deck = set()
    for y in range(h):
        for x in range(w):
            # Top oval plane
            dx0 = x - cx
            dy0 = y - cy
            ux0 = dx0 * ca + dy0 * sa
            uy0 = -dx0 * sa + dy0 * ca
            in_top = (ux0 / rx) ** 2 + (uy0 / ry) ** 2 <= 1.0

            # Rolled lower rim thickness
            dx1 = x - cx
            dy1 = y - (cy + lip_dy)
            ux1 = dx1 * ca + dy1 * sa
            uy1 = -dx1 * sa + dy1 * ca
            in_bot = (ux1 / rx) ** 2 + (uy1 / ry) ** 2 <= 1.0

            if in_top or in_bot:
                mask.add((x, y))
            if in_top:
                top_deck.add((x, y))
    return mask, top_deck


def mask_boundary(mask):
    bnd = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            bnd.add((x, y))
    return bnd


def draw_miners_candle_helmet_stack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    I0 = pal("kuro", 0)
    I1 = pal("kuro", 1)
    I2 = pal("kuro", 2)
    I3 = pal("kuro", 3)
    I4 = pal("kuro", 4)
    I5 = pal("kuro", 5)
    I6 = pal("kuro", 6)
    I7 = pal("steel", 6)

    ST0 = pal("straw", 0)
    ST1 = pal("straw", 1)
    ST2 = pal("straw", 2)
    ST3 = pal("straw", 3)
    Y3 = pal("yellow", 3)
    Y4 = pal("yellow", 4)

    C0 = pal("cream", 0)
    C2 = pal("cream", 2)
    C3 = pal("cream", 3)
    C4 = pal("cream", 4)
    C5 = pal("cream", 5)
    C6 = pal("cream", 6)
    WICK = pal("wood", 0)

    S0 = pal("kuro", 0)
    S1 = pal("asphalt", 0)
    S2 = pal("asphalt", 1)

    # 1. Soft ground contact shadow under the stack (y=24..30)
    for y in range(23, 31):
        for x in range(2, 30):
            d = ((x - 14.5) / 12.6) ** 2 + ((y - 27.0) / 3.4) ** 2
            if d <= 0.62:
                px(img, x, y, S0)
            elif d <= 1.0:
                px(img, x, y, S1 if y <= 29 else S2)

    # 2. Helmet #3 (Bottom grounded iron miner's hat)
    m3, _ = make_tilted_brim_mask(w, h, 14.0, 23.3, 12.0, 5.0, 0.0, lip_dy=1.1)
    b3 = mask_boundary(m3)
    for x, y in m3:
        if (x, y) in b3:
            px(img, x, y, I0)
        else:
            near_rim = (
                (x - 1, y) in b3
                or (x + 1, y) in b3
                or (x, y + 1) in b3
            )
            if near_rim and y >= 22:
                if x <= 9:
                    c = I6 if 4 <= x <= 7 else I5
                elif x <= 16:
                    c = I4
                elif x <= 21:
                    c = I3
                else:
                    c = I2
            else:
                if x <= 8 and y <= 25:
                    c = I4 if x <= 5 else I3
                elif y >= 26:
                    c = I3 if x <= 14 else I2
                else:
                    c = I1
            px(img, x, y, c)

    # Hint of Helmet #3's left crown base curving up under the stack
    for y in range(19, 23):
        for x in range(6, 11):
            if (x, y) in m3 and (x, y) not in b3:
                px(img, x, y, I3 if x <= 8 else I2)

    # Cast shadow from Helmet #2 onto Helmet #3
    sh2, _ = make_tilted_brim_mask(w, h, 17.4, 20.6, 11.8, 4.8, 12.0, lip_dy=0.8)
    for x, y in sh2:
        if (x, y) in m3 and (x, y) not in b3:
            px(img, x, y, I0 if y <= 25 else I1)

    # 3. Helmet #2 (Middle/lower helmet with brim knocked sideways at the front)
    m2, _ = make_tilted_brim_mask(w, h, 17.6, 18.8, 12.2, 4.8, 12.0, lip_dy=1.1)
    b2 = mask_boundary(m2)
    for x, y in m2:
        if (x, y) in b2:
            px(img, x, y, I0)
        else:
            near_rim = (
                (x - 1, y) in b2
                or (x + 1, y) in b2
                or (x, y + 1) in b2
                or (x, y - 1) in b2
            )
            if near_rim and (y >= 19 or x >= 26):
                if x <= 13:
                    c = I5
                elif x <= 18:
                    c = I5 if y >= 22 else I4
                elif x <= 24:
                    c = I4 if x <= 21 else I3
                else:
                    c = I4 if y <= 20 else I2
            else:
                if x >= 24 and y <= 21:
                    c = I3
                elif y >= 21:
                    c = I3 if x <= 17 else I2
                else:
                    c = I1
            px(img, x, y, c)

    # Knocked-sideways front rivet tab on Helmet #2's askew front-right brim
    px(img, 20, 23, I6)
    px(img, 21, 23, I3)

    # Helmet #2's askew iron crown wall peeking out between Brim #1 and Brim #2
    for y in range(15, 22):
        for x in range(10, 26):
            d_crown = ((x - 17.4) / 8.0) ** 2 + ((y - 17.8) / 3.4) ** 2
            if d_crown <= 1.0:
                if x == 25 or d_crown > 0.86 and x >= 23:
                    px(img, x, y, I0)
                elif x <= 15:
                    px(img, x, y, I3)
                elif x <= 20:
                    px(img, x, y, I2)
                else:
                    px(img, x, y, I1)

    # Cast shadow right under Helmet #1's brim onto Helmet #2
    sh1, _ = make_tilted_brim_mask(w, h, 14.2, 14.9, 12.0, 5.0, 0.0, lip_dy=0.9)
    for x, y in sh1:
        if (x, y) in m2 and (x, y) not in b2:
            px(img, x, y, I0 if y <= 19 else I1)

    # 4. Helmet #1 (Top iron helmet: full 3/4 oval brim + rounded dome)
    m1, _ = make_tilted_brim_mask(w, h, 14.0, 13.4, 12.0, 5.0, 0.0, lip_dy=1.0)
    b1 = mask_boundary(m1)
    for x, y in m1:
        if (x, y) in b1:
            px(img, x, y, I0)
        else:
            near_rim = (
                (x - 1, y) in b1
                or (x + 1, y) in b1
                or (x, y + 1) in b1
                or (x, y - 1) in b1
            )
            if near_rim:
                if x <= 12 and y >= 13:
                    c = I6
                elif x <= 9 and y < 13:
                    c = I5
                elif x <= 17 and y >= 16:
                    c = I5 if x <= 15 else I4
                elif x <= 22:
                    c = I3
                else:
                    c = I2
            else:
                if x <= 10:
                    c = I5 if y <= 13 else I4
                elif x <= 17:
                    c = I4 if x <= 14 else I3
                else:
                    c = I1 if y <= 14 else I2
            px(img, x, y, c)

    # Rolled front-left iron gleam on top brim
    px(img, 5, 15, I7)
    px(img, 6, 16, I7)

    # Top helmet iron dome (x=6..22, y=2..15)
    dome_mask = set()
    for y in range(2, 16):
        for x in range(6, 23):
            if y <= 12:
                d = ((x - 14.0) / 8.2) ** 2 + ((y - 12.0) / 10.0) ** 2
            else:
                d = ((x - 14.0) / 8.2) ** 2 + ((y - 12.0) / 3.2) ** 2
            if d <= 1.0:
                dome_mask.add((x, y))

    dome_bnd = mask_boundary(dome_mask)
    for x, y in dome_mask:
        if (x, y) in dome_bnd:
            # Outer sky silhouette gets I0; inner seam on brim gets dark forged crease
            on_sky = (
                (x - 1, y) not in m1
                or (x + 1, y) not in m1
                or (x, y - 1) not in m1
            )
            if on_sky:
                px(img, x, y, I0)
            else:
                px(img, x, y, I0 if x >= 17 else I1)
        else:
            nx = (x - 14.0) / 8.2
            ny = (y - 11.5) / 9.5
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
            dot = -0.62 * nx - 0.62 * ny + 0.48 * nz
            if dot > 0.66:
                c = I6
            elif dot > 0.46:
                c = I5
            elif dot > 0.24:
                c = I4
            elif dot > 0.02:
                c = I3
            elif dot > -0.22:
                c = I2
            else:
                c = I1
            px(img, x, y, c)

    # Hammered iron specular highlight & crown rivets on top dome
    px(img, 9, 5, I7)
    px(img, 10, 5, I7)
    px(img, 9, 6, I7)
    px(img, 8, 13, I6)
    px(img, 10, 14, I5)
    px(img, 18, 14, I4)
    px(img, 20, 13, I3)

    # Cast shadow of dome & wax socket onto right-front of top brim
    for y in range(11, 15):
        for x in range(21, 24):
            if (x, y) in m1 and (x, y) not in b1 and (x, y) not in dome_mask:
                px(img, x, y, I1)

    # 5. Broad wax socket mounted on the front-top of the top dome (x=10..18, y=4..14)
    # Riveted side mounting tabs
    px(img, 10, 11, ST0)
    px(img, 10, 12, ST3)
    px(img, 10, 13, ST0)
    px(img, 18, 11, ST0)
    px(img, 18, 12, ST1)
    px(img, 18, 13, ST0)

    # Cylindrical socket cup walls (x=11..17, y=8..13)
    vline(img, 11, 6, 12, ST0)
    vline(img, 17, 6, 12, ST0)
    for y in range(8, 13):
        px(img, 12, y, Y3)
        px(img, 13, y, ST3)
        px(img, 14, y, ST2)
        px(img, 15, y, ST2)
        px(img, 16, y, ST1)
    hline(img, 12, 16, 13, ST0)
    px(img, 13, 14, ST0)
    px(img, 14, 14, ST0)
    px(img, 15, 14, ST0)
    px(img, 16, 14, I0)
    px(img, 17, 13, I0)

    # Broad 3/4 oval socket mouth filled with tallow/beeswax mound & charred wick
    hline(img, 13, 15, 4, C0)
    px(img, 12, 5, ST0)
    px(img, 13, 5, C5)
    px(img, 14, 5, C5)
    px(img, 15, 5, C4)
    px(img, 16, 5, ST0)

    px(img, 12, 6, C6)
    px(img, 13, 6, C5)
    px(img, 14, 6, WICK)
    px(img, 15, 6, C3)
    px(img, 16, 6, C4)

    px(img, 12, 7, C5)
    px(img, 13, 7, C4)
    px(img, 14, 7, C4)
    px(img, 15, 7, C5)
    px(img, 16, 7, C3)

    # Front socket rim lip + thick solidified wax drips spilling down
    px(img, 12, 8, Y4)
    px(img, 13, 8, C5)
    px(img, 14, 8, C4)
    px(img, 15, 8, ST3)
    px(img, 16, 8, C3)

    px(img, 13, 9, C5)
    px(img, 14, 9, C3)
    px(img, 13, 10, C4)
    px(img, 13, 11, C2)
    px(img, 16, 9, C2)

    # Cooled pale wax droplet fallen onto the front iron brim
    px(img, 13, 16, C5)
    px(img, 14, 16, C2)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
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
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-collapsed-goblet", (32, 16), draw_giants_collapsed_goblet()),
        ("fa-cave-porters-shoulder-pad", (32, 16), draw_cave_porters_shoulder_pad()),
        ("fa-miners-candle-helmet-stack", (32, 32), draw_miners_candle_helmet_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()