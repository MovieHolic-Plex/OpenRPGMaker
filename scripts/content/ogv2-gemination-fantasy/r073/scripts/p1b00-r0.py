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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def draw_butter_churn():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    cop = PAL["orange"]
    shd = PAL["asphalt"]

    # 1. Contact shadow (opaque dark ramp shades)
    hline(img, 3, 25, 29, shd[1])
    hline(img, 2, 26, 28, shd[1])
    hline(img, 3, 6, 28, shd[0])
    hline(img, 22, 25, 28, shd[0])
    hline(img, 8, 20, 27, shd[1])
    hline(img, 9, 19, 27, shd[0])
    hline(img, 10, 18, 26, shd[1])

    # 2. Left black iron A-frame foot (x=2..5, y=12..28)
    # Top bearing block
    hline(img, 3, 5, 12, kuro[0])
    hline(img, 3, 5, 13, kuro[4])
    px(img, 2, 13, kuro[0])
    for y in range(14, 18):
        px(img, 2, y, kuro[0])
        px(img, 3, y, kuro[3])
        px(img, 4, y, kuro[2])
        px(img, 5, y, kuro[0])
    # Splayed iron legs & cross-brace
    for y in range(18, 26):
        px(img, 2, y, kuro[0])
        px(img, 3, y, kuro[3] if y < 23 else kuro[2])
        px(img, 4, y, kuro[1] if y != 22 else kuro[3])
        px(img, 5, y, kuro[2])
        px(img, 6, y, kuro[0])
    # Broad left iron foot pad
    hline(img, 2, 6, 26, kuro[4])
    px(img, 2, 26, kuro[0])
    px(img, 6, 26, kuro[0])
    hline(img, 2, 6, 27, kuro[2])
    px(img, 2, 27, kuro[0])
    px(img, 6, 27, kuro[0])
    hline(img, 2, 6, 28, kuro[0])

    # Left protruding copper axle cap (x=1..2, y=14..17)
    vline(img, 1, 14, 17, cop[0])
    px(img, 2, 14, cop[0])
    px(img, 2, 15, cop[5])
    px(img, 2, 16, cop[3])
    px(img, 2, 17, cop[0])

    # 3. Right black iron A-frame foot (x=23..26, y=12..28)
    hline(img, 23, 25, 12, kuro[0])
    hline(img, 23, 25, 13, kuro[3])
    px(img, 26, 13, kuro[0])
    for y in range(14, 18):
        px(img, 23, y, kuro[0])
        px(img, 24, y, kuro[2])
        px(img, 25, y, kuro[1])
        px(img, 26, y, kuro[0])
    for y in range(18, 26):
        px(img, 22, y, kuro[0])
        px(img, 23, y, kuro[3])
        px(img, 24, y, kuro[1] if y != 22 else kuro[2])
        px(img, 25, y, kuro[2])
        px(img, 26, y, kuro[0])
    hline(img, 22, 26, 26, kuro[3])
    px(img, 22, 26, kuro[0])
    px(img, 26, 26, kuro[0])
    hline(img, 22, 26, 27, kuro[1])
    px(img, 22, 27, kuro[0])
    px(img, 26, 27, kuro[0])
    hline(img, 22, 26, 28, kuro[0])

    # 4. Copper axle bridging between iron feet and hex drum (y=14..17)
    for x in [5, 6, 7, 21, 22, 23]:
        px(img, x, 14, cop[0])
        px(img, x, 15, cop[5] if x < 14 else cop[4])
        px(img, x, 16, cop[3] if x < 14 else cop[2])
        px(img, x, 17, cop[0])

    # 5. Squat six-sided oak churn drum (x=6..22, y=6..24)
    # Polygonal hex x-spans per row give unmistakable 6-sided silhouette & 3 visible planes
    spans = {
        6: (8, 20),
        7: (8, 20),
        8: (8, 20),
        9: (7, 21),
        10: (7, 21),
        11: (7, 21),
        12: (7, 21),  # Ridge 1: top flat plane -> upper-front angled plane
        13: (7, 21),
        14: (7, 21),
        15: (6, 22),
        16: (6, 22),
        17: (6, 22),
        18: (6, 22),  # Ridge 2: front equator -> lower-front angled plane
        19: (7, 21),
        20: (7, 21),
        21: (7, 21),
        22: (8, 20),
        23: (8, 20),
        24: (8, 20),
    }

    hline(img, 8, 20, 6, wood[0])
    hline(img, 8, 20, 24, wood[0])

    for y in range(7, 24):
        x1, x2 = spans[y]
        px(img, x1, y, wood[0])
        px(img, x2, y, wood[0])

        for x in range(x1 + 1, x2):
            left_bias = x < 15
            if y <= 11:
                # Top flat hexagonal plane (33% of drum height)
                if y == 9:
                    col = wood[4] if left_bias else wood[3]
                elif y == 7:
                    col = wood[6] if left_bias else wood[5]
                else:
                    col = wood[6] if x < 16 else wood[5]
            elif y == 12:
                # Sharp upper hexagonal facet ridge
                col = cedar[5] if left_bias else wood[6]
            elif y <= 17:
                # Upper-front angled hexagonal facet
                if y == 15:
                    col = wood[3] if left_bias else wood[2]
                elif y <= 14:
                    col = wood[5] if left_bias else wood[4]
                else:
                    col = wood[4] if left_bias else wood[3]
            elif y == 18:
                # Sharp middle-front hexagonal equator ridge
                col = wood[5] if left_bias else wood[4]
            else:
                # Lower-front downward-angled hexagonal facet (deeply shaded)
                if y == 21:
                    col = wood[1]
                elif y <= 20:
                    col = wood[3] if x < 12 else (wood[2] if x < 17 else wood[1])
                else:
                    col = wood[2] if x < 12 else wood[1]
            px(img, x, y, col)

    # Subtle oak woodgrain details
    px(img, 10, 8, wood[4])
    px(img, 11, 8, wood[4])
    px(img, 17, 10, wood[4])
    px(img, 12, 14, wood[6])
    px(img, 13, 14, wood[6])
    px(img, 15, 16, wood[2])
    px(img, 16, 16, wood[2])

    # Copper axle hub flanges at left/right vertices of hex drum
    for y in (15, 16):
        px(img, 6, y, cop[0])
        px(img, 7, y, cop[4] if y == 15 else cop[2])
        px(img, 21, y, cop[3] if y == 15 else cop[1])
        px(img, 22, y, cop[0])

    # Black iron hexagonal reinforcing straps (kink outward at hex facets)
    for base_x, is_left in [(9, True), (18, False)]:
        for y in range(7, 24):
            bx = (base_x - 1 if is_left else base_x + 1) if (13 <= y <= 18) else base_x
            if y in (12, 18):
                # Gleaming rivets at hexagonal corners
                px(img, bx, y, kuro[6] if is_left else kuro[5])
                px(img, bx + 1 if is_left else bx - 1, y, kuro[2])
            elif y <= 11:
                px(img, bx, y, kuro[4] if is_left else kuro[3])
                px(img, bx + 1 if is_left else bx - 1, y, kuro[2])
            elif y <= 17:
                px(img, bx, y, kuro[3] if is_left else kuro[2])
                px(img, bx + 1 if is_left else bx - 1, y, kuro[1])
            else:
                px(img, bx, y, kuro[1])
                px(img, bx + 1 if is_left else bx - 1, y, kuro[0])

    # 6. Square oak lid on top plane (x=11..17, y=4..10)
    hline(img, 11, 17, 5, wood[0])
    for y in range(6, 10):
        px(img, 11, y, wood[0])
        px(img, 17, y, wood[0])
        for x in range(12, 17):
            if y == 6 or x == 12:
                px(img, x, y, cedar[5])
            elif y == 9:
                px(img, x, y, cedar[3])
            else:
                px(img, x, y, cedar[4])
    hline(img, 11, 17, 10, wood[1])
    px(img, 11, 10, wood[0])
    px(img, 17, 10, wood[0])
    # Copper hinges & raised lid grip
    px(img, 12, 5, cop[4])
    px(img, 16, 5, cop[3])
    hline(img, 13, 15, 4, kuro[0])
    px(img, 13, 5, cop[5])
    px(img, 14, 5, cop[4])
    px(img, 15, 5, cop[3])
    hline(img, 13, 15, 7, wood[3])

    # 7. Broad crank jutting from the right side (x=25..30, y=14..23)
    # 4px-wide forged iron crank arm (x=25..28, y=14..22)
    hline(img, 25, 28, 14, kuro[0])
    for y in range(15, 22):
        px(img, 25, y, kuro[0])
        px(img, 26, y, kuro[4] if y < 20 else kuro[3])
        px(img, 27, y, kuro[2])
        px(img, 28, y, kuro[0])
    hline(img, 25, 28, 22, kuro[0])
    # Copper axle nut on top of crank arm
    px(img, 26, 15, cop[5])
    px(img, 27, 15, cop[4])
    px(img, 26, 16, cop[3])
    px(img, 27, 16, cop[2])

    # Broad wooden/copper handle jutting right (x=27..30, y=20..23)
    hline(img, 27, 30, 20, wood[0])
    px(img, 27, 21, cop[4])
    px(img, 28, 21, cedar[5])
    px(img, 29, 21, cedar[4])
    px(img, 30, 21, wood[0])
    px(img, 27, 22, cop[2])
    px(img, 28, 22, wood[4])
    px(img, 29, 22, wood[3])
    px(img, 30, 22, wood[0])
    hline(img, 27, 30, 23, wood[0])

    return img


