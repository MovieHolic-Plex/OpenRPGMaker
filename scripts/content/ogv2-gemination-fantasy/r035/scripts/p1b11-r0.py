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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(draw, x1, y1, x2, y2, fill, outline=None):
    draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)


def paint_grid(img, x0, y0, rows, legend):
    for dy, row in enumerate(rows):
        tokens = row.split()
        for dx, tok in enumerate(tokens):
            if tok != ".":
                px(img, x0 + dx, y0 + dy, legend[tok])


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_ribbon_spilling_trunk():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    navy = PAL["navy"]
    gold = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    rainbow = [
        PAL["red"],
        PAL["orange"],
        PAL["yellow"],
        PAL["green"],
        PAL["blue"],
        PAL["pink"],
    ]

    # Soft opaque ground contact shadow under trunk and pooled ribbon
    hline(img, 3, 28, 24, pave[0])
    hline(img, 4, 27, 25, pave[0])
    hline(img, 5, 26, 25, ink[0])
    hline(img, 8, 25, 28, pave[0])
    hline(img, 9, 26, 29, pave[0])
    hline(img, 10, 25, 29, ink[0])
    hline(img, 10, 25, 30, pave[0])

    # Open wedge interior gap between lid and lower trunk (y=11..14)
    rect(draw, 4, 11, 27, 14, fill=ink[0], outline=navy[0])
    hline(img, 5, 26, 11, navy[0])
    # Brass side hinge stays inside gap
    vline(img, 6, 11, 13, gold[2])
    vline(img, 25, 11, 13, gold[1])
    # Hints of tucked fabric deep inside trunk cavity
    hline(img, 7, 9, 13, PAL["pink"][1])
    px(img, 8, 13, PAL["pink"][2])
    hline(img, 21, 23, 13, PAL["teal"][1])
    px(img, 22, 13, PAL["teal"][2])

    # Lower shallow indigo trunk front & gold rim (y=14..24)
    hline(img, 4, 27, 14, gold[0])
    hline(img, 5, 15, 15, gold[4])
    hline(img, 5, 8, 15, gold[5])
    hline(img, 16, 26, 15, gold[3])
    hline(img, 24, 26, 15, gold[2])
    px(img, 4, 15, gold[0])
    px(img, 27, 15, gold[0])

    # Front indigo panel (y=16..22)
    rect(draw, 4, 16, 27, 22, fill=navy[2], outline=navy[0])
    hline(img, 5, 26, 16, navy[1])
    rect(draw, 5, 17, 14, 20, fill=navy[3])
    hline(img, 6, 10, 17, navy[4])
    hline(img, 6, 9, 19, navy[4])
    rect(draw, 21, 18, 26, 22, fill=navy[1])
    hline(img, 5, 26, 22, navy[1])

    # Gold corner brackets & base trim on lower trunk
    for bx, c_hi, c_lo in [(4, gold[4], gold[3]), (25, gold[3], gold[2])]:
        rect(draw, bx, 16, bx + 2, 17, fill=c_hi)
        rect(draw, bx, 21, bx + 2, 23, fill=c_lo)
    vline(img, 4, 16, 17, gold[0])
    vline(img, 4, 21, 24, gold[0])
    vline(img, 27, 16, 17, gold[0])
    vline(img, 27, 21, 24, gold[0])
    hline(img, 5, 15, 23, gold[3])
    hline(img, 16, 26, 23, gold[2])
    hline(img, 4, 27, 24, gold[0])

    # Two lower gold latch plates (x=8..9 and x=22..23)
    rect(draw, 8, 16, 9, 18, fill=gold[4])
    px(img, 8, 16, gold[5])
    hline(img, 8, 9, 19, gold[0])
    rect(draw, 22, 16, 23, 18, fill=gold[3])
    px(img, 22, 16, gold[4])
    hline(img, 22, 23, 19, gold[0])

    # Wedged-open gold-edged lid in 3/4 top-down view (y=1..11)
    # Perspective-tapered back edge at y=1..2
    hline(img, 5, 26, 1, gold[0])
    px(img, 5, 2, gold[0])
    hline(img, 6, 18, 2, gold[5])
    hline(img, 19, 25, 2, gold[4])
    px(img, 26, 2, gold[0])

    # Lid main top plane (y=3..9, x=4..27)
    rect(draw, 4, 3, 27, 10, fill=navy[3], outline=gold[0])
    # Gold side borders of lid
    vline(img, 5, 3, 6, gold[5])
    vline(img, 5, 7, 9, gold[4])
    vline(img, 26, 3, 6, gold[3])
    vline(img, 26, 7, 9, gold[2])

    # Indigo lid top surface shading (top-left lit, bottom-right shaded)
    hline(img, 6, 25, 3, navy[2])
    rect(draw, 6, 4, 15, 6, fill=navy[4])
    hline(img, 7, 13, 4, navy[5])
    hline(img, 7, 11, 5, navy[5])
    rect(draw, 18, 6, 25, 8, fill=navy[2])
    hline(img, 16, 25, 8, navy[2])
    vline(img, 25, 4, 8, navy[1])

    # Decorative gold trunk straps across lid top
    for sx, s_hi, s_lo in [(8, gold[5], gold[4]), (22, gold[4], gold[3])]:
        vline(img, sx, 3, 8, s_hi)
        vline(img, sx + 1, 3, 8, s_lo)
        px(img, sx, 4, gold[2])
        px(img, sx, 7, gold[2])

    # Lid gold front lip & unlatched upper clasps (y=9..12)
    hline(img, 5, 16, 9, gold[5])
    hline(img, 17, 26, 9, gold[4])
    px(img, 4, 10, gold[0])
    hline(img, 5, 15, 10, gold[4])
    hline(img, 16, 26, 10, gold[3])
    px(img, 27, 10, gold[0])
    hline(img, 4, 27, 11, gold[0])
    # Unlatched clasp tabs hanging down 1px above gap
    hline(img, 8, 9, 11, gold[4])
    hline(img, 8, 9, 12, gold[0])
    hline(img, 22, 23, 11, gold[3])
    hline(img, 22, 23, 12, gold[0])

    # Broad 6-stripe rainbow ribbon wedging lid open, folding down front, pooling on floor
    # Vertical spill & front drape (y=12..22)
    drape_rows = [
        # (y, x_left, left_shade, right_shade, cast_shadow_on_trunk)
        (12, 11, 2, 2, False),  # emerging from shaded gap under lid
        (13, 11, 3, 3, False),  # curving forward out of trunk
        (14, 11, 5, 5, True),   # bright highlight cresting over lower rim
        (15, 11, 5, 4, True),   # upper front fold curve
        (16, 11, 4, 3, True),
        (17, 12, 4, 3, True),   # gentle natural drape sway
        (18, 12, 3, 3, True),
        (19, 12, 4, 3, True),   # soft outward billow
        (20, 12, 3, 3, True),
        (21, 11, 3, 2, True),   # curving toward floor crease
        (22, 10, 2, 2, True),   # lower crease before floor pool
    ]
    for y, xl, sh_l, sh_r, cast in drape_rows:
        px(img, xl, y, rainbow[0][0])
        for i in range(6):
            sh = sh_l if i < 3 else sh_r
            px(img, xl + 1 + i, y, rainbow[i][sh])
        px(img, xl + 7, y, rainbow[5][0])
        if cast:
            shadow_col = gold[1] if y in (14, 15, 23) else navy[0]
            px(img, xl + 8, y, shadow_col)

    # Secondary soft tucked ribbon fold peeking out on floor to the left (x=8..10, y=24..27)
    px(img, 9, 24, rainbow[0][0])
    px(img, 8, 25, rainbow[0][0])
    px(img, 9, 25, rainbow[0][3])
    px(img, 10, 25, rainbow[1][2])
    px(img, 8, 26, rainbow[0][0])
    px(img, 9, 26, rainbow[0][2])
    px(img, 10, 26, rainbow[1][2])
    px(img, 8, 27, rainbow[0][0])
    px(img, 9, 27, rainbow[0][0])
    px(img, 10, 27, rainbow[0][0])

    # 45-degree miter fold on floor (x=10..16, y=23..28) turning vertical stripes horizontal
    for dy in range(6):
        y = 23 + dy
        px(img, 10, y, rainbow[0][0])
        for dx in range(6):
            x = 11 + dx
            if dx + dy < 5:
                # Incoming vertical stripes folding down into crease
                stripe = dx
                shade = 3 if dx + dy < 4 else 2
            elif dx + dy == 5:
                # Diagonal fold crease
                stripe = dx
                shade = 2
            else:
                # Outgoing horizontal stripes (Pink at top y=23 .. Red at bottom y=28)
                stripe = 5 - dy
                shade = 3
            px(img, x, y, rainbow[stripe][shade])
    hline(img, 10, 16, 29, rainbow[0][0])

    # Undulating pooled ribbon sweeping right across floor with swallowtail V-cut end (x=17..26)
    for x in range(17, 26):
        # Gentle 1px upward wave crest at x=17..20
        y_off = -1 if 17 <= x <= 20 else 0
        if 17 <= x <= 19:
            shade = 5
        elif x in (20, 21, 22):
            shade = 4
        else:
            shade = 3

        # Top outline of horizontal ribbon pool
        if x <= 25:
            px(img, x, 22 + y_off, rainbow[5][0])

        for row_i in range(6):
            stripe = 5 - row_i
            y = 23 + row_i + y_off
            # Swallowtail V-notch cutout at right end (x=23..25)
            max_x = 25 if row_i in (0, 5) else (24 if row_i in (1, 4) else 23)
            if x <= max_x:
                px(img, x, y, rainbow[stripe][shade])
            elif x == max_x + 1:
                px(img, x, y, rainbow[stripe][0])

        # Bottom outline of horizontal ribbon pool
        if x <= 25:
            px(img, x, 29 + y_off, rainbow[0][0])

    # Tail end dark outline caps for outer tips at x=26
    px(img, 26, 23, rainbow[5][0])
    px(img, 26, 28, rainbow[0][0])
    # Seal step transition outlines around wave crest
    px(img, 16, 22, rainbow[5][0])
    px(img, 21, 22, rainbow[5][0])

    return img


