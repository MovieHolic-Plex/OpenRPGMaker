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


def build_valid_rgb_set():
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            valid.add((rgba[0], rgba[1], rgba[2]))
    return valid


def pset(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def validate_sprite(img, valid_rgbs, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_brass_canteen_cup():
    """Draw 32x32 fa-giants-brass-canteen-cup:
    Big dull brass mug at 3/4 top-down angle with deep oval mouth, rolled rim,
    plain smooth cylindrical body with one concave dent, and a swung-out folding
    wire handle on the right side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yel = PALETTE["yellow"]
    strw = PALETTE["straw"]
    ibu = PALETTE["ibushi"]
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]

    # 1. Soft opaque contact shadow on ground (shifted slightly down-right)
    for y in range(25, 31):
        for x in range(4, 26):
            if ((x - 13.0) / 9.6) ** 2 + ((y - 27.8) / 2.4) ** 2 <= 1.0:
                pset(img, x, y, pav[0])
            if ((x - 12.5) / 7.4) ** 2 + ((y - 27.9) / 1.6) ** 2 <= 1.0:
                pset(img, x, y, ink[0])
    # Subtle handle ground cast shadow whisper
    for x in range(22, 26):
        pset(img, x, 28, pav[0])
    pset(img, 23, 29, pav[0])
    pset(img, 24, 29, pav[0])

    # 2. Swung-out folding wire handle on the right side (leaves open transparent window)
    # Upper wire arm (y = 10..12, x = 21..29)
    for x in range(22, 28):
        pset(img, x, 10, ibu[0])
    pset(img, 21, 11, ibu[1])
    for x in range(22, 25):
        pset(img, x, 11, ibu[7])
    for x in range(25, 28):
        pset(img, x, 11, ibu[6])
    pset(img, 28, 11, ibu[0])

    for x in range(22, 27):
        pset(img, x, 12, ibu[1])
    pset(img, 27, 12, ibu[5])
    pset(img, 28, 12, ibu[6])
    pset(img, 29, 12, ibu[0])

    # Outer vertical wire grip bar (y = 13..20, x = 26..29)
    for y in range(13, 20):
        pset(img, 27, y, ibu[0])
        core = ibu[6] if y <= 15 else (ibu[5] if y <= 18 else ibu[4])
        pset(img, 28, y, core)
        pset(img, 29, y, ibu[0])

    # Stepped canteen wire lower bend at y = 20
    pset(img, 26, 20, ibu[0])
    pset(img, 27, 20, ibu[4])
    pset(img, 28, 20, ibu[3])
    pset(img, 29, 20, ibu[0])

    # Lower wire arm (y = 21..23, x = 21..28)
    for x in range(22, 26):
        pset(img, x, 21, ibu[1])
    pset(img, 26, 21, ibu[4])
    pset(img, 27, 21, ibu[3])
    pset(img, 28, 21, ibu[0])

    pset(img, 21, 22, ibu[1])
    for x in range(22, 25):
        pset(img, x, 22, ibu[5])
    for x in range(25, 27):
        pset(img, x, 22, ibu[4])
    pset(img, 27, 22, ibu[0])

    for x in range(22, 27):
        pset(img, x, 23, ibu[0])

    # 3. Main dull brass mug cylindrical body (x = 3..21, y = 7..28)
    col_shade = {
        4: yel[2],
        5: yel[3],
        6: yel[4],
        7: yel[4],
        8: yel[3],
        9: yel[3],
        10: yel[3],
        11: yel[2],
        12: yel[2],
        13: yel[2],
        14: strw[2],
        15: yel[1],
        16: yel[1],
        17: yel[1],
        18: strw[1],
        19: strw[1],
        20: yel[1],
    }
    darker_step = {
        yel[5]: yel[4],
        yel[4]: yel[3],
        yel[3]: yel[2],
        yel[2]: yel[1],
        strw[2]: yel[1],
        yel[1]: yel[0],
        strw[1]: strw[0],
    }

    y_bots = {}
    for x in range(3, 22):
        dx = (x - 12.0) / 9.0
        val = max(0.0, 1.0 - dx * dx)
        y_bots[x] = int(round(24.7 + 3.3 * math.sqrt(val)))

    for x in range(3, 22):
        yb = y_bots[x]
        for y in range(7, yb + 1):
            if x == 3:
                pset(img, x, y, yel[0])
            elif x == 21:
                pset(img, x, y, strw[0])
            elif y == yb:
                pset(img, x, y, yel[0] if x <= 11 else strw[0])
            else:
                base_c = col_shade[x]
                if (x == 6 and 13 <= y <= 18) or (x == 7 and 13 <= y <= 15):
                    base_c = yel[5]
                if y == yb - 1:
                    base_c = darker_step.get(base_c, yel[0])
                pset(img, x, y, base_c)

    # Subtle dull brass patina variation (smooth, non-symmetrical)
    pset(img, 8, 24, yel[2])
    pset(img, 13, 23, strw[2])
    pset(img, 14, 15, yel[2])

    # Side hinge bracket lugs on right edge of mug connecting the wire handle
    for hy in (11, 21):
        pset(img, 20, hy, ibu[1])
        pset(img, 20, hy + 1, ibu[1])
        pset(img, 21, hy, ibu[5])
        pset(img, 21, hy + 1, ibu[3])
        pset(img, 21, hy + 2, ibu[0])
    for y in range(14, 21):
        pset(img, 21, y, ibu[1] if y % 2 == 0 else ibu[2])

    # 4. Thick rolled brass rim & deep oval mouth (3/4 top plane: y = 3..11, x = 2..22)
    outer_rim = set()
    inner_mouth = set()
    for y in range(2, 13):
        for x in range(1, 24):
            if ((x - 12.0) / 10.2) ** 2 + ((y - 7.0) / 4.2) ** 2 <= 1.0:
                outer_rim.add((x, y))
            if ((x - 12.0) / 7.8) ** 2 + ((y - 6.8) / 2.5) ** 2 <= 1.0:
                inner_mouth.add((x, y))

    # Undercut shadow directly beneath the front overhanging rolled lip
    for x in range(4, 21):
        ys = [ry for (rx, ry) in outer_rim if rx == x]
        if ys:
            ymax = max(ys)
            if 6 <= x <= 7:
                sh = yel[2]
            elif x <= 13:
                sh = yel[1]
            else:
                sh = yel[0]
            pset(img, x, ymax + 1, sh)

    # Paint rolled rim torus
    for (x, y) in sorted(outer_rim):
        if (x, y) in inner_mouth:
            continue
        is_border = any(
            (x + dx, y + dy) not in outer_rim
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            if y <= 8:
                pset(img, x, y, yel[0] if x <= 15 else strw[0])
            else:
                if x <= 3:
                    pset(img, x, y, yel[0])
                elif x >= 21:
                    pset(img, x, y, strw[0])
                else:
                    pset(img, x, y, yel[1] if x <= 12 else yel[0])
        else:
            if x <= 7:
                pset(img, x, y, yel[5] if 6 <= y <= 9 else yel[4])
            elif x <= 11:
                pset(img, x, y, yel[5] if y == 10 else yel[4])
            elif x <= 15:
                pset(img, x, y, yel[3])
            elif x <= 19:
                pset(img, x, y, yel[2])
            else:
                pset(img, x, y, yel[1])

    # Paint deep hollow oval mouth interior (top-left wall casts deep shadow inside left;
    # inner right wall catches top-left light)
    for (x, y) in sorted(inner_mouth):
        top_edge = (x, y - 1) not in inner_mouth
        bot_edge = (x, y + 1) not in inner_mouth
        if top_edge:
            c = strw[0] if x <= 11 else (yel[0] if x <= 15 else yel[1])
        elif bot_edge:
            c = strw[0] if x <= 14 else yel[0]
        else:
            if x <= 8:
                c = strw[0]
            elif x <= 10:
                c = yel[0]
            elif x <= 12:
                c = strw[1]
            elif x <= 14:
                c = yel[1]
            elif x <= 16:
                c = yel[2]
            else:
                c = yel[3]
        pset(img, x, y, c)

    # 5. Single concave dent pressed into the smooth front-left body (x = 9..14, y = 17..21)
    # Upper-left inner slope faces away from top-left light -> deep shadow crease
    dent_pixels = [
        (10, 17, yel[1]), (11, 17, yel[1]), (12, 17, strw[2]),
        (9, 18, yel[0]), (10, 18, yel[0]), (11, 18, yel[1]), (12, 18, yel[1]), (13, 18, yel[2]),
        (9, 19, yel[1]), (10, 19, yel[2]), (11, 19, yel[3]), (12, 19, yel[3]), (13, 19, yel[3]), (14, 19, yel[2]),
        # Lower-right inner slope tilts back toward top-left light -> bright brass catchlight
        (10, 20, yel[4]), (11, 20, yel[4]), (12, 20, yel[5]), (13, 20, yel[4]), (14, 20, yel[3]),
        (11, 21, yel[2]), (12, 21, strw[2]), (13, 21, yel[1]),
    ]
    for dx, dy, dc in dent_pixels:
        pset(img, dx, dy, dc)

    return img


def draw_upright_scroll(img, x0, width, y_top, y_bot, cord_y=None):
    """Draw a single upright rolled parchment cylinder with a plain flat paper end."""
    crm = PALETTE["cream"]
    brk = PALETTE["brick"]

    # Top outline of plain paper disc
    for x in range(x0 + 1, x0 + width - 1):
        pset(img, x, y_top, crm[0])

    # Plain paper top plane (2 rows deep, pure flat paper tones, no dark eye dot)
    pset(img, x0, y_top + 1, crm[0])
    pset(img, x0 + width - 1, y_top + 1, crm[0])
    for x in range(x0 + 1, x0 + width - 1):
        c = crm[6] if (x - x0) <= (width // 2) else crm[5]
        pset(img, x, y_top + 1, c)

    pset(img, x0, y_top + 2, crm[0])
    pset(img, x0 + width - 1, y_top + 2, crm[0])
    for x in range(x0 + 1, x0 + width - 1):
        c = crm[5] if (x == x0 + 1) else crm[4]
        pset(img, x, y_top + 2, c)

    # Vertical parchment cylinder shaft below the plain paper top
    for y in range(y_top + 3, y_bot + 1):
        pset(img, x0, y, crm[0])
        pset(img, x0 + width - 1, y, crm[0])
        if width == 4:
            if y == y_top + 3:
                pset(img, x0 + 1, y, crm[4])
                pset(img, x0 + 2, y, crm[3])
            else:
                pset(img, x0 + 1, y, crm[5] if y <= y_top + 6 else crm[4])
                pset(img, x0 + 2, y, crm[3] if y <= y_top + 6 else crm[2])
        else:  # width == 5
            if y == y_top + 3:
                pset(img, x0 + 1, y, crm[4])
                pset(img, x0 + 2, y, crm[3])
                pset(img, x0 + 3, y, crm[2])
            else:
                pset(img, x0 + 1, y, crm[6] if y <= y_top + 5 else crm[5])
                pset(img, x0 + 2, y, crm[4])
                pset(img, x0 + 3, y, crm[2])

    # Optional thin red scroll-tie ribbon on shaft
    if cord_y is not None and y_top + 3 < cord_y <= y_bot:
        for x in range(x0 + 1, x0 + width - 1):
            pset(img, x, cord_y, brk[4] if x == x0 + 1 else brk[3])


def draw_stone_box_back(img, bx, by, shaded_inner_side=False):
    """Draw back rim, left 3/4 side slab wall, and dark open hollow interior of a grey stone pannier."""
    ibu = PALETTE["ibushi"]

    # Back top stone rim
    for x in range(bx, bx + 11):
        pset(img, x, by, ibu[0])
    for x in range(bx + 1, bx + 11):
        pset(img, x, by + 1, ibu[5])

    # Angled right top stone rim
    pset(img, bx + 11, by + 1, ibu[0])
    pset(img, bx + 11, by + 2, ibu[4])
    pset(img, bx + 12, by + 2, ibu[0])
    pset(img, bx + 12, by + 3, ibu[4])
    pset(img, bx + 12, by + 4, ibu[0])

    # Left angled 3D side slab wall (x = bx .. bx+2)
    for y in range(by, by + 19):
        pset(img, bx, y, ibu[0])

    pset(img, bx + 1, by + 1, ibu[0])
    for y in range(by + 2, by + 20):
        if shaded_inner_side and y <= by + 8:
            c = ibu[3]
        else:
            c = ibu[6] if y <= by + 10 else ibu[5]
        pset(img, bx + 1, y, c)
    pset(img, bx + 1, by + 20, ibu[0])

    pset(img, bx + 2, by + 2, ibu[0])
    for y in range(by + 3, by + 21):
        if shaded_inner_side and y <= by + 9:
            c = ibu[3]
        else:
            c = ibu[6] if y <= by + 9 else (ibu[5] if y <= by + 16 else ibu[4])
        pset(img, bx + 2, y, c)
    pset(img, bx + 2, by + 21, ibu[0])

    # Deep dark open cavity inside top of stone box
    for y in range(by + 2, by + 6):
        for x in range(bx + 2, bx + 11):
            pset(img, x, y, ibu[1] if x >= bx + 9 else ibu[0])


def draw_stone_box_front(img, bx, by, is_right_box=False):
    """Draw front chiseled grey stone slab wall & front rim over the scroll bases."""
    ibu = PALETTE["ibushi"]

    # Front stone rim top lip (y = by + 4)
    for x in range(bx + 2, bx + 12):
        if x <= bx + 4:
            c = ibu[7]
        elif x <= bx + 8:
            c = ibu[6]
        else:
            c = ibu[5]
        pset(img, x, by + 4, c)
    pset(img, bx + 12, by + 4, ibu[0])

    # Upper chiseled rim collar (y = by + 5) & undercut shadow (y = by + 6)
    for x in range(bx + 2, bx + 12):
        pset(img, x, by + 5, ibu[6] if x <= bx + 5 else (ibu[5] if x <= bx + 9 else ibu[4]))
        pset(img, x, by + 6, ibu[5] if x == bx + 2 else (ibu[3] if x <= bx + 7 else ibu[2]))
    pset(img, bx + 12, by + 5, ibu[0])
    pset(img, bx + 12, by + 6, ibu[0])

    # Main slab-sided stone body (y = by + 7 .. by + 18)
    for y in range(by + 7, by + 19):
        for x in range(bx + 2, bx + 12):
            if x == bx + 2:
                c = ibu[6] if y <= by + 13 else ibu[5]
            elif x == bx + 11:
                c = ibu[2]
            else:
                diag = (x - (bx + 3)) + (y - (by + 7))
                if diag <= 4:
                    c = ibu[5]
                elif diag <= 12:
                    c = ibu[4]
                else:
                    c = ibu[3]
            pset(img, x, y, c)
        pset(img, bx + 12, y, ibu[0])

    # Chiseled stone plinth base (y = by + 19 .. by + 20) & bottom outline (y = by + 21)
    for x in range(bx + 2, bx + 12):
        pset(img, x, by + 19, ibu[5] if x <= bx + 6 else (ibu[4] if x <= bx + 10 else ibu[2]))
        pset(img, x, by + 20, ibu[4] if x <= bx + 5 else (ibu[3] if x <= bx + 9 else ibu[1]))
        pset(img, x, by + 21, ibu[0])
    pset(img, bx + 12, by + 19, ibu[0])
    pset(img, bx + 12, by + 20, ibu[0])
    pset(img, bx + 12, by + 21, ibu[0])

    # Asymmetric weathered stone cracks/chisel marks (no symmetry, zero face shapes)
    if not is_right_box:
        pset(img, bx + 4, by + 18, ibu[2])
        pset(img, bx + 4, by + 17, ibu[2])
        pset(img, bx + 5, by + 16, ibu[2])
        pset(img, bx + 5, by + 17, ibu[5])
        pset(img, bx + 8, by + 10, ibu[3])
        pset(img, bx + 9, by + 10, ibu[5])
    else:
        pset(img, bx + 9, by + 12, ibu[2])
        pset(img, bx + 8, by + 13, ibu[2])
        pset(img, bx + 9, by + 13, ibu[5])
        pset(img, bx + 5, by + 17, ibu[3])
        pset(img, bx + 6, by + 17, ibu[5])


def draw_stone_scroll_pannier():
    """Draw 32x32 fa-stone-scroll-pannier:
    Two separate slab-sided grey stone saddlebag boxes joined across the top gap
    by a broad, thick brown leather yoke strap, each open box packed with several
    upright rolled parchment scrolls with plain paper ends.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]
    ibu = PALETTE["ibushi"]
    cha = PALETTE["cha"]
    yel = PALETTE["yellow"]

    # 1. Ground contact shadows under each separated saddlebag box (middle gap stays open)
    # Left box contact shadow (bx=1, by=7 -> bottom at y=28)
    pset(img, 14, 28, pav[0])
    for x in range(2, 15):
        pset(img, x, 29, ink[0] if 3 <= x <= 13 else pav[0])
    for x in range(5, 13):
        pset(img, x, 30, pav[0])

    # Right box contact shadow (bx=18, by=8 -> bottom at y=29)
    pset(img, 31, 29, pav[0])
    for x in range(19, 32):
        pset(img, x, 30, ink[0] if 20 <= x <= 30 else pav[0])
    for x in range(22, 30):
        pset(img, x, 31, pav[0])

    # 2. Back walls, side walls, and open dark cavities of both grey stone boxes
    draw_stone_box_back(img, bx=1, by=7, shaded_inner_side=False)
    draw_stone_box_back(img, bx=18, by=8, shaded_inner_side=True)

    # 3. Clusters of 4 upright parchment scrolls with plain paper ends in each box
    # Left box scrolls (varied heights y = 2..6, painted back-to-front)
    draw_upright_scroll(img, x0=2, width=4, y_top=4, y_bot=11)
    draw_upright_scroll(img, x0=8, width=4, y_top=5, y_bot=11)
    draw_upright_scroll(img, x0=4, width=5, y_top=2, y_bot=11, cord_y=7)
    draw_upright_scroll(img, x0=3, width=4, y_top=6, y_bot=11)

    # Right box scrolls (asymmetric varied heights y = 3..7, painted back-to-front)
    draw_upright_scroll(img, x0=19, width=4, y_top=5, y_bot=12)
    draw_upright_scroll(img, x0=24, width=5, y_top=3, y_bot=12)
    draw_upright_scroll(img, x0=21, width=4, y_top=4, y_bot=12, cord_y=8)
    draw_upright_scroll(img, x0=23, width=4, y_top=7, y_bot=12)

    # 4. Front slab stone faces & bevelled rims clipping the bottoms of the upright scrolls
    draw_stone_box_front(img, bx=1, by=7, is_right_box=False)
    draw_stone_box_front(img, bx=18, by=8, is_right_box=True)

    # 5. Thick saddle-leather yoke strap arching across the top gap (x = 10..21, y = 8..19)
    # Cast shadows of leather anchor tabs onto the stone walls
    pset(img, 11, 19, ibu[2])
    pset(img, 12, 19, ibu[2])
    pset(img, 19, 20, ibu[2])
    pset(img, 20, 20, ibu[2])
    for y in range(13, 19):
        pset(img, 22, y, ibu[2])

    # Top outline of arched leather yoke
    pset(img, 11, 9, cha[0])
    for x in range(12, 19):
        pset(img, x, 8, cha[0])
    pset(img, 19, 9, cha[0])
    pset(img, 20, 9, cha[0])

    # Broad 3/4 top leather plane (y = 9..11)
    for x in range(12, 19):
        c = cha[7] if 13 <= x <= 15 else (cha[6] if x <= 17 else cha[5])
        pset(img, x, 9, c)

    for x in range(11, 21):
        c = cha[6] if 12 <= x <= 15 else (cha[5] if x <= 18 else cha[4])
        pset(img, x, 10, c)

    for x in range(11, 21):
        # Subtle saddle-stitching highlights along front-top leather bevel
        if x in (13, 15, 17):
            c = cha[6]
        else:
            c = cha[5] if x <= 16 else cha[4]
        pset(img, x, 11, c)

    # Front thickness of central yoke arch spanning the gap (x = 13..18, y = 12..14)
    for x in range(13, 19):
        pset(img, x, 12, cha[3] if x <= 16 else cha[2])
        pset(img, x, 13, cha[2] if x <= 15 else cha[1])
    for x in range(14, 18):
        pset(img, x, 14, cha[0])

    # Left bolted leather anchor strap tab wrapping onto left stone box (x = 10..13, y = 11..18)
    for y in range(10, 18):
        pset(img, 10, y, cha[0])
    for y in range(12, 18):
        pset(img, 11, y, cha[5] if y <= 14 else cha[4])
        pset(img, 12, y, cha[4] if y <= 14 else cha[3])
    for y in range(14, 18):
        pset(img, 13, y, cha[0])
    pset(img, 11, 18, cha[0])
    pset(img, 12, 18, cha[0])
    # Brass saddle rivet on left anchor tab
    pset(img, 11, 15, yel[4])
    pset(img, 12, 15, yel[1])

    # Right bolted leather anchor strap tab wrapping onto right stone box (x = 18..21, y = 12..19)
    for y in range(14, 19):
        pset(img, 18, y, cha[0])
    for y in range(12, 19):
        pset(img, 19, y, cha[5] if y <= 15 else cha[4])
        pset(img, 20, y, cha[4] if y <= 15 else cha[3])
    for y in range(10, 19):
        pset(img, 21, y, cha[0])
    pset(img, 19, 19, cha[0])
    pset(img, 20, 19, cha[0])
    # Brass saddle rivet on right anchor tab
    pset(img, 19, 16, yel[4])
    pset(img, 20, 16, yel[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    valid_rgbs = build_valid_rgb_set()

    sprites = {
        "fa-giants-brass-canteen-cup": draw_brass_canteen_cup(),
        "fa-stone-scroll-pannier": draw_stone_scroll_pannier(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, valid_rgbs, expected_size=(32, 32))
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()