def draw_anvil_sewing_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    felt = PAL["red"]
    shd = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Contact shadow under dark oak box base
    hline(img, 5, 23, 29, shd[1])
    hline(img, 4, 24, 28, shd[1])
    hline(img, 5, 23, 28, ink[0])
    hline(img, 6, 22, 27, ink[0])

    # 2. Dark oak sewing box base (x=5..23, y=16..28)
    vline(img, 5, 16, 28, dw[0])
    vline(img, 23, 16, 28, dw[0])
    # Bracket feet bottom outlines & central arch cutout
    hline(img, 5, 9, 28, dw[0])
    hline(img, 19, 23, dw[0] and 28, dw[0])
    hline(img, 10, 18, 27, dw[0])

    # Fill base interior
    for y in range(17, 28):
        for x in range(6, 23):
            if y == 27 and 10 <= x <= 18:
                continue
            if x in (6, 7):
                # Left corner post (lit)
                col = dw[4] if x == 6 else dw[3]
            elif x in (21, 22):
                # Right corner post (shaded)
                col = dw[2] if x == 21 else dw[1]
            elif y == 17:
                col = dw[2]
            elif y == 26:
                col = dw[2] if x < 17 else dw[1]
            else:
                # Recessed carved dark oak front panel (x=8..20, y=18..25)
                if y == 18 or x == 8:
                    col = dw[1]
                elif y == 25:
                    col = dw[4] if x < 17 else dw[3]
                elif x == 20:
                    col = dw[3]
                else:
                    col = dw[3] if (y in (20, 23) and (x + y) % 3 != 0) else dw[2]
            px(img, x, y, col)

    # Small dwarven brass corner studs on corner posts
    px(img, 6, 25, brass[3])
    px(img, 22, 25, brass[2])

    # 3. Anvil-shaped dark oak lid (x=1..30, y=5..16)
    # Main flat anvil top & overhanging left squared heel (x=1..22, y=5..11)
    hline(img, 2, 22, 5, dw[0])
    vline(img, 1, 6, 12, dw[0])

    for y in range(6, 11):
        for x in range(2, 22):
            if y == 6:
                col = wood[4] if x < 16 else dw[5]
            elif x == 2:
                col = wood[4]
            else:
                col = dw[5] if (x + y * 2) % 5 != 0 else dw[4]
            px(img, x, y, col)
        px(img, 22, y, dw[2] if y > 6 else dw[0])

    # Woodgrain streaks & hardy/pritchel holes on flat anvil top
    hline(img, 9, 14, 8, dw[4])
    hline(img, 14, 19, 9, dw[4])
    # Classic square hardy hole on overhanging left heel
    px(img, 3, 8, dw[0])
    px(img, 4, 8, dw[1])
    px(img, 3, 9, dw[1])
    px(img, 4, 9, dw[3])
    # Tiny pritchel hole
    px(img, 6, 8, dw[1])

    # Front bevel edge of anvil top face (y=11)
    hline(img, 2, 15, 11, wood[4])
    hline(img, 16, 21, 11, dw[5])
    px(img, 22, 11, dw[3])

    # Left overhanging heel step & under-arch (x=1..5, y=12..14)
    px(img, 2, 12, dw[3])
    px(img, 3, 12, dw[3])
    px(img, 4, 12, dw[2])
    hline(img, 1, 2, 13, dw[0])
    px(img, 3, 13, dw[1])
    px(img, 4, 13, dw[1])
    hline(img, 3, 4, 14, dw[0])

    # Projecting conical anvil horn on right (x=23..30, y=6..15)
    horn_cols = {
        23: (6, 15, [dw[0], wood[4], dw[5], dw[4], dw[4], dw[3], dw[2], dw[1], dw[1], dw[0]]),
        24: (6, 15, [dw[0], dw[5], dw[5], dw[4], dw[3], dw[3], dw[2], dw[1], dw[1], dw[0]]),
        25: (7, 14, [dw[0], wood[4], dw[5], dw[4], dw[3], dw[2], dw[1], dw[0]]),
        26: (7, 14, [dw[0], dw[5], dw[4], dw[4], dw[2], dw[2], dw[1], dw[0]]),
        27: (8, 13, [dw[0], dw[5], dw[4], dw[2], dw[1], dw[0]]),
        28: (8, 13, [dw[0], dw[5], dw[3], dw[2], dw[1], dw[0]]),
        29: (9, 12, [dw[0], dw[4], dw[2], dw[0]]),
        30: (10, 11, [dw[0], dw[0]]),
    }
    for hx, (hy1, hy2, shades) in horn_cols.items():
        for idx, hy in enumerate(range(hy1, hy2 + 1)):
            px(img, hx, hy, shades[idx])

    # Sculpted anvil waist & flared lid rim above front seam (x=5..23, y=12..16)
    for y in range(12, 16):
        px(img, 5, y, dw[0])
        if y == 15:
            px(img, 23, y, dw[0])
        for x in range(6, 23):
            if y == 12:
                col = dw[1] if x < 22 else dw[2]
            elif y in (13, 14):
                # Concave waist shading
                if x in (6, 21, 22):
                    col = dw[1]
                elif x < 15:
                    col = dw[3]
                else:
                    col = dw[2]
            else:
                # Flared lid front lip (y=15)
                col = dw[4] if x < 16 else dw[3]
            px(img, x, y, col)

    # Closed lid seam (y=16)
    hline(img, 5, 23, 16, dw[0])

    # 4. Strip of red felt caught over its front lip (x=6..10, y=16..24)
    # Pinched in the seam at y=16, puffing brightly over the front lip and draping down
    px(img, 6, 16, felt[0])
    px(img, 7, 16, felt[5])
    px(img, 8, 16, felt[5])
    px(img, 9, 16, felt[4])
    px(img, 10, 16, felt[0])

    for y in range(17, 23):
        px(img, 6, y, felt[0])
        px(img, 10, y, felt[0])
        if y == 17:
            px(img, 7, y, felt[4])
            px(img, 8, y, felt[4])
            px(img, 9, y, felt[3])
        elif y < 21:
            px(img, 7, y, felt[3])
            px(img, 8, y, felt[4])
            px(img, 9, y, felt[2])
        else:
            px(img, 7, y, felt[2])
            px(img, 8, y, felt[3])
            px(img, 9, y, felt[2])

    # Slightly angled cut-felt bottom hem
    px(img, 6, 23, felt[0])
    px(img, 7, 23, felt[0])
    px(img, 8, 23, felt[2])
    px(img, 9, 23, felt[1])
    px(img, 10, 23, felt[0])
    hline(img, 8, 10, 24, felt[0])

    # Cast shadow from red felt strip onto dark oak front panel
    vline(img, 11, 17, 24, dw[0])
    px(img, 7, 24, dw[0])

    # 5. Centered ornate dwarven brass latch (x=12..16, y=14..20)
    hline(img, 12, 16, 14, brass[0])
    px(img, 12, 15, brass[0])
    px(img, 13, 15, brass[5])
    px(img, 14, 15, brass[4])
    px(img, 15, 15, brass[3])
    px(img, 16, 15, brass[0])

    # Hinged clasp & lower catch plate with keyhole
    for y in range(16, 20):
        px(img, 12, y, brass[0])
        px(img, 16, y, brass[0])
        for x in range(13, 16):
            if y == 16:
                col = brass[4] if x == 14 else brass[2]
            elif y == 17:
                col = brass[5] if x == 13 else (brass[4] if x == 14 else brass[3])
            elif y == 18:
                col = brass[0] if x == 14 else (brass[4] if x == 13 else brass[2])
            else:
                col = brass[3] if x == 13 else brass[2]
            px(img, x, y, col)
    hline(img, 12, 16, 20, brass[0])

    return img