def draw_glass_slipper_cushion():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rich plum velvet ramp built strictly from rooftile + pink palette shades
    plum = [
        PAL["rooftile"][0],  # 0: #2b203f darkest plum outline
        PAL["pink"][0],      # 1: #3c1c38 deep plum crease/outline
        PAL["rooftile"][1],  # 2: #562945 dark shadow plum
        PAL["pink"][1],      # 3: #6a3050 mid-dark plum
        PAL["pink"][2],      # 4: #984c6a mid-bright plum
        PAL["pink"][3],      # 5: #c47088 lit top-left plum
        PAL["pink"][4],      # 6: #e09aa8 velvet highlight sheen
    ]
    gold = PAL["yellow"]
    glass = PAL["glass"]
    sparkle = PAL["white"][6]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Opaque ground contact shadow under square cushion & front tassels
    hline(img, 2, 29, 27, pave[0])
    hline(img, 2, 29, 28, pave[0])
    hline(img, 4, 27, 28, ink[0])
    hline(img, 4, 27, 29, pave[0])
    hline(img, 6, 25, 29, ink[0])

    # Back corner gold tassels peeking behind square cushion (y=10..13)
    rect(draw, 2, 10, 4, 13, fill=gold[4], outline=gold[0])
    px(img, 3, 11, gold[5])
    rect(draw, 27, 10, 29, 13, fill=gold[3], outline=gold[0])
    px(img, 28, 11, gold[4])

    # Square plum cushion in 3/4 top-down view (top plane y=11..19, front face y=20..27)
    # Top plane with slight perspective taper toward back
    hline(img, 5, 26, 11, plum[0])
    for y in range(12, 20):
        xl = 4 if y <= 14 else 3
        xr = 27 if y <= 14 else 28
        px(img, xl, y, plum[1])
        px(img, xr, y, plum[0])
        for x in range(xl + 1, xr):
            if x <= 14 and y <= 17:
                col = plum[5]
            elif x <= 23:
                col = plum[4]
            else:
                col = plum[3]
            px(img, x, y, col)

    # Soft top-left velvet highlight on cushion top
    hline(img, 6, 12, 13, plum[6])
    hline(img, 5, 10, 14, plum[6])

    # Plush pillow indentations where heel and forefoot rest, plus subtle shadow below arch gap
    hline(img, 5, 9, 19, plum[2])
    hline(img, 10, 16, 19, plum[3])  # suspended arch cast shadow on cushion
    hline(img, 17, 24, 19, plum[2])
    hline(img, 5, 8, 20, plum[1])
    hline(img, 18, 23, 20, plum[1])

    # Cushion plump front face (y=20..27)
    for y in range(20, 27):
        xl = 4 if y == 26 else 3
        xr = 27 if y == 26 else 28
        px(img, xl, y, plum[0])
        px(img, xr, y, plum[0])
        for x in range(xl + 1, xr):
            if y <= 22:
                col = plum[4] if x <= 13 else (plum[3] if x <= 22 else plum[2])
            elif y <= 24:
                col = plum[3] if x <= 12 else (plum[2] if x <= 24 else plum[1])
            else:
                col = plum[2] if x <= 13 else plum[1]
            px(img, x, y, col)
    hline(img, 5, 26, 27, plum[0])
    px(img, 4, 26, plum[0])
    px(img, 27, 26, plum[0])

    # Gold piping seam separating cushion top plane from front face (curved plushly y=20..21)
    for x in range(4, 28):
        py = 21 if 9 <= x <= 22 else 20
        gcol = gold[5] if x <= 9 else (gold[4] if x <= 16 else (gold[3] if x <= 23 else gold[2]))
        px(img, x, py, gcol)
        px(img, x, py + 1, plum[2] if x <= 16 else plum[1])

    # Subtle vertical plush tucks on cushion front face
    vline(img, 10, 22, 24, plum[2])
    vline(img, 11, 22, 24, plum[4])
    vline(img, 20, 22, 24, plum[1])
    vline(img, 21, 22, 24, plum[3])

    # Front left and front right draped gold tassels (y=22..28)
    # Left tassel
    px(img, 3, 22, gold[0])
    px(img, 3, 23, gold[5])
    px(img, 2, 23, gold[0])
    rect(draw, 1, 24, 3, 27, fill=gold[4], outline=gold[0])
    px(img, 2, 25, gold[5])
    px(img, 2, 26, gold[3])
    px(img, 1, 28, gold[0])
    px(img, 3, 28, gold[0])
    # Right tassel
    px(img, 28, 22, gold[0])
    px(img, 28, 23, gold[4])
    px(img, 29, 23, gold[0])
    rect(draw, 28, 24, 30, 27, fill=gold[3], outline=gold[0])
    px(img, 29, 25, gold[4])
    px(img, 29, 26, gold[2])
    px(img, 28, 28, gold[0])
    px(img, 30, 28, gold[0])

    # Oversized blue glass slipper resting sideways in 3/4 top-down view (x=5..27, y=2..19)
    # Tall left heel (x=5..8) and pointed right toe (x=17..27) leave a wide clear gap (x=9..16)
    slipper_legend = {
        "0": glass[0],
        "1": glass[1],
        "2": glass[2],
        "3": glass[3],
        "4": glass[4],
        "5": glass[5],
        "6": glass[6],
        "W": sparkle,
    }
    slipper_rows = [
        ". 0 0 0 0 . . . . . . . . . . . . . . . . . .",
        "0 6 5 4 3 0 0 . . . . . . . . . . . . . . . .",
        "0 6 2 1 2 5 4 0 . . . . . . . . . . . . . . .",
        "0 5 6 2 1 2 4 5 0 0 . . . . . . . . . . . . .",
        "0 5 4 6 3 2 1 2 4 5 0 . . . . . . . . . . . .",
        "0 4 3 4 6 5 3 2 1 3 5 0 0 . . . . . . . . . .",
        "0 4 3 3 4 5 6 4 2 1 2 4 5 0 . . . . . . . . .",
        "0 4 3 2 3 4 4 6 5 3 1 2 4 5 0 0 0 . . . . . .",
        "0 5 3 2 2 3 4 4 6 6 4 2 3 5 6 W 6 0 . . . . .",
        "0 5 3 1 0 0 2 3 4 5 6 6 5 4 6 W 5 6 0 . . . .",
        "0 5 3 0 . . 0 0 2 3 4 4 5 6 5 5 6 4 5 6 0 . .",
        "0 5 3 0 . . . . 0 2 3 4 4 5 5 6 5 5 6 5 6 0 .",
        "0 5 2 0 . . . . . 0 2 3 4 4 5 5 6 6 5 4 6 W 0",
        "0 5 2 0 . . . . . . 0 2 3 4 4 5 5 4 4 3 4 5 0",
        "0 5 2 0 . . . . . . 0 2 3 3 4 4 4 3 3 2 3 0 0",
        "0 5 2 0 . . . . . . . 0 2 2 3 3 3 2 2 1 0 0 .",
        "0 6 3 0 . . . . . . . . 0 1 2 2 2 1 1 0 . . .",
        "0 0 0 0 . . . . . . . . . 0 0 0 0 0 0 . . . .",
    ]
    for r in slipper_rows:
        if len(r.split()) != 23:
            raise AssertionError("Slipper grid row width mismatch")
    paint_grid(img, 5, 2, slipper_rows, slipper_legend)

    return img


