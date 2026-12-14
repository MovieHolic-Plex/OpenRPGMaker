import math
import os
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


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_gourd_lute_case():
    """32x48: Split ochre bottle gourd standing open as a lute case."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    Y = PAL["yellow"]
    FW = PAL["floorwood"]
    NV = PAL["navy"]
    CR = PAL["cream"]
    CD = PAL["cedar"]
    WD = PAL["wood"]
    DW = PAL["darkwood"]
    INK = PAL["ink"]

    # Ground contact shadow under both standing gourd halves
    fill_ellipse(img, 9.0, 44.2, 6.8, 2.2, INK[1])
    fill_ellipse(img, 22.0, 44.2, 7.2, 2.2, INK[1])
    fill_ellipse(img, 9.5, 44.0, 5.2, 1.4, INK[0])
    fill_ellipse(img, 21.5, 44.0, 5.6, 1.4, INK[0])
    hline(img, 13, 18, 44, INK[0])
    hline(img, 12, 19, 45, INK[1])

    # --- LEFT HALF: Open ochre bottle-gourd shell lined in indigo felt ---
    left_outer = {
        5: (7, 11),
        6: (6, 13),
        7: (5, 14),
        8: (4, 14),
        9: (4, 15),
        10: (4, 15),
        11: (4, 15),
        12: (4, 15),
        13: (4, 15),
        14: (4, 15),
        15: (5, 15),
        16: (6, 15),
        17: (6, 15),
        18: (6, 15),
        19: (5, 15),
        20: (4, 15),
        21: (3, 15),
        22: (2, 15),
        23: (2, 15),
        24: (1, 15),
        25: (1, 15),
        26: (1, 15),
        27: (1, 15),
        28: (1, 15),
        29: (1, 15),
        30: (1, 15),
        31: (1, 15),
        32: (1, 15),
        33: (1, 15),
        34: (1, 15),
        35: (1, 15),
        36: (2, 15),
        37: (2, 15),
        38: (3, 15),
        39: (3, 15),
        40: (4, 15),
        41: (5, 14),
        42: (6, 13),
        43: (8, 11),
    }

    # Fill exterior ochre shell volume of left half (3/4 top dome + left shoulder + front bottom bowl)
    for y, (x0, x1) in left_outer.items():
        for x in range(x0, x1 + 1):
            if y <= 8:
                # 3/4 top dome plane catching top-left sun
                if x <= x0 + 2 and y <= 7:
                    col = Y[5]
                elif x <= 11:
                    col = Y[4]
                else:
                    col = Y[3]
            elif 19 <= y <= 26:
                # Broad rounded upper shoulder of lower gourd bulb (3/4 top-facing curve)
                if x <= x0 + 2:
                    col = Y[5] if y <= 23 else Y[4]
                elif x <= x0 + 4:
                    col = Y[4]
                else:
                    col = Y[3]
            elif y >= 37:
                # 3/4 curved front-bottom gourd bowl wall
                if y <= 38:
                    col = Y[3] if x < 11 else Y[2]
                elif y <= 40:
                    col = Y[2] if x < 11 else Y[1]
                else:
                    col = Y[1] if x < 10 else FW[1]
            else:
                col = Y[3] if x <= x0 + 2 else Y[2]
            px(img, x, y, col)

    # Subtle vertical gourd rib lines on lower left exterior bowl
    for rx, ry in [(5, 39), (5, 40), (8, 40), (8, 41), (11, 39), (11, 40)]:
        px(img, rx, ry, FW[2])

    # Outline left gourd shell in darkest ochre Y[0]
    for y, (x0, x1) in left_outer.items():
        px(img, x0, y, Y[0])
        px(img, x1, y, Y[0])
        if y - 1 not in left_outer:
            hline(img, x0, x1, y, Y[0])
        else:
            px0, px1 = left_outer[y - 1]
            for x in range(x0, px0):
                px(img, x, y, Y[0])
            for x in range(px1 + 1, x1 + 1):
                px(img, x, y, Y[0])
        if y + 1 not in left_outer:
            hline(img, x0, x1, y, Y[0])
        else:
            nx0, nx1 = left_outer[y + 1]
            for x in range(x0, nx0):
                px(img, x, y, Y[0])
            for x in range(nx1 + 1, x1 + 1):
                px(img, x, y, Y[0])

    # Curled dried gourd stem on top of left half (y=1..5)
    for sx, sy, sc in [
        (7, 2, FW[0]), (8, 1, FW[0]), (9, 1, FW[0]), (10, 2, FW[0]),
        (8, 2, FW[4]), (9, 2, FW[3]),
        (8, 3, FW[0]), (9, 3, FW[4]), (10, 3, FW[2]), (11, 3, FW[0]),
        (8, 4, FW[0]), (9, 4, FW[3]), (10, 4, FW[2]), (11, 4, FW[0]),
        (9, 5, FW[2]), (10, 5, FW[1]),
    ]:
        px(img, sx, sy, sc)

    # Cut gourd pith rim & recessed INDIGO FELT cavity in left half
    left_inner = {
        9: (8, 12),
        10: (7, 13),
        11: (7, 13),
        12: (7, 13),
        13: (7, 13),
        14: (7, 13),
        15: (8, 13),
        16: (9, 13),
        17: (9, 13),
        18: (9, 13),
        19: (9, 13),
        20: (8, 13),
        21: (7, 13),
        22: (6, 13),
        23: (6, 13),
        24: (5, 13),
        25: (5, 13),
        26: (5, 13),
        27: (5, 13),
        28: (5, 13),
        29: (5, 13),
        30: (5, 13),
        31: (5, 13),
        32: (5, 13),
        33: (5, 13),
        34: (6, 13),
        35: (6, 13),
        36: (7, 12),
        37: (8, 11),
    }

    # Draw 1px cut pith rim around the indigo felt cavity
    hline(img, 8, 12, 8, Y[3])
    hline(img, 8, 11, 38, CR[4])
    for y, (ix0, ix1) in left_inner.items():
        px(img, ix0 - 1, y, Y[4] if y < 24 else CR[4])
        px(img, ix1 + 1, y, CR[4])

    # Fill plush indigo felt cavity (recessed shadow top-left, lit concave cushion bottom-right)
    for y, (ix0, ix1) in left_inner.items():
        for x in range(ix0, ix1 + 1):
            if y == 9 or x == ix0:
                col = NV[0] if (y <= 11 or y in (20, 21, 22)) else NV[1]
            elif x == ix0 + 1 or y == 10:
                col = NV[1] if y < 25 else NV[2]
            elif x >= ix1 - 1 and (11 <= y <= 14 or 25 <= y <= 34):
                col = NV[4]
            else:
                col = NV[3] if y >= 24 else NV[2]
            px(img, x, y, col)

    # Molded lute-silhouette felt recess and soft velvet sheen inside indigo lining
    for vx, vy in [(11, 12), (11, 13), (12, 27), (12, 28), (12, 29), (12, 30), (11, 31), (11, 32)]:
        px(img, vx, vy, NV[5])
    for cx, cy in [(8, 25), (7, 26), (7, 27), (7, 28), (7, 29), (7, 30), (8, 31), (9, 32)]:
        px(img, cx, cy, NV[1])

    # Small brass latch on outer left edge
    px(img, 0, 28, Y[0])
    px(img, 0, 29, Y[0])
    px(img, 1, 28, Y[5])
    px(img, 1, 29, Y[3])

    # --- RIGHT HALF: Open gourd cradle with lute & short rising neck ---
    right_outer = {
        10: (17, 25),
        11: (16, 26),
        12: (16, 26),
        13: (16, 26),
        14: (16, 26),
        15: (16, 25),
        16: (16, 24),
        17: (16, 24),
        18: (16, 24),
        19: (16, 25),
        20: (16, 26),
        21: (16, 27),
        22: (16, 28),
        23: (16, 28),
        24: (16, 29),
        25: (16, 29),
        26: (16, 29),
        27: (16, 29),
        28: (16, 29),
        29: (16, 29),
        30: (16, 29),
        31: (16, 29),
        32: (16, 29),
        33: (16, 29),
        34: (16, 29),
        35: (16, 29),
        36: (16, 28),
        37: (16, 28),
        38: (16, 27),
        39: (16, 27),
        40: (16, 26),
        41: (17, 25),
        42: (18, 24),
        43: (20, 22),
    }

    for y, (x0, x1) in right_outer.items():
        for x in range(x0, x1 + 1):
            if y <= 11:
                col = Y[4] if x < 22 else Y[3]
            elif 19 <= y <= 25 and x >= x1 - 3:
                # 3/4 top-right shoulder of right lower gourd bulb
                col = Y[3] if x < x1 - 1 else Y[2]
            elif y >= 37:
                # 3/4 front-bottom curved ochre gourd bowl in front of lute base
                if y == 37:
                    col = Y[3] if x < 23 else Y[2]
                elif y <= 39:
                    col = Y[2] if x < 23 else Y[1]
                else:
                    col = Y[1] if x < 21 else FW[1]
            else:
                col = Y[2] if x < x1 - 2 else Y[1]
            px(img, x, y, col)

    # Outline right gourd shell in Y[0]
    for y, (x0, x1) in right_outer.items():
        px(img, x0, y, Y[0])
        px(img, x1, y, Y[0])
        if y - 1 not in right_outer:
            hline(img, x0, x1, y, Y[0])
        else:
            px0, px1 = right_outer[y - 1]
            for x in range(x0, px0):
                px(img, x, y, Y[0])
            for x in range(px1 + 1, x1 + 1):
                px(img, x, y, Y[0])
        if y + 1 not in right_outer:
            hline(img, x0, x1, y, Y[0])
        else:
            nx0, nx1 = right_outer[y + 1]
            for x in range(x0, nx0):
                px(img, x, y, Y[0])
            for x in range(nx1 + 1, x1 + 1):
                px(img, x, y, Y[0])

    # Pith cut rim and indigo felt lining peek inside right gourd half
    hline(img, 17, 24, 11, CR[4])
    for y in range(12, 20):
        rx1 = right_outer[y][1]
        px(img, 17, y, CR[4])
        px(img, rx1 - 1, y, Y[3])
        for x in range(18, rx1 - 1):
            px(img, x, y, NV[1] if x < 21 else NV[2])
    for y in range(20, 36):
        rx1 = right_outer[y][1]
        px(img, rx1 - 1, y, Y[3] if y < 27 else Y[2])
        for x in range(17, rx1 - 1):
            px(img, x, y, NV[0] if x == 17 else NV[1])

    # --- THE LUTE nestled inside right half with SHORT NECK rising above ---
    # Lute pear-shaped spruce soundboard (y=20..36)
    lute_body = {
        20: (20, 23),
        21: (19, 24),
        22: (18, 25),
        23: (18, 26),
        24: (17, 26),
        25: (17, 27),
        26: (17, 27),
        27: (17, 27),
        28: (17, 27),
        29: (17, 27),
        30: (17, 27),
        31: (17, 27),
        32: (17, 27),
        33: (18, 26),
        34: (18, 26),
        35: (19, 25),
    }
    for y, (lx0, lx1) in lute_body.items():
        for x in range(lx0, lx1 + 1):
            if x == lx0 or x == lx1 or y == 20:
                col = WD[1] if x == lx0 else WD[0]
            else:
                if x <= 21 and y <= 28:
                    col = CR[5]
                elif x <= 23 and y <= 31:
                    col = CR[4]
                elif x <= 24:
                    col = CD[5]
                else:
                    col = CD[4]
            px(img, x, y, col)

    # Carved rosette soundhole (centered around x=22, y=27)
    rect(img, 20, 26, 24, 29, CD[4])
    rect(img, 21, 26, 23, 29, DW[0])
    rect(img, 20, 27, 24, 28, DW[0])
    px(img, 22, 27, Y[4])
    px(img, 22, 28, CD[5])
    px(img, 20, 26, Y[3])
    px(img, 24, 26, Y[3])
    px(img, 20, 29, Y[3])
    px(img, 24, 29, Y[3])

    # Lute bridge at y=33..34
    hline(img, 19, 25, 33, DW[1])
    hline(img, 20, 24, 34, DW[0])
    hline(img, 20, 23, 33, CR[5])

    # Lute short neck rising through upper gourd and projecting above (y=9..20)
    for y in range(9, 21):
        px(img, 19, y, WD[0])
        px(img, 20, y, WD[5] if y < 15 else WD[4])  # lit left neck cheek
        px(img, 21, y, DW[2])
        px(img, 22, y, DW[1])
        px(img, 23, y, DW[1])
        px(img, 24, y, DW[0])

    # Frets across the short neck
    for fy in (11, 14, 17, 19):
        hline(img, 21, 23, fy, CD[5])

    # Bone nut at y=9
    hline(img, 20, 23, 9, CR[6])

    # 3/4 top-planed angled lute pegbox (y=2..8, rising proudly above right half)
    hline(img, 20, 23, 2, WD[0])
    for y in (3, 4):
        px(img, 19, y, WD[0])
        px(img, 20, y, WD[6])  # bright 3/4 top plane of peghead
        px(img, 21, y, WD[6] if y == 3 else WD[5])
        px(img, 22, y, WD[5])
        px(img, 23, y, WD[4])
        px(img, 24, y, WD[0])
    for y in range(5, 9):
        px(img, 19, y, WD[0])
        px(img, 20, y, WD[4])
        px(img, 21, y, DW[0])  # recessed pegbox string trough
        px(img, 22, y, DW[0])
        px(img, 23, y, WD[3])
        px(img, 24, y, DW[0])

    # 4 carved tuning pegs jutting horizontally from the pegbox
    for py in (4, 7):
        # Left pegs (lit from top-left)
        px(img, 17, py, Y[5])
        px(img, 18, py, Y[4])
        px(img, 16, py, WD[0])
        px(img, 17, py + 1, WD[0])
        px(img, 18, py + 1, WD[0])
        # Right pegs
        px(img, 25, py, Y[4])
        px(img, 26, py, Y[3])
        px(img, 27, py, WD[0])
        px(img, 25, py + 1, WD[0])
        px(img, 26, py + 1, WD[0])

    # Strings running from nut down to bridge
    for y in range(10, 33):
        if y not in (11, 14, 17, 19):
            px(img, 21, y, CR[5] if y % 2 == 0 else CR[3])
            px(img, 23, y, CR[4] if y % 2 == 0 else CR[2])

    # Re-assert curved front-bottom lip of right gourd overlapping lute bottom (y=36..37)
    hline(img, 17, 27, 36, CR[4])
    px(img, 17, 36, Y[4])
    px(img, 27, 36, Y[3])
    for rx, ry in [(19, 39), (19, 40), (22, 40), (22, 41), (25, 39), (25, 40)]:
        px(img, rx, ry, FW[2])

    # Matching right brass clasp bit
    px(img, 30, 28, Y[0])
    px(img, 30, 29, Y[0])
    px(img, 29, 28, Y[4])
    px(img, 29, 29, Y[2])

    # Brass hinges along center spine (x=14..16)
    for hy in (14, 32):
        rect(img, 14, hy, 16, hy + 1, Y[1])
        px(img, 15, hy, Y[5])
        px(img, 14, hy, Y[4])
        px(img, 16, hy + 1, Y[0])

    return img


def draw_scale_plate(img, x0, y0, x1, y1, c_hi, c_mid, c_sh, c_crease, c_out, top_outline=False, bot_outline=False):
    """Draws an overlapping carved sandstone scale plate facing left (overlapping rightward)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Rounded right trailing edge corner skip on larger plates
            if (x == x1 and (y == y0 or y == y1)) and (x1 - x0 >= 3 and y1 - y0 >= 3):
                continue
            if x == x1 or y == y1 or (x == x1 - 1 and (y == y0 or y == y1) and (x1 - x0 >= 3 and y1 - y0 >= 3)):
                col = c_crease
            elif x == x0 or y == y0:
                col = c_hi
            elif x <= x0 + 1 and y <= y0 + 1:
                col = c_hi
            elif y >= y1 - 1 or x >= x1 - 1:
                col = c_sh
            else:
                col = c_mid
            px(img, x, y, col)
    if top_outline:
        for x in range(x0, x1 + 1):
            if not (x == x1 and (x1 - x0 >= 3 and y1 - y0 >= 3)):
                px(img, x, y0, c_out)
                if y0 + 1 <= y1:
                    px(img, x, y0 + 1, c_hi)
    if bot_outline:
        for x in range(x0, x1 + 1):
            if not (x == x1 and (x1 - x0 >= 3 and y1 - y0 >= 3)):
                px(img, x, y1, c_out)


