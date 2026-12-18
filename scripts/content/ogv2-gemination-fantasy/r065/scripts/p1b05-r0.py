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
VALID_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def fill_rect(draw, x0, y0, x1, y1, rgba):
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_wheel_7x7(img, cx, cy):
    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) == 3 and abs(dy) == 3:
                continue
            x, y = cx + dx, cy + dy
            dist_sq = dx * dx + dy * dy
            if abs(dx) == 3 or abs(dy) == 3 or dist_sq >= 8:
                set_px(img, x, y, kuro[0])
            elif abs(dx) == 2 or abs(dy) == 2:
                if dx + dy <= -1:
                    set_px(img, x, y, steel[4])
                elif dx + dy <= 1:
                    set_px(img, x, y, kuro[4])
                else:
                    set_px(img, x, y, kuro[2])
            else:
                if dx == 0 and dy == 0:
                    set_px(img, x, y, kuro[6])
                elif dx <= 0 and dy <= 0:
                    set_px(img, x, y, kuro[2])
                else:
                    set_px(img, x, y, kuro[1])


def build_cave_candle_cart():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    pavement = RAMPS["pavement"]
    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    cream = RAMPS["cream"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    darkwood = RAMPS["darkwood"]
    cha = RAMPS["cha"]

    # Contact shadow under wheels and cart chassis (opaque dark ramp shades)
    fill_rect(draw, 3, 30, 26, 30, pavement[0])
    fill_rect(draw, 5, 30, 24, 30, ink[0])
    fill_rect(draw, 5, 29, 24, 29, pavement[0])
    fill_rect(draw, 6, 29, 10, 29, ink[0])
    fill_rect(draw, 19, 29, 23, 29, ink[0])

    # Cart 3/4 open top rim and dark interior bed
    fill_rect(draw, 3, 12, 26, 18, kuro[0])
    fill_rect(draw, 2, 13, 27, 17, kuro[0])

    # Top plane of rear and side iron rim
    fill_rect(draw, 3, 13, 10, 13, kuro[5])
    fill_rect(draw, 11, 13, 22, 13, kuro[4])
    fill_rect(draw, 23, 13, 26, 13, kuro[3])
    fill_rect(draw, 3, 13, 3, 14, kuro[6])
    fill_rect(draw, 3, 15, 3, 16, kuro[5])
    fill_rect(draw, 26, 13, 26, 14, kuro[4])
    fill_rect(draw, 26, 15, 26, 16, kuro[3])

    # Cart dark inner cavity around the candle
    fill_rect(draw, 4, 14, 25, 16, kuro[0])
    fill_rect(draw, 4, 14, 6, 15, kuro[1])
    set_px(img, 5, 15, kuro[2])
    set_px(img, 6, 16, kuro[2])
    set_px(img, 24, 15, kuro[1])
    set_px(img, 24, 16, kuro[2])

    # Massive square candle sitting in the cart bed
    # 3/4 top plane of candle (x=7..23, y=6..12)
    fill_rect(draw, 8, 6, 22, 12, cream[0])
    fill_rect(draw, 7, 7, 23, 11, cream[0])
    fill_rect(draw, 8, 7, 22, 11, cream[5])
    fill_rect(draw, 8, 7, 18, 7, cream[6])
    fill_rect(draw, 8, 7, 8, 11, cream[6])
    fill_rect(draw, 21, 7, 22, 11, cream[4])
    set_px(img, 22, 10, cream[3])
    set_px(img, 22, 11, cream[3])

    # Concave melted wax pool on top of candle
    fill_rect(draw, 10, 8, 20, 10, cream[4])
    fill_rect(draw, 10, 8, 19, 8, cream[3])
    fill_rect(draw, 13, 8, 17, 10, orange[5])
    fill_rect(draw, 14, 9, 16, 10, yellow[5])
    set_px(img, 15, 8, yellow[4])

    # Front upper ridge of square candle top plane
    fill_rect(draw, 8, 11, 14, 11, cream[6])
    fill_rect(draw, 15, 11, 18, 11, cream[5])

    # Candle front face visible above cart rim (x=7..23, y=12..16)
    fill_rect(draw, 7, 12, 23, 16, cream[0])
    fill_rect(draw, 8, 12, 12, 16, cream[5])
    fill_rect(draw, 8, 12, 9, 15, cream[6])
    fill_rect(draw, 13, 12, 17, 16, cream[4])
    fill_rect(draw, 18, 12, 20, 16, cream[3])
    fill_rect(draw, 21, 12, 22, 16, cream[2])
    # Subtle side wax ridge texture
    set_px(img, 11, 12, cream[6])
    set_px(img, 11, 13, cream[6])
    set_px(img, 11, 14, cream[3])

    # Squat black mine cart front iron rim (x=2..27, y=17..18)
    fill_rect(draw, 2, 17, 27, 18, kuro[0])
    fill_rect(draw, 3, 17, 8, 17, kuro[6])
    fill_rect(draw, 9, 17, 18, 17, kuro[5])
    fill_rect(draw, 19, 17, 26, 17, kuro[4])
    fill_rect(draw, 3, 18, 10, 18, kuro[3])
    fill_rect(draw, 11, 18, 20, 18, kuro[2])
    fill_rect(draw, 21, 18, 26, 18, kuro[1])

    # Squat trapezoidal black iron tub body (y=19..26)
    for y in range(19, 27):
        if y <= 20:
            xl, xr = 3, 26
        elif y <= 23:
            xl, xr = 4, 25
        else:
            xl, xr = 5, 24
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 26:
                set_px(img, x, y, kuro[0])
            elif y == 19:
                set_px(img, x, y, kuro[1] if x <= 8 else kuro[0])
            else:
                if x < 10:
                    set_px(img, x, y, kuro[3] if y <= 22 else kuro[2])
                elif x == 10:
                    set_px(img, x, y, kuro[4])
                elif x == 11:
                    set_px(img, x, y, kuro[1])
                elif x < 18:
                    set_px(img, x, y, kuro[2] if y <= 23 else kuro[1])
                elif x == 18:
                    set_px(img, x, y, kuro[3])
                elif x == 19:
                    set_px(img, x, y, kuro[0])
                else:
                    set_px(img, x, y, kuro[2] if (y <= 21 and x <= 21) else kuro[1])

    # Rivets and center plate on squat black cart body
    set_px(img, 10, 20, kuro[5])
    set_px(img, 10, 24, kuro[5])
    set_px(img, 18, 20, kuro[4])
    set_px(img, 18, 24, kuro[4])
    set_px(img, 14, 22, kuro[3])
    set_px(img, 15, 22, kuro[3])
    set_px(img, 14, 23, kuro[1])
    set_px(img, 15, 23, kuro[1])

    # Front coupler hitch on right end (identifying right wheel as front wheel)
    fill_rect(draw, 25, 21, 29, 24, kuro[0])
    fill_rect(draw, 26, 22, 28, 22, kuro[4])
    set_px(img, 26, 21, steel[4])
    set_px(img, 26, 23, kuro[2])
    set_px(img, 28, 23, kuro[3])
    set_px(img, 27, 23, kuro[0])

    # Undercarriage axle chassis
    fill_rect(draw, 5, 26, 24, 27, kuro[0])
    fill_rect(draw, 7, 26, 22, 26, kuro[1])
    fill_rect(draw, 12, 27, 17, 27, kuro[2])

    # Rear-left wheel and front-right wheel
    draw_wheel_7x7(img, 8, 27)
    draw_wheel_7x7(img, 21, 27)

    # Melted candle corner slumping and drooping over the front iron rim above the front wheel (cx=21)
    # Soften top-right front corner of candle so it visibly slumps downward
    set_px(img, 23, 7, (0, 0, 0, 0))
    set_px(img, 22, 7, cream[0])
    set_px(img, 23, 8, cream[0])
    fill_rect(draw, 19, 11, 22, 12, cream[4])
    set_px(img, 19, 11, cream[5])
    set_px(img, 20, 12, cream[5])
    set_px(img, 22, 11, cream[3])

    # Wax waterfall pouring over iron rim (y=15..18) and drooping to y=23 above front wheel (y=24)
    # Outlines of melted wax spillover
    for y in range(16, 21):
        set_px(img, 17, y, cream[0])
    for y in range(15, 20):
        set_px(img, 24, y, cream[0])

    # Left minor drip lobe (x=18..19, down to y=21)
    fill_rect(draw, 18, 15, 19, 19, cream[5])
    set_px(img, 18, 17, cream[6])
    set_px(img, 18, 19, cream[6])
    set_px(img, 19, 19, cream[4])
    set_px(img, 18, 20, cream[4])
    set_px(img, 19, 20, cream[3])
    set_px(img, 18, 21, cream[0])
    set_px(img, 19, 21, cream[0])

    # Main heavy central wax droop (x=20..22, hanging to y=23 right above front wheel center x=21)
    fill_rect(draw, 20, 15, 22, 21, cream[4])
    fill_rect(draw, 20, 16, 21, 19, cream[5])
    set_px(img, 20, 16, cream[6])
    set_px(img, 20, 17, cream[6])
    set_px(img, 22, 18, cream[3])
    set_px(img, 22, 19, cream[3])
    set_px(img, 22, 20, cream[2])
    set_px(img, 20, 21, cream[6])
    set_px(img, 21, 21, cream[4])
    set_px(img, 22, 21, cream[2])
    set_px(img, 20, 22, cream[0])
    set_px(img, 21, 22, cream[3])
    set_px(img, 22, 22, cream[0])
    set_px(img, 21, 23, cream[0])

    # Right side wax bead over rim (x=23, down to y=20)
    fill_rect(draw, 23, 15, 23, 19, cream[3])
    set_px(img, 23, 18, cream[2])
    set_px(img, 23, 19, cream[2])
    set_px(img, 23, 20, cream[0])

    # Braided candle wick and warm compact flame
    set_px(img, 15, 9, darkwood[0])
    set_px(img, 15, 8, cha[1])
    set_px(img, 15, 7, orange[2])

    flame_pixels = [
        (15, 1, orange[1]),
        (14, 2, orange[1]), (15, 2, orange[4]), (16, 2, orange[1]),
        (13, 3, orange[1]), (14, 3, orange[4]), (15, 3, yellow[5]), (16, 3, orange[3]), (17, 3, orange[1]),
        (13, 4, orange[1]), (14, 4, yellow[4]), (15, 4, cream[6]), (16, 4, yellow[4]), (17, 4, orange[1]),
        (13, 5, orange[1]), (14, 5, yellow[4]), (15, 5, cream[6]), (16, 5, orange[4]), (17, 5, orange[1]),
        (14, 6, orange[2]), (15, 6, yellow[5]), (16, 6, orange[2]),
    ]
    for fx, fy, col in flame_pixels:
        set_px(img, fx, fy, col)

    return img


def draw_cubby_bevel(img, bx, by):
    steel = RAMPS["steel"]
    row_spans = [
        (4, 7), (2, 9), (1, 10), (1, 10),
        (0, 11), (0, 11), (0, 11), (0, 11),
        (1, 10), (1, 10), (2, 9), (4, 7),
    ]
    for dy in range(-1, 13):
        for dx in range(-1, 13):
            inside = 0 <= dy < 12 and row_spans[dy][0] <= dx <= row_spans[dy][1]
            if inside:
                continue
            adj = False
            for ny in (dy - 1, dy, dy + 1):
                for nx in (dx - 1, dx, dx + 1):
                    if ( abs(nx - dx) + abs(ny - dy) == 1
                         and 0 <= ny < 12
                         and row_spans[ny][0] <= nx <= row_spans[ny][1] ):
                        adj = True
            if adj:
                if dx + dy < 11:
                    set_px(img, bx + dx, by + dy, steel[1])
                else:
                    set_px(img, bx + dx, by + dy, steel[4])


def draw_cubby_and_tin(img, bx, by):
    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    red = RAMPS["red"]

    row_spans = [
        (4, 7), (2, 9), (1, 10), (1, 10),
        (0, 11), (0, 11), (0, 11), (0, 11),
        (1, 10), (1, 10), (2, 9), (4, 7),
    ]

    # Deep circular cubby recess
    for dy, (x0, x1) in enumerate(row_spans):
        for dx in range(x0, x1 + 1):
            if dx == x0 or dx == x1 or dy == 0:
                set_px(img, bx + dx, by + dy, steel[0])
            elif dy <= 3:
                set_px(img, bx + dx, by + dy, kuro[0])
            else:
                set_px(img, bx + dx, by + dy, steel[0])

    # Red cylindrical lunch tin receding into cubby (top barrel visible at dy=1..3)
    for dx in range(3, 9):
        set_px(img, bx + dx, by + 1, red[0])

    set_px(img, bx + 2, by + 2, red[0])
    set_px(img, bx + 9, by + 2, red[0])
    for dx in range(3, 6):
        set_px(img, bx + dx, by + 2, red[5])
    set_px(img, bx + 6, by + 2, red[4])
    set_px(img, bx + 7, by + 2, red[4])
    set_px(img, bx + 8, by + 2, red[3])

    # Front circular lid of the red lunch tin (dy=3..11)
    set_px(img, bx + 1, by + 3, red[0])
    set_px(img, bx + 10, by + 3, red[0])
    set_px(img, bx + 2, by + 3, red[3])
    for dx in range(3, 6):
        set_px(img, bx + dx, by + 3, red[5])
    for dx in range(6, 9):
        set_px(img, bx + dx, by + 3, red[4])
    set_px(img, bx + 9, by + 3, red[2])

    for dy in range(4, 10):
        set_px(img, bx + 1, by + dy, red[0])
        set_px(img, bx + 10, by + dy, red[0])
        for dx in range(2, 10):
            if dy == 9 and (dx == 2 or dx == 9):
                set_px(img, bx + dx, by + dy, red[0])
            elif dx == 2 and dy <= 7:
                set_px(img, bx + dx, by + dy, red[4])
            elif dx + dy <= 9:
                set_px(img, bx + dx, by + dy, red[3])
            elif dx + dy <= 13:
                set_px(img, bx + dx, by + dy, red[2])
            else:
                set_px(img, bx + dx, by + dy, red[1])

    set_px(img, bx + 2, by + 10, red[0])
    set_px(img, bx + 9, by + 10, red[0])
    for dx in range(3, 6):
        set_px(img, bx + dx, by + 10, red[2])
    for dx in range(6, 9):
        set_px(img, bx + dx, by + 10, red[1])

    for dx in range(3, 9):
        set_px(img, bx + dx, by + 11, red[0])

    # Broad forward-facing steel handle mounted across center of front lid
    # Anchor shadow & cast shadow on red lid behind/under the handle
    set_px(img, bx + 3, by + 5, red[1])
    set_px(img, bx + 8, by + 5, red[1])
    for dx in range(3, 9):
        set_px(img, bx + dx, by + 8, red[0])

    # Broad handle side brackets (dx=3 and dx=8) and wide grip bar (dx=4..7)
    set_px(img, bx + 3, by + 6, steel[4])
    set_px(img, bx + 3, by + 7, steel[1])
    set_px(img, bx + 8, by + 6, steel[3])
    set_px(img, bx + 8, by + 7, steel[0])

    set_px(img, bx + 4, by + 6, steel[6])
    set_px(img, bx + 5, by + 6, steel[6])
    set_px(img, bx + 6, by + 6, steel[5])
    set_px(img, bx + 7, by + 6, steel[5])

    set_px(img, bx + 4, by + 7, steel[5])
    set_px(img, bx + 5, by + 7, steel[4])
    set_px(img, bx + 6, by + 7, steel[4])
    set_px(img, bx + 7, by + 7, steel[3])


def build_dwarf_lunch_locker():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    pavement = RAMPS["pavement"]
    steel = RAMPS["steel"]

    # Ground contact shadow
    fill_rect(draw, 2, 45, 29, 45, pavement[0])
    fill_rect(draw, 2, 46, 8, 46, ink[0])
    fill_rect(draw, 23, 46, 29, 46, ink[0])
    fill_rect(draw, 9, 45, 22, 45, ink[0])

    # Squat iron cabinet 3/4 top plane (x=1..30, y=3..15)
    fill_rect(draw, 2, 3, 29, 14, steel[0])
    fill_rect(draw, 1, 4, 30, 15, steel[0])

    # Top plane shading
    for y in range(4, 14):
        for x in range(2, 30):
            if y == 4:
                set_px(img, x, y, steel[6] if x <= 7 else steel[5])
            elif x == 2:
                set_px(img, x, y, steel[5])
            elif x == 29:
                set_px(img, x, y, steel[3])
            else:
                set_px(img, x, y, steel[4] if (x + y < 27) else steel[3])

    # Dwarven inset top iron plate and corner rivets
    fill_rect(draw, 5, 6, 26, 6, steel[2])
    fill_rect(draw, 5, 6, 5, 11, steel[2])
    fill_rect(draw, 6, 11, 26, 11, steel[5])
    fill_rect(draw, 26, 7, 26, 11, steel[5])
    for rx, ry in [(7, 8), (24, 8), (7, 10), (24, 10)]:
        set_px(img, rx, ry, steel[6])
        set_px(img, rx + 1, ry, steel[2])

    # Overhanging front cornice ridge separating top plane from front face
    fill_rect(draw, 2, 14, 19, 14, steel[6])
    fill_rect(draw, 20, 14, 29, 14, steel[5])
    fill_rect(draw, 2, 15, 29, 15, steel[1])

    # Squat cabinet front face (x=1..30, y=16..43)
    fill_rect(draw, 1, 16, 30, 43, steel[0])
    for y in range(16, 42):
        for x in range(2, 30):
            if y == 16:
                set_px(img, x, y, steel[1])
            elif x == 2:
                set_px(img, x, y, steel[4])
            elif x == 29:
                set_px(img, x, y, steel[1])
            else:
                if x + y < 38:
                    set_px(img, x, y, steel[3])
                elif x + y < 56:
                    set_px(img, x, y, steel[2])
                else:
                    set_px(img, x, y, steel[1])

    # Dwarven corner reinforcement brackets & rivets flanking the top cubby
    for px0, px1 in [(4, 8), (23, 27)]:
        fill_rect(draw, px0, 18, px1, 18, steel[1])
        fill_rect(draw, px0, 18, px0, 23, steel[1])
        fill_rect(draw, px0 + 1, 23, px1, 23, steel[3])
        fill_rect(draw, px1, 19, px1, 23, steel[3])
    set_px(img, 5, 20, steel[5])
    set_px(img, 6, 20, steel[1])
    set_px(img, 25, 20, steel[4])
    set_px(img, 26, 20, steel[1])

    # Heavy dwarven base molding (y=42) and squat bracket feet (y=43..45)
    fill_rect(draw, 2, 42, 18, 42, steel[4])
    fill_rect(draw, 19, 42, 29, 42, steel[3])

    fill_rect(draw, 2, 43, 8, 45, steel[0])
    fill_rect(draw, 3, 43, 5, 44, steel[3])
    fill_rect(draw, 6, 43, 7, 44, steel[2])

    fill_rect(draw, 23, 43, 29, 45, steel[0])
    fill_rect(draw, 24, 43, 26, 44, steel[2])
    fill_rect(draw, 27, 43, 28, 44, steel[1])

    # Three round cubbies stacked in an equilateral triangle
    cubbies = [
        (10, 17),  # Top cubby
        (3, 29),   # Bottom-left cubby
        (17, 29),  # Bottom-right cubby
    ]
    for bx, by in cubbies:
        draw_cubby_bevel(img, bx, by)
    for bx, by in cubbies:
        draw_cubby_and_tin(img, bx, by)

    # Subtle drop shadows directly beneath the two lower protruding lunch tins
    fill_rect(draw, 6, 41, 11, 41, steel[0])
    fill_rect(draw, 20, 41, 25, 41, steel[0])

    return img


def build_rolled_cork_walkway():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    soil = RAMPS["soil"]
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    darkwood = RAMPS["darkwood"]

    # Contact shadow along base of spiral roll and three flat slats
    fill_rect(draw, 3, 15, 29, 15, soil[0])
    fill_rect(draw, 4, 15, 11, 15, ink[0])

    # Three thick pale cork slats spread flat in front (x=13..30, y=6..14)
    slat_starts = [13, 19, 25]
    pore_coords = [
        (15, 9), (16, 10), (14, 12),
        (20, 8), (22, 10), (21, 12),
        (26, 9), (28, 8), (27, 12),
    ]

    for idx, sx in enumerate(slat_starts):
        # Rear top outline and front bottom outline of each slat
        fill_rect(draw, sx, 6, sx + 4, 6, cedar[0])
        fill_rect(draw, sx, 14, sx + 4, 14, cedar[0])

        # 3/4 Top plane of pale cork slat (y=7..11)
        for y in range(7, 12):
            for dx in range(5):
                x = sx + dx
                if idx == 0 and dx == 0:
                    # Subtle ambient shadow right next to the chunky spiral roll
                    set_px(img, x, y, cedar[5])
                elif y == 7:
                    set_px(img, x, y, cream[5] if dx <= 2 else cedar[6])
                elif y == 11:
                    set_px(img, x, y, cream[5] if dx <= 3 else cedar[6])
                elif dx == 0:
                    set_px(img, x, y, cream[5])
                elif dx == 4:
                    set_px(img, x, y, cedar[5])
                else:
                    set_px(img, x, y, cedar[6] if (dx + y) % 2 == 0 else cream[4])

        # Thick front face of cork slat (y=12..13)
        for dx in range(5):
            x = sx + dx
            set_px(img, x, 12, cedar[4] if dx <= 2 else cedar[3])
            set_px(img, x, 13, cedar[3] if dx <= 1 else cedar[2])

    # Natural cork grain pore speckles
    for px, py in pore_coords:
        if py <= 11:
            set_px(img, px, py, cedar[4])
        else:
            set_px(img, px, py, cedar[2])

    # Inter-slat seams and dark connecting mat straps (x=18 and x=24)
    for seam_x in (18, 24):
        set_px(img, seam_x, 7, cedar[0])
        set_px(img, seam_x, 8, darkwood[1])
        set_px(img, seam_x, 9, cedar[1])
        set_px(img, seam_x, 10, darkwood[1])
        set_px(img, seam_x, 11, cedar[1])
        set_px(img, seam_x, 12, cedar[0])
        set_px(img, seam_x, 13, cedar[0])
        set_px(img, seam_x, 14, soil[0])

    # Right outer outline of third slat (x=30)
    fill_rect(draw, 30, 7, 30, 13, cedar[0])

    # Chunky spiral cork roll at the rear end (x=1..12, y=1..14)
    # 1) 3/4 Top barrel of the cylinder receding back (y=1..4) with wrapped slat seams
    O = cedar[0]
    G = cedar[0]
    g = cedar[1]
    D = cedar[2]
    M = cedar[3]
    C = cedar[4]
    P = cedar[5]
    L = cedar[6]
    H = cream[5]

    barrel_rows = {
        1: [(4, O), (5, O), (6, O), (7, O), (8, O), (9, O)],
        2: [(3, O), (4, L), (5, M), (6, H), (7, H), (8, L), (9, M), (10, O)],
        3: [(2, O), (3, L), (4, L), (5, D), (6, H), (7, H), (8, L), (9, D), (10, P), (11, O)],
    }
    for y, row in barrel_rows.items():
        for x, col in row:
            set_px(img, x, y, col)

    # 2) Front cross-section showing chunky 2px-thick cork spiral unwinding into Slat 1
    spiral_grid = {
        4:  " .O.OOOOOO.O.",
        5:  " .OLHHHHHLPO.",
        6:  " OLHLLLLLPPCO",
        7:  " OLLPGGGGgCCO",
        8:  " OLPGLHHLGCMO",
        9:  " OPCGLPGGGCMO",
        10: " OPCGPCCCCMDO",
        11: " OCMgGGGGGGGO",
        12: " .OCCCCPPPLLL",
        13: " .ODDDMMMMMMM",
        14: " ..OOOOOOOOOO",
    }
    cmap = {"O": O, "G": G, "g": g, "D": D, "M": M, "C": C, "P": P, "L": L, "H": H}
    for y, pattern in spiral_grid.items():
        for x in range(1, 13):
            ch = pattern[x]
            if ch in cmap:
                set_px(img, x, y, cmap[ch])

    # Fill barrel shoulder pixels on row 4 between barrel outer outline and spiral top rim
    set_px(img, 3, 4, P)
    set_px(img, 10, 4, C)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Output directory required as sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-candle-cart", (32, 32), build_cave_candle_cart()),
        ("fa-dwarf-lunch-locker", (32, 48), build_dwarf_lunch_locker()),
        ("fa-rolled-cork-walkway", (32, 16), build_rolled_cork_walkway()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()