def draw_stone_accordion():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    gran = PAL["ibushi"]
    red = PAL["red"]
    maple = PAL["maple"]
    ivory = PAL["cream"]
    ebony = PAL["kuro"]
    brass = PAL["yellow"]
    shd = PAL["asphalt"]

    # 1. Contact shadow under stone ends and fanned bellows
    hline(img, 2, 29, 28, shd[1])
    hline(img, 1, 30, 27, shd[1])
    hline(img, 2, 8, 27, shd[0])
    hline(img, 20, 29, 27, shd[0])
    hline(img, 9, 19, 26, shd[0])

    # 2. Broad red leather folds fanning toward the viewer (x=8..20, y=6..25)
    # Compressed at back (x=10..18 at y=6..7) and fanned wide at front (x=8..20 at y=13..25)
    # Back zig-zag outline
    for x in range(10, 19):
        top_y = 6 if x in (11, 14, 17) else 7
        px(img, x, top_y, red[0])

    # Top plane of fanning bellows (y=7..13): 3 broad pleats radiating forward
    for y in range(7, 14):
        t = (y - 7) / 6.0
        x_left = int(round(10 - 1.5 * t))
        x_right = int(round(18 + 1.5 * t))
        c1 = int(round(11 - 1.0 * t))
        v1 = 12
        c2 = 14
        v2 = 16
        c3 = int(round(17 + 1.0 * t))

        for x in range(x_left, x_right + 1):
            if (x in (11, 14, 17) and y == 6) or (x not in (11, 14, 17) and y == 7):
                continue
            if x in (c1, c2, c3):
                col = red[5] if y >= 10 else red[4]
            elif x in (v1, v2):
                col = red[1]
            elif x < c1 or (v1 < x < c2) or (v2 < x < c3):
                col = red[4]
            else:
                col = red[2]
            px(img, x, y, col)

    # Front face of 3 broad red leather folds (x=9..19, y=13..25)
    # Crowns at x=10, 14, 18 project forward (y=14..25); valleys at x=12, 16 tuck back (y=13..23)
    fold_cols = {
        9: (14, 24, red[3], red[2]),
        10: (14, 25, red[5], red[4]),  # Left broad crown
        11: (14, 24, red[2], red[1]),
        12: (13, 23, maple[1], red[0]),  # Valley 1
        13: (14, 24, red[3], red[2]),
        14: (14, 25, red[5], red[4]),  # Center broad crown
        15: (14, 24, red[2], red[1]),
        16: (13, 23, maple[1], red[0]),  # Valley 2
        17: (14, 24, red[3], red[2]),
        18: (14, 25, red[5], red[4]),  # Right broad crown
        19: (14, 24, red[1], maple[1]),
    }
    for x, (y_top, y_bot, hi_col, lo_col) in fold_cols.items():
        for y in range(y_top, y_bot):
            if y == y_top and x in (10, 14, 18):
                px(img, x, y, red[5])
            elif y < 21:
                px(img, x, y, red[4] if x in (10, 14, 18) and y > 15 else hi_col)
            else:
                px(img, x, y, lo_col)
        px(img, x, y_bot, red[0])

    # 3. Left square granite end (splayed slightly outward toward viewer: x=1..9, y=6..26)
    # Top square granite plane (y=6..13)
    hline(img, 3, 9, 6, gran[0])
    for y in range(7, 13):
        xl = 2 if y < 10 else 1
        xr = 9 if y < 9 else 8
        px(img, xl, y, gran[0])
        px(img, xr, y, gran[0])
        for x in range(xl + 1, xr):
            if y == 7 or x == xl + 1:
                col = gran[7]
            elif (x + y) % 4 == 0:
                col = gran[6]
            else:
                col = gran[5]
            px(img, x, y, col)
    # Front bevel edge of left square top (y=13)
    px(img, 1, 13, gran[0])
    hline(img, 2, 7, 13, gran[7])
    px(img, 7, 13, gran[6])
    px(img, 8, 13, gran[0])

    # Front blocky granite face (x=1..8, y=14..26)
    vline(img, 1, 14, 26, gran[0])
    vline(img, 8, 14, 26, gran[0])
    hline(img, 1, 8, 26, gran[0])
    for y in range(14, 26):
        for x in range(2, 8):
            if x == 2 or y == 14:
                col = gran[5]
            elif x == 7 or y == 25:
                col = gran[2]
            elif 3 <= x <= 6 and 16 <= y <= 23:
                # Carved square granite panel
                if x == 3 or y == 16:
                    col = gran[2]
                else:
                    col = gran[4] if (x * 3 + y) % 4 != 0 else gran[3]
            else:
                col = gran[4]
            px(img, x, y, col)
    # Brass dwarven bass buttons on left granite block
    px(img, 4, 17, brass[4])
    px(img, 5, 19, brass[4])
    px(img, 4, 21, brass[3])

    # 4. Right square granite end (x=19..27, y=6..26) & stone keyboard bed (x=23..30, y=9..26)
    # Top square granite plane (y=6..13)
    hline(img, 19, 25, 6, gran[0])
    for y in range(7, 13):
        xl = 19 if y < 9 else 20
        xr = 25 if y < 9 else 26
        px(img, xl, y, gran[0])
        px(img, xr, y, gran[0])
        for x in range(xl + 1, xr):
            if y == 7 or x == xl + 1:
                col = gran[6]
            elif (x + y) % 3 == 0:
                col = gran[5]
            else:
                col = gran[4]
            px(img, x, y, col)
    px(img, 20, 13, gran[0])
    hline(img, 21, 25, 13, gran[6])
    px(img, 26, 13, gran[3])

    # Stepped granite keyboard hood on right (x=26..30, y=9..12)
    hline(img, 26, 29, 9, gran[0])
    hline(img, 27, 29, 10, gran[5])
    px(img, 30, 10, gran[0])
    hline(img, 27, 29, 11, gran[3])
    px(img, 30, 11, gran[0])

    # Right granite front treble frame & base (x=20..29, y=14..26)
    vline(img, 20, 14, 26, gran[0])
    for y in range(14, 26):
        px(img, 21, y, gran[4] if y < 25 else gran[2])
        px(img, 22, y, gran[3] if y < 25 else gran[2])
    # Carved vertical treble sound slots in granite
    px(img, 21, 16, gran[1])
    px(img, 21, 19, gran[1])
    px(img, 21, 22, gran[1])
    # Solid granite lower base & top keyboard trim
    hline(img, 23, 29, 11, gran[2])
    px(img, 30, 11, gran[0])
    hline(img, 21, 29, 25, gran[2])
    px(img, 30, 25, gran[0])
    hline(img, 20, 29, 26, gran[0])

    # 5. Row of ivory keys beside the red leather folds (x=23..30, y=12..24)
    # Right edge outline of ivory keys using darkest cream shade
    vline(img, 30, 12, 24, ivory[0])

    # 5 distinct horizontal ivory keys stacked in a crisp vertical keyboard row
    key_rows = [
        (12, ivory[6]),
        (13, ivory[4]),
        (14, ivory[1]),  # Key gap 1
        (15, ivory[6]),
        (16, ivory[4]),
        (17, ivory[1]),  # Key gap 2
        (18, ivory[6]),
        (19, ivory[4]),
        (20, ivory[1]),  # Key gap 3
        (21, ivory[6]),
        (22, ivory[4]),
        (23, ivory[1]),  # Key gap 4
        (24, ivory[5]),
    ]
    for ky, kcol in key_rows:
        for kx in range(23, 30):
            if kx == 29 and kcol in (ivory[6], ivory[5]):
                px(img, kx, ky, ivory[4])
            elif kx == 23 and kcol != ivory[1]:
                px(img, kx, ky, ivory[3])
            else:
                px(img, kx, ky, kcol)

    # Dark ebony sharp/accidental keys (classic 2 + 1 piano grouping)
    for sy in (13, 16, 22):
        hline(img, 23, 25, sy, ebony[3])
        px(img, 25, sy, ebony[4])
        hline(img, 23, 25, sy + 1, ebony[0])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-hex-drum-butter-churn": draw_butter_churn(),
        "fa-dwarven-anvil-sewing-box": draw_anvil_sewing_box(),
        "fa-dwarven-stone-accordion": draw_stone_accordion(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()