def draw_pangolin_statue():
    """48x32: Sandstone pangolin statue crossing a low rectangular plinth."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    CD = PAL["cedar"]
    CR = PAL["cream"]
    INK = PAL["ink"]

    # --- Ground Contact Shadow under low rectangular plinth ---
    rect(img, 3, 28, 45, 29, INK[0])
    hline(img, 4, 44, 30, INK[1])
    px(img, 2, 28, INK[1])
    px(img, 2, 29, INK[1])
    px(img, 46, 28, INK[1])
    px(img, 46, 29, INK[1])
    vline(img, 45, 25, 27, INK[1])

    # --- Low Rectangular Sandstone Plinth (3/4 top-down: top y=17..23, front y=24..28) ---
    # Top slab (7px visible depth)
    hline(img, 3, 43, 17, CR[0])
    for y in range(18, 24):
        px(img, 2, y, CR[0])
        px(img, 44, y, CR[0])
        for x in range(3, 44):
            if y == 18 and x < 34:
                col = CR[5]
            elif x < 18:
                col = CR[5] if y < 21 else CR[4]
            elif x < 34:
                col = CR[4]
            else:
                col = CR[3]
            px(img, x, y, col)

    # Top bevel edge at y=23
    hline(img, 3, 28, 23, CR[5])
    hline(img, 29, 43, 23, CR[4])
    # Top slab masonry joints & small weathered stone chips
    vline(img, 15, 18, 23, CR[2])
    vline(img, 31, 18, 23, CR[2])
    px(img, 16, 18, CR[5])
    px(img, 32, 18, CR[4])
    px(img, 38, 18, CR[2])
    px(img, 39, 17, CR[1])

    # Front vertical face of plinth (y=24..28)
    for y in range(24, 28):
        px(img, 2, y, CR[0])
        px(img, 44, y, CR[0])
        for x in range(3, 44):
            if y == 24:
                col = CR[3] if x < 24 else CR[2]
            elif y == 25:
                col = CR[2] if x < 28 else CR[1]
            elif y == 26:
                # Carved horizontal plinth groove
                col = CR[1] if x < 30 else CR[0]
            else:
                col = CR[2] if x < 16 else CR[1]
            px(img, x, y, col)
    hline(img, 3, 43, 28, CR[0])
    # Corner chamfers & vertical masonry block seams on front face
    px(img, 2, 18, (0, 0, 0, 0))
    px(img, 3, 18, CR[0])
    px(img, 44, 18, (0, 0, 0, 0))
    px(img, 43, 18, CR[0])
    vline(img, 15, 24, 27, CR[1])
    px(img, 15, 26, CR[0])
    vline(img, 31, 24, 27, CR[0])
    px(img, 6, 28, CR[1])
    px(img, 22, 24, CR[4])

    # Cast shadow of the pangolin statue across the plinth top plane
    hline(img, 7, 30, 20, CR[1])
    hline(img, 9, 36, 21, CR[1])
    hline(img, 11, 42, 22, CR[2])
    hline(img, 14, 27, 19, CR[1])
    rect(img, 10, 20, 27, 21, CR[1])
    hline(img, 30, 43, 21, CR[1])

    # --- CARVED SANDSTONE PANGOLIN STATUE ---
    # 1. Far-side tucked legs (3/4 depth)
    rect(img, 7, 16, 9, 19, CD[1])
    vline(img, 6, 17, 19, CD[0])
    hline(img, 7, 9, 19, CD[0])
    rect(img, 20, 17, 22, 20, CD[1])
    hline(img, 20, 22, 20, CD[0])

    # 2. Recessed carved sandstone underbelly arch
    rect(img, 12, 15, 25, 18, CD[1])
    hline(img, 14, 23, 18, CD[0])

    # 3. Near-side carved foreleg (with curled pangolin claws) & sturdy hind leg
    # Foreleg (x=10..14, y=16..21)
    rect(img, 10, 16, 14, 20, CD[3])
    vline(img, 11, 16, 19, CD[4])
    vline(img, 14, 17, 20, CD[2])
    vline(img, 10, 17, 20, CD[0])
    vline(img, 14, 18, 20, CD[0])
    hline(img, 10, 13, 21, CD[0])
    px(img, 11, 20, CD[4])
    px(img, 12, 20, CD[0])  # claw groove
    px(img, 13, 20, CD[3])

    # Hind leg (x=23..28, y=16..22)
    rect(img, 24, 16, 28, 21, CD[3])
    vline(img, 24, 17, 20, CD[4])
    vline(img, 27, 17, 21, CD[2])
    vline(img, 23, 18, 21, CD[0])
    vline(img, 28, 17, 21, CD[0])
    hline(img, 23, 27, 22, CD[0])
    px(img, 23, 20, CD[4])
    px(img, 23, 21, CD[3])
    px(img, 25, 21, CD[0])  # toe groove

    # 4. Long Tapered Segmented Tail (drawn tip-to-base so anterior rings overlap posterior rings!)
    # Tip segment (x=42..46, y=18..21) - overhangs right edge of plinth slightly
    hline(img, 43, 46, 18, CD[0])
    hline(img, 42, 45, 19, CD[4])
    px(img, 46, 19, CD[0])
    hline(img, 42, 45, 20, CD[2])
    px(img, 46, 20, CD[0])
    hline(img, 42, 45, 21, CD[0])

    # Tail Segment 4 (x=39..43, y=16..21)
    draw_scale_plate(img, 39, 16, 43, 21, CD[5], CD[4], CD[2], CD[1], CD[0], top_outline=True, bot_outline=True)
    # Tail Segment 3 (x=36..40, y=14..21)
    draw_scale_plate(img, 36, 14, 40, 21, CD[5], CD[4], CD[2], CD[1], CD[0], top_outline=True, bot_outline=True)
    # Tail Segment 2 (x=33..37, y=11..20) - split into upper ridge & lower scale
    draw_scale_plate(img, 33, 15, 37, 20, CD[4], CD[3], CD[2], CD[1], CD[0], top_outline=False, bot_outline=True)
    draw_scale_plate(img, 33, 11, 37, 16, CD[5], CD[4], CD[3], CD[1], CD[0], top_outline=True, bot_outline=False)
    # Tail Segment 1 / Base (x=29..34, y=8..19) - 2 descending courses bridging from the 3 body tiers
    draw_scale_plate(img, 29, 14, 34, 19, CD[4], CD[3], CD[2], CD[1], CD[0], top_outline=False, bot_outline=True)
    draw_scale_plate(img, 29, 8, 34, 14, CD[6], CD[4], CD[3], CD[1], CD[0], top_outline=True, bot_outline=False)

    # 5. THREE BROAD TIERS OF CARVED SCALES on arched body (drawn Tier 3 -> Tier 2 -> Tier 1, right-to-left)
    # TIER 3: Lower Skirt / Flank Tier (5 broad overlapping carved plates)
    tier3_plates = [
        (25, 13, 30, 18),
        (21, 12, 26, 17),
        (17, 12, 22, 17),
        (13, 12, 18, 17),
        (10, 13, 14, 17),
    ]
    for x0, y0, x1, y1 in tier3_plates:
        draw_scale_plate(img, x0, y0, x1, y1, CD[5], CD[3], CD[2], CD[1], CD[0], top_outline=False, bot_outline=True)

    # TIER 2: Middle Flank Tier (5 broad staggered carved plates)
    tier2_plates = [
        (25, 9, 30, 14),
        (21, 8, 26, 13),
        (17, 7, 22, 12),
        (13, 7, 18, 12),
        (10, 9, 14, 13),
    ]
    for x0, y0, x1, y1 in tier2_plates:
        draw_scale_plate(img, x0, y0, x1, y1, CD[5], CD[4], CD[3], CD[1], CD[0], top_outline=False, bot_outline=False)
        # Extra crisp dark undercut line at bottom of Tier 2 so all 3 tiers read unmistakably
        hline(img, x0, x1 - 1, y1, CD[1])

    # TIER 1: Broad Dorsal Crown Tier (3/4 Top Plane of arched back! 5 wide sunlit plates)
    tier1_plates = [
        (25, 5, 30, 10),
        (21, 3, 26, 8),
        (17, 2, 22, 7),
        (13, 3, 18, 8),
        (10, 5, 14, 9),
    ]
    for x0, y0, x1, y1 in tier1_plates:
        draw_scale_plate(img, x0, y0, x1, y1, CD[6], CD[5], CD[4], CD[1], CD[0], top_outline=True, bot_outline=False)
        hline(img, x0, x1 - 1, y1, CD[2])
        px(img, x1 - 1, y1, CD[1])

    # 6. Sleek Tapered Pangolin Head & Snout (left side x=2..11, y=8..17)
    head_rows = {
        8: (8, 10),
        9: (7, 10),
        10: (6, 10),
        11: (5, 10),
        12: (4, 10),
        13: (3, 10),
        14: (2, 10),
        15: (2, 9),
        16: (4, 8),
    }
    for y, (hx0, hx1) in head_rows.items():
        for x in range(hx0, hx1 + 1):
            if y <= 11:
                col = CD[6] if x <= hx0 + 2 else CD[5]  # 3/4 top brow & nasal bridge
            elif y <= 13:
                col = CD[5] if x <= hx0 + 2 else CD[4]
            elif y == 14:
                col = CD[4] if x <= 5 else CD[3]
            else:
                col = CD[2]
            px(img, x, y, col)

    # Smooth sandstone outline around snout & head
    for ox, oy in [
        (8, 8), (9, 8), (7, 9), (6, 10), (5, 11), (4, 12), (3, 13), (2, 14),
        (1, 14), (1, 15), (2, 16), (3, 16), (4, 17), (5, 17), (6, 17), (7, 17), (8, 16), (9, 16),
    ]:
        px(img, ox, oy, CD[0])
    # Brow hood overlap crease & carved slit eye
    vline(img, 10, 8, 14, CD[1])
    px(img, 10, 7, CD[0])
    px(img, 6, 12, CD[0])
    px(img, 7, 12, CD[1])
    px(img, 7, 13, CD[5])  # lower lid highlight
    px(img, 3, 15, CD[1])  # nostril notch

    return img


def draw_bread_satchel():
    """32x32: Freestanding crescent pita-profile tan leather satchel, thick green flap, pooled red strap."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CH = PAL["cha"]
    GR = PAL["green"]
    RD = PAL["red"]
    YL = PAL["yellow"]
    WD = PAL["wood"]
    INK = PAL["ink"]

    # --- Ground Contact Shadow under satchel base & pooled red strap ---
    fill_ellipse(img, 16.0, 26.5, 12.5, 3.3, INK[1])
    fill_ellipse(img, 16.0, 26.2, 10.5, 2.3, INK[0])
    hline(img, 7, 25, 29, INK[0])
    hline(img, 9, 24, 30, INK[1])

    # --- Side Drops of Red Shoulder Strap (behind/flanking satchel body) ---
    # Left strap drop from D-ring (x=2..4, y=14..25)
    for y in range(14, 26):
        px(img, 2, y, RD[0])
        px(img, 3, y, RD[4] if y < 21 else RD[3])
        px(img, 4, y, RD[2] if y < 22 else RD[1])
        if y >= 18:
            px(img, 5, y, RD[0])
    # Right strap drop from D-ring (x=27..29, y=15..26)
    for y in range(15, 26):
        px(img, 27, y, RD[0])
        px(img, 28, y, RD[3] if y < 21 else RD[2])
        px(img, 29, y, RD[1])
        px(img, 30, y, RD[0])

    # --- Back Ribbon Loop of Pooled Red Strap right under satchel base (y=23..26) ---
    for x in range(4, 28):
        by = 24 if 8 <= x <= 23 else 25
        px(img, x, by - 1, RD[0])
        px(img, x, by, RD[2] if x > 15 else RD[3])
        px(img, x, by + 1, RD[1])

    # --- Freestanding Crescent Open-Pita Tan Leather Satchel (y=4..24, x=3..28) ---
    # Upturned crescent horns at y=4..6, wide plump pita belly below
    satchel_rows = {
        4: [(5, 7), (24, 26)],
        5: [(4, 9), (22, 27)],
        6: [(4, 27)],
        7: [(3, 28)],
        8: [(3, 28)],
        9: [(3, 28)],
        10: [(3, 28)],
        11: [(3, 28)],
        12: [(3, 28)],
        13: [(3, 28)],
        14: [(3, 28)],
        15: [(4, 27)],
        16: [(4, 27)],
        17: [(5, 26)],
        18: [(5, 26)],
        19: [(6, 25)],
        20: [(7, 24)],
        21: [(8, 23)],
        22: [(10, 21)],
        23: [(12, 19)],
    }

    # Fill base tan leather body with top-left 3D crescent shading
    for y, spans in satchel_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                if x <= 11 and y <= 15:
                    col = CH[7] if (x <= 7 and y <= 11) else CH[6]
                elif x <= 18 and y <= 18:
                    col = CH[6] if (x + y < 27) else CH[5]
                elif x <= 23 and y <= 20:
                    col = CH[5] if y < 17 else CH[4]
                else:
                    col = CH[3] if (x >= 25 or y >= 21) else CH[4]
                if y >= 22:
                    col = CH[3] if x < 16 else CH[2]
                px(img, x, y, col)

    # Outer outline of crescent tan leather body in CH[0]
    row_sets = {}
    for y, spans in satchel_rows.items():
        s = set()
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                s.add(x)
        row_sets[y] = s

    for y, s in row_sets.items():
        for x in s:
            if (
                (x - 1 not in s)
                or (x + 1 not in s)
                or (y - 1 not in row_sets or x not in row_sets[y - 1])
                or (y + 1 not in row_sets or x not in row_sets[y + 1])
            ):
                px(img, x, y, CH[0])

    # Carve concave crescent dip along the top back rim between the two horns (x=10..21 at y=6)
    for x in range(10, 22):
        px(img, x, 6, (0, 0, 0, 0))
        px(img, x, 7, CH[0])
    px(img, 9, 6, CH[0])
    px(img, 22, 6, CH[0])
    # Rolled sunlit leather bevel along back rim inside the crescent horns
    hline(img, 5, 8, 5, CH[7])
    px(img, 9, 7, CH[6])
    hline(img, 10, 21, 8, CH[6])
    px(img, 22, 7, CH[5])
    hline(img, 23, 26, 5, CH[6])

    # --- Open Pita Top Slit Pocket (3/4 top-down elliptical crescent opening, y=6..13) ---
    slit_spans = {
        6: (6, 7, 24, 25),
        7: (6, 8, 23, 25),
        8: (6, 25),
        9: (7, 24),
        10: (8, 23),
        11: (9, 22),
        12: (11, 20),
    }
    for y, sp in slit_spans.items():
        if len(sp) == 4:
            for x in range(sp[0], sp[1] + 1):
                px(img, x, y, WD[0])
            for x in range(sp[2], sp[3] + 1):
                px(img, x, y, CH[1])
        else:
            for x in range(sp[0], sp[1] + 1):
                # Dark open pita interior, slightly warmer on inner-right pocket wall catching top-left light
                if x >= sp[1] - 2 and y >= 8:
                    col = CH[2]
                elif x <= sp[0] + 2:
                    col = WD[0]
                else:
                    col = CH[1]
                px(img, x, y, col)

    # --- Thick Green Flap Arching over Back Rim & Tucked Down into the Top Slit (x=10..21, y=5..13) ---
    # Top silhouette of thick arched green flap rising slightly out of center saddle (y=5..6)
    hline(img, 11, 20, 5, GR[0])
    px(img, 10, 6, GR[0])
    px(img, 21, 6, GR[0])

    # 3/4 Top plane of thick green flap (y=6..10) + downward tucking front fold (y=11..12)
    for y in range(6, 13):
        px(img, 10, y, GR[0])  # left outer edge outline
        px(img, 21, y, GR[0])  # right outer edge outline
        for x in range(11, 21):
            if x == 11:
                # Visible 2px thick rolled left flap edge catching top-left highlight!
                col = GR[5] if y <= 9 else GR[4]
            elif x == 12 and y <= 8:
                col = GR[5]
            elif y <= 8:
                # Broad lit 3/4 top plane of green flap
                col = GR[4] if x <= 17 else GR[3]
            elif y <= 10:
                # Front roll of thick flap bending downward
                col = GR[3] if x <= 17 else GR[2]
            else:
                # Shaded vertical part tucked snugly down inside the open pita slit!
                col = GR[2] if x <= 15 else GR[1]
            px(img, x, y, col)

    # Subtle fabric rib/stitch detail on the thick green flap
    vline(img, 19, 6, 11, GR[2])
    vline(img, 20, 7, 12, GR[1])
    px(img, 13, 7, GR[5])
    px(img, 16, 10, GR[2])

    # --- Curved Front Crescent Lip of the Open Pita Slit (wrapping in front of the tucked flap!) ---
    front_lip = [
        (5, 6), (6, 8), (7, 10), (8, 11), (9, 12), (10, 12),
        (11, 13), (12, 13), (13, 13), (14, 13), (15, 13), (16, 13), (17, 13), (18, 13), (19, 13), (20, 13),
        (21, 12), (22, 12), (23, 11), (24, 10), (25, 8), (26, 6),
    ]
    for lx, ly in front_lip:
        # Dark tucking crease right behind the front leather lip where the green flap enters the slit
        if 10 <= lx <= 21:
            px(img, lx, ly - 1, GR[0])
        # Bright rolled tan leather lip edge in front
        px(img, lx, ly, CH[7] if lx <= 16 else CH[6])
        if 9 <= lx <= 22:
            px(img, lx, ly + 1, CH[6] if lx <= 16 else CH[5])

    # Saddle-stitch dotted seam following the crescent belly curve + small center leather tab
    stitch_pts = [
        (6, 15), (7, 17), (9, 19), (11, 20), (13, 21), (16, 21), (18, 21), (20, 20), (22, 19), (24, 17), (25, 15)
    ]
    for sx, sy in stitch_pts:
        px(img, sx, sy, CH[3])
        if sx < 18:
            px(img, sx, sy - 1, CH[7] if sx < 13 else CH[6])

    # Small stitched leather keeper diamond on front belly (x=15..16, y=16..18)
    rect(img, 15, 16, 16, 18, CH[4])
    px(img, 15, 16, CH[7])
    px(img, 16, 18, CH[2])

    # Brass D-rings attaching shoulder strap on left and right sides
    px(img, 2, 13, YL[0])
    px(img, 3, 13, YL[5])
    px(img, 3, 14, YL[3])
    px(img, 28, 14, YL[4])
    px(img, 28, 15, YL[3])
    px(img, 29, 14, YL[0])

    # --- Pooled Red Shoulder Strap Coils on the Ground Below (y=24..29, x=4..28) ---
    # Left curled ribbon fold (x=4..12, y=24..28)
    hline(img, 5, 10, 24, RD[0])
    hline(img, 4, 11, 25, RD[4])
    px(img, 6, 25, RD[5])
    px(img, 7, 25, RD[5])
    px(img, 3, 25, RD[0])
    hline(img, 5, 12, 26, RD[3])
    px(img, 4, 26, RD[0])
    hline(img, 6, 11, 27, RD[0])

    # Broad front undulating pooled strap wave (x=8..27, y=25..29) overlapping the left fold
    wave_y = {
        8: 26, 9: 26, 10: 27, 11: 27, 12: 27, 13: 27, 14: 27, 15: 27,
        16: 27, 17: 26, 18: 26, 19: 26, 20: 26, 21: 26, 22: 26, 23: 26,
        24: 25, 25: 25, 26: 25, 27: 25,
    }
    for x, wy in wave_y.items():
        px(img, x, wy - 1, RD[0])  # crisp top ribbon outline
        px(img, x, wy, RD[5] if 10 <= x <= 14 else (RD[4] if x < 21 else RD[3]))  # lit top plane of flat strap
        px(img, x, wy + 1, RD[3] if x < 17 else RD[2])  # ribbon thickness
        px(img, x, wy + 2, RD[0])  # bottom contact outline
    px(img, 7, 27, RD[0])
    px(img, 7, 28, RD[0])
    px(img, 28, 25, RD[2])
    px(img, 28, 26, RD[0])

    # Small brass adjustment buckle resting on the pooled red strap (x=18..20, y=25..28)
    rect(img, 18, 25, 20, 28, YL[0])
    px(img, 18, 26, YL[5])
    px(img, 19, 25, YL[5])
    px(img, 20, 26, YL[3])
    px(img, 18, 27, YL[4])
    px(img, 19, 27, YL[3])
    px(img, 19, 26, RD[3])  # red strap passing through brass buckle

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-bottle-gourd-lute-case", (32, 48), draw_gourd_lute_case),
        ("fa-sandstone-pangolin-statue", (48, 32), draw_pangolin_statue),
        ("fa-caravan-bread-satchel", (32, 32), draw_bread_satchel),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()