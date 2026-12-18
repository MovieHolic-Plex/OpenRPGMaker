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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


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


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_honeycomb_shortbread_slab():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow under the board and paddle handle
    hline(img, 3, 23, 15, ink[0])
    px(img, 2, 15, ink[1])
    px(img, 24, 15, ink[1])
    px(img, 1, 14, ink[1])
    px(img, 25, 14, ink[1])
    hline(img, 26, 29, 12, ink[0])
    px(img, 30, 12, ink[1])

    # 2. Handled wooden board (3/4 top-down deck + front thickness + right paddle handle)
    hline(img, 2, 24, 4, wood[0])
    px(img, 1, 5, wood[0])
    hline(img, 2, 24, 5, wood[5])
    px(img, 25, 5, wood[0])

    for y in range(6, 12):
        px(img, 0, y, wood[0])
        px(img, 1, y, wood[6] if y < 10 else wood[5])
        hline(img, 2, 24, y, wood[4])
        if y in (7, 10):
            hline(img, 4, 9, y, wood[5])
            hline(img, 17, 22, y, wood[3])

    # Paddle handle extending right (x=25..31, y=6..11)
    hline(img, 25, 30, 6, wood[0])
    hline(img, 25, 29, 7, wood[5])
    px(img, 30, 7, wood[4])
    px(img, 31, 7, wood[0])

    hline(img, 25, 27, 8, wood[4])
    px(img, 28, 8, wood[0])  # hanging hole
    px(img, 29, 8, wood[5])
    px(img, 30, 8, wood[3])
    px(img, 31, 8, wood[0])

    hline(img, 25, 27, 9, wood[5])
    px(img, 28, 9, wood[1])  # hole inner rim
    hline(img, 29, 30, 9, wood[4])
    px(img, 31, 9, wood[0])

    # Handle front edge thickness
    hline(img, 25, 27, 10, wood[3])
    hline(img, 28, 30, 10, wood[2])
    px(img, 31, 10, wood[0])
    px(img, 25, 11, wood[3])
    hline(img, 26, 30, 11, wood[0])

    # Main board visible front deck & front thickness
    px(img, 0, 12, wood[0])
    hline(img, 1, 9, 12, wood[6])
    hline(img, 10, 18, 12, wood[5])
    hline(img, 19, 24, 12, wood[4])
    hline(img, 5, 7, 12, wood[5])
    hline(img, 15, 17, 12, wood[3])
    px(img, 25, 12, wood[0])

    px(img, 1, 13, wood[0])
    hline(img, 2, 10, 13, wood[3])
    hline(img, 11, 19, 13, wood[2])
    hline(img, 20, 24, 13, wood[1])
    px(img, 25, 13, wood[0])
    hline(img, 2, 24, 14, wood[0])

    # 3. Broad slab of golden shortbread (x=2..24, y=0..11)
    hline(img, 3, 23, 0, yellow[0])
    vline(img, 2, 1, 10, yellow[0])
    vline(img, 24, 1, 5, yellow[0])
    hline(img, 3, 18, 11, yellow[0])

    # Top plane baked dough fill before broken corner
    for y in range(1, 6):
        hline(img, 3, 23, y, yellow[4])
        px(img, 3, y, yellow[5])
        px(img, 23, y, orange[4] if y > 2 else yellow[3])
    hline(img, 3, 18, 1, yellow[5])
    hline(img, 19, 23, 1, yellow[4])

    hline(img, 3, 20, 6, yellow[4])
    px(img, 3, 6, yellow[5])
    px(img, 21, 6, orange[4])

    hline(img, 3, 19, 7, yellow[4])
    px(img, 3, 7, yellow[5])
    px(img, 20, 7, orange[4])

    # Front-top crust bevel
    hline(img, 3, 13, 8, yellow[5])
    hline(img, 14, 17, 8, yellow[4])
    px(img, 18, 8, orange[4])

    # Six hexagons pressed into the top plane (staggered 3 + 3 honeycomb)
    def stamp_hex(x0, y0):
        px(img, x0 + 1, y0, orange[2])
        px(img, x0 + 2, y0, orange[2])
        px(img, x0, y0 + 1, orange[2])
        px(img, x0 + 1, y0 + 1, orange[3])
        px(img, x0 + 2, y0 + 1, yellow[3])
        px(img, x0 + 3, y0 + 1, yellow[2])
        px(img, x0 + 1, y0 + 2, yellow[3])
        px(img, x0 + 2, y0 + 2, orange[4])

    for hx in (7, 13, 19):
        stamp_hex(hx, 2)
        px(img, hx + 2, 5, yellow[5])
    for hx in (4, 10, 16):
        stamp_hex(hx, 5)

    # Intact front face of shortbread slab (y=9..10, x=3..18)
    hline(img, 3, 10, 9, yellow[3])
    hline(img, 11, 18, 9, orange[3])
    for dx in (6, 11, 16):
        px(img, dx, 9, orange[2])
    hline(img, 3, 9, 10, orange[3])
    hline(img, 10, 18, 10, yellow[2])
    px(img, 8, 10, orange[2])
    px(img, 14, 10, orange[2])

    # Front-right corner broken back diagonally to the pale buttery crumb
    px(img, 22, 6, cream[5])
    px(img, 23, 6, cream[3])
    px(img, 24, 6, cream[0])

    px(img, 21, 7, cream[5])
    px(img, 22, 7, cream[4])
    px(img, 23, 7, cream[0])

    px(img, 19, 8, cream[5])
    px(img, 20, 8, cream[4])
    px(img, 21, 8, cream[5])
    px(img, 22, 8, cream[3])
    px(img, 23, 8, cream[0])

    px(img, 19, 9, cream[4])
    px(img, 20, 9, cream[5])
    px(img, 21, 9, cream[3])
    px(img, 22, 9, cream[0])

    px(img, 19, 10, cream[3])
    px(img, 20, 10, cream[4])
    px(img, 21, 10, cream[0])

    px(img, 19, 11, cream[0])
    px(img, 20, 11, cream[0])
    hline(img, 21, 23, 11, wood[2])  # small shadow cast on board by broken corner

    # Stray shortbread crumbs resting on the board near the break
    px(img, 22, 10, cream[5])
    px(img, 23, 10, yellow[2])
    px(img, 24, 11, cream[4])

    return img


