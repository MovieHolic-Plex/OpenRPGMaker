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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def C(ramp, idx):
    return PAL[ramp][idx]


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, color)


def draw_flower_press():
    """Draw fa-strawberry-flower-press at exact 32x16 px in strict 3/4 top-down view."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow
    hline(img, 6, 25, 15, C("asphalt", 0))
    put(img, 5, 15, C("asphalt", 1))
    put(img, 26, 15, C("asphalt", 1))
    put(img, 4, 14, C("asphalt", 1))
    put(img, 5, 14, C("asphalt", 0))
    put(img, 26, 14, C("asphalt", 0))
    put(img, 27, 14, C("asphalt", 1))

    # 2. Bottom wooden board (front face y=12..13, bottom outline y=14)
    hline(img, 6, 25, 14, C("wood", 0))
    # Lower front face of bottom plate (y=13)
    put(img, 5, 13, C("wood", 0))
    hline(img, 6, 13, 13, C("wood", 3))
    hline(img, 14, 21, 13, C("wood", 2))
    hline(img, 22, 25, 13, C("wood", 1))
    put(img, 26, 13, C("wood", 0))
    # Upper front rim of bottom plate (y=12)
    put(img, 5, 12, C("wood", 1))
    hline(img, 6, 11, 12, C("cedar", 4))
    hline(img, 12, 17, 12, C("cedar", 3))
    hline(img, 18, 22, 12, C("wood", 4))
    hline(img, 23, 25, 12, C("wood", 3))
    put(img, 26, 12, C("wood", 0))

    # 3. Pressed sandwich gap (blotting paper & corner bolt shafts at y=10..11)
    hline(img, 6, 25, 10, C("wood", 1))
    hline(img, 6, 25, 11, C("wood", 1))
    # Blotting paper layers visible between the wooden boards
    hline(img, 9, 15, 10, C("cream", 3))
    hline(img, 16, 21, 10, C("cream", 2))
    hline(img, 9, 15, 11, C("cream", 4))
    hline(img, 16, 21, 11, C("cream", 3))

    # Corner clamping screw shafts passing between top and bottom boards
    for sy in (10, 11):
        put(img, 7, sy, C("steel", 2))
        put(img, 8, sy, C("steel", 5))
        put(img, 9, sy, C("steel", 1))
        put(img, 22, sy, C("steel", 2))
        put(img, 23, sy, C("steel", 4))
        put(img, 24, sy, C("steel", 0))

    # 4. Top wooden board (3/4 top plane y=2..7, front thickness y=8..9)
    hline(img, 6, 25, 2, C("wood", 1))
    for y in range(3, 8):
        put(img, 5, y, C("wood", 1))
        put(img, 26, y, C("wood", 0))
        hline(img, 6, 20, y, C("cedar", 5))
        hline(img, 21, 25, y, C("cedar", 4))

    # Top-left light highlights and subtle wood plank grain on top plane
    hline(img, 6, 18, 3, C("cedar", 6))
    for y in range(3, 7):
        put(img, 6, y, C("cedar", 6))
    # Plank seam at y=5 and subtle wood grain streaks
    hline(img, 6, 25, 5, C("cedar", 3))
    hline(img, 11, 18, 6, C("cedar", 6))
    hline(img, 12, 15, 4, C("cedar", 4))
    hline(img, 16, 20, 7, C("cedar", 4))
    hline(img, 10, 14, 7, C("cedar", 6))

    # Top board front face (y=8..9)
    put(img, 5, 8, C("wood", 1))
    hline(img, 6, 13, 8, C("cedar", 4))
    hline(img, 14, 20, 8, C("wood", 5))
    hline(img, 21, 25, 8, C("wood", 4))
    put(img, 26, 8, C("wood", 0))

    put(img, 5, 9, C("wood", 0))
    hline(img, 6, 13, 9, C("wood", 3))
    hline(img, 14, 20, 9, C("wood", 2))
    hline(img, 21, 25, 9, C("wood", 1))
    put(img, 26, 9, C("wood", 0))

    # 5. Four corner screws & brass wing nuts
    def draw_wing_nut(cx, cy, is_back=False):
        if is_back:
            put(img, cx - 1, cy - 2, C("yellow", 0))
            put(img, cx, cy - 2, C("steel", 1))
            put(img, cx + 1, cy - 2, C("yellow", 0))
        # Upturned wing tips + steel screw thread tip
        put(img, cx - 2, cy - 1, C("yellow", 1))
        put(img, cx - 1, cy - 1, C("yellow", 5))
        put(img, cx, cy - 1, C("steel", 6))
        put(img, cx + 1, cy - 1, C("yellow", 4))
        put(img, cx + 2, cy - 1, C("yellow", 0))
        # Main wing nut body
        put(img, cx - 2, cy, C("yellow", 0))
        put(img, cx - 1, cy, C("yellow", 4))
        put(img, cx, cy, C("yellow", 2))
        put(img, cx + 1, cy, C("yellow", 3))
        put(img, cx + 2, cy, C("yellow", 0))
        # Steel washer base on board
        put(img, cx - 1, cy + 1, C("steel", 1))
        put(img, cx, cy + 1, C("steel", 4))
        put(img, cx + 1, cy + 1, C("steel", 0))

    draw_wing_nut(8, 2, is_back=True)
    draw_wing_nut(23, 2, is_back=True)
    draw_wing_nut(8, 6, is_back=False)
    draw_wing_nut(23, 6, is_back=False)

    # 6. Protruding green strawberry leaves & white blossoms peeking between boards
    # Left side leaves (x=1..5, y=7..12)
    left_leaves = [
        (2, 7, 0), (3, 7, 0), (4, 7, 1),
        (1, 8, 0), (2, 8, 5), (3, 8, 6), (4, 8, 4),
        (1, 9, 0), (2, 9, 4), (3, 9, 5),
        (2, 10, 0), (3, 10, 3),
        (2, 11, 0), (3, 11, 4), (4, 11, 2),
        (3, 12, 0), (4, 12, 0),
    ]
    for lx, ly, sh in left_leaves:
        put(img, lx, ly, C("foliage", sh))

    # Left white strawberry blossom centered at (5, 10)
    put(img, 4, 9, C("white", 5))
    put(img, 5, 9, C("white", 6))
    put(img, 4, 10, C("white", 6))
    put(img, 5, 10, C("yellow", 4))
    put(img, 6, 10, C("white", 5))
    put(img, 5, 11, C("white", 4))
    put(img, 6, 11, C("white", 3))

    # Front-middle leaves peeking from the gap (x=9..21, y=10..12)
    front_leaves = [
        (10, 10, 4), (11, 10, 5), (9, 11, 2), (10, 11, 5), (10, 12, 0), (11, 12, 3),
        (14, 10, 4), (15, 10, 5), (16, 10, 3), (14, 11, 3), (15, 11, 5), (16, 11, 4),
        (17, 11, 3), (15, 12, 0), (16, 12, 2),
        (20, 10, 4), (21, 10, 2), (20, 11, 3), (21, 11, 1),
    ]
    for lx, ly, sh in front_leaves:
        put(img, lx, ly, C("foliage", sh))

    # Front-left white strawberry blossom centered at (12, 11)
    put(img, 12, 10, C("white", 6))
    put(img, 13, 10, C("white", 5))
    put(img, 11, 11, C("white", 6))
    put(img, 12, 11, C("yellow", 4))
    put(img, 13, 11, C("white", 5))
    put(img, 12, 12, C("white", 4))
    put(img, 13, 12, C("white", 3))
    put(img, 12, 13, C("white", 0))

    # Front-right white strawberry blossom centered at (19, 11)
    put(img, 18, 10, C("white", 5))
    put(img, 19, 10, C("white", 6))
    put(img, 18, 11, C("white", 6))
    put(img, 19, 11, C("yellow", 4))
    put(img, 20, 11, C("white", 4))
    put(img, 18, 12, C("white", 3))
    put(img, 19, 12, C("white", 4))
    put(img, 19, 13, C("white", 0))

    # Right side leaves (x=26..30, y=7..12)
    right_leaves = [
        (27, 7, 0), (28, 7, 0),
        (27, 8, 4), (28, 8, 5), (29, 8, 0),
        (28, 9, 4), (29, 9, 3), (30, 9, 0),
        (29, 10, 2), (30, 10, 0),
        (28, 11, 3), (29, 11, 0),
        (27, 12, 0), (28, 12, 0),
    ]
    for lx, ly, sh in right_leaves:
        put(img, lx, ly, C("foliage", sh))

    # Right white strawberry blossom centered at (27, 10)
    put(img, 27, 9, C("white", 6))
    put(img, 26, 10, C("white", 6))
    put(img, 27, 10, C("yellow", 4))
    put(img, 28, 10, C("white", 4))
    put(img, 26, 11, C("white", 4))
    put(img, 27, 11, C("white", 3))

    return img


def draw_radish_planter():
    """Draw fa-white-radish-planter at exact 32x32 px in strict 3/4 top-down view."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on ground under the small stand
    hline(img, 8, 23, 28, C("asphalt", 1))
    hline(img, 7, 24, 29, C("asphalt", 1))
    hline(img, 9, 22, 29, C("asphalt", 0))
    hline(img, 9, 22, 30, C("asphalt", 1))
    hline(img, 11, 20, 30, C("asphalt", 0))

    # 2. Recessed horizontal wooden stretcher bar of the small stand (behind radish tip)
    hline(img, 10, 21, 26, C("wood", 1))
    hline(img, 10, 15, 27, C("wood", 3))
    hline(img, 16, 21, 27, C("wood", 2))
    hline(img, 10, 21, 28, C("wood", 0))

    # 3. Upright plump white ceramic daikon radish body tapering to a bottom root point
    body_spans = {
        8: (10, 21),
        9: (8, 23),
        10: (7, 24),
        11: (6, 25),
        12: (6, 25),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (6, 25),
        19: (6, 25),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (10, 21),
        24: (11, 20),
        25: (12, 19),
        26: (13, 18),
        27: (14, 17),
    }

    for y, (xl, xr) in body_spans.items():
        # Material-matched outlines (pale-green radish crown at top, coolwhite ceramic below)
        if y <= 13:
            put(img, xl, y, C("midori", 1))
            put(img, xr, y, C("midori", 0))
        else:
            put(img, xl, y, C("coolwhite", 1) if y <= 19 else C("coolwhite", 0))
            put(img, xr, y, C("coolwhite", 0))

        inner_w = max(1, (xr - 1) - (xl + 1))
        for x in range(xl + 1, xr):
            u = (x - (xl + 1)) / inner_w
            if y <= 12:
                # Upper daikon green-glazed neck/rim
                if u < 0.45:
                    col = C("midori", 7)
                elif u < 0.75:
                    col = C("midori", 6)
                else:
                    col = C("midori", 5)
            elif y == 13:
                # Smooth glaze transition from pale daikon green collar to white ceramic
                if u < 0.15:
                    col = C("midori", 6)
                elif u < 0.55:
                    col = C("midori", 7)
                elif u < 0.80:
                    col = C("midori", 6)
                else:
                    col = C("midori", 5)
            else:
                # Glossy white glazed ceramic daikon body
                if u < 0.10:
                    col = C("white", 4)
                elif u < 0.50:
                    col = C("white", 5)
                elif u < 0.72:
                    col = C("white", 4)
                elif u < 0.88:
                    col = C("coolwhite", 3)
                else:
                    col = C("coolwhite", 2)
                # Subtle green ombre stipple at y=14 just below the green collar
                if y == 14 and (x % 2 == 0):
                    col = C("midori", 7) if u < 0.65 else C("midori", 6)
            put(img, x, y, col)

    # Pointed bottom ceramic radish tip at y=28 resting into center stand cup at y=29
    put(img, 15, 28, C("white", 4))
    put(img, 16, 28, C("coolwhite", 0))
    put(img, 14, 28, C("coolwhite", 0))
    put(img, 15, 29, C("wood", 0))
    put(img, 16, 29, C("wood", 0))

    # Glossy ceramic specular highlight along top-left plump curve
    spec_pixels = [
        (8, 14), (9, 14),
        (7, 15), (8, 15), (9, 15),
        (7, 16), (8, 16), (9, 16),
        (7, 17), (8, 17), (9, 17),
        (8, 18), (9, 18),
        (9, 19), (10, 19),
        (10, 20),
        (11, 21),
    ]
    for sx, sy in spec_pixels:
        put(img, sx, sy, C("white", 6))

    # Subtle molded daikon root-crease dimples on the ceramic body
    put(img, 13, 17, C("white", 3))
    put(img, 14, 17, C("white", 3))
    put(img, 13, 18, C("white", 6))

    put(img, 19, 19, C("coolwhite", 2))
    put(img, 20, 19, C("coolwhite", 2))

    put(img, 14, 22, C("white", 3))
    put(img, 15, 22, C("white", 3))
    put(img, 14, 23, C("white", 6))

    # 4. Small carved wooden stand cradling the tapered lower radish flanks (left & right legs)
    # Left cradle leg (x=8..11, y=23..29)
    put(img, 8, 23, C("wood", 0))
    put(img, 9, 23, C("wood", 4))
    put(img, 8, 24, C("wood", 0))
    put(img, 9, 24, C("wood", 5))
    put(img, 10, 24, C("wood", 3))
    for ly in (25, 26, 27):
        put(img, 8, ly, C("wood", 0))
        put(img, 9, ly, C("wood", 5) if ly == 25 else C("wood", 4))
        put(img, 10, ly, C("wood", 3))
        put(img, 11, ly, C("wood", 1))
    put(img, 8, 28, C("wood", 0))
    put(img, 9, 28, C("wood", 4))
    put(img, 10, 28, C("wood", 2))
    hline(img, 8, 10, 29, C("wood", 0))

    # Right cradle leg (x=20..23, y=23..29)
    put(img, 22, 23, C("wood", 3))
    put(img, 23, 23, C("wood", 0))
    put(img, 21, 24, C("wood", 2))
    put(img, 22, 24, C("wood", 3))
    put(img, 23, 24, C("wood", 0))
    for ry in (25, 26, 27):
        put(img, 20, ry, C("wood", 1))
        put(img, 21, ry, C("wood", 3))
        put(img, 22, ry, C("wood", 2))
        put(img, 23, ry, C("wood", 0))
    put(img, 21, 28, C("wood", 2))
    put(img, 22, 28, C("wood", 1))
    put(img, 23, 28, C("wood", 0))
    hline(img, 21, 23, 29, C("wood", 0))

    # 5. Open 3/4 ceramic top rim & dark potting soil visible from above
    hline(img, 10, 21, 8, C("midori", 1))
    # Inner back wall of ceramic rim
    hline(img, 10, 15, 9, C("midori", 3))
    hline(img, 16, 21, 9, C("midori", 4))

    # Dark potting soil inside the open top (x=9..22, y=9..12)
    hline(img, 11, 20, 9, C("soil", 0))
    hline(img, 9, 22, 10, C("soil", 1))
    put(img, 9, 10, C("soil", 0))
    put(img, 10, 10, C("soil", 0))
    put(img, 21, 10, C("soil", 0))
    put(img, 22, 10, C("soil", 0))
    hline(img, 9, 22, 11, C("soil", 1))
    hline(img, 11, 20, 12, C("soil", 1))

    # Soil clods & texture highlights
    for sx, sy, sh in [
        (11, 10, 2), (12, 10, 3), (19, 10, 2),
        (10, 11, 2), (11, 11, 3), (12, 11, 2), (18, 11, 2), (19, 11, 3), (20, 11, 2),
        (13, 12, 2), (17, 12, 2),
    ]:
        put(img, sx, sy, C("soil", sh))

    # Thick glazed front rim lip curving cleanly in front of the soil
    put(img, 7, 10, C("midori", 1))
    put(img, 8, 10, C("midori", 6))
    put(img, 23, 10, C("midori", 5))
    put(img, 24, 10, C("midori", 0))

    put(img, 7, 11, C("midori", 6))
    put(img, 8, 11, C("midori", 7))
    put(img, 23, 11, C("midori", 5))
    put(img, 24, 11, C("midori", 0))

    hline(img, 8, 10, 12, C("midori", 7))
    hline(img, 21, 23, 12, C("midori", 5))
    hline(img, 9, 15, 13, C("midori", 7))
    hline(img, 16, 20, 13, C("midori", 6))
    hline(img, 21, 22, 13, C("midori", 5))

    # Deep soil recess directly around emerging leaf stalks
    hline(img, 13, 18, 10, C("soil", 0))
    hline(img, 14, 17, 11, C("soil", 0))

    # 6. Lush green radish leaves sprouting out of the center of the potting soil
    # Back-right deeper leaf (Leaf 5) for 3D layering
    leaf5 = [
        (17, 3, 0), (18, 3, 0), (19, 3, 0),
        (16, 4, 0), (17, 4, 3), (18, 4, 3), (19, 4, 2), (20, 4, 0),
        (16, 5, 0), (17, 5, 3), (18, 5, 2), (19, 5, 2), (20, 5, 0),
        (16, 6, 2), (17, 6, 2), (18, 6, 2), (19, 6, 0),
        (16, 7, 2), (17, 7, 2), (18, 7, 0),
        (16, 8, 2),
    ]
    for lx, ly, sh in leaf5:
        put(img, lx, ly, C("foliage", sh))

    # Upper-left arching lobed radish leaf (Leaf 2)
    leaf2 = [
        (7, 3, 1), (8, 3, 1), (9, 3, 1), (10, 3, 1),
        (6, 4, 1), (7, 4, 6), (8, 4, 6), (9, 4, 5), (10, 4, 5), (11, 4, 0),
        (5, 5, 1), (6, 5, 6), (7, 5, -1), (8, 5, 5), (9, 5, 5), (10, 5, 5), (11, 5, 4), (12, 5, 0),
        (5, 6, 0), (6, 6, 5), (7, 6, 5), (8, 6, -1), (9, 6, -1), (10, 6, 4), (11, 6, 4),
        (6, 7, 0), (7, 7, 0), (8, 7, 4), (9, 7, 4), (10, 7, -1), (11, 7, -1), (12, 7, 4),
        (8, 8, 0), (9, 8, 0), (12, 8, 5), (13, 8, 5),
        (13, 9, 3), (14, 9, 5),
    ]
    for lx, ly, sh in leaf2:
        put(img, lx, ly, C("green", 5) if sh == -1 else C("foliage", sh))

    # Upper-right arching lobed radish leaf (Leaf 3)
    leaf3 = [
        (21, 2, 1), (22, 2, 1), (23, 2, 1), (24, 2, 0),
        (20, 3, 1), (21, 3, 5), (22, 3, 5), (23, 3, 5), (24, 3, 4), (25, 3, 0),
        (19, 4, 1), (20, 4, 5), (21, 4, 5), (22, 4, 6), (23, 4, 6), (24, 4, 4), (25, 4, 3), (26, 4, 0),
        (18, 5, 1), (19, 5, 5), (20, 5, 6), (21, 5, 6), (22, 5, 4), (23, 5, 4), (24, 5, 3), (25, 5, 3), (26, 5, 0),
        (18, 6, 4), (19, 6, 6), (20, 6, 3), (21, 6, 3), (22, 6, 3), (23, 6, 0), (24, 6, 0), (25, 6, 0),
        (17, 7, 4), (18, 7, 5), (19, 7, 3), (20, 7, 3), (21, 7, 0), (22, 7, 0),
        (17, 8, 5), (18, 8, 3), (19, 8, 0),
        (16, 9, 5), (17, 9, 3),
    ]
    for lx, ly, sh in leaf3:
        put(img, lx, ly, C("foliage", sh))

    # Small young left sprout leaf (Leaf 4) keeping soil below y=9 open
    leaf4 = [
        (10, 8, 1), (11, 8, 6), (12, 8, 5),
        (10, 9, 0), (11, 9, 4), (12, 9, 3), (13, 9, 4),
    ]
    for lx, ly, sh in leaf4:
        put(img, lx, ly, C("foliage", sh))

    # Tall center-left hero radish leaf with bright central midrib (Leaf 1)
    leaf1 = [
        (13, 1, 1), (14, 1, 1), (15, 1, 1),
        (12, 2, 1), (13, 2, 6), (14, 2, -1), (15, 2, 5), (16, 2, 0),
        (12, 3, 1), (13, 3, 6), (14, 3, -1), (15, 3, 5), (16, 3, 4), (17, 3, 0),
        (12, 4, 0), (13, 4, 5), (14, 4, -1), (15, 4, 5), (16, 4, 3), (17, 4, 0),
        (13, 5, 1), (14, 5, 5), (15, 5, -1), (16, 5, 3),
        (12, 6, 1), (13, 6, 5), (14, 6, 5), (15, 6, -1), (16, 6, 4), (17, 6, 0),
        (13, 7, 0), (14, 7, 5), (15, 7, -1), (16, 7, 3),
        (14, 8, 4), (15, 8, -1), (16, 8, 3),
        (14, 9, 4), (15, 9, -1), (16, 9, 4),
        (14, 10, 4), (15, 10, 6), (16, 10, 5), (17, 10, 3),
    ]
    for lx, ly, sh in leaf1:
        put(img, lx, ly, C("green", 5) if sh == -1 else C("foliage", sh))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-strawberry-flower-press", (32, 16), draw_flower_press()),
        ("fa-white-radish-planter", (32, 32), draw_radish_planter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()