def draw_cloud_watering_pot():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    tile = PAL["tile"]
    steel = PAL["steel"]
    glass = PAL["glass"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    sparkle = PAL["white"][6]

    legend = {
        "p": pave[0],
        "k": ink[0],
        "0": tile[0],
        "1": tile[1],
        "2": tile[2],
        "3": tile[3],
        "4": tile[4],
        "5": tile[5],
        "6": tile[6],
        "w": glass[2],
        "g": glass[5],
        "S": steel[0],
        "a": steel[2],
        "b": steel[3],
        "c": steel[4],
        "d": steel[5],
        "e": steel[6],
        "W": sparkle,
    }

    # 32-column pixel map (y=2..30) depicting:
    # - High loop handle arching from left cloud lobe high over top plane
    # - 3/4 top plane with elliptical water-filled opening
    # - Three-lobed sculpted slate-blue cloud belly with top-left lighting & soft contact shadow
    # - Broad right spout capped with a 3D silver lightning-bolt tip
    pot_rows = [
        ". . . . . 0 0 0 0 0 0 0 0 . . . . . . . . . . . . . . . . . . .",
        ". . . 0 0 6 6 6 6 5 5 5 4 0 0 . . . . . . . . . . . . . . . . .",
        ". . 0 6 6 5 3 0 0 0 0 0 3 4 4 0 . . . . . . . . . . . . . S S .",
        ". . 0 6 4 0 . . . . . . 0 3 4 0 . . . . . . . . . . . . S W S .",
        ". 0 6 5 0 . . . . . . . . 0 3 4 0 . . . . . . . . . . S e d S .",
        ". 0 6 4 0 . . . . . . . . 0 3 4 0 . . . . . . . . . S e d b S .",
        ". 0 5 3 0 . . . . . . . . 0 2 4 0 . . . . . . . . S e d b S . .",
        ". 0 5 3 0 . . . . 0 0 0 0 0 2 3 0 . . . . . . . S e W d S S S .",
        ". 0 5 3 0 . 0 0 0 5 6 6 5 5 4 4 0 0 0 0 . . . . S d e e e d S .",
        ". 0 5 3 0 0 6 6 5 0 0 0 0 0 0 5 4 5 5 4 0 . . . S S S e d b S .",
        ". 0 4 3 0 6 6 5 5 0 1 1 w w 1 0 4 5 5 4 3 0 . . . . S e d b S .",
        ". 0 4 2 0 6 5 5 4 0 1 w g g w 0 4 4 4 4 3 0 . S S S e d b S . .",
        ". . 0 4 2 5 5 4 4 5 0 0 0 0 0 5 4 4 4 3 3 2 0 S e e d c a S . .",
        ". . 0 4 3 6 6 5 4 4 5 6 6 5 4 4 3 4 5 4 3 5 6 S d d c b S . . .",
        ". . . 0 5 6 6 5 4 3 5 6 6 6 5 4 3 4 5 4 3 5 6 5 S c b a S . . .",
        ". . . 0 5 6 5 5 4 2 5 6 6 5 5 4 2 4 4 4 2 5 6 5 3 S a S . . . .",
        ". . . 0 5 5 5 4 2 4 5 6 5 5 4 4 4 2 4 4 4 5 5 4 3 1 0 . . . . .",
        ". . . 0 4 5 4 4 2 4 5 5 5 4 4 4 3 2 3 4 4 4 4 3 2 1 0 . . . . .",
        ". . . 0 4 4 4 3 1 4 4 4 4 4 3 3 3 1 3 3 3 3 3 2 1 0 . . . . . .",
        ". . . 0 3 4 3 3 1 3 4 4 4 3 3 3 2 1 3 3 2 3 2 1 0 . . . . . . .",
        ". . . 0 3 3 3 2 1 3 4 4 3 3 3 2 2 1 2 2 2 1 1 0 . . . . . . . .",
        ". . . . 0 2 2 2 1 3 3 3 3 3 2 2 1 1 2 2 1 1 0 . . . . . . . . .",
        ". . . . 0 1 2 1 1 0 2 3 3 2 2 1 0 1 1 2 1 0 . . . . . . . . . .",
        ". . . . . 0 0 0 0 0 2 2 2 2 1 1 0 0 0 0 0 . . . . . . . . . . .",
        ". . . . . p k k p 0 1 2 2 1 1 1 0 p k k p . . . . . . . . . . .",
        ". . . . . . p p p p 0 1 1 1 1 0 p p p p . . . . . . . . . . . .",
        ". . . . . . . . . . p 0 0 0 0 p . . . . . . . . . . . . . . . .",
        ". . . . . . . . . . p k k k k p . . . . . . . . . . . . . . . .",
        ". . . . . . . . . . . p p p p . . . . . . . . . . . . . . . . .",
    ]
    for r in pot_rows:
        if len(r.split()) != 32:
            raise AssertionError("Watering pot grid row width mismatch")
    paint_grid(img, 0, 2, pot_rows, legend)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-ribbon-spilling-trunk": draw_ribbon_spilling_trunk(),
        "fa-glass-slipper-cushion": draw_glass_slipper_cushion(),
        "fa-cloud-watering-pot": draw_cloud_watering_pot(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()