def draw_innkeepers_clasp_purse_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    dwood = PAL["darkwood"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 3, 7, 26, ink[1])
    hline(img, 24, 28, 26, ink[1])
    hline(img, 7, 24, 27, ink[1])
    hline(img, 6, 25, 28, ink[1])
    hline(img, 9, 22, 28, ink[0])
    hline(img, 5, 26, 29, ink[1])
    hline(img, 6, 11, 30, ink[0])
    hline(img, 20, 25, 30, ink[0])
    px(img, 5, 30, ink[1])
    px(img, 26, 30, ink[1])

    # 2. Four sturdy dark-wood block feet
    # Back-left block foot (x=2..6, y=20..25)
    vline(img, 2, 20, 24, dwood[0])
    hline(img, 3, 6, 25, dwood[0])
    rect(img, 3, 20, 4, 24, dwood[4])
    vline(img, 5, 20, 24, dwood[2])
    vline(img, 6, 21, 24, dwood[1])

    # Back-right block foot (x=25..29, y=20..25)
    vline(img, 29, 20, 24, dwood[0])
    hline(img, 25, 28, 25, dwood[0])
    rect(img, 26, 20, 27, 24, dwood[2])
    vline(img, 28, 20, 24, dwood[1])

    # Front-left block foot (x=5..11, y=24..29)
    vline(img, 5, 24, 28, dwood[0])
    hline(img, 6, 10, 29, dwood[0])
    vline(img, 11, 25, 28, dwood[0])
    rect(img, 6, 25, 8, 28, dwood[4])
    hline(img, 6, 8, 25, dwood[3])
    px(img, 6, 26, dwood[5])
    rect(img, 9, 25, 10, 28, dwood[2])
    vline(img, 10, 26, 28, dwood[1])

    # Front-right block foot (x=20..26, y=24..29)
    vline(img, 20, 25, 28, dwood[0])
    hline(img, 21, 25, 29, dwood[0])
    vline(img, 26, 24, 28, dwood[0])
    rect(img, 21, 25, 23, 28, dwood[3])
    hline(img, 21, 23, 25, dwood[2])
    px(img, 21, 26, dwood[4])
    rect(img, 24, 25, 25, 28, dwood[1])

    # 3. Brass purse frame & two round brass clasp knobs behind the seat
    # Curved brass clasp frame bar (x=5..26, y=5..9)
    hline(img, 9, 22, 5, yellow[0])
    hline(img, 7, 8, 6, yellow[0])
    hline(img, 9, 15, 6, yellow[5])
    hline(img, 16, 22, 6, yellow[4])
    hline(img, 23, 24, 6, yellow[0])

    px(img, 6, 7, yellow[0])
    hline(img, 7, 13, 7, yellow[4])
    hline(img, 14, 20, 7, yellow[3])
    hline(img, 21, 24, 7, yellow[2])
    px(img, 25, 7, yellow[0])

    px(img, 5, 8, yellow[0])
    hline(img, 6, 9, 8, yellow[3])
    hline(img, 10, 21, 8, yellow[2])
    hline(img, 22, 25, 8, yellow[1])
    px(img, 26, 8, yellow[0])
    px(img, 8, 7, yellow[5])   # left frame rivet
    px(img, 23, 7, yellow[4])  # right frame rivet

    # Two round brass kiss-lock clasp knobs rising at the rear (y=1..6)
    def draw_brass_knob(x0, y0):
        hline(img, x0 + 1, x0 + 3, y0, yellow[0])
        vline(img, x0, y0 + 1, y0 + 3, yellow[0])
        vline(img, x0 + 4, y0 + 1, y0 + 3, yellow[0])
        hline(img, x0 + 1, x0 + 3, y0 + 4, yellow[0])
        px(img, x0 + 1, y0 + 1, yellow[5])
        px(img, x0 + 2, y0 + 1, yellow[4])
        px(img, x0 + 3, y0 + 1, yellow[3])
        px(img, x0 + 1, y0 + 2, yellow[4])
        px(img, x0 + 2, y0 + 2, yellow[3])
        px(img, x0 + 3, y0 + 2, yellow[2])
        px(img, x0 + 1, y0 + 3, yellow[3])
        px(img, x0 + 2, y0 + 3, yellow[2])
        px(img, x0 + 3, y0 + 3, yellow[1])

    draw_brass_knob(10, 1)
    draw_brass_knob(17, 1)
    # Crossing clasp stalks connecting knobs to frame
    px(img, 14, 5, yellow[3])
    px(img, 15, 5, yellow[0])
    px(img, 16, 5, yellow[0])
    px(img, 17, 5, yellow[2])
    px(img, 15, 6, yellow[3])
    px(img, 16, 6, yellow[2])

    # 4. Plump brown leather purse cushioned body (y=8..25)
    row_spans = {
        8: (7, 24),
        9: (5, 26),
        10: (4, 27),
        11: (3, 28),
        12: (3, 28),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (5, 26),
        24: (7, 24),
    }

    # Back seam where leather tucks into brass frame
    hline(img, 8, 23, 8, cha[1])

    for y, (xl, xr) in row_spans.items():
        if y == 8:
            continue
        for x in range(xl + 1, xr):
            if y <= 15:
                # Top cushioned seat plane (3/4 view)
                if x < 12:
                    col = cha[6] if y >= 10 else cha[5]
                elif x < 21:
                    col = cha[5]
                else:
                    col = cha[4]
                # Soft saddle cushion dip in middle of seat
                if 11 <= y <= 12 and 10 <= x <= 21:
                    col = cha[4] if x >= 14 else cha[5]
                # Bright top-left leather crown highlight
                if 10 <= y <= 13 and 5 <= x <= 10:
                    col = cha[6]
                if y == 11 and 6 <= x <= 9:
                    col = cha[7]
            else:
                # Plump front pouch face divided into two rounded cheeks
                if x <= 14:
                    # Left pouch cheek (lit from top-left, curves into central pinch)
                    if x <= 5:
                        col = cha[5] if y <= 18 else cha[4]
                    elif x <= 11:
                        col = cha[5] if y <= 17 else (cha[4] if y <= 21 else cha[3])
                    elif x <= 13:
                        col = cha[4] if y <= 19 else cha[3]
                    else:
                        col = cha[3] if y <= 18 else cha[2]
                else:
                    # Right pouch cheek (emerges from pinch into highlight, darkens to right/bottom)
                    if x <= 19:
                        col = cha[5] if y <= 18 else (cha[4] if y <= 21 else cha[3])
                    elif x <= 23:
                        col = cha[4] if y <= 18 else (cha[3] if y <= 21 else cha[2])
                    elif x <= 26:
                        col = cha[3] if y <= 18 else (cha[2] if y <= 21 else cha[1])
                    else:
                        col = cha[2] if y <= 17 else cha[1]
                if y >= 23:
                    col = cha[2] if x < 18 else cha[1]
            px(img, x, y, col)

        # Leather outer left/right outline
        px(img, xl, y, cha[0])
        px(img, xr, y, cha[0])

    # Bottom leather outline with central pinch cleft at x=15..16
    hline(img, 7, 14, 25, cha[0])
    hline(img, 17, 24, 25, cha[0])
    px(img, 5, 24, cha[0])
    px(img, 6, 24, cha[0])
    px(img, 25, 24, cha[0])
    px(img, 26, 24, cha[0])
    px(img, 15, 24, cha[0])
    px(img, 16, 24, cha[0])

    # Gathered leather pleats tucked under the rear brass clasp frame
    for gx in (9, 13, 18, 22):
        px(img, gx, 9, cha[2])
        px(img, gx, 10, cha[3])
        px(img, gx + 1, 9, cha[6] if gx < 16 else cha[5])

    # Soft front-edge cushion roll separating top seat plane from plump front face
    hline(img, 5, 13, 14, cha[6])
    hline(img, 6, 11, 14, cha[7])
    hline(img, 18, 25, 14, cha[5])
    hline(img, 4, 13, 15, cha[5])
    hline(img, 18, 25, 15, cha[4])

    # Pinched vertical seam running down the front center (x=14..17, y=13..24)
    px(img, 15, 13, cha[3])
    px(img, 16, 13, cha[4])
    px(img, 14, 14, cha[4])
    px(img, 15, 14, cha[2])
    px(img, 16, 14, cha[5])
    px(img, 17, 14, cha[6])

    for y in range(15, 24):
        px(img, 14, y, cha[2] if y < 21 else cha[1])
        px(img, 15, y, cha[1] if y < 20 else cha[0])
        # Stitched/piped pinched welt ridge catching top-left light on right side of cleft
        if y % 2 == 0:
            px(img, 16, y, cha[6] if y < 20 else cha[5])
        else:
            px(img, 16, y, cha[3] if y < 21 else cha[2])

    # Subtle horizontal pinch-gather tension creases flanking the front seam
    hline(img, 12, 13, 17, cha[3])
    hline(img, 17, 18, 17, cha[6])
    hline(img, 12, 13, 20, cha[2])
    hline(img, 17, 18, 20, cha[5])

    return img


