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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_pip_3x3(img, px, py, groove_y):
    ink = PAL["ink"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    grid = [
        [ink[0], pink[0], pink[0]],
        [pink[0], pink[1], pink[2]],
        [pink[0], pink[2], pink[3]],
    ]
    for dy in range(3):
        for dx in range(3):
            pset(img, px + dx, py + dy, grid[dy][dx])
    if py - 1 != groove_y:
        pset(img, px + 1, py - 1, cream[3])
    if py + 3 != groove_y:
        pset(img, px + 1, py + 3, cream[6])
        pset(img, px + 2, py + 3, cream[6])


def draw_pip_4x4_round(img, px, py, groove_y):
    ink = PAL["ink"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    grid = [
        [cream[3], ink[0], pink[0], cream[3]],
        [ink[0], pink[0], pink[1], pink[1]],
        [pink[0], pink[1], pink[2], pink[3]],
        [cream[4], pink[2], pink[3], cream[6]],
    ]
    for dy in range(4):
        for dx in range(4):
            pset(img, px + dx, py + dy, grid[dy][dx])
    if py + 4 != groove_y:
        pset(img, px + 1, py + 4, cream[6])
        pset(img, px + 2, py + 4, cream[6])


def draw_single_domino(img, x0, y0, upper_layout, lower_layout):
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Grounded opaque contact shadow beneath domino
    hline(img, x0 + 1, x0 + 13, y0 + 25, asphalt[0])
    pset(img, x0 + 14, y0 + 25, pavement[0])
    hline(img, x0 + 2, x0 + 12, y0 + 26, pavement[0])
    vline(img, x0 + 14, y0 + 21, y0 + 24, pavement[0])

    # Narrow gold top plane (7 rows: dy = 0..6, ~28% of 25px domino height)
    hline(img, x0 + 1, x0 + 12, y0 + 0, yellow[0])
    for dy in range(1, 6):
        pset(img, x0 + 0, y0 + dy, yellow[0])
        pset(img, x0 + 13, y0 + dy, yellow[0])

    # Gold top surface lighting & diagonal metallic sheen
    for dx in range(1, 13):
        if dx <= 4:
            c1 = yellow[5]
        elif dx <= 9:
            c1 = yellow[4]
        elif dx <= 11:
            c1 = yellow[3]
        else:
            c1 = yellow[2]
        pset(img, x0 + dx, y0 + 1, c1)

    for dy in range(2, 5):
        for dx in range(1, 13):
            if dx == 1:
                c = yellow[4]
            elif dx == 12:
                c = yellow[1]
            elif dx == 11:
                c = yellow[2]
            elif (dx - dy) in (2, 3):
                c = yellow[5] if (dx - dy) == 2 else yellow[4]
            elif dx <= 4:
                c = yellow[4]
            else:
                c = yellow[3]
            pset(img, x0 + dx, y0 + dy, c)

    # Gold front lip highlight (dy = 5) and gold bezel seam (dy = 6)
    for dx in range(1, 13):
        if dx <= 5:
            lip = yellow[5]
        elif dx <= 9:
            lip = yellow[4]
        elif dx == 10:
            lip = yellow[3]
        else:
            lip = yellow[2]
        pset(img, x0 + dx, y0 + 5, lip)

    pset(img, x0 + 0, y0 + 6, yellow[0])
    hline(img, x0 + 1, x0 + 10, y0 + 6, yellow[1])
    hline(img, x0 + 11, x0 + 13, y0 + 6, yellow[0])

    # Thick ivory front face (dy = 7..24)
    groove_y = y0 + 15
    for dy in range(7, 24):
        pset(img, x0 + 0, y0 + dy, cream[0])
        pset(img, x0 + 13, y0 + dy, cream[0])
        for dx in range(1, 13):
            if dy == 15:
                # Carved horizontal divider bar across ivory face
                if dx == 1:
                    c = cream[3]
                elif dx == 2:
                    c = cream[2]
                elif dx <= 10:
                    c = cream[1]
                else:
                    c = cream[0]
            elif dx == 1:
                c = cream[6] if dy < 23 else cream[4]
            elif dx == 12:
                c = cream[2] if dy < 16 else cream[1]
            elif dx == 11:
                c = cream[3] if dy < 21 else cream[2]
            elif dy == 7:
                c = cream[6] if dx <= 7 else cream[5]
            elif dy == 16:
                c = cream[6] if dx <= 8 else cream[5]
            elif dy == 23:
                c = cream[3] if dx <= 7 else cream[2]
            else:
                if dx + (dy - 7) < 12:
                    c = cream[5]
                elif dx + (dy - 7) < 21:
                    c = cream[4]
                else:
                    c = cream[3]
            pset(img, x0 + dx, y0 + dy, c)

    # Rounded bottom ivory corners
    pset(img, x0 + 1, y0 + 23, cream[0])
    pset(img, x0 + 12, y0 + 23, cream[0])
    pset(img, x0 + 0, y0 + 24, asphalt[0])
    hline(img, x0 + 1, x0 + 12, y0 + 24, cream[0])
    pset(img, x0 + 13, y0 + 24, asphalt[0])

    # Large recessed plum pips on upper and lower faces
    def apply_pips(layout, half_top):
        if layout == "one_giant":
            draw_pip_4x4_round(img, x0 + 5, half_top + 2, groove_y)
        elif layout == "two_diag_slash":
            draw_pip_3x3(img, x0 + 3, half_top + 4, groove_y)
            draw_pip_3x3(img, x0 + 8, half_top + 1, groove_y)
        elif layout == "two_diag_backslash":
            draw_pip_3x3(img, x0 + 3, half_top + 1, groove_y)
            draw_pip_3x3(img, x0 + 8, half_top + 4, groove_y)
        elif layout == "two_horiz":
            draw_pip_3x3(img, x0 + 3, half_top + 2, groove_y)
            draw_pip_3x3(img, x0 + 8, half_top + 2, groove_y)
        elif layout == "four_grid":
            draw_pip_3x3(img, x0 + 3, half_top + 1, groove_y)
            draw_pip_3x3(img, x0 + 8, half_top + 1, groove_y)
            draw_pip_3x3(img, x0 + 3, half_top + 5, groove_y)
            draw_pip_3x3(img, x0 + 8, half_top + 5, groove_y)

    apply_pips(upper_layout, y0 + 7)
    apply_pips(lower_layout, y0 + 16)


def draw_spell_dominoes():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    # Three staggered standing dominoes: left (mid-back), center (front), right (back)
    draw_single_domino(img, 32, 1, "two_diag_backslash", "one_giant")
    draw_single_domino(img, 2, 2, "one_giant", "two_diag_slash")
    draw_single_domino(img, 17, 4, "four_grid", "two_horiz")
    return img


def draw_cloud_inkwell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    glass = PAL["glass"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Grounded contact shadow following the chamfered-square base
    for y in range(26, 31):
        for x in range(4, 30):
            if y == 26 and x in (4, 28):
                pset(img, x, y, pavement[0])
            elif y == 27 and x in (4, 5, 27, 28, 29):
                pset(img, x, y, asphalt[0] if x < 28 else pavement[0])
            elif y == 28 and (5 <= x <= 28):
                pset(img, x, y, asphalt[0])
            elif y == 29 and (6 <= x <= 27):
                pset(img, x, y, asphalt[0] if x <= 25 else pavement[0])
            elif y == 30 and (8 <= x <= 24):
                pset(img, x, y, pavement[0])

    # Squat square cobalt glass body with beveled vertical corners (x = 3..28, y = 6..28)
    # 1) Top shoulder plane (y = 6..15)
    for y in range(6, 16):
        if y <= 9:
            xl = 3 + (9 - y)
            xr = 28 - (9 - y)
        elif y <= 12:
            xl, xr = 3, 28
        else:
            xl = 3 + (y - 12)
            xr = 28 - (y - 12)
        for x in range(xl, xr + 1):
            if y == 6 or x == xl or x == xr:
                c = blue[0]
            elif x <= 10 and y <= 11:
                c = blue[4]
            elif x <= 18:
                c = blue[3]
            else:
                c = blue[2]
            pset(img, x, y, c)

    # 2) Front faces below shoulder (left bevel x=4..6, ridge x=7, center x=8..23, ridge x=24, right bevel x=25..27)
    for x in range(3, 29):
        if x <= 6:
            y_top = 12 + (x - 3)
            y_bot = 25 + (x - 3)
        elif x <= 24:
            y_top = 15
            y_bot = 28
        else:
            y_top = 15 - (x - 25)
            y_bot = 28 - (x - 25)

        for y in range(y_top, y_bot + 1):
            if x in (3, 28) or y == y_bot:
                c = blue[0]
            elif y == y_top:
                # Top front shoulder bevel ridge
                if x <= 14:
                    c = blue[5]
                elif x <= 23:
                    c = blue[4]
                else:
                    c = blue[3]
            elif 4 <= x <= 6:
                # Left beveled front corner facet (cobalt glass base before milky streak)
                c = blue[4] if x == 4 and y < 22 else blue[3]
            elif x == 7:
                # Left inner bevel ridge
                c = blue[5] if y < 22 else blue[4]
            elif 8 <= x <= 23:
                # Center translucent cobalt glass front panel showing dark ink inside
                if x in (8, 9):
                    c = blue[4] if x == 8 else blue[3]
                elif x in (22, 23):
                    c = blue[2]
                elif y == 16:
                    c = blue[3] if x <= 17 else blue[2]
                elif y >= 25:
                    # Heavy glowing cobalt glass bottom thickness
                    if y == 25:
                        c = blue[3] if x >= 17 else blue[4]
                    elif y == 26:
                        c = blue[5] if 10 <= x <= 17 else blue[4]
                    else:
                        c = blue[2]
                else:
                    # Deep ink visible through thick cobalt glass wall + diagonal glass sheen
                    if (x + y) in (29, 30) and 10 <= x <= 15:
                        c = blue[4] if (x + y) == 29 else blue[3]
                    elif x <= 12 and y <= 19:
                        c = blue[2]
                    elif y >= 23:
                        c = blue[1]
                    else:
                        c = navy[0]
            elif x == 24:
                # Right inner bevel ridge
                c = blue[2] if y < 23 else blue[1]
            else:
                # Shaded right beveled front corner facet (x = 25..27)
                if x == 25 and y < 21:
                    c = blue[2]
                elif x == 27 and y > 18:
                    c = navy[1]
                else:
                    c = blue[1]
            pset(img, x, y, c)

    # 3) Wide open cobalt glass lip (x = 6..25, y = 2..13)
    lip_spans = {
        2: (10, 21),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (7, 24),
        13: (8, 23),
    }
    for y, (xl, xr) in lip_spans.items():
        for x in range(xl, xr + 1):
            if y == 2:
                c = blue[0]
            elif y == 13:
                # Outer front base crease where wide lip meets square shoulder
                if x in (xl, xr):
                    c = blue[1]
                elif x <= 16:
                    c = blue[2]
                else:
                    c = blue[1]
            elif x in (xl, xr):
                c = blue[0]
            elif y == 3:
                if x in (xl + 1, xr - 1):
                    c = blue[3] if x < 16 else blue[2]
                elif x <= 16:
                    c = blue[5]
                else:
                    c = blue[4]
            elif y == 4:
                if x == xl + 1:
                    c = blue[5]
                elif x == xr - 1:
                    c = blue[3]
                else:
                    # Inner back glass throat wall above ink level
                    c = blue[1] if x <= 14 else navy[0]
            elif y == 12:
                # Wide front glass lip rim highlight
                if x == xl + 1:
                    c = blue[4]
                elif x <= 15:
                    c = cwhite[4] if 10 <= x <= 13 else blue[5]
                elif x <= 20:
                    c = blue[4]
                else:
                    c = blue[3]
            else:
                # Rows y = 5..11: side lip rims + wide dark ink pool (x = 8..23)
                if x == 7:
                    c = blue[5] if y <= 9 else blue[4]
                elif x == 24:
                    c = blue[3] if y <= 8 else blue[2]
                elif (y in (5, 11)) and (x in (8, 23)):
                    c = blue[1] if y == 5 else blue[2]
                else:
                    # Dark ink surface
                    c = kuro[0] if (x + y) % 3 != 0 else ink[0]
            pset(img, x, y, c)

    # 4) Crisp white spiral swirl on the dark ink surface (inside x = 8..23, y = 5..11)
    # Subtle ink sheen cushioning the swirl
    for sx, sy in [(11, 7), (12, 5), (18, 5), (20, 8), (18, 11), (13, 11), (15, 9)]:
        pset(img, sx, sy, ink[1])

    swirl_pixels = [
        # Outer left fade-in -> top arc
        (11, 6, cwhite[2]),
        (12, 5, cwhite[4]),
        (13, 5, white[5]),
        (14, 5, white[6]),
        (15, 5, white[6]),
        (16, 5, white[5]),
        (17, 5, cwhite[4]),
        # Right outer turn
        (18, 6, white[5]),
        (19, 6, cwhite[3]),
        (19, 7, white[6]),
        (19, 8, white[6]),
        (19, 9, white[5]),
        (18, 9, cwhite[4]),
        # Bottom arc curving inward
        (17, 10, white[6]),
        (16, 10, white[6]),
        (15, 10, white[6]),
        (14, 10, white[5]),
        # Left inner turn rising to center curl
        (13, 9, white[6]),
        (13, 8, white[6]),
        (14, 7, white[6]),
        (15, 7, white[6]),
        (16, 7, white[5]),
        (16, 8, white[6]),
    ]
    for sx, sy, col in swirl_pixels:
        pset(img, sx, sy, col)

    # 5) Milky streak streaming down the beveled front-left corner (x = 4..6, y = 12..25)
    milky_pixels = [
        # Origin at lip/shoulder edge onto front-left bevel
        (7, 12, cwhite[4]),
        (6, 12, cwhite[3]),
        (6, 13, white[6]),
        (7, 13, cwhite[4]),
        (5, 13, glass[6]),
        (5, 14, white[6]),
        (6, 14, cwhite[5]),
        (4, 14, glass[5]),
        # Main vertical milky streak down beveled corner facet (x = 4..6)
        (5, 15, white[6]),
        (6, 15, cwhite[4]),
        (4, 15, glass[6]),
        (5, 16, white[6]),
        (6, 16, cwhite[3]),
        (4, 16, cwhite[3]),
        (5, 17, white[6]),
        (4, 17, cwhite[4]),
        (6, 17, glass[5]),
        (5, 18, white[6]),
        (6, 18, cwhite[4]),
        (4, 18, glass[6]),
        (5, 19, cwhite[5]),
        (6, 19, white[6]),
        (5, 20, white[6]),
        (6, 20, cwhite[4]),
        (4, 20, glass[5]),
        (5, 21, white[6]),
        (4, 21, cwhite[4]),
        (6, 21, cwhite[3]),
        # Rounded milky droplet tip near base of beveled corner
        (4, 22, cwhite[3]),
        (5, 22, white[6]),
        (6, 22, cwhite[5]),
        (5, 23, white[6]),
        (6, 23, cwhite[4]),
        (5, 24, cwhite[5]),
        (6, 24, glass[6]),
        (5, 25, cwhite[3]),
    ]
    for mx, my, col in milky_pixels:
        pset(img, mx, my, col)

    return img


def draw_wishbone_magnet():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    blue = PAL["blue"]

    # 1) Grounded contact shadow beneath the low oak wedge
    hline(img, 3, 29, 29, asphalt[0])
    pset(img, 30, 29, pavement[0])
    hline(img, 5, 27, 30, pavement[0])

    # 2) Low oak wedge cradle (x = 2..29, y = 11..28)
    hline(img, 3, 28, 11, wood[0])
    for y in range(12, 28):
        pset(img, 2, y, wood[0])
        pset(img, 29, y, wood[0])
    hline(img, 3, 28, 28, wood[0])

    # Sloped top ramp of the oak wedge (y = 12..24), visible on left/right cheeks and inside U-gap
    for y in range(12, 25):
        for x in range(3, 29):
            if x <= 4:
                # Top-left lit oak wedge left cheek
                c = cedar[5] if (y < 18 and x == 3) else (wood[6] if y % 4 != 0 else wood[5])
            elif 12 <= x <= 19:
                # Sloped oak ramp visible inside the U-hollow
                if y == 12 or x == 12:
                    c = wood[2]
                elif x == 13 and y <= 17:
                    c = wood[3]
                elif (x + y) % 5 == 0:
                    c = wood[4]
                elif y <= 16:
                    c = wood[6] if x >= 15 else wood[5]
                else:
                    c = wood[5]
            elif x >= 27:
                # Right oak wedge cheek (cast shadow from right magnet arm)
                c = wood[2] if x == 27 else (wood[3] if y < 20 else wood[2])
            else:
                c = wood[4]
            pset(img, x, y, c)

    # Front top bevel ridge of the low oak wedge (y = 25) & low vertical oak front face (y = 26..27)
    for x in range(3, 29):
        if x <= 4:
            ridge = cedar[5]
        elif x <= 18:
            ridge = wood[6]
        elif x <= 25:
            ridge = wood[5]
        else:
            ridge = wood[4]
        pset(img, x, 25, ridge)

        # Row 26: low oak front plank upper row (creased slightly under heavy silver ends)
        if 5 <= x <= 11 or 20 <= x <= 26:
            c26 = wood[3] if x < 20 else wood[2]
        elif x <= 12:
            c26 = wood[6] if x <= 4 else wood[5]
        elif x <= 20:
            c26 = wood[5] if x % 3 != 0 else wood[4]
        else:
            c26 = wood[3]
        pset(img, x, 26, c26)

        # Row 27: low oak front plank lower row with grain
        if x <= 10:
            c27 = wood[4] if x % 4 != 0 else wood[3]
        elif x <= 21:
            c27 = wood[3] if x % 5 != 0 else wood[2]
        else:
            c27 = wood[2]
        pset(img, x, 27, c27)

    # 3) Massive U-shaped lodestone reclined/tipped back into the oak wedge (x = 5..26, y = 2..16)
    arch_outer = {
        2: (10, 21),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
    }
    for y in range(2, 17):
        xl, xr = arch_outer.get(y, (5, 26))
        for x in range(xl, xr + 1):
            # Inner U-opening cutout starts at y = 9 (curved inner arch)
            if y >= 12 and 12 <= x <= 19:
                continue

            # Outer boundary outline of the lodestone
            is_outer_outline = (
                y == 2
                or x in (xl, xr)
                or (y == 3 and x in (8, 9, 22, 23))
                or (y == 4 and x in (7, 24))
                or (y == 5 and x in (6, 25))
            )
            # Inner U-arch boundary & vertical front wall of back arch (y = 8..11, x = 12..19)
            if is_outer_outline:
                pset(img, x, y, asphalt[0])
                continue

            if y >= 9 and x in (11, 20):
                # Inner arm outlines
                pset(img, x, y, asphalt[0])
                continue

            if 12 <= x <= 19:
                if y == 8:
                    # Front-inner lip of the back U-arch top plane
                    c = asphalt[2] if x in (12, 19) else asphalt[3]
                    pset(img, x, y, c)
                    continue
                elif 9 <= y <= 10:
                    # Thick vertical inner front face of the reclined U-arch
                    if (y == 9 and x in (12, 19)):
                        c = asphalt[0]
                    else:
                        c = asphalt[1] if x <= 14 else asphalt[2]
                    pset(img, x, y, c)
                    continue
                elif y == 11:
                    # Bottom outline of U-arch inner wall resting on the oak wedge
                    pset(img, x, y, asphalt[0])
                    continue

            # Top plane of massive U-arch and two thick sloped arms (craggy magnetite facets)
            if (y == 3 and 10 <= x <= 16) or (x == 6 and 6 <= y <= 13) or (x == 7 and 5 <= y <= 9):
                c = asphalt[5]
            elif (x + y) in (13, 14) and x <= 14:
                c = pavement[4]
            elif x <= 10:
                c = asphalt[4] if (x + y) % 4 != 0 else asphalt[3]
            elif x <= 19:
                c = asphalt[4] if y <= 5 else asphalt[3]
            elif x <= 23:
                if x == 21 and 8 <= y <= 14:
                    c = asphalt[4]
                else:
                    c = asphalt[3] if y <= 10 else asphalt[2]
            else:
                c = asphalt[2] if y <= 9 else asphalt[1]
            pset(img, x, y, c)

    # 4) Two squared silver ends pointing forward (left: x=5..11, right: x=20..26, y=16..25)
    for pole_x in (5, 20):
        # Dark join seam between lodestone arm and squared silver pole cap
        hline(img, pole_x, pole_x + 6, 16, steel[0])
        # Bottom squared outline resting in oak wedge
        hline(img, pole_x, pole_x + 6, 25, steel[0])
        for y in range(17, 25):
            pset(img, pole_x, y, steel[0])
            pset(img, pole_x + 6, y, steel[0])
            for dx in range(1, 6):
                x = pole_x + dx
                if y <= 19:
                    # Squared silver top plane (3 rows: y = 17..19)
                    if y == 17 and dx <= 3:
                        c = cwhite[5]
                    elif dx <= 3:
                        c = steel[6]
                    elif dx == 4:
                        c = steel[5]
                    else:
                        c = steel[4]
                elif y == 20:
                    # Crisp squared front-top metallic edge highlight
                    c = cwhite[5] if dx <= 4 else steel[5]
                else:
                    # Squared silver front pole face (y = 21..24)
                    val = dx + (y - 21)
                    if val <= 2:
                        c = cwhite[5]
                    elif val <= 4:
                        c = steel[6]
                    elif val <= 6:
                        c = steel[5]
                    elif val == 7:
                        c = steel[4]
                    else:
                        c = steel[3]
                pset(img, x, y, c)

    # 5) Bristling cobalt-blue magnetic filings bridging the gap (x = 12..19, y = 17..24)
    filings = [
        # Upper spiky flux whiskers clinging to silver poles & arching across gap
        (12, 17, blue[3]),
        (19, 17, blue[2]),
        (12, 18, blue[5]),
        (13, 18, blue[4]),
        (14, 18, blue[0]),
        (17, 18, blue[0]),
        (18, 18, blue[3]),
        (19, 18, blue[4]),
        # Upper continuous flux strand (y = 19)
        (12, 19, blue[4]),
        (13, 19, blue[5]),
        (14, 19, blue[4]),
        (15, 19, blue[3]),
        (16, 19, blue[4]),
        (17, 19, blue[5]),
        (18, 19, blue[4]),
        (19, 19, blue[3]),
        # Dense bristling middle bridge (y = 20..22)
        (12, 20, blue[3]),
        (13, 20, blue[2]),
        (14, 20, blue[5]),
        (15, 20, blue[4]),
        (16, 20, blue[2]),
        (17, 20, blue[3]),
        (18, 20, blue[5]),
        (19, 20, blue[2]),
        (12, 21, blue[5]),
        (13, 21, blue[4]),
        (14, 21, blue[3]),
        (15, 21, blue[5]),
        (16, 21, blue[4]),
        (17, 21, blue[2]),
        (18, 21, blue[3]),
        (19, 21, blue[4]),
        (12, 22, blue[2]),
        (13, 22, blue[3]),
        (14, 22, blue[4]),
        (15, 22, blue[2]),
        (16, 22, blue[3]),
        (17, 22, blue[4]),
        (18, 22, blue[2]),
        (19, 22, blue[1]),
        # Lower spiky flux strand & dark blue outline undersides (y = 23..24)
        (12, 23, blue[4]),
        (13, 23, blue[1]),
        (14, 23, blue[3]),
        (15, 23, blue[0]),
        (16, 23, blue[2]),
        (17, 23, blue[3]),
        (18, 23, blue[1]),
        (19, 23, blue[3]),
        (12, 24, blue[0]),
        (13, 24, blue[0]),
        (14, 24, blue[0]),
        (16, 24, blue[0]),
        (17, 24, blue[0]),
        (18, 24, blue[0]),
        (19, 24, blue[0]),
    ]
    for fx, fy, col in filings:
        pset(img, fx, fy, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spell-dominoes", (48, 32), draw_spell_dominoes()),
        ("fa-cloud-inkwell", (32, 32), draw_cloud_inkwell()),
        ("fa-wishbone-magnet", (32, 32), draw_wishbone_magnet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()