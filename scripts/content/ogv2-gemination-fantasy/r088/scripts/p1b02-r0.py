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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for cols in P.values() for rgba in cols}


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


def rect(img, x1, y1, x2, y2, fill, outline=None):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_bellows_magazine_rack():
    """32x32 px: Two sloping copper plates hold open a dark pleated leather pocket,
    with broad folded cream sheets projecting above it and square feet beneath."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = P["orange"]
    lth = P["darkwood"]
    crm = P["cream"]
    stl = P["steel"]
    ink = P["ink"]
    pav = P["pavement"]

    # 1. Soft opaque contact shadow under rack and feet
    hline(img, 5, 26, 27, pav[0])
    hline(img, 4, 27, 28, pav[0])
    hline(img, 4, 27, 29, pav[0])
    hline(img, 6, 25, 30, pav[0])
    hline(img, 6, 25, 28, ink[0])
    hline(img, 5, 26, 29, ink[0])

    # 2. Rear square feet peeking out at sides in 3/4 view
    rect(img, 3, 22, 5, 25, stl[0])
    px(img, 4, 23, stl[4])
    px(img, 4, 24, stl[2])

    rect(img, 26, 22, 28, 25, stl[0])
    px(img, 27, 23, stl[3])
    px(img, 27, 24, stl[1])

    # 3. Rear sloping copper plate (top visible rim & inner back)
    hline(img, 6, 25, 2, cop[0])
    rect(img, 5, 3, 26, 9, cop[2], outline=cop[0])
    hline(img, 6, 17, 3, cop[5])
    hline(img, 18, 25, 3, cop[4])
    hline(img, 6, 16, 4, cop[3])
    hline(img, 17, 25, 4, cop[2])
    hline(img, 6, 25, 5, cop[1])
    px(img, 7, 4, cop[5])
    px(img, 24, 4, cop[4])

    # 4. Dark pleated leather pocket (open top gussets + accordion side bellows)
    rect(img, 5, 6, 26, 14, lth[0])
    # Top-plane accordion gusset folds visible at left and right edges of pocket mouth
    for gy, sh_l, sh_r in [(6, 4, 3), (7, 1, 1), (8, 5, 3), (9, 1, 0), (10, 4, 3), (11, 1, 1)]:
        hline(img, 5, 7, gy, lth[sh_l])
        hline(img, 24, 26, gy, lth[sh_r])
        px(img, 4, gy, lth[0])
        px(img, 27, gy, lth[0])

    # Left & right side accordion bellows pleats (flared wide at top, pinching toward base)
    pleat_rows = [
        # (y, x_outer_left, left_shades_from_outer_in, right_shades_from_outer_in)
        (6, 4, [0, 4, 3], [0, 3, 2]),
        (7, 3, [0, 5, 4, 3], [0, 3, 3, 2]),
        (8, 2, [0, 5, 4, 3, 2], [0, 3, 2, 2, 1]),
        (9, 3, [0, 2, 2, 1], [0, 1, 1, 0]),
        (10, 4, [0, 1, 1], [0, 1, 0]),
        (11, 3, [0, 5, 4, 3], [0, 3, 3, 2]),
        (12, 2, [0, 5, 4, 3, 2], [0, 4, 3, 2, 1]),
        (13, 3, [0, 2, 2, 1], [0, 2, 1, 1]),
        (14, 4, [0, 1, 1], [0, 1, 0]),
        (15, 3, [0, 4, 4, 3], [0, 3, 2, 2]),
        (16, 2, [0, 5, 4, 3, 2], [0, 3, 2, 2, 1]),
        (17, 3, [0, 2, 2, 1], [0, 1, 1, 1]),
        (18, 4, [0, 1, 1], [0, 1, 0]),
        (19, 3, [0, 4, 3, 2], [0, 3, 2, 1]),
        (20, 3, [0, 4, 3, 2], [0, 2, 2, 1]),
        (21, 4, [0, 2, 1], [0, 1, 1]),
        (22, 5, [0, 1], [0, 1]),
        (23, 4, [0, 3, 2], [0, 2, 1]),
        (24, 5, [0, 1], [0, 1]),
    ]
    for y, xl, l_sh, r_sh in pleat_rows:
        for i, s in enumerate(l_sh):
            px(img, xl + i, y, lth[s])
        xr = 31 - xl
        for i, s in enumerate(r_sh):
            px(img, xr - i, y, lth[s])

    # 5. Broad folded cream sheets projecting above the pocket
    # Rear/right broad folded sheet (x=12..24, y=3..12)
    hline(img, 13, 23, 3, crm[0])
    vline(img, 12, 4, 12, crm[0])
    vline(img, 24, 4, 12, crm[0])
    rect(img, 13, 4, 23, 12, crm[4])
    hline(img, 13, 21, 4, crm[6])
    hline(img, 13, 21, 5, crm[5])
    # Visible looped fold on right edge of sheet
    px(img, 22, 4, crm[5])
    px(img, 23, 4, crm[3])
    px(img, 23, 5, crm[1])
    vline(img, 22, 6, 12, crm[2])
    vline(img, 23, 6, 12, crm[4])
    hline(img, 15, 20, 7, crm[2])
    hline(img, 15, 20, 9, crm[2])

    # Front/left overlapping broad folded sheet (x=7..20, y=5..13)
    vline(img, 21, 6, 12, crm[1])  # cast shadow onto rear sheet
    hline(img, 8, 19, 5, crm[0])
    vline(img, 7, 6, 13, crm[0])
    vline(img, 20, 6, 13, crm[0])
    rect(img, 8, 6, 19, 13, crm[5])
    rect(img, 14, 10, 19, 13, crm[4])
    hline(img, 8, 17, 6, crm[6])
    px(img, 18, 6, crm[5])
    px(img, 19, 6, crm[3])
    # Folded double-leaf edge on right side of front sheet
    px(img, 19, 7, crm[1])
    vline(img, 18, 8, 13, crm[2])
    vline(img, 19, 8, 13, crm[4])
    # Subtle printed broadsheet header and column lines
    hline(img, 9, 16, 8, crm[1])
    hline(img, 9, 12, 10, crm[2])
    hline(img, 14, 16, 10, crm[2])
    hline(img, 9, 12, 11, crm[3])
    hline(img, 14, 16, 11, crm[3])

    # 6. Front sloping copper plate (flared wider at top y=12..19, tapering to base y=20..26)
    hline(img, 6, 25, 12, cop[0])
    for y in range(13, 26):
        xl = 5 if y <= 19 else 6
        xr = 26 if y <= 19 else 25
        px(img, xl, y, cop[0])
        px(img, xr, y, cop[0])
        for x in range(xl + 1, xr):
            if y == 13:
                c = cop[5] if x <= 18 else cop[4]
            elif y == 14:
                c = cop[4] if x <= 16 else cop[3]
            else:
                val = (x - 6) + (y - 15) * 2
                if val < 10:
                    c = cop[4] if val < 4 else cop[3]
                elif val < 22:
                    c = cop[2]
                else:
                    c = cop[1]
            px(img, x, y, c)
    hline(img, 6, 25, 26, cop[0])

    # Dwarven recessed panel and central diamond boss on front copper plate
    hline(img, 9, 21, 16, cop[1])
    vline(img, 9, 16, 22, cop[1])
    hline(img, 10, 22, 23, cop[3])
    vline(img, 22, 17, 23, cop[3])
    # Stamped copper diamond emblem
    px(img, 15, 18, cop[5])
    px(img, 16, 18, cop[4])
    px(img, 14, 19, cop[5])
    px(img, 15, 19, cop[4])
    px(img, 16, 19, cop[3])
    px(img, 17, 19, cop[2])
    px(img, 14, 20, cop[4])
    px(img, 15, 20, cop[3])
    px(img, 16, 20, cop[2])
    px(img, 17, 20, cop[1])
    px(img, 15, 21, cop[2])
    px(img, 16, 21, cop[1])
    # Corner copper rivets
    px(img, 7, 15, cop[5])
    px(img, 24, 15, cop[4])
    px(img, 8, 24, cop[4])
    px(img, 23, 24, cop[3])

    # 7. Front square feet beneath
    # Front-left square foot (x=6..10, y=25..29)
    rect(img, 6, 25, 10, 29, stl[0])
    px(img, 7, 26, stl[5])
    px(img, 8, 26, stl[4])
    px(img, 9, 26, stl[3])
    px(img, 7, 27, stl[4])
    px(img, 8, 27, stl[3])
    px(img, 9, 27, stl[1])
    px(img, 7, 28, stl[3])
    px(img, 8, 28, stl[2])
    px(img, 9, 28, stl[1])

    # Front-right square foot (x=21..25, y=25..29)
    rect(img, 21, 25, 25, 29, stl[0])
    px(img, 22, 26, stl[4])
    px(img, 23, 26, stl[3])
    px(img, 24, 26, stl[2])
    px(img, 22, 27, stl[3])
    px(img, 23, 27, stl[2])
    px(img, 24, 27, stl[1])
    px(img, 22, 28, stl[2])
    px(img, 23, 28, stl[2])
    px(img, 24, 28, stl[1])

    return img


def draw_hammerhead_cradle():
    """48x32 px: Two blunt hammer-shaped endboards hold a red quilted cradle between them,
    with a deep open top and one thick curved iron runner visible along the near side."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cha = P["cha"]
    cop = P["orange"]
    red = P["red"]
    mpl = P["maple"]
    crm = P["cream"]
    stl = P["steel"]
    ink = P["ink"]
    pav = P["pavement"]

    # 1. Soft opaque contact shadow under the curved iron runner
    hline(img, 7, 40, 28, pav[0])
    hline(img, 10, 37, 29, pav[0])
    hline(img, 14, 33, 30, pav[0])
    hline(img, 12, 35, 28, ink[0])
    hline(img, 14, 33, 29, ink[0])
    hline(img, 18, 29, 30, ink[0])

    # 2. Iron cross-brackets linking tapered lower cradle basket to hammer necks
    rect(img, 10, 16, 15, 17, stl[2], outline=stl[0])
    rect(img, 32, 16, 37, 17, stl[1], outline=stl[0])
    rect(img, 10, 20, 16, 21, stl[1], outline=stl[0])
    rect(img, 31, 20, 37, 21, stl[1], outline=stl[0])

    # 3. Red quilted cradle with deep open top (x=13..34, y=4..23)
    # Back padded quilted rim (y=4..7)
    hline(img, 14, 33, 4, red[0])
    for x in range(13, 35):
        if 14 < x < 33 and (x - 14) % 4 == 0:
            px(img, x, 5, red[3])
            px(img, x, 6, red[2])
        else:
            px(img, x, 5, red[5] if x < 28 else red[4])
            px(img, x, 6, red[4] if x < 28 else red[3])
    hline(img, 14, 33, 7, red[0])

    # Deep recessed open-top interior cavity (y=8..11)
    for y in range(8, 12):
        for x in range(14, 34):
            if x <= 16:
                c = mpl[0]  # cast shadow from left hammerhead endboard
            elif x <= 23:
                c = mpl[1]
            elif x <= 29:
                c = red[1]
            else:
                c = red[2]  # top-left light hitting inner right quilted wall
            if x >= 16 and ((x + y) % 4 == 0 or (x - y) % 4 == 0):
                c = red[0]
            px(img, x, y, c)

    # Glimpse of deep interior bedding/pillow at bottom of cavity (y=10..11)
    px(img, 16, 10, crm[0])
    px(img, 17, 10, crm[3])
    px(img, 18, 10, crm[4])
    px(img, 19, 10, crm[3])
    px(img, 20, 10, crm[1])
    hline(img, 16, 20, 11, crm[2])
    hline(img, 21, 26, 11, crm[1])
    hline(img, 27, 31, 11, crm[2])

    # Near inner cavity lip (y=12) and bright front padded rim (y=13)
    hline(img, 14, 33, 12, red[0])
    for x in range(14, 34):
        if 15 < x < 32 and (x - 15) % 4 == 0:
            px(img, x, 13, red[3])
        else:
            px(img, x, 13, red[5] if x < 27 else red[4])

    # Exterior diamond-quilted red cradle front face (y=14..23, boat-tapered)
    row_bounds = {
        14: (13, 34),
        15: (14, 33),
        16: (14, 33),
        17: (14, 33),
        18: (15, 32),
        19: (15, 32),
        20: (16, 31),
        21: (16, 31),
        22: (17, 30),
    }
    for y, (xl, xr) in row_bounds.items():
        px(img, xl, y, red[0])
        px(img, xr, y, red[0])
        for x in range(xl + 1, xr):
            u = (x + y) % 4
            v = (x - y) % 4
            if u == 0 and v == 0:
                c = red[0]
            elif u == 0 or v == 0:
                c = red[1] if y < 21 else red[0]
            else:
                if (u == 1 and v in (1, 2)) or (v == 1 and u == 2):
                    c = red[5] if (x < 26 and y < 19) else red[4]
                elif u == 3 or v == 3:
                    c = red[2] if y < 21 else red[1]
                else:
                    c = red[3]
            px(img, x, y, c)
    hline(img, 17, 30, 23, red[0])

    # 4. Two blunt hammer-shaped endboards (heavy dwarven timber + brass/copper studs)
    def draw_hammer_endboard(x0, is_left):
        # Upper blunt hammerhead block: 12px wide (x0..x0+11), y=3..14
        # Top 3/4 plane (y=3..6)
        hline(img, x0 + 1, x0 + 10, 3, cha[0])
        px(img, x0, 4, cha[0])
        hline(img, x0 + 1, x0 + 10, 4, cha[6] if is_left else cha[5])
        px(img, x0 + 11, 4, cha[0])
        px(img, x0, 5, cha[0])
        hline(img, x0 + 1, x0 + 10, 5, cha[5] if is_left else cha[4])
        px(img, x0 + 11, 5, cha[0])
        px(img, x0 + 3, 4, cha[4])
        px(img, x0 + 7, 5, cha[6])
        # Front chamfer highlight at y=6
        px(img, x0, 6, cha[0])
        hline(img, x0 + 1, x0 + 6, 6, cha[7] if is_left else cha[6])
        hline(img, x0 + 7, x0 + 10, 6, cha[6] if is_left else cha[5])
        px(img, x0 + 11, 6, cha[0])

        # Blunt vertical hammerhead front face (y=7..14)
        vline(img, x0, 7, 13, cha[0])
        vline(img, x0 + 11, 7, 13, cha[0])
        # Blunt striking cheeks on left and right sides of hammerhead
        vline(img, x0 + 1, 7, 13, cha[6] if is_left else cha[5])
        vline(img, x0 + 2, 7, 13, cha[4])
        vline(img, x0 + 9, 7, 13, cha[3])
        vline(img, x0 + 10, 7, 13, cha[2])
        px(img, x0 + 1, 8, cop[5])
        px(img, x0 + 1, 12, cop[4])
        px(img, x0 + 10, 8, cop[3])
        px(img, x0 + 10, 12, cop[2])

        # Center recessed block & dwarven brass boss
        rect(img, x0 + 3, 7, x0 + 8, 13, cha[3])
        hline(img, x0 + 3, x0 + 8, 7, cha[4])
        hline(img, x0 + 4, x0 + 7, 8, cha[2])
        vline(img, x0 + 4, 8, 12, cha[2])
        hline(img, x0 + 4, x0 + 7, 12, cha[5])
        vline(img, x0 + 7, 9, 12, cha[5])
        px(img, x0 + 5, 9, cop[5])
        px(img, x0 + 6, 9, cop[4])
        px(img, x0 + 5, 10, cop[4])
        px(img, x0 + 6, 10, cop[3])
        px(img, x0 + 5, 11, cop[2])
        px(img, x0 + 6, 11, cop[1])

        # Crisp overhang underside of hammer cheeks (y=14) creating T-hammer silhouette
        hline(img, x0 + 1, x0 + 3, 14, cha[0])
        hline(img, x0 + 4, x0 + 7, 14, cha[1])
        hline(img, x0 + 8, x0 + 10, 14, cha[0])

        # Narrower hammer neck/shaft below (x0+3..x0+8, y=15..23)
        vline(img, x0 + 3, 15, 22, cha[0])
        vline(img, x0 + 8, 15, 22, cha[0])
        hline(img, x0 + 4, x0 + 7, 15, cha[1])
        vline(img, x0 + 4, 16, 22, cha[5])
        vline(img, x0 + 5, 16, 22, cha[4])
        vline(img, x0 + 6, 16, 22, cha[3])
        vline(img, x0 + 7, 16, 22, cha[2])

    draw_hammer_endboard(2, True)
    draw_hammer_endboard(34, False)

    # Vertical iron struts linking cradle bottom and endboards down to the near runner
    rect(img, 18, 22, 19, 25, stl[2], outline=stl[0])
    rect(img, 28, 22, 29, 25, stl[2], outline=stl[0])
    rect(img, 7, 19, 8, 22, stl[3], outline=stl[0])
    rect(img, 39, 19, 40, 22, stl[2], outline=stl[0])

    # 5. One thick curved iron runner visible along the near side (x=2..45, y=18..29)
    for x in range(3, 45):
        dx = abs(x - 23.5)
        if dx <= 5.5:
            yt = 25
        elif dx <= 10.5:
            yt = 24
        elif dx <= 14.5:
            yt = 23
        elif dx <= 17.5:
            yt = 21
        elif dx <= 19.5:
            yt = 20
        else:
            yt = 19

        px(img, x, yt, stl[0])
        px(img, x, yt + 1, stl[5] if x < 28 else stl[4])  # 3/4 top bevel plane
        px(img, x, yt + 2, stl[3] if x < 33 else stl[2])  # thick front face upper
        px(img, x, yt + 3, stl[2] if x < 33 else stl[1])  # thick front face lower
        px(img, x, yt + 4, stl[0])

    # Blunt upturned forged iron runner ends
    vline(img, 2, 19, 22, stl[0])
    px(img, 3, 18, stl[0])
    px(img, 4, 18, stl[0])
    px(img, 4, 19, stl[5])

    vline(img, 45, 19, 22, stl[0])
    px(img, 43, 18, stl[0])
    px(img, 44, 18, stl[0])
    px(img, 43, 19, stl[4])

    # Forged steel rivets along the near iron runner
    for rx, ry, rs in [(7, 23, 6), (14, 26, 6), (19, 27, 6), (28, 27, 5), (33, 26, 5), (40, 23, 5)]:
        px(img, rx, ry, stl[rs])

    return img