def draw_tavern_cask_end_sink():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    glass = PAL["glass"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow on tavern floor
    hline(img, 9, 41, 29, ink[1])
    hline(img, 11, 39, 28, ink[1])
    hline(img, 15, 35, 28, ink[0])
    hline(img, 10, 19, 30, ink[0])
    hline(img, 31, 40, 30, ink[0])
    px(img, 9, 30, ink[1])
    px(img, 20, 30, ink[1])
    px(img, 30, 30, ink[1])
    px(img, 41, 30, ink[1])

    # 2. Two sturdy notched dark-wood cradle feet supporting the horizontal cask
    def draw_cradle_foot(x0, lit_bias):
        vline(img, x0, 24, 28, dwood[0])
        hline(img, x0 + 1, x0 + 7, 29, dwood[0])
        vline(img, x0 + 8, 25, 28, dwood[0])
        # Left-facing 3/4 bevel face
        rect(img, x0 + 1, 24, x0 + 2, 28, dwood[4 + lit_bias])
        px(img, x0 + 1, 25, dwood[5] if lit_bias else dwood[4])
        # Front block face
        rect(img, x0 + 3, 25, x0 + 5, 28, dwood[2 + lit_bias])
        rect(img, x0 + 6, 25, x0 + 7, 28, dwood[1 + lit_bias])

    draw_cradle_foot(10, 1)
    draw_cradle_foot(32, 0)

    # 3. Lengthwise wooden cask body with gentle central bilge (x=7..45, y=5..26)
    def barrel_y_bounds(x):
        if x < 16 or x > 36:
            return 6, 25
        return 5, 26

    for x in range(7, 46):
        if x <= 41:
            yt, yb = barrel_y_bounds(x)
        elif x == 42:
            yt, yb = 6, 25
        elif x == 43:
            yt, yb = 7, 24
        elif x == 44:
            yt, yb = 9, 22
        else:
            yt, yb = 12, 19

        px(img, x, yt, wood[0])
        px(img, x, yb, wood[0])

        right_shade = 1 if x >= 35 else 0
        far_right = 1 if x >= 41 else 0

        for y in range(yt + 1, yb):
            rel = (y - yt) / float(yb - yt)
            if rel < 0.22:
                idx = 6 - right_shade
            elif rel < 0.44:
                idx = 6 - far_right
            elif rel < 0.62:
                idx = 5 - right_shade
            elif rel < 0.78:
                idx = 4 - right_shade - far_right
            elif rel < 0.90:
                idx = 2 - far_right
            else:
                idx = 1
            idx = max(1, min(6, idx))
            px(img, x, y, wood[idx])

    # Right end rounded outline closure
    vline(img, 45, 12, 19, wood[0])
    for ry in (9, 10, 11, 20, 21, 22):
        px(img, 44, ry, wood[0])
    for ry in (7, 8, 23, 24):
        px(img, 43, ry, wood[0])

    # Horizontal stave seams bowing gently with the barrel's bilge
    for x in range(10, 44):
        bow = 1 if 18 <= x <= 34 else 0
        # Upper stave seam (outside washbasin)
        px(img, x, 9, wood[3])
        # Mid-upper stave seam
        px(img, x, 14, wood[3])
        # Prominent front stave seam + top-lit lower stave edge
        sy1 = 18 + bow
        px(img, x, sy1, wood[2] if x < 36 else wood[1])
        px(img, x, sy1 + 1, wood[5] if x < 34 else wood[4])
        # Lower belly stave seam
        sy2 = 22 + bow
        px(img, x, sy2, wood[1])

    # 4. Four curved iron barrel hoops (curving +x in middle parallel to left circular head)
    for h_base in (11, 15, 36, 40):
        yt_top, yb_bot = barrel_y_bounds(h_base)
        # 1px hoop protrusion bumps on top and bottom barrel silhouette
        hline(img, h_base, h_base + 1, yt_top - 1, steel[0])
        hline(img, h_base, h_base + 1, yt_top, steel[3])
        hline(img, h_base, h_base + 1, yb_bot, steel[1])
        hline(img, h_base, h_base + 1, yb_bot + 1, steel[0])

        for y in range(yt_top + 1, yb_bot):
            norm = (y - 15.5) / 9.5
            curve = int(round(2.3 * (1.0 - norm * norm)))
            hx = h_base + curve
            if y <= 10:
                c_left, c_right = steel[4], steel[3]
            elif y <= 14:
                c_left, c_right = steel[5], steel[4]
            elif y <= 18:
                c_left, c_right = steel[3], steel[2]
            elif y <= 22:
                c_left, c_right = steel[2], steel[1]
            else:
                c_left, c_right = steel[1], steel[0]
            px(img, hx, y, c_left)
            px(img, hx + 1, y, c_right)

            # Iron rivet detail on front of each hoop
            if y == 17:
                px(img, hx, y, steel[5])
                px(img, hx + 1, y, steel[0])

    # 5. Foreshortened circular cask head facing left (x=2..11, y=6..25)
    cx_h, cy_h = 6.5, 15.5
    rx_out, ry_out = 4.7, 9.8
    rx_rim, ry_rim = 3.7, 8.7
    rx_in, ry_in = 2.6, 7.3

    for y in range(5, 27):
        for x in range(1, 13):
            dx = (x - cx_h) / rx_out
            dy = (y - cy_h) / ry_out
            d_out = dx * dx + dy * dy
            if d_out <= 1.0:
                dx_r = (x - cx_h) / rx_rim
                dy_r = (y - cy_h) / ry_rim
                d_rim = dx_r * dx_r + dy_r * dy_r

                dx_i = (x - (cx_h + 0.3)) / rx_in
                dy_i = (y - cy_h) / ry_in
                d_in = dx_i * dx_i + dy_i * dy_i

                if d_rim > 1.0:
                    # Dark wood outline around the circular head chimb
                    px(img, x, y, wood[0])
                elif d_in > 1.0:
                    # Raised bevelled chimb rim around the circular head
                    if x <= 6 and y <= 16:
                        px(img, x, y, wood[6])
                    elif y <= 19:
                        px(img, x, y, wood[5])
                    else:
                        px(img, x, y, wood[3] if x <= 6 else wood[2])
                else:
                    # Recessed circular head facing left (cast shadow inside upper-left chimb)
                    if x <= 5 or y <= 9:
                        col = wood[2] if (x == 5 and y > 10) else wood[1]
                    elif y in (12, 16, 20):
                        col = wood[2]  # horizontal head-plank joints
                    else:
                        col = wood[5] if y <= 18 else wood[4]
                    px(img, x, y, col)

    # Small wooden bung plug in the circular left head
    px(img, 7, 14, wood[2])
    px(img, 7, 15, wood[6])

    # 6. Oval washbasin cut into the upper staves (x=16..37, y=6..15)
    bcx, bcy = 26.5, 10.5
    orx, ory = 10.2, 4.7
    rrx, rry = 9.2, 3.8
    irx, iry = 8.1, 3.0

    for y in range(5, 17):
        for x in range(15, 38):
            d_o = ((x - bcx) / orx) ** 2 + ((y - bcy) / ory) ** 2
            if d_o <= 1.0:
                d_r = ((x - bcx) / rrx) ** 2 + ((y - bcy) / rry) ** 2
                d_i = ((x - bcx) / irx) ** 2 + ((y - (bcy + 0.3)) / iry) ** 2
                if d_r > 1.0:
                    # Outer outline of cut stave opening
                    px(img, x, y, wood[0])
                elif d_i > 1.0:
                    # Freshly cut pale-wood rim thickness of upper staves
                    if y >= 11:
                        px(img, x, y, cedar[6] if x <= 28 else cedar[5])
                    else:
                        px(img, x, y, cedar[4] if x >= 27 else cedar[3])
                else:
                    # Hollow interior of washbasin: shaded rear wooden wall + clear water pool
                    if y <= 8:
                        px(img, x, y, wood[1] if x < 30 else wood[2])
                    elif y == 9 and (x <= 20 or x >= 33):
                        px(img, x, y, wood[2])
                    else:
                        # Water surface inside the oval washbasin
                        w_dist = ((x - 25.5) / 5.5) ** 2 + ((y - 11.2) / 2.0) ** 2
                        if y == 9:
                            px(img, x, y, glass[2])
                        elif w_dist < 0.22:
                            px(img, x, y, glass[5])
                        elif 0.45 <= w_dist <= 0.85:
                            px(img, x, y, glass[5] if y <= 12 else glass[4])
                        elif w_dist < 1.3:
                            px(img, x, y, glass[4])
                        else:
                            px(img, x, y, glass[3] if y >= 11 else glass[2])

    # Crisp specular water ripple highlights beneath the tap
    px(img, 24, 11, glass[6])
    px(img, 25, 10, glass[6])
    px(img, 27, 11, glass[6])
    px(img, 25, 12, glass[6])
    px(img, 30, 12, glass[5])

    # 7. Brass tap mounted at the rear rim of the oval washbasin (x=24..31, y=0..9)
    # Rear mounting flange on wooden rim (x=28..30, y=5..6)
    px(img, 27, 6, yellow[0])
    px(img, 28, 6, yellow[4])
    px(img, 29, 6, yellow[3])
    px(img, 30, 6, yellow[1])
    px(img, 31, 6, yellow[0])

    px(img, 27, 5, yellow[0])
    px(img, 28, 5, yellow[5])
    px(img, 29, 5, yellow[3])
    px(img, 30, 5, yellow[2])
    px(img, 31, 5, yellow[0])

    # T-bar valve handle at top (x=26..31, y=0..2)
    hline(img, 27, 30, 0, yellow[0])
    px(img, 26, 1, yellow[0])
    px(img, 27, 1, yellow[5])
    px(img, 28, 1, yellow[4])
    px(img, 29, 1, yellow[5])
    px(img, 30, 1, yellow[3])
    px(img, 31, 1, yellow[0])
    px(img, 27, 2, yellow[0])
    px(img, 28, 2, yellow[3])
    px(img, 29, 2, yellow[2])
    px(img, 30, 2, yellow[0])

    # Vertical stem & forward-left arching gooseneck brass spout (x=24..30, y=3..8)
    hline(img, 25, 27, 2, yellow[0])
    px(img, 24, 3, yellow[0])
    px(img, 25, 3, yellow[5])
    px(img, 26, 3, yellow[5])
    px(img, 27, 3, yellow[4])
    px(img, 28, 3, yellow[4])
    px(img, 29, 3, yellow[3])
    px(img, 30, 3, yellow[0])

    px(img, 24, 4, yellow[0])
    px(img, 25, 4, yellow[4])
    px(img, 26, 4, yellow[3])
    px(img, 27, 4, yellow[0])
    px(img, 28, 4, yellow[4])
    px(img, 29, 4, yellow[2])
    px(img, 30, 4, yellow[0])

    # Downward brass nozzle tip overhanging the dark rear basin wall
    px(img, 24, 5, yellow[0])
    px(img, 25, 5, yellow[4])
    px(img, 26, 5, yellow[2])
    px(img, 24, 6, yellow[0])
    px(img, 25, 6, yellow[3])
    px(img, 26, 6, yellow[0])
    hline(img, 24, 26, 7, yellow[0])

    # Glistening water droplet falling from tap nozzle into the basin
    px(img, 25, 9, glass[6])

    return img


def main():
    random.seed(16)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-honeycomb-shortbread-slab", (32, 16), draw_honeycomb_shortbread_slab()),
        ("fa-innkeepers-clasp-purse-stool", (32, 32), draw_innkeepers_clasp_purse_stool()),
        ("fa-tavern-cask-end-sink", (48, 32), draw_tavern_cask_end_sink()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()