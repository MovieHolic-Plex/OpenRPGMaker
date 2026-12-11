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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vspan(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_slat_backpack():
    """
    fa-lodge-slat-backpack (32x32):
    Upright pear-shaped net pack with a wide bentwood mouth,
    three stout cedar ribs down its belly and two leather shoulder straps folded forward.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]
    leather = PAL["floorwood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadow under pack & folded straps
    hspan(img, 7, 24, 30, kuro[0])
    hspan(img, 4, 27, 29, kuro[0])
    hspan(img, 7, 24, 29, kuro[1])
    hspan(img, 4, 27, 28, kuro[0])
    hspan(img, 6, 25, 28, kuro[1])

    # 2. Top-rear leather strap loops peeking behind the bentwood mouth
    hspan(img, 7, 9, 2, leather[0])
    px(img, 6, 3, leather[0])
    px(img, 7, 3, leather[4])
    px(img, 8, 3, leather[3])
    px(img, 9, 3, leather[0])

    hspan(img, 22, 24, 2, leather[0])
    px(img, 22, 3, leather[0])
    px(img, 23, 3, leather[3])
    px(img, 24, 3, leather[2])
    px(img, 25, 3, leather[0])

    # 3. Pear-shaped woven net belly (narrows under wide rim, swells roundly below)
    belly_spans = {
        9: (7, 24),
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
        13: (6, 25),
        14: (6, 25),
        15: (5, 26),
        16: (5, 26),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
    }

    for y, (xl, xr) in belly_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, straw[0])
            elif y >= 26:
                # Wooden/cedar bottom cup anchoring ribs
                if y == 27:
                    px(img, x, y, cedar[0])
                else:
                    c = cedar[4] if x < 14 else (cedar[3] if x < 19 else cedar[2])
                    px(img, x, y, c)
            else:
                # Shaded pack interior behind net mesh
                if y <= 11:
                    bg = darkwood[0]
                elif x < 13 and y < 21:
                    bg = darkwood[2]
                elif x < 20 and y < 23:
                    bg = darkwood[1]
                else:
                    bg = darkwood[0]

                # Diamond woven net lattice
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    c = straw[5] if x < 14 and y < 21 else (straw[4] if x < 20 else straw[2])
                    px(img, x, y, c)
                elif d1 or d2:
                    if y <= 11:
                        c = straw[2]
                    elif x < 13 and y < 22:
                        c = straw[4]
                    elif x < 19 and y < 24:
                        c = straw[3]
                    else:
                        c = straw[1]
                    px(img, x, y, c)
                else:
                    px(img, x, y, bg)

    # 4. Three stout cedar ribs curving down the pear belly
    for y in range(10, 27):
        if y <= 12:
            lx = 8
            rx = 21
        elif y <= 14:
            lx = 7
            rx = 22
        elif y <= 22:
            lx = 7
            rx = 22
        elif y <= 24:
            lx = 8
            rx = 21
        else:
            lx = 9
            rx = 20

        # Left stout cedar rib (3px wide, lit from top-left)
        if y == 10 or y == 25:
            px(img, lx, y, cream[5])
            px(img, lx + 1, y, cream[3])
            px(img, lx + 2, y, straw[1])
        else:
            hi = cedar[6] if 15 <= y <= 20 else cedar[5]
            mid = cedar[4] if y <= 22 else cedar[3]
            px(img, lx, y, hi)
            px(img, lx + 1, y, mid)
            px(img, lx + 2, y, cedar[1])
            if lx + 3 < 15:
                px(img, lx + 3, y, cedar[0])

        # Right stout cedar rib (3px wide, shaded side)
        if y == 10 or y == 25:
            px(img, rx, y, straw[1])
            px(img, rx + 1, y, cream[3])
            px(img, rx + 2, y, straw[2])
        else:
            if rx - 1 > 17:
                px(img, rx - 1, y, cedar[0])
            px(img, rx, y, cedar[3] if y <= 20 else cedar[2])
            px(img, rx + 1, y, cedar[2] if y <= 21 else cedar[1])
            px(img, rx + 2, y, cedar[0])

    # Center stout cedar rib (x = 15..17, y = 11..27)
    for y in range(11, 27):
        if y == 11 or y == 25:
            px(img, 15, y, cream[5])
            px(img, 16, y, cream[4])
            px(img, 17, y, straw[2])
        else:
            px(img, 14, y, cedar[0])
            px(img, 15, y, cedar[6] if 15 <= y <= 20 else cedar[5])
            px(img, 16, y, cedar[4] if y <= 22 else cedar[3])
            px(img, 17, y, cedar[1])
    hspan(img, 15, 17, 27, cedar[0])

    # 5. Wide bentwood mouth (3/4 top-down open oval hoop: x=5..26, y=3..10)
    hoop_outer = {
        3: (10, 21),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (6, 25),
        9: (7, 24),
        10: (10, 21),
    }
    for y, (xl, xr) in hoop_outer.items():
        for x in range(xl, xr + 1):
            if y == 3 or y == 10 or x == xl or x == xr:
                px(img, x, y, cedar[0])
            elif y == 4:
                if x <= 9 or x >= 22:
                    px(img, x, y, cedar[0])
                else:
                    px(img, x, y, cedar[5] if x <= 16 else cedar[4])
            elif y == 5:
                if x <= 9:
                    px(img, x, y, cedar[6] if x == 7 else cedar[5])
                elif x >= 22:
                    px(img, x, y, cedar[4] if x == 22 else cedar[3])
                else:
                    # Inner back wall of bentwood rim
                    px(img, x, y, cedar[2] if x <= 15 else cedar[1])
            elif y in (6, 7):
                if x <= 7:
                    px(img, x, y, cedar[6] if (x == 6 and y == 6) else cedar[5])
                elif x >= 24:
                    px(img, x, y, cedar[3] if x == 24 else cedar[2])
                elif x == 8 or x == 23:
                    px(img, x, y, cedar[0])
                else:
                    # Hollow interior mouth cavity showing depth & inner net
                    if y == 6:
                        c = darkwood[0] if x >= 15 else darkwood[1]
                    else:
                        c = straw[1] if (x + y) % 3 == 0 else darkwood[1]
                    px(img, x, y, c)
            elif y == 8:
                if x <= 9:
                    px(img, x, y, cedar[5])
                elif x >= 22:
                    px(img, x, y, cedar[3] if x == 22 else cedar[2])
                else:
                    # Top bevel of front bentwood rim
                    px(img, x, y, cedar[6] if x <= 15 else cedar[4])
            elif y == 9:
                if x <= 9 or x >= 22:
                    px(img, x, y, cedar[0])
                elif x in (15, 16):
                    # Bentwood scarf-joint rawhide lashing
                    px(img, x, y, cream[4] if x == 15 else straw[3])
                else:
                    px(img, x, y, cedar[5] if x < 15 else cedar[3])

    # Dark inner lip shadow right behind the front hoop arch
    hspan(img, 10, 21, 7, darkwood[0])
    px(img, 9, 7, cedar[0])
    px(img, 22, 7, cedar[0])

    # 6. Two leather shoulder straps emerging at shoulders and folded forward onto floor
    # Left strap
    left_strap_side = [
        (8, 4, 5),
        (9, 3, 5),
        (10, 3, 5),
        (11, 3, 5),
        (12, 2, 4),
        (13, 2, 4),
        (14, 2, 4),
        (15, 2, 4),
        (16, 1, 3),
        (17, 1, 3),
        (18, 1, 3),
        (19, 1, 3),
        (20, 1, 3),
        (21, 1, 3),
        (22, 1, 4),
        (23, 2, 5),
    ]
    for y, x1, x2 in left_strap_side:
        px(img, x1, y, leather[0])
        px(img, x2 + 1, y, leather[0])
        for x in range(x1 + 1, x2 + 1):
            c = leather[5] if (x == x1 + 1 and y >= 14) else (leather[4] if x == x1 + 1 else leather[3])
            px(img, x, y, c)
    px(img, 4, 7, leather[0])

    # Left strap folded forward across lower-left ground (y=24..28, x=2..12)
    hspan(img, 2, 8, 24, leather[0])
    hspan(img, 3, 7, 24, leather[5])
    px(img, 3, 25, leather[0])
    hspan(img, 4, 10, 25, leather[4])
    px(img, 4, 25, leather[5])
    px(img, 11, 25, leather[0])
    px(img, 4, 26, leather[0])
    hspan(img, 5, 11, 26, leather[3])
    px(img, 12, 26, leather[0])
    px(img, 5, 27, leather[0])
    hspan(img, 6, 11, 27, leather[2])
    px(img, 12, 27, leather[0])
    hspan(img, 6, 11, 28, leather[0])
    # Left strap steel buckle
    px(img, 8, 25, steel[5])
    px(img, 9, 25, steel[4])
    px(img, 8, 26, steel[4])
    px(img, 9, 26, steel[2])

    # Right strap (mirrored, shaded per top-left light)
    right_strap_side = [
        (8, 26, 27),
        (9, 26, 28),
        (10, 26, 28),
        (11, 26, 28),
        (12, 27, 29),
        (13, 27, 29),
        (14, 27, 29),
        (15, 27, 29),
        (16, 28, 30),
        (17, 28, 30),
        (18, 28, 30),
        (19, 28, 30),
        (20, 28, 30),
        (21, 28, 30),
        (22, 27, 30),
        (23, 26, 29),
    ]
    for y, x1, x2 in right_strap_side:
        px(img, x1 - 1, y, leather[0])
        px(img, x2, y, leather[0])
        for x in range(x1, x2):
            c = leather[3] if x == x1 else leather[2]
            px(img, x, y, c)
    px(img, 27, 7, leather[0])

    # Right strap folded forward across lower-right ground (y=24..28, x=19..29)
    hspan(img, 23, 29, 24, leather[0])
    hspan(img, 24, 28, 24, leather[3])
    px(img, 20, 25, leather[0])
    hspan(img, 21, 27, 25, leather[3])
    px(img, 28, 25, leather[0])
    px(img, 19, 26, leather[0])
    hspan(img, 20, 26, 26, leather[2])
    px(img, 27, 26, leather[0])
    px(img, 19, 27, leather[0])
    hspan(img, 20, 25, 27, leather[1])
    px(img, 26, 27, leather[0])
    hspan(img, 20, 25, 28, leather[0])
    # Right strap steel buckle
    px(img, 22, 25, steel[4])
    px(img, 23, 25, steel[3])
    px(img, 22, 26, steel[3])
    px(img, 23, 26, steel[1])

    return img


def draw_paddle_latch_bin():
    """
    fa-lodge-paddle-latch-bin (32x32):
    Squat green oat chest with a sloping lid held by a short wooden paddle
    that pivots across the front between two oak pegs.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    grn = PAL["midori"]
    oak = PAL["cedar"]
    pad = PAL["floorwood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    # 1. Ground contact shadow
    hspan(img, 4, 27, 30, kuro[0])
    hspan(img, 2, 29, 29, kuro[0])
    hspan(img, 5, 26, 29, kuro[1])
    hspan(img, 3, 28, 28, kuro[0])

    # 2. Squat green chest body (x=3..28, y=16..28)
    # Corner squat feet (y=26..28)
    fill_rect(img, 3, 26, 7, 28, grn[0])
    fill_rect(img, 4, 26, 6, 27, grn[3])
    px(img, 4, 26, grn[4])

    fill_rect(img, 24, 26, 28, 28, grn[0])
    fill_rect(img, 25, 26, 27, 27, grn[2])
    px(img, 27, 27, grn[1])

    # Shadow gap beneath center apron
    hspan(img, 8, 23, 27, kuro[0])
    hspan(img, 8, 23, 26, grn[0])

    # Main front chest box (y=16..25)
    for y in range(16, 26):
        px(img, 3, y, grn[0])
        px(img, 28, y, grn[0])
        # Left corner stile (x=4..5) & groove (x=6)
        px(img, 4, y, grn[4] if y >= 18 else grn[2])
        px(img, 5, y, grn[3] if y >= 18 else grn[1])
        px(img, 6, y, grn[1])
        # Right corner stile (x=26..27) & groove (x=25)
        px(img, 25, y, grn[1])
        px(img, 26, y, grn[2] if y >= 18 else grn[1])
        px(img, 27, y, grn[1])

        # Recessed horizontal front planks (x=7..24)
        for x in range(7, 25):
            if y == 16:
                c = grn[1]
            elif y == 21:
                c = grn[1]  # Plank seam
            elif y == 17:
                c = grn[3] if x < 15 else grn[2]
            elif y == 22:
                c = grn[4] if x < 16 else grn[3]
            elif y == 25:
                c = grn[2] if x < 17 else grn[1]
            else:
                c = grn[3] if x < 18 else grn[2]
            px(img, x, y, c)

    # 3. Forward-sloping green lid (3/4 top-down: y=5..15, widening slightly from back to front)
    # Flat rear header rail (y=5..7, x=4..27)
    hspan(img, 4, 27, 5, grn[0])
    px(img, 4, 6, grn[0])
    hspan(img, 5, 16, 6, grn[6])
    hspan(img, 17, 26, 6, grn[5])
    px(img, 27, 6, grn[0])
    px(img, 4, 7, grn[0])
    hspan(img, 5, 26, 7, grn[2])  # Hinge crease where lid begins sloping forward
    px(img, 27, 7, grn[0])

    # Sloped lid surface (y=8..13)
    lid_spans = {
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
    }
    for y, (xl, xr) in lid_spans.items():
        px(img, xl, y, grn[0])
        px(img, xr, y, grn[0])
        for x in range(xl + 1, xr):
            # Left & right overhanging edge battens on the sloping lid
            if x == xl + 1:
                c = grn[7] if y <= 10 else grn[6]
            elif x == xr - 1:
                c = grn[3]
            elif x in (10, 16, 22):
                # Subtle vertical plank grooves running down the forward slope
                c = grn[4] if x <= 16 else grn[3]
            else:
                # Top-left to bottom-right slope illumination
                score = (x - 3) + (y - 8) * 2
                if score < 11:
                    c = grn[6]
                elif score < 22:
                    c = grn[5]
                else:
                    c = grn[4]
            px(img, x, y, c)
    # Extra top-left catchlight on upper-left slope
    hspan(img, 5, 9, 8, grn[7])

    # Overhanging front lip of the sloping lid (y=14..15, x=2..29)
    px(img, 2, 14, grn[0])
    hspan(img, 3, 17, 14, grn[6])
    hspan(img, 18, 28, 14, grn[5])
    px(img, 29, 14, grn[0])

    px(img, 2, 15, grn[0])
    hspan(img, 3, 15, 15, grn[4])
    hspan(img, 16, 28, 15, grn[3])
    px(img, 29, 15, grn[0])

    # Crisp dark lid seam at y=16 overhang
    px(img, 2, 16, grn[0])
    hspan(img, 3, 28, 16, grn[0])
    px(img, 29, 16, grn[0])

    # Iron strap hinges on back header (x=8..9 and x=22..23, y=6..8)
    for hx in (8, 22):
        px(img, hx, 6, steel[5] if hx == 8 else steel[4])
        px(img, hx + 1, 6, steel[3])
        px(img, hx, 7, steel[0])
        px(img, hx + 1, 7, steel[0])
        px(img, hx, 8, steel[4] if hx == 8 else steel[3])
        px(img, hx + 1, 8, steel[2])

    # 4. Two protruding oak pegs on the chest front (left peg x=7..9, y=18..20; right peg x=22..24, y=19..21)
    # Left oak peg
    fill_rect(img, 6, 17, 10, 21, oak[0])
    px(img, 6, 17, grn[3])
    px(img, 10, 17, grn[2])
    px(img, 6, 21, grn[1])
    px(img, 7, 18, oak[6])
    px(img, 8, 18, oak[5])
    px(img, 9, 18, oak[4])
    px(img, 7, 19, oak[5])
    px(img, 8, 19, oak[4])
    px(img, 9, 19, oak[3])
    px(img, 7, 20, oak[3])
    px(img, 8, 20, oak[2])
    px(img, 9, 20, oak[1])

    # Right oak peg
    fill_rect(img, 21, 18, 25, 22, oak[0])
    px(img, 21, 18, grn[2])
    px(img, 25, 18, grn[1])
    px(img, 25, 22, grn[1])
    px(img, 22, 19, oak[6])
    px(img, 23, 19, oak[5])
    px(img, 24, 19, oak[3])
    px(img, 22, 20, oak[5])
    px(img, 23, 20, oak[4])
    px(img, 24, 20, oak[2])
    px(img, 22, 21, oak[3])
    px(img, 23, 21, oak[2])
    px(img, 24, 21, oak[1])

    # 5. Short wooden paddle pivoting diagonally across the front between the two oak pegs
    # Narrow paddle handle on left (x=10..14), broad paddle blade on right-center (x=15..20)
    # overlapping the sloping lid lip (y=14..16) to hold the lid shut.
    paddle_cols = {
        10: (19, 19),
        11: (18, 19),
        12: (18, 19),
        13: (17, 19),
        14: (16, 19),
        15: (15, 19),
        16: (14, 19),
        17: (14, 19),
        18: (14, 19),
        19: (14, 18),
        20: (15, 18),
    }
    core_pixels = set()
    for x, (y1, y2) in paddle_cols.items():
        for y in range(y1, y2 + 1):
            core_pixels.add((x, y))

    # Draw darkwood/floorwood[0] outline around paddle without overwriting oak peg faces
    peg_faces = {(x, y) for x in range(7, 10) for y in range(18, 21)} | {
        (x, y) for x in range(22, 25) for y in range(19, 22)
    }
    for cx, cy in core_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if (nx, ny) not in core_pixels and (nx, ny) not in peg_faces:
                px(img, nx, ny, pad[0])

    # Shade the wooden paddle handle & blade
    for x, (y1, y2) in paddle_cols.items():
        for y in range(y1, y2 + 1):
            if y == y1:
                c = pad[5]
            elif y == y2:
                c = pad[2]
            elif y == y1 + 1:
                c = pad[4]
            else:
                c = pad[3]
            px(img, x, y, c)

    # Central wooden pivot pin anchoring the paddle to the chest front
    px(img, 14, 18, pad[1])
    px(img, 15, 17, oak[6])
    px(img, 15, 18, pad[1])
    px(img, 16, 17, pad[1])

    return img


def draw_leaf_laced_chair():
    """
    fa-lodge-leaf-laced-chair (32x32):
    Broad maple-leaf back rising behind a russet hide seat,
    with three large leather loops lacing the hide over the front rail.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    maple = PAL["maple"]
    hide = PAL["floorwood"]
    wood = PAL["wood"]
    loop = PAL["cedar"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadow under the four chair legs
    hspan(img, 6, 25, 30, kuro[0])
    hspan(img, 4, 27, 29, kuro[0])
    hspan(img, 7, 24, 29, kuro[1])
    hspan(img, 5, 26, 28, kuro[0])
    hspan(img, 7, 24, 28, kuro[1])
    hspan(img, 5, 26, 27, kuro[0])
    hspan(img, 8, 23, 27, kuro[1])
    hspan(img, 5, 26, 26, kuro[0])

    # 2. Rear wooden legs peeking out higher up (3/4 depth cue: y=14..26)
    fill_rect(img, 5, 14, 6, 26, wood[0])
    vspan(img, 6, 15, 25, wood[2])
    fill_rect(img, 25, 14, 26, 26, wood[0])
    vspan(img, 25, 15, 25, wood[1])

    # 3. Broad 5-lobed maple-leaf back (x=3..28, y=1..14)
    leaf_rows = {
        1: [(15, 16)],
        2: [(14, 17)],
        3: [(12, 19)],
        4: [(5, 6), (13, 18), (25, 26)],
        5: [(4, 8), (13, 18), (23, 27)],
        6: [(3, 10), (12, 19), (21, 28)],
        7: [(4, 27)],
        8: [(3, 28)],
        9: [(5, 26)],
        10: [(4, 27)],
        11: [(4, 27)],
        12: [(5, 26)],
        13: [(7, 24)],
        14: [(8, 23)],
    }
    leaf_set = set()
    for y, segs in leaf_rows.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                leaf_set.add((x, y))

    for x, y in sorted(leaf_set, key=lambda p: (p[1], p[0])):
        is_border = (
            (x - 1, y) not in leaf_set
            or (x + 1, y) not in leaf_set
            or (x, y - 1) not in leaf_set
            or (x, y + 1) not in leaf_set
        )
        if is_border:
            px(img, x, y, maple[0])
        elif (x, y - 2) not in leaf_set and y <= 8:
            # 3/4 top-edge wooden bevel catching overhead light
            px(img, x, y, maple[5] if x <= 19 else maple[4])
        else:
            if x + y < 22:
                c = maple[4]
            elif x < 19 and y < 12:
                c = maple[3]
            elif y >= 13 or x >= 23:
                c = maple[1]
            else:
                c = maple[2]
            px(img, x, y, c)

    # Carved radiating maple-leaf midrib and side veins
    for y in range(4, 13):
        px(img, 15, y, maple[5] if y <= 9 else maple[4])
        px(img, 16, y, maple[1])
    for vx, vy in ((14, 11), (12, 10), (10, 9), (8, 8), (7, 7), (6, 6)):
        px(img, vx, vy, maple[5])
        px(img, vx, vy + 1, maple[2])
    for vx, vy in ((17, 11), (19, 10), (21, 9), (23, 8), (24, 7), (25, 6)):
        px(img, vx, vy, maple[4])
        px(img, vx, vy + 1, maple[1])

    # 4. Russet hide seat in 3/4 top-down view (y=14..20, widening toward front)
    seat_spans = {
        14: (7, 24),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (5, 26),
        20: (5, 26),
    }
    for y, (xl, xr) in seat_spans.items():
        # Wooden side seat rails flanking the stretched russet hide
        px(img, xl, y, wood[0])
        px(img, xl + 1, y, wood[4] if y >= 16 else wood[3])
        px(img, xr - 1, y, wood[2])
        px(img, xr, y, wood[0])

        for x in range(xl + 2, xr - 1):
            if y == 14:
                c = hide[0]
            elif y == 15:
                c = hide[2] if x < 18 else hide[1]
            elif y == 20:
                # Front hem of stretched russet hide
                c = hide[4] if x < 16 else hide[3]
            else:
                if x < 14 and y in (16, 17):
                    c = hide[5]
                elif x < 18 and y <= 18:
                    c = hide[4]
                elif x < 21:
                    c = hide[3]
                else:
                    c = hide[2]
            px(img, x, y, c)

    # 5. Sturdy front wooden leg posts & horizontal front rail
    # Left front leg post (x=4..7, y=20..29)
    fill_rect(img, 4, 20, 7, 29, wood[0])
    px(img, 5, 20, wood[5])
    px(img, 6, 20, wood[4])
    for y in range(21, 29):
        px(img, 5, y, wood[4] if y <= 25 else wood[3])
        px(img, 6, y, wood[3] if y <= 25 else wood[2])

    # Right front leg post (x=24..27, y=20..29)
    fill_rect(img, 24, 20, 27, 29, wood[0])
    px(img, 25, 20, wood[4])
    px(img, 26, 20, wood[3])
    for y in range(21, 29):
        px(img, 25, y, wood[3] if y <= 24 else wood[2])
        px(img, 26, y, wood[1])

    # Lacing gap (y=21) & cylindrical horizontal front rail (x=8..23, y=22..24)
    hspan(img, 8, 23, 21, hide[0])
    for x in range(8, 24):
        px(img, x, 22, wood[4] if x < 16 else wood[3])
        px(img, x, 23, wood[3] if x < 16 else wood[2])
        px(img, x, 24, wood[0])

    # 6. Three large leather loops lacing the hide over the front rail
    # Symmetrically placed at x=9..12, x=14..17, and x=19..22 (4px wide x 7px tall hollow loops)
    loop_starts = [9, 14, 19]
    for idx, x0 in enumerate(loop_starts):
        hi = loop[6] if idx < 2 else loop[5]
        mid = loop[5] if idx == 0 else loop[4]
        lo = loop[4] if idx == 0 else loop[3]

        # Dark punched eyelet slit in the russet hide (y=18)
        px(img, x0 + 1, 18, hide[0])
        px(img, x0 + 2, 18, hide[0])

        # Top arch of leather loop emerging from eyelet (y=19)
        px(img, x0, 19, loop[0])
        px(img, x0 + 1, 19, hi)
        px(img, x0 + 2, 19, mid)
        px(img, x0 + 3, 19, loop[0])

        # Two thick leather loop cords straddling hide edge, gap, and front rail (y=20..23)
        # Leaving x0+1..x0+2 open in the middle so the wooden front rail shows clearly inside each loop!
        px(img, x0, 20, hi)
        px(img, x0 + 1, 20, hide[1])
        px(img, x0 + 2, 20, hide[0])
        px(img, x0 + 3, 20, mid)

        px(img, x0, 21, mid)
        px(img, x0 + 1, 21, wood[0])
        px(img, x0 + 2, 21, wood[0])
        px(img, x0 + 3, 21, lo)

        px(img, x0, 22, hi)
        px(img, x0 + 3, 22, mid)

        px(img, x0, 23, mid)
        px(img, x0 + 3, 23, lo)

        # Bottom curve of each leather loop wrapping underneath the front rail (y=24..25)
        px(img, x0, 24, loop[0])
        px(img, x0 + 1, 24, mid)
        px(img, x0 + 2, 24, lo)
        px(img, x0 + 3, 24, loop[0])

        px(img, x0 + 1, 25, loop[0])
        px(img, x0 + 2, 25, loop[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-slat-backpack", (32, 32), draw_slat_backpack()),
        ("fa-lodge-paddle-latch-bin", (32, 32), draw_paddle_latch_bin()),
        ("fa-lodge-leaf-laced-chair", (32, 32), draw_leaf_laced_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()