def draw_riveted_boot_bench():
    """48x32 px: A single black oak seat spans two knee-high copper boots,
    with the seat ends tucked into the cuffs and both broad toes pointing forward."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cop = P["orange"]
    kuro = P["kuro"]
    dwd = P["darkwood"]
    ink = P["ink"]
    pav = P["pavement"]

    # 1. Soft opaque contact shadows under both forward-pointing copper boots
    for cx in (10, 37):
        rect(img, cx - 6, 24, cx + 6, 27, pav[0])
        rect(img, cx - 8, 27, cx + 8, 30, pav[0])
        hline(img, cx - 5, cx + 5, 31, pav[0])
        rect(img, cx - 7, 28, cx + 7, 30, ink[0])

    # 2. Back and outer copper boot cuff rims (drawn before seat so seat tucks inside)
    # Left boot cuff back/outer rim (center x=10, x=4..16, y=4..13)
    hline(img, 6, 14, 4, cop[0])
    px(img, 5, 5, cop[0])
    hline(img, 6, 11, 5, cop[5])
    hline(img, 12, 14, 5, cop[4])
    px(img, 15, 5, cop[0])
    px(img, 4, 6, cop[0])
    px(img, 5, 6, cop[5])
    hline(img, 6, 14, 6, dwd[0])
    px(img, 15, 6, cop[3])
    px(img, 16, 6, cop[0])
    vline(img, 4, 7, 13, cop[0])
    vline(img, 5, 7, 13, cop[5])
    vline(img, 6, 7, 12, dwd[0])
    px(img, 15, 7, cop[2])
    px(img, 16, 7, cop[0])

    # Right boot cuff back/outer rim (center x=37, x=31..43, y=4..13)
    hline(img, 33, 41, 4, cop[0])
    px(img, 32, 5, cop[0])
    hline(img, 33, 38, 5, cop[4])
    hline(img, 39, 41, 5, cop[3])
    px(img, 42, 5, cop[0])
    px(img, 31, 6, cop[0])
    px(img, 32, 6, cop[4])
    hline(img, 33, 41, 6, dwd[0])
    px(img, 42, 6, cop[2])
    px(img, 43, 6, cop[0])
    vline(img, 41, 7, 12, dwd[0])
    vline(img, 42, 7, 13, cop[2])
    vline(img, 43, 7, 13, cop[0])
    px(img, 31, 7, cop[0])
    px(img, 32, 7, cop[3])

    # 3. Single black oak seat spanning both boots with ends tucked into cuffs (x=7..40, y=6..14)
    hline(img, 16, 31, 6, kuro[0])
    rect(img, 7, 7, 40, 11, kuro[2])
    # Recessed shading where seat ends tuck down into the copper cuffs
    rect(img, 7, 7, 9, 11, kuro[1])
    rect(img, 38, 7, 40, 11, kuro[1])
    hline(img, 7, 14, 7, kuro[1])
    hline(img, 33, 40, 7, kuro[1])
    # Horizontal black-oak woodgrain streaks on the 3/4 top plane
    hline(img, 16, 23, 7, kuro[3])
    hline(img, 26, 31, 7, kuro[3])
    hline(img, 11, 15, 8, kuro[3])
    hline(img, 17, 22, 8, kuro[1])
    hline(img, 24, 34, 8, kuro[3])
    hline(img, 10, 19, 9, kuro[3])
    hline(img, 21, 27, 9, kuro[1])
    hline(img, 29, 37, 9, kuro[3])
    hline(img, 12, 25, 10, kuro[3])
    hline(img, 28, 35, 10, kuro[1])
    # Top-front chamfer highlight separating top plane from front vertical slab face
    hline(img, 9, 26, 11, kuro[4])
    hline(img, 27, 38, 11, kuro[3])
    # Front vertical thickness face of the single black oak seat across the span
    hline(img, 14, 25, 12, kuro[2])
    hline(img, 26, 33, 12, kuro[1])
    hline(img, 14, 33, 13, kuro[1])
    hline(img, 15, 32, 14, kuro[0])

    # 4. Knee-high riveted copper boots (front overlapping cuffs, tall shafts, broad forward toes)
    def draw_copper_boot(cx, is_left):
        # A. Front copper cuff collar wrapping IN FRONT OF the tucked-in seat end (y=10..14)
        cuff_xl = cx - 6 if is_left else cx - 4
        cuff_xr = cx + 4 if is_left else cx + 6
        # Raised dwarven knee-cop curve at front center of cuff (y=10)
        hline(img, cx - 2, cx + 2, 10, cop[0])
        for x in range(cuff_xl, cuff_xr + 1):
            dx = x - cx
            top_y = 10 if -2 <= dx <= 2 else 11
            if x in (cx - 6, cx + 6):
                vline(img, x, 11, 14, cop[0])
                continue
            px(img, x, top_y, cop[0])
            # Bright top copper lip of front cuff
            lip_c = cop[5] if dx <= 0 else (cop[4] if dx <= 2 else cop[3])
            px(img, x, top_y + 1, lip_c)
            for y in range(top_y + 2, 15):
                if dx <= -3:
                    c = cop[4]
                elif dx <= -1:
                    c = cop[5] if dx == -2 else cop[4]
                elif dx <= 1:
                    c = cop[3]
                elif dx <= 3:
                    c = cop[2]
                else:
                    c = cop[1]
                px(img, x, y, c)

        # Notched inner saddle rim supporting the plank where it exits the cuff
        inner_x = cx + 5 if is_left else cx - 5
        px(img, inner_x, 13, cop[2] if is_left else cop[3])
        px(img, inner_x, 14, cop[0])
        hline(img, cx - 4, cx + 4, 14, cop[1])
        # Rivets across front copper cuff collar
        for rdx, rsh in [(-3, 5), (0, 5), (3, 4)]:
            px(img, cx + rdx, 12 if abs(rdx) < 3 else 13, cop[rsh])

        # B. Tall knee-high cylindrical shin shaft (cx-5..cx+5, y=15..21)
        shaft_map = {
            -4: 3,
            -3: 5,
            -2: 4,
            -1: 3,
            0: 1,  # vertical riveted center armor seam
            1: 3,
            2: 2,
            3: 1,
            4: 1,
        }
        for y in range(15, 22):
            px(img, cx - 5, y, cop[0])
            px(img, cx + 5, y, cop[0])
            for dx, sh in shaft_map.items():
                px(img, cx + dx, y, cop[sh])

        # Cast shadow under black oak seat on inner upper boot shaft
        if is_left:
            hline(img, cx + 2, cx + 4, 15, cop[0])
        else:
            hline(img, cx - 4, cx - 2, 15, cop[1])

        # Horizontal riveted shin strap across y=17..18 and vertical seam rivets
        hline(img, cx - 4, cx + 4, 17, cop[1])
        hline(img, cx - 4, cx - 1, 18, cop[4])
        hline(img, cx + 1, cx + 4, 18, cop[2])
        px(img, cx, 16, cop[5])
        px(img, cx, 18, cop[5])
        px(img, cx, 20, cop[4])

        # Ankle articulation flex crease (y=21)
        hline(img, cx - 4, cx + 4, 21, cop[1])
        px(img, cx - 3, 21, cop[2])

        # C. Forward-pointing broad toe (flaring symmetrically to 15px wide: cx-7..cx+7, y=22..30)
        # Instep plate (y=22, 13px wide)
        px(img, cx - 6, 22, cop[0])
        px(img, cx + 6, 22, cop[0])
        for dx in range(-5, 6):
            c = cop[4] if dx < 0 else (cop[1] if dx == 0 else (cop[3] if dx <= 2 else cop[2]))
            px(img, cx + dx, 22, c)

        # Riveted toe-cap arch seam (y=23, flaring to 15px wide)
        px(img, cx - 7, 23, cop[0])
        px(img, cx + 7, 23, cop[0])
        px(img, cx - 6, 23, cop[3])
        hline(img, cx - 5, cx + 5, 23, cop[1])
        px(img, cx + 6, 23, cop[1])

        # 3/4 Top-plane dome of the broad copper toe cap (y=24..26, bright upward-facing highlight)
        for y in (24, 25, 26):
            px(img, cx - 7, y, cop[0])
            px(img, cx + 7, y, cop[0])
            for dx in range(-6, 7):
                if y == 24:
                    if dx == -6:
                        c = cop[3]
                    elif dx <= -1:
                        c = cop[5]
                    elif dx <= 3:
                        c = cop[4]
                    elif dx <= 5:
                        c = cop[3]
                    else:
                        c = cop[2]
                elif y == 25:
                    if dx == -6:
                        c = cop[3]
                    elif dx <= -2:
                        c = cop[5]
                    elif dx <= 2:
                        c = cop[4]
                    elif dx <= 5:
                        c = cop[3]
                    else:
                        c = cop[1]
                else:
                    if dx == -6:
                        c = cop[2]
                    elif dx <= 1:
                        c = cop[4]
                    elif dx <= 4:
                        c = cop[3]
                    else:
                        c = cop[1]
                px(img, cx + dx, y, c)

        # Front vertical bumper of broad toe studded with copper rivets (y=27..28)
        px(img, cx - 7, 27, cop[0])
        px(img, cx + 7, 27, cop[0])
        hline(img, cx - 6, cx - 1, 27, cop[2])
        hline(img, cx, cx + 6, 27, cop[1])
        for rdx, rsh in [(-4, 5), (-1, 5), (2, 4), (5, 4)]:
            px(img, cx + rdx, 27, cop[rsh])

        px(img, cx - 6, 28, dwd[0])
        hline(img, cx - 5, cx, 28, cop[1])
        hline(img, cx + 1, cx + 5, 28, cop[0])
        px(img, cx + 6, 28, dwd[0])

        # Thick dark lugged boot sole wrapping the rounded broad front toe (y=29..30)
        px(img, cx - 6, 29, dwd[0])
        hline(img, cx - 5, cx + 1, 29, dwd[3])
        hline(img, cx + 2, cx + 5, 29, dwd[2])
        px(img, cx + 6, 29, dwd[0])
        for lug_dx in (-3, 0, 3):
            px(img, cx + lug_dx, 29, dwd[0])
        hline(img, cx - 5, cx + 5, 30, dwd[0])

    draw_copper_boot(10, True)
    draw_copper_boot(37, False)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-bellows-magazine-rack", (32, 32), draw_bellows_magazine_rack),
        ("fa-dwarven-hammerhead-cradle", (48, 32), draw_hammerhead_cradle),
        ("fa-dwarven-riveted-boot-bench", (48, 32), draw_riveted_boot